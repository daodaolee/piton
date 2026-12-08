#!/usr/bin/env python3
"""只读校验 L2 范式页、清单和场景库。"""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
import re
import unicodedata
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[2]
PAGES = "maintenance/paradigms/pages.md"
SCENARIOS = "maintenance/paradigms/scenarios.md"
PAGES_HEADER = ("页名", "文件名", "产物", "引用它的规则")
SCENARIOS_HEADER = ("#", "场景", "常见错误", "应该怎么做", "页", "相关规则", "L1 场景")
COLUMNS_HEADER = ("栏目", "要求", "来源规则")
SECTIONS = ("何时写", "必填栏目", "最小示例", "检查", "常见错误")
F9_COLUMNS = {
    "task-record.md": ("当前状态", "档位与理由", "做了什么", "验证结果", "例外登记", "待办"),
    "status-overview.md": ("任务编号", "当前档位", "当前状态", "任务记录链接"),
}
PAGE_LIMIT = 3000
TOTAL_LIMIT = 40000
# 20–29 字符命中两页沿用的 F5 栏目列举，30 是当前基线无此误报的最小值。
COPY_LIMIT = 30
RULE = re.compile(r"(?<!\w)[FCM][0-9]+(?!\w)", re.ASCII)
RULE_START = re.compile(r"^\*\*([FCM][0-9]+) ")
MARKER = re.compile(r"\[(?:脚本|评审|人)\]")
BANNED = re.compile(r"试跑|orca|协调者|worker|codex|(?<![a-z0-9_])D\d+(?![a-z0-9_])", re.I)
HEADING = re.compile(r"^ {0,3}(#{1,6})[ \t]+(.+?)\s*$")
FENCE = re.compile(r"^ {0,3}(`{3,}|~{3,})(.*)$")
BULLET = re.compile(r"^\s*(?:[-+*]|[0-9]+[.)])\s+")
SCENE_TAG = re.compile(r"（场景 ([1-9][0-9]*)）$")
BASIS = re.compile(r"^依据(?=$|[\s:：])")
DESTINATION = r"""(?:<(?P<angle>[^<>]*)>|(?P<bare>(?:[^\s()]|\([^()\s]*\))*))"""
LINK = re.compile(
    rf"""\]\(\s*{DESTINATION}(?:\s+(?:"[^"]*"|'[^']*'|\([^()]*\)))?\s*\)"""
)
LINK_DEFINITION = re.compile(rf"^\s{{0,3}}\[[^]]+\]:\s*{DESTINATION}")


def read_text(path, errors):
    try:
        return path.read_bytes().decode("utf-8")
    except (OSError, UnicodeError) as error:
        errors.append(f"{path} 读取失败：{error}")
        return ""


def table_rows(lines, header, where, errors):
    """读取仓库约定的首尾竖线表格，保留行号以定位错误。"""
    found_header = False
    rows = []
    for number, raw in lines:
        line = raw.strip()
        if "|" not in line:
            continue
        cells = tuple(cell.strip() for cell in re.split(r"(?<!\\)\|", line[1:-1]))
        location = f"{where}:{number}"
        if not line.startswith("|") or not line.endswith("|") or len(cells) != len(header):
            errors.append(f"{location} 表格每行应有 {len(header)} 列及首尾竖线")
        elif cells == header:
            found_header = True
        elif all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        elif not all(cells):
            errors.append(f"{location} 表格有空列")
        else:
            rows.append((location, cells))
    if not found_header:
        errors.append(f"{where} 缺少表头「{'、'.join(header)}」")
    if not rows:
        errors.append(f"{where} 缺少有效数据行")
    return rows


def check_inventory(text, documents, errors):
    pages = {}
    for where, (name, filename, _, references) in table_rows(
        enumerate(text.splitlines(), 1), PAGES_HEADER, PAGES, errors
    ):
        path = Path(filename.strip("`"))
        if path.name != str(path) or path.suffix != ".md":
            errors.append(f"{where} 页文件名无效：{filename}")
            continue
        if path in pages or any(previous == name for previous, _ in pages.values()):
            errors.append(f"{where} 页名或文件名重复：{name}、{filename}")
        pages[path] = (name, references)
        if path not in documents:
            errors.append(f"{where} {name} 对应的文件 {path} 不存在")
    for path in sorted(documents.keys() - pages.keys()):
        errors.append(f"zh/paradigms/{path} 未在 {PAGES} 登记")
    return pages


def check_scenarios(text, pages, errors):
    names = {name for name, _ in pages.values()}
    scenarios = {}
    for expected, (where, cells) in enumerate(
        table_rows(enumerate(text.splitlines(), 1), SCENARIOS_HEADER, SCENARIOS, errors), 1
    ):
        number, _, _, _, name, _, _ = cells
        if number != str(expected):
            errors.append(f"{where} 场景编号 {number!r} 不连续，应为 {expected}")
        if name not in names:
            errors.append(f"{where} 场景 {number} 的页「{name}」未在页清单登记")
        scenarios[number] = name
    counts = Counter(scenarios.values())
    for name in sorted(names):
        if counts[name] < 3:
            errors.append(f"「{name}」有 {counts[name]} 个场景，至少需要 3 个")
    return scenarios


def load_rules(root, errors):
    rules = {}
    sources = [(Path("zh/constitution/constitution.md"), "CM")]
    flow_paths = sorted((root / "zh" / "flow").glob("*.md"))
    if not flow_paths:
        errors.append("zh/flow/ 中没有规则文件")
    sources.extend((path.relative_to(root), "F") for path in flow_paths)
    for path, prefixes in sources:
        active = None
        found = False
        for number, line in enumerate(read_text(root / path, errors).splitlines(), 1):
            match = RULE_START.match(line)
            if match and match[1][0] in prefixes:
                rule = match[1]
                active = []
                found = True
                if rule in rules:
                    errors.append(f"{path}:{number} 规则编号 {rule} 重复定义")
                rules[rule] = (f"{path}:{number} {rule}", active)
            elif HEADING.match(line):
                active = None
            if active is not None:
                active.append(line)
        if not found:
            errors.append(f"{path} 没有识别到 {prefixes} 规则定义")
    return rules


def copy_windows(text, size=COPY_LIMIT):
    # 先去空白，其他非汉字、非标点字符断开片段。
    fragments = "".join(
        char if unicodedata.name(char, "").startswith("CJK UNIFIED IDEOGRAPH")
        or unicodedata.name(char, "").startswith("CJK COMPATIBILITY IDEOGRAPH")
        or char == "〇" or unicodedata.category(char).startswith("P") else " "
        for char in text if not char.isspace()
    ).split()
    for fragment in fragments:
        for offset in range(len(fragment) - size + 1):
            yield fragment[offset:offset + size]


def rule_sentences(lines):
    # 原句含编号或英文时，连续中文片段可能短于阈值，另按整句比对。
    for line in lines:
        prose = BULLET.sub("", line.strip(), count=1)
        prose = re.sub(r"^\*\*[FCM][0-9]+ .*?\*\*\s*", "", prose)
        for sentence in re.findall(r"[^。！？]+[。！？]", prose):
            yield re.sub(r"\s+", "", sentence)


def parse_page(lines):
    headings, blocks, prose = [], defaultdict(list), defaultdict(list)
    section, fence, body = "", "", []
    for number, line in enumerate(lines, 1):
        match = FENCE.match(line)
        if fence:
            if match and match[1].startswith(fence) and not match[2].strip():
                blocks[section].append(body)
                fence, body = "", []
            else:
                body.append((number, line))
        elif match:
            fence = match[1]
        else:
            heading = HEADING.match(line)
            if heading:
                level, title = len(heading[1]), heading[2]
                headings.append((level, title, number))
                if level <= 2:
                    section = title if level == 2 else ""
                    continue
            prose[section].append((number, line))
    return headings, blocks, prose, bool(fence)


def markdown_anchors(path):
    lines = path.read_bytes().decode("utf-8").splitlines()
    headings, _, prose, _ = parse_page(lines)
    anchors = set()
    for _, title, _ in headings:
        base = re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
        anchor, suffix = base, 1
        while anchor in anchors:
            anchor = f"{base}-{suffix}"
            suffix += 1
        anchors.add(anchor)
    for section in prose.values():
        for _, line in section:
            anchors.update(re.findall(r"""<(?:a|[a-z][a-z0-9]*)\b[^>]*\b(?:id|name)=["']([^"']+)["']""", line))
    return anchors


def bad_links(path, lines, in_code=False):
    for number, line in lines:
        matches = list(LINK.finditer(line))
        if definition := LINK_DEFINITION.match(line):
            matches.append(definition)
        for match in matches:
            destination = match["angle"] if match["angle"] is not None else match["bare"]
            if in_code and match["angle"] == "记录位置":
                continue
            try:
                url = urlsplit(destination)
                if url.scheme or url.netloc or url.path.startswith("/"):
                    continue
                target = path.parent / unquote(url.path) if url.path else path
                if not target.exists():
                    yield f"{number} 行相对链接 {destination!r} 无法解析"
                elif url.fragment and target.suffix.lower() == ".md" and unquote(url.fragment) not in markdown_anchors(target):
                    yield f"{number} 行相对链接 {destination!r} 的锚点不存在"
            except (OSError, ValueError):
                yield f"{number} 行相对链接 {destination!r} 无法解析"


def check_example(blocks, allowed, where, errors):
    if len(blocks) != 1 or not any(line.strip() for _, line in blocks[0]):
        errors.append(f"{where}「最小示例」应包含一个非空且闭合的代码块")
        return
    lines = [line.strip() for _, line in blocks[0] if line.strip()]
    basis = [index for index, line in enumerate(lines) if BASIS.match(line)]
    if len(basis) != 1 or basis[0] == 0 or (basis[0] != len(lines) - 1 and lines[basis[0]] != "依据"):
        errors.append(f"{where} 示例须先写结论，末尾写「依据」行或依据段")
        return
    before = set(RULE.findall("\n".join(lines[:basis[0]])))
    refs = set(RULE.findall("\n".join(lines[basis[0]:])))
    if before:
        errors.append(f"{where} 示例在「依据」前出现规则编号：{'、'.join(sorted(before))}")
    if not refs:
        errors.append(f"{where} 示例「依据」缺少规则编号")
    if unrelated := refs - allowed:
        errors.append(f"{where} 示例「依据」有本页无关规则：{'、'.join(sorted(unrelated))}")


def check_page(directory, path, text, expected_name, scenarios, markers, rule_windows, sentences, errors):
    where = f"zh/paradigms/{path}"
    lines = text.splitlines()
    headings, blocks, prose, unclosed = parse_page(lines)
    titles = [title for level, title, _ in headings if level == 2]
    if titles != list(SECTIONS):
        errors["结构"].append(f"{where} 二级标题顺序或文字不符，实际为 {titles!r}")
    first = next(((title, number) for level, title, number in headings if level == 1), None)
    if (
        first is None or first[1] != 1 or len(lines) < 2 or not lines[1].strip()
        or lines[1].lstrip().startswith(("#", "```", "~~~", "|")) or BULLET.match(lines[1])
    ):
        errors["结构"].append(f"{where} 首行须为一级标题，次行须紧接一句用途")
    if expected_name is not None and (first is None or first[0] != expected_name):
        errors["页清单"].append(f"{where} 首个一级标题应为「{expected_name}」")
    if unclosed:
        errors["结构"].append(f"{where} 有未闭合的代码块")

    rows = table_rows(prose["必填栏目"], COLUMNS_HEADER, where, errors["栏目表"])
    columns = {name for _, (name, _, _) in rows}
    for name in F9_COLUMNS.get(path.as_posix(), ()):
        if name not in columns:
            errors["F9 栏目"].append(f"{where}「必填栏目」缺少 F9 原词「{name}」")

    allowed = {rule for _, (_, _, sources) in rows for rule in RULE.findall(sources)}
    checks = [(number, line) for number, line in prose["检查"] if line.strip()]
    if not checks:
        errors["检查条目"].append(f"{where}「检查」缺少条目")
    for number, line in checks:
        entry = BULLET.sub("", line, count=1).strip()
        rule = RULE.match(entry)
        labels = set(MARKER.findall(entry))
        if not rule or not labels:
            errors["检查条目"].append(f"{where}:{number} 条目须以规则编号开头且含检查标记")
        if rule:
            allowed.add(rule[0])
            original = markers.get(rule[0])
            if original == set() and labels:
                print(f"缺席｜{where}:{number} {rule[0]} 上游无检查行标记，无法对照")
            elif original and (extra := labels - original):
                errors["检查条目"].append(
                    f"{where}:{number} {rule[0]} 使用上游检查行未列出的标记 {'、'.join(sorted(extra))}"
                )

    check_example(blocks["最小示例"], allowed, where, errors["最小示例"])
    code_lines = set()
    for section_blocks in blocks.values():
        for block in section_blocks:
            code_lines.update(number for number, _ in block)
            errors["相对链接"].extend(f"{where}:{error}" for error in bad_links(directory / path, block, in_code=True))
    outside_code = ((number, line) for number, line in enumerate(lines, 1) if number not in code_lines)
    errors["相对链接"].extend(f"{where}:{error}" for error in bad_links(directory / path, outside_code))

    mistakes = [(number, line) for number, line in prose["常见错误"] if line.strip()]
    count = sum(bool(BULLET.match(line)) for _, line in mistakes)
    if count < 3:
        errors["常见错误"].append(f"{where} 只有 {count} 条常见错误，至少需要 3 条")
    for number, line in mistakes:
        tag = SCENE_TAG.search(line.rstrip())
        if not BULLET.match(line) or not tag:
            errors["常见错误"].append(f"{where}:{number} 条目末尾须写「（场景 N）」")
        elif tag[1] not in scenarios:
            errors["常见错误"].append(f"{where}:{number} 场景 {tag[1]} 不存在")
        elif expected_name is not None and scenarios[tag[1]] != expected_name:
            errors["常见错误"].append(f"{where}:{number} 场景 {tag[1]} 属于「{scenarios[tag[1]]}」")

    for number, line in enumerate(lines, 1):
        for rule in sorted(set(RULE.findall(line)) - markers.keys()):
            errors["页内规则编号"].append(f"{where}:{number} 引用了不存在的规则 {rule}")
    compact = re.sub(r"\s+", "", text)
    sentence = next((sentence for sentence in sentences if sentence in compact), None)
    if sentence:
        errors["规则正文复写"].append(f"{where} 与 {sentences[sentence]} 原句重合「{sentence}」")
    elif fragment := next((part for part in copy_windows(text) if part in rule_windows), None):
        errors["规则正文复写"].append(f"{where} 与 {rule_windows[fragment]} 重合「{fragment}」")


def report(label, errors, detail):
    if errors:
        print(f"失败｜{label}")
        for error in errors:
            print(f"  - {error}")
    else:
        print(f"通过｜{label}（{detail}）")
    return bool(errors)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=ROOT, help="仓库根目录，默认由脚本位置推出")
    root = parser.parse_args().root.resolve()
    directory = root / "zh" / "paradigms"
    errors = defaultdict(list)
    read_errors = errors["读取校验文件"]
    pages_text = read_text(root / PAGES, read_errors)
    scenarios_text = read_text(root / SCENARIOS, read_errors)
    documents = {
        path.relative_to(directory): read_text(path, read_errors)
        for path in sorted(directory.rglob("*.md"))
        if "maintenance" not in path.relative_to(directory).parts and path.is_file()
    }
    rules = load_rules(root, read_errors)
    if not documents:
        read_errors.append("zh/paradigms/ 没有范式页")
    if report("读取校验文件", read_errors, f"{len(documents)} 页及清单、场景库、上游规则"):
        return 1

    pages = check_inventory(pages_text, documents, errors["页清单"])
    scenarios = check_scenarios(scenarios_text, pages, errors["场景库"])
    rule_windows, sentences, markers = {}, {}, {}
    for rule, (location, lines) in rules.items():
        rule_windows.update(dict.fromkeys(copy_windows("\n".join(lines)), location))
        sentences.update(dict.fromkeys(rule_sentences(lines), location))
        markers[rule] = {label for line in lines if line.startswith("- 检查：") for label in MARKER.findall(line)}
    for name, references in pages.values():
        refs = {ref.strip() for ref in re.split("[,，、]", references)}
        if not any(ref.startswith(("F", "C")) and ref in rules for ref in refs):
            errors["清单规则引用"].append(f"「{name}」没有有效的 F 或 C 规则引用")
        for ref in sorted(refs - rules.keys()):
            errors["清单规则引用"].append(f"「{name}」引用了不存在的规则 {ref!r}")

    for path, text in documents.items():
        name = pages[path][0] if path in pages else None
        check_page(directory, path, text, name, scenarios, markers, rule_windows, sentences, errors)
        if not text.strip():
            errors["结构"].append(f"zh/paradigms/{path} 为空，页内检查缺席")
    for filename in F9_COLUMNS:
        if Path(filename) not in documents:
            errors["F9 栏目"].append(f"zh/paradigms/{filename} 缺席，无法校验 F9 栏目")

    for path, text in [(PAGES, pages_text), (SCENARIOS, scenarios_text), *(
        (f"zh/paradigms/{path}", text) for path, text in documents.items()
    )]:
        for number, line in enumerate(text.splitlines(), 1):
            for match in BANNED.finditer(line):
                errors["禁用词与决策编号"].append(f"{path}:{number} 出现「{match[0]}」")

    results = []
    for path, text in documents.items():
        length = len(text)
        detail = f"{length} 字符，上限 {PAGE_LIMIT}"
        results.append(report(f"单页字符预算 zh/paradigms/{path}", [detail] if length > PAGE_LIMIT else [], detail))
    total = sum(map(len, documents.values()))
    detail = f"{len(documents)} 页合计 {total} 字符，上限 {TOTAL_LIMIT}"
    results.append(report("总字符预算", [detail] if total > TOTAL_LIMIT else [], detail))
    for label, detail in (
        ("结构", "每页一级标题后紧接用途，二级标题齐全且顺序一致"),
        ("页清单", f"{len(pages)} 项与页文件及一级标题一一对应"),
        ("场景库", f"{len(scenarios)} 个场景编号连续，每行七列非空，每页至少三个"),
        ("清单规则引用", "每页至少有一条有效 F 或 C 引用，登记编号均有定义"),
        ("页内规则编号", "F、C、M 引用均有定义"),
        ("规则正文复写", f"未命中原句或连续 {COPY_LIMIT} 字符片段的比对判据"),
        ("相对链接", "相对链接的本地目标及适用的 Markdown 锚点存在，示例记录位置占位除外"),
        ("最小示例", "最小示例有一个闭合的非空代码块，规则编号仅出现在末尾依据并来自检查条目或来源规则"),
        ("检查条目", "每条有规则编号及标记，上游有检查标记时未使用额外标记"),
        ("常见错误", "每页至少三条，末尾场景编号均属于本页"),
        ("禁用词与决策编号", "页、清单及场景库均无禁用内容"),
        ("栏目表", "每页均有栏目、要求、来源规则三列表格"),
        ("F9 栏目", "任务记录及状态总览均包含脚本列出的 F9 栏目"),
    ):
        results.append(report(label, errors[label], detail))
    return int(any(results))


if __name__ == "__main__":
    raise SystemExit(main())
