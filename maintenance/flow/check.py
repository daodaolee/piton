#!/usr/bin/env python3
"""只读校验 L1 规则、场景库与追溯表。"""

import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
RULE_FILES = tuple(f"zh/flow/{name}.md" for name in ("tiers", "lifecycle", "record", "gates", "discovery"))
TRACE = "maintenance/flow/trace.md"
SCENARIOS = "maintenance/flow/scenarios.md"
CONSTITUTION = "zh/constitution/constitution.md"
CONSTITUTION_SCENARIOS = "maintenance/constitution/scenarios.md"

RULE_ID = r"F[0-9]+"
SCENE_ID = r"[0-9]+"
RULE_START = re.compile(rf"^\*\*({RULE_ID})")
RULE_HEADING = re.compile(rf"^\*\*{RULE_ID} [^*\s][^*]*。\*\*")
CHECK_MARKER = re.compile(r"\[(?:脚本|评审|人)\]")
TOPICS = set(
    "档位判断 升降档 小改动 紧急修复 新功能 新项目 留痕 确认点 评审 经验识别 需求沉淀 项目总览 选型 小闭环".split()
)
TRACE_HEADER = ("规则", "文件", "支撑场景", "为什么这些场景支撑这条规则")
SCENE_HEADER = ("#", "场景", "常见错误", "应该怎么做", "主题", "宪法已覆盖")

# 支持当前文档的行内链接，以及带标题、尖括号路径和引用式定义的常见写法。
DESTINATION = r"""(?:<(?P<angle>[^<>]*)>|(?P<bare>(?:[^\s()]|\([^()\s]*\))*))"""
LINK = re.compile(
    rf"""\]\(\s*{DESTINATION}(?:\s+(?:"[^"]*"|'[^']*'|\([^()]*\)))?\s*\)"""
)
LINK_DEFINITION = re.compile(rf"^\s{{0,3}}\[[^]]+\]:\s*{DESTINATION}")


def ids_in(text, prefixes):
    # 中文紧邻编号时仍是引用，同时避免把英文标识符的一部分当作编号。
    return re.findall(rf"(?<!\w)[{prefixes}][0-9]+(?!\w)", text, re.ASCII)


def report(label, errors, detail):
    if errors:
        print(f"失败｜{label}")
        for error in errors:
            print(f"  - {error}")
    else:
        print(f"通过｜{label}（{detail}）")
    return bool(errors)


def check_rule_body(path, location, checks, errors):
    if len(checks) != 1:
        errors.append(f"{path}:{location} 有 {len(checks)} 行「- 检查：」，应恰有 1 行")
    for line_no, line in checks:
        if not CHECK_MARKER.search(line):
            errors.append(f"{path}:{line_no}（{location}）检查行缺少 [脚本]、[评审] 或 [人] 标记")


def check_rules(documents):
    numbering_errors, check_errors = [], []
    rules = {}
    count = 0
    for path in RULE_FILES:
        location, checks = "", []
        for line_no, line in enumerate(documents[path].splitlines(), 1):
            match = RULE_START.match(line)
            if match:
                if location:
                    check_rule_body(path, location, checks, check_errors)
                rule_id = match[1]
                location, checks = f"{line_no} {rule_id}", []
                count += 1
                if not RULE_HEADING.match(line):
                    numbering_errors.append(f"{path}:{location} 标题应为「**{rule_id} 标题。**」")
                expected = f"F{count}"
                if rule_id != expected:
                    numbering_errors.append(f"{path}:{location} 编号不连续，应为 {expected}")
                if rule_id in rules:
                    numbering_errors.append(f"{path}:{location} 编号重复，首次出现于 {rules[rule_id]}")
                else:
                    rules[rule_id] = f"{path}:{line_no}"
            elif line.startswith("- 检查："):
                if location:
                    checks.append((line_no, line))
                else:
                    check_errors.append(f"{path}:{line_no} 检查行没有所属规则")
        if location:
            check_rule_body(path, location, checks, check_errors)
    if not count:
        numbering_errors.append(f"{'、'.join(RULE_FILES)} 未找到从 F1 起的规则")
    return rules, numbering_errors, check_errors


def read_table(path, text, header, id_pattern, errors):
    in_table = False
    for line_no, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            in_table = False
            continue
        where = f"{path}:{line_no}"
        if "|" not in line:
            if in_table:
                errors.append(f"{where} 无法识别的表格行：{line[:60]}")
            continue
        in_table = True
        row = line[1:] if line.startswith("|") else line
        row = row[:-1] if row.endswith("|") else row
        cells = tuple(cell.strip() for cell in row.split("|"))
        first = cells[0]
        valid_id = re.fullmatch(id_pattern, first)
        if valid_id:
            where += f" {first}" if first.startswith("F") else f" 场景 {first}"
        aligned_separator = all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells)
        if not line.startswith("|") or not line.endswith("|"):
            errors.append(f"{where} 无法识别的表格行，缺少首尾竖线")
        elif len(cells) != len(header) or r"\|" in line:
            errors.append(
                f"{where} 每行应有 {len(header)} 列，当前按竖线分得 {len(cells)} 列，单元格不得含竖线"
            )
            if valid_id:
                yield where, first, None
        elif cells == header or aligned_separator:
            continue
        elif not valid_id:
            errors.append(f"{where} 无法识别的表格行，首列为 {first!r}")
        else:
            if not all(cells):
                errors.append(f"{where} 有空列")
            yield where, first, cells


def check_scenarios(text, constitution_ids):
    errors, scenarios = [], {}
    uncovered = 0
    for expected, (where, number, cells) in enumerate(
        read_table(SCENARIOS, text, SCENE_HEADER, SCENE_ID, errors), 1
    ):
        if number != str(expected):
            errors.append(f"{where} 编号不连续，应为 {expected}")
        if cells is None:
            scenarios[number] = (where, None)
            continue
        _, scene, _, _, topic, coverage = cells
        scenarios[number] = (where, scene)
        if topic not in TOPICS:
            errors.append(f"{where} 主题 {topic!r} 不在允许主题内")
        if coverage == "无":
            uncovered += 1
        for ref in coverage.split() if coverage != "无" else ():
            if ref not in constitution_ids:
                errors.append(f"{where}「宪法已覆盖」含未知宪法编号 {ref!r}，整格可填「无」")
    if not scenarios:
        errors.append(f"{SCENARIOS} 未找到从 1 起的场景")
    for line_no, line in enumerate(text.splitlines(), 1):
        if "★" in line:
            match = re.match(r"\s*\|\s*([0-9]+)\s*\|", line)
            scene = f" 场景 {match[1]}" if match else ""
            errors.append(f"{SCENARIOS}:{line_no}{scene} 出现「★」")
    return scenarios, uncovered, errors


def check_duplicate_scenarios(scenarios, constitution_text):
    originals = {}
    for line in constitution_text.splitlines():
        match = re.match(r"\s*\|\s*([0-9]+)\s*\|([^|]+)\|", line)
        if match:
            originals[match[2].strip()] = match[1]
    return [
        f"{where} 的「场景」文本与 {CONSTITUTION_SCENARIOS} 场景 {originals[scene]} 完全相同"
        for where, scene in scenarios.values() if scene in originals
    ]


def check_trace(text, rules, scenarios):
    errors, seen = [], {}
    for where, rule_id, cells in read_table(TRACE, text, TRACE_HEADER, RULE_ID, errors):
        if rule_id not in rules:
            errors.append(f"{where} 对应的规则不存在")
        if rule_id in seen:
            errors.append(f"{where} 对应行重复，首次出现于 {seen[rule_id]}")
        else:
            seen[rule_id] = where
        if cells is None:
            continue
        _, _, support, reason = cells
        support_ids = set(support.split())
        if len(support_ids) < 3:
            errors.append(f"{where} 只有 {len(support_ids)} 个不同支撑场景，至少需要 3 个")
        # 按完整数字匹配。13 不计为 1 或 3。
        reason_ids = set(re.findall(r"[0-9]+", reason))
        for scene in sorted(support_ids):
            if scene not in scenarios:
                errors.append(f"{where} 的支撑场景 {scene} 在 {SCENARIOS} 中不存在")
            if scene not in reason_ids:
                errors.append(f"{where} 的「为什么」未提到支撑场景 {scene}")
    for rule_id, definition in rules.items():
        if rule_id not in seen:
            errors.append(f"{TRACE} 缺少 {rule_id} 的对应行，规则定义见 {definition}")
    return errors


def check_references(documents, rules, constitution_ids):
    errors, decisions = [], []
    for path in (*RULE_FILES, TRACE):
        for line_no, line in enumerate(documents[path].splitlines(), 1):
            where = f"{path}:{line_no}"
            for ref in dict.fromkeys(ids_in(line, "MC")):
                if ref not in constitution_ids:
                    errors.append(f"{where} 引用了不存在的宪法编号 {ref}")
            if path == TRACE:
                continue
            for ref in dict.fromkeys(ids_in(line, "F")):
                if ref not in rules:
                    errors.append(f"{where} 引用了不存在的流程规则 {ref}")
            for ref in dict.fromkeys(ids_in(line, "D")):
                decisions.append(f"{where} 引用了决策编号 {ref}")
    return errors, decisions


def check_links(documents):
    errors = []
    for path in RULE_FILES:
        for line_no, line in enumerate(documents[path].splitlines(), 1):
            matches = list(LINK.finditer(line))
            definition = LINK_DEFINITION.match(line)
            if definition:
                matches.append(definition)
            for match in matches:
                destination = match["angle"] if match["angle"] is not None else match["bare"]
                # URL、绝对路径和页内锚点不需要从当前文档所在目录查找。
                try:
                    url = urlsplit(destination)
                    if url.scheme or url.netloc or url.path.startswith("/") or not url.path:
                        continue
                    if (ROOT / path).parent.joinpath(unquote(url.path)).is_file():
                        continue
                except (OSError, ValueError):
                    pass
                errors.append(f"{path}:{line_no} 相对链接 {destination!r} 无法解析为文件")
    return errors


def check_length_and_intro(documents):
    lengths, errors, intro_errors = [], [], []
    for path in RULE_FILES:
        text = documents[path]
        length = len(text)
        lengths.append(f"{path} {length}")
        if length > 5000:
            errors.append(f"{path} 有 {length} 字符，超过单文件上限 5000")
        intro = "\n".join(text.splitlines()[:6])
        if "M1" not in ids_in(intro, "M"):
            intro_errors.append(f"{path}:1–6 开头说明缺少 M1")
    total = sum(len(documents[path]) for path in RULE_FILES)
    if total > 16000:
        errors.append(f"{'、'.join(RULE_FILES)} 合计 {total} 字符，超过总上限 16000")
    return errors, intro_errors, f"{'，'.join(lengths)}，合计 {total} 字符"


def main():
    documents, read_errors = {}, []
    for path in (*RULE_FILES, TRACE, SCENARIOS, CONSTITUTION, CONSTITUTION_SCENARIOS):
        try:
            with (ROOT / path).open(encoding="utf-8", newline="") as source:
                documents[path] = source.read()
        except (OSError, UnicodeError) as error:
            read_errors.append(f"{path} 读取失败：{error}")
    if read_errors:
        report("读取校验文件", read_errors, "")
        return 1

    constitution_ids = set(re.findall(r"^\*\*([MC][0-9]+)(?=[ .])", documents[CONSTITUTION], re.M))
    rules, numbering_errors, check_errors = check_rules(documents)
    scenarios, uncovered, scenario_errors = check_scenarios(documents[SCENARIOS], constitution_ids)
    trace_errors = check_trace(documents[TRACE], rules, scenarios)
    duplicates = check_duplicate_scenarios(scenarios, documents[CONSTITUTION_SCENARIOS])
    reference_errors, decision_errors = check_references(documents, rules, constitution_ids)
    length_errors, intro_errors, lengths = check_length_and_intro(documents)

    results = [
        report("规则编号", numbering_errors, f"{len(rules)} 条规则从 F1 起连续且唯一"),
        report("规则检查行", check_errors, "每条规则恰有 1 行检查且含标记"),
        report("追溯表", trace_errors, "规则逐条对应且每行至少有 3 个不同支撑场景及理由"),
        report("场景库", scenario_errors, f"{len(scenarios)} 个场景，编号、列、主题及覆盖标记有效"),
        report("与宪法场景库的文本比对", duplicates, "「场景」列无相同文本"),
        report("规则与追溯表的编号引用", reference_errors, "宪法及流程规则引用均存在"),
        report("规则中的相对链接", check_links(documents), "均指向文件"),
        report("规则中的决策编号", decision_errors, "无决策编号引用"),
        report("规则篇幅", length_errors, lengths),
        report("规则开头的 M1 说明", intro_errors, f"{len(RULE_FILES)} 个规则文件的前 6 行均含 M1"),
    ]
    if scenarios:
        percentage = f"{uncovered}/{len(scenarios)}（{uncovered / len(scenarios):.1%}）"
        if uncovered * 2 < len(scenarios):
            print(f"警告｜{SCENARIOS}「无」占比 {percentage}，低于 50%")
        else:
            print(f"通过｜{SCENARIOS}「无」占比 {percentage}，达到 50%")
    return int(any(results))


if __name__ == "__main__":
    sys.exit(main())
