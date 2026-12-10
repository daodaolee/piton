#!/usr/bin/env python3
"""一键运行主仓全量基线校验、版本号一致性检查与字节码残留检查。"""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SEMVER_RE = re.compile(r'^\d+\.\d+\.\d+$')
SKILL_VERSION_RE = re.compile(r'^\s*version:\s*"([^"]+)"\s*$', re.M)


def check_versions(expected_tag=None):
    version_file = ROOT / 'VERSION'
    if not version_file.is_file():
        return '缺少根目录 VERSION 文件'
    version = version_file.read_text(encoding='utf-8').strip()
    if not SEMVER_RE.fullmatch(version):
        return f'VERSION 须为 X.Y.Z 语义化版本，当前为 {version!r}'

    skill_md = ROOT / 'templates/skill/zh/SKILL.md'
    match = SKILL_VERSION_RE.search(skill_md.read_text(encoding='utf-8'))
    if not match:
        return 'templates/skill/zh/SKILL.md 缺少 metadata.version'
    skill_version = match.group(1)
    if skill_version != version:
        return f'版本不一致：VERSION={version}，SKILL.md={skill_version}'

    if expected_tag:
        normalized = expected_tag[1:] if expected_tag.startswith('v') else expected_tag
        if normalized != version:
            return f'发布标签 {expected_tag} 与 VERSION={version} 不一致'
    return None


def find_bytecode():
    found = []
    for path in ROOT.rglob('*'):
        if '.git' in path.parts:
            continue
        if path.name == '__pycache__' or path.suffix == '.pyc':
            found.append(str(path.relative_to(ROOT)))
    return sorted(found)


def run_step(title, command):
    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    result = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True)
    if result.returncode != 0:
        print(f'失败｜{title}')
        if result.stdout.strip():
            print(result.stdout.rstrip())
        if result.stderr.strip():
            print(result.stderr.rstrip())
        return False
    print(f'通过｜{title}')
    for line in result.stdout.splitlines():
        if line.startswith(('提示｜', '  - profiles/')):
            print(line)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-age-days', type=int, default=0, help='传给 profiles/check.py，提醒超期未复核条目')
    parser.add_argument('--fail-on-stale', action='store_true', help='有超期未复核能力条目时判失败')
    parser.add_argument('--tag', default=None, help='校验发布标签（如 v0.2.0）是否与 VERSION 一致')
    args = parser.parse_args()

    py = [sys.executable, '-B']
    profiles_cmd = [*py, 'maintenance/profiles/check.py']
    if args.max_age_days > 0:
        profiles_cmd.extend(['--max-age-days', str(args.max_age_days)])
        if args.fail_on_stale:
            profiles_cmd.append('--fail-on-stale')

    steps = (
        ('L0 宪法一致性', [*py, 'maintenance/constitution/build.py', '--check']),
        ('L1 流程与场景库', [*py, 'maintenance/flow/check.py']),
        ('L2 范式与预算', [*py, 'maintenance/paradigms/check.py']),
        ('L3 能力条目格式', profiles_cmd),
        ('L3 能力条目单测', [*py, 'maintenance/profiles/test_check.py']),
        ('Tooling 全量单测', [*py, '-m', 'unittest', 'discover', '-s', 'tooling', '-p', 'test_*.py']),
        ('Skill 发布目录零漂移', [*py, 'tooling/export_skill.py', '--lang', 'zh', '--check', 'skills/piton']),
    )

    ok = True
    version_error = check_versions(args.tag)
    if version_error:
        print(f'失败｜版本号一致性：{version_error}')
        ok = False
    else:
        version = (ROOT / 'VERSION').read_text(encoding='utf-8').strip()
        suffix = f'（与标签 {args.tag} 一致）' if args.tag else ''
        print(f'通过｜版本号一致性（v{version}{suffix}）')

    for title, command in steps:
        if not run_step(title, command):
            ok = False

    leftovers = find_bytecode()
    if leftovers:
        print(f'失败｜字节码残留：{", ".join(leftovers)}')
        ok = False
    else:
        print('通过｜无 __pycache__ 或 .pyc 残留')

    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
