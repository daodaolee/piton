"""通过命令行验证模板、规则和按需能力条目安装。"""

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

    def install(self, lang='zh', project=None, profiles=None):
        command = [sys.executable, '-B', str(TOOLING / 'install.py'), '--lang', lang]
        if profiles is not None:
            command.extend(['--profiles', profiles])
        command.append(str(project or self.project))
        return subprocess.run(command, capture_output=True, text=True)

    def core_sources(self):
        templates = ROOT / 'templates/zh'
        sources = {
            'status.md': templates / 'status.md',
            'locales/zh.json': ROOT / 'locales/zh.json',
        }
        template_files = (
            'AGENTS.md',
            'small-change/task-record.md', 'small-change/exception-entry.md',
            'feature/task-record.md', 'feature/specification.md', 'feature/scenarios.md',
            'feature/confirmation.md', 'feature/review-request.md', 'feature/review-outcome.md',
            'feature/delivery.md',
            'hotfix/task-record.md', 'hotfix/recovery-report.md',
            'project/project.md', 'project/overview.md', 'project/prd.md',
            'project/decision-record.md', 'project/task-record.md', 'project/confirmation.md',
            'project/traceability.md',
        )
        sources.update({f'templates/{name}': templates / name for name in template_files})
        rule_root = ROOT / 'zh'
        for directory in ('constitution', 'flow', 'paradigms'):
            rules = [path for path in (rule_root / directory).rglob('*') if path.is_file()]
            self.assertTrue(rules, directory)
            sources.update({str(path.relative_to(rule_root)): path for path in rules})
        return sources

    def test_default_install_excludes_profiles_and_installs_core_files(self):
        result = self.install()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        sources = self.core_sources()
        self.assertEqual(
            {str(path.relative_to(self.harness)) for path in self.harness.rglob('*') if path.is_file()},
            set(sources),
        )
        for target, source in sources.items():
            with self.subTest(target=target):
                self.assertEqual((self.harness / target).read_bytes(), source.read_bytes())
        self.assertFalse((self.harness / 'profiles').exists())
        self.assertTrue((self.harness / 'tasks').is_dir())
        self.assertIn('已创建 harness/tasks/', result.stdout)
        self.assertIn('未安装能力条目', result.stdout)
        for filename in ('specification-increment.md', 'recovery-report-and-incident-tracking.md',
                         'project-intent-and-boundaries.md'):
            self.assertIn(f'harness/paradigms/{filename}#最小示例', result.stdout)
        self.assertIn('将 harness/templates/AGENTS.md 复制到项目根目录', result.stdout)
        self.assertNotIn(str(ROOT), result.stdout)
        self.assertFalse((self.project / 'AGENTS.md').exists())

    def test_selected_profiles_can_be_installed_and_added_idempotently(self):
        first = self.install()
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.assertFalse((self.harness / 'profiles').exists())

        second = self.install(profiles='react, nodejs, react')
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        expected = self.core_sources()
        expected['profiles/react.md'] = ROOT / 'zh/profiles/react.md'
        expected['profiles/nodejs.md'] = ROOT / 'zh/profiles/nodejs.md'
        self.assertEqual(
            {str(path.relative_to(self.harness)) for path in self.harness.rglob('*') if path.is_file()},
            set(expected),
        )
        self.assertFalse((self.harness / 'profiles/README.md').exists())
        self.assertIn('已安装 harness/profiles/react.md', second.stdout)
        self.assertIn('已安装 harness/profiles/nodejs.md', second.stdout)
        self.assertIn('跳过（已存在） harness/status.md', second.stdout)
        self.assertNotIn('未安装能力条目', second.stdout)
        self.assertNotIn(str(ROOT), second.stdout)

    def test_all_profiles_installs_index_and_every_profile(self):
        result = self.install(profiles='all')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        expected = self.core_sources()
        rule_root = ROOT / 'zh'
        profiles = [path for path in (rule_root / 'profiles').rglob('*') if path.is_file()]
        self.assertTrue(profiles)
        expected.update({str(path.relative_to(rule_root)): path for path in profiles})
        self.assertEqual(
            {str(path.relative_to(self.harness)) for path in self.harness.rglob('*') if path.is_file()},
            set(expected),
        )
        self.assertTrue((self.harness / 'profiles/README.md').is_file())
        self.assertNotIn('未安装能力条目', result.stdout)

    def test_invalid_profiles_argument_fails_without_creating_files(self):
        for spec, expected_message in (
            ('unknown-stack', '未知能力条目：unknown-stack'),
            ('react,', '包含空项'),
            ('all,react', '不能与具体能力名混用'),
            ('none,react', '不能与具体能力名混用'),
            ('   ', '不能为空'),
        ):
            with self.subTest(spec=spec):
                result = self.install(profiles=spec)
                self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
                self.assertIn(expected_message, result.stderr)
                self.assertFalse(self.harness.exists())

    def test_existing_files_are_preserved_and_listed(self):
        existing = {
            'status.md': b'existing status\n',
            'locales/zh.json': b'{}\n',
            'templates/feature/specification.md': b'existing specification\n',
            'profiles/README.md': b'existing profiles\n',
        }
        for name, data in existing.items():
            target = self.harness / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        (self.harness / 'tasks').mkdir()

        result = self.install(profiles='all')

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for name, data in existing.items():
            with self.subTest(name=name):
                self.assertEqual((self.harness / name).read_bytes(), data)
                self.assertIn(f'跳过（已存在） harness/{name}', result.stdout)
        self.assertIn('跳过（已存在） harness/tasks/', result.stdout)
        self.assertTrue((self.harness / 'templates/small-change/task-record.md').is_file())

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
