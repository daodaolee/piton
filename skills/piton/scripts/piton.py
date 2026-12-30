#!/usr/bin/env python3
"""Unified pure-stdlib CLI for Piton (install, new-task, review-bundle, check)."""

import sys
sys.dont_write_bytecode = True

import argparse
import hashlib
import io
import json
import re
import subprocess
from contextlib import redirect_stdout
from pathlib import Path

if __package__:
    from . import check_discovery_records
    from . import check_feature_records
    from . import check_hotfix_records
    from . import check_small_change
    from . import install as installer
    from .diff_gate import add_diff_gate_args
    from .messages import localized_cli, tr, use_language
    from .record_io import (
        LINK, WORKSPACE_DIR, detect_status_lang, load_locale, manifest_lang,
        parse_record, parse_table, read_locale,
    )
else:
    import check_discovery_records
    import check_feature_records
    import check_hotfix_records
    import check_small_change
    import install as installer
    from diff_gate import add_diff_gate_args
    from messages import localized_cli, tr, use_language
    from record_io import (
        LINK, WORKSPACE_DIR, detect_status_lang, load_locale, manifest_lang,
        parse_record, parse_table, read_locale,
    )


TIER_KEY_MAP = {
    'small-change': 'small_change',
    'feature': 'feature',
    'project': 'project',
    'hotfix': 'hotfix',
}

PROJECT_CI_UNAVAILABLE_GATES = (
    ('C6', '长度、嵌套与重复由项目代码门禁检查，本脚本未判'),
    ('C7', '实际改动文件与声明范围比对由项目门禁检查，本脚本未判'),
    ('C8', '操作前真实备份有效性由项目门禁检查，本脚本未判'),
    ('C9', '临时代码中的待办编号引用由项目门禁检查，本脚本未判'),
    ('C10', '代码中的吞异常、跳过测试或关闭校验由项目门禁检查，本脚本未判'),
    ('C11', '密钥扫描、依赖漏洞、超时与上限配置由项目门禁检查，本脚本未判'),
    ('C12', '契约与实现代码一致性由项目门禁检查，本脚本未判'),
    ('F2', '代码路径与风险信号扫描由项目门禁检查（本脚本仅拦截记录内已登记的风险类别）'),
)


def detect_project_lang(root, explicit=None):
    if explicit in ('en', 'zh'):
        return explicit
    workspace = root / WORKSPACE_DIR
    manifest_path = workspace / installer.MANIFEST_NAME
    if manifest_path.is_file():
        try:
            detected = manifest_lang(read_locale(manifest_path))
            if detected:
                return detected
        except (OSError, UnicodeError, ValueError):
            pass
    for candidate in ('en', 'zh'):
        if (workspace / 'locales' / f'{candidate}.json').is_file():
            return candidate
    status_lang = detect_status_lang(workspace)
    if status_lang:
        return status_lang
    available = installer.available_languages()
    return available[0] if len(available) == 1 else 'en'


def next_task_id(workspace, loc):
    ids = set()
    tasks_dir = workspace / 'tasks'
    if tasks_dir.is_dir():
        for path in tasks_dir.glob('*.md'):
            if path.stem.isdigit():
                ids.add(int(path.stem))
    status_path = workspace / 'status.md'
    if status_path.is_file():
        _, rows = parse_table(status_path.read_text(encoding='utf-8-sig'))
        id_col = loc['field']['task_id']
        for row in rows:
            raw_id = row.get(id_col, '').strip()
            if raw_id.isdigit():
                ids.add(int(raw_id))
    return str(max(ids, default=0) + 1)


def substitute_task_id(text, tid, tier, lang):
    if lang == 'en':
        text = re.sub(r'<TODO: id/([^<>]+)>', rf'{tid}/\1', text)
        text = text.replace('<TODO: id/', f'{tid}/').replace('<TODO: id>', tid)
        if tier == 'project' and tid != '1':
            text = text.replace('Task ID = 1', f'Task ID = {tid}')
            text = text.replace('1/confirmations/', f'{tid}/confirmations/')
            text = text.replace('tasks/1/confirmations/', f'tasks/{tid}/confirmations/')
            text = text.replace('piton/tasks/1.md', f'piton/tasks/{tid}.md')
    else:
        text = re.sub(r'<编号/([^<>]+)>', rf'{tid}/\1', text)
        text = text.replace('<编号/', f'{tid}/').replace('<编号>', tid)
        if tier == 'project' and tid != '1':
            text = text.replace('任务编号 = 1', f'任务编号 = {tid}')
            text = text.replace('1/confirmations/', f'{tid}/confirmations/')
            text = text.replace('tasks/1/confirmations/', f'tasks/{tid}/confirmations/')
            text = text.replace('piton/tasks/1.md', f'piton/tasks/{tid}.md')
    return text


def template_root_for(workspace, lang, tier=None):
    installed = workspace / 'templates'
    marker = (installed / tier / 'task-record.md') if tier else (installed / 'small-change' / 'task-record.md')
    if marker.is_file():
        return installed
    _, bundled, _ = installer.resolve_layout(lang)
    return bundled


def append_status_row(status_path, template_root, tid, tier_label, initial_status, title, lang='en'):
    if not status_path.is_file():
        status_tpl = template_root / 'status.md'
        if not status_tpl.is_file():
            _, bundled, _ = installer.resolve_layout(lang)
            status_tpl = bundled / 'status.md'
        status_path.parent.mkdir(parents=True, exist_ok=True)
        status_path.write_text(status_tpl.read_text(encoding='utf-8'), encoding='utf-8')
    safe_title = title.replace('|', '/').strip()
    row = f'| {tid} | {tier_label} | {initial_status} | [{safe_title}](tasks/{tid}.md) |'
    current = status_path.read_text(encoding='utf-8').rstrip('\n')
    status_path.write_text(f'{current}\n{row}\n', encoding='utf-8')


def cmd_new_task(args):
    root = Path(args.project).resolve()
    if not root.is_dir():
        print(tr('失败｜项目目录 {0} 不存在', root))
        return 2
    lang = detect_project_lang(root, args.lang)
    use_language(lang)
    workspace = root / WORKSPACE_DIR
    locale_path, loc = load_locale(root, args.locale, cli=True, lang=lang)
    if loc is None:
        return 2
    if args.id is not None:
        if not args.id.isdigit():
            print(tr('失败｜任务编号须为纯数字：{0}', args.id))
            return 2
        tid = args.id
    else:
        tid = next_task_id(workspace, loc)

    task_file = workspace / 'tasks' / f'{tid}.md'
    if task_file.exists():
        print(tr('失败｜任务记录已存在：{0}', task_file.relative_to(root)))
        return 1

    tpl_root = template_root_for(workspace, lang, args.tier)
    tier_dir = tpl_root / args.tier
    if not (tier_dir / 'task-record.md').is_file():
        print(tr('失败｜找不到档位模板：{0}', tier_dir))
        return 2

    writes = [(tier_dir / 'task-record.md', task_file, True)]
    if args.tier == 'feature':
        for name in ('specification.md', 'scenarios.md', 'delivery.md', 'review-request.md', 'review-outcome.md'):
            src = tier_dir / name
            if src.is_file():
                writes.append((src, workspace / 'tasks' / tid / name, True))
        conf = tier_dir / 'confirmation.md'
        if conf.is_file():
            writes.append((conf, workspace / 'tasks' / tid / 'confirmations' / 'feature.md', True))
    elif args.tier == 'hotfix':
        rec_report = tier_dir / 'recovery-report.md'
        if rec_report.is_file():
            writes.append((rec_report, workspace / 'tasks' / tid / 'recovery-report.md', True))
    elif args.tier == 'project':
        conf = tier_dir / 'confirmation.md'
        if conf.is_file():
            for gate in ('tier.md', 'intent.md', 'tech.md'):
                writes.append((conf, workspace / 'tasks' / tid / 'confirmations' / gate, True))
        for doc_name in ('project.md', 'overview.md', 'prd.md', 'traceability.md'):
            src = tier_dir / doc_name
            if src.is_file():
                writes.append((src, workspace / doc_name, False))

    created = []
    skipped = []
    for src, dst, is_task_owned in writes:
        if dst.exists() and not is_task_owned:
            skipped.append(dst.relative_to(root).as_posix())
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        content = substitute_task_id(src.read_text(encoding='utf-8'), tid, args.tier, lang)
        dst.write_text(content, encoding='utf-8')
        created.append(dst.relative_to(root).as_posix())

    tier_label = loc['tier'][TIER_KEY_MAP[args.tier]]
    initial_status = loc['status']['pending_confirm'] if args.tier == 'project' else loc['status']['in_progress']
    append_status_row(workspace / 'status.md', tpl_root, tid, tier_label, initial_status, args.title, lang=lang)

    print(tr('已创建任务 {0}（{1}）', tid, tier_label))
    for path in created:
        print(f'  + {path}')
    for path in skipped:
        print(tr('  跳过（已存在） {0}', path))
    print(tr('已更新 {0}', (workspace / 'status.md').relative_to(root).as_posix()))
    return 0


def compute_change_version(root):
    def run_git(*git_args):
        return subprocess.run(
            ['git', '-C', str(root), *git_args],
            capture_output=True, text=True,
        )

    head = run_git('rev-parse', '--short=12', 'HEAD')
    if head.returncode != 0:
        return 'non-git-snapshot', []
    head_sha = head.stdout.strip()
    status = run_git('status', '--porcelain', '--', '.', ':!piton')
    changed_files = [line[3:].strip() for line in status.stdout.splitlines() if line.strip()]
    if not changed_files:
        return f'commit:{head_sha}', []
    diff = run_git('diff', 'HEAD', '--', '.', ':!piton')
    digest = hashlib.sha256()
    digest.update(diff.stdout.encode('utf-8', errors='replace'))
    untracked = run_git('ls-files', '--others', '--exclude-standard', '--', '.', ':!piton')
    for rel in sorted(line.strip() for line in untracked.stdout.splitlines() if line.strip()):
        path = root / rel
        if path.is_file():
            digest.update(rel.encode('utf-8'))
            digest.update(b'\0')
            digest.update(path.read_bytes())
    return f'worktree-diff:{digest.hexdigest()[:12]}@{head_sha}', changed_files


def cmd_review_bundle(args):
    root = Path(args.project).resolve()
    if not root.is_dir():
        print(tr('失败｜项目目录 {0} 不存在', root))
        return 2
    lang = detect_project_lang(root, args.lang)
    use_language(lang)
    _, loc = load_locale(root, args.locale, cli=True, lang=lang)
    if loc is None:
        return 2
    workspace = root / WORKSPACE_DIR
    task_path = workspace / 'tasks' / f'{args.task}.md'
    if not task_path.is_file():
        print(tr('失败｜找不到任务记录：{0}', task_path.relative_to(root)))
        return 1

    F = loc['field']
    names = set(F.values())
    log_fields = {F['command'], F['output']}
    text = task_path.read_text(encoding='utf-8-sig')
    rec = parse_record(text, names, log_fields)
    fields = rec['fields']
    change_version, changed_files = compute_change_version(root)

    linked_materials = []
    seen = set()
    void_mark = loc['item_mark']['void']

    def collect_links(doc_path, doc_rec, keys):
        added = []
        for key in keys:
            if key not in F:
                continue
            field_name = F[key]
            chunks = [doc_rec['fields'].get(field_name, '')]
            for entry in doc_rec['sections'].get(field_name, []):
                chunks.append(entry['head'])
                chunks.extend(entry['fields'].values())
            for raw_val in chunks:
                for line in raw_val.splitlines():
                    if void_mark in line:
                        continue
                    for match in LINK.finditer(line):
                        dest = (match.group(1) or match.group(2) or '').strip()
                        clean_dest = dest.split('#', 1)[0]
                        if not clean_dest or '://' in clean_dest:
                            continue
                        target = (doc_path.parent / clean_dest).resolve()
                        if target.is_file() and target not in seen and (root == target or root in target.parents):
                            seen.add(target)
                            linked_materials.append(target.relative_to(root).as_posix())
                            added.append(target)
        return added

    queue = collect_links(task_path, rec, ('effective_materials', 'confirmation_record', 'verification'))
    while queue:
        current_path = queue.pop(0)
        if current_path.suffix.lower() != '.md':
            continue
        try:
            sub_rec = parse_record(current_path.read_text(encoding='utf-8-sig'), names, log_fields)
        except (OSError, UnicodeError):
            continue
        queue.extend(collect_links(current_path, sub_rec, ('canonical_spec', 'acceptance_scenarios', 'material_version')))

    lines = [
        f'# Independent Review Bundle — Task {args.task}',
        '',
        '> Read-only review request. Exclude superseded/void drafts and implementer self-assessment.',
        '> Check affected callers outside the diff, stale bad patterns or deprecated examples left to be copied, recurring defects that should become hard checks (lint/test/script), and expected load; report only concrete counterexamples (P1/P2...) and list unexamined scope.',
        '',
        '## Metadata',
        f'- Task ID: `{args.task}`',
        f'- Tier and rationale: {fields.get(F["tier_rationale"], "")}',
        f'- Related scope: {fields.get(F["related_scope"], "")}',
        f'- Change version: `{change_version}`',
        '',
        '## Active confirmed materials & verification',
    ]
    if linked_materials:
        for rel in linked_materials:
            lines.append(f'- `{rel}`')
    else:
        lines.append('- (None linked yet — attach confirmed specification/scenarios and verification evidence before review)')
    lines.extend(['', '## Changed files outside piton/'])
    if changed_files:
        for rel in changed_files:
            lines.append(f'- `{rel}`')
    else:
        lines.append('- (Working tree clean relative to HEAD)')
    lines.extend([
        '',
        '## Required output format (F15/F16)',
        '1. Confirm exact `Change version` reviewed.',
        '2. For each blocking or non-blocking finding, give `P<n>`, location & role, concrete trigger/counterexample, smallest fix, and consequence.',
        '3. List unexamined scope explicitly.',
    ])
    bundle = '\n'.join(lines) + '\n'
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(bundle, encoding='utf-8')
        print(tr('已生成纯净送审包：{0}（改动版本：{1}）', out_path, change_version))
    else:
        print(bundle, end='')
    return 0


def run_checker_module(name, module, argv):
    buf = io.StringIO()
    with redirect_stdout(buf):
        code = module.main(argv)
    return {'checker': name, 'exit_code': code, 'output': buf.getvalue()}


def cmd_check(args):
    root = Path(args.project).resolve()
    if not root.is_dir():
        print(tr('失败｜项目目录 {0} 不存在', root))
        return 2
    locale_path, loc = load_locale(root, args.locale, cli=True, lang=args.lang)
    if loc is None:
        return 2

    common = [str(root)]
    if args.locale:
        common.extend(['--locale', args.locale])
    elif args.lang:
        common.extend(['--locale', str(locale_path)])
    if args.today:
        common.extend(['--today', args.today])

    feature_args = list(common)
    if args.base:
        feature_args.extend(['--base', args.base])
    for pattern in args.code_glob or ():
        feature_args.extend(['--code-glob', pattern])
    if args.allow_untracked:
        feature_args.append('--allow-untracked')

    discovery_args = list(common)
    for item in args.selection or ():
        discovery_args.extend(['--selection', item])
    for obj, link in args.decision or ():
        discovery_args.extend(['--decision', obj, link])

    runs = [
        run_checker_module('check_small_change', check_small_change, common),
        run_checker_module('check_feature_records', check_feature_records, feature_args),
        run_checker_module('check_hotfix_records', check_hotfix_records, common),
        run_checker_module('check_discovery_records', check_discovery_records, discovery_args),
    ]

    exit_code = 0
    for item in runs:
        if item['exit_code'] == 2:
            exit_code = 2
            break
        if item['exit_code'] != 0:
            exit_code = 1

    unavailable = [
        {'rule': rule, 'message': tr(msg)}
        for rule, msg in PROJECT_CI_UNAVAILABLE_GATES
    ]

    if args.json:
        payload = {
            'project': str(root),
            'locale': str(locale_path),
            'exit_code': exit_code,
            'checkers': runs,
            'project_gates_unavailable': unavailable,
        }
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return exit_code

    for item in runs:
        print(f'=== {item["checker"]} (exit {item["exit_code"]}) ===')
        if item['output'].strip():
            print(item['output'].rstrip())
    print(tr('=== 项目门禁缺席清单（本包仅校验 piton/ 记录，以下宪法/流程 [脚本] 项须由项目 CI 或 hook 核对） ==='))
    for entry in unavailable:
        print(tr('缺席｜{0} {1}', entry['rule'], entry['message']))
    return exit_code


@localized_cli
def main(argv=None):
    raw_argv = list(sys.argv[1:] if argv is None else argv)
    if raw_argv and raw_argv[0] == 'install':
        try:
            installer.main(raw_argv[1:])
        except SystemExit as exc:
            return exc.code if isinstance(exc.code, int) else 1
        return 0

    parser = argparse.ArgumentParser(
        prog='piton.py',
        description=tr('Piton 统一纯标准库入口：安装升级、新建任务脚手架、生成独立评审包与一键校验'),
    )
    sub = parser.add_subparsers(dest='command', required=True)

    sub.add_parser('install', help=tr('安装或安全升级项目 piton/ 目录（透传 install.py 全部参数）'))

    p_new = sub.add_parser('new-task', help=tr('按档位模板创建任务记录并同步更新 piton/status.md'))
    p_new.add_argument('project', nargs='?', default='.', help=tr('用户项目目录，默认当前目录'))
    p_new.add_argument('--tier', choices=tuple(TIER_KEY_MAP), required=True, help=tr('任务档位'))
    p_new.add_argument('--title', required=True, help=tr('状态总览显示的任务简题'))
    p_new.add_argument('--id', default=None, help=tr('指定纯数字任务编号，默认自动递增'))
    p_new.add_argument('--lang', choices=('en', 'zh'), default=None, help=tr('记录语言，默认从项目清单自动识别'))
    p_new.add_argument('--locale', default=None, help=tr('覆盖项目 locale 文件'))

    p_rev = sub.add_parser('review-bundle', help=tr('生成 F15 独立只读评审包与不可变工作区改动版本标识'))
    p_rev.add_argument('project', nargs='?', default='.', help=tr('用户项目目录，默认当前目录'))
    p_rev.add_argument('--task', required=True, help=tr('任务纯数字编号'))
    p_rev.add_argument('--out', default=None, help=tr('将送审包写入指定文件，默认输出到标准输出'))
    p_rev.add_argument('--lang', choices=('en', 'zh'), default=None, help=tr('记录语言，默认从项目清单自动识别'))
    p_rev.add_argument('--locale', default=None, help=tr('覆盖项目 locale 文件'))

    p_chk = sub.add_parser('check', help=tr('一键运行全部 4 支记录校验脚本并输出项目门禁缺席清单'))
    p_chk.add_argument('project', nargs='?', default='.', help=tr('用户项目目录，默认当前目录'))
    p_chk.add_argument('--lang', choices=('en', 'zh'), default=None, help=tr('记录语言，默认从项目清单自动识别'))
    p_chk.add_argument('--locale', default=None, help=tr('覆盖项目 locale 文件'))
    p_chk.add_argument('--today', default=None, help=tr('检查日期（YYYY-MM-DD），默认系统日期'))
    p_chk.add_argument('--selection', action='append', default=[], help=tr('需要核对 F20 的选型决策相对路径，可重复'))
    p_chk.add_argument('--decision', nargs=2, action='append', metavar=('OBJECT', 'LINK'), default=[], help=tr('需要核对 C1 的新增对象与决策路径，可重复'))
    add_diff_gate_args(p_chk)
    p_chk.add_argument('--json', action='store_true', help=tr('以 JSON 输出聚合结果'))

    args = parser.parse_args(raw_argv)
    if args.command == 'new-task':
        return cmd_new_task(args)
    if args.command == 'review-bundle':
        return cmd_review_bundle(args)
    if args.command == 'check':
        return cmd_check(args)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
