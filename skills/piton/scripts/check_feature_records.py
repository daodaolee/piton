#!/usr/bin/env python3
'''只读校验新功能档与新项目档的确认、评审、小闭环记录（F3、F7、F8、F12、F14、F15、F16、F21，顺带 F1、C12），
并含各档共用的索引、状态与验证检查（F9、F10、F11）。

用法：python3 tooling/check_feature_records.py [项目目录] [--locale 文件] [--today YYYY-MM-DD]
项目目录里读 piton/status.md、piton/tasks/<编号>.md 及其链接到的确认、规格、场景、送审、评审、验证、小闭环记录。
栏目名与取值取自 locale。只查有没有、齐不齐、对不对得上、链接能否定位，不判断内容写得好不好。
按当前状态执行：未走到的确认、送审、结论、交付记录不要求提前填写。
有歧义的判据按宪法 M1 输出「缺席」，不判通过也不判失败。
记录格式：「栏目 = 值」；条目用「- 」开头，条目内的子栏目缩进书写；引用材料写成「- [材料名](相对路径#片段)，版本」。
'''

import argparse
import re
import sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

if __package__:
    from .diff_gate import add_diff_gate_args, print_diff_gate_result, run_diff_gate
    from .messages import localized_cli, tr
    from .record_io import (
        LINK, PLACEHOLDER, current_tier, entry_refs, evidence_sanity_warning, link_targets,
        load_locale, locate_entry, locate_markdown_heading, parse_record, parse_today,
        read_status, read_tasks, ref_items, tier_prefix, valid_stamp,
    )
else:
    from diff_gate import add_diff_gate_args, print_diff_gate_result, run_diff_gate
    from messages import localized_cli, tr
    from record_io import (
        LINK, PLACEHOLDER, current_tier, entry_refs, evidence_sanity_warning, link_targets,
        load_locale, locate_entry, locate_markdown_heading, parse_record, parse_today,
        read_status, read_tasks, ref_items, tier_prefix, valid_stamp,
    )

LABELS = (
    ('F9', '任务记录与总览索引'),
    ('F10', '总览与记录状态一致、补记说明'),
    ('F11', '验证记录'),
    ('F1', '新项目档位确认链接'),
    ('F3', '重判记录与当前档位'),
    ('F7', '规格增量与行为场景的确认引用'),
    ('C12', '规格变更标注'),
    ('F8', '项目确认点的材料与答复'),
    ('F12', '等待项与关口状态'),
    ('F14', '确认变更的入口与逐份关联'),
    ('F15', '送审输入与版本标识'),
    ('F16', '评审结论与问题处置'),
    ('F21', '主线目标与小闭环'),
)


def clean(value):
    return (value or '').strip(' 。.，,：:；;、\t')


class Context:
    '''一次检查用到的项目目录、locale、已读记录与累计结果。'''

    def __init__(self, root, loc, today, *, gate_tiers=None, verify_tiers=None):
        self.root, self.loc, self.today = root, loc, today
        self.gate_tiers = set(gate_tiers) if gate_tiers is not None else None
        self.verify_tiers = set(verify_tiers) if verify_tiers is not None else None
        self.F, self.E = loc['field'], loc['empty']
        self.tiers = loc['tier']
        self.names = set(self.F.values())
        self.log_fields = {self.F['command'], self.F['output']}
        self.errs = defaultdict(list)
        self.warnings = defaultdict(list)
        self.absent = []
        self.counts = Counter()
        self.waived_gates = set()
        self.f21_delta_tasks = set()
        self.docs = {}
        self.doc_lines = {}
        self.doc_texts = {}
        self.gates = {}
        self.verification = {}
        self.spec_seen = set()
        self.overview_tiers_checked = set()
        self.recs, problems = read_tasks(root, self.names, self.log_fields)
        for problem in problems:
            self.err('F9', problem)
        self.header, rows, self.status_problem, self.status_text = read_status(root)
        columns = (self.F['task_id'], self.F['overview_tier'], self.F['status'], self.F['overview_link'])
        self.rows = rows if all(c in self.header for c in columns) else []
        self.by_id = defaultdict(list)
        for row in self.rows:
            self.by_id[row.get(self.F['task_id'], '')].append(row)

    def err(self, rule, message):
        self.errs[rule].append(message)

    def warn(self, rule, message):
        self.warnings[rule].append(message)

    def miss(self, rule, message):
        self.absent.append(f'{rule} {message}')

    def blank(self, value):
        '''空，或只写了「无」（允许带句号）。'''
        return (value or '').strip(' 。.') in ('', self.E)

    def inside(self, path):
        return path == self.root or self.root in path.parents

    def rel(self, path):
        try:
            return str(path.relative_to(self.root))
        except ValueError:
            return str(path)

    def doc(self, path, rule='F9'):
        '''读并解析一份记录，带上 path；读不了时记错并返回 None。'''
        if path not in self.docs:
            try:
                text = path.read_bytes().decode('utf-8-sig')
            except (OSError, UnicodeError) as error:
                self.err(rule, tr('{0} 读取失败：{1}', self.rel(path), error))
                self.docs[path] = None
            else:
                self.docs[path] = dict(parse_record(text, self.names, self.log_fields), path=path)
                self.doc_lines[path] = text.splitlines()
                self.doc_texts[path] = text
        return self.docs[path]

    def entries(self, rec, name):
        '''None 表示栏目缺失，空列表表示写了「无」或没有条目。'''
        if name in rec['sections']:
            return [e for e in rec['sections'][name] if not self.blank(e['head']) or e['fields']]
        if name in rec['fields']:
            value = rec['fields'][name]
            return [] if self.blank(value) else [{'head': value, 'fields': {}}]
        return None

    def state(self, rec):
        return rec['fields'].get(self.F['status'], '')

    def stage(self, rec):
        '''已走到送审及之后。'''
        status = self.loc['status']
        return self.state(rec) in {status[k] for k in ('pending_review', 'unfinished', 'delivered')}

    def tier(self, rec):
        return current_tier(rec, self.loc)

    def initial_tier(self, rec):
        return tier_prefix(rec['fields'].get(self.F['tier_rationale'], ''), self.tiers)

    def reassessments(self, rec):
        return [e for e in self.entries(rec, self.F['reassessments']) or [] if e['fields'] or not self.blank(e['head'])]

    def refs_of(self, rec, name):
        return entry_refs('\n'.join(ref_items(rec, name)), rec['path'].parent, self.root)

    def linked_docs(self, rec, name, rule):
        '''栏目里链接到的本项目内记录，已解析。'''
        found = []
        for ref in self.refs_of(rec, name):
            if ref['problem']:
                self.err(rule, tr('{0} 的「{1}」：{2}', self.rel(rec['path']), name, ref['problem']))
                continue
            target = ref['target']
            if target is not None and target != rec['path']:
                doc = self.doc(target, rule)
                if doc is not None:
                    found.append(doc)
        return found

    def verification_docs(self, rec):
        key = rec['path']
        if key not in self.verification:
            self.verification[key] = [rec] + self.linked_docs(rec, self.F['verification'], 'F11')
        return self.verification[key]

    def section_fields(self, rec, name):
        '''各份入口里某小节下各条目的子栏目；只有标题的条目给空字典，让缺栏目能被发现。'''
        return [e['fields'] for d in self.verification_docs(rec) for e in d['sections'].get(name, [])
                if e['fields'] or not self.blank(e['head'])]

    def closing_value(self, rec, section, key):
        '''收尾节里的某个子栏目，返回 (值, 所在文件)；链接要按所在文件解析。'''
        for doc in self.verification_docs(rec):
            for entry in doc['sections'].get(section, []):
                if entry['fields'].get(key):
                    return entry['fields'][key], doc['path']
        for doc in self.verification_docs(rec):
            if doc['fields'].get(key):
                return doc['fields'][key], doc['path']
        return '', rec['path']

    def gate_files(self, tid, rec):
        '''任务「确认记录」链接到的确认文件，及链接问题。'''
        if tid not in self.gates:
            files, problems, seen = [], [], set()
            for ref in self.refs_of(rec, self.F['confirmation_record']):
                target = ref['target']
                if ref['problem'] or target is None:
                    problems.append(ref['problem'] or tr('链接 {0} 不是本地记录，无法定位', f"{ref['dest']!r}"))
                elif target not in seen:
                    seen.add(target)
                    doc = self.doc(target, 'F12')
                    if doc is not None:
                        files.append(dict(ref=ref, path=target, doc=doc))
            self.gates[tid] = (files, problems)
        return self.gates[tid]

    def link_ok(self, ref, rule, where):
        '''答复、复核这类允许外部链接的入口：本地要能打开，外部只记缺席。'''
        if ref['problem']:
            self.err(rule, f'{where}：{ref["problem"]}')
            return None
        if ref['target'] is None:
            if ref['kind'] == 'external':
                self.miss(rule, tr('{0}的链接 {1} 是外部链接，本脚本不联网核对', where, ref['dest']))
                return 'external'
            self.err(rule, tr('{0}：链接 {1} 无法定位', where, f"{ref['dest']!r}"))
            return None
        return 'local'

    def local_target(self, ref, rule, where):
        '''材料这类必须是本地记录的入口。'''
        if ref['problem']:
            self.err(rule, f'{where}：{ref["problem"]}')
            return None
        if ref['target'] is None:
            self.err(rule, tr('{0}：链接 {1} 不是本地记录，无法定位', where, f"{ref['dest']!r}"))
            return None
        return ref['target']

    def locate(self, doc, fragment, rule, where):
        if fragment and not locate_entry(doc, fragment):
            self.err(rule, tr('{0}：在 {1} 里找不到条目「{2}」', where, self.rel(doc['path']), fragment))
            return False
        return True


def questions(ctx, doc):
    '''所问事项下的条目，以 Q<n> 定位。'''
    found = []
    for entry in ctx.entries(doc, ctx.F['question']) or []:
        match = re.match(r'\s*(Q\d+)(?!\d)', entry['head'])
        found.append(dict(id=match.group(1) if match else None, head=entry['head'], fields=entry['fields']))
    return found


def answered(ctx, question):
    fields = question['fields']
    return (fields.get(ctx.F['source_type']) == ctx.loc['source_type']['human_reply']
            and bool(LINK.search(fields.get(ctx.F['reply_link'], ''))))


def check_reply_links(ctx, doc, question, rule, where):
    name = ctx.F['reply_link']
    label = tr('{0}的「{1}」', where, name)
    for ref in entry_refs(question['fields'].get(name, ''), doc['path'].parent, ctx.root):
        if ctx.link_ok(ref, rule, label) == 'local':
            target = ctx.doc(ref['target'], rule)
            if target is not None:
                ctx.locate(target, ref['fragment'], rule, label)


def gate_value(ctx, doc):
    return clean(doc['fields'].get(ctx.F['current_gate'], ''))


# ---- 各档共用：F9、F10、F11 ----

def check_index(ctx):
    '''F9：总览行唯一，链接指向同编号任务，六项必填栏目齐备。'''
    F = ctx.F
    id_col, tier_col, state_col, link_col = F['task_id'], F['overview_tier'], F['status'], F['overview_link']
    status_file = ctx.root / 'piton' / 'status.md'
    if ctx.status_problem:
        ctx.err('F9', ctx.status_problem)
    else:
        missing = [c for c in (id_col, tier_col, state_col, link_col) if c not in ctx.header]
        if missing:
            ctx.err('F9', tr('status.md 表头缺少：') + tr('、').join(missing))
        if PLACEHOLDER.search(ctx.status_text):
            ctx.err('F9', tr('status.md 仍有未填写的占位'))
    for tid, group in ctx.by_id.items():
        if len(group) > 1:
            ctx.err('F9', tr('总览里任务 {0} 有 {1} 行，应唯一', tid, len(group)))
    for row in ctx.rows:
        tid = row.get(id_col, '')
        targets, problems = link_targets(row.get(link_col, ''), status_file.parent, ctx.root)
        if not targets:
            ctx.err('F9', tr('任务 {0} 的总览行没有记录链接', tid))
        for problem in problems:
            ctx.err('F9', tr('任务 {0} 的总览行：{1}', tid, problem))
        if not tid.isdigit():
            ctx.err('F9', tr('总览里的任务编号「{0}」应为纯数字', tid))
        elif targets and targets[0] != (ctx.root / 'piton' / 'tasks' / f'{tid}.md').resolve():
            ctx.err('F9', tr('任务 {0} 的总览链接应指向 piton/tasks/{1}.md', tid, tid))
        rec = next((r for r in ctx.recs.values() if targets and r['path'] == targets[0]), None)
        if rec is not None:
            actual = rec['fields'].get(id_col) or tr('无编号')
            if actual != tid:
                ctx.err('F9', tr('任务 {0} 的总览链接指向任务 {1} 的记录', tid, actual))
    shared = defaultdict(set)
    for tid, rec in ctx.recs.items():
        own = rec['fields'].get(id_col, '')
        if own != tid:
            ctx.err('F9', tr('{0}.md 的「{1}」是「{2}」，应与文件名一致', tid, id_col, own))
        if tid not in ctx.by_id:
            ctx.err('F9', tr('任务 {0} 的记录没有总览行', tid))
        for key in ('tier_rationale', 'status', 'done', 'verification', 'exceptions', 'todo'):
            name = F[key]
            filled = rec['fields'].get(name) or rec['sections'].get(name) or (
                key == 'verification' and (F['verified'] in rec['sections'] or F['verified'] in rec['fields']))
            if not filled:
                ctx.err('F9', tr('任务 {0} 缺必填栏目「{1}」', tid, name))
        found = list(rec['placeholders'])
        for linked in ctx.verification_docs(rec)[1:]:
            if linked['placeholders']:
                ctx.err('F9', tr('任务 {0} 的「{1}」所指的 {2} 仍有未填写的占位', tid, F['verification'], linked['path'].name))
            shared[linked['path']].add(tid)
        if found:
            ctx.err('F9', tr('任务 {0} 仍有未填写的占位：{1}', tid, found[0]) + (tr(' 等 {0} 处', len(found)) if len(found) > 1 else ''))
    for target, tids in shared.items():
        if len(tids) > 1:
            ctx.err('F9', tr('任务 {0} 的「{1}」共用入口文件 {2}，每个任务须各用一个文件', tr('、').join(sorted(tids)), F['verification'], ctx.rel(target)))
    ctx.counts['F9'] = len(ctx.recs)


def check_overview_tier(ctx, tid, latest):
    '''F10：总览档位有效，且与任务当前档位一致。F3 复用，错误只报一次。'''
    if tid in ctx.overview_tiers_checked:
        return
    ctx.overview_tiers_checked.add(tid)
    for row in ctx.by_id.get(tid, []):
        value = row.get(ctx.F['overview_tier'], '')
        if value not in ctx.tiers.values():
            ctx.err('F10', tr('任务 {0} 总览档位「{1}」不是档位名之一', tid, value))
        elif latest is None:
            ctx.err('F10', tr('任务 {0} 无法取得当前档位，与总览档位「{1}」无从核对', tid, value))
        elif value != latest:
            ctx.err('F10', tr('任务 {0} 总览档位「{1}」与当前档位「{2}」不一致', tid, value, latest))


def check_status_sync(ctx):
    '''F10：状态在表内，总览与记录一致，补记有时间与来源或缺失说明。'''
    F = ctx.F
    state_col = F['status']
    statuses = set(ctx.loc['status'].values())
    for tid, rec in ctx.recs.items():
        fields = rec['fields']
        state = ctx.state(rec)
        if state and state not in statuses:
            ctx.err('F10', tr('任务 {0} 的状态「{1}」不在状态表内', tid, state))
        for row in ctx.by_id.get(tid, []):
            if state and row.get(state_col, '') != state:
                ctx.err('F10', tr('任务 {0} 总览状态「{1}」与记录「{2}」不一致', tid, row.get(state_col, ''), state))
        check_overview_tier(ctx, tid, ctx.tier(rec))
        stamp = F['supplement_time']
        if any(F[k] in fields or F[k] in rec['sections'] for k in ('supplement_time', 'source', 'missing_evidence')):
            if stamp not in fields:
                ctx.err('F10', tr('任务 {0} 的补记缺「{1}」', tid, stamp))
            elif not valid_stamp(fields[stamp]):
                ctx.err('F10', tr('任务 {0} 的「{1}」应写成 YYYY-MM-DD 或 YYYY-MM-DD HH:MM', tid, stamp))
            source, lacking = fields.get(F['source'], ''), fields.get(F['missing_evidence'], '')
            has_link = bool(LINK.search(source))
            if not has_link and ctx.blank(lacking):
                ctx.err('F10', tr('任务 {0} 补记没有可打开的「{1}」链接，也没有「{2}」', tid, F['source'], F['missing_evidence']))
            if has_link:
                _, problems = link_targets(source, rec['path'].parent, ctx.root)
                for problem in problems:
                    ctx.err('F10', tr('任务 {0} 补记来源：{1}', tid, problem))
    ctx.counts['F10'] = len(ctx.recs)


def verification_entry_problems(ctx, fields, base):
    '''F11 已验证条目的命令、输出和完整输出链接判据。'''
    F = ctx.F
    for key in ('command', 'output'):
        value = fields.get(F[key], '')
        if ctx.blank(value) or PLACEHOLDER.fullmatch(value.strip()):
            yield tr('缺「{0}」', F[key])
    full = fields.get(F['full_output'])
    if not ctx.blank(full or ''):
        targets, problems = link_targets(full, base, ctx.root)
        if not targets and not problems and not LINK.search(full):
            problems = [tr('不是链接')]
        for problem in problems:
            yield tr('的「{0}」：{1}', F['full_output'], problem)


def check_verification(ctx):
    '''F11：验证命令、关键输出、长日志入口、失败尝试处理状态；小改动档由 check_small_change.py 检查。'''
    F, phase = ctx.F, ctx.loc['phase']
    attempts = set(ctx.loc['attempt_status'].values())
    small = ctx.tiers['small_change']

    def phase_of(head):
        return next((label for label in phase.values() if head.startswith(label)), None)

    for tid, rec in ctx.recs.items():
        tier = ctx.tier(rec)
        if tier is None or tier == small:
            continue
        if ctx.verify_tiers is not None and tier not in ctx.verify_tiers:
            continue
        sections = {}
        for key in ('verified', 'unverified', 'known_issues'):
            name, items, found = F[key], [], False
            for doc in ctx.verification_docs(rec):
                base = doc['path'].parent
                if name in doc['sections']:
                    found = True
                    items.extend(dict(e, base=base) for e in doc['sections'][name] if not ctx.blank(e['head']) or e['fields'])
                elif name in doc['fields']:
                    found = True
                    if not ctx.blank(doc['fields'][name]):
                        items.append({'head': doc['fields'][name], 'fields': {}, 'base': base})
            sections[key] = items if found else None
        if ctx.stage(rec) or any(sections.values()):
            ctx.counts['F11'] += 1
        if ctx.stage(rec):
            for key in ('verified', 'unverified', 'known_issues'):
                if sections[key] is None:
                    ctx.err('F11', tr('任务 {0} 缺验证结果栏「{1}」', tid, F[key]))
            if not sections['verified']:
                ctx.err('F11', tr('任务 {0} 已是{1}，「{2}」没有条目', tid, ctx.state(rec), F['verified']))
        for number, entry in enumerate(sections['verified'] or [], 1):
            label = entry['head'][:12] or tr('第 {0} 条', number)
            for problem in verification_entry_problems(ctx, entry['fields'], entry['base']):
                ctx.err('F11', tr('任务 {0} 已验证「{1}」{2}', tid, label, problem))
            cmd = entry['fields'].get(F['command'], '')
            out = entry['fields'].get(F['output'], '')
            mismatch = evidence_sanity_warning(entry['head'], cmd, out)
            if mismatch:
                ctx.warn('F11', tr(
                    '任务 {0} 已验证「{1}」声称浏览器/截图/QA验证（命中：{2}），但「{3}」仅运行静态/隐私检查（{4}），请核对是否贴错命令',
                    tid, label, mismatch, F['command'], cmd[:60],
                ))
        baseline = False
        for entry in sections['known_issues'] or []:
            if phase_of(entry['head']) == phase['baseline']:
                baseline = True
            elif entry['fields'].get(F['handling'], '') not in attempts:
                ctx.err('F11', tr('任务 {0} 已知问题「{1}」的「{2}」须是{3}之一', tid, entry['head'][:12], F['handling'], tr('、').join(sorted(attempts))))
        if baseline and not any(phase_of(e['head']) == phase['baseline'] for e in sections['verified'] or []):
            ctx.err('F11', tr('任务 {0} 登记了基线问题，「{1}」里没有单列的{2}证据', tid, F['verified'], phase['baseline']))


# ---- F3 ----

def check_reassessment(ctx):
    '''F3：各次重判有前后档、证据和剩余步骤；最新当前档位与总览、交付检查记录一致。'''
    F, tier_col = ctx.F, ctx.F['overview_tier']
    delivery_check = F['delivery_check']
    single_line = re.compile(rf'^{re.escape(delivery_check)}\s*[:：]')
    required = ('discovered_at', 'original_tier', 'reassessment_evidence', 'overview_tier', 'remaining_steps')
    for tid, rec in ctx.recs.items():
        ctx.counts['F3'] += 1
        for number, entry in enumerate(ctx.reassessments(rec), 1):
            fields, where = entry['fields'], tr('任务 {0} 的重判记录第 {1} 条', tid, number)
            missing = [F[k] for k in required if not fields.get(F[k])]
            if missing:
                ctx.err('F3', tr('{0}缺「{1}」', where, tr('、').join(missing)))
            for key in ('original_tier', 'overview_tier'):
                value = fields.get(F[key])
                if value and tier_prefix(value, ctx.tiers) is None:
                    ctx.err('F3', tr('{0}的「{1}」须以「{2}」之一开头', where, F[key], tr('、').join(ctx.tiers.values())))
        latest = ctx.tier(rec)
        check_overview_tier(ctx, tid, latest)
        for doc in ctx.verification_docs(rec):
            labels = [*doc['fields'], *doc['sections']]
            labels.extend(entry['head'] for entries in doc['sections'].values() for entry in entries)
            if any(single_line.match(label) for label in labels):
                ctx.miss('F3', tr('任务 {0} 的 {1} 使用「{2}」单行范式，当前档位的机器可读写法未约定', tid, ctx.rel(doc['path']), delivery_check))
        if latest is None:
            ctx.err('F3', tr('任务 {0} 无法取得当前档位：最新的重判条目缺有效的「{1}」，或没有重判时「{2}」未以档位名开头', tid, tier_col, F['tier_rationale']))
            continue
        for number, fields in enumerate(ctx.section_fields(rec, delivery_check), 1):
            value = fields.get(tier_col)
            if not value:
                ctx.err('F3', tr('任务 {0} 交付检查记录第 {1} 条缺「{2}」', tid, number, tier_col))
            elif tier_prefix(value, ctx.tiers) != latest:
                ctx.err('F3', tr('任务 {0} 交付检查记录的「{1}」{2} 与当前档位「{3}」不一致', tid, tier_col, f'{value!r}', latest))


# ---- F7、C12 ----

def check_spec_change(ctx, path, doc):
    '''C12：规格材料带「增量」或「方向变更」标注，每份只查一次。'''
    if path in ctx.spec_seen:
        return
    ctx.spec_seen.add(path)
    ctx.counts['C12'] += 1
    name, values = ctx.F['specification_change'], ctx.loc['specification_change']
    value = doc['fields'].get(name, '')
    where = tr('{0} 的「{1}」', ctx.rel(path), name)
    if not value:
        ctx.err('C12', tr('{0}缺失', where))
    elif not any(value.startswith(v) for v in values.values()):
        ctx.err('C12', tr('{0}须以「{1}」之一开头，现为 {2}', where, tr('、').join(values.values()), f'{value[:20]!r}'))


def material_kind(ctx, path):
    names = ctx.loc['path']
    for kind in ('specification', 'scenarios', 'intent', 'prd'):
        if path.name == names[kind]:
            return kind
    return None


def check_canonical_links(ctx, rule, where, doc, field_key, *, tid=None):
    '''核对薄指针（权威规格 / 验收场景）指向的本地文件存在、非空、非自指且片段可定位。'''
    name = ctx.F[field_key]
    raw_items = [item for item in ref_items(doc, name) if not ctx.blank(item)]
    if not raw_items:
        return False
    refs = entry_refs('\n'.join(raw_items), doc['path'].parent, ctx.root)
    label = tr('{0}的「{1}」', where, name)
    if not refs:
        ctx.err(rule, tr('{0}没有可解析的链接', label))
        return False
    ok = True
    task_dir = (ctx.root / 'piton' / 'tasks' / tid).resolve() if tid is not None else None
    same_task_stubs = (
        {task_dir / ctx.loc['path']['specification'], task_dir / ctx.loc['path']['scenarios']}
        if task_dir is not None else set()
    )
    for ref in refs:
        target = ctx.local_target(ref, rule, label)
        if target is None:
            ok = False
            continue
        if target == doc['path']:
            ctx.err(rule, tr('{0}不得指向自身', label))
            ok = False
            continue
        if field_key == 'canonical_spec' and target in same_task_stubs:
            ctx.err(rule, tr('{0}须指向外部权威规格，不得指向本任务的 {1}', label, target.name))
            ok = False
            continue
        tdoc = ctx.doc(target, rule)
        if tdoc is None:
            ok = False
            continue
        if any(not ctx.blank(item) for item in ref_items(tdoc, ctx.F['canonical_spec'])):
            ctx.err(rule, tr('{0}指向的 {1} 仍是薄指针，须直接指向最终权威规格', label, ctx.rel(target)))
            ok = False
            continue
        raw_text = ctx.doc_texts.get(target, '')
        if not raw_text.strip():
            ctx.err(rule, tr('{0}：{1} 是空文件', label, ctx.rel(target)))
            ok = False
            continue
        if ref['fragment'] and not (locate_entry(tdoc, ref['fragment']) or locate_markdown_heading(raw_text, ref['fragment'])):
            ctx.err(rule, tr('{0}：在 {1} 里找不到条目「{2}」', label, ctx.rel(target), ref['fragment']))
            ok = False
    return ok


def check_material_refs(ctx, rule, where, doc, tid, need_declared=('specification', 'scenarios')):
    '''逐份核对确认文件「材料版本」下的引用：能打开、片段能定位、所列版本与目标「材料版本」一致。'''
    F = ctx.F
    kinds = set()
    refs = ctx.refs_of(doc, F['material_version'])
    if not refs:
        ctx.err(rule, tr('{0}的「{1}」下没有材料链接', where, F['material_version']))
    for ref in refs:
        label = tr('{0}引用「{1}」', where, ref['label'])
        target = ctx.local_target(ref, rule, label)
        if target is None:
            continue
        tdoc = ctx.doc(target, rule)
        if tdoc is None:
            continue
        kind = material_kind(ctx, target)
        kinds.add(kind)
        ctx.locate(tdoc, ref['fragment'], rule, label)
        actual = clean(tdoc['fields'].get(F['material_version'], ''))
        listed = ref['tail']
        if kind in ('specification', 'scenarios') and target.parent != ctx.root / 'piton' / 'tasks' / tid:
            ctx.err(rule, tr('{0}：{1} 不在 piton/tasks/{2}/ 下', label, ctx.rel(target), tid))
        if actual:
            if not listed:
                ctx.err(rule, tr('{0}没有写版本，目标「{1}」是 {2}', label, F['material_version'], actual))
            elif listed != actual:
                ctx.err(rule, tr('{0}所列版本 {1} 与目标「{2}」{3} 不一致', label, listed, F['material_version'], actual))
        elif kind in need_declared or kind in ('intent', 'prd'):
            ctx.err(rule, tr('{0}：目标 {1} 缺「{2}」', label, ctx.rel(target), F['material_version']))
        if kind == 'specification' and tdoc is not None:
            check_spec_change(ctx, target, tdoc)
            if check_canonical_links(ctx, rule, ctx.rel(target), tdoc, 'canonical_spec', tid=tid):
                kinds.add('canonical_spec')
                if check_canonical_links(ctx, rule, ctx.rel(target), tdoc, 'acceptance_scenarios', tid=tid):
                    kinds.add('scenarios')
        if kind == 'scenarios' and tdoc is not None:
            check_canonical_links(ctx, rule, ctx.rel(target), tdoc, 'canonical_spec', tid=tid)
        if kind == 'prd' and actual and target in prd_places(ctx, tid):
            kinds.add('prd_material')
    return kinds


def prd_places(ctx, tid):
    '''可作为 F7 材料的 PRD 位置：本任务目录下的 prd.md 或项目级 prd.md。'''
    name, home = ctx.loc['path']['prd'], ctx.root / 'piton'
    return {home / 'tasks' / tid / name, home / name}


def check_feature_confirmation(ctx):
    '''F7：同一关口须引用规格增量；以 PRD 提供验收场景时记独立场景缺席。'''
    feature, gate = ctx.tiers['feature'], ctx.loc['gate']['feature']
    for tid, rec in ctx.recs.items():
        if ctx.tier(rec) != feature:
            continue
        files, _ = ctx.gate_files(tid, rec)
        targets = [f for f in files if gate_value(ctx, f['doc']) == gate]
        if not targets:
            if ctx.stage(rec):
                ctx.counts['F7'] += 1
                ctx.err('F7', tr('任务 {0} 已是{1}，没有当前关口为「{2}」的确认记录', tid, ctx.state(rec), gate))
            continue
        ctx.counts['F7'] += 1
        for item in targets:
            where = tr('任务 {0} 的 {1}', tid, ctx.rel(item['path']))
            kinds = check_material_refs(ctx, 'F7', where, item['doc'], tid)
            paths, materials = ctx.loc['path'], ctx.loc['material']
            if 'specification' not in kinds:
                name = paths['specification']
                ctx.err('F7', tr('{0}没有链接到本次{1}（任务目录下的 {2}）', where, materials['specification'], name))
                path = ctx.root / 'piton' / 'tasks' / tid / name
                spec = ctx.doc(path, 'C12')
                if spec is not None:
                    check_spec_change(ctx, path, spec)
            if 'scenarios' not in kinds:
                label = materials['scenarios']
                if 'prd_material' in kinds:
                    ctx.miss('F7', tr('{0}以 {1} 提供需求与验收场景，独立{2}检查缺席', where, paths['prd'], label))
                else:
                    ctx.err('F7', tr('{0}没有链接到本次{1}（任务目录下的 {2}）', where, label, paths['scenarios']))


# ---- F8、F1 ----

def check_tier_confirmations(ctx, tid, rec):
    '''F1：初判或重判为新项目时，对应的档位确认链接可定位。'''
    F, project = ctx.F, ctx.tiers['project']
    events = []
    if ctx.initial_tier(rec) == project:
        events.append((tr('任务 {0} 的初判', tid), rec['fields'].get(F['tier_confirmation'], '')))
    for number, entry in enumerate(ctx.reassessments(rec), 1):
        if tier_prefix(entry['fields'].get(F['overview_tier'], ''), ctx.tiers) == project:
            events.append((tr('任务 {0} 的重判记录第 {1} 条', tid, number), entry['fields'].get(F['tier_confirmation'], '')))
    for where, value in events:
        ctx.counts['F1'] += 1
        refs = entry_refs(value, rec['path'].parent, ctx.root)
        if not refs:
            ctx.err('F1', tr('{0}定为{1}，缺「{2}」链接', where, project, F['tier_confirmation']))
        for ref in refs:
            target = ctx.local_target(ref, 'F1', tr('{0}的「{1}」', where, F['tier_confirmation']))
            doc = ctx.doc(target, 'F1') if target is not None else None
            if doc is None:
                continue
            ctx.locate(doc, ref['fragment'], 'F1', tr('{0}的「{1}」', where, F['tier_confirmation']))
            gate = gate_value(ctx, doc)
            if gate and gate != ctx.loc['gate']['project_tier']:
                ctx.err('F1', tr('{0}的「{1}」指向的关口是「{2}」，应是「{3}」', where, F['tier_confirmation'], gate, ctx.loc['gate']['project_tier']))


def check_project_confirmations(ctx):
    '''F8：新项目三类确认点的材料与答复入口；功能任务引用项目确认和验证。顺带 F1 的档位确认链接。'''
    F, gates = ctx.F, ctx.loc['gate']
    project_gates = [gates[k] for k in ('project_tier', 'project_intent', 'project_technical_decision')]
    projects = {tid for tid, rec in ctx.recs.items() if ctx.tier(rec) == ctx.tiers['project']}
    for tid, rec in ctx.recs.items():
        check_tier_confirmations(ctx, tid, rec)
        tier = ctx.tier(rec)
        if tier == ctx.tiers['project']:
            files, _ = ctx.gate_files(tid, rec)
            if files or ctx.stage(rec):
                ctx.counts['F8'] += 1
            present = set()
            for item in files:
                doc, where = item['doc'], tr('任务 {0} 的 {1}', tid, ctx.rel(item['path']))
                gate = gate_value(ctx, doc)
                if gate not in project_gates:
                    ctx.err('F8', tr('{0}的「{1}」须是「{2}」之一，现为 {3}', where, F['current_gate'], tr('、').join(project_gates), f'{gate!r}'))
                    continue
                present.add(gate)
                check_material_refs(ctx, 'F8', where, doc, tid, need_declared=())
                confirmed = ctx.loc['gate_status']['confirmed']
                waived = ctx.loc['gate_status']['waived_post_hoc']
                status = clean(doc['fields'].get(F['gate_status'], ''))
                asked = questions(ctx, doc)
                if status == waived:
                    if asked:
                        ctx.err('F8', tr('{0}标为「{1}」，不得同时混写事前「{2}」审批条目', where, waived, F['question']))
                    check_post_hoc_waiver(ctx, doc, 'F8', where, parent_rec=rec)
                    continue
                if waiver_entries(ctx, doc):
                    ctx.err('F8', tr('{0}包含「{1}」，「{2}」须标为「{3}」，不得与事前确认混用', where, F['post_hoc_waiver'], F['gate_status'], waived))
                if not asked:
                    ctx.err('F8', tr('{0}没有「{1}」条目，缺答复入口', where, F['question']))
                for number, q in enumerate(asked, 1):
                    check_reply_links(ctx, doc, q, 'F8', tr('{0}的{1}', where, q['id'] or number))
                if ctx.stage(rec) and status != confirmed:
                    ctx.err('F8', tr('{0}的项目关口在送审前须{1}', where, confirmed))
                if (ctx.stage(rec) or status == confirmed) and not any(answered(ctx, q) for q in asked):
                    ctx.err('F8', tr('{0}缺人工答复链接「{1}」', where, F['reply_link']))
            if ctx.stage(rec):
                for gate in project_gates:
                    if gate not in present:
                        ctx.err('F8', tr('任务 {0} 已是{1}，缺当前关口为「{2}」的确认记录', tid, ctx.state(rec), gate))
        elif tier == ctx.tiers['feature']:
            check_project_link(ctx, tid, rec, projects, project_gates)


def check_project_link(ctx, tid, rec, projects, project_gates):
    F = ctx.F
    refs = ctx.refs_of(rec, F['project_confirmation'])
    if not refs:
        if projects:
            ctx.miss('F8', tr('任务 {0} 是{1}，项目里有{2}任务，记录没有「{3}」；是否属于该项目无法由记录判定，本脚本未判', tid, ctx.tiers['feature'], ctx.tiers['project'], F['project_confirmation']))
        return
    ctx.counts['F8'] += 1
    for ref in refs:
        where = tr('任务 {0} 的「{1}」', tid, F['project_confirmation'])
        target = ctx.local_target(ref, 'F8', where)
        doc = ctx.doc(target, 'F8') if target is not None else None
        if doc is None:
            continue
        ctx.locate(doc, ref['fragment'], 'F8', where)
        owner = target.parent.parent.name if target.parent.name == 'confirmations' else ''
        if gate_value(ctx, doc) not in project_gates or owner not in projects:
            ctx.err('F8', tr('{0}应指向{1}任务下的项目确认（关口「{2}」），现指向 {3}', where, ctx.tiers['project'], tr('、').join(project_gates), ctx.rel(target)))
    if ctx.stage(rec) and not ctx.entries(rec, F['verification']):
        ctx.err('F8', tr('任务 {0} 引用了项目确认，但「{1}」没有可用的入口', tid, F['verification']))


# ---- F12 ----

def recovery_refs(ctx, rec):
    '''区分独立报告入口和内联报告中的证据引用。'''
    name = ctx.F['recovery_report']
    items = [(rec['fields'].get(name, ''), True)]
    entries = rec['sections'].get(name, [])
    structured = any(entry['fields'] for entry in entries)
    for entry in entries:
        # 保留标题下只有纯链接条目时的独立报告写法。
        report_link = not structured and LINK.fullmatch(clean(entry['head'])) is not None
        items.append((entry['head'], report_link))
        items.extend((value, False) for value in entry['fields'].values())
    for text, is_report in items:
        for ref in entry_refs(text, rec['path'].parent, ctx.root):
            yield ref, is_report


def backfill_entries(ctx, rec):
    '''读取任务及恢复报告实际登记的缺项，保留所在文件与条目字段。'''
    name = ctx.F['missing_items']
    seen = set()
    reports = (ctx.doc(ref['target'], 'F5') for ref, is_report in recovery_refs(ctx, rec)
               if is_report and ref['target'] is not None and not ref['problem'] and ref['target'] != rec['path'])
    for doc in (rec, *reports):
        if doc is None:
            continue
        if doc['path'] in seen:
            continue
        seen.add(doc['path'])
        for entry in doc['sections'].get(name, []):
            if not ctx.blank(entry['head']) or entry['fields']:
                yield doc, entry['head'], entry['fields']
        value = doc['fields'].get(name, '')
        if not ctx.blank(value):
            yield doc, value, doc['fields']


def open_backfill_item(ctx, head):
    text = clean(head)
    marks = ctx.loc['item_mark']
    return not any(text.startswith(marks[key]) or text.endswith(marks[key]) for key in ('done', 'void'))


SELF_WAIVER_RE = re.compile(
    r'(?:(?<![A-Za-z0-9_])(?:ai|agent|assistant|self|bot|auto|system|none|n/a|llm|claude|codex|gemini|chatgpt|gpt|cursor|antigravity)(?![A-Za-z0-9_])'
    r'|自动|自豁免|自批|机器人|助手|系统|模型|自己)',
    re.I,
)

WAIVER_REQUIRED = (
    'missing_gate', 'waiver_date', 'confirmer', 'source_type',
    'reply_link', 'original_message', 'waived_scope', 'residual_risk', 'no_backdate_statement',
)


def _as_date(value):
    if value is None:
        return None
    if isinstance(value, date) and not hasattr(value, 'hour'):
        return value
    if hasattr(value, 'date'):
        raw = value.date
        return raw() if callable(raw) else raw
    return None


def waiver_entries(ctx, doc):
    '''读取「事后补录与风险豁免」小节条目或顶层字段。'''
    F = ctx.F
    section_name = F['post_hoc_waiver']
    entries = [e['fields'] for e in doc['sections'].get(section_name, []) if e['fields'] or not ctx.blank(e['head'])]
    if entries:
        return entries
    if any(F[k] in doc['fields'] for k in ('missing_gate', 'waiver_date', 'waived_scope', 'residual_risk', 'no_backdate_statement')):
        return [doc['fields']]
    return []


def check_post_hoc_waiver(ctx, doc, rule, where, *, parent_rec=None):
    '''核对事后补录与风险豁免记录：须含人类负责人来源、合理日期、非自指非空答复、原消息、范围、残余风险与未倒填声明。'''
    F, loc = ctx.F, ctx.loc
    human = loc['source_type']['human_reply']
    entries = waiver_entries(ctx, doc)
    if not entries:
        ctx.err(rule, tr('{0}标为「{1}」，但缺「{2}」记录', where, loc['gate_status']['waived_post_hoc'], F['post_hoc_waiver']))
        return False
    before = len(ctx.errs[rule])
    today_day = _as_date(ctx.today)
    supp_raw = (parent_rec or doc)['fields'].get(F['supplement_time'], '')
    supp_day = date.fromisoformat(supp_raw[:10]) if valid_stamp(supp_raw) else None
    for number, fields in enumerate(entries, 1):
        label = tr('{0}的「{1}」第 {2} 条', where, F['post_hoc_waiver'], number)
        missing = [F[k] for k in WAIVER_REQUIRED if ctx.blank(fields.get(F[k], ''))]
        if missing:
            ctx.err(rule, tr('{0}缺「{1}」', label, tr('、').join(missing)))
        waiver_date = fields.get(F['waiver_date'], '')
        if not ctx.blank(waiver_date):
            if not valid_stamp(waiver_date):
                ctx.err(rule, tr('{0}的「{1}」应写成 YYYY-MM-DD 或 YYYY-MM-DD HH:MM', label, F['waiver_date']))
            else:
                waiver_day = date.fromisoformat(waiver_date[:10])
                if today_day is not None and waiver_day > today_day:
                    ctx.err(rule, tr('{0}的「{1}」{2} 晚于检查日期 {3}，不得填写未来日期', label, F['waiver_date'], waiver_day.isoformat(), today_day.isoformat()))
                if supp_day is not None and supp_day < waiver_day:
                    ctx.err(rule, tr('{0}的「{1}」{2} 晚于「{3}」{4}，时间顺序矛盾', label, F['waiver_date'], waiver_day.isoformat(), F['supplement_time'], supp_day.isoformat()))
        confirmer = clean(fields.get(F['confirmer'], ''))
        if confirmer and (confirmer == ctx.E or SELF_WAIVER_RE.search(confirmer)):
            ctx.err(rule, tr('{0}的「{1}」不得为 AI 或静默自豁免：{2}', label, F['confirmer'], confirmer))
        source = clean(fields.get(F['source_type'], ''))
        if source and source != human:
            ctx.err(rule, tr('{0}的「{1}」须为「{2}」，不得用自动回执或自豁免代替', label, F['source_type'], human))
        reply = fields.get(F['reply_link'], '')
        if not ctx.blank(reply):
            refs = entry_refs(reply, doc['path'].parent, ctx.root)
            if not refs:
                ctx.err(rule, tr('{0}的「{1}」没有可解析的链接', label, F['reply_link']))
            for ref in refs:
                reply_label = tr('{0}的「{1}」', label, F['reply_link'])
                if ctx.link_ok(ref, rule, reply_label) == 'local':
                    if ref['target'] == doc['path']:
                        ctx.err(rule, tr('{0}不得指向确认记录自身', reply_label))
                        continue
                    target = ctx.doc(ref['target'], rule)
                    if target is not None:
                        if not ctx.doc_texts.get(ref['target'], '').strip():
                            ctx.err(rule, tr('{0}：{1} 是空文件', reply_label, ctx.rel(ref['target'])))
                        else:
                            ctx.locate(target, ref['fragment'], rule, reply_label)
    return len(ctx.errs[rule]) == before


def check_gate(ctx):
    '''F12：等待项与状态一致；标为已确认的关口有人工答复记录且链接可解析；支持负责人事后豁免（未倒填）。'''
    F, loc = ctx.F, ctx.loc
    human, receipt = loc['source_type']['human_reply'], loc['source_type']['system_receipt']
    confirmed, pending = loc['gate_status']['confirmed'], loc['status']['pending_confirm']
    waived = loc['gate_status']['waived_post_hoc']
    for tid, rec in ctx.recs.items():
        if ctx.gate_tiers is not None and ctx.tier(rec) not in ctx.gate_tiers:
            continue
        files, problems = ctx.gate_files(tid, rec)
        waiting = [t for t in ref_items(rec, F['pending_decisions']) if not ctx.blank(t)]
        rec_has_waiver = bool(waiver_entries(ctx, rec))
        state = ctx.state(rec)
        if not (files or problems or waiting or state == pending or rec_has_waiver):
            continue
        ctx.counts['F12'] += 1
        if rec_has_waiver:
            if check_post_hoc_waiver(ctx, rec, 'F12', tr('任务 {0}', tid), parent_rec=rec):
                ctx.waived_gates.add((tid, ctx.rel(rec['path'])))
        for problem in problems:
            ctx.err('F12', tr('任务 {0} 的「{1}」：{2}', tid, F['confirmation_record'], problem))
        open_gates = {}
        unanswered_gates = []
        for item in files:
            doc, where = item['doc'], tr('任务 {0} 的 {1}', tid, ctx.rel(item['path']))
            if not gate_value(ctx, doc):
                ctx.err('F12', tr('{0}缺「{1}」', where, F['current_gate']))
            status = clean(doc['fields'].get(F['gate_status'], ''))
            if status not in (confirmed, pending, waived):
                ctx.err('F12', tr('{0}的「{1}」须是「{2}」「{3}」或「{4}」，现为 {5}', where, F['gate_status'], confirmed, pending, waived, f'{status!r}'))
            asked = questions(ctx, doc)
            if status == waived:
                if asked:
                    ctx.err('F12', tr('{0}标为「{1}」，不得同时混写事前「{2}」审批条目', where, waived, F['question']))
                if check_post_hoc_waiver(ctx, doc, 'F12', where, parent_rec=rec) and not asked:
                    ctx.waived_gates.add((tid, ctx.rel(item['path'])))
                continue
            if waiver_entries(ctx, doc):
                ctx.err('F12', tr('{0}包含「{1}」，「{2}」须标为「{3}」，不得与事前确认混用', where, F['post_hoc_waiver'], F['gate_status'], waived))
                check_post_hoc_waiver(ctx, doc, 'F12', where, parent_rec=rec)
            humans = 0
            for number, q in enumerate(asked, 1):
                label = tr('{0}的{1}', where, q['id'] or tr('第 {0} 条所问事项', number))
                if not q['id']:
                    ctx.err('F12', tr('{0}须以 Q<n> 开头，才能被待决定项定位', label))
                source = q['fields'].get(F['source_type'])
                if source is not None and source not in (human, receipt):
                    ctx.err('F12', tr('{0}的「{1}」须是「{2}」或「{3}」', label, F['source_type'], human, receipt))
                reply = q['fields'].get(F['reply_link'], '')
                if source == human and not LINK.search(reply):
                    ctx.err('F12', tr('{0}登记为{1}，没有「{2}」', label, human, F['reply_link']))
                check_reply_links(ctx, doc, q, 'F12', label)
                humans += answered(ctx, q)
            if status == confirmed:
                if not humans:
                    ctx.err('F12', tr('{0}标为「{1}」，但没有「{2} = {3}」且带答复链接的所问事项', where, confirmed, F['source_type'], human))
                elif humans < len(asked):
                    ctx.err('F12', tr('{0}标为「{1}」，仍有未获「{2} = {3}」的所问事项（{4}/{5}）', where, confirmed, F['source_type'], human, humans, len(asked)))
            else:
                open_gates[item['path']] = dict(item, questions=asked)
                if status == pending and (not asked or humans < len(asked)):
                    unanswered_gates.append(ctx.rel(item['path']))
        if unanswered_gates and (state == loc['status']['delivered'] or (
            ctx.stage(rec) and ctx.tier(rec) in (ctx.tiers['project'], ctx.tiers['feature'])
        )):
            paths = tr('、').join(unanswered_gates)
            ctx.err('F12', tr('任务 {0} 状态是「{1}」，仍有待确认的关口：{2}', tid, state, paths))
        if state == pending:
            if not files:
                ctx.err('F12', tr('任务 {0} 状态是{1}，没有确认记录可定位当前关口', tid, pending))
            elif not open_gates:
                ctx.err('F12', tr('任务 {0} 状态是{1}，但所有确认记录的关口都已「{2}」', tid, pending, confirmed))
            if not waiting:
                ctx.err('F12', tr('任务 {0} 状态是{1}，「{2}」没有等待项', tid, pending, F['pending_decisions']))
        elif waiting:
            if state == loc['status']['pending_backfill'] and any(
                open_backfill_item(ctx, head) for _, head, _ in backfill_entries(ctx, rec)
            ):
                ctx.miss('F12', tr('任务 {0} 待补与待确认并存，单个「{1}」栏的写法未约定', tid, F['status']))
            else:
                ctx.err('F12', tr('任务 {0} 的「{1}」有等待项，但状态是「{2}」，应是{3}', tid, F['pending_decisions'], state, pending))
        for text in waiting:
            refs = entry_refs(text, rec['path'].parent, ctx.root)
            where = tr('任务 {0} 的待决定项「{1}」', tid, text[:16])
            if not refs:
                ctx.err('F12', tr('{0}没有链接，无法定位到未答条目', where))
            for ref in refs:
                target = ctx.local_target(ref, 'F12', where)
                if target is None:
                    continue
                gate = open_gates.get(target)
                if gate is None:
                    ctx.err('F12', tr('{0}指向 {1}，不是本任务尚未确认的关口', where, ctx.rel(target)))
                    continue
                match = next((q for q in gate['questions'] if q['id'] and q['id'] == ref['fragment']), None)
                if match is None:
                    ctx.err('F12', tr('{0}须用 #Q<n> 指到该关口里的所问事项，现为 {1}', where, f"{ref['dest']!r}"))
                elif answered(ctx, match):
                    ctx.err('F12', tr('{0}指向的 {1} 已有人工答复，不是等待项', where, match['id']))


# ---- F14 ----

def check_confirmation_change(ctx):
    '''F14：变更条目有原确认链接、适用答复链接，版本逐份关联到材料路径；版本比较对象有歧义，记缺席。'''
    F = ctx.F
    for tid, rec in ctx.recs.items():
        files, _ = ctx.gate_files(tid, rec)
        for item in files:
            doc, path = item['doc'], item['path']
            if F['change_item'] in doc['fields'] and not ctx.blank(doc['fields'][F['change_item']]):
                ctx.counts['F14'] += 1
                ctx.err('F14', tr('任务 {0} 的 {1}：「{2}」须写成小节下的条目，逐条写原确认链接和适用答复链接', tid, ctx.rel(path), F['change_item']))
            for number, entry in enumerate(ctx.entries(doc, F['change_item']) if F['change_item'] in doc['sections'] else [], 1):
                ctx.counts['F14'] += 1
                fields, where = entry['fields'], tr('任务 {0} 的 {1} 变更条目第 {2} 条', tid, ctx.rel(path), number)
                for key in ('original_confirmation_link', 'applicable_reply_link'):
                    refs = entry_refs(fields.get(F[key], ''), path.parent, ctx.root)
                    if not refs:
                        ctx.err('F14', tr('{0}缺「{1}」链接', where, F[key]))
                    for ref in refs:
                        kind = ctx.link_ok(ref, 'F14', tr('{0}的「{1}」', where, F[key]))
                        if kind == 'local':
                            tdoc = ctx.doc(ref['target'], 'F14')
                            if tdoc is not None:
                                ctx.locate(tdoc, ref['fragment'], 'F14', tr('{0}的「{1}」', where, F[key]))
                wording = [F['approved_version'], F['current_wording_version']]
                given = [name for name in wording if fields.get(name)]
                if len(given) == 1:
                    ctx.err('F14', tr('{0}发生文字修订时须同时写「{1}」和「{2}」，现只有「{3}」', where, wording[0], wording[1], given[0]))
                for name in given:
                    refs = entry_refs(fields[name], path.parent, ctx.root)
                    if not refs:
                        ctx.err('F14', tr('{0}的「{1}」须逐份写成「[材料名](路径)，版本」', where, name))
                    for ref in refs:
                        label = tr('{0}的「{1}」引用「{2}」', where, name, ref['label'])
                        if ctx.local_target(ref, 'F14', label) is not None and not ref['tail']:
                            ctx.err('F14', tr('{0}没有写版本', label))
                ctx.miss('F14', tr('{0}：获批版本、现行文字版本与答复所指版本、目标材料「{1}」的比较对象有歧义，本脚本只查入口有无和逐份定位，版本比较未判', where, F['material_version']))


# ---- F15 ----

MUTABLE_VERSIONS = frozenset({
    'latest', 'head', 'main', 'master', 'current', 'wip', 'tbd', 'todo', 'none',
    '最新', '最新版', '当前', '当前版', '待定', '无',
})


def is_mutable_version(value):
    return clean(value).lower() in MUTABLE_VERSIONS


def check_request(ctx, tid, ref):
    F = ctx.F
    where = tr('任务 {0} 的送审请求「{1}」', tid, ref['label'])
    target = ctx.local_target(ref, 'F15', where)
    doc = ctx.doc(target, 'F15') if target is not None else None
    if doc is None:
        return
    fields = doc['fields']
    for key in ('delivery_scope', 'change_version'):
        if ctx.blank(fields.get(F[key], '')):
            ctx.err('F15', tr('{0}缺「{1}」', where, F[key]))
    change_ver = fields.get(F['change_version'], '')
    if not ctx.blank(change_ver) and is_mutable_version(change_ver):
        ctx.err('F15', tr('{0}的「{1}」不得使用可变指代「{2}」，须写不可变的提交 SHA 或工作区 diff 哈希', where, F['change_version'], clean(change_ver)))
    for key in ('confirmed_materials', 'verification_evidence'):
        refs = entry_refs(fields.get(F[key], ''), target.parent, ctx.root)
        if not refs:
            ctx.err('F15', tr('{0}的「{1}」没有链接', where, F[key]))
        for item in refs:
            ctx.local_target(item, 'F15', tr('{0}的「{1}」', where, F[key]))
    refs = ctx.refs_of(doc, F['material_version'])
    if not refs:
        ctx.err('F15', tr('{0}的「{1}」下没有「[材料名](路径)，版本」', where, F['material_version']))
    for item in refs:
        label = tr('{0}的材料「{1}」', where, item['label'])
        if ctx.local_target(item, 'F15', label) is not None and not item['tail']:
            ctx.err('F15', tr('{0}没有写版本', label))


def check_review_input_and_version(ctx):
    '''F15：送审记录有范围、链接、版本、证据；最终结论的改动版本标识与交付版本标识字面一致。'''
    F, tiers = ctx.F, ctx.tiers
    for tid, rec in ctx.recs.items():
        requests = ctx.refs_of(rec, F['review_request'])
        delivered = clean(ctx.closing_value(rec, F['delivery_record'], F['delivered_version'])[0])
        final, final_path = ctx.closing_value(rec, F['delivery_record'], F['final_review'])
        needs_review = ctx.tier(rec) in (tiers['feature'], tiers['project'])
        due = needs_review and ctx.stage(rec)
        closed = needs_review and ctx.state(rec) == ctx.loc['status']['delivered']
        if not (requests or delivered or final or due):
            continue
        ctx.counts['F15'] += 1
        if due and not requests:
            ctx.err('F15', tr('任务 {0} 已是{1}，没有「{2}」链接', tid, ctx.state(rec), F['review_request']))
        for ref in requests:
            check_request(ctx, tid, ref)
        if closed and not (delivered and final):
            ctx.err('F15', tr('任务 {0} 已交付，「{1}」须有「{2}」和「{3}」', tid, F['delivery_record'], F['delivered_version'], F['final_review']))
        if delivered and is_mutable_version(delivered):
            ctx.err('F15', tr('任务 {0} 的「{1}」不得使用可变指代「{2}」，须写不可变的提交 SHA 或工作区 diff 哈希', tid, F['delivered_version'], delivered))
        if not (delivered and final):
            continue
        refs = entry_refs(final, final_path.parent, ctx.root)
        if not refs:
            ctx.err('F15', tr('任务 {0} 的「{1}」没有链接', tid, F['final_review']))
        for ref in refs:
            where = tr('任务 {0} 的「{1}」', tid, F['final_review'])
            target = ctx.local_target(ref, 'F15', where)
            doc = ctx.doc(target, 'F15') if target is not None else None
            if doc is None:
                continue
            version = clean(doc['fields'].get(F['change_version'], ''))
            if not version:
                ctx.err('F15', tr('{0}所指的 {1} 缺「{2}」', where, ctx.rel(target), F['change_version']))
            elif is_mutable_version(version):
                ctx.err('F15', tr('{0}所指结论的「{1}」不得使用可变指代「{2}」，须写不可变的提交 SHA 或工作区 diff 哈希', where, F['change_version'], version))
            elif version != delivered:
                ctx.err('F15', tr('{0}所指结论的「{1}」是 {2}，「{3}」是 {4}，不一致', where, F['change_version'], version, F['delivered_version'], delivered))
            else:
                ctx.miss('F15', tr('任务 {0}：改动版本标识 {1} 字面一致，不证明评审覆盖实际交付版本，覆盖由评审或人确认，本脚本未判', tid, delivered))


# ---- F16 ----

def check_disposition(ctx):
    '''F16：收尾时结论链接可读取；逐问题有处置状态；已复核或已确认分别有可解析的对应链接。'''
    F, tiers, status = ctx.F, ctx.tiers, ctx.loc['status']
    rechecked, confirmed = ctx.loc['disposition']['rechecked'], ctx.loc['disposition']['confirmed']
    for tid, rec in ctx.recs.items():
        outcomes = ctx.refs_of(rec, F['review_outcome'])
        closing = ctx.tier(rec) in (tiers['feature'], tiers['project']) and ctx.state(rec) in (status['unfinished'], status['delivered'])
        if not (outcomes or closing):
            continue
        ctx.counts['F16'] += 1
        if closing and not outcomes:
            ctx.err('F16', tr('任务 {0} 已是{1}，没有「{2}」链接', tid, ctx.state(rec), F['review_outcome']))
        for ref in outcomes:
            where = tr('任务 {0} 的评审结论「{1}」', tid, ref['label'])
            target = ctx.local_target(ref, 'F16', where)
            doc = ctx.doc(target, 'F16') if target is not None else None
            if doc is None:
                continue
            if ctx.blank(doc['fields'].get(F['review_outcome'], '')):
                ctx.err('F16', tr('{0}所指的 {1} 缺「{2}」', where, ctx.rel(target), F['review_outcome']))
            if F['issue'] in doc['fields'] and not ctx.blank(doc['fields'][F['issue']]):
                ctx.err('F16', tr('{0}：「{1}」须写成小节下的条目，逐条写处置状态', where, F['issue']))
            for number, issue in enumerate(ctx.entries(doc, F['issue']) if F['issue'] in doc['sections'] else [], 1):
                check_issue(ctx, tid, target, number, issue, rechecked, confirmed)


def check_issue(ctx, tid, path, number, issue, rechecked, confirmed):
    F = ctx.F
    where = tr('任务 {0} 的 {1} 问题第 {2} 条', tid, ctx.rel(path), number)
    fields = issue['fields']
    refs = entry_refs(issue['head'], path.parent, ctx.root)
    if not refs:
        ctx.err('F16', tr('{0}没有指向原评审条目的链接', where))
    for ref in refs:
        ctx.local_target(ref, 'F16', tr('{0}的原评审条目', where))
    disposition = clean(fields.get(F['disposition'], ''))
    if not disposition:
        ctx.err('F16', tr('{0}缺「{1}」', where, F['disposition']))
    for mark, key in ((rechecked, 'recheck_evidence'), (confirmed, 'reply_link')):
        if disposition.startswith(mark):
            evidence = entry_refs(fields.get(F[key], ''), path.parent, ctx.root)
            if not evidence:
                ctx.err('F16', tr('{0}标为「{1}」，缺「{2}」链接', where, mark, F[key]))
            for ref in evidence:
                ctx.link_ok(ref, 'F16', tr('{0}的「{1}」', where, F[key]))


# ---- F21 ----

def check_small_loops(ctx):
    '''F21：主线目标、当前小目标、材料入口、已完成小闭环证据的有无与定位；无 PRD 时「含需求编号」有歧义，记缺席。'''
    F, tiers = ctx.F, ctx.tiers
    done = ctx.loc['item_mark']['done']
    for tid, rec in ctx.recs.items():
        if ctx.tier(rec) not in (tiers['feature'], tiers['project']):
            continue
        docs = [rec] + ctx.linked_docs(rec, F['goal_entry'], 'F21')
        has_entry = any(F['goal_entry'] in d['sections'] or F['goal_entry'] in d['fields'] or
                        F['main_goal'] in d['fields'] for d in docs)
        if not has_entry and not ctx.stage(rec):
            continue
        ctx.counts['F21'] += 1
        for key in ('main_goal', 'current_small_goal'):
            name = F[key]
            goal = next(((doc, value) for doc in docs
                         for value in [doc['fields'].get(name, '')] +
                         [entry['fields'].get(name, '') for entry in doc['sections'].get(F['goal_entry'], [])]
                         if not ctx.blank(value)), None)
            if goal is None:
                ctx.err('F21', tr('任务 {0} 缺「{1}」', tid, F[key]))
            elif key == 'main_goal':
                check_main_goal(ctx, tid, *goal)
        for doc in docs:
            for number, entry in enumerate((e for e in doc['sections'].get(F['goal_entry'], [])
                                            if clean(e['head']).startswith(done) or clean(e['head']).endswith(done)), 1):
                where = tr('任务 {0} 的已完成小闭环第 {1} 条', tid, number)
                refs = entry_refs(entry['fields'].get(F['verification_evidence'], ''), doc['path'].parent, ctx.root)
                if not refs:
                    ctx.err('F21', tr('{0}缺「{1}」链接', where, F['verification_evidence']))
                for ref in refs:
                    target = ctx.local_target(ref, 'F21', tr('{0}的「{1}」', where, F['verification_evidence']))
                    tdoc = ctx.doc(target, 'F21') if target is not None else None
                    if tdoc is not None:
                        ctx.locate(tdoc, ref['fragment'], 'F21', tr('{0}的「{1}」', where, F['verification_evidence']))


LIGHTWEIGHT_DELTA_RE = re.compile(
    r'无独立\s*prd|轻量规格增量|no\s+standalone\s+prd|lightweight\s+delta\s+spec',
    re.I,
)


def check_main_goal(ctx, tid, rec, text):
    F = ctx.F
    refs = entry_refs(text, rec['path'].parent, ctx.root)
    where = tr('任务 {0} 的「{1}」', tid, F['main_goal'])
    if not refs:
        ctx.err('F21', tr('{0}没有指向 PRD 或规格增量的链接', where))
    for ref in refs:
        target = ctx.local_target(ref, 'F21', where)
        tdoc = ctx.doc(target, 'F21') if target is not None else None
        if tdoc is None:
            continue
        raw_text = ctx.doc_texts.get(target, '')
        if material_kind(ctx, target) == 'prd':
            ctx.locate(tdoc, ref['fragment'], 'F21', where)
            if not re.search(r'R\d+', text):
                ctx.err('F21', tr('{0}链接了 PRD，须含需求编号 R<n>', where))
            continue
        rel_posix = ctx.rel(target).replace('\\', '/')
        is_openspec = rel_posix.startswith('openspec/') or '/openspec/' in rel_posix
        declares_delta = bool(LIGHTWEIGHT_DELTA_RE.search(text or ''))
        has_canonical = material_kind(ctx, target) == 'specification' and bool(ctx.refs_of(tdoc, F['canonical_spec']))
        if is_openspec or declares_delta or has_canonical:
            if not raw_text.strip():
                ctx.err('F21', tr('{0}：{1} 是空文件', where, ctx.rel(target)))
                continue
            if ref['fragment'] and not (locate_entry(tdoc, ref['fragment']) or locate_markdown_heading(raw_text, ref['fragment'])):
                ctx.err('F21', tr('{0}：在 {1} 里找不到条目「{2}」', where, ctx.rel(target), ref['fragment']))
                continue
            if has_canonical and not check_canonical_links(ctx, 'F21', ctx.rel(target), tdoc, 'canonical_spec', tid=tid):
                continue
            ctx.f21_delta_tasks.add(tid)
        else:
            ctx.locate(tdoc, ref['fragment'], 'F21', where)
            ctx.miss('F21', tr('任务 {0}：「{1}」链接的 {2} 不是 PRD（无 PRD），「含需求编号」有歧义，本脚本未判', tid, F['main_goal'], ctx.rel(target)))


CHECKS = (
    check_index, check_status_sync, check_verification, check_reassessment, check_feature_confirmation,
    check_project_confirmations, check_gate, check_confirmation_change, check_review_input_and_version,
    check_disposition, check_small_loops,
)


def check(root, loc, today):
    tiers = loc['tier']
    gate_tiers = {v for k, v in tiers.items() if k != 'hotfix'}
    verify_tiers = {tiers['feature'], tiers['project']}
    ctx = Context(root, loc, today, gate_tiers=gate_tiers, verify_tiers=verify_tiers)
    for function in CHECKS:
        function(ctx)
    return ctx


@localized_cli
def main(argv=None):
    parser = argparse.ArgumentParser(description=tr('只读校验新功能档与新项目档的确认、评审、小闭环记录'))
    parser.add_argument('project', nargs='?', default='.', help=tr('用户项目目录，默认当前目录'))
    parser.add_argument('--locale', help=tr('locale 文件。默认依次找项目内 piton/locales/zh.json、locales/zh.json，都没有则用套件自带的。缺的键用套件自带的值补上'))
    parser.add_argument('--today', help=tr('按这一天判断时间类检查（YYYY-MM-DD），默认取系统日期'))
    add_diff_gate_args(parser)
    args = parser.parse_args(argv)
    try:
        today = parse_today(args.today)
    except ValueError:
        parser.error(tr('--today 应写成 YYYY-MM-DD'))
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
    diff_result = None
    if args.base:
        diff_result = run_diff_gate(
            root, args.base, code_globs=args.code_glob, allow_untracked=args.allow_untracked,
        )
    absent_rules = {message.split(' ', 1)[0] for message in ctx.absent}
    for rule, label in LABELS:
        label = tr(label)
        if ctx.errs[rule]:
            print(tr('失败｜{0} {1}', rule, label))
            for message in ctx.errs[rule]:
                print(f'  - {message}')
        elif rule == 'F15' and rule in absent_rules:
            continue
        elif ctx.counts[rule]:
            if rule == 'F12' and ctx.waived_gates:
                print(tr('通过｜{0} {1}（检查 {2} 项；含负责人事后豁免，未倒填）', rule, label, ctx.counts[rule]))
            elif rule == 'F21' and ctx.f21_delta_tasks and 'F21' not in absent_rules:
                print(tr('通过｜{0} {1}（检查 {2} 项；轻量增量规格，已跳过独立 PRD 需求编号检查）', rule, label, ctx.counts[rule]))
            else:
                print(tr('通过｜{0} {1}（检查 {2} 项）', rule, label, ctx.counts[rule]))
        else:
            print(tr('跳过｜{0} {1}（没有适用的记录）', rule, label))
    for rule, messages in ctx.warnings.items():
        print(tr('提醒｜{0} {1}', rule, tr('验证证据一致性提示')))
        for message in messages:
            print(f'  - {message}')
    if diff_result is not None:
        print_diff_gate_result(diff_result)
    for message in ctx.absent:
        print(tr('缺席｜{0}', message))
    has_err = any(ctx.errs[rule] for rule, _ in LABELS) or (diff_result is not None and diff_result['status'] == 'fail')
    return 1 if has_err else 0


if __name__ == '__main__':
    sys.exit(main())
