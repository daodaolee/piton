#!/usr/bin/env python3
"""Diff-triggered anti-silent-skip gate for Piton (--base <git-ref>).

Checks whether substantive runtime/code paths changed between <base> and HEAD
(plus uncommitted local changes) without any corresponding task registration or
update in piton/status.md.
"""

import json
import re
import subprocess
from pathlib import Path

if __package__:
    from .messages import tr
    from .record_io import WORKSPACE_DIR
else:
    from messages import tr
    from record_io import WORKSPACE_DIR


DEFAULT_CODE_GLOBS = (
    'src/**',
    'lib/**',
    'app/**',
    'packages/**',
    'server/**',
    'scripts/**',
    'cmd/**',
    'internal/**',
    'api/**',
    'backend/**',
    'frontend/**',
    'tooling/**',
)

DEFAULT_EXCLUDE_GLOBS = (
    'piton/**',
    'openspec/**',
    'docs/**',
    'dist/**',
    'build/**',
    '.next/**',
    'out/**',
    'coverage/**',
    'node_modules/**',
    '.github/**',
    'tests/**',
    'test/**',
    '**/__tests__/**',
    '**/*.md',
    '**/*.txt',
    '**/*.rst',
    '**/*.test.*',
    '**/*.spec.*',
    '**/test_*.py',
    '**/*_test.go',
)

STATUS_ROW_ADDED = re.compile(r'^\+\s*\|\s*\d+\s*\|', re.M)
STATUS_ROW_PLAIN = re.compile(r'^\s*\|\s*\d+\s*\|', re.M)
WAIVE_TRAILER = re.compile(r'(?:^|\n)\s*(?:Piton-Waive\s*:\s*|\[piton-waive:\s*)([^\n\]]+)', re.I)


def glob_to_regex(pattern):
    """Translate a POSIX glob supporting '**', '*', and '?' into a full-match regex."""
    norm = pattern.strip().replace('\\', '/').lstrip('./')
    parts = []
    i, n = 0, len(norm)
    while i < n:
        if norm[i:i + 3] == '**/':
            parts.append('(?:.*/)?')
            i += 3
        elif norm[i:i + 2] == '**':
            parts.append('.*')
            i += 2
        elif norm[i] == '*':
            parts.append('[^/]*')
            i += 1
        elif norm[i] == '?':
            parts.append('[^/]')
            i += 1
        else:
            parts.append(re.escape(norm[i]))
            i += 1
    return re.compile('^' + ''.join(parts) + '$')


def match_glob(rel_posix, pattern):
    return glob_to_regex(pattern).fullmatch(rel_posix.replace('\\', '/').lstrip('./')) is not None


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
    raw_code = cfg.get('code_globs')
    raw_excl = cfg.get('exclude_globs')
    code_globs = tuple(str(x) for x in raw_code if isinstance(x, str) and x.strip()) if isinstance(raw_code, list) else None
    excl_globs = tuple(str(x) for x in raw_excl if isinstance(x, str) and x.strip()) if isinstance(raw_excl, list) else None
    return code_globs, excl_globs


def _run_git(root, *args):
    return subprocess.run(
        ['git', '-C', str(root), *args],
        capture_output=True,
        text=True,
        encoding='utf-8',
        errors='replace',
    )


def _changed_files(root, base):
    """Collect normalized POSIX paths changed in <base>...HEAD plus local worktree edits."""
    verify = _run_git(root, 'rev-parse', '--verify', f'{base}^{{commit}}')
    if verify.returncode != 0:
        detail = verify.stderr.strip() or verify.stdout.strip() or f'invalid ref {base}'
        return None, tr('无法解析基准引用「{0}」：{1}', base, detail)

    committed = _run_git(root, 'diff', '--name-only', f'{base}...HEAD')
    if committed.returncode != 0:
        detail = committed.stderr.strip() or committed.stdout.strip()
        return None, tr('git diff 失败：{0}', detail)

    unstaged = _run_git(root, 'diff', '--name-only', 'HEAD')
    untracked = _run_git(root, 'ls-files', '--others', '--exclude-standard')

    files = []
    seen = set()
    for block in (committed.stdout, unstaged.stdout, untracked.stdout):
        for raw in block.splitlines():
            rel = raw.strip().replace('\\', '/')
            if rel and rel not in seen:
                seen.add(rel)
                files.append(rel)
    return files, None


def _status_has_task_update(root, base, changed_set):
    status_rel = f'{WORKSPACE_DIR}/status.md'
    if status_rel not in changed_set:
        return False
    status_path = root / status_rel
    if not status_path.is_file():
        return False

    # Check committed diff against base and working-tree diff against HEAD.
    for diff_args in (
        ('diff', '-U0', f'{base}...HEAD', '--', status_rel),
        ('diff', '-U0', 'HEAD', '--', status_rel),
    ):
        res = _run_git(root, *diff_args)
        if res.returncode == 0 and STATUS_ROW_ADDED.search(res.stdout):
            return True

    # Newly created / untracked piton/status.md with at least one numeric task row.
    tracked = _run_git(root, 'ls-files', '--error-unmatch', status_rel)
    if tracked.returncode != 0:
        try:
            text = status_path.read_text(encoding='utf-8-sig')
        except (OSError, UnicodeError):
            return False
        return bool(STATUS_ROW_PLAIN.search(text))
    return False


def _commit_waiver_reason(root, base):
    log = _run_git(root, 'log', '--format=%B', f'{base}..HEAD')
    if log.returncode != 0:
        return ''
    match = WAIVE_TRAILER.search(log.stdout)
    return match.group(1).strip() if match else ''


def run_diff_gate(root, base, *, code_globs=(), allow_untracked=False):
    """Run the --base diff gate and return a structured result dict."""
    changed, git_error = _changed_files(root, base)
    if git_error:
        return {
            'status': 'fail',
            'base': base,
            'changed_code_files': [],
            'status_updated': False,
            'waived': False,
            'waiver_reason': '',
            'messages': [git_error],
        }

    manifest_code, manifest_excl = load_diff_gate_config(root)
    if code_globs:
        include_globs = tuple(code_globs)
        # When explicit --code-glob is passed, only exclude piton/ records themselves unless manifest specifies more.
        exclude_globs = ('piton/**',) + (manifest_excl or ())
    else:
        include_globs = manifest_code or DEFAULT_CODE_GLOBS
        exclude_globs = manifest_excl if manifest_excl is not None else DEFAULT_EXCLUDE_GLOBS

    code_files = [
        rel for rel in changed
        if any(match_glob(rel, pat) for pat in include_globs)
        and not any(match_glob(rel, pat) for pat in exclude_globs)
    ]

    if not code_files:
        return {
            'status': 'pass',
            'base': base,
            'changed_code_files': [],
            'status_updated': False,
            'waived': False,
            'waiver_reason': '',
            'messages': [],
        }

    status_updated = _status_has_task_update(root, base, set(changed))
    if status_updated:
        return {
            'status': 'pass',
            'base': base,
            'changed_code_files': code_files,
            'status_updated': True,
            'waived': False,
            'waiver_reason': '',
            'messages': [],
        }

    if allow_untracked:
        return {
            'status': 'skip',
            'base': base,
            'changed_code_files': code_files,
            'status_updated': False,
            'waived': True,
            'waiver_reason': '--allow-untracked',
            'messages': [],
        }

    commit_waiver = _commit_waiver_reason(root, base)
    if commit_waiver:
        return {
            'status': 'skip',
            'base': base,
            'changed_code_files': code_files,
            'status_updated': False,
            'waived': True,
            'waiver_reason': f'Piton-Waive: {commit_waiver}',
            'messages': [],
        }

    preview = ', '.join(code_files[:5])
    if len(code_files) > 5:
        preview += f' (+{len(code_files) - 5})'
    msg = tr(
        '基准 {0} 以来检测到 {1} 个代码路径变更（{2}），但 piton/status.md 未新增或更新任务行；请先登记任务（如 piton.py new-task），避免 F7/F15/F16 被静默跳过',
        base, len(code_files), preview,
    )
    return {
        'status': 'fail',
        'base': base,
        'changed_code_files': code_files,
        'status_updated': False,
        'waived': False,
        'waiver_reason': '',
        'messages': [msg],
    }


def add_diff_gate_args(parser):
    parser.add_argument(
        '--base',
        default=None,
        help=tr('对比 git diff <base>...HEAD，检测实质代码改动是否已在 piton/status.md 登记任务（防静默跳过）'),
    )
    parser.add_argument(
        '--code-glob',
        action='append',
        default=[],
        help=tr('配合 --base 使用，指定须受门禁覆盖的代码路径 glob（可重复，覆盖默认路径清单）'),
    )
    parser.add_argument(
        '--allow-untracked',
        action='store_true',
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
