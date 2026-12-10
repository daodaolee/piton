#!/usr/bin/env python3
"""只读校验并构建对外发布的标准 Agent Skill 归档包与 SHA-256 校验和（不执行 git tag 或 push）。"""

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
        raise ValueError(f'{skill_md} 缺少合法 frontmatter name')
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
    parser.add_argument('--lang', choices=('zh',), default='zh')
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'dist', help='产物输出目录，默认 dist/')
    parser.add_argument('--skill-name', default=None, help='归档内顶层 Skill 目录名（默认读取 SKILL.md frontmatter name）')
    parser.add_argument('--tag', default=None, help='校验发布标签（如 v0.2.0）与 VERSION 一致')
    parser.add_argument('--allow-dirty', action='store_true', help='允许工作区有未提交改动（仅限本地试打包）')
    parser.add_argument('--skip-verify', action='store_true', help='跳过全量 verify.py（仅调试用）')
    args = parser.parse_args()

    if not args.allow_dirty:
        dirty = git_dirty_files()
        if dirty:
            print('失败｜工作区存在未提交改动，正式发布前请先提交；试打包可加 --allow-dirty：', file=sys.stderr)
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
    skill_name = args.skill_name or default_skill_name(args.lang)
    out_dir = args.output_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = f'{skill_name}-{args.lang}-v{version}'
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

    print(f'已生成发布产物（v{version}）：')
    print(f'  - {tar_path}')
    print(f'  - {zip_path}')
    print(f'  - {checksum_path}')
    print(f'下一步（人工确认后执行）：git tag v{version} && gh release create v{version} {tar_path.name} {zip_path.name} {checksum_path.name}')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
