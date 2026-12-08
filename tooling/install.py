#!/usr/bin/env python3
"""把四档模板、locale、规则和能力条目安装到已有项目。"""

import argparse
from os.path import lexists
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
RULE_DIRECTORIES = ('constitution', 'flow', 'paradigms', 'profiles')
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=('zh',), required=True)
    parser.add_argument('project', type=Path, help='已有项目目录')
    args = parser.parse_args()
    if not args.project.is_dir():
        parser.error(f'项目目录不存在或不是目录：{args.project}')

    harness = args.project / 'harness'
    locale = ROOT / 'locales' / f'{args.lang}.json'
    templates = ROOT / 'templates' / args.lang
    files = [(locale, Path('locales') / locale.name), (templates / 'status.md', Path('status.md'))]
    directories = [(templates, 'templates')]
    directories.extend((ROOT / args.lang / name, name) for name in RULE_DIRECTORIES)
    for directory, name in directories:
        for source in sorted(directory.rglob('*')):
            if source.is_file() and source != templates / 'status.md':
                files.append((source, Path(name) / source.relative_to(directory)))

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
            result = '已安装' if copied else '跳过（已存在）'
            print(f'{result} {Path("harness") / relative}')
    except OSError as error:
        parser.exit(1, f'安装失败：{error}\n')

    for tier, pages in TIER_EXAMPLES:
        links = '、'.join(f'harness/paradigms/{page}#最小示例' for page in pages)
        print(f'{tier}的记录示例见 {links}')
    print('可按需将 harness/templates/AGENTS.md 复制到项目根目录。')


if __name__ == '__main__':
    main()
