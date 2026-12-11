#!/usr/bin/env python3
"""Verify the checkout and build Agent Skill archives and SHA-256 checksums."""

import argparse
import hashlib
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME_RE = re.compile(r'^name:\s*([a-z0-9][a-z0-9-]*)\s*$', re.M)


def default_skill_name(lang):
    skill_md = ROOT / 'templates' / 'skill' / lang / 'SKILL.md'
    match = SKILL_NAME_RE.search(skill_md.read_text(encoding='utf-8'))
    if not match:
        raise ValueError(f'{skill_md} needs a valid frontmatter name')
    return match.group(1)


def sha256_file(path):
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for chunk in iter(lambda: handle.read(65536), b''):
            digest.update(chunk)
    return digest.hexdigest()


def git_dirty_files():
    result = subprocess.run(
        ['git', 'status', '--porcelain'],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        return None
    return [line for line in result.stdout.splitlines() if line.strip()]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=('en', 'zh'), default='zh')
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'dist', help='Artifact output directory (default: dist/)')
    parser.add_argument('--skill-name', default=None, help='Skill directory name (must match SKILL.md frontmatter)')
    parser.add_argument('--tag', default=None, help='Check the release tag, such as v0.2.0, against VERSION')
    parser.add_argument('--allow-dirty', action='store_true', help='Allow uncommitted changes for a local test build')
    parser.add_argument('--skip-verify', action='store_true', help='Skip verify.py for debugging')
    args = parser.parse_args()

    if not args.allow_dirty:
        dirty = git_dirty_files()
        if dirty:
            print('FAIL | Release builds require a clean worktree. Use --allow-dirty for a local test build.', file=sys.stderr)
            for line in dirty[:10]:
                print(f'  {line}', file=sys.stderr)
            return 2

    env = {**os.environ, 'PYTHONDONTWRITEBYTECODE': '1'}
    if not args.skip_verify:
        verify_cmd = [sys.executable, '-B', str(ROOT / 'maintenance/verify.py')]
        if args.tag:
            verify_cmd.extend(['--tag', args.tag])
        verified = subprocess.run(verify_cmd, cwd=ROOT, env=env)
        if verified.returncode != 0:
            return verified.returncode

    version = (ROOT / 'VERSION').read_text(encoding='utf-8').strip()
    skill_name = default_skill_name(args.lang)
    if args.skill_name and args.skill_name != skill_name:
        parser.error(f'--skill-name must match the name in SKILL.md ({skill_name}).')
    out_dir = args.output_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f'piton-{args.lang}-v{version}'
    tar_path = out_dir / f'{stem}.tar.gz'
    zip_path = out_dir / f'{stem}.zip'

    with tempfile.TemporaryDirectory(prefix='kit-release-') as tmp:
        stage = Path(tmp) / skill_name
        exported = subprocess.run(
            [sys.executable, '-B', str(ROOT / 'tooling/export_skill.py'), '--lang', args.lang, str(stage)],
            cwd=ROOT,
            env=env,
            capture_output=True,
            text=True,
        )
        if exported.returncode != 0:
            print(exported.stderr or exported.stdout, file=sys.stderr)
            return exported.returncode

        with tarfile.open(tar_path, 'w:gz') as archive:
            archive.add(stage, arcname=skill_name)

        with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            for item in sorted(stage.rglob('*')):
                if item.is_file():
                    archive.write(item, arcname=str(Path(skill_name) / item.relative_to(stage)))

    checksum_path = out_dir / f'{stem}.sha256'
    checksums = [
        f'{sha256_file(tar_path)}  {tar_path.name}',
        f'{sha256_file(zip_path)}  {zip_path.name}',
    ]
    checksum_path.write_text('\n'.join(checksums) + '\n', encoding='utf-8')

    print(f'Built release artifacts for v{version}')
    print(f'  - {tar_path}')
    print(f'  - {zip_path}')
    print(f'  - {checksum_path}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
