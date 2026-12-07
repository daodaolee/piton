#!/usr/bin/env python3
'''只读校验小改动档的任务记录与状态总览（F1、F4、F9、F10、F11），并对例外登记做 M5 到期报警。

用法：python3 tooling/check_small_change.py [项目目录] [--locale 文件] [--today YYYY-MM-DD]
项目目录里读 harness/status.md 和 harness/tasks/*.md，栏目名与取值取自 locale。
只查有没有、齐不齐、对不对得上，不判断理由写得好不好。
记录格式：「栏目 = 值」；条目用「- 」开头，条目内的子栏目缩进书写。
「验证结果」「例外登记」也可写成指向别处记录的链接，脚本读所指文件里的同名栏目，条目里的链接按所指文件的位置解析。
'''

import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import date
from pathlib import Path
from urllib.parse import unquote, urlsplit

KIT_ROOT = Path(__file__).resolve().parents[1]
FIELD = re.compile(r'^(\S[^=]*?)\s*=\s*(.*)$')
SUB = re.compile(r'^\s+(\S[^=]*?)\s*=\s*(.*)$')
# 模板占位都含中文说明；只认含中文的尖括号，避免把输出里的 <Response [404]> 当成占位。
PLACEHOLDER = re.compile(r'<[^<>\n]*[一-鿿][^<>\n]*>')
LINK = re.compile(r'\[[^\]]*\]\(\s*(?:<([^<>]*)>|([^\s()]+))\s*\)')
STAMP = re.compile(r'^(\d{4}-\d{2}-\d{2})(?: ([01]\d|2[0-3]):[0-5]\d)?$')
SEPARATOR = re.compile(r':?-{3,}:?')
LABELS = (
    ('F1', '档位与理由'),
    ('F4', '小改动的完成标准与改前改后'),
    ('F9', '任务记录与总览索引'),
    ('F10', '总览与记录一致、补记说明'),
    ('F11', '验证记录'),
    ('M5', '例外登记的栏目与状态'),
    ('M5报警', '例外登记到期未处理'),
)


def parse_record(text, names):
    '''把记录拆成顶层「栏目 = 值」和以栏目名为标题的条目列表。'''
    fields, sections = {}, {}
    current, last = None, None
    for raw in text.splitlines():
        if not raw.strip():
            continue
        if raw.startswith('#'):
            raw = raw.lstrip('#').strip()
            if not raw:
                continue
        if raw[0] not in ' \t-':
            match = FIELD.match(raw)
            if match:
                fields[match.group(1)] = match.group(2).strip()
                current, last = None, (fields, match.group(1))
            else:
                current, last = raw.strip(), None
                sections.setdefault(current, [])
            continue
        if raw[0] == '-':
            if current is None:
                continue
            rest = raw[1:].strip()
            match = FIELD.match(rest)
            if match and match.group(1) in names:
                entry = {'head': '', 'fields': {match.group(1): match.group(2).strip()}}
                last = (entry['fields'], match.group(1))
            else:
                entry, last = {'head': rest, 'fields': {}}, None
            sections[current].append(entry)
            continue
        body = sections.get(current) if current else None
        match = SUB.match(raw)
        if match and body:
            body[-1]['fields'][match.group(1)] = match.group(2).strip()
            last = (body[-1]['fields'], match.group(1))
        elif last:
            target, key = last
            target[key] = (target[key] + ' ' + raw.strip()).strip()
    return {'fields': fields, 'sections': sections}


def parse_table(text):
    header, rows = None, []
    for raw in text.splitlines():
        line = raw.strip()
        if not (line.startswith('|') and line.endswith('|')):
            continue
        cells = [cell.strip() for cell in line[1:-1].split('|')]
        if all(SEPARATOR.fullmatch(cell) for cell in cells):
            continue
        if header is None:
            header = cells
        else:
            rows.append(dict(zip(header, cells)))
    return header or [], rows


def valid_stamp(value):
    '''YYYY-MM-DD 或 YYYY-MM-DD HH:MM，且是真实日期。'''
    match = STAMP.match(value)
    if not match:
        return False
    try:
        date.fromisoformat(match.group(1))
    except ValueError:
        return False
    return True


def link_targets(text, base, root):
    '''返回文本里的相对链接目标与问题；外部链接不核对。'''
    targets, problems = [], []
    for match in LINK.finditer(text):
        dest = unquote((match.group(1) or match.group(2) or '').strip())
        try:
            parts = urlsplit(dest)
            if parts.scheme or parts.netloc or not parts.path:
                continue
            target = (base / parts.path).resolve()
        except (ValueError, OSError):
            problems.append(f'链接 {dest!r} 无法解析')
            continue
        targets.append(target)
        if root != target and root not in target.parents:
            problems.append(f'链接 {dest} 指到项目目录之外')
        elif not target.is_file():
            problems.append(f'链接 {dest} 打不开')
    return targets, problems


def check(root, loc, today):
    F, E = loc['field'], loc['empty']

    def blank(value):
        '''空，或只写了「无」（允许带句号）。'''
        return value.strip(' 。.') in ('', E)
    names = set(F.values())
    tiers = loc['tier']
    small = tiers['small_change']
    tier_names = '、'.join(tiers.values())
    statuses = set(loc['status'].values())
    attempts = set(loc['attempt_status'].values())
    phase = loc['phase']
    errs = defaultdict(list)
    absent = []

    def err(rule, message):
        errs[rule].append(message)

    def load(path):
        try:
            return path.read_bytes().decode('utf-8-sig')
        except (OSError, UnicodeError) as error:
            err('F9', f'{path} 读取失败：{error}')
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
                err(rule, f'任务 {tid} 的「{name}」：{problem}')
            for target in targets:
                if target == rec['path'] or not target.is_file() or (root != target and root not in target.parents):
                    continue
                text = load(target)
                if text is None:
                    continue
                if PLACEHOLDER.search(text):
                    err('F9', f'任务 {tid} 的「{name}」所指的 {target.name} 仍有未填写的占位')
                linked = parse_record(text, names)
                for item in wanted:
                    title = F[item]
                    if title in linked['sections']:
                        rec['sections'].setdefault(title, []).extend(dict(e, base=target.parent) for e in linked['sections'][title])
                    elif title in linked['fields'] and (title == name or title not in rec['fields']):
                        rec['fields'][title] = linked['fields'][title]

    recs = {}
    tasks = root / 'harness' / 'tasks'
    for path in sorted(p for p in tasks.glob('*.md') if p.stem.isdigit()) if tasks.is_dir() else []:
        text = load(path)
        if text is not None:
            recs[path.stem] = dict(path=path.resolve(), text=text, **parse_record(text, names))
    for tid, rec in recs.items():
        follow(tid, rec)

    id_col, tier_col, state_col, link_col = F['task_id'], F['overview_tier'], F['status'], F['overview_link']
    status_file = root / 'harness' / 'status.md'
    rows = []
    if not status_file.is_file():
        err('F9', 'harness/status.md 不存在')
    else:
        text = load(status_file) or ''
        header, table = parse_table(text)
        missing = [c for c in (id_col, tier_col, state_col, link_col) if c not in header]
        if missing:
            err('F9', 'status.md 表头缺少：' + '、'.join(missing))
        else:
            rows = table
        if PLACEHOLDER.search(text):
            err('F9', 'status.md 仍有未填写的占位')
    by_id = defaultdict(list)
    for row in rows:
        by_id[row.get(id_col, '')].append(row)

    # F9：总览行唯一、链接可打开且指向本任务、记录必填栏目齐备。
    for tid, group in by_id.items():
        if len(group) > 1:
            err('F9', f'总览里任务 {tid} 有 {len(group)} 行，应唯一')
    for row in rows:
        tid = row.get(id_col, '')
        targets, problems = link_targets(row.get(link_col, ''), status_file.parent, root)
        if not targets:
            err('F9', f'任务 {tid} 的总览行没有记录链接')
        for problem in problems:
            err('F9', f'任务 {tid} 的总览行：{problem}')
        if not tid.isdigit():
            err('F9', f'总览里的任务编号「{tid}」应为纯数字')
        elif targets and targets[0] != (root / 'harness' / 'tasks' / f'{tid}.md').resolve():
            err('F9', f'任务 {tid} 的总览链接应指向 harness/tasks/{tid}.md')
        rec = next((r for r in recs.values() if targets and r['path'] == targets[0]), None)
        if rec is not None:
            actual = rec['fields'].get(id_col) or '无编号'
            if actual != tid:
                err('F9', f'任务 {tid} 的总览链接指向任务 {actual} 的记录')
    for tid, rec in recs.items():
        own = rec['fields'].get(id_col, '')
        if own != tid:
            err('F9', f'{tid}.md 的「{id_col}」是「{own}」，应与文件名一致')
        if tid not in by_id:
            err('F9', f'任务 {tid} 的记录没有总览行')
        for key in ('tier_rationale', 'status', 'done', 'verification', 'exceptions', 'todo'):
            if not filled(rec, key):
                err('F9', f'任务 {tid} 缺必填栏目「{F[key]}」')
        found = PLACEHOLDER.findall(rec['text'])
        if found:
            err('F9', f'任务 {tid} 仍有未填写的占位：{found[0]}' + (f' 等 {len(found)} 处' if len(found) > 1 else ''))

    # F1：档位与理由非空，且以档位名开头。
    for tid, rec in recs.items():
        name = F['tier_rationale']
        value = rec['fields'].get(name)
        tier = tier_of(rec)
        if tier == tiers['project']:
            absent.append(f'F1 任务 {tid} 是{tier}，档位确认链接本脚本未检查')
        if value is None:
            if name in rec['sections']:
                err('F1', f'任务 {tid} 的「{name}」须写成单行「{name} = 档位。理由」')
            continue
        if not value:
            err('F1', f'任务 {tid} 的「{name}」为空')
        elif tier is None:
            err('F1', f'任务 {tid} 的「{name}」须以「{tier_names}」之一开头')
        elif not value[len(tier):].strip(' 。.，,：:；;、'):
            err('F1', f'任务 {tid} 的「{name}」只有档位，没有理由')

    # F10：状态在表内，总览与记录一致，补记有时间与来源或缺失说明。
    for tid, rec in recs.items():
        f = rec['fields']
        status, tier = f.get(F['status'], ''), tier_of(rec)
        if status and status not in statuses:
            err('F10', f'任务 {tid} 的状态「{status}」不在状态表内')
        for row in by_id.get(tid, []):
            if status and row.get(state_col, '') != status:
                err('F10', f'任务 {tid} 总览状态「{row.get(state_col, "")}」与记录「{status}」不一致')
            if tier and row.get(tier_col, '') != tier:
                err('F10', f'任务 {tid} 总览档位「{row.get(tier_col, "")}」与记录「{tier}」不一致')
        if F['supplement_time'] in f:
            if not valid_stamp(f[F['supplement_time']]):
                err('F10', f'任务 {tid} 的「{F["supplement_time"]}」应写成 YYYY-MM-DD 或 YYYY-MM-DD HH:MM')
            source, missing_text = f.get(F['source'], ''), f.get(F['missing_evidence'], '')
            has_link = bool(LINK.search(source))
            if not has_link and blank(missing_text):
                err('F10', f'任务 {tid} 补记没有可打开的「{F["source"]}」链接，也没有「{F["missing_evidence"]}」')
            if has_link:
                _, problems = link_targets(source, rec['path'].parent, root)
                for problem in problems:
                    err('F10', f'任务 {tid} 补记来源：{problem}')

    # F4、F11：只查小改动。
    small_recs = {tid: rec for tid, rec in recs.items() if tier_of(rec) == small}
    for tid, group in by_id.items():
        if tid not in recs and any(r.get(tier_col) == small for r in group):
            err('F4', f'任务 {tid} 在总览里是{small}，但没有任务记录')
    for tid, rec in small_recs.items():
        if not entries(rec, F['completion_criteria']):
            err('F4', f'任务 {tid} 没有「{F["completion_criteria"]}」')
        verified = entries(rec, F['verified'])
        if not verified:
            err('F4', f'任务 {tid} 的「{F["verified"]}」没有条目')
        # 只对登记了「最小复现」的条目要求改前改后成对；其余验证只要有命令和输出（F11）。
        mark, before, after = F['repro'], phase['before'], phase['after']
        repro = [e for e in verified or [] if e['fields'].get(mark) == loc['yes']]
        phases = {phase_of(e['head']) for e in repro}
        if repro and not {before, after} <= phases:
            have = [x for x in (before, after) if x in phases]
            err('F4', f'任务 {tid} 登记了「{mark}」，{before}、{after}结果须成对，' + (f'现在只有「{have[0]}」' if have else f'现在没有标明{before}或{after}的条目'))

        for key in ('verified', 'unverified', 'known_issues'):
            if entries(rec, F[key]) is None:
                err('F11', f'任务 {tid} 缺验证结果栏「{F[key]}」')
        for number, entry in enumerate(verified or [], 1):
            label = entry['head'][:12] or f'第 {number} 条'
            for key in ('command', 'output'):
                if not entry['fields'].get(F[key]):
                    err('F11', f'任务 {tid} 已验证「{label}」缺「{F[key]}」')
            full = entry['fields'].get(F['full_output'])
            if full is not None:
                targets, problems = link_targets(full, entry.get('base', rec['path'].parent), root)
                if not targets and not problems and not LINK.search(full):
                    problems = ['不是链接']
                for problem in problems:
                    err('F11', f'任务 {tid} 已验证「{label}」的「{F["full_output"]}」：{problem}')
        baseline_issue = False
        for entry in entries(rec, F['known_issues']) or []:
            if phase_of(entry['head']) == phase['baseline']:
                baseline_issue = True
            elif entry['fields'].get(F['handling'], '') not in attempts:
                err('F11', f'任务 {tid} 已知问题「{entry["head"][:12]}」的「{F["handling"]}」须是{"、".join(sorted(attempts))}之一')
        if baseline_issue and not any(phase_of(e['head']) == phase['baseline'] for e in verified or []):
            err('F11', f'任务 {tid} 登记了基线问题，「{F["verified"]}」里没有单列的{phase["baseline"]}证据')

    # M5：登记栏目齐全；到期仍未处理时报警，延期须写新到期日和延期批准人。
    exc_status = loc['exception_status']
    iso = re.compile(r'\d{4}-\d{2}-\d{2}')

    def day(value):
        if not iso.fullmatch(value or ''):
            return None
        try:
            return date.fromisoformat(value)
        except ValueError:
            return None

    exception_count = 0
    for tid, rec in recs.items():
        for number, entry in enumerate(entries(rec, F['exceptions']) or [], 1):
            exception_count += 1
            item = entry['fields']
            rule = item.get(F['rule']) or f'第 {number} 条'
            where = f'任务 {tid} 的例外「{rule}」'
            required = ('rule', 'reason', 'scope', 'due_date', 'approver', 'reply_link', 'exception_status')
            missing = [F[key] for key in required if not item.get(F[key])]
            if missing:
                err('M5', f'{where}缺「{"、".join(missing)}」')
            status = item.get(F['exception_status'], '')
            if status and status not in exc_status.values():
                err('M5', f'{where}的状态「{status}」须是{"、".join(exc_status.values())}之一')
            due = day(item.get(F['due_date']))
            if item.get(F['due_date']) and due is None:
                err('M5', f'{where}的「{F["due_date"]}」应写成 YYYY-MM-DD')
            link = item.get(F['reply_link'])
            if link:
                targets, problems = link_targets(link, entry.get('base', rec['path'].parent), root)
                if not targets and not problems and not LINK.search(link):
                    problems = ['不是链接']
                for problem in problems:
                    err('M5', f'{where}的「{F["reply_link"]}」：{problem}')
            approver = item.get(F['approver'], '未写')
            if status == exc_status['active'] and due and today > due:
                err('M5报警', f'{where}已于 {due} 到期，状态仍为「{status}」，批准人 {approver}')
            if status == exc_status['deferred']:
                new_due = day(item.get(F['new_due_date']))
                new_approver = item.get(F['new_approver'])
                if new_due is None or not new_approver:
                    err('M5', f'{where}已延期，须有 YYYY-MM-DD 格式的「{F["new_due_date"]}」和「{F["new_approver"]}」')
                elif due and new_due <= due:
                    err('M5', f'{where}的「{F["new_due_date"]}」须晚于原到期日 {due}')
                elif today > new_due:
                    err('M5报警', f'{where}延期后仍已于 {new_due} 到期，延期批准人 {new_approver}，原批准人 {approver}')

    counts = {
        'F1': len(recs), 'F4': len(small_recs), 'F9': len(recs), 'F10': len(recs), 'F11': len(small_recs),
        'M5': exception_count, 'M5报警': exception_count,
    }
    skipped = [(tid, tier_of(rec)) for tid, rec in recs.items() if tier_of(rec) != small]
    return errs, counts, skipped, absent


def main(argv=None):
    parser = argparse.ArgumentParser(description='只读校验小改动档的任务记录与状态总览')
    parser.add_argument('project', nargs='?', default='.', help='用户项目目录，默认当前目录')
    parser.add_argument('--locale', help='locale 文件；默认依次找项目内 harness/locales/zh.json、locales/zh.json，都没有则用套件自带的')
    parser.add_argument('--today', help='按这一天判断例外是否到期（YYYY-MM-DD），默认取系统日期')
    args = parser.parse_args(argv)
    try:
        today = date.fromisoformat(args.today) if args.today else date.today()
    except ValueError:
        parser.error('--today 应写成 YYYY-MM-DD')
    root = Path(args.project).resolve()
    if args.locale:
        locale_path = Path(args.locale)
    else:
        candidates = (root / 'harness' / 'locales' / 'zh.json', root / 'locales' / 'zh.json')
        locale_path = next((c for c in candidates if c.is_file()), KIT_ROOT / 'locales' / 'zh.json')
    try:
        loc = json.loads(locale_path.read_bytes().decode('utf-8-sig'))
    except (OSError, UnicodeError, ValueError) as error:
        print(f'失败｜locale {locale_path} 无法读取：{error!r}')
        return 2
    try:
        errs, counts, skipped, absent = check(root, loc, today)
    except KeyError as error:
        print(f'失败｜locale {locale_path} 缺少键 {error}，请与套件自带的 locales/zh.json 对照补齐')
        return 2
    for rule, label in LABELS:
        shown = rule.removesuffix('报警')
        if errs[rule]:
            print(f'{"报警" if rule.endswith("报警") else "失败"}｜{shown} {label}')
            for message in errs[rule]:
                print(f'  - {message}')
        else:
            detail = f'检查 {counts[rule]} 项' + (f'，今天按 {today}' if rule.endswith('报警') else '')
            print(f'通过｜{shown} {label}（{detail}）')
    for tid, tier in skipped:
        print(f'跳过｜任务 {tid} 档位为「{tier or "未识别"}」，F4、F11 只检查小改动')
    for message in absent:
        print(f'缺席｜{message}')
    return 1 if any(errs[rule] for rule, _ in LABELS) else 0


if __name__ == '__main__':
    sys.exit(main())
