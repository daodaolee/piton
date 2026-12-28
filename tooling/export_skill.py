#!/usr/bin/env python3
"""Export a self-contained Piton Agent Skill from the source checkout."""

import argparse
import re
import shutil
from pathlib import Path


if __package__:
    from .messages import localized_cli, tr, use_language
else:
    from messages import localized_cli, tr, use_language

ROOT = Path(__file__).resolve().parents[1]
SCRIPT_FILES = (
    'piton.py',
    'install.py',
    'diff_gate.py',
    'record_io.py',
    'messages.py',
    'messages.en.json',
    'check_small_change.py',
    'check_feature_records.py',
    'check_hotfix_records.py',
    'check_discovery_records.py',
)
SUPPORTED_LANGS = ('en', 'zh')
REFERENCE_DIRS = ('constitution', 'flow', 'paradigms', 'profiles')
MANAGED_ENTRIES = ('SKILL.md', 'scripts', 'references', 'assets')
SKILL_NAME = re.compile(r'^name: ([a-z0-9]+(?:-[a-z0-9]+)*)$', re.M)


def source_files(directory):
    return sorted(
        path for path in directory.rglob('*')
        if path.name != '.DS_Store' and path.suffix != '.pyc' and '__pycache__' not in path.parts and path.is_file()
    )


def collect_skill_files():
    skill_templates = ROOT / 'templates' / 'skill'
    pairs = [
        (skill_templates / 'SKILL.md', Path('SKILL.md')),
        (skill_templates / 'record-checklist.md', Path('references/record-checklist.md')),
        (ROOT / 'tooling' / 'coverage.md', Path('references/coverage.md')),
    ]
    for name in SCRIPT_FILES:
        pairs.append((ROOT / 'tooling' / name, Path('scripts') / name))
    for lang in SUPPORTED_LANGS:
        locale = ROOT / 'locales' / f'{lang}.json'
        pairs.append((locale, Path('assets/locales') / locale.name))
        content_root = ROOT / lang
        for directory in REFERENCE_DIRS:
            source_dir = content_root / directory
            for source in source_files(source_dir):
                pairs.append((source, Path('references') / lang / directory / source.relative_to(source_dir)))
        project_templates = ROOT / 'templates' / lang
        for source in source_files(project_templates):
            pairs.append((source, Path('assets/templates') / lang / source.relative_to(project_templates)))
    return pairs


def prepare_destination(destination, force, parser):
    if destination.resolve() == ROOT.resolve():
        parser.error(tr('输出目录不能是套件仓库根目录。'))
    if destination.exists() and not destination.is_dir():
        parser.error(tr('输出路径已存在且不是目录：{0}', destination))
    if destination.exists() and any(destination.iterdir()):
        if not force:
            parser.error(tr('输出目录非空：{0}；如需覆盖导出请传入 --force。', destination))
        for name in MANAGED_ENTRIES:
            target = destination / name
            if target.is_dir():
                shutil.rmtree(target)
            elif target.exists() or target.is_symlink():
                target.unlink()
    destination.mkdir(parents=True, exist_ok=True)


def export_skill(destination, force, parser):
    pairs = collect_skill_files()
    missing = [str(source.relative_to(ROOT)) for source, _ in pairs if not source.is_file()]
    if missing:
        parser.exit(1, tr('导出失败，缺少源文件：{0}\n', ', '.join(missing)))
    prepare_destination(destination, force, parser)
    for source, relative in pairs:
        target = destination / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
    return len(pairs)


def check_skill(destination, parser):
    pairs = collect_skill_files()
    missing_sources = [str(source.relative_to(ROOT)) for source, _ in pairs if not source.is_file()]
    if missing_sources:
        parser.exit(1, tr('校验失败，缺少源文件：{0}\n', ', '.join(missing_sources)))
    if not destination.is_dir():
        print(tr('失败｜目标 Skill 目录不存在：{0}', destination))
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
                if item.name != '.DS_Store' and item.is_file():
                    actual[item.relative_to(destination).as_posix()] = item.read_bytes()

    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    changed = sorted(k for k in set(expected) & set(actual) if expected[k] != actual[k])

    if not missing and not extra and not changed:
        print(tr('通过｜{0} 与主仓源码完全一致（{1} 个文件）', destination, len(expected)))
        return 0

    print(tr('失败｜{0} 与主仓源码存在漂移：', destination))
    for path in missing:
        print(tr('  缺少：{0}', path))
    for path in changed:
        print(tr('  不一致：{0}', path))
    for path in extra:
        print(tr('  多余：{0}', path))
    return 1


@localized_cli
def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--force', action='store_true', help=tr('允许覆盖非空目标目录中的 Skill 产物'))
    parser.add_argument('--check', action='store_true', help=tr('只读校验目标目录是否与主仓源码一致'))
    parser.add_argument('output', type=Path, help=tr('导出的 Skill 目标目录（例如 ~/.agents/skills/piton）'))
    args = parser.parse_args(argv)
    use_language('en')
    if args.check and args.force:
        parser.error(tr('--check 与 --force 不能同时使用。'))
    if args.output.resolve() == ROOT.resolve():
        parser.error(tr('输出目录不能是套件仓库根目录。'))
    entry = ROOT / 'templates' / 'skill' / 'SKILL.md'
    if entry.is_file():
        name = SKILL_NAME.search(entry.read_text(encoding='utf-8'))
        if not name or len(name[1]) > 64:
            parser.error(tr('{0} 缺少有效的 Skill name。', entry))
        if args.output.name != name[1]:
            parser.error(tr('目标目录名称须与 Skill name 一致：{0}', name[1]))
    if args.check:
        raise SystemExit(check_skill(args.output, parser))
    try:
        count = export_skill(args.output, args.force, parser)
    except OSError as error:
        parser.exit(1, tr('导出失败：{0}\n', error))
    print(tr('已导出标准 Agent Skill（{0} 个文件）至 {1}', count, args.output))
    print(tr('包含：SKILL.md、scripts/、references/、assets/'))


if __name__ == '__main__':
    main()
