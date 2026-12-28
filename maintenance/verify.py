#!/usr/bin/env python3
"""Run project checks and verify versions, Skill exports, and bytecode cleanliness."""

import argparse
import os
import re
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SEMVER_RE = re.compile(r'^\d+\.\d+\.\d+$')
SKILL_VERSION_RE = re.compile(r'^\s*version:\s*"([^"]+)"\s*$', re.M)
PYPROJECT_VERSION_RE = re.compile(r'^version\s*=\s*"([^"]+)"\s*$', re.M)
LANDING_VERSION_RE = re.compile(r'\bv(\d+\.\d+\.\d+)\b')


def check_versions(expected_tag=None):
    version_file = ROOT / 'VERSION'
    if not version_file.is_file():
        return 'Missing root VERSION file'
    version = version_file.read_text(encoding='utf-8').strip()
    if not SEMVER_RE.fullmatch(version):
        return f'VERSION must be X.Y.Z. Found {version!r}.'

    skill_md = ROOT / 'templates' / 'skill' / 'SKILL.md'
    match = SKILL_VERSION_RE.search(skill_md.read_text(encoding='utf-8'))
    if not match or match.group(1) != version:
        return f'{skill_md.relative_to(ROOT)} must set metadata.version to {version}'

    pyproject = ROOT / 'pyproject.toml'
    if pyproject.is_file():
        py_match = PYPROJECT_VERSION_RE.search(pyproject.read_text(encoding='utf-8'))
        if not py_match or py_match.group(1) != version:
            return f'pyproject.toml must set project.version to {version}'

    zh_const = re.search(r'^版本 (\d+\.\d+\.\d+)$', (ROOT / 'zh/constitution/constitution.md').read_text(encoding='utf-8'), re.M)
    en_const = re.search(r'^Version (\d+\.\d+\.\d+)$', (ROOT / 'en/constitution/constitution.md').read_text(encoding='utf-8'), re.M)
    if not zh_const or not en_const or zh_const.group(1) != en_const.group(1):
        return 'zh and en constitution versions must match'

    landing_html = ROOT / 'docs' / 'index.html'
    if landing_html.is_file():
        found_versions = set(LANDING_VERSION_RE.findall(landing_html.read_text(encoding='utf-8')))
        if found_versions != {version}:
            return f'docs/index.html version markers {sorted(found_versions)} must match VERSION={version}'

    if expected_tag:
        normalized = expected_tag[1:] if expected_tag.startswith('v') else expected_tag
        if normalized != version:
            return f'Release tag {expected_tag} differs from VERSION={version}'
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
        print(f'FAIL | {title}')
        if result.stdout.strip():
            print(result.stdout.rstrip())
        if result.stderr.strip():
            print(result.stderr.rstrip())
        return False
    print(f'PASS | {title}')
    for line in result.stdout.splitlines():
        if line.startswith(('提示｜', '  - profiles/')):
            print(line)
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--max-age-days', type=int, default=0, help='Number of days before a profile review is overdue')
    parser.add_argument('--fail-on-stale', action='store_true', help='Fail when a profile review is overdue')
    parser.add_argument('--tag', default=None, help='Check the release tag, such as v0.2.0, against VERSION')
    args = parser.parse_args()

    py = [sys.executable, '-B']
    profiles_cmd = [*py, 'maintenance/profiles/check.py']
    if args.max_age_days > 0:
        profiles_cmd.extend(['--max-age-days', str(args.max_age_days)])
        if args.fail_on_stale:
            profiles_cmd.append('--fail-on-stale')

    steps = (
        ('L0 constitution consistency', [*py, 'maintenance/constitution/build.py', '--check']),
        ('L1 workflow and scenarios', [*py, 'maintenance/flow/check.py']),
        ('L2 record guides and budgets', [*py, 'maintenance/paradigms/check.py']),
        ('L3 technology profile format', profiles_cmd),
        ('L3 technology profile tests', [*py, 'maintenance/profiles/test_check.py']),
        ('Tooling and localization tests', [*py, '-m', 'unittest', 'discover', '-s', 'tooling', '-p', 'test_*.py']),
        ('Agent Skill matches source', [*py, 'tooling/export_skill.py', '--check', 'skills/piton']),
    )

    ok = True
    version_error = check_versions(args.tag)
    if version_error:
        print(f'FAIL | Version consistency: {version_error}')
        ok = False
    else:
        version = (ROOT / 'VERSION').read_text(encoding='utf-8').strip()
        suffix = f', matches tag {args.tag}' if args.tag else ''
        print(f'PASS | Version consistency (v{version}{suffix})')

    for title, command in steps:
        if not run_step(title, command):
            ok = False

    leftovers = find_bytecode()
    if leftovers:
        print(f'FAIL | Python bytecode remains: {", ".join(leftovers)}')
        ok = False
    else:
        print('PASS | No __pycache__ directories or .pyc files')

    return 0 if ok else 1


if __name__ == '__main__':
    raise SystemExit(main())
