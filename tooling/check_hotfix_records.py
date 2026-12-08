#!/usr/bin/env python3
'''只读校验紧急修复档的恢复记录与缺项跟踪（F5、F6），并复用新功能档脚本里的索引、状态、验证与关口检查（F9、F10、F11、F12）。

用法：python3 tooling/check_hotfix_records.py [项目目录] [--locale 文件] [--today 日期或时刻]
项目目录里读 harness/status.md、harness/tasks/<编号>.md 及其链接到的证据、恢复报告（事故记录）。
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
    from . import check_feature_records as cfr
    from .record_io import entry_refs, load_locale, ref_items
else:
    import check_feature_records as cfr
    from record_io import entry_refs, load_locale, ref_items

LABELS = (
    ('F9', '任务记录与总览索引'),
    ('F10', '总览与记录状态一致、补记说明'),
    ('F11', '验证记录'),
    ('F12', '等待项与关口状态（补确认）'),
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
        ctx.err(rule, f'{where}：{ctx.rel(target)} 是空文件')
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
            ctx.err('F5', f'任务 {tid} 缺「{name}」')
        return
    refs = entry_refs('\n'.join(items), rec['path'].parent, ctx.root)
    if not refs:
        ctx.err('F5', f'任务 {tid} 的「{name}」没有链接，证据入口须写成「[名](路径)」才能定位')
    for ref in refs:
        locate_ref(ctx, 'F5', f'任务 {tid} 的「{name}」', ref)


def check_rollback(ctx, tid, rec, required):
    '''回滚结果栏记录回滚结果或无法回滚的依据，二者记一项即可；写了链接的要能定位。'''
    name = ctx.F['rollback_result']
    items = items_of(ctx, rec, name)
    if not items:
        if required:
            ctx.err('F5', f'任务 {tid} 缺「{name}」，须记录回滚结果，或无法回滚的依据（记一项即可）')
        return
    for ref in entry_refs('\n'.join(items), rec['path'].parent, ctx.root):
        locate_ref(ctx, 'F5', f'任务 {tid} 的「{name}」', ref)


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
            ctx.err('F5', f'任务 {tid} 缺「{name}」，须有恢复报告条目或可读链接')
        return
    where = f'任务 {tid} 的「{name}」'
    for ref, is_report in cfr.recovery_refs(ctx, rec):
        doc = locate_ref(ctx, 'F5', where, ref)
        if is_report and doc is not None and not has_method(ctx, doc):
            ctx.err('F5', f'{where}所指的 {ctx.rel(doc["path"])} 缺「{method}」')
    for number, entry in enumerate(rec['sections'].get(name, []), 1):
        if entry['fields'] and ctx.blank(entry['fields'].get(method, '')):
            ctx.err('F5', f'任务 {tid} 的「{name}」第 {number} 条缺「{method}」')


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
        ctx.err('F6', f'{where}缺「{name}」')
        return None
    moment = parse_moment(value)
    if moment is None:
        ctx.err('F6', f'{where}的「{name}」应以 ISO 8601 日期或时刻开头（如 2026-11-25T09:40:00+08:00），现为 {value[:24]!r}')
    return moment


def check_item_deadline(ctx, tid, where, item, now):
    '''一个未补的缺项：字段齐备，截止不早于恢复，调整依据可定位；期限有歧义时记缺席；到期则提醒。'''
    F = ctx.F
    fields = item['fields']
    recovered = parse_field(ctx, where, 'recovered_at', fields['recovered_at'])
    deadline = parse_field(ctx, where, 'backfill_due_at', fields['backfill_due_at'])
    for ref in entry_refs(fields['recovered_at'], item['doc']['path'].parent, ctx.root):
        locate_ref(ctx, 'F6', f'{where}的「{F["recovered_at"]}」', ref)
    basis_text = '' if ctx.blank(fields['deadline_basis']) else fields['deadline_basis']
    basis = entry_refs(basis_text, item['doc']['path'].parent, ctx.root)
    for ref in basis:
        locate_ref(ctx, 'F6', f'{where}的「{F["deadline_basis"]}」', ref)
    if len(basis) > 1:
        ctx.miss('F6', f'{where}登记了 {len(basis)} 个「{F["deadline_basis"]}」，多个依据冲突时取哪个截止时间未约定，'
                 '本脚本按已登记的截止时间提醒，调整是否合规未判')
    if recovered and deadline:
        if before(deadline, recovered):
            ctx.err('F6', f'{where}的「{F["backfill_due_at"]}」{deadline} 早于「{F["recovered_at"]}」{recovered}')
        elif default_gap(recovered, deadline) is False and not basis_text:
            ctx.miss('F6', f'{where}的「{F["backfill_due_at"]}」{deadline} 与「{F["recovered_at"]}」{recovered} 不是默认的 24 小时，'
                     f'也没有「{F["deadline_basis"]}」；期限能否调整及依据是否合规未约定，本脚本未判，仍按已登记的截止时间提醒')
    if deadline is None:
        return
    ctx.counts['F6提醒'] += 1
    late = overdue(deadline, now)
    if late:
        ctx.err('F6提醒', f'任务 {tid} 的缺项「{cfr.clean(item["head"])[:20]}」已于 {deadline} 到期仍未补，现在按 {now}')
    elif late is None:
        ctx.miss('F6', f'{where}的「{F["backfill_due_at"]}」{deadline} 与当前时刻 {now} 的精度或时区不足以判到期，本脚本未判')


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
            ctx.err('F6', f'任务 {tid} 状态是{state}，「{F["missing_items"]}」没有条目，缺项和截止时间无从核对')
            continue
        opened = []
        for number, item in enumerate(items, 1):
            if not cfr.open_backfill_item(ctx, item['head']):
                continue
            opened.append(item)
            check_item_deadline(ctx, tid, f'任务 {tid} 的缺项第 {number} 条「{cfr.clean(item["head"])[:20]}」', item, now)
        waiting = [t for t in ref_items(rec, F['pending_decisions']) if not ctx.blank(t)]
        if opened and (state == status['pending_confirm'] or waiting):
            ctx.miss('F6', f'任务 {tid} 有未补的缺项，同时{"状态是" + state if state == status["pending_confirm"] else "有待决定项"}，'
                     f'待补与待确认并存时单个「{F["status"]}」栏怎么写由落地层约定，本脚本不判状态应写哪个')


CHECKS = (
    cfr.check_index, cfr.check_status_sync, cfr.check_verification, cfr.check_gate,
    check_recovery_record, check_backfill,
)


def check(root, loc, today):
    ctx = cfr.Context(root, loc, today)
    for function in CHECKS:
        function(ctx)
    return ctx


def main(argv=None):
    parser = argparse.ArgumentParser(description='只读校验紧急修复档的恢复记录与缺项跟踪')
    parser.add_argument('project', nargs='?', default='.', help='用户项目目录，默认当前目录')
    parser.add_argument('--locale', help='locale 文件。默认依次找项目内 harness/locales/zh.json、locales/zh.json，'
                        '都没有则用套件自带的。缺的键用套件自带的值补上')
    parser.add_argument('--today', help='按这一刻判断缺项是否到期，写 YYYY-MM-DD 或 ISO 8601 时刻（如 2026-12-07T10:00:00+08:00），默认取系统当前时刻')
    args = parser.parse_args(argv)
    try:
        today = parse_now(args.today)
    except ValueError:
        parser.error('--today 应写成 YYYY-MM-DD 或 ISO 8601 时刻')
    root = Path(args.project).resolve()
    if not root.is_dir():
        print(f'失败｜项目目录 {root} 不存在')
        return 2
    locale_path, loc = load_locale(root, args.locale)
    if loc is None:
        return 2
    try:
        ctx = check(root, loc, today)
    except (KeyError, TypeError) as error:
        print(f'失败｜locale {locale_path} 缺少键或值类型不对：{error}，请与套件自带的 locales/zh.json 对照补齐')
        return 2
    for rule, label in LABELS:
        shown = rule.removesuffix('提醒')
        if ctx.errs[rule]:
            print(f'{"提醒" if rule in ALERTS else "失败"}｜{shown} {label}')
            for message in ctx.errs[rule]:
                print(f'  - {message}')
        elif ctx.counts[rule]:
            detail = f'检查 {ctx.counts[rule]} 项' + (f'，现在按 {today}' if rule in ALERTS else '')
            print(f'通过｜{shown} {label}（{detail}）')
        else:
            print(f'跳过｜{shown} {label}（没有适用的记录）')
    for message in ctx.absent:
        print(f'缺席｜{message}')
    return 1 if any(ctx.errs[rule] for rule, _ in LABELS) else 0


if __name__ == '__main__':
    sys.exit(main())
