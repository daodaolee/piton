#!/usr/bin/env python3
"""从 piton 单一源码源导出符合 agentskills.io 规范的自包含 Agent Skill 目录。"""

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


def source_files(directory):
    return sorted(
        path for path in directory.rglob('*')
        if path.name != '.DS_Store' and path.suffix != '.pyc' and '__pycache__' not in path.parts and path.is_file()
    )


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
        for source in source_files(source_dir):
            pairs.append((source, Path('references') / directory / source.relative_to(source_dir)))
    for source in source_files(project_templates):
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


def check_skill(lang, destination, parser):
    pairs = collect_skill_files(lang)
    missing_sources = [str(source.relative_to(ROOT)) for source, _ in pairs if not source.is_file()]
    if missing_sources:
        parser.exit(1, f'校验失败，缺少源文件：{", ".join(missing_sources)}\n')
    if not destination.is_dir():
        print(f'失败｜目标 Skill 目录不存在：{destination}')
        return 1

    expected = {}
    for source, relative in pairs:
        expected[relative.as_posix()] = source.read_bytes()

    actual = {}
    skill_md = destination / 'SKILL.md'
    if skill_md.is_file():
        actual['SKILL.md'] = skill_md.read_bytes()
    for directory in ('scripts', 'references', 'assets'):
        root_dir = destination / directory
        if root_dir.is_dir():
            for item in sorted(root_dir.rglob('*')):
                if item.is_file():
                    actual[item.relative_to(destination).as_posix()] = item.read_bytes()

    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    changed = sorted(k for k in set(expected) & set(actual) if expected[k] != actual[k])

    if not missing and not extra and not changed:
        print(f'通过｜{destination} 与主仓源码完全一致（{len(expected)} 个文件）')
        return 0

    print(f'失败｜{destination} 与主仓源码存在漂移：')
    for path in missing:
        print(f'  缺少：{path}')
    for path in changed:
        print(f'  不一致：{path}')
    for path in extra:
        print(f'  多余：{path}')
    return 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=('zh',), required=True)
    parser.add_argument('--force', action='store_true', help='允许覆盖非空目标目录中的 Skill 产物')
    parser.add_argument('--check', action='store_true', help='只读校验目标目录是否与主仓源码一致')
    parser.add_argument('output', type=Path, help='导出的 Skill 目标目录（例如 ~/.agents/skills/piton）')
    args = parser.parse_args()
    if args.check and args.force:
        parser.error('--check 与 --force 不能同时使用。')
    if args.check:
        raise SystemExit(check_skill(args.lang, args.output, parser))
    try:
        count = export_skill(args.lang, args.output, args.force, parser)
    except OSError as error:
        parser.exit(1, f'导出失败：{error}\n')
    print(f'已导出标准 Agent Skill（{count} 个文件）至 {args.output}')
    print('包含：SKILL.md、scripts/、references/、assets/')


if __name__ == '__main__':
    main()
