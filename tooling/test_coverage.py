#!/usr/bin/env python3
'''校验 L0、L1 的脚本检查标记与覆盖表一致。'''

import re
import unittest
from collections import Counter
from pathlib import Path

if __package__:
    from .record_io import parse_table
else:
    from record_io import parse_table

ROOT = Path(__file__).resolve().parents[1]
RULE_START = re.compile(r'^\*\*([MCF][0-9]+)\s')
RULE_CELL = re.compile(r'([MCF][0-9]+)(?:（[^（）]+）| \([^()]+\))?')
EDITIONS = {
    'coverage.zh-CN.md': (
        ['规则', '检查内容', '状态', '实现位置', '备注'],
        {'已实现', '本阶段实现', '部分实现（余项缺口）', '项目门禁提供', '缺口'},
    ),
    'coverage.md': (
        ['Rule', 'Check', 'Status', 'Checker', 'Scope'],
        {'Implemented', 'Partial', 'Project gate'},
    ),
}


class CoverageChecks(unittest.TestCase):
    maxDiff = None

    def test_coverage_matches_script_markers(self):
        expected = Counter()
        paths = [ROOT / 'zh' / 'constitution' / 'constitution.md', *sorted((ROOT / 'zh' / 'flow').glob('*.md'))]
        for path in paths:
            rule = None
            for number, line in enumerate(path.read_text(encoding='utf-8').splitlines(), 1):
                heading = RULE_START.match(line)
                if heading:
                    rule = heading[1]
                _, _, checks = line.partition('检查：')
                count = checks.count('[脚本]')
                if count:
                    self.assertIsNotNone(rule, f'{path.relative_to(ROOT)}:{number} 的脚本检查未找到规则编号')
                    expected[rule] += count

        for filename, (columns, statuses) in EDITIONS.items():
            with self.subTest(filename=filename):
                header, rows = parse_table((ROOT / 'tooling' / filename).read_text(encoding='utf-8'))
                self.assertEqual(header, columns)
                actual = Counter()
                for row in rows:
                    label = row.get(columns[0], '')
                    match = RULE_CELL.fullmatch(label)
                    self.assertIsNotNone(match, f'Invalid rule ID: {label!r}')
                    self.assertIn(row.get(columns[2]), statuses, f'Invalid status for {label}')
                    actual[match[1]] += 1
                self.assertEqual(actual, expected)


if __name__ == '__main__':
    unittest.main()
