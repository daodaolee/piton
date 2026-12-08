#!/usr/bin/env python3
"""校验场景库与规则源文件，并生成 zh/constitution/constitution.md。

用法：
  python3 maintenance/constitution/build.py          校验，通过后写入 constitution.md
  python3 maintenance/constitution/build.py --check  只校验，并与现有 constitution.md 比较
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT.parents[1] / "zh" / "constitution" / "constitution.md"
LIMIT = 8000
MIN_SCENARIOS = 3
MAINTENANCE_WORDS = ["scenarios.md", "CHANGELOG", "STANDARDS", "maintenance", "build.py"]


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def ids_in(text, prefix):
    return re.findall(r"^\*\*(%s\d+)[ .]" % prefix, text, re.M)


def contiguous(ids, prefix):
    return [int(i[1:]) for i in ids] == list(range(1, len(ids) + 1))


def parse_scenarios(text, errors):
    rows = []
    for line in text.splitlines():
        if re.match(r"^\| \d+ \|", line):
            row = line.rstrip()
            row = row[1:-1] if row.endswith("|") else row[1:]
            cells = [c.strip() for c in row.split("|")]
            if not all(cells):
                errors.append("场景 %s 有空列" % cells[0])
            rows.append(cells)
        elif line.startswith("|") and not (line.startswith("| #") or re.fullmatch(r"[|\-: ]+", line)):
            errors.append("场景表中有无法识别的行: %s" % line[:30])
    return rows


def main():
    check_only = "--check" in sys.argv[1:]
    errors = []

    header, meta, rules = read("header.md").strip(), read("meta.md").strip(), read("rules.md").strip()
    body = header + "\n\n" + meta + "\n\n" + rules + "\n"

    m_ids, c_ids = ids_in(meta, "M"), ids_in(rules, "C")
    w_ids = set(re.findall(r"^\*\*(W\d+)[ .]", read("STANDARDS.md"), re.M))
    known = set(m_ids) | set(c_ids)

    if not contiguous(m_ids, "M"):
        errors.append("M 编号不连续: %s" % m_ids)
    if not contiguous(c_ids, "C"):
        errors.append("C 编号不连续: %s" % c_ids)

    rows = parse_scenarios(read("scenarios.md"), errors)
    bad_rows = [r[0] for r in rows if len(r) != 5]
    if bad_rows:
        errors.append("场景列数不是 5: %s" % bad_rows)
    nums = [int(r[0]) for r in rows]
    if nums != list(range(1, len(nums) + 1)):
        errors.append("场景编号不连续")

    scene_ids = {i: set() for i in m_ids + c_ids}
    for r in rows:
        seen = set()
        for ref in r[-1].split():
            if ref in seen:
                errors.append("场景 %s 重复标注条目 %s" % (r[0], ref))
                continue
            seen.add(ref)
            if ref in scene_ids:
                scene_ids[ref].add(int(r[0]))
            elif ref not in w_ids:
                errors.append("场景 %s 引用了不存在的条目 %s" % (r[0], ref))

    count = {rid: len(ids) for rid, ids in scene_ids.items()}
    for rid, n in count.items():
        if n < MIN_SCENARIOS:
            errors.append("%s 只有 %d 个场景，不足 %d 个" % (rid, n, MIN_SCENARIOS))

    for ref in sorted(set(re.findall(r"\b([MC]\d+)\b", body))):
        if ref not in known:
            errors.append("宪法正文引用了不存在的条目 %s" % ref)

    for word in MAINTENANCE_WORDS:
        if word in body:
            errors.append("宪法正文出现维护信息: %s" % word)

    if len(body) > LIMIT:
        errors.append("宪法正文 %d 字符，超过上限 %d" % (len(body), LIMIT))

    print("规则 %d 条（M %d，C %d），场景 %d 个，正文 %d 字符" % (len(known), len(m_ids), len(c_ids), len(rows), len(body)))
    print("每条场景数: " + " ".join("%s=%d" % (k, v) for k, v in count.items()))

    if errors:
        print("\n校验失败:")
        for e in errors:
            print("  - " + e)
        return 1

    if check_only:
        same = OUT.exists() and OUT.read_text(encoding="utf-8") == body
        print("校验通过。constitution.md " + ("与源文件一致。" if same else "与源文件不一致。"))
        return 0 if same else 2

    OUT.write_text(body, encoding="utf-8")
    print("校验通过，已写入 %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
