"""验证标准 Agent Skill 导出脚本与导出产物的独立可运行性。"""

import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]
TOOLING = ROOT / 'tooling'
LINK = re.compile(r'\]\(([^)\s]+)\)')
INLINE_CODE = re.compile(r'`[^`\n]+`')


def markdown_links(path):
    stripped = INLINE_CODE.sub('', path.read_text(encoding='utf-8'))
    return LINK.findall(stripped)


class ExportSkillTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='export-skill-')
        self.addCleanup(temporary.cleanup)
        self.base = Path(temporary.name)
        self.out = self.base / 'harness-sop'

    def export(self, lang='zh', output=None, force=False):
        command = [sys.executable, '-B', str(TOOLING / 'export_skill.py'), '--lang', lang]
        if force:
            command.append('--force')
        command.append(str(output or self.out))
        return subprocess.run(command, capture_output=True, text=True)

    def test_export_produces_valid_portable_agentskill_package(self):
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        skill_md = self.out / 'SKILL.md'
        self.assertTrue(skill_md.is_file())
        text = skill_md.read_text(encoding='utf-8')
        self.assertTrue(text.startswith('---\n'))
        self.assertIn('name: harness-sop\n', text)
        self.assertIn('description:', text)
        self.assertIn('license: MIT\n', text)
        self.assertIn('compatibility:', text)
        self.assertIn('metadata:\n', text)
        self.assertLess(len(text.splitlines()), 200)
        self.assertNotIn('/Users/', text)
        self.assertNotIn(str(ROOT), text)

        for doc in (skill_md, self.out / 'references/record-checklist.md'):
            for dest in markdown_links(doc):
                parsed = urlsplit(dest)
                if parsed.scheme or not parsed.path:
                    continue
                target = (doc.parent / parsed.path).resolve()
                self.assertTrue(target.is_file(), f'{doc.name} 存在死链：{dest}')
                self.assertIn(self.out.resolve(), target.parents)

    def test_exported_skill_scripts_work_standalone_without_kit_repo(self):
        exported = self.export()
        self.assertEqual(exported.returncode, 0, exported.stdout + exported.stderr)

        project = self.base / 'sample-project'
        project.mkdir()
        install = subprocess.run(
            [sys.executable, '-B', str(self.out / 'scripts/install.py'), '--lang', 'zh',
             '--profiles', 'react', str(project)],
            capture_output=True, text=True,
        )
        self.assertEqual(install.returncode, 0, install.stdout + install.stderr)
        self.assertTrue((project / 'harness/constitution/constitution.md').is_file())
        self.assertTrue((project / 'harness/profiles/react.md').is_file())
        self.assertFalse((project / 'harness/profiles/java.md').exists())
        self.assertTrue((project / 'harness/templates/AGENTS.md').is_file())

        checked = subprocess.run(
            [sys.executable, '-B', str(self.out / 'scripts/check_small_change.py'), str(project)],
            capture_output=True, text=True,
        )
        self.assertEqual(checked.returncode, 1, checked.stdout + checked.stderr)
        self.assertIn('status.md 仍有未填写的占位', checked.stdout)
        self.assertNotIn('Traceback', checked.stdout + checked.stderr)

    def test_non_empty_output_requires_force_and_cleans_stale_managed_files(self):
        first = self.export()
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        stale = self.out / 'scripts/stale.py'
        stale.write_text('# stale\n', encoding='utf-8')

        blocked = self.export()
        self.assertEqual(blocked.returncode, 2, blocked.stdout + blocked.stderr)
        self.assertIn('--force', blocked.stderr)
        self.assertTrue(stale.is_file())

        forced = self.export(force=True)
        self.assertEqual(forced.returncode, 0, forced.stdout + forced.stderr)
        self.assertFalse(stale.exists())
        self.assertTrue((self.out / 'scripts/install.py').is_file())

    def test_invalid_lang_or_repo_root_is_rejected(self):
        bad_lang = self.export(lang='en')
        self.assertEqual(bad_lang.returncode, 2)
        self.assertFalse(self.out.exists())

        bad_root = self.export(output=ROOT, force=True)
        self.assertEqual(bad_root.returncode, 2)
        self.assertIn('根目录', bad_root.stderr)


if __name__ == '__main__':
    unittest.main()
