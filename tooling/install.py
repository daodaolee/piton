#!/usr/bin/env python3
"""把四档模板、locale、规则和按需能力条目安装到已有项目。"""

import argparse
from os.path import lexists
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
RULE_DIRECTORIES = ('constitution', 'flow', 'paradigms')
TIER_EXAMPLES = (
    ('新功能', ('specification-increment.md', 'behavior-scenarios.md')),
    ('紧急修复', ('recovery-report-and-incident-tracking.md',)),
    ('新项目', ('project-intent-and-boundaries.md', 'confirmation-request-and-response.md')),
)


def copy_if_absent(source, destination):
    if lexists(destination):
        return False
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temporary:
        staged = Path(temporary) / source.name
        staged.write_bytes(source.read_bytes())
        try:
            destination.hardlink_to(staged)
        except FileExistsError:
            return False
    return True


def resolve_profiles(spec, profiles_dir, parser):
    value = spec.strip()
    if not value:
        parser.error('--profiles 不能为空；可用 none、all 或逗号分隔的能力名。')
    if value == 'none':
        return []
    if value == 'all':
        return sorted(path for path in profiles_dir.rglob('*') if path.is_file())

    available = {
        path.stem: path
        for path in sorted(profiles_dir.glob('*.md'))
        if path.name != 'README.md'
    }
    raw_names = [part.strip() for part in value.split(',')]
    if any(not name for name in raw_names):
        parser.error(f'--profiles 包含空项：{spec}')
    if any(name in ('none', 'all') for name in raw_names):
        parser.error('--profiles 的 none/all 不能与具体能力名混用。')

    selected = []
    seen = set()
    unknown = []
    for name in raw_names:
        if name not in available:
            unknown.append(name)
        elif name not in seen:
            seen.add(name)
            selected.append(available[name])
    if unknown:
        choices = ', '.join(sorted(available))
        parser.error(f'未知能力条目：{", ".join(unknown)}；可选：{choices}')
    return selected


def resolve_layout(lang):
    if (ROOT / 'templates' / lang).is_dir():
        return ROOT / 'locales' / f'{lang}.json', ROOT / 'templates' / lang, ROOT / lang
    return ROOT / 'assets' / 'locales' / f'{lang}.json', ROOT / 'assets' / 'templates' / lang, ROOT / 'references'


def collect_install_files(lang, profile_files):
    locale, templates, content_root = resolve_layout(lang)
    profiles_dir = content_root / 'profiles'
    files = [(locale, Path('locales') / locale.name), (templates / 'status.md', Path('status.md'))]
    directories = [(templates, 'templates')]
    directories.extend((content_root / name, name) for name in RULE_DIRECTORIES)
    for directory, name in directories:
        for source in sorted(directory.rglob('*')):
            if source.is_file() and source != templates / 'status.md':
                files.append((source, Path(name) / source.relative_to(directory)))
    for source in profile_files:
        files.append((source, Path('profiles') / source.relative_to(profiles_dir)))
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=('zh',), required=True)
    parser.add_argument(
        '--profiles',
        default='none',
        help='要安装的能力条目：none（默认）、all，或逗号分隔的能力名（如 react,nodejs）',
    )
    parser.add_argument('project', type=Path, help='已有项目目录')
    args = parser.parse_args()
    if not args.project.is_dir():
        parser.error(f'项目目录不存在或不是目录：{args.project}')

    _, _, content_root = resolve_layout(args.lang)
    profile_files = resolve_profiles(args.profiles, content_root / 'profiles', parser)
    files = collect_install_files(args.lang, profile_files)
    harness = args.project / 'harness'

    try:
        tasks = harness / 'tasks'
        try:
            tasks.mkdir(parents=True)
        except FileExistsError:
            if not tasks.is_dir():
                raise
            print('跳过（已存在） harness/tasks/')
        else:
            print('已创建 harness/tasks/')
        for source, relative in files:
            copied = copy_if_absent(source, harness / relative)
            print(f'{"已安装" if copied else "跳过（已存在）"} {Path("harness") / relative}')
    except OSError as error:
        parser.exit(1, f'安装失败：{error}\n')

    for tier, pages in TIER_EXAMPLES:
        links = '、'.join(f'harness/paradigms/{page}#最小示例' for page in pages)
        print(f'{tier}的记录示例见 {links}')
    if not profile_files:
        print('未安装能力条目；选型后可按需使用 --profiles <名称,...> 或 --profiles all 补装。')
    print('可按需将 harness/templates/AGENTS.md 复制到项目根目录。')


if __name__ == '__main__':
    main()
