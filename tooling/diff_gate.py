#!/usr/bin/env python3
"""Diff-triggered anti-silent-skip gate for Piton (--base <git-ref>).

Checks whether substantive runtime/code paths changed between <base> and HEAD
(plus uncommitted local changes) without a real numeric task addition or cell
update in piton/status.md.
"""

import json
import re
import subprocess
from pathlib import Path

if __package__:
    from .messages import tr
    from .record_io import WORKSPACE_DIR, parse_table
else:
    from messages import tr
    from record_io import WORKSPACE_DIR, parse_table


DEFAULT_CODE_GLOBS = (
    'src/**', 'lib/**', 'app/**', 'packages/**', 'server/**', 'scripts/**',
    'cmd/**', 'internal/**', 'api/**', 'backend/**', 'frontend/**', 'tooling/**',
)
DEFAULT_EXCLUDE_GLOBS = (
    'piton/**', 'openspec/**', 'docs/**', 'dist/**', 'build/**', '.next/**',
    'out/**', 'coverage/**', 'node_modules/**', '.github/**',
    'tests/**', 'test/**', '**/__tests__/**',
    '**/*.md', '**/*.txt', '**/*.rst', '**/*.test.*', '**/*.spec.*',
    '**/test_*.py', '**/*_test.go',
)
WAIVE_TRAILER = re.compile(r'(?:^|\n)\s*(?:Piton-Waive\s*:\s*|\[piton-waive:\s*)([^\n\]]+)', re.I)


def glob_to_regex(pattern):
    """Translate a POSIX glob supporting '**', '*', and '?' into a full-match regex."""
    norm = pattern.strip().replace('\\', '/').lstrip('./')
    parts, i, n = [], 0, len(norm)
    while i < n:
        if norm[i:i + 3] == '**/':
            parts.append('(?:.*/)?')
            i += 3
        elif norm[i:i + 2] == '**':
            parts.append('.*')
            i += 2
        elif norm[i] in ('*', '?'):
            parts.append('[^/]*' if norm[i] == '*' else '[^/]')
            i += 1
        else:
            parts.append(re.escape(norm[i]))
            i += 1
    return re.compile('^' + ''.join(parts) + '$')


def match_glob(rel_posix, pattern):
    return glob_to_regex(pattern).fullmatch(rel_posix.replace('\\', '/').lstrip('./')) is not None


def _result(status, base, *, changed_code_files=(), status_updated=False, waived=False, waiver_reason='', messages=()):
    return {
        'status': status,
        'base': base,
        'changed_code_files': list(changed_code_files),
        'status_updated': status_updated,
        'waived': waived,
        'waiver_reason': waiver_reason,
        'messages': list(messages),
    }


def load_diff_gate_config(root):
    """Read optional diff_gate config from piton/.piton-manifest.json."""
    manifest_path = root / WORKSPACE_DIR / '.piton-manifest.json'
    if not manifest_path.is_file():
        return None, None
    try:
        data = json.loads(manifest_path.read_text(encoding='utf-8'))
    except (OSError, UnicodeError, ValueError):
        return None, None
    cfg = data.get('diff_gate') if isinstance(data, dict) else None
    if not isinstance(cfg, dict):
        return None, None
    code_globs = tuple(str(x) for x in cfg['code_globs'] if isinstance(x, str) and x.strip()) if isinstance(cfg.get('code_globs'), list) else None
    excl_globs = tuple(str(x) for x in cfg['exclude_globs'] if isinstance(x, str) and x.strip()) if isinstance(cfg.get('exclude_globs'), list) else None
    return code_globs, excl_globs


def _run_git(root, *args):
    return subprocess.run(
        ['git', '-c', 'core.quotePath=false', '-C', str(root), *args],
        capture_output=True, text=True, encoding='utf-8', errors='replace',
    )


def _merge_base_and_prefix(root, base):
    verify = _run_git(root, 'rev-parse', '--verify', f'{base}^{{commit}}')
    if verify.returncode != 0:
        detail = verify.stderr.strip() or verify.stdout.strip() or f'invalid ref {base}'
        return None, '', tr('无法解析基准引用「{0}」：{1}', base, detail)
    mb = _run_git(root, 'merge-base', base, 'HEAD')
    merge_base = mb.stdout.strip() if mb.returncode == 0 and mb.stdout.strip() else verify.stdout.strip()
    prefix = _run_git(root, 'rev-parse', '--show-prefix').stdout.strip().replace('\\', '/')
    return merge_base, prefix, None


def _collect_paths(*outputs):
    files, seen = [], set()
    for block in outputs:
        for raw in block.splitlines():
            rel = raw.strip().replace('\\', '/')
            if rel and rel not in seen:
                seen.add(rel)
                files.append(rel)
    return files


def _changed_files(root, base):
    """Return (committed_files, worktree_files, error) relative to root."""
    committed = _run_git(root, 'diff', '--relative', '--name-only', f'{base}...HEAD')
    if committed.returncode != 0:
        detail = committed.stderr.strip() or committed.stdout.strip()
        return [], [], tr('git diff 失败：{0}', detail)
    unstaged = _run_git(root, 'diff', '--relative', '--name-only', 'HEAD')
    untracked = _run_git(root, 'ls-files', '--others', '--exclude-standard')
    return _collect_paths(committed.stdout), _collect_paths(unstaged.stdout, untracked.stdout), None


def _numeric_status_rows(text):
    """Parse piton/status.md via record_io.parse_table into column-order-independent {tid: sorted_sigs}."""
    header, rows = parse_table(text)
    if not header or not rows:
        return {}
    id_col = next(
        (c for c in header
         if all(not r.get(c, '').strip() or r.get(c, '').strip().isdigit() for r in rows)
         and any(r.get(c, '').strip().isdigit() for r in rows)),
        header[0],
    )
    by_id = {}
    for row in rows:
        tid = row.get(id_col, '').strip()
        if tid.isdigit():
            sig = tuple(sorted((col.strip(), row.get(col, '').strip()) for col in header))
            by_id.setdefault(tid, []).append(sig)
    return {tid: sorted(sigs) for tid, sigs in by_id.items()}


def _status_has_task_update(root, merge_base, prefix):
    """Compare numeric rows in current on-disk piton/status.md against <merge_base>."""
    status_path = root / WORKSPACE_DIR / 'status.md'
    if not status_path.is_file():
        return False
    try:
        current_rows = _numeric_status_rows(status_path.read_text(encoding='utf-8-sig'))
    except (OSError, UnicodeError):
        return False
    if not current_rows:
        return False
    show = _run_git(root, 'show', f'{merge_base}:{prefix}{WORKSPACE_DIR}/status.md')
    base_rows = _numeric_status_rows(show.stdout) if show.returncode == 0 else {}
    return any(tid not in base_rows or rows != base_rows[tid] for tid, rows in current_rows.items())


def _is_code_file(rel, include_globs, exclude_globs):
    return (any(match_glob(rel, pat) for pat in include_globs)
            and not any(match_glob(rel, pat) for pat in exclude_globs))


def _commit_waiver_reason(root, merge_base, worktree_code, include_globs, exclude_globs):
    """Honor Piton-Waive only when worktree has no code edits and every code-touching commit waives."""
    if worktree_code:
        return ''
    revs = _run_git(root, 'rev-list', '--parents', f'{merge_base}..HEAD')
    if revs.returncode != 0:
        return ''
    reasons = []
    for line in revs.stdout.splitlines():
        parts = line.split()
        if not parts:
            continue
        sha = parts[0]
        diff_args = (
            ('diff-tree', '--cc', '--no-commit-id', '--name-only', '-r', '--relative', sha)
            if len(parts) > 2 else
            ('diff-tree', '--no-commit-id', '--name-only', '-r', '--relative', '--root', sha)
        )
        touched = _run_git(root, *diff_args)
        if touched.returncode != 0:
            return ''
        if not any(_is_code_file(p, include_globs, exclude_globs) for p in _collect_paths(touched.stdout)):
            continue
        msg = _run_git(root, 'log', '-1', '--format=%B', sha)
        match = WAIVE_TRAILER.search(msg.stdout) if msg.returncode == 0 else None
        if not match or not match.group(1).strip():
            return ''
        reasons.append(match.group(1).strip())
    return reasons[0] if reasons else ''


def _globs_for(root, code_globs):
    manifest_code, manifest_excl = load_diff_gate_config(root)
    if code_globs:
        return tuple(code_globs), ('piton/**',) + (manifest_excl or ())
    return manifest_code or DEFAULT_CODE_GLOBS, (manifest_excl if manifest_excl is not None else DEFAULT_EXCLUDE_GLOBS)


def run_diff_gate(root, base, *, code_globs=(), allow_untracked=False):
    """Run the --base diff gate and return a structured result dict."""
    merge_base, prefix, git_error = _merge_base_and_prefix(root, base)
    if git_error:
        return _result('fail', base, messages=[git_error])
    committed, worktree, diff_error = _changed_files(root, base)
    if diff_error:
        return _result('fail', base, messages=[diff_error])

    include_globs, exclude_globs = _globs_for(root, code_globs)
    all_changed = _collect_paths('\n'.join(committed), '\n'.join(worktree))
    code_files = [p for p in all_changed if _is_code_file(p, include_globs, exclude_globs)]
    if not code_files:
        return _result('pass', base)
    if _status_has_task_update(root, merge_base, prefix):
        return _result('pass', base, changed_code_files=code_files, status_updated=True)
    if allow_untracked:
        return _result('skip', base, changed_code_files=code_files, waived=True, waiver_reason='--allow-untracked')

    worktree_code = [p for p in worktree if _is_code_file(p, include_globs, exclude_globs)]
    waiver = _commit_waiver_reason(root, merge_base, worktree_code, include_globs, exclude_globs)
    if waiver:
        return _result('skip', base, changed_code_files=code_files, waived=True, waiver_reason=f'Piton-Waive: {waiver}')

    preview = ', '.join(code_files[:5]) + (f' (+{len(code_files) - 5})' if len(code_files) > 5 else '')
    msg = tr(
        '基准 {0} 以来检测到 {1} 个代码路径变更（{2}），但 piton/status.md 未新增或更新任务行；请先登记任务（如 piton.py new-task），避免 F7/F15/F16 被静默跳过',
        base, len(code_files), preview,
    )
    return _result('fail', base, changed_code_files=code_files, messages=[msg])


def add_diff_gate_args(parser):
    parser.add_argument(
        '--base', default=None,
        help=tr('对比 git diff <base>...HEAD，检测实质代码改动是否已在 piton/status.md 登记任务（防静默跳过）'),
    )
    parser.add_argument(
        '--code-glob', action='append', default=[],
        help=tr('配合 --base 使用，指定须受门禁覆盖的代码路径 glob（可重复，覆盖默认路径清单）'),
    )
    parser.add_argument(
        '--allow-untracked', action='store_true',
        help=tr('配合 --base 使用，显式放行未登记任务的变更并输出跳过提示'),
    )


def print_diff_gate_result(result):
    label = tr('基准变更门禁')
    if result['status'] == 'fail':
        print(tr('失败｜{0} {1}', 'DIFF', label))
        for message in result['messages']:
            print(f'  - {message}')
        return
    if result['status'] == 'skip':
        print(tr('跳过｜DIFF {0}（基准 {1}；已显式放行：{2}，涉及 {3} 个代码文件）',
                 label, result['base'], result['waiver_reason'], len(result['changed_code_files'])))
        return
    if result['changed_code_files']:
        print(tr('通过｜DIFF {0}（基准 {1}：检测到 {2} 个代码文件变更，piton/status.md 已有任务更新）',
                 label, result['base'], len(result['changed_code_files'])))
    else:
        print(tr('通过｜DIFF {0}（基准 {1}：无实质代码路径变更）', label, result['base']))
