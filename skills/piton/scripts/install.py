#!/usr/bin/env python3
"""Install or upgrade Piton rules, templates, and selected profiles."""

import argparse
import hashlib
import json
import os
import re
from os.path import lexists
from pathlib import Path
from tempfile import TemporaryDirectory


if __package__:
    from .messages import localized_cli, tr, use_language
else:
    from messages import localized_cli, tr, use_language

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_DIR = 'piton'
MANIFEST_NAME = '.piton-manifest.json'
RULE_DIRECTORIES = ('constitution', 'flow', 'paradigms')
SKILL_VERSION_RE = re.compile(r'^\s*version:\s*"([^"]+)"\s*$', re.M)
CONSTITUTION_VERSION_RE = re.compile(r'^(?:版本|Version)\s+(\d+\.\d+\.\d+)\s*$', re.M)
TIER_EXAMPLES = (
    ('新功能', ('specification-increment.md', 'behavior-scenarios.md')),
    ('紧急修复', ('recovery-report-and-incident-tracking.md',)),
    ('新项目', ('project-intent-and-boundaries.md', 'confirmation-request-and-response.md')),
)


def available_languages():
    return tuple(lang for lang in ('en', 'zh') if resolve_layout(lang)[0].is_file())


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


def read_constitution_version(content_root):
    constitution = content_root / 'constitution' / 'constitution.md'
    if constitution.is_file():
        match = CONSTITUTION_VERSION_RE.search(constitution.read_text(encoding='utf-8'))
        if match:
            return match.group(1)
    return 'unknown'


def copy_if_absent(source, destination):
    if lexists(destination):
        return False
    destination.parent.mkdir(parents=True, exist_ok=True)
    data = source.read_bytes()
    with TemporaryDirectory(dir=destination.parent) as temporary:
        staged = Path(temporary) / source.name
        staged.write_bytes(data)
        try:
            destination.hardlink_to(staged)
            return True
        except FileExistsError:
            return False
        except OSError:
            pass
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    if hasattr(os, 'O_NOFOLLOW'):
        flags |= os.O_NOFOLLOW
    try:
        fd = os.open(destination, flags, 0o666)
    except FileExistsError:
        return False
    try:
        with os.fdopen(fd, 'wb') as handle:
            handle.write(data)
    except BaseException:
        try:
            destination.unlink()
        except OSError:
            pass
        raise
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


def read_manifest_lang(manifest):
    if not isinstance(manifest, dict):
        return None
    for key in ('lang', 'language'):
        value = manifest.get(key)
        if value in ('en', 'zh'):
            return value
    return None


def write_manifest(
    workspace, lang, profiles, managed_hashes, constitution_version,
    diff_gate=None, engine_mode=None,
):
    payload = {
        'kit_version': read_kit_version(),
        'constitution_version': constitution_version,
        'lang': lang,
        'profiles': sorted(set(profiles)),
    }
    if engine_mode:
        payload['engine_mode'] = engine_mode
    if managed_hashes is not None:
        payload['managed_files'] = dict(sorted(managed_hashes.items()))
    if isinstance(diff_gate, dict):
        payload['diff_gate'] = diff_gate
    encoded = (json.dumps(payload, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    atomic_replace(encoded, workspace / MANIFEST_NAME)


def source_files(directory):
    return sorted(
        path for path in directory.rglob('*')
        if path.name != '.DS_Store' and path.suffix != '.pyc' and '__pycache__' not in path.parts and path.is_file()
    )


def resolve_profiles(spec, profiles_dir, parser):
    value = spec.strip()
    if not value:
        parser.error(tr('--profiles 不能为空；可用 none、all 或逗号分隔的能力名。'))
    if value == 'none':
        return []
    if value == 'all':
        return source_files(profiles_dir)

    available = {
        path.stem: path
        for path in sorted(profiles_dir.glob('*.md'))
        if path.name != 'README.md'
    }
    raw_names = [part.strip() for part in value.split(',')]
    if any(not name for name in raw_names):
        parser.error(tr('--profiles 包含空项：{0}', spec))
    if any(name in ('none', 'all') for name in raw_names):
        parser.error(tr('--profiles 的 none/all 不能与具体能力名混用。'))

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
        parser.error(tr('未知能力条目：{0}；可选：{1}', ', '.join(unknown), choices))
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
            return source_files(profiles_dir), ['all']
        files = [available[name] for name in names if name in available]
        return files, sorted({path.stem for path in files})

    installed_dir = workspace / 'profiles'
    if not installed_dir.is_dir():
        return [], []
    if (installed_dir / 'README.md').is_file():
        return source_files(profiles_dir), ['all']
    files = [
        available[path.stem]
        for path in sorted(installed_dir.glob('*.md'))
        if path.stem in available
    ]
    return files, sorted({path.stem for path in files})


def resolve_layout(lang):
    if (ROOT / 'templates' / lang).is_dir():
        return ROOT / 'locales' / f'{lang}.json', ROOT / 'templates' / lang, ROOT / lang
    refs = ROOT / 'references' / lang
    if not refs.is_dir():
        refs = ROOT / 'references'
    return ROOT / 'assets' / 'locales' / f'{lang}.json', ROOT / 'assets' / 'templates' / lang, refs


def collect_external_files(lang):
    _, templates, content_root = resolve_layout(lang)
    user_files = [(templates / 'status.md', Path('status.md'))]
    constitution = content_root / 'constitution' / 'constitution.md'
    if constitution.is_file():
        user_files.append((constitution, Path('constitution.md')))
    readme_tpl = templates / 'README.md'
    if readme_tpl.is_file():
        user_files.append((readme_tpl, Path('README.md')))
    return user_files, []


def collect_install_files(lang, profile_files):
    locale, templates, content_root = resolve_layout(lang)
    profiles_dir = content_root / 'profiles'
    user_files = [(templates / 'status.md', Path('status.md'))]
    managed_files = [(locale, Path('locales') / locale.name)]
    readme_tpl = templates / 'README.md'
    if readme_tpl.is_file():
        managed_files.append((readme_tpl, Path('README.md')))
    directories = [(templates, 'templates')]
    directories.extend((content_root / name, name) for name in RULE_DIRECTORIES)
    for directory, name in directories:
        for source in source_files(directory):
            if source not in (templates / 'status.md', readme_tpl):
                managed_files.append((source, Path(name) / source.relative_to(directory)))
    for source in profile_files:
        managed_files.append((source, Path('profiles') / source.relative_to(profiles_dir)))
    return user_files, managed_files


@localized_cli
def main(argv=None):
    available = available_languages()
    parser = argparse.ArgumentParser(description=tr('安装或安全升级 Piton 规则、模板与能力条目'))
    parser.add_argument(
        '--lang',
        choices=available,
        default=None,
        help=tr('记录语言；首次安装双语套件时必填，升级已有项目或单语言 Skill 时可省略'),
    )
    parser.add_argument(
        '--profiles',
        default=None,
        help=tr('要安装的能力条目：none（默认）、all，或逗号分隔的能力名（如 react,nodejs）；升级时省略则沿用已装条目，显式传入则替换清单'),
    )
    parser.add_argument(
        '--upgrade',
        action='store_true',
        help=tr('安全升级托管的只读规则、模板与 locale；绝不覆盖 status.md 及本地已修改文件'),
    )
    parser.add_argument(
        '--force-upgrade',
        action='store_true',
        help=tr('配合 --upgrade 使用，强制覆盖本地已修改的托管只读文件（仍绝不覆盖 status.md）'),
    )
    parser.add_argument(
        '--strict',
        action='store_true',
        help=tr('配合 --upgrade 使用，有托管文件因本地已修改而被跳过时返回退出码 3'),
    )
    parser.add_argument(
        '--external',
        action='store_true',
        help=tr('薄状态模式：仅初始化 status.md、constitution.md、README.md 与清单（engine_mode=external），由外置引擎校验'),
    )
    parser.add_argument('project', type=Path, help=tr('已有项目目录'))
    args = parser.parse_args(argv)
    if args.lang:
        use_language(args.lang)
    if args.force_upgrade and not args.upgrade:
        parser.error(tr('--force-upgrade 须与 --upgrade 同时使用。'))
    if args.strict and not args.upgrade:
        parser.error(tr('--strict 须与 --upgrade 同时使用。'))
    if args.external and args.profiles is not None:
        parser.error(tr('--external 薄状态模式不复制本地能力条目，不能与 --profiles 同时使用。'))
    if not args.project.is_dir():
        parser.error(tr('项目目录不存在或不是目录：{0}', args.project))

    workspace = args.project / WORKSPACE_DIR
    old_manifest = read_manifest(workspace)
    if isinstance(old_manifest, dict):
        for key in ('lang', 'language'):
            raw_lang = old_manifest.get(key)
            if raw_lang is not None and raw_lang != '' and raw_lang not in ('en', 'zh'):
                parser.error(tr('项目清单 .piton-manifest.json 中的 {0} 值无效：{1}（仅支持 en 或 zh）', key, f'{raw_lang!r}'))
    detected_lang = read_manifest_lang(old_manifest)
    if detected_lang is None:
        for candidate in ('en', 'zh'):
            if (workspace / 'locales' / f'{candidate}.json').is_file():
                detected_lang = candidate
                break
    if args.lang is None:
        if args.upgrade and detected_lang in available:
            args.lang = detected_lang
        elif args.upgrade and detected_lang and detected_lang not in available:
            parser.error(tr('此项目已使用 {0}。请用 --lang {0} 保留记录格式。', detected_lang))
        elif len(available) == 1:
            args.lang = available[0]
        else:
            parser.error(tr('首次安装请传入 --lang（可选：{0}）；升级已有项目时可省略以沿用原语言。', '/'.join(available)))
    use_language(args.lang)

    _, _, content_root = resolve_layout(args.lang)
    profiles_dir = content_root / 'profiles'
    other_lang = 'zh' if args.lang == 'en' else 'en'
    if (read_manifest_lang(old_manifest) == other_lang
            or (workspace / 'locales' / f'{other_lang}.json').is_file()):
        parser.error(tr('此项目已使用 {0}。请用 --lang {0} 保留记录格式。', other_lang))
    old_hashes = old_manifest.get('managed_files', {}) if old_manifest and isinstance(old_manifest.get('managed_files'), dict) else {}
    old_engine_mode = old_manifest.get('engine_mode') if old_manifest and isinstance(old_manifest.get('engine_mode'), str) else None
    external_mode = args.external or (args.upgrade and old_engine_mode == 'external')

    if external_mode:
        profile_files, profile_names = [], []
        user_files, managed_files = collect_external_files(args.lang)
    else:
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
            print(tr('跳过（已存在） {0}/tasks/', WORKSPACE_DIR))
        else:
            print(tr('已创建 {0}/tasks/', WORKSPACE_DIR))

        # 用户数据文件（如 status.md）任何模式下均只创建不覆盖
        for source, relative in user_files:
            copied = copy_if_absent(source, workspace / relative)
            action = tr('已安装' if copied else '跳过（已存在）')
            print(f'{action} {Path(WORKSPACE_DIR) / relative}')

        # 托管只读层文件（规则、模板、locale、能力条目）
        for source, relative in managed_files:
            rel_key = relative.as_posix()
            destination = workspace / relative
            source_bytes = source.read_bytes()
            source_hash = sha256_bytes(source_bytes)

            if not args.upgrade:
                copied = copy_if_absent(source, destination)
                action = tr('已安装' if copied else '跳过（已存在）')
                print(f'{action} {Path(WORKSPACE_DIR) / relative}')
                if copied:
                    new_hashes[rel_key] = source_hash
                elif destination.is_file() and rel_key not in new_hashes:
                    dest_hash = sha256_bytes(destination.read_bytes())
                    if dest_hash == source_hash:
                        new_hashes[rel_key] = source_hash
                continue

            if not lexists(destination):
                copied = copy_if_absent(source, destination)
                action = tr('已安装' if copied else '跳过（已存在）')
                print(f'{action} {Path(WORKSPACE_DIR) / relative}')
                if copied:
                    new_hashes[rel_key] = source_hash
                continue

            dest_bytes = destination.read_bytes()
            dest_hash = sha256_bytes(dest_bytes)
            if dest_hash == source_hash:
                print(tr('已是最新 {0}', Path(WORKSPACE_DIR) / relative))
                new_hashes[rel_key] = source_hash
                continue

            recorded_hash = old_hashes.get(rel_key)
            if (recorded_hash is not None and dest_hash == recorded_hash) or args.force_upgrade:
                atomic_replace(source_bytes, destination)
                new_hashes[rel_key] = source_hash
                action = tr('已强制升级') if (args.force_upgrade and dest_hash != recorded_hash) else tr('已升级')
                print(f'{action} {Path(WORKSPACE_DIR) / relative}')
            else:
                skipped_modified.append(rel_key)
                print(tr('跳过（本地已修改，保留原文件） {0}', Path(WORKSPACE_DIR) / relative))

        existing_profiles = old_manifest.get('profiles', []) if old_manifest and isinstance(old_manifest.get('profiles'), list) else []
        if args.profiles is not None:
            merged_profiles = profile_names
            active_profile_keys = {
                relative.as_posix() for _, relative in managed_files if relative.parts and relative.parts[0] == 'profiles'
            }
            for key in list(new_hashes):
                if key.startswith('profiles/') and key not in active_profile_keys:
                    new_hashes.pop(key, None)
        elif args.upgrade:
            merged_profiles = profile_names
        else:
            merged_profiles = ['all'] if ('all' in existing_profiles or 'all' in profile_names) else sorted(set(existing_profiles) | set(profile_names))
        old_diff_gate = old_manifest.get('diff_gate') if old_manifest and isinstance(old_manifest.get('diff_gate'), dict) else None
        engine_mode = 'external' if external_mode else None
        manifest_hashes = None if external_mode else new_hashes
        write_manifest(
            workspace, args.lang, merged_profiles, manifest_hashes,
            read_constitution_version(content_root), diff_gate=old_diff_gate, engine_mode=engine_mode,
        )
        if not external_mode and old_engine_mode == 'external':
            print(tr('提示｜已从外置引擎薄状态切换为本地托管模式，并移除清单中的 engine_mode。'))
    except OSError as error:
        parser.exit(1, tr('安装失败：{0}\n', error))

    if skipped_modified:
        print(tr('警告｜有 {0} 个托管文件与上次安装不一致已保护跳过（{1}）；确认备份后可加 --force-upgrade 强制覆盖。', len(skipped_modified), tr('、').join(skipped_modified)))
    if not external_mode:
        for tier, pages in TIER_EXAMPLES:
            links = tr('、').join(tr('{0}/paradigms/{1}#最小示例', WORKSPACE_DIR, page) for page in pages)
            print(tr('{0}的记录示例见 {1}', tr(tier), links))
        if not profile_files and not (args.upgrade and merged_profiles):
            print(tr('未安装能力条目；选型后可按需使用 --profiles <名称,...> 或 --profiles all 补装。'))
        print(tr('可按需将 {0}/templates/AGENTS.md 复制到项目根目录。', WORKSPACE_DIR))
    if skipped_modified and args.strict:
        raise SystemExit(3)


if __name__ == '__main__':
    main()
