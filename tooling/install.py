#!/usr/bin/env python3
"""把四档模板、locale、规则和按需能力条目安装或安全升级到已有项目。"""

import argparse
import hashlib
import json
import os
import re
from os.path import lexists
from pathlib import Path
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_DIR = 'piton'
MANIFEST_NAME = '.piton-manifest.json'
RULE_DIRECTORIES = ('constitution', 'flow', 'paradigms')
SKILL_VERSION_RE = re.compile(r'^\s*version:\s*"([^"]+)"\s*$', re.M)
TIER_EXAMPLES = (
    ('新功能', ('specification-increment.md', 'behavior-scenarios.md')),
    ('紧急修复', ('recovery-report-and-incident-tracking.md',)),
    ('新项目', ('project-intent-and-boundaries.md', 'confirmation-request-and-response.md')),
)


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def read_kit_version():
    version_file = ROOT / 'VERSION'
    if version_file.is_file():
        value = version_file.read_text(encoding='utf-8').strip()
        if value:
            return value
    skill_file = ROOT / 'SKILL.md'
    if skill_file.is_file():
        match = SKILL_VERSION_RE.search(skill_file.read_text(encoding='utf-8'))
        if match:
            return match.group(1)
    return 'unknown'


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


def atomic_replace(source_bytes, destination):
    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temporary:
        staged = Path(temporary) / destination.name
        staged.write_bytes(source_bytes)
        os.replace(staged, destination)


def read_manifest(workspace):
    path = workspace / MANIFEST_NAME
    if not path.is_file():
        return None
    try:
        data = json.loads(path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    if not isinstance(data, dict):
        return None
    return data


def write_manifest(workspace, lang, profiles, managed_hashes):
    payload = {
        'kit_version': read_kit_version(),
        'lang': lang,
        'profiles': sorted(set(profiles)),
        'managed_files': dict(sorted(managed_hashes.items())),
    }
    encoded = (json.dumps(payload, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    atomic_replace(encoded, workspace / MANIFEST_NAME)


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


def infer_existing_profiles(workspace, manifest, profiles_dir):
    available = {
        path.stem: path
        for path in sorted(profiles_dir.glob('*.md'))
        if path.name != 'README.md'
    }
    if manifest and isinstance(manifest.get('profiles'), list):
        names = [name for name in manifest['profiles'] if isinstance(name, str)]
        if 'all' in names:
            return sorted(path for path in profiles_dir.rglob('*') if path.is_file()), ['all']
        files = [available[name] for name in names if name in available]
        return files, sorted({path.stem for path in files})

    installed_dir = workspace / 'profiles'
    if not installed_dir.is_dir():
        return [], []
    if (installed_dir / 'README.md').is_file():
        return sorted(path for path in profiles_dir.rglob('*') if path.is_file()), ['all']
    files = [
        available[path.stem]
        for path in sorted(installed_dir.glob('*.md'))
        if path.stem in available
    ]
    return files, sorted({path.stem for path in files})


def resolve_layout(lang):
    if (ROOT / 'templates' / lang).is_dir():
        return ROOT / 'locales' / f'{lang}.json', ROOT / 'templates' / lang, ROOT / lang
    return ROOT / 'assets' / 'locales' / f'{lang}.json', ROOT / 'assets' / 'templates' / lang, ROOT / 'references'


def collect_install_files(lang, profile_files):
    locale, templates, content_root = resolve_layout(lang)
    profiles_dir = content_root / 'profiles'
    user_files = [(templates / 'status.md', Path('status.md'))]
    managed_files = [(locale, Path('locales') / locale.name)]
    directories = [(templates, 'templates')]
    directories.extend((content_root / name, name) for name in RULE_DIRECTORIES)
    for directory, name in directories:
        for source in sorted(directory.rglob('*')):
            if source.is_file() and source != templates / 'status.md':
                managed_files.append((source, Path(name) / source.relative_to(directory)))
    for source in profile_files:
        managed_files.append((source, Path('profiles') / source.relative_to(profiles_dir)))
    return user_files, managed_files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--lang', choices=('zh',), required=True)
    parser.add_argument(
        '--profiles',
        default=None,
        help='要安装的能力条目：none（默认）、all，或逗号分隔的能力名（如 react,nodejs）；升级时省略则沿用已装条目',
    )
    parser.add_argument(
        '--upgrade',
        action='store_true',
        help='安全升级托管的只读规则、模板与 locale；绝不覆盖 status.md 及本地已修改文件',
    )
    parser.add_argument(
        '--force-upgrade',
        action='store_true',
        help='配合 --upgrade 使用，强制覆盖本地已修改的托管只读文件（仍绝不覆盖 status.md）',
    )
    parser.add_argument('project', type=Path, help='已有项目目录')
    args = parser.parse_args()
    if args.force_upgrade and not args.upgrade:
        parser.error('--force-upgrade 须与 --upgrade 同时使用。')
    if not args.project.is_dir():
        parser.error(f'项目目录不存在或不是目录：{args.project}')

    _, _, content_root = resolve_layout(args.lang)
    profiles_dir = content_root / 'profiles'
    workspace = args.project / WORKSPACE_DIR
    old_manifest = read_manifest(workspace)
    old_hashes = old_manifest.get('managed_files', {}) if old_manifest and isinstance(old_manifest.get('managed_files'), dict) else {}

    if args.profiles is not None:
        profile_files = resolve_profiles(args.profiles, profiles_dir, parser)
        if args.profiles.strip() == 'all':
            profile_names = ['all']
        else:
            profile_names = sorted({path.stem for path in profile_files})
    elif args.upgrade:
        profile_files, profile_names = infer_existing_profiles(workspace, old_manifest, profiles_dir)
    else:
        profile_files, profile_names = [], []

    user_files, managed_files = collect_install_files(args.lang, profile_files)
    new_hashes = dict(old_hashes)
    skipped_modified = []

    try:
        tasks = workspace / 'tasks'
        try:
            tasks.mkdir(parents=True)
        except FileExistsError:
            if not tasks.is_dir():
                raise
            print(f'跳过（已存在） {WORKSPACE_DIR}/tasks/')
        else:
            print(f'已创建 {WORKSPACE_DIR}/tasks/')

        # 用户数据文件（如 status.md）任何模式下均只创建不覆盖
        for source, relative in user_files:
            copied = copy_if_absent(source, workspace / relative)
            print(f'{"已安装" if copied else "跳过（已存在）"} {Path(WORKSPACE_DIR) / relative}')

        # 托管只读层文件（规则、模板、locale、能力条目）
        for source, relative in managed_files:
            rel_key = relative.as_posix()
            destination = workspace / relative
            source_bytes = source.read_bytes()
            source_hash = sha256_bytes(source_bytes)

            if not args.upgrade:
                copied = copy_if_absent(source, destination)
                print(f'{"已安装" if copied else "跳过（已存在）"} {Path(WORKSPACE_DIR) / relative}')
                if copied:
                    new_hashes[rel_key] = source_hash
                elif destination.is_file() and rel_key not in new_hashes:
                    dest_hash = sha256_bytes(destination.read_bytes())
                    if dest_hash == source_hash:
                        new_hashes[rel_key] = source_hash
                continue

            if not lexists(destination):
                copied = copy_if_absent(source, destination)
                print(f'{"已安装" if copied else "跳过（已存在）"} {Path(WORKSPACE_DIR) / relative}')
                if copied:
                    new_hashes[rel_key] = source_hash
                continue

            dest_bytes = destination.read_bytes()
            dest_hash = sha256_bytes(dest_bytes)
            if dest_hash == source_hash:
                print(f'已是最新 {Path(WORKSPACE_DIR) / relative}')
                new_hashes[rel_key] = source_hash
                continue

            recorded_hash = old_hashes.get(rel_key)
            if (recorded_hash is not None and dest_hash == recorded_hash) or args.force_upgrade:
                atomic_replace(source_bytes, destination)
                new_hashes[rel_key] = source_hash
                action = '已强制升级' if (args.force_upgrade and dest_hash != recorded_hash) else '已升级'
                print(f'{action} {Path(WORKSPACE_DIR) / relative}')
            else:
                skipped_modified.append(rel_key)
                print(f'跳过（本地已修改，保留原文件） {Path(WORKSPACE_DIR) / relative}')

        existing_profiles = old_manifest.get('profiles', []) if old_manifest and isinstance(old_manifest.get('profiles'), list) else []
        merged_profiles = ['all'] if ('all' in existing_profiles or 'all' in profile_names) else sorted(set(existing_profiles) | set(profile_names))
        write_manifest(workspace, args.lang, merged_profiles, new_hashes)
    except OSError as error:
        parser.exit(1, f'安装失败：{error}\n')

    if skipped_modified:
        print(f'提示｜有 {len(skipped_modified)} 个托管文件与上次安装不一致已保护跳过；确认备份后可加 --force-upgrade 强制覆盖。')
    for tier, pages in TIER_EXAMPLES:
        links = '、'.join(f'{WORKSPACE_DIR}/paradigms/{page}#最小示例' for page in pages)
        print(f'{tier}的记录示例见 {links}')
    if not profile_files and not (args.upgrade and merged_profiles):
        print('未安装能力条目；选型后可按需使用 --profiles <名称,...> 或 --profiles all 补装。')
    print(f'可按需将 {WORKSPACE_DIR}/templates/AGENTS.md 复制到项目根目录。')


if __name__ == '__main__':
    main()
