'''读取任务记录、链接、日期和语言配置。'''

import json
import re
from datetime import date
from itertools import chain
from pathlib import Path
from urllib.parse import unquote, urlsplit

if __package__:
    from .messages import tr, use_language
else:
    from messages import tr, use_language

KIT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_DIR = 'piton'
FIELD = re.compile(r'^(\S[^=]*?)\s*=\s*(.*)$')
SUB = re.compile(r'^\s+(\S[^=]*?)\s*=\s*(.*)$')
ANCHOR = re.compile(r'^<a\s+(?:id|name)=["\']([^"\']+)["\']\s*>\s*</a>$')
# English placeholders use an explicit marker so HTML and command examples stay valid.
PLACEHOLDER = re.compile(r'<(?:TODO:[^<>\n]+|[^<>\n]*[一-鿿][^<>\n]*)>')
EXPLICIT_TODO = re.compile(r'<TODO:[^<>\n]+>')
FENCE = re.compile(r'^\s*(`{3,}|~{3,})(.*)$')
LINK = re.compile(r'\[[^\]]*\]\(\s*(?:<([^<>]*)>|([^\s()]+))\s*\)')
STAMP = re.compile(r'^(\d{4}-\d{2}-\d{2})(?: ([01]\d|2[0-3]):[0-5]\d)?$')
SEPARATOR = re.compile(r':?-{3,}:?')
ISO_DATE = re.compile(r'\d{4}-\d{2}-\d{2}')


def parse_record(text, names, log_fields):
    '''拆出顶层栏目、条目列表、锚点和占位，命令和输出除显式 TODO 外只检查整栏值。'''
    fields, sections = {}, {}
    placeholders = []
    anchors = set()
    current, last, list_field = None, None, None
    from_heading = False
    fence = None
    fence_capture = False
    for raw in text.splitlines():
        if fence is not None:
            close = FENCE.match(raw)
            if close and close.group(1)[0] == fence[0] and len(close.group(1)) >= fence[1] and not close.group(2).strip():
                fence, fence_capture = None, False
                continue
            if fence_capture and last:
                target, key = last
                if raw.strip():
                    target[key] = (target[key] + ' ' + raw.strip()).strip()
                if key in log_fields:
                    placeholders.extend(EXPLICIT_TODO.findall(raw))
                else:
                    placeholders.extend(PLACEHOLDER.findall(raw))
            continue
        line = raw.strip()
        if not line:
            continue
        if open_fence := FENCE.match(raw):
            marker = open_fence.group(1)
            fence = (marker[0], len(marker))
            fence_capture = last is not None
            continue
        if anchor := ANCHOR.fullmatch(line):
            anchors.add(anchor.group(1))
            continue
        is_heading = raw.startswith('#')
        if is_heading:
            raw = raw.lstrip('#').strip()
            if not raw:
                continue
        if raw[0] not in ' \t-':
            match = FIELD.match(raw)
            if match:
                key, value = match.group(1), match.group(2).strip()
                fields[key] = value
                current, last = None, (fields, key)
                list_field = key if not value else None
                from_heading = False
            elif from_heading and not is_heading and raw.strip() not in names and not raw.startswith(
                ('|', '```', '~~~')
            ):
                fields[current] = '\n'.join(filter(None, (fields.get(current), raw.strip())))
                last = (fields, current)
            else:
                current, last, list_field = raw.strip(), None, None
                sections.setdefault(current, [])
                from_heading = is_heading and current in names
        elif raw[0] == '-':
            if current is not None:
                rest = raw[1:].strip()
                match = FIELD.match(rest)
                if match and match.group(1) in names:
                    entry = {'head': '', 'fields': {match.group(1): match.group(2).strip()}}
                    last = (entry['fields'], match.group(1))
                else:
                    entry, last = {'head': rest, 'fields': {}}, None
                sections[current].append(entry)
            elif list_field and raw.startswith('- '):
                fields[list_field] = '\n'.join(filter(None, (fields[list_field], raw[2:].strip())))
            else:
                placeholders.extend(PLACEHOLDER.findall(raw))
                continue
        else:
            list_field = None
            body = sections.get(current)
            match = SUB.match(raw)
            if match and body and match.group(1) in names:
                body[-1]['fields'][match.group(1)] = match.group(2).strip()
                last = (body[-1]['fields'], match.group(1))
            elif last:
                target, key = last
                target[key] = (target[key] + ' ' + raw.strip()).strip()
        if not last or last[1] not in log_fields:
            placeholders.extend(PLACEHOLDER.findall(raw))
        else:
            placeholders.extend(EXPLICIT_TODO.findall(raw))
    entry_fields = (entry['fields'] for section in sections.values() for entry in section)
    for values in chain((fields,), entry_fields):
        for key, value in values.items():
            if key in log_fields and PLACEHOLDER.fullmatch(value.strip()):
                placeholders.append(value.strip())
    return {'fields': fields, 'sections': sections, 'placeholders': placeholders, 'anchors': anchors}


def parse_table(text):
    header, rows = None, []
    for raw in text.splitlines():
        line = raw.strip()
        if not (line.startswith('|') and line.endswith('|')):
            continue
        cells = [cell.strip() for cell in line[1:-1].split('|')]
        if all(SEPARATOR.fullmatch(cell) for cell in cells):
            continue
        if header is None:
            header = cells
        else:
            rows.append(dict(zip(header, cells)))
    return header or [], rows


def valid_stamp(value):
    '''YYYY-MM-DD 或 YYYY-MM-DD HH:MM，且是真实日期。'''
    match = STAMP.match(value)
    if not match:
        return False
    try:
        date.fromisoformat(match.group(1))
    except ValueError:
        return False
    return True


def split_link_target(destination, angle_wrapped):
    if angle_wrapped and destination.startswith('TODO:'):
        raise ValueError('Template link placeholder')
    return urlsplit(destination)


def link_targets(text, base, root):
    '''返回文本里的相对链接目标与问题；外部链接不核对。'''
    targets, problems = [], []
    for match in LINK.finditer(text):
        dest = unquote((match.group(1) or match.group(2) or '').strip())
        try:
            parts = split_link_target(dest, match.group(1) is not None)
            if parts.scheme or parts.netloc or not parts.path:
                continue
            target = (base / parts.path).resolve()
        except (ValueError, OSError):
            problems.append(tr('链接 {0} 无法解析', f'{dest!r}'))
            continue
        targets.append(target)
        if root != target and root not in target.parents:
            problems.append(tr('链接 {0} 指到项目目录之外', dest))
        elif not target.is_file():
            problems.append(tr('链接 {0} 打不开', dest))
    return targets, problems


def day(value):
    if not ISO_DATE.fullmatch(value or ''):
        return None
    try:
        return date.fromisoformat(value)
    except ValueError:
        return None


def parse_today(value):
    return date.fromisoformat(value) if value else date.today()


def read_locale(path):
    locale = json.loads(path.read_bytes().decode('utf-8-sig'))
    if not isinstance(locale, dict):
        raise ValueError(tr('locale 顶层须为 JSON 对象'))
    return locale


def merge_locale(defaults, project, prefix=''):
    merged = {**defaults, **project}
    missing = []
    for key, value in defaults.items():
        path = f'{prefix}{key}'
        if key not in project:
            missing.append(path)
        elif isinstance(value, dict) != isinstance(project[key], dict):
            raise ValueError(tr('locale 键 {0} 的值类型与套件自带的不一致', path))
        elif isinstance(value, dict):
            merged[key], nested_missing = merge_locale(value, project[key], f'{path}.')
            missing.extend(nested_missing)
    return merged, missing


def manifest_lang(manifest):
    if not isinstance(manifest, dict):
        return None
    for key in ('lang', 'language'):
        value = manifest.get(key)
        if value in ('en', 'zh'):
            return value
    return None


def invalid_manifest_lang(manifest):
    if not isinstance(manifest, dict):
        return None
    for key in ('lang', 'language'):
        value = manifest.get(key)
        if value is not None and value != '' and value not in ('en', 'zh'):
            return key, value
    return None


def detect_status_lang(workspace):
    status_path = workspace / 'status.md'
    if not status_path.is_file():
        return None
    try:
        header, _ = parse_table(status_path.read_text(encoding='utf-8-sig'))
    except (OSError, UnicodeError):
        return None
    if any(col in header for col in ('Task ID', 'Current tier', 'Current status', 'Task record link')):
        return 'en'
    if any(col in header for col in ('任务编号', '当前档位', '当前状态', '任务记录链接')):
        return 'zh'
    return None


def default_locales_dir():
    direct = KIT_ROOT / 'locales'
    return direct if direct.is_dir() else KIT_ROOT / 'assets' / 'locales'


def _resolve_locale_path(workspace, root, defaults, installed_lang, locale, *, explicit_lang=False):
    fallback_lang = installed_lang if installed_lang in ('en', 'zh') else (detect_status_lang(workspace) or 'zh')
    kit_locale_path = defaults / f'{fallback_lang}.json'
    if installed_lang not in ('en', 'zh') and not kit_locale_path.is_file():
        fallback_lang = 'en'
        kit_locale_path = defaults / f'{fallback_lang}.json'
    if locale:
        return Path(locale), kit_locale_path
    directories = (workspace / 'locales', root / 'locales')
    candidates = (directory / f'{fallback_lang}.json' for directory in directories)
    locale_path = next((path for path in candidates if path.is_file()), None)
    if locale_path is None:
        locale_path = kit_locale_path
        if not explicit_lang:
            for directory in directories:
                matches = [path for path in directory.glob('*.json') if path.is_file()]
                if len(matches) == 1:
                    locale_path = matches[0]
                    break
    return locale_path, kit_locale_path


def load_locale(root, locale, *, cli=False, lang=None):
    """Read a project locale and fill missing keys from its bundled edition."""
    defaults = default_locales_dir()
    workspace = root / WORKSPACE_DIR
    try:
        manifest = read_locale(workspace / '.piton-manifest.json')
    except (OSError, UnicodeError, ValueError):
        manifest = {}
    explicit_lang = lang in ('en', 'zh')
    bad_lang = None if (locale or explicit_lang) else invalid_manifest_lang(manifest)
    if bad_lang is not None:
        print(tr('失败｜项目清单 .piton-manifest.json 中的 {0} 值无效：{1}（仅支持 en 或 zh）', bad_lang[0], f'{bad_lang[1]!r}'))
        return workspace / '.piton-manifest.json', None
    installed_lang = lang if explicit_lang else manifest_lang(manifest)
    locale_path, kit_locale_path = _resolve_locale_path(
        workspace, root, defaults, installed_lang, locale, explicit_lang=explicit_lang,
    )
    available_bundled = sorted(
        path.stem for path in defaults.glob('*.json') if path.stem in ('en', 'zh') and path.is_file()
    ) if defaults.is_dir() else []
    missing = []
    if cli:
        detected = locale_path.stem if locale_path.stem in ('en', 'zh') else kit_locale_path.stem
        use_language(detected if detected in available_bundled or not available_bundled else available_bundled[0])
    if not locale and installed_lang in ('en', 'zh') and not kit_locale_path.is_file() and available_bundled:
        use_language(available_bundled[0])
        print(tr('失败｜项目使用 {0} 记录格式，当前套件仅内置 {1}；请使用对应语言版校验', installed_lang, '/'.join(available_bundled)))
        return locale_path, None
    try:
        loc = read_locale(locale_path)
        loc_lang = loc.get('lang')
        matching_kit_locale = defaults / f'{loc_lang}.json' if loc_lang in ('zh', 'en') else defaults / locale_path.name
        if loc_lang in ('en', 'zh') or matching_kit_locale.is_file():
            kit_locale_path = matching_kit_locale
        if cli:
            chosen = loc_lang if loc_lang in ('en', 'zh') else kit_locale_path.stem
            use_language(chosen if chosen in available_bundled or not available_bundled else available_bundled[0])
        if locale_path.resolve() != kit_locale_path.resolve():
            if not kit_locale_path.is_file() and loc_lang in ('en', 'zh') and available_bundled:
                use_language(available_bundled[0])
                print(tr('失败｜项目使用 {0} 记录格式，当前套件仅内置 {1}；请使用对应语言版校验', loc_lang, '/'.join(available_bundled)))
                return locale_path, None
            loc, missing = merge_locale(read_locale(kit_locale_path), loc)
    except (OSError, UnicodeError, ValueError) as error:
        print(tr('失败｜locale {0} 无法读取：{1}', locale_path, f'{error!r}'))
        return locale_path, None
    if missing:
        shown = tr('、').join(missing[:5]) + (tr(' 等') if len(missing) > 5 else '')
        print(tr('提示｜项目 locale {0} 缺少 {1} 个键，已用套件自带的值补上：{2}', locale_path, len(missing), shown))
    return locale_path, loc


def entry_refs(text, base, root):
    '''逐条解析「[名](路径#片段)，版本」；外部链接只标记不核对，本地链接指出打不开的问题。'''
    refs = []
    for line in text.splitlines():
        matches = list(LINK.finditer(line))
        for index, match in enumerate(matches):
            dest = unquote((match.group(1) or match.group(2) or '').strip())
            end = matches[index + 1].start() if index + 1 < len(matches) else len(line)
            ref = {
                'label': match.group(0)[1:match.group(0).index(']')],
                'dest': dest,
                'tail': line[match.end():end].strip(' ，,、：:；;。.'),
                'kind': 'local', 'target': None, 'fragment': '', 'problem': '',
            }
            refs.append(ref)
            try:
                parts = split_link_target(dest, match.group(1) is not None)
                if parts.scheme or parts.netloc:
                    ref['kind'] = 'external'
                elif not parts.path:
                    ref.update(kind='anchor', fragment=parts.fragment)
                else:
                    ref.update(target=(base / parts.path).resolve(), fragment=parts.fragment)
            except (ValueError, OSError):
                ref.update(kind='invalid', problem=tr('链接 {0} 无法解析', f'{dest!r}'))
                continue
            target = ref['target']
            if target is None:
                continue
            if root != target and root not in target.parents:
                ref['problem'] = tr('链接 {0} 指到项目目录之外', dest)
            elif not target.is_file():
                ref['problem'] = tr('链接 {0} 打不开', dest)
    return refs


def locate_entry(rec, fragment):
    '''按片段在已解析记录里找锚点、栏目、标题或条目，片段为空时只要文件能读就算找到。'''
    if not fragment:
        return True
    if fragment in rec.get('anchors', ()):
        return True
    if fragment in rec['sections'] or fragment in rec['fields']:
        return True
    pattern = re.compile(re.escape(fragment) + r'(?![0-9A-Za-z_]|[-.][0-9A-Za-z_])')
    if any(pattern.search(key) for key in rec['fields']):
        return True
    return any(pattern.match(entry['head']) for section in rec['sections'].values() for entry in section)


def locate_markdown_heading(text, fragment):
    '''兼容外部规格（如 openspec/changes/*/spec.md）中的普通 Markdown 标题与 slug 锚点。'''
    if not fragment:
        return True
    want = fragment.strip().lower()
    for line in text.splitlines():
        if not line.lstrip().startswith('#'):
            continue
        heading = line.lstrip('#').strip()
        if not heading:
            continue
        if heading.lower() == want:
            return True
        slug = re.sub(r'[^\w -]', '', heading.lower()).replace(' ', '-')
        if slug == want:
            return True
    return False


_STATIC_CMD_RE = re.compile(
    r'(?:^|[\s/\\])(?:check[-_]?privacy(?:\.\w+)?|eslint|prettier|ruff|flake8|black|isort|biome|stylelint|markdownlint|shellcheck|oxlint|tsc)\b'
    r'|\b(?:npm|pnpm|yarn)\s+(?:run\s+)?(?:lint|format|typecheck|check:privacy)\b',
    re.I,
)
_RUNTIME_CMD_RE = re.compile(
    r'\b(?:playwright|puppeteer|cypress|selenium|chromium|chrome|vitest|jest|pytest|unittest|mocha|ava|qa|e2e|webgl|screenshot|render|browser)\b',
    re.I,
)
_SHELL_SETUP_RE = re.compile(r'^(?:cd|export|set|unset|env|PYTHONDONTWRITEBYTECODE=\S+)\b')
_BROWSER_CLAIM_RE = re.compile(
    r'playwright|puppeteer|cypress|webgl|screenshots?|无头浏览器|截图|浏览器验证|浏览器验收'
    r'|(?<![/_-])\b(?:headless\s+)?chrome\b(?![._-](?:ts|tsx|js|jsx|mjs|cjs|py|css|json|md))',
    re.I,
)
_MJS_SCRIPT_RE = re.compile(r'\b([\w.-]+\.mjs)\b', re.I)
_STATIC_MJS_RE = re.compile(r'check[-_]?privacy|lint|format|prettier|eslint', re.I)
_QA_MJS_TOKEN_RE = re.compile(
    r'(?:^|[._-])(?:qa|e2e|browser|webgl|screenshot|render|probe|layout|stale|smoke|verify|test|playwright|puppeteer)(?:[._-]|$)',
    re.I,
)


def evidence_sanity_warning(head, command, output):
    '''低误报核对：描述/输出声称浏览器/WebGL/截图验证或引用 QA 类 *.mjs 脚本，但命令仅运行静态/隐私/格式检查时返回不匹配摘要。'''
    cmd = (command or '').strip()
    if not cmd:
        return None
    segments = [seg.strip() for seg in re.split(r'&&|\|\||;|\||\n', cmd) if seg.strip()]
    meaningful = [seg for seg in segments if not _SHELL_SETUP_RE.match(seg)]
    if not meaningful:
        return None
    if any(_RUNTIME_CMD_RE.search(seg) for seg in meaningful):
        return None
    if not all(_STATIC_CMD_RE.search(seg) for seg in meaningful):
        return None

    claim_text = f'{head or ""}\n{output or ""}'
    signals = []
    for match in _BROWSER_CLAIM_RE.finditer(claim_text):
        token = match.group(0).strip()
        if token.lower() not in {s.lower() for s in signals}:
            signals.append(token)
    cmd_lower = cmd.lower()
    for match in _MJS_SCRIPT_RE.finditer(claim_text):
        script_name = match.group(1)
        stem = script_name[:-4]
        if (script_name.lower() not in cmd_lower
                and not _STATIC_MJS_RE.search(script_name)
                and _QA_MJS_TOKEN_RE.search(stem)):
            if script_name.lower() not in {s.lower() for s in signals}:
                signals.append(script_name)
    if not signals:
        return None
    return ', '.join(signals[:4])


def ref_items(rec, name):
    '''取栏目下逐行的引用文本，栏目写成标题加条目或「栏目 = 值」都读。'''
    items = [entry['head'] or ' '.join(entry['fields'].values()) for entry in rec['sections'].get(name, [])]
    items.extend(line for line in rec['fields'].get(name, '').splitlines() if line.strip())
    return [item for item in items if item.strip()]


def tier_prefix(value, tiers):
    '''值以哪个档位名开头，没有则 None。'''
    return next((tier for tier in tiers.values() if value.startswith(tier)), None)


def current_tier(rec, loc):
    '''最新重判条目的当前档位；没有重判记录时取初判档位。'''
    field, tiers, empty = loc['field'], loc['tier'], loc['empty']
    entries = [
        e for e in rec['sections'].get(field['reassessments'], [])
        if e['fields'] or e['head'].strip(' 。.') not in ('', empty)
    ]
    if entries:
        return tier_prefix(entries[-1]['fields'].get(field['overview_tier'], ''), tiers)
    return tier_prefix(rec['fields'].get(field['tier_rationale'], ''), tiers)


def read_tasks(root, names, log_fields):
    '''读 piton/tasks/<编号>.md，返回 ({编号: 记录}, 问题列表)。'''
    recs, problems = {}, []
    tasks = root / WORKSPACE_DIR / 'tasks'
    paths = sorted((p for p in tasks.glob('*.md') if p.stem.isdigit()), key=lambda p: int(p.stem)) if tasks.is_dir() else []
    for path in paths:
        try:
            text = path.read_bytes().decode('utf-8-sig')
        except (OSError, UnicodeError) as error:
            problems.append(tr('{0} 读取失败：{1}', path, error))
            continue
        recs[path.stem] = dict(path=path.resolve(), **parse_record(text, names, log_fields))
    return recs, problems


def read_status(root):
    '''读 piton/status.md，返回 (表头, 行, 问题或 None, 原文)。'''
    path = root / WORKSPACE_DIR / 'status.md'
    if not path.is_file():
        return [], [], tr('piton/status.md 不存在'), ''
    try:
        text = path.read_bytes().decode('utf-8-sig')
    except (OSError, UnicodeError) as error:
        return [], [], tr('{0} 读取失败：{1}', path, error), ''
    header, rows = parse_table(text)
    return header, rows, None, text
