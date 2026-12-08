"""通过命令行验证小改动模板安装。"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLING = ROOT / 'tooling'


class InstallTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='e4-install-')
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name) / 'project with spaces'
        self.project.mkdir()
        self.harness = self.project / 'harness'

    def install(self, lang='zh', project=None):
        return subprocess.run(
            [sys.executable, '-B', str(TOOLING / 'install.py'), '--lang', lang, str(project or self.project)],
            capture_output=True, text=True,
        )

    def test_new_project_has_only_small_change_files_and_locale(self):
        result = self.install()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        sources = {
            'status.md': ROOT / 'templates/small-change/status.md',
            'templates/task-record.md': ROOT / 'templates/small-change/task-record.md',
            'templates/exception-entry.md': ROOT / 'templates/small-change/exception-entry.md',
            'locales/zh.json': ROOT / 'locales/zh.json',
        }
        self.assertEqual(
            {str(path.relative_to(self.harness)) for path in self.harness.rglob('*') if path.is_file()},
            set(sources),
        )
        for target, source in sources.items():
            with self.subTest(target=target):
                self.assertEqual((self.harness / target).read_bytes(), source.read_bytes())
        self.assertTrue((self.harness / 'tasks').is_dir())
        for filename in ('specification-increment.md', 'recovery-report-and-incident-tracking.md',
                         'project-intent-and-boundaries.md'):
            self.assertIn(f'{filename}#最小示例', result.stdout)

    def test_existing_files_are_preserved_and_listed(self):
        status = self.harness / 'status.md'
        locale = self.harness / 'locales' / 'zh.json'
        locale.parent.mkdir(parents=True)
        status.write_bytes(b'existing status\n')
        locale.write_bytes(b'{}\n')

        result = self.install()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertEqual(status.read_bytes(), b'existing status\n')
        self.assertEqual(locale.read_bytes(), b'{}\n')
        skipped = [line for line in result.stdout.splitlines() if line.startswith('跳过')]
        for name in ('harness/status.md', 'harness/locales/zh.json'):
            self.assertTrue(any(line.endswith(name) for line in skipped), result.stdout)
        self.assertTrue((self.harness / 'templates' / 'task-record.md').is_file())

    def test_existing_file_in_read_only_directory_is_skipped(self):
        locale = self.harness / 'locales' / 'zh.json'
        locale.parent.mkdir(parents=True)
        locale.write_bytes(b'{}\n')
        self.addCleanup(locale.parent.chmod, 0o755)
        locale.parent.chmod(0o555)

        result = self.install()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('跳过（已存在） harness/locales/zh.json', result.stdout)
        self.assertEqual(locale.read_bytes(), b'{}\n')

    def test_unknown_language_does_not_create_files(self):
        result = self.install(lang='invalid')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('--lang', result.stderr)
        self.assertIn('invalid', result.stderr)
        self.assertFalse(self.harness.exists())

    def test_missing_project_is_reported_and_not_created(self):
        project = self.project / 'missing'
        result = self.install(project=project)
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('项目目录不存在', result.stderr)
        self.assertFalse(project.exists())

    def test_small_change_checker_can_read_the_installed_project(self):
        installed = self.install()
        self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
        checked = subprocess.run(
            [sys.executable, '-B', str(TOOLING / 'check_small_change.py'), str(self.project)],
            capture_output=True, text=True,
        )
        self.assertEqual(checked.returncode, 1, checked.stdout + checked.stderr)
        self.assertIn('status.md 仍有未填写的占位', checked.stdout)
        self.assertNotIn('Traceback', checked.stdout + checked.stderr)


if __name__ == '__main__':
    unittest.main()
