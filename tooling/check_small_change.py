#!/usr/bin/env python3
'''只读校验小改动档的任务记录与状态总览（F1、F4、F9、F10、F11），并对例外登记做 M5 到期报警。

用法：python3 tooling/check_small_change.py [项目目录] [--locale 文件] [--today YYYY-MM-DD]
项目目录里读 piton/status.md 和 piton/tasks/*.md，栏目名与取值取自 locale。
只查有没有、齐不齐、对不对得上，不判断理由写得好不好。
记录格式：「栏目 = 值」；条目用「- 」开头，条目内的子栏目缩进书写。
「验证结果」「例外登记」也可写成指向别处记录的链接：前者所指文件直接写已验证、未验证、已知问题三栏，后者写「例外登记」栏；条目里的链接按所指文件的位置解析。
'''

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

if __package__:
    from .diff_gate import add_diff_gate_args, print_diff_gate_result, run_diff_gate
    from .messages import localized_cli, tr
    from .record_io import (
        LINK, PLACEHOLDER, day, evidence_sanity_warning, link_targets, load_locale,
        parse_record, parse_table, parse_today, valid_stamp,
    )
else:
    from diff_gate import add_diff_gate_args, print_diff_gate_result, run_diff_gate
    from messages import localized_cli, tr
    from record_io import (
        LINK, PLACEHOLDER, day, evidence_sanity_warning, link_targets, load_locale,
        parse_record, parse_table, parse_today, valid_stamp,
    )

LABELS = (
    ('F1', '档位与理由'),
    ('F2', '小改动未命中已登记风险类别'),
    ('F4', '小改动的完成标准与改前改后'),
    ('F9', '任务记录与总览索引'),
    ('F10', '总览与记录一致、补记说明'),
    ('F11', '验证记录'),
    ('M5', '例外登记的栏目与状态'),
    ('M5报警', '例外登记到期未处理'),
)


def check(root, loc, today):
    F, E = loc['field'], loc['empty']

    def blank(value):
        '''空，或只写了「无」（允许带句号）。'''
        return value.strip(' 。.') in ('', E)
    names = set(F.values())
    log_fields = {F['command'], F['output']}
    tiers = loc['tier']
    small = tiers['small_change']
    tier_names = tr('、').join(tiers.values())
    statuses = set(loc['status'].values())
    attempts = set(loc['attempt_status'].values())
    phase = loc['phase']
    errs = defaultdict(list)
    warnings = defaultdict(list)
    absent = []

    def err(rule, message):
        errs[rule].append(message)

    def load(path):
        try:
            return path.read_bytes().decode('utf-8-sig')
        except (OSError, UnicodeError) as error:
            err('F9', tr('{0} 读取失败：{1}', path, error))
            return None

    def tier_of(rec):
        value = rec['fields'].get(F['tier_rationale'], '')
        return next((t for t in tiers.values() if value.startswith(t)), None)

    def entries(rec, name):
        '''None 表示栏目缺失，空列表表示写了「无」或没有条目。'''
        if name in rec['sections']:
            return [e for e in rec['sections'][name] if not blank(e['head']) or e['fields']]
        if name in rec['fields']:
            value = rec['fields'][name]
            return [] if blank(value) else [{'head': value, 'fields': {}}]
        return None

    def filled(rec, key):
        name = F[key]
        if rec['fields'].get(name) or rec['sections'].get(name):
            return True
        return key == 'verification' and (F['verified'] in rec['sections'] or F['verified'] in rec['fields'])

    def phase_of(head):
        return next((label for label in phase.values() if head.startswith(label)), None)

    def check_repro_position(tid, rec, path):
        mark = F['repro']
        if mark in rec['fields'] or mark in rec['sections'] or any(
            mark in entry['fields']
            and (title != F['verified'] or phase_of(entry['head']) not in (phase['before'], phase['after']))
            for title, section in rec['sections'].items()
            for entry in section
        ):
            err('F4', tr('任务 {0} 的 {1}：「{2}」只能写在「{3}」的{4}或{5}条目下', tid, path.name, mark, F['verified'], phase['before'], phase['after']))

    references = defaultdict(set)

    # 「验证结果」「例外登记」写成链接时，读所指文件里的同名栏目；条目里的链接按所指文件的位置解析。
    def follow(tid, rec):
        for key, wanted, rule in (
            ('verification', ('verified', 'unverified', 'known_issues'), 'F11'),
            ('exceptions', ('exceptions',), 'M5'),
        ):
            name = F[key]
            value = rec['fields'].get(name, '')
            if not LINK.search(value):
                continue
            targets, problems = link_targets(value, rec['path'].parent, root)
            for problem in problems:
                err(rule, tr('任务 {0} 的「{1}」：{2}', tid, name, problem))
            for target in dict.fromkeys(targets):
                if not target.is_file() or (root != target and root not in target.parents):
                    continue
                references[key, target].add(tid)
                text = load(target)
                if text is None:
                    continue
                linked = parse_record(text, names, log_fields)
                if target != rec['path'] and linked['placeholders']:
                    err('F9', tr('任务 {0} 的「{1}」所指的 {2} 仍有未填写的占位', tid, name, target.name))
                if target != rec['path'] and tier_of(rec) == small:
                    check_repro_position(tid, linked, target)
                if key == 'exceptions':
                    linked_entries = entries(linked, name)
                    where = tr('任务 {0} 的「{1}」所指的 {2}', tid, name, target.relative_to(root))
                    section = rec['sections'].setdefault(name, [])
                    if linked_entries is None:
                        err('M5', tr('{0} 缺「{1}」', where, name))
                    elif not linked_entries or (name not in linked['sections'] and LINK.search(linked['fields'][name])):
                        err('M5', tr('{0} 没有可读条目，确无例外请写成「{1} = {2}」', where, name, E))
                    elif target != rec['path']:
                        section.extend(dict(e, base=target.parent, rule_default=linked['fields'].get(F['rule']))
                                       for e in linked_entries)
                    continue
                for item in wanted:
                    title = F[item]
                    if entries(linked, title) is None:
                        err('F9', tr('任务 {0} 的「{1}」所指的 {2} 缺验证结果栏「{3}」', tid, name, target.relative_to(root), title))
                    if target == rec['path']:
                        continue
                    if title in linked['sections']:
                        rec['sections'].setdefault(title, []).extend(dict(e, base=target.parent) for e in linked['sections'][title])
                    elif title in linked['fields'] and title not in rec['fields']:
                        rec['fields'][title] = linked['fields'][title]

    recs = {}
    tasks = root / 'piton' / 'tasks'
    for path in sorted(p for p in tasks.glob('*.md') if p.stem.isdigit()) if tasks.is_dir() else []:
        text = load(path)
        if text is not None:
            recs[path.stem] = dict(path=path.resolve(), **parse_record(text, names, log_fields))
    for tid, rec in recs.items():
        if tier_of(rec) == small:
            check_repro_position(tid, rec, rec['path'])
        follow(tid, rec)
    for (key, target), tids in references.items():
        if len(tids) > 1:
            rule = 'F9' if key == 'verification' else 'M5'
            err(rule, tr('任务 {0} 的「{1}」共用入口文件 {2}，每个任务须各用一个文件', tr('、').join(sorted(tids)), F[key], target.relative_to(root)))

    id_col, tier_col, state_col, link_col = F['task_id'], F['overview_tier'], F['status'], F['overview_link']
    status_file = root / 'piton' / 'status.md'
    rows = []
    if not status_file.is_file():
        err('F9', tr('piton/status.md 不存在'))
    else:
        text = load(status_file) or ''
        header, table = parse_table(text)
        missing = [c for c in (id_col, tier_col, state_col, link_col) if c not in header]
        if missing:
            err('F9', tr('status.md 表头缺少：') + tr('、').join(missing))
        else:
            rows = table
        if PLACEHOLDER.search(text):
            err('F9', tr('status.md 仍有未填写的占位'))
    by_id = defaultdict(list)
    for row in rows:
        by_id[row.get(id_col, '')].append(row)

    # F9：总览行唯一、链接可打开且指向本任务、记录必填栏目齐备。
    for tid, group in by_id.items():
        if len(group) > 1:
            err('F9', tr('总览里任务 {0} 有 {1} 行，应唯一', tid, len(group)))
    for row in rows:
        tid = row.get(id_col, '')
        targets, problems = link_targets(row.get(link_col, ''), status_file.parent, root)
        if not targets:
            err('F9', tr('任务 {0} 的总览行没有记录链接', tid))
        for problem in problems:
            err('F9', tr('任务 {0} 的总览行：{1}', tid, problem))
        if not tid.isdigit():
            err('F9', tr('总览里的任务编号「{0}」应为纯数字', tid))
        elif targets and targets[0] != (root / 'piton' / 'tasks' / f'{tid}.md').resolve():
            err('F9', tr('任务 {0} 的总览链接应指向 piton/tasks/{1}.md', tid, tid))
        rec = next((r for r in recs.values() if targets and r['path'] == targets[0]), None)
        if rec is not None:
            actual = rec['fields'].get(id_col) or tr('无编号')
            if actual != tid:
                err('F9', tr('任务 {0} 的总览链接指向任务 {1} 的记录', tid, actual))
    for tid, rec in recs.items():
        own = rec['fields'].get(id_col, '')
        if own != tid:
            err('F9', tr('{0}.md 的「{1}」是「{2}」，应与文件名一致', tid, id_col, own))
        if tid not in by_id:
            err('F9', tr('任务 {0} 的记录没有总览行', tid))
        for key in ('tier_rationale', 'status', 'done', 'verification', 'exceptions', 'todo'):
            if not filled(rec, key):
                err('F9', tr('任务 {0} 缺必填栏目「{1}」', tid, F[key]))
        found = rec['placeholders']
        if found:
            err('F9', tr('任务 {0} 仍有未填写的占位：{1}', tid, found[0]) + (tr(' 等 {0} 处', len(found)) if len(found) > 1 else ''))

    # F1：档位与理由非空，且以档位名开头。
    for tid, rec in recs.items():
        name = F['tier_rationale']
        value = rec['fields'].get(name)
        tier = tier_of(rec)
        if tier == tiers['project']:
            absent.append(tr('F1 任务 {0} 是{1}，档位确认链接本脚本未检查', tid, tier))
        if value is None:
            if name in rec['sections']:
                err('F1', tr('任务 {0} 的「{1}」须写成单行「{2} = 档位。理由」', tid, name, name))
            continue
        if not value:
            err('F1', tr('任务 {0} 的「{1}」为空', tid, name))
        elif tier is None:
            err('F1', tr('任务 {0} 的「{1}」须以「{2}」之一开头', tid, name, tier_names))
        elif not value[len(tier):].strip(' 。.，,：:；;、'):
            err('F1', tr('任务 {0} 的「{1}」只有档位，没有理由', tid, name))

    # F10：状态在表内，总览与记录一致，补记有时间与来源或缺失说明。
    for tid, rec in recs.items():
        f = rec['fields']
        status, tier = f.get(F['status'], ''), tier_of(rec)
        if status and status not in statuses:
            err('F10', tr('任务 {0} 的状态「{1}」不在状态表内', tid, status))
        for row in by_id.get(tid, []):
            if status and row.get(state_col, '') != status:
                err('F10', tr('任务 {0} 总览状态「{1}」与记录「{2}」不一致', tid, row.get(state_col, ''), status))
            if tier and row.get(tier_col, '') != tier:
                err('F10', tr('任务 {0} 总览档位「{1}」与记录「{2}」不一致', tid, row.get(tier_col, ''), tier))
        stamp = F['supplement_time']
        if any(F[key] in f or F[key] in rec['sections'] for key in ('supplement_time', 'source', 'missing_evidence')):
            if stamp not in f:
                err('F10', tr('任务 {0} 的补记缺「{1}」', tid, stamp))
            elif not valid_stamp(f[stamp]):
                err('F10', tr('任务 {0} 的「{1}」应写成 YYYY-MM-DD 或 YYYY-MM-DD HH:MM', tid, stamp))
            source, missing_text = f.get(F['source'], ''), f.get(F['missing_evidence'], '')
            has_link = bool(LINK.search(source))
            if not has_link and blank(missing_text):
                err('F10', tr('任务 {0} 补记没有可打开的「{1}」链接，也没有「{2}」', tid, F['source'], F['missing_evidence']))
            if has_link:
                _, problems = link_targets(source, rec['path'].parent, root)
                for problem in problems:
                    err('F10', tr('任务 {0} 补记来源：{1}', tid, problem))

    # F2、F4、F11：只查小改动。
    small_recs = {tid: rec for tid, rec in recs.items() if tier_of(rec) == small}
    for tid, group in by_id.items():
        if tid not in recs and any(r.get(tier_col) == small for r in group):
            err('F4', tr('任务 {0} 在总览里是{1}，但没有任务记录', tid, small))
    category_field = F.get('risk_category')
    for tid, rec in small_recs.items():
        if category_field:
            category = rec['fields'].get(category_field, '')
            if category and not blank(category):
                err('F2', tr('任务 {0} 为{1}，但「{2}」登记了风险类别「{3}」；命中 F2 风险类别不得停留在{1}', tid, small, category_field, category))
        if not entries(rec, F['completion_criteria']):
            err('F4', tr('任务 {0} 没有「{1}」', tid, F['completion_criteria']))
        verified = entries(rec, F['verified'])
        if not verified:
            err('F4', tr('任务 {0} 的「{1}」没有条目', tid, F['verified']))
        # 脚本只核对登记最小复现的改前、改后数量，是否为同一个问题由人工事后审计核对。
        mark, before, after = F['repro'], phase['before'], phase['after']
        repro_phases = [
            phase_of(e['head']) for e in verified or []
            if re.sub(r'^[\s。.]+|[\s。.]+$', '', e['fields'].get(mark, '')) == loc['yes']
        ]
        before_count, after_count = repro_phases.count(before), repro_phases.count(after)
        if before_count != after_count:
            err('F4', tr('任务 {0} 登记了「{1}」，{2}、{3}结果须成对，现有{4} {5} 条、{6} {7} 条，是否为同一个问题由人工事后审计核对', tid, mark, before, after, before, before_count, after, after_count))

        for key in ('verified', 'unverified', 'known_issues'):
            if entries(rec, F[key]) is None:
                err('F11', tr('任务 {0} 缺验证结果栏「{1}」', tid, F[key]))
        for number, entry in enumerate(verified or [], 1):
            label = entry['head'][:12] or tr('第 {0} 条', number)
            for key in ('command', 'output'):
                if not entry['fields'].get(F[key]):
                    err('F11', tr('任务 {0} 已验证「{1}」缺「{2}」', tid, label, F[key]))
            full = entry['fields'].get(F['full_output'])
            if not blank(full or ''):
                targets, problems = link_targets(full, entry.get('base', rec['path'].parent), root)
                if not targets and not problems and not LINK.search(full):
                    problems = [tr('不是链接')]
                for problem in problems:
                    err('F11', tr('任务 {0} 已验证「{1}」的「{2}」：{3}', tid, label, F['full_output'], problem))
            cmd = entry['fields'].get(F['command'], '')
            out = entry['fields'].get(F['output'], '')
            mismatch = evidence_sanity_warning(entry['head'], cmd, out)
            if mismatch:
                warnings['F11'].append(tr(
                    '任务 {0} 已验证「{1}」声称浏览器/截图/QA验证（命中：{2}），但「{3}」仅运行静态/隐私检查（{4}），请核对是否贴错命令',
                    tid, label, mismatch, F['command'], cmd[:60],
                ))
        baseline_issue = False
        for entry in entries(rec, F['known_issues']) or []:
            if phase_of(entry['head']) == phase['baseline']:
                baseline_issue = True
            elif entry['fields'].get(F['handling'], '') not in attempts:
                err('F11', tr('任务 {0} 已知问题「{1}」的「{2}」须是{3}之一', tid, entry['head'][:12], F['handling'], tr('、').join(sorted(attempts))))
        if baseline_issue and not any(phase_of(e['head']) == phase['baseline'] for e in verified or []):
            err('F11', tr('任务 {0} 登记了基线问题，「{1}」里没有单列的{2}证据', tid, F['verified'], phase['baseline']))

    # M5：登记栏目齐全；到期仍未处理时报警，延期须写新到期日和延期批准人。
    exc_status = loc['exception_status']

    exception_count = 0
    for tid, rec in recs.items():
        for number, entry in enumerate(entries(rec, F['exceptions']) or [], 1):
            exception_count += 1
            item = entry['fields']
            rule = item.get(F['rule']) or entry.get('rule_default', rec['fields'].get(F['rule']))
            where = tr('任务 {0} 的例外「{1}」', tid, rule or tr('第 {0} 条', number))
            required = ('reason', 'scope', 'due_date', 'approver', 'reply_link', 'exception_status')
            missing = [] if rule else [F['rule']]
            missing.extend(F[key] for key in required if not item.get(F[key]))
            if missing:
                err('M5', tr('{0}缺「{1}」', where, tr('、').join(missing)))
            status = item.get(F['exception_status'], '')
            if status and status not in exc_status.values():
                err('M5', tr('{0}的状态「{1}」须是{2}之一', where, status, tr('、').join(exc_status.values())))
            due = day(item.get(F['due_date']))
            if item.get(F['due_date']) and due is None:
                err('M5', tr('{0}的「{1}」应写成 YYYY-MM-DD', where, F['due_date']))
            link = item.get(F['reply_link'])
            if link:
                targets, problems = link_targets(link, entry.get('base', rec['path'].parent), root)
                if not targets and not problems and not LINK.search(link):
                    problems = [tr('不是链接')]
                for problem in problems:
                    err('M5', tr('{0}的「{1}」：{2}', where, F['reply_link'], problem))
            approver = item.get(F['approver'], tr('未写'))
            if status == exc_status['active'] and due and today > due:
                err('M5报警', tr('{0}已于 {1} 到期，状态仍为「{2}」，批准人 {3}', where, due, status, approver))
            if status == exc_status['deferred']:
                new_due = day(item.get(F['new_due_date']))
                new_approver = item.get(F['new_approver'])
                if new_due is None or not new_approver:
                    err('M5', tr('{0}已延期，须有 YYYY-MM-DD 格式的「{1}」和「{2}」', where, F['new_due_date'], F['new_approver']))
                elif due and new_due <= due:
                    err('M5', tr('{0}的「{1}」须晚于原到期日 {2}', where, F['new_due_date'], due))
                elif today > new_due:
                    err('M5报警', tr('{0}延期后仍已于 {1} 到期，延期批准人 {2}，原批准人 {3}', where, new_due, new_approver, approver))

    counts = {
        'F1': len(recs) - len(absent), 'F2': len(small_recs), 'F4': len(small_recs), 'F9': len(recs),
        'F10': len(recs), 'F11': len(small_recs), 'M5': exception_count, 'M5报警': exception_count,
    }
    skipped = [(tid, tier_of(rec)) for tid, rec in recs.items() if tier_of(rec) != small]
    return errs, counts, skipped, absent, warnings


@localized_cli
def main(argv=None):
    parser = argparse.ArgumentParser(description=tr('只读校验小改动档的任务记录与状态总览'))
    parser.add_argument('project', nargs='?', default='.', help=tr('用户项目目录，默认当前目录'))
    parser.add_argument('--locale', help=tr('locale 文件。默认依次找项目内 piton/locales/zh.json、locales/zh.json，都没有则用套件自带的。缺的键用套件自带的值补上'))
    parser.add_argument('--today', help=tr('按这一天判断例外是否到期（YYYY-MM-DD），默认取系统日期'))
    add_diff_gate_args(parser)
    args = parser.parse_args(argv)
    try:
        today = parse_today(args.today)
    except ValueError:
        parser.error(tr('--today 应写成 YYYY-MM-DD'))
    root = Path(args.project).resolve()
    locale_path, loc = load_locale(root, args.locale, cli=True)
    if loc is None:
        return 2
    try:
        errs, counts, skipped, absent, warnings = check(root, loc, today)
    except KeyError as error:
        print(tr('失败｜locale {0} 缺少键 {1}，请与套件自带的 locales/zh.json 对照补齐', locale_path, error))
        return 2
    diff_result = None
    if args.base:
        diff_result = run_diff_gate(
            root, args.base, code_globs=args.code_glob, allow_untracked=args.allow_untracked,
        )
    for rule, label in LABELS:
        label = tr(label)
        shown = rule.removesuffix('报警')
        if errs[rule]:
            marker = '报警｜{0} {1}' if rule.endswith('报警') else '失败｜{0} {1}'
            print(tr(marker, shown, label))
            for message in errs[rule]:
                print(f'  - {message}')
        else:
            if rule == 'F1' and absent and not counts[rule]:
                continue
            if not counts[rule] and not (rule == 'F1' and absent) and not counts['F9']:
                print(tr('跳过｜{0} {1}（没有适用的记录）', shown, label))
                continue
            detail = tr('检查 {0} 项', counts[rule]) + (tr('，今天按 {0}', today) if rule.endswith('报警') else '')
            if rule == 'F1' and absent:
                detail += tr('，另有 {0} 个新项目任务的档位确认链接未检查', len(absent))
            print(tr('通过｜{0} {1}（{2}）', shown, label, detail))
    for rule, messages in warnings.items():
        print(tr('提醒｜{0} {1}', rule, tr('验证证据一致性提示')))
        for message in messages:
            print(f'  - {message}')
    if diff_result is not None:
        print_diff_gate_result(diff_result)
    for tid, tier in skipped:
        print(tr('跳过｜任务 {0} 档位为「{1}」，F4、F11 只检查小改动', tid, tier or tr('未识别')))
    for message in absent:
        print(tr('缺席｜{0}', message))
    has_err = any(errs[rule] for rule, _ in LABELS) or (diff_result is not None and diff_result['status'] == 'fail')
    return 1 if has_err else 0


if __name__ == '__main__':
    sys.exit(main())
