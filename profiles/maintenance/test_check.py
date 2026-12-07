#!/usr/bin/env python3
"""用临时目录验证条目校验器的命令行行为。"""

import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest


SCRIPT = Path(__file__).with_name("check.py").resolve()
VALID = """# 图表
最后核对：2026-12-07
官方来源：
- 官方文档 https://example.org/v5/3.12/?lang=zh

解决的用户问题 = 让页面上的数字变成能看懂的图
前置条件 = 需要一个能运行 JavaScript 的网页
适合谁 = 维护数据看板的人
更省的做法 = 先判断表格是否足够
维护成本与风险 = 依赖需要维护
命中的风险类别 =
- 依赖：引入第三方库
验证方法 = 用固定数据验证图表刻度
"""
INDEX = "# 条目\n- [图表](chart.md) — 展示数据\n"


class CheckProfilesTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.profiles = Path(temp.name) / "profiles"
        self.profiles.mkdir()

    def run_check(self, entry=VALID, index=INDEX):
        if entry is not None:
            (self.profiles / "chart.md").write_text(entry, encoding="utf-8")
        if index is not None:
            (self.profiles / "README.md").write_text(index, encoding="utf-8")
        return subprocess.run(
            [sys.executable, "-B", str(SCRIPT), str(self.profiles), "--today", "2026-12-07"],
            capture_output=True,
            text=True,
            env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
            check=False,
        )

    def assert_fails(self, expected, entry=VALID, index=INDEX):
        result = self.run_check(entry, index)
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn(f"失败｜{expected}", result.stdout.splitlines(), result.stdout)
        self.assertIn("  - profiles/", result.stdout)

    def test_valid_profile(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        lines = result.stdout.splitlines()
        self.assertEqual(len(lines), 8)
        self.assertTrue(all(line.startswith("通过｜") for line in lines))

    def test_columns(self):
        for before, after in (
            ("# 图表", "## 图表"),
            ("最后核对：2026-12-07\n", ""),
            ("官方来源：\n", ""),
            ("前置条件 = 需要一个能运行 JavaScript 的网页\n", ""),
            ("适合谁 = 维护数据看板的人", "适合谁 =   "),
            ("适合谁 = 维护数据看板的人", "适合谁 = 甲\n适合谁 = 乙"),
            ("适合谁 = 维护数据看板的人", "适合谁 = 甲\n多余栏目 = 乙"),
        ):
            with self.subTest(after=after):
                self.assert_fails("栏目齐全", VALID.replace(before, after))

    def test_date(self):
        for value in ("2026/12/07", "2026-02-29", "2026-12-08"):
            with self.subTest(value=value):
                self.assert_fails("最后核对", VALID.replace("2026-12-07", value))

    def test_sources(self):
        for value in (
            "- http://example.org/docs",
            "- 只有前缀 https://",
            "https://example.org/docs",
        ):
            with self.subTest(value=value):
                entry = VALID.replace("- 官方文档 https://example.org/v5/3.12/?lang=zh", value)
                self.assert_fails("官方来源", entry)

    def test_risk_categories(self):
        for value in (
            "=\n- 预算：需要额外付款",
            "=\n- 依赖：  ",
            "=\n依赖：引入第三方库",
            "= 无\n- 依赖：引入第三方库",
            "= 依赖：引入第三方库",
        ):
            with self.subTest(value=value):
                entry = VALID.replace("=\n- 依赖：引入第三方库", value)
                self.assert_fails("风险类别", entry)

    def test_risk_none_without_items(self):
        entry = VALID.replace("=\n- 依赖：引入第三方库", "= 无")
        result = self.run_check(entry)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertTrue(any(line.startswith("通过｜风险类别（") for line in result.stdout.splitlines()))

    def test_versions(self):
        for version in (
            "3.12", "5.0.1", "/bin/v2/run", "最新版", "最新版本", "18+", "18 以上",
            "https://example.org/v2/guide",
        ):
            with self.subTest(version=version):
                self.assert_fails("无版本号", VALID.replace("图表刻度", f"图表刻度 {version}"))

    def test_source_links_are_exempt_from_version_check(self):
        entry = VALID.replace("\n\n", "\n- http://example.org/v2/guide\n\n", 1)
        result = self.run_check(entry)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_field_value_may_be_a_list(self):
        entry = VALID.replace("验证方法 = ", "验证方法 =\n- ")
        result = self.run_check(entry)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_field_with_neither_value_nor_list_is_empty(self):
        self.assert_fails("栏目齐全", VALID.replace("验证方法 = ", "验证方法 =\n"))

    def test_ip_address_is_not_a_version(self):
        result = self.run_check(VALID.replace("图表刻度", "图表刻度 127.0.0.1"))
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_line_limit(self):
        padding = "\n" * (30 - len(VALID.splitlines()))
        result = self.run_check(VALID + padding)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assert_fails("篇幅", VALID + padding + "\n")

    def test_placeholders(self):
        self.assert_fails("无占位", VALID.replace("图表刻度", "<填写验证方法>"))

    def test_index(self):
        for index in (INDEX.replace("chart.md", "missing.md"), "# 条目\n"):
            with self.subTest(index=index):
                self.assert_fails("索引一致", index=index)

    def test_no_index(self):
        result = self.run_check(index=None)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        lines = result.stdout.splitlines()
        self.assertIn("缺席｜索引一致 profiles/README.md 尚未建立", lines)
        self.assertFalse(any(line.startswith(("通过｜索引一致", "失败｜")) for line in lines))

    def test_no_entries(self):
        result = self.run_check(entry=None)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(result.stdout.splitlines(), ["缺席｜条目 profiles/ 下没有条目"])


if __name__ == "__main__":
    unittest.main()
