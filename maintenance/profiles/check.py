#!/usr/bin/env python3
"""只读校验 profiles/ 下的条目格式和索引。"""

import argparse
from collections import defaultdict
from datetime import date
from pathlib import Path
import re


FIELDS = (
    "解决的用户问题",
    "前置条件",
    "适合谁",
    "更省的做法",
    "维护成本与风险",
    "命中的风险类别",
    "验证方法",
)
RISK_FIELD = "命中的风险类别"
RISK_CATEGORIES = {
    "数据结构或迁移", "公共接口", "依赖", "权限与认证",
    "安全配置", "不可逆操作", "跨模块改动",
}
DATE_PREFIX = "最后核对："
SOURCE_PREFIX = "官方来源："
FIELD = re.compile(r"^(\S[^=]*?)\s*=\s*(.*)$")
STAMP = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}")
SOURCE_LINK = re.compile(r"https?://[^\W_][^\s<>()\[\]\x60]*")
VERSION = re.compile(r"\d+\.\d+|\b[vV]\d+|最新版(?:本)?|\d+\+|\d+\s*以上")
IPV4 = re.compile(r"\b\d{1,3}(?:\.\d{1,3}){3}\b")
PLACEHOLDER = re.compile(r"<[^<>\n]*[一-鿿][^<>\n]*>")
INDEX_LINK = re.compile(r"^- \[[^\]]+\]\(([^()]+\.md)\)")
CHECKS = (
    ("栏目齐全", "名称、核对日期、官方来源和七个栏目齐备"),
    ("最后核对", "日期有效且不晚于今天"),
    ("官方来源", "每个条目至少提供一条 HTTPS 链接"),
    ("风险类别", "风险类别和理由符合格式"),
    ("无版本号", "正文无版本号写法"),
    ("篇幅", "每个条目不超过 30 行"),
    ("无占位", "无中文尖括号占位"),
    ("索引一致", "索引链接有效且覆盖所有条目"),
)


def parse_date(value):
    if not STAMP.fullmatch(value):
        raise ValueError("日期须为 YYYY-MM-DD")
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise ValueError("日期不真实") from None


def check_entry(path, today, errors, max_age_days=0, stale=None):
    def error(check, message):
        errors[check].append(f"profiles/{path.name}：{message}")

    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        error("栏目齐全", f"读取失败：{exc}")
        return

    if not lines or not re.fullmatch(r"# +\S.*", lines[0]):
        error("栏目齐全", "首行须为「# 名称」")

    fields = defaultdict(list)
    dates = []
    source_count = 0
    has_source_link = False
    risk_items = []
    list_items = defaultdict(list)
    section = None
    for number, line in enumerate(lines, start=1):
        if line.startswith(DATE_PREFIX):
            dates.append(line[len(DATE_PREFIX):].strip())
            section = None
            continue

        is_source_link = False
        if line.startswith(SOURCE_PREFIX):
            source_count += 1
            section = SOURCE_PREFIX
        elif number > 1 and not line.startswith("- ") and (field := FIELD.fullmatch(line)):
            name, value = field.groups()
            fields[name].append(value.strip())
            section = name
        elif section == SOURCE_PREFIX and line.startswith("- "):
            links = SOURCE_LINK.findall(line[2:])
            is_source_link = bool(links)
            has_source_link |= any(link.startswith("https://") for link in links)
        elif section == RISK_FIELD and line.strip():
            risk_items.append((number, line))
        elif section in FIELDS and line.startswith("- ") and line[2:].strip():
            list_items[section].append(line)
        elif line.strip():
            section = None

        if not is_source_link and (version := VERSION.search(IPV4.sub("", line))):
            error("无版本号", f"第 {number} 行含「{version[0]}」")

    for name, count in ((DATE_PREFIX, len(dates)), (SOURCE_PREFIX, source_count)):
        if count != 1:
            error("栏目齐全", f"「{name}」应有 1 行，现有 {count} 行")

    for name in FIELDS:
        values = fields.get(name, [])
        if len(values) != 1:
            error("栏目齐全", f"「{name}」应有 1 栏，现有 {len(values)} 栏")
        elif not values[0] and not (list_items[name] or (name == RISK_FIELD and any(
            line.startswith("- ") and line[2:].strip() for _, line in risk_items
        ))):
            error("栏目齐全", f"「{name}」为空")

    for name in sorted(fields.keys() - set(FIELDS)):
        error("栏目齐全", f"多出栏目「{name}」")

    if not dates:
        error("最后核对", f"缺少「{DATE_PREFIX}」")
    for value in dates:
        try:
            checked = parse_date(value)
        except ValueError as exc:
            error("最后核对", str(exc))
        else:
            if checked > today:
                error("最后核对", f"{value} 晚于 {today.isoformat()}")
            elif max_age_days > 0 and stale is not None:
                age = (today - checked).days
                if age > max_age_days:
                    stale.append(f"profiles/{path.name}：已超过 {max_age_days} 天未复核（上次核对 {value}，距今 {age} 天）")

    if not has_source_link:
        error("官方来源", "须在「官方来源：」下用「- 」列出至少一条 HTTPS 链接")

    if fields.get(RISK_FIELD):
        risk_value = fields[RISK_FIELD][0]
        if risk_value == "无":
            if risk_items:
                error("风险类别", "值为「无」时不得再列子条目")
        elif risk_value or not risk_items:
            error("风险类别", "须写「无」或另起行列出风险类别和理由")
        else:
            for number, line in risk_items:
                category, _, reason = line[2:].partition("：")
                if not line.startswith("- ") or category not in RISK_CATEGORIES or not reason.strip():
                    error("风险类别", f"第 {number} 行须写成「- 允许的类别：理由」")

    if len(lines) > 30:
        error("篇幅", f"有 {len(lines)} 行，超过 30 行")
    for number, line in enumerate(lines, start=1):
        if placeholder := PLACEHOLDER.search(line):
            error("无占位", f"第 {number} 行含「{placeholder[0]}」")


def check_index(index, entries):
    try:
        lines = index.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError) as exc:
        return [f"profiles/README.md：读取失败：{exc}"]

    errors = []
    indexed = set()
    for number, line in enumerate(lines, start=1):
        if link := INDEX_LINK.match(line):
            target = index.parent / link[1]
            if not target.is_file():
                errors.append(f"profiles/README.md：第 {number} 行指向不存在的文件 {link[1]}")
            else:
                indexed.add(target)

    for entry in entries:
        if entry not in indexed:
            errors.append(f"profiles/{entry.name}：未列入 README.md 索引")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("profiles", type=Path, nargs="?", default=Path(__file__).resolve().parents[2] / "zh" / "profiles")
    parser.add_argument("--today", default=date.today().isoformat(), metavar="YYYY-MM-DD")
    parser.add_argument("--max-age-days", type=int, default=0, help="大于 0 时提示超过该天数未复核官方原文的条目")
    parser.add_argument("--fail-on-stale", action="store_true", help="配合 --max-age-days 使用，有超期条目时返回非 0")
    args = parser.parse_args()
    if args.max_age_days < 0:
        parser.error("--max-age-days 不能为负数")
    if args.fail_on_stale and args.max_age_days <= 0:
        parser.error("--fail-on-stale 须配合大于 0 的 --max-age-days 使用")
    try:
        today = parse_date(args.today)
    except ValueError as exc:
        parser.error(f"--today：{exc}")

    index = args.profiles / "README.md"
    entries = sorted(path for path in args.profiles.glob("*.md") if path != index and path.is_file())
    if not entries:
        print("缺席｜条目 profiles/ 下没有条目")
        return 0

    errors = defaultdict(list)
    stale = []
    for entry in entries:
        check_entry(entry, today, errors, max_age_days=args.max_age_days, stale=stale)
    if index.exists():
        errors["索引一致"] = check_index(index, entries)

    failed = False
    for name, explanation in CHECKS:
        if name == "索引一致" and name not in errors:
            print("缺席｜索引一致 profiles/README.md 尚未建立")
        elif errors[name]:
            failed = True
            print(f"失败｜{name}")
            for error in errors[name]:
                print(f"  - {error}")
        else:
            print(f"通过｜{name}（{explanation}）")
    if stale:
        label = "失败｜复核时效" if args.fail_on_stale else "提示｜复核时效"
        print(label)
        for item in stale:
            print(f"  - {item}")
        if args.fail_on_stale:
            failed = True
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
