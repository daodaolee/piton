#!/usr/bin/env python3
'''只读校验需求前半与决策记录。

项目记录可先于任务建立。选型及新增对象由调用方显式传入，链接相对项目目录。
'''

import argparse
import re
import sys
from pathlib import Path

if __package__:
    from .messages import localized_cli, tr
    from .check_feature_records import Context as RecordContext, clean, questions, verification_entry_problems
    from .record_io import (
        PLACEHOLDER, entry_refs, evidence_sanity_warning, load_locale,
        locate_entry, parse_record, parse_table, parse_today,
    )
else:
    from check_feature_records import Context as RecordContext, clean, questions, verification_entry_problems
    from messages import localized_cli, tr
    from record_io import (
        PLACEHOLDER, entry_refs, evidence_sanity_warning, load_locale,
        locate_entry, parse_record, parse_table, parse_today,
    )


class Context(RecordContext):
    def __init__(self, root, loc, today):
        super().__init__(root.resolve(), loc, today)
        self.project_path = self.root / 'piton' / loc['path']['project']
        self.project = self.doc(self.project_path, 'F17') if self.project_path.exists() else None
        self.prds = None
        self.decision_docs = {}

    def filled(self, value, allow_none=False):
        return bool(clean(value) and not PLACEHOLDER.search(value or '')
                    and (allow_none or not self.blank(value)))

    def text(self, rec, name):
        values = [rec['fields'].get(name, '')]
        for entry in rec['sections'].get(name, []):
            values.extend((entry['head'], *entry['fields'].values()))
        return '\n'.join(filter(None, values))

    def refs(self, rec, text):
        return entry_refs(text, rec['path'].parent, self.root)

    def locate(self, doc, fragment, rule, where):
        if fragment and scenario_table_rows(self, doc, fragment):
            return True
        return super().locate(doc, fragment, rule, where)

    def open_ref(self, rec, ref, rule, where, external=False):
        if ref['kind'] == 'anchor' and ref['fragment']:
            target = rec['path']
        elif external and ref['kind'] == 'external':
            self.link_ok(ref, rule, where)
            return None
        else:
            target = self.local_target(ref, rule, where)
        if target is None:
            return None
        doc = self.doc(target, rule)
        if doc is None:
            if not self.errs[rule]:
                self.err(rule, tr('{0}：{1} 无法读取', where, self.rel(target)))
            return None
        if not any(doc[key] for key in ('fields', 'sections')):
            self.err(rule, tr('{0}：{1} 没有可读记录', where, self.rel(target)))
            return None
        return doc if self.locate(doc, ref['fragment'], rule, where) else None


def check_experience(ctx):
    '''F17：在项目记录内核对经验、依据和用户更正入口。'''
    F = ctx.F
    if ctx.project is None:
        if not ctx.errs['F17'] and any(
            ctx.tier(rec) == ctx.tiers['project'] or ctx.refs_of(rec, F['prd'])
            for rec in ctx.recs.values()
        ):
            ctx.err('F17', tr('{0} 不存在，无法核对经验判断', ctx.rel(ctx.project_path)))
        return
    ctx.counts['F17'] += 1
    fields = ctx.project['fields']
    allowed = set(ctx.loc['experience'].values())
    dimensions = ('product_experience', 'development_experience')
    for key in dimensions:
        if clean(fields.get(F[key])) not in allowed:
            ctx.err('F17', tr('「{0}」须是{1}之一', F[key], tr('、').join(sorted(allowed))))
    basis = fields.get(F['judgment_basis'], '')
    refs = ctx.refs(ctx.project, basis)
    if not ctx.filled(basis) or not refs:
        ctx.err('F17', tr('「{0}」缺依据或出处链接', F['judgment_basis']))
    else:
        for ref in refs:
            ctx.open_ref(ctx.project, ref, 'F17', F['judgment_basis'], external=True)
    if not ctx.filled(ctx.text(ctx.project, F['user_correction']), allow_none=True):
        ctx.err('F17', tr('缺可定位的「{0}」栏目', F['user_correction']))
    order = list(fields)
    milestones = [order.index(F[key]) for key in ('tier_rationale', 'prd') if F[key] in fields]
    if milestones and any(F[key] in fields and order.index(F[key]) > min(milestones)
                          for key in (*dimensions, 'judgment_basis', 'user_correction')):
        ctx.miss('F17', tr('经验栏位于档位或需求入口之后，「项目记录靠前处」的判定边界未约定'))


PROBLEM_ID = re.compile(r'(?<![0-9A-Za-z_])P[1-9][0-9]*(?![0-9A-Za-z_])')
REQUIREMENT_ID = re.compile(r'R[1-9][0-9]*(?![0-9A-Za-z_])')
IDENTIFIER = re.compile(r'[0-9A-Za-z_]+(?:[.-][0-9A-Za-z_]+)*')


def prd_records(ctx):
    '''按项目和任务中的需求文档入口取记录。'''
    if ctx.prds is None:
        ctx.prds = {}
        name = ctx.F['prd']
        for rec in [ctx.project, *ctx.recs.values()]:
            if rec is None or ctx.blank(ctx.text(rec, name)):
                continue
            refs = ctx.refs_of(rec, name)
            if not refs:
                ctx.err('F18', tr('{0} 的「{1}」没有可解析的链接', ctx.rel(rec['path']), name))
            for ref in refs:
                doc = ctx.open_ref(rec, ref, 'F18', name)
                if doc is not None:
                    ctx.prds[doc['path']] = doc
    return ctx.prds.values()


def acceptance_mapping(ctx, doc, ids=()):
    '''验收场景支持逐需求条目，也读同一栏中以句号分开的条目。'''
    text = ctx.text(doc, ctx.F['acceptance_scenarios'])
    pattern = '|'.join(map(re.escape, sorted(ids, key=len, reverse=True))) or REQUIREMENT_ID.pattern
    matches = list(re.finditer(rf'(?:^|[。；;])\s*({pattern})(?![0-9A-Za-z_.-])', text, re.MULTILINE))
    mapping = {}
    for index, match in enumerate(matches):
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        mapping.setdefault(match[1], []).extend(ctx.refs(doc, text[match.end():end]))
    return mapping


def requirement_refs(ctx, doc, entry, rid, mapping):
    inline = entry['fields'].get(ctx.F['acceptance_scenarios'], '')
    return [*mapping.get(rid, ()), *ctx.refs(doc, inline)]


def check_prd(ctx):
    '''F18：核对 PRD 栏目、登记的问题编号、验收入口和确认链接。'''
    F = ctx.F
    for doc in prd_records(ctx):
        ctx.counts['F18'] += 1
        where = ctx.rel(doc['path'])
        for key in ('material_version', 'problem_evidence', 'success_criteria', 'requirements',
                    'acceptance_scenarios', 'open_questions'):
            if not ctx.filled(ctx.text(doc, F[key]), allow_none=key == 'open_questions'):
                ctx.err('F18', tr('{0} 缺「{1}」', where, F[key]))
        check_prd_boundaries(ctx, doc, where)
        problem_ids = {
            match[0] for entry in ctx.entries(doc, F['problem_evidence']) or []
            if (match := PROBLEM_ID.match(entry['head']))
        }
        if not problem_ids:
            ctx.err('F18', tr('{0} 的「{1}」没有登记问题编号 P<n>', where, F['problem_evidence']))
        mapping = acceptance_mapping(ctx, doc)
        seen = set()
        for entry in ctx.entries(doc, F['requirements']) or []:
            match = REQUIREMENT_ID.match(entry['head'])
            if not match or match[0] in seen:
                ctx.err('F18', tr('{0} 的需求编号缺失、格式不对或重复：{1}', where, entry['head']))
                continue
            rid = match[0]
            seen.add(rid)
            upstream = entry['fields'].get(F['upstream_id'], '')
            ids = {m[0] for m in PROBLEM_ID.finditer(upstream)}
            if not ids or ids - problem_ids:
                ctx.err('F18', tr('{0} 的需求 {1} 须指向已登记的问题编号', where, rid))
            if not requirement_refs(ctx, doc, entry, rid, mapping):
                ctx.err('F18', tr('{0} 的需求 {1} 缺「{2}」链接', where, rid, F['acceptance_scenarios']))
        refs = ctx.refs_of(doc, F['confirmation_record'])
        if not refs:
            ctx.err('F18', tr('{0} 缺「{1}」链接', where, F['confirmation_record']))
        for ref in refs:
            ctx.open_ref(doc, ref, 'F18', tr('{0} 的「{1}」', where, F['confirmation_record']), external=True)


def check_prd_boundaries(ctx, doc, where):
    F = ctx.F
    name = F['intent_and_boundaries']
    if ctx.entries(doc, name) is None:
        ctx.err('F18', tr('{0} 缺「{1}」', where, name))
        return
    for key in ('target_users', 'first_release_work', 'exclusions', 'first_user_path'):
        values = [entry['fields'].get(F[key]) for entry in ctx.entries(doc, name)]
        values.append(ctx.text(doc, F[key]))
        if not any(ctx.filled(value, allow_none=key == 'exclusions') for value in values):
            ctx.err('F18', tr('{0} 的「{1}」缺「{2}」', where, name, F[key]))


def question_targets(ctx, rec, texts):
    '''把等待项归一为确认文件和所问事项编号。'''
    found = set()
    for text in texts:
        if ctx.blank(text):
            continue
        refs = ctx.refs(rec, text)
        if not refs:
            ctx.err('F19', tr('{0} 的「{1}」缺确认问题链接', ctx.rel(rec['path']), ctx.F['pending_decisions']))
        for ref in refs:
            where = ctx.rel(rec['path'])
            doc = ctx.open_ref(rec, ref, 'F19', where)
            if doc is None:
                continue
            fragment = ref['fragment']
            if not fragment or not any(q['id'] == fragment for q in questions(ctx, doc)):
                ctx.err('F19', tr('{0} 的链接须指向确认问题编号：{1}', where, ref['dest']))
            else:
                found.add((doc['path'], fragment))
    return found


def check_project_overview(ctx):
    '''F19：总览三部分、PRD 入口和两处等待事项。'''
    F = ctx.F
    prds = {doc['path'] for doc in prd_records(ctx)}
    project_tier = {rec['path'] for rec in ctx.recs.values() if ctx.tier(rec) == ctx.tiers['project']}
    path = ctx.root / 'piton' / ctx.loc['path']['project_overview']
    if not path.exists() and not prds and not project_tier:
        return
    overview = ctx.doc(path, 'F19')
    if overview is None:
        return
    ctx.counts['F19'] += 1
    for key in ('overview_goal', 'overview_gaps', 'overview_approach'):
        if not ctx.filled(ctx.text(overview, F[key]), allow_none=key == 'overview_gaps'):
            ctx.err('F19', tr('{0} 缺「{1}」', ctx.rel(path), F[key]))
    if not prds:
        if not ctx.errs['F18']:
            ctx.miss('F19', tr('没有 PRD，「{0}」应链接何处未约定', F['overview_goal']))
    else:
        refs = ctx.refs(overview, ctx.text(overview, F['overview_goal']))
        goal_prds = {ref['target'] for ref in refs if ref['target'] in prds}
        if not goal_prds:
            ctx.err('F19', tr('「{0}」缺已登记的「{1}」链接', F['overview_goal'], F['prd']))
        for ref in refs:
            if ref['target'] in goal_prds:
                ctx.open_ref(overview, ref, 'F19', F['overview_goal'])
    pending = F['pending_decisions']
    overview_refs = [entry['fields'][pending] for entry in ctx.entries(overview, F['overview_gaps']) or []
                     if pending in entry['fields']]
    expected = set()
    linked_tasks = {ref['target'] for ref in ctx.refs_of(ctx.project, F['overview_link'])} if ctx.project else set()
    for rec in ctx.recs.values():
        own_prds = {ref['target'] for ref in ctx.refs_of(rec, F['prd'])}
        goal_texts = [rec['fields'].get(F['main_goal'], '')] + [
            entry['fields'].get(F['main_goal'], '')
            for entry in (ctx.entries(rec, F['goal_entry']) or [])
        ]
        goal_prds = {ref['target'] for value in goal_texts for ref in ctx.refs(rec, value)}
        applies = rec['path'] in (project_tier | linked_tasks) or bool((own_prds | goal_prds) & prds)
        if applies:
            expected.update(question_targets(ctx, rec, [ctx.text(rec, pending)]))
    if question_targets(ctx, overview, overview_refs) != expected:
        ctx.err('F19', tr('「{0}」与任务的「{1}」没有指向同一确认问题', F['overview_gaps'], pending))


def caller_ref(ctx, link, rule, where):
    '''调用方链接可写 Markdown 或相对项目目录的目标。'''
    origin = {'path': ctx.root / 'README.md'}
    if not link.strip():
        ctx.err(rule, tr('{0}缺决策链接', where))
        return None
    refs = ctx.refs(origin, link) or ctx.refs(origin, tr('[决策](<{0}>)', link))
    if len(refs) != 1:
        ctx.err(rule, tr('{0}须提供一个决策链接', where))
        return None
    if refs[0]['kind'] == 'anchor':
        ctx.err(rule, tr('{0}须提供决策记录路径', where))
        return None
    doc = ctx.open_ref(origin, refs[0], rule, where)
    if doc is not None:
        ctx.decision_docs[doc['path']] = doc
    return doc


def check_selection(ctx, selections=()):
    '''F20：仅核对调用方明确选中的决策记录。'''
    for link in selections:
        ctx.counts['F20'] += 1
        doc = caller_ref(ctx, link, 'F20', tr('适用选型'))
        if doc is None:
            continue
        for key in ('scale', 'maintenance_cost', 'user_skills', 'alternative'):
            name = ctx.F[key]
            if not ctx.filled(ctx.text(doc, name)):
                ctx.err('F20', tr('{0} 缺「{1}」', ctx.rel(doc['path']), name))


def check_decision_link(ctx, decisions=()):
    '''C1：检查调用方已经识别的新增对象及其决策入口。'''
    for name, link in decisions:
        ctx.counts['C1'] += 1
        where = tr('新增对象「{0}」', name)
        if not ctx.filled(name):
            ctx.err('C1', tr('缺已识别的新增对象名称'))
        doc = caller_ref(ctx, link, 'C1', where)
        if doc is not None and not ctx.filled(ctx.text(doc, ctx.F['decision'])):
            ctx.err('C1', tr('{0}的决策缺「{1}」', where, ctx.F['decision']))


def id_prefix(identifier):
    return re.compile(re.escape(identifier) + r'(?![0-9A-Za-z_.-])')


def trace_table(text, name, orphans):
    '''跳过导语，只读取矩阵标题之后的第一张表。'''
    in_matrix = False
    table = []
    for line in map(str.strip, text.splitlines()):
        if not in_matrix:
            in_matrix = line.lstrip('#').strip() == name
        elif line.startswith('|'):
            table.append(line)
        elif table or line.startswith('#') or line.partition('=')[0].rstrip() == orphans:
            break
    return parse_table('\n'.join(table))


def trace_endpoint(ctx, matrix, row, id_key, link_key, where):
    F = ctx.F
    identifier = row.get(F[id_key], '')
    refs = ctx.refs(matrix, row.get(F[link_key], ''))
    if not ctx.filled(identifier) or len(refs) != 1 or not refs[0]['fragment']:
        ctx.err('C2', tr('{0} 缺「{1}」或「{2}」的条目定位', where, F[id_key], F[link_key]))
        return
    ref = refs[0]
    doc = ctx.open_ref(matrix, ref, 'C2', where)
    if doc is None:
        return
    fragment = ref['fragment']
    if not id_prefix(identifier).match(fragment) or not (
        locate_entry(doc, identifier) or scenario_table_rows(ctx, doc, identifier)
    ):
        ctx.err('C2', tr('{0} 的「{1}」{2} 与所指条目 {3} 不一致', where, F[id_key], identifier, fragment))
        return
    return doc, fragment


def check_trace_links(ctx):
    '''C2：核对矩阵两端的编号与定位，并保留孤儿项处置入口。'''
    F = ctx.F
    path = ctx.root / 'piton' / ctx.loc['path']['traceability']
    if not path.exists():
        records = [*prd_records(ctx), *ctx.recs.values()]
        if any(ctx.entries(doc, F['requirements']) for doc in records):
            ctx.err('C2', tr('已有独立需求记录，{0} 不存在', ctx.rel(path)))
        return
    ctx.counts['C2'] += 1
    matrix = ctx.doc(path, 'C2')
    if matrix is None:
        return
    try:
        text = path.read_text(encoding='utf-8-sig')
    except (OSError, UnicodeError) as error:
        ctx.err('C2', tr('{0} 读取失败：{1}', ctx.rel(path), error))
        return
    header, rows = trace_table(text, F['trace_matrix'], F['orphans'])
    keys = ('artifact_id', 'upstream_id', 'downstream_location', 'upstream_location')
    if len(header) != len(keys) or any(header.count(F[key]) != 1 for key in keys):
        ctx.err('C2', tr('「{0}」缺少或重复表头：{1}', F['trace_matrix'], tr('、').join((F[key] for key in keys))))
    if not rows:
        ctx.err('C2', tr('「{0}」没有数据行', F['trace_matrix']))
    for number, row in enumerate(rows, 1):
        where = tr('「{0}」第 {1} 行', F['trace_matrix'], number)
        downstream = trace_endpoint(ctx, matrix, row, 'artifact_id', 'downstream_location', where)
        upstream = trace_endpoint(ctx, matrix, row, 'upstream_id', 'upstream_location', where)
        if downstream and upstream:
            declared = [value for value in record_upstreams(ctx, *downstream) if value]
            identifier = row[F['upstream_id']]
            pattern = re.compile(rf'(?<![0-9A-Za-z_.-]){re.escape(identifier)}(?![0-9A-Za-z_.-])')
            if declared and not any(pattern.search(value) for value in declared):
                ctx.err('C2', tr('{0} 的上游 {1} 与下游记录自行登记的「{2}」不一致', where, identifier, F['upstream_id']))
    check_orphans(ctx, matrix)


def check_orphans(ctx, matrix):
    F = ctx.F
    name = F['orphans']
    entries = ctx.entries(matrix, name)
    if entries is None or not ctx.filled(ctx.text(matrix, name), allow_none=True):
        ctx.err('C2', tr('缺「{0}」处置记录', name))
        return
    decision_name = F['decision_on_issue']
    inline = matrix['fields'].get(name, '')
    structured = name in matrix['sections']
    if ctx.filled(inline):
        if structured:
            has_decision = any(ctx.filled(entry['fields'].get(decision_name))
                               and same_orphan(inline, entry['head']) for entry in entries)
        else:
            has_decision = ctx.filled(matrix['fields'].get(decision_name))
        if not has_decision:
            detail = f'：{inline}' if structured else ''
            ctx.miss('C2', tr('{0} 的「{1}」只在顶层列出，缺分条的「{2}」，无法核对处置{3}', ctx.rel(matrix['path']), name, decision_name, detail))
    for entry in entries:
        decision = entry['fields'].get(decision_name, '')
        reply = entry['fields'].get(F['reply_link'], '')
        refs = ctx.refs(matrix, '\n'.join((entry['head'], decision, reply)))
        if not ctx.filled(decision) and (structured or not ctx.filled(inline)):
            ctx.err('C2', tr('「{0}」条目缺处置记录：{1}', name, entry['head']))
        for ref in refs:
            ctx.open_ref(matrix, ref, 'C2', name, external=True)


def same_orphan(inline, head):
    if clean(inline) == clean(head):
        return True
    identifier = IDENTIFIER.match(inline)
    # 顶层自由文本里有多个候选编号时，无法靠一条分条决定确认覆盖。
    return (identifier is not None and not IDENTIFIER.search(inline, identifier.end())
            and id_prefix(identifier[0]).match(head) is not None)


def scenario_table_rows(ctx, doc, fragment):
    '''读取第一列带条目编号、并登记上游编号的 Markdown 表格。'''
    table = []
    selected = []
    for raw in (*ctx.doc_lines[doc['path']], ''):
        line = raw.strip()
        if line.startswith('|') and line.endswith('|'):
            table.append(line)
            continue
        if not table:
            continue
        header, rows = parse_table('\n'.join(table))
        if ctx.F['upstream_id'] in header:
            selected.extend(row for row in rows if row.get(header[0]) == fragment)
        table.clear()
    return selected


def record_upstreams(ctx, doc, fragment):
    '''读取目标条目的上游，不借用同一文件中其他条目的编号。'''
    name = ctx.F['upstream_id']
    if not fragment:
        return [doc['fields'].get(name, '')]
    anchor = id_prefix(fragment)
    values = [row[name] for row in scenario_table_rows(ctx, doc, fragment) if name in row]
    for section, entries in doc['sections'].items():
        if anchor.match(section):
            values.extend(entry['fields'].get(name, '') for entry in entries)
        values.extend(entry['fields'].get(name, '') for entry in entries if anchor.match(entry['head']))
    return values


def check_acceptance_links(ctx):
    '''C3：按需求查目标场景及该场景记录的上游编号。'''
    F = ctx.F
    prds = list(prd_records(ctx))
    as_prd = {doc['path'] for doc in prds}
    for doc in [*prds, *ctx.recs.values()]:
        entries = ctx.entries(doc, F['requirements'])
        if not entries:
            if doc['path'] not in as_prd and ctx.tier(doc) == ctx.tiers['small_change'] and not ctx.refs_of(doc, F['prd']):
                ctx.miss('C3', tr('{0} 小改动无独立需求记录，逐需求映射口径未约定', ctx.rel(doc['path'])))
            continue
        pattern = REQUIREMENT_ID if doc['path'] in as_prd else IDENTIFIER
        ids = {match[0] for entry in entries if (match := pattern.match(entry['head']))}
        mapping = acceptance_mapping(ctx, doc, ids)
        for entry in entries:
            match = pattern.match(entry['head'])
            if not match:
                ctx.err('C3', tr('{0} 有无法定位需求编号的条目：{1}', ctx.rel(doc['path']), entry['head']))
                continue
            rid = match[0]
            ctx.counts['C3'] += 1
            where = tr('{0} 的需求 {1}', ctx.rel(doc['path']), rid)
            refs = requirement_refs(ctx, doc, entry, rid, mapping)
            if not refs:
                ctx.err('C3', tr('{0} 缺「{1}」链接', where, F['acceptance_scenarios']))
            for ref in refs:
                scenario = ctx.open_ref(doc, ref, 'C3', where)
                if scenario is None:
                    continue
                upstream = record_upstreams(ctx, scenario, ref['fragment'])
                if not any(rid in IDENTIFIER.findall(value) for value in upstream):
                    ctx.err('C3', tr('{0} 所指场景 {1} 的「{2}」未对应 {3}', where, ref['dest'], F['upstream_id'], rid))

def check_important_decision(ctx):
    '''C13：核对已标为重要的决定是否有四项可复核内容。'''
    F = ctx.F
    for rec in [ctx.project, *ctx.recs.values()]:
        if rec is None:
            continue
        for ref in ctx.refs_of(rec, F['decision_record']):
            doc = ctx.open_ref(rec, ref, 'C13', F['decision_record'])
            if doc is not None:
                ctx.decision_docs[doc['path']] = doc
    for doc in ctx.decision_docs.values():
        marker = F['important_decision']
        if ctx.entries(doc, marker) is None:
            continue
        where = ctx.rel(doc['path'])
        value = re.split(r'[。.,，、：:；;\s]+', ctx.text(doc, marker).strip(), maxsplit=1)[0]
        if value not in (ctx.loc['yes'], ctx.loc['no']):
            ctx.err('C13', tr('{0} 的「{1}」须标「{2}」或「{3}」', where, marker, ctx.loc['yes'], ctx.loc['no']))
            continue
        if value == ctx.loc['no']:
            continue
        ctx.counts['C13'] += 1
        for key in ('real_problem_evidence', 'expected_effect', 'verification_method', 'disproof_condition'):
            if not ctx.filled(ctx.text(doc, F[key])):
                ctx.err('C13', tr('{0} 的重要决策缺可填写的「{1}」内容', where, F[key]))

def delivery_inline(ctx, note, where):
    '''取交付说明中的子栏目及按范式紧随其后的已验证栏。'''
    name, verified = ctx.F['delivery_note'], ctx.F['verified']
    path = note['path']
    try:
        text = path.read_text(encoding='utf-8-sig')
    except (OSError, UnicodeError) as error:
        ctx.err('C4', tr('{0} 的交付说明读取失败：{1}', where, error))
        return []
    marker = re.compile(rf'^(?:#+\s*)?{re.escape(name)}(?:[ \t]*=|[ \t]*$)', re.MULTILINE)
    match = marker.search(text)
    if match is None:
        return []
    scoped = parse_record(text[match.start():], ctx.names, ctx.log_fields)
    verification_keys = {ctx.F[key] for key in ('command', 'output', 'full_output')}
    inline = [(entry['head'], entry['fields']) for entry in ctx.entries(scoped, name) or []
              if verification_keys.intersection(entry['fields'])]
    inline.extend((entry['head'], entry['fields']) for entry in ctx.entries(scoped, verified) or [])
    fields = scoped['fields']
    if ctx.F['command'] in fields or ctx.F['output'] in fields:
        inline.append((fields.get(name, ''), fields))
    return [(head, fields, path.parent) for head, fields in inline]


def linked_delivery_evidence(ctx, note, where):
    F = ctx.F
    evidence = []
    unverifiable = False
    external_verification = False
    for ref in ctx.refs(note, ctx.text(note, F['delivery_note'])):
        if ref['kind'] == 'external':
            ctx.link_ok(ref, 'C4', tr('{0} 的「{1}」', where, F['delivery_note']))
            unverifiable = True
            continue
        doc = ctx.open_ref(note, ref, 'C4', where)
        if doc is None:
            continue
        entries = ctx.entries(doc, F['verified']) or []
        fragment = ref['fragment']
        if fragment and fragment != F['verified']:
            if fragment in doc['fields'] or fragment in doc['sections']:
                if entries and doc['path'] != note['path']:
                    external_verification = True
                continue
            selected = [entry for entry in entries if id_prefix(fragment).match(entry['head'])]
            if not selected:
                ctx.err('C4', tr('{0} 的交付说明链接 {1} 未指向验证条目', where, ref['dest']))
            entries = selected
        evidence.extend((entry['head'], entry['fields'], doc['path'].parent) for entry in entries)
    return evidence, unverifiable, external_verification


def check_delivery_note(ctx):
    '''C4：只在交付核对本次说明里的命令与输出。'''
    F = ctx.F
    for tid, rec in ctx.recs.items():
        if ctx.state(rec) != ctx.loc['status']['delivered']:
            continue
        ctx.counts['C4'] += 1
        errors_before = len(ctx.errs['C4'])
        where = tr('任务 {0}', tid)
        verification_refs = ctx.refs_of(rec, F['verification'])
        docs = [rec]
        for ref in verification_refs:
            if ref['kind'] != 'external':
                doc = ctx.open_ref(rec, ref, 'C4', F['verification'])
                if doc is not None and doc not in docs:
                    docs.append(doc)
        notes = [doc for doc in docs if ctx.filled(ctx.text(doc, F['delivery_note']))]
        if not notes:
            ctx.err('C4', tr('{0} 缺本次「{1}」', where, F['delivery_note']))
            continue
        if len(notes) > 1:
            ctx.miss('C4', tr('{0} 有多份交付说明，当前交付证据的归属未约定', where))
            continue
        note = notes[0]
        evidence = delivery_inline(ctx, note, where)
        linked, unverifiable, external_verification = linked_delivery_evidence(ctx, note, where)
        evidence.extend(linked)
        if evidence:
            for number, (head, fields, base) in enumerate(evidence, 1):
                for problem in verification_entry_problems(ctx, fields, base):
                    ctx.err('C4', tr('{0} 的交付说明验证条目{1}', where, problem))
                cmd = fields.get(F['command'], '')
                out = fields.get(F['output'], '')
                mismatch = evidence_sanity_warning(head, cmd, out)
                if mismatch:
                    label = head[:12] or tr('第 {0} 条', number)
                    ctx.warn('C4', tr(
                        '任务 {0} 已验证「{1}」声称浏览器/截图/QA验证（命中：{2}），但「{3}」仅运行静态/隐私检查（{4}），请核对是否贴错命令',
                        tid, label, mismatch, F['command'], cmd[:60],
                    ))
        elif len(ctx.errs['C4']) != errors_before or unverifiable:
            continue
        elif external_verification or any(ctx.entries(doc, F['verified']) for doc in docs if doc != note) or any(
            ref['kind'] == 'external' for ref in verification_refs
        ):
            ctx.miss('C4', tr('{0} 验证外置，交付说明是否必须引用外置验证未约定', where))
        else:
            ctx.err('C4', tr('{0} 的交付说明缺「{1}」和「{2}」', where, F['command'], F['output']))

RULES = (
    ('F17', '用户经验判断'),
    ('F18', '产品需求文档'),
    ('F19', '项目总览'),
    ('F20', '选型条件'),
    ('C1', '新增对象决策入口'),
    ('C2', '编号追溯与孤儿项'),
    ('C3', '验收场景入口'),
    ('C13', '重要决策'),
    ('C4', '交付说明的验证证据'),
)


def check(root, loc, today, *, selections=(), decisions=()):
    ctx = Context(root, loc, today)
    registered = ('project', 'project_overview', 'traceability')
    status_file = ctx.root / 'piton' / 'status.md'
    has_clean_status = status_file.is_file() and not ctx.errs['F9']
    if not (ctx.recs or selections or decisions
            or any((ctx.root / 'piton' / loc['path'][key]).exists() for key in registered)
            or ctx.errs['F9'] or has_clean_status):
        ctx.err('输入', tr('piton/ 下没有项目、任务、总览或追溯记录'))
    check_experience(ctx)
    check_prd(ctx)
    check_project_overview(ctx)
    check_selection(ctx, selections)
    check_decision_link(ctx, decisions)
    check_trace_links(ctx)
    check_acceptance_links(ctx)
    check_important_decision(ctx)
    check_delivery_note(ctx)
    return ctx


def print_results(ctx):
    for rule in ('输入', 'F9'):
        for message in ctx.errs[rule]:
            print(tr('失败｜输入记录：{0}', message))
    absent_rules = {message.split(' ', 1)[0] for message in ctx.absent}
    for rule, label in RULES:
        label = tr(label)
        if ctx.errs[rule]:
            print(tr('失败｜{0} {1}', rule, label))
            for message in ctx.errs[rule]:
                print(f'  - {message}')
        elif rule in absent_rules:
            continue
        elif ctx.counts[rule]:
            print(tr('通过｜{0} {1}（检查 {2} 项）', rule, label, ctx.counts[rule]))
        else:
            print(tr('跳过｜{0} {1}（没有适用的记录）', rule, label))
    for rule, messages in ctx.warnings.items():
        print(tr('提醒｜{0} {1}', rule, tr('验证证据一致性提示')))
        for message in messages:
            print(f'  - {message}')
    for message in ctx.absent:
        print(tr('缺席｜{0}', message))


@localized_cli
def main(argv=None):
    parser = argparse.ArgumentParser(description=tr('只读校验需求前半与决策记录'))
    parser.add_argument('project', nargs='?', default='.', help=tr('项目目录，默认当前目录'))
    parser.add_argument('--locale', help=tr('locale 文件，缺键用套件自带的值回填'))
    parser.add_argument('--today', help=tr('检查日期（YYYY-MM-DD），默认系统日期'))
    parser.add_argument('--selection', action='append', default=[], metavar='LINK',
                        help=tr('适用选型的决策链接，相对项目目录，可重复提供'))
    parser.add_argument('--decision', action='append', nargs=2, default=[], metavar=('OBJECT', 'LINK'),
                        help=tr('新增对象及其决策链接，相对项目目录，可重复提供'))
    args = parser.parse_args(argv)
    try:
        today = parse_today(args.today)
        root = Path(args.project).resolve()
        if not root.is_dir():
            print(tr('失败｜项目目录 {0} 不存在', root))
            return 1
        _, loc = load_locale(root, args.locale, cli=True)
        if loc is None:
            return 1
        ctx = check(root, loc, today, selections=args.selection, decisions=args.decision)
    except (AttributeError, KeyError, OSError, RuntimeError, TypeError, ValueError) as error:
        print(tr('失败｜检查日期、路径或记录配置无法解析：{0}', error))
        return 1
    print_results(ctx)
    return int(any(ctx.errs.values()))


if __name__ == '__main__':
    sys.exit(main())
