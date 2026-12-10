"""通过命令行验证模板、规则和按需能力条目安装及安全升级。"""

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLING = ROOT / 'tooling'
MANIFEST = '.piton-manifest.json'


class InstallTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory(prefix='e4-install-')
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name) / 'project with spaces'
        self.project.mkdir()
        self.workspace = self.project / 'piton'

    def install(self, lang='zh', project=None, profiles=None, upgrade=False, force_upgrade=False):
        command = [sys.executable, '-B', str(TOOLING / 'install.py'), '--lang', lang]
        if profiles is not None:
            command.extend(['--profiles', profiles])
        if upgrade:
            command.append('--upgrade')
        if force_upgrade:
            command.append('--force-upgrade')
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
            rules = [path for path in (rule_root / directory).rglob('*') if path.is_file() and path.name != '.DS_Store']
            self.assertTrue(rules, directory)
            sources.update({str(path.relative_to(rule_root)): path for path in rules})
        return sources

    def test_default_install_excludes_profiles_and_installs_core_files(self):
        result = self.install()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        sources = self.core_sources()
        self.assertEqual(
            {str(path.relative_to(self.workspace)) for path in self.workspace.rglob('*') if path.is_file()},
            set(sources) | {MANIFEST},
        )
        manifest = json.loads((self.workspace / MANIFEST).read_text(encoding='utf-8'))
        self.assertEqual(manifest['kit_version'], (ROOT / 'VERSION').read_text(encoding='utf-8').strip())
        self.assertEqual(manifest['lang'], 'zh')
        self.assertEqual(manifest['profiles'], [])
        self.assertNotIn('status.md', manifest['managed_files'])
        for target, source in sources.items():
            with self.subTest(target=target):
                self.assertEqual((self.workspace / target).read_bytes(), source.read_bytes())
        self.assertFalse((self.workspace / 'profiles').exists())
        self.assertTrue((self.workspace / 'tasks').is_dir())
        self.assertIn('已创建 piton/tasks/', result.stdout)
        self.assertIn('未安装能力条目', result.stdout)
        for filename in ('specification-increment.md', 'recovery-report-and-incident-tracking.md',
                         'project-intent-and-boundaries.md'):
            self.assertIn(f'piton/paradigms/{filename}#最小示例', result.stdout)
        self.assertIn('将 piton/templates/AGENTS.md 复制到项目根目录', result.stdout)
        self.assertNotIn(str(ROOT), result.stdout)
        self.assertFalse((self.project / 'AGENTS.md').exists())

    def test_selected_profiles_can_be_installed_and_added_idempotently(self):
        first = self.install()
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        self.assertFalse((self.workspace / 'profiles').exists())

        second = self.install(profiles='react, nodejs, react')
        self.assertEqual(second.returncode, 0, second.stdout + second.stderr)
        expected = self.core_sources()
        expected['profiles/react.md'] = ROOT / 'zh/profiles/react.md'
        expected['profiles/nodejs.md'] = ROOT / 'zh/profiles/nodejs.md'
        self.assertEqual(
            {str(path.relative_to(self.workspace)) for path in self.workspace.rglob('*') if path.is_file()},
            set(expected) | {MANIFEST},
        )
        self.assertFalse((self.workspace / 'profiles/README.md').exists())
        self.assertIn('已安装 piton/profiles/react.md', second.stdout)
        self.assertIn('已安装 piton/profiles/nodejs.md', second.stdout)
        self.assertIn('跳过（已存在） piton/status.md', second.stdout)
        self.assertNotIn('未安装能力条目', second.stdout)
        self.assertNotIn(str(ROOT), second.stdout)

    def test_all_profiles_installs_index_and_every_profile(self):
        result = self.install(profiles='all')
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        expected = self.core_sources()
        rule_root = ROOT / 'zh'
        profiles = [path for path in (rule_root / 'profiles').rglob('*') if path.is_file() and path.name != '.DS_Store']
        self.assertTrue(profiles)
        expected.update({str(path.relative_to(rule_root)): path for path in profiles})
        self.assertEqual(
            {str(path.relative_to(self.workspace)) for path in self.workspace.rglob('*') if path.is_file()},
            set(expected) | {MANIFEST},
        )
        self.assertTrue((self.workspace / 'profiles/README.md').is_file())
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
                self.assertFalse(self.workspace.exists())

    def test_existing_files_are_preserved_and_listed(self):
        existing = {
            'status.md': b'existing status\n',
            'locales/zh.json': b'{}\n',
            'templates/feature/specification.md': b'existing specification\n',
            'profiles/README.md': b'existing profiles\n',
        }
        for name, data in existing.items():
            target = self.workspace / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        (self.workspace / 'tasks').mkdir()

        result = self.install(profiles='all')

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        for name, data in existing.items():
            with self.subTest(name=name):
                self.assertEqual((self.workspace / name).read_bytes(), data)
                self.assertIn(f'跳过（已存在） piton/{name}', result.stdout)
        self.assertIn('跳过（已存在） piton/tasks/', result.stdout)
        self.assertTrue((self.workspace / 'templates/small-change/task-record.md').is_file())

    def test_existing_file_in_read_only_directory_is_skipped(self):
        locale = self.workspace / 'locales' / 'zh.json'
        locale.parent.mkdir(parents=True)
        locale.write_bytes(b'{}\n')
        self.addCleanup(locale.parent.chmod, 0o755)
        locale.parent.chmod(0o555)

        result = self.install()

        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn('跳过（已存在） piton/locales/zh.json', result.stdout)
        self.assertEqual(locale.read_bytes(), b'{}\n')

    def test_unknown_language_does_not_create_files(self):
        result = self.install(lang='invalid')
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn('--lang', result.stderr)
        self.assertIn('invalid', result.stderr)
        self.assertFalse(self.workspace.exists())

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

    def test_upgrade_updates_unmodified_managed_files_and_preserves_user_data_and_edits(self):
        first = self.install(profiles='react')
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)

        # 模拟项目业务数据（status.md）与用户手工修改的托管文件（templates/AGENTS.md）
        status_path = self.workspace / 'status.md'
        status_path.write_text('# custom status\n', encoding='utf-8')
        custom_agents = self.workspace / 'templates/AGENTS.md'
        custom_agents.write_text('# locally edited AGENTS\n', encoding='utf-8')

        # 模拟一个旧版本且用户未手工修改过的只读规则文件（与 manifest 哈希一致但落后于当前套件）
        rule_path = self.workspace / 'flow/tiers.md'
        old_rule = b'# old version of tiers\n'
        rule_path.write_bytes(old_rule)
        manifest_path = self.workspace / MANIFEST
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        manifest['managed_files']['flow/tiers.md'] = hashlib.sha256(old_rule).hexdigest()
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')

        # 不传 --profiles：应自动沿用已装 react，升级未改过的 flow/tiers.md，跳过本地已改的 AGENTS.md，且绝不动 status.md
        upgraded = self.install(upgrade=True)
        self.assertEqual(upgraded.returncode, 0, upgraded.stdout + upgraded.stderr)
        self.assertEqual(rule_path.read_bytes(), (ROOT / 'zh/flow/tiers.md').read_bytes())
        self.assertEqual(status_path.read_text(encoding='utf-8'), '# custom status\n')
        self.assertEqual(custom_agents.read_text(encoding='utf-8'), '# locally edited AGENTS\n')
        self.assertIn('已升级 piton/flow/tiers.md', upgraded.stdout)
        self.assertIn('跳过（本地已修改，保留原文件） piton/templates/AGENTS.md', upgraded.stdout)
        self.assertIn('已是最新 piton/profiles/react.md', upgraded.stdout)

        # 显式 --force-upgrade 才覆盖用户修改过的只读文件，且仍绝不覆盖 status.md
        forced = self.install(upgrade=True, force_upgrade=True)
        self.assertEqual(forced.returncode, 0, forced.stdout + forced.stderr)
        self.assertEqual(custom_agents.read_bytes(), (ROOT / 'templates/zh/AGENTS.md').read_bytes())
        self.assertEqual(status_path.read_text(encoding='utf-8'), '# custom status\n')
        self.assertIn('已强制升级 piton/templates/AGENTS.md', forced.stdout)

    def test_upgrade_without_manifest_protects_diverged_files_and_rejects_lone_force(self):
        lone = self.install(force_upgrade=True)
        self.assertEqual(lone.returncode, 2)
        self.assertIn('--upgrade', lone.stderr)

        first = self.install(profiles='nodejs')
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        (self.workspace / MANIFEST).unlink()
        (self.workspace / 'profiles/nodejs.md').write_text('# custom nodejs\n', encoding='utf-8')

        upgraded = self.install(upgrade=True)
        self.assertEqual(upgraded.returncode, 0, upgraded.stdout + upgraded.stderr)
        self.assertEqual((self.workspace / 'profiles/nodejs.md').read_text(encoding='utf-8'), '# custom nodejs\n')
        self.assertIn('跳过（本地已修改，保留原文件） piton/profiles/nodejs.md', upgraded.stdout)
        self.assertTrue((self.workspace / MANIFEST).is_file())


if __name__ == '__main__':
    unittest.main()
