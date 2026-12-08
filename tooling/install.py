#!/usr/bin/env python3
"""把小改动档模板和 locale 安装到已有项目。"""

import argparse
from os.path import lexists
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / 'templates' / 'small-change'
OTHER_TIERS = (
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
    files = [(locale, Path('locales') / locale.name)]
    for source in sorted(TEMPLATES.iterdir()):
        if source.is_file():
            destination = Path(source.name) if source.name == 'status.md' else Path('templates') / source.name
            files.append((source, destination))

    try:
        (harness / 'tasks').mkdir(parents=True, exist_ok=True)
        for source, relative in files:
            copied = copy_if_absent(source, harness / relative)
            result = '已安装' if copied else '跳过（已存在）'
            print(f'{result} {Path("harness") / relative}')
    except OSError as error:
        parser.exit(1, f'安装失败：{error}\n')

    for tier, pages in OTHER_TIERS:
        links = '、'.join(f'{ROOT / "zh" / "paradigms" / page}#最小示例' for page in pages)
        print(f'{tier}的记录示例见 {links}')


if __name__ == '__main__':
    main()
