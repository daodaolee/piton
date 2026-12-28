#!/usr/bin/env python3
'''只读校验紧急修复档的恢复记录与缺项跟踪（F5、F6），并复用新功能档脚本里的索引、状态、验证与关口检查（F9、F10、F11、F12）。

用法：python3 tooling/check_hotfix_records.py [项目目录] [--locale 文件] [--today 日期或时刻]
项目目录里读 piton/status.md、piton/tasks/<编号>.md 及其链接到的证据、恢复报告（事故记录）。
栏目名与取值取自 locale。只查有没有、齐不齐、对不对得上、链接能否定位，不判断内容写得好不好。
按当前状态执行：任务还没走到恢复之后，未写的回滚结果、恢复报告不要求提前填写。
有歧义的判据按宪法 M1 输出「缺席」，不判通过也不判失败。
记录格式：「栏目 = 值」；缺项写成 `缺项` 小节下的条目，条目内的子栏目缩进书写（恢复时间、截止时间、调整依据），
已补的缺项条目标「已完成」。时间写 ISO 8601（可含时区偏移），也认「YYYY-MM-DD HH:MM」和仅日期。
--today 取日期或时刻，默认取系统当前时刻。
'''

import argparse
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

if __package__:
    from .messages import localized_cli, tr
    from . import check_feature_records as cfr
    from .record_io import entry_refs, load_locale, ref_items
else:
    from messages import localized_cli, tr
    import check_feature_records as cfr
    from record_io import entry_refs, load_locale, ref_items

LABELS = (
    ('F9', '任务记录与总览索引'),
    ('F10', '总览与记录状态一致、补记说明'),
    ('F11', '验证记录'),
    ('F12', '等待项与关口状态（仅紧急修复补确认；新功能/新项目由 check_feature_records.py 核对）'),
    ('F5', '故障证据、紧急要求、事前告知、回滚结果与恢复报告'),
    ('F6', '缺项的恢复时间、截止时间与调整依据'),
    ('F6提醒', '到期未补的缺项'),
)
ALERTS = {'F6提醒'}
MOMENT = re.compile(
    r'^\s*(\d{4}-\d{2}-\d{2})'
    r'(?:[T ]([01]\d|2[0-3]):([0-5]\d)(?::([0-5]\d))?(?:\s*(Z|[+-](?:[01]\d|2[0-3]):?[0-5]\d))?)?'
    r'(?![0-9A-Za-z])')
DEFAULT_GAP = timedelta(hours=24)


class Moment:
    '''一个时刻：日期，可有钟点，可有时区偏移。只有日期时按整天比较。'''

    def __init__(self, day, clock=None, offset=None, text=''):
        self.date, self.clock, self.offset, self.text = day, clock, offset, text

    @property
    def has_time(self):
        return self.clock is not None

    def instant(self):
        stamp = datetime.combine(self.date, self.clock)
        return stamp if self.offset is None else stamp.replace(tzinfo=timezone(self.offset))

    def __str__(self):
        return self.text


def parse_moment(value):
    '''读值开头的 ISO 8601 日期或时刻；后面的说明文字、来源链接不管。读不出返回 None。'''
    match = MOMENT.match(value or '')
    if not match:
        return None
    try:
        day = date.fromisoformat(match.group(1))
    except ValueError:
        return None
    if match.group(2) is None:
        return Moment(day, text=match.group(1))
    clock = datetime.strptime(f'{match.group(2)}:{match.group(3)}:{match.group(4) or "00"}', '%H:%M:%S').time()
    offset = None
    zone = match.group(5)
    if zone:
        offset = timedelta() if zone == 'Z' else (1 if zone[0] == '+' else -1) * timedelta(
            hours=int(zone[1:3]), minutes=int(zone[-2:]))
    return Moment(day, clock, offset, match.group(0).strip())


def parse_now(value):
    '''--today 的值：日期或时刻；不给则取系统当前时刻。写错抛 ValueError。'''
    if not value:
        stamp = datetime.now().astimezone()
        return Moment(stamp.date(), stamp.time().replace(microsecond=0), stamp.utcoffset(), stamp.isoformat(timespec='seconds'))
    moment = parse_moment(value)
    if moment is None or MOMENT.sub('', value, count=1).strip():
        raise ValueError(value)
    return moment


def comparable(a, b):
    '''两个都有钟点，且都带或都不带时区偏移。'''
    return a.has_time and b.has_time and (a.offset is None) == (b.offset is None)


def overdue(deadline, now):
    '''True 已到期，False 未到期，None 粒度或时区不足以判断。到期指当前时刻晚于截止时刻；截止只写日期时按整天算。'''
    if not deadline.has_time:
        return now.date > deadline.date
    if now.has_time:
        return now.instant() > deadline.instant() if comparable(deadline, now) else None
    if now.date == deadline.date:
        return None
    return now.date > deadline.date


def before(deadline, recovered):
    '''截止是否早于恢复；不够精确时按日期比较。'''
    if comparable(deadline, recovered):
        return deadline.instant() < recovered.instant()
    return deadline.date < recovered.date


def default_gap(recovered, deadline):
    '''截止是否恰为恢复后 24 小时（暂定默认）；两边精度不同时给 None。'''
    if comparable(recovered, deadline):
        return deadline.instant() - recovered.instant() == DEFAULT_GAP
    if not recovered.has_time and not deadline.has_time:
        return (deadline.date - recovered.date).days == 1
    return None


def locate_ref(ctx, rule, where, ref):
    '''链接要能打开、不是空文件、片段能定位。外部链接只记缺席。返回本地目标的解析结果，否则 None。'''
    if ctx.link_ok(ref, rule, where) != 'local':
        return None
    target = ref['target']
    if target.stat().st_size == 0:
        ctx.err(rule, tr('{0}：{1} 是空文件', where, ctx.rel(target)))
        return None
    doc = ctx.doc(target, rule)
    if doc is not None:
        ctx.locate(doc, ref['fragment'], rule, where)
    return doc


def items_of(ctx, rec, name):
    return [text for text in ref_items(rec, name) if not ctx.blank(text)]


# ---- F5 ----

def check_evidence(ctx, tid, rec, key, required):
    '''故障证据、用户紧急要求、事前告知：证据入口写成可定位的链接。'''
    name = ctx.F[key]
    items = items_of(ctx, rec, name)
    if not items:
        if required:
            ctx.err('F5', tr('任务 {0} 缺「{1}」', tid, name))
        return
    refs = entry_refs('\n'.join(items), rec['path'].parent, ctx.root)
    if not refs:
        ctx.err('F5', tr('任务 {0} 的「{1}」没有链接，证据入口须写成「[名](路径)」才能定位', tid, name))
    for ref in refs:
        locate_ref(ctx, 'F5', tr('任务 {0} 的「{1}」', tid, name), ref)


def check_rollback(ctx, tid, rec, required):
    '''回滚结果栏记录回滚结果或无法回滚的依据，二者记一项即可；写了链接的要能定位。'''
    name = ctx.F['rollback_result']
    items = items_of(ctx, rec, name)
    if not items:
        if required:
            ctx.err('F5', tr('任务 {0} 缺「{1}」，须记录回滚结果，或无法回滚的依据（记一项即可）', tid, name))
        return
    for ref in entry_refs('\n'.join(items), rec['path'].parent, ctx.root):
        locate_ref(ctx, 'F5', tr('任务 {0} 的「{1}」', tid, name), ref)


def has_method(ctx, doc):
    method = ctx.F['recovery_method']
    values = [doc['fields'].get(method, '')]
    values.extend(e['fields'].get(method, '') for entries in doc['sections'].values() for e in entries)
    return any(not ctx.blank(value) for value in values)


def check_report(ctx, tid, rec, required):
    '''恢复报告：内联条目或可读链接；链接到的报告文件要写恢复手段。'''
    name, method = ctx.F['recovery_report'], ctx.F['recovery_method']
    items = items_of(ctx, rec, name)
    if not items:
        if required:
            ctx.err('F5', tr('任务 {0} 缺「{1}」，须有恢复报告条目或可读链接', tid, name))
        return
    where = tr('任务 {0} 的「{1}」', tid, name)
    for ref, is_report in cfr.recovery_refs(ctx, rec):
        doc = locate_ref(ctx, 'F5', where, ref)
        if is_report and doc is not None and not has_method(ctx, doc):
            ctx.err('F5', tr('{0}所指的 {1} 缺「{2}」', where, ctx.rel(doc['path']), method))
    for number, entry in enumerate(rec['sections'].get(name, []), 1):
        if entry['fields'] and ctx.blank(entry['fields'].get(method, '')):
            ctx.err('F5', tr('任务 {0} 的「{1}」第 {2} 条缺「{3}」', tid, name, number, method))


def check_recovery_record(ctx):
    '''F5：紧急修复的故障证据、用户紧急要求、事前告知、回滚结果或无法回滚依据、恢复报告齐备并可定位。
    任务已是待补、待评审、未收尾或已交付（恢复之后）才要求五项都有；更早的状态只核对已写出的部分。'''
    status = ctx.loc['status']
    recovered = {status[k] for k in ('pending_backfill', 'pending_review', 'unfinished', 'delivered')}
    for tid, rec in ctx.recs.items():
        if ctx.tier(rec) != ctx.tiers['hotfix']:
            continue
        ctx.counts['F5'] += 1
        required = ctx.state(rec) in recovered
        for key in ('incident_evidence', 'urgent_request', 'prior_notice'):
            check_evidence(ctx, tid, rec, key, required)
        check_rollback(ctx, tid, rec, required)
        check_report(ctx, tid, rec, required)


# ---- F6 ----

def backfill_items(ctx, rec):
    '''任务记录与其恢复报告里的缺项：`缺项` 小节下的条目，或「缺项 = 文字」一行。每项带所在文件。
    条目没写恢复时间时，沿用所在文件顶部的恢复时间。'''
    found = []
    keys = ('recovered_at', 'backfill_due_at', 'deadline_basis')
    for doc, head, entry in cfr.backfill_entries(ctx, rec):
        fields = {key: entry.get(ctx.F[key], '') for key in keys}
        fields['recovered_at'] = fields['recovered_at'] or doc['fields'].get(ctx.F['recovered_at'], '')
        found.append(dict(head=head, fields=fields, doc=doc))
    return found


def parse_field(ctx, where, key, value):
    '''读一个时间栏目，缺或读不出都记失败；返回 Moment 或 None。'''
    name = ctx.F[key]
    if not value:
        ctx.err('F6', tr('{0}缺「{1}」', where, name))
        return None
    moment = parse_moment(value)
    if moment is None:
        ctx.err('F6', tr('{0}的「{1}」应以 ISO 8601 日期或时刻开头（如 2026-11-25T09:40:00+08:00），现为 {2}', where, name, f'{value[:24]!r}'))
    return moment


def check_item_deadline(ctx, tid, where, item, now):
    '''一个未补的缺项：字段齐备，截止不早于恢复，调整依据可定位；期限有歧义时记缺席；到期则提醒。'''
    F = ctx.F
    fields = item['fields']
    recovered = parse_field(ctx, where, 'recovered_at', fields['recovered_at'])
    deadline = parse_field(ctx, where, 'backfill_due_at', fields['backfill_due_at'])
    for ref in entry_refs(fields['recovered_at'], item['doc']['path'].parent, ctx.root):
        locate_ref(ctx, 'F6', tr('{0}的「{1}」', where, F['recovered_at']), ref)
    basis_text = '' if ctx.blank(fields['deadline_basis']) else fields['deadline_basis']
    basis = entry_refs(basis_text, item['doc']['path'].parent, ctx.root)
    for ref in basis:
        locate_ref(ctx, 'F6', tr('{0}的「{1}」', where, F['deadline_basis']), ref)
    if len(basis) > 1:
        ctx.miss('F6', tr('{0}登记了 {1} 个「{2}」，多个依据冲突时取哪个截止时间未约定，本脚本按已登记的截止时间提醒，调整是否合规未判', where, len(basis), F['deadline_basis']))
    if recovered and deadline:
        if before(deadline, recovered):
            ctx.err('F6', tr('{0}的「{1}」{2} 早于「{3}」{4}', where, F['backfill_due_at'], deadline, F['recovered_at'], recovered))
        elif default_gap(recovered, deadline) is False and not basis_text:
            ctx.miss('F6', tr('{0}的「{1}」{2} 与「{3}」{4} 不是默认的 24 小时，也没有「{5}」；期限能否调整及依据是否合规未约定，本脚本未判，仍按已登记的截止时间提醒', where, F['backfill_due_at'], deadline, F['recovered_at'], recovered, F['deadline_basis']))
    if deadline is None:
        return
    ctx.counts['F6提醒'] += 1
    late = overdue(deadline, now)
    if late:
        ctx.err('F6提醒', tr('任务 {0} 的缺项「{1}」已于 {2} 到期仍未补，现在按 {3}', tid, cfr.clean(item['head'])[:20], deadline, now))
    elif late is None:
        ctx.miss('F6', tr('{0}的「{1}」{2} 与当前时刻 {3} 的精度或时区不足以判到期，本脚本未判', where, F['backfill_due_at'], deadline, now))


def check_backfill(ctx, now=None):
    '''F6：缺项逐项核对恢复时间、截止时间、调整依据；到期仍未补的缺项提醒。
    提醒只看逐项登记的截止时间，不用默认 24 小时推翻它，也不看任务状态（总览与记录状态一致由 F10 查）。
    待补与待确认并存、多个调整依据，按 M1 记缺席。now 是比较时刻，默认取 ctx.today。'''
    now = now or ctx.today
    F, status = ctx.F, ctx.loc['status']
    for tid, rec in ctx.recs.items():
        items = backfill_items(ctx, rec)
        state = ctx.state(rec)
        if not items and state != status['pending_backfill']:
            continue
        ctx.counts['F6'] += 1
        if not items:
            ctx.err('F6', tr('任务 {0} 状态是{1}，「{2}」没有条目，缺项和截止时间无从核对', tid, state, F['missing_items']))
            continue
        opened = []
        for number, item in enumerate(items, 1):
            if not cfr.open_backfill_item(ctx, item['head']):
                continue
            opened.append(item)
            check_item_deadline(ctx, tid, tr('任务 {0} 的缺项第 {1} 条「{2}」', tid, number, cfr.clean(item['head'])[:20]), item, now)
        waiting = [t for t in ref_items(rec, F['pending_decisions']) if not ctx.blank(t)]
        if opened and (state == status['pending_confirm'] or waiting):
            ctx.miss('F6', tr('任务 {0} 有未补的缺项，同时{1}，待补与待确认并存时单个「{2}」栏怎么写由落地层约定，本脚本不判状态应写哪个', tid, tr('状态是') + state if state == status['pending_confirm'] else tr('有待决定项'), F['status']))


CHECKS = (
    cfr.check_index, cfr.check_status_sync, cfr.check_verification, cfr.check_gate,
    check_recovery_record, check_backfill,
)


def check(root, loc, today):
    hotfix_only = {loc['tier']['hotfix']}
    ctx = cfr.Context(root, loc, today, gate_tiers=hotfix_only, verify_tiers=hotfix_only)
    for function in CHECKS:
        function(ctx)
    return ctx


@localized_cli
def main(argv=None):
    parser = argparse.ArgumentParser(description=tr('只读校验紧急修复档的恢复记录与缺项跟踪'))
    parser.add_argument('project', nargs='?', default='.', help=tr('用户项目目录，默认当前目录'))
    parser.add_argument('--locale', help=tr('locale 文件。默认依次找项目内 piton/locales/zh.json、locales/zh.json，都没有则用套件自带的。缺的键用套件自带的值补上'))
    parser.add_argument('--today', help=tr('按这一刻判断缺项是否到期，写 YYYY-MM-DD 或 ISO 8601 时刻（如 2026-12-07T10:00:00+08:00），默认取系统当前时刻'))
    args = parser.parse_args(argv)
    try:
        today = parse_now(args.today)
    except ValueError:
        parser.error(tr('--today 应写成 YYYY-MM-DD 或 ISO 8601 时刻'))
    root = Path(args.project).resolve()
    if not root.is_dir():
        print(tr('失败｜项目目录 {0} 不存在', root))
        return 2
    locale_path, loc = load_locale(root, args.locale, cli=True)
    if loc is None:
        return 2
    try:
        ctx = check(root, loc, today)
    except (KeyError, TypeError) as error:
        print(tr('失败｜locale {0} 缺少键或值类型不对：{1}，请与套件自带的 locales/zh.json 对照补齐', locale_path, error))
        return 2
    for rule, label in LABELS:
        label = tr(label)
        shown = rule.removesuffix('提醒')
        if ctx.errs[rule]:
            marker = '提醒｜{0} {1}' if rule in ALERTS else '失败｜{0} {1}'
            print(tr(marker, shown, label))
            for message in ctx.errs[rule]:
                print(f'  - {message}')
        elif ctx.counts[rule]:
            detail = tr('检查 {0} 项', ctx.counts[rule]) + (tr('，现在按 {0}', today) if rule in ALERTS else '')
            if rule == 'F12' and ctx.waived_gates:
                print(tr('通过｜{0} {1}（检查 {2} 项；含负责人事后豁免，未倒填）', shown, label, ctx.counts[rule]))
            else:
                print(tr('通过｜{0} {1}（{2}）', shown, label, detail))
        else:
            print(tr('跳过｜{0} {1}（没有适用的记录）', shown, label))
    for rule, messages in ctx.warnings.items():
        print(tr('提醒｜{0} {1}', rule, tr('验证证据一致性提示')))
        for message in messages:
            print(f'  - {message}')
    for message in ctx.absent:
        print(tr('缺席｜{0}', message))
    return 1 if any(ctx.errs[rule] for rule, _ in LABELS) else 0


if __name__ == '__main__':
    sys.exit(main())
