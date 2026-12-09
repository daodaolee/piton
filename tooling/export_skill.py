#!/usr/bin/env python3
"""从 harness-sop-kit 单一源码源导出符合 agentskills.io 规范的自包含 Agent Skill 目录。"""

import argparse
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT_FILES = (
    'install.py',
    'record_io.py',
    'check_small_change.py',
    'check_feature_records.py',
    'check_hotfix_records.py',
    'check_discovery_records.py',
)
REFERENCE_DIRS = ('constitution', 'flow', 'paradigms', 'profiles')
MANAGED_ENTRIES = ('SKILL.md', 'scripts', 'references', 'assets')


def collect_skill_files(lang):
    skill_templates = ROOT / 'templates' / 'skill' / lang
    project_templates = ROOT / 'templates' / lang
    content_root = ROOT / lang
    locale = ROOT / 'locales' / f'{lang}.json'

    pairs = [
        (skill_templates / 'SKILL.md', Path('SKILL.md')),
        (skill_templates / 'record-checklist.md', Path('references/record-checklist.md')),
        (locale, Path('assets/locales') / locale.name),
    ]
    for name in SCRIPT_FILES:
        pairs.append((ROOT / 'tooling' / name, Path('scripts') / name))
    for directory in REFERENCE_DIRS:
        source_dir = content_root / directory
        for source in sorted(source_dir.rglob('*')):
            if source.is_file() and source.suffix != '.pyc' and '__pycache__' not in source.parts:
                pairs.append((source, Path('references') / directory / source.relative_to(source_dir)))
    for source in sorted(project_templates.rglob('*')):
        if source.is_file() and source.suffix != '.pyc' and '__pycache__' not in source.parts:
            pairs.append((source, Path('assets/templates') / lang / source.relative_to(project_templates)))
    return pairs


def prepare_destination(destination, force, parser):
    resolved = destination.resolve()
    if resolved == ROOT.resolve():
        parser.error('输出目录不能是套件仓库根目录。')
    if destination.exists() and not destination.is_dir():
        parser.error(f'输出路径已存在且不是目录：{destination}')
    if destination.exists() and any(destination.iterdir()):
        if not force:
            parser.error(f'输出目录非空：{destination}；如需覆盖导出请传入 --force。')
        for name in MANAGED_ENTRIES:
            target = destination / name
            if target.is_dir():
                shutil.rmtree(target)
            elif target.exists() or target.is_symlink():
                target.unlink()
    destination.mkdir(parents=True, exist_ok=True)


def export_skill(lang, destination, force, parser):
    pairs = collect_skill_files(lang)
    missing = [str(source.relative_to(ROOT)) for source, _ in pairs if not source.is_file()]
    if missing:
        parser.exit(1, f'导出失败，缺少源文件：{", ".join(missing)}\n')
    prepare_destination(destination, force, parser)
    for source, relative in pairs:
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
    return len(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=('zh',), required=True)
    parser.add_argument('--force', action='store_true', help='允许覆盖非空目标目录中的 Skill 产物')
    parser.add_argument('output', type=Path, help='导出的 Skill 目标目录（例如 ~/.agents/skills/harness-sop）')
    args = parser.parse_args()
    try:
        count = export_skill(args.lang, args.output, args.force, parser)
    except OSError as error:
        parser.exit(1, f'导出失败：{error}\n')
    print(f'已导出标准 Agent Skill（{count} 个文件）至 {args.output}')
    print('包含：SKILL.md、scripts/、references/、assets/')


if __name__ == '__main__':
    main()
