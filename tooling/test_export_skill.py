"""验证统一双语标准 Agent Skill 导出脚本与导出产物的独立可运行性。"""

import json
import re
import shutil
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
        self.out = self.base / 'piton'

    def export(self, output=None, force=False, check=False):
        command = [sys.executable, '-B', str(TOOLING / 'export_skill.py')]
        if force:
            command.append('--force')
        if check:
            command.append('--check')
        command.append(str(output or self.out))
        return subprocess.run(command, capture_output=True, text=True)

    def test_install_and_export_skip_finder_metadata(self):
        source = self.base / 'source'
        for directory in ('locales', 'templates', 'en', 'zh'):
            shutil.copytree(ROOT / directory, source / directory)
        (source / 'tooling').mkdir()
        for script in TOOLING.glob('*.py'):
            shutil.copyfile(script, source / 'tooling' / script.name)
        for extra in ('messages.en.json', 'coverage.md'):
            shutil.copyfile(TOOLING / extra, source / 'tooling' / extra)
        noise = ('templates/zh/feature/.DS_Store', 'zh/flow/.DS_Store', 'en/profiles/.DS_Store')
        for relative in noise:
            (source / relative).write_bytes(b'Finder metadata')

        export = [sys.executable, '-B', str(source / 'tooling/export_skill.py')]
        result = subprocess.run([*export, str(self.out)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        with self.subTest(entry='export'):
            self.assertEqual(list(self.out.rglob('.DS_Store')), [])
        checked = subprocess.run([*export, '--check', str(self.out)], capture_output=True, text=True)
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)

        for relative in ('assets/templates/zh/feature/.DS_Store', 'references/zh/flow/.DS_Store',
                         'references/en/profiles/.DS_Store'):
            (self.out / relative).write_bytes(b'Finder metadata')
        for script in (source / 'tooling/install.py', self.out / 'scripts/install.py'):
            with self.subTest(entry=script.parent.name):
                project = self.base / script.parent.name
                project.mkdir()
                command = [sys.executable, '-B', str(script), '--lang', 'zh']
                for args in (['--profiles', 'all'], ['--upgrade']):
                    result = subprocess.run([*command, *args, str(project)], capture_output=True, text=True)
                    self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
                    workspace = project / 'piton'
                    self.assertTrue((workspace / 'profiles/README.md').is_file())
                    self.assertEqual(list(workspace.rglob('.DS_Store')), [])
                    manifest = (workspace / '.piton-manifest.json').read_text(encoding='utf-8')
                    self.assertNotIn('.DS_Store', manifest)

    def test_export_produces_valid_portable_agentskill_package(self):
        result = self.export()
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

        skill_md = self.out / 'SKILL.md'
        self.assertTrue(skill_md.is_file())
        self.assertTrue((self.out / 'references/coverage.md').is_file())
        self.assertTrue((self.out / 'scripts/piton.py').is_file())
        text = skill_md.read_text(encoding='utf-8')
        self.assertTrue(text.startswith('---\n'))
        self.assertIn('name: piton\n', text)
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

    def test_exported_bilingual_skill_works_standalone_for_zh_and_en(self):
        exported = self.export()
        self.assertEqual(exported.returncode, 0, exported.stdout + exported.stderr)

        # Bilingual package defaults CLI --help to English (no CJK characters)
        install_help = subprocess.run(
            [sys.executable, '-B', str(self.out / 'scripts/install.py'), '--help'],
            capture_output=True, text=True,
        )
        self.assertEqual(install_help.returncode, 0, install_help.stdout + install_help.stderr)
        self.assertIn('Install or upgrade Piton', install_help.stdout)
        self.assertNotRegex(install_help.stdout, r'[\u4e00-\u9fff]')

        # Install Chinese project from unified Skill and verify standalone scripts + piton.py
        zh_project = self.base / 'sample-zh'
        zh_project.mkdir()
        install_zh = subprocess.run(
            [sys.executable, '-B', str(self.out / 'scripts/install.py'), '--lang', 'zh',
             '--profiles', 'react', str(zh_project)],
            capture_output=True, text=True,
        )
        self.assertEqual(install_zh.returncode, 0, install_zh.stdout + install_zh.stderr)
        self.assertTrue((zh_project / 'piton/constitution/constitution.md').is_file())
        self.assertTrue((zh_project / 'piton/profiles/react.md').is_file())
        self.assertFalse((zh_project / 'piton/profiles/java.md').exists())
        agents = (zh_project / 'piton/templates/AGENTS.md').read_text(encoding='utf-8')
        commands = re.findall(r'"\$PITON_SCRIPTS/(check_\w+\.py)"', agents)
        self.assertEqual(set(commands), {p.name for p in (self.out / 'scripts').glob('check_*.py')})
        self.assertEqual(len(commands), 4)
        manifest = json.loads((zh_project / 'piton/.piton-manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['kit_version'], (ROOT / 'VERSION').read_text(encoding='utf-8').strip())
        self.assertEqual(manifest['profiles'], ['react'])

        checked_zh = subprocess.run(
            [sys.executable, '-B', str(self.out / 'scripts/piton.py'), 'check', str(zh_project)],
            capture_output=True, text=True,
        )
        self.assertEqual(checked_zh.returncode, 0, checked_zh.stdout + checked_zh.stderr)
        self.assertIn('跳过｜F1 档位与理由（没有适用的记录）', checked_zh.stdout)
        self.assertIn('缺席｜C6', checked_zh.stdout)

        # Install English project from the exact same unified Skill
        en_project = self.base / 'sample-en'
        en_project.mkdir()
        install_en = subprocess.run(
            [sys.executable, '-B', str(self.out / 'scripts/piton.py'), 'install', '--lang', 'en', str(en_project)],
            capture_output=True, text=True,
        )
        self.assertEqual(install_en.returncode, 0, install_en.stdout + install_en.stderr)
        checked_en = subprocess.run(
            [sys.executable, '-B', str(self.out / 'scripts/piton.py'), 'check', str(en_project)],
            capture_output=True, text=True,
        )
        self.assertEqual(checked_en.returncode, 0, checked_en.stdout + checked_en.stderr)
        self.assertIn('SKIP | F1', checked_en.stdout)
        self.assertIn('UNAVAILABLE | C6', checked_en.stdout)
        self.assertNotRegex(checked_en.stdout, r'[\u4e00-\u9fff]')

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

    def test_check_mode_detects_in_sync_and_drift(self):
        missing_dir = self.export(check=True)
        self.assertEqual(missing_dir.returncode, 1)
        self.assertIn('does not exist', missing_dir.stdout)

        exported = self.export()
        self.assertEqual(exported.returncode, 0, exported.stdout + exported.stderr)

        in_sync = self.export(check=True)
        self.assertEqual(in_sync.returncode, 0, in_sync.stdout + in_sync.stderr)
        self.assertIn('matches the source', in_sync.stdout)

        # .DS_Store inside exported subdirectories must not trigger false drift
        ds_store = self.out / 'references/.DS_Store'
        ds_store.write_bytes(b'macOS metadata')
        still_sync = self.export(check=True)
        self.assertEqual(still_sync.returncode, 0, still_sync.stdout + still_sync.stderr)
        ds_store.unlink()

        (self.out / 'SKILL.md').write_text('drifted\n', encoding='utf-8')
        (self.out / 'scripts/install.py').unlink()
        (self.out / 'scripts/extra.py').write_text('# extra\n', encoding='utf-8')

        drifted = self.export(check=True)
        self.assertEqual(drifted.returncode, 1)
        self.assertIn('Changed: SKILL.md', drifted.stdout)
        self.assertIn('Missing: scripts/install.py', drifted.stdout)
        self.assertIn('Extra: scripts/extra.py', drifted.stdout)

        conflict = self.export(force=True, check=True)
        self.assertEqual(conflict.returncode, 2)

    def test_invalid_output_or_repo_root_is_rejected(self):
        bad_root = self.export(output=ROOT, force=True)
        self.assertEqual(bad_root.returncode, 2)
        self.assertIn('repository root', bad_root.stderr)

        wrong_name = self.base / 'piton-zh'
        rejected = self.export(output=wrong_name)
        self.assertEqual(rejected.returncode, 2)
        self.assertIn('piton', rejected.stderr)
        self.assertFalse(wrong_name.exists())

    def test_derived_entrypoints_keep_core_invariants(self):
        """派生入口哨兵校验：确保业务项目模板、统一 Skill 入口与速查未丢失源规则关键不变量。"""
        agents_tpl = (ROOT / 'templates/zh/AGENTS.md').read_text(encoding='utf-8')
        en_agents_tpl = (ROOT / 'templates/en/AGENTS.md').read_text(encoding='utf-8')
        zh_review_tpl = (ROOT / 'templates/zh/feature/review-outcome.md').read_text(encoding='utf-8')
        en_review_tpl = (ROOT / 'templates/en/feature/review-outcome.md').read_text(encoding='utf-8')
        zh_recovery_tpl = (ROOT / 'templates/zh/hotfix/recovery-report.md').read_text(encoding='utf-8')
        en_recovery_tpl = (ROOT / 'templates/en/hotfix/recovery-report.md').read_text(encoding='utf-8')
        skill_md = (ROOT / 'templates/skill/SKILL.md').read_text(encoding='utf-8')
        checklist = (ROOT / 'templates/skill/record-checklist.md').read_text(encoding='utf-8')
        discovery = (ROOT / 'zh/flow/discovery.md').read_text(encoding='utf-8')
        tiers = (ROOT / 'zh/flow/tiers.md').read_text(encoding='utf-8')
        gates = (ROOT / 'zh/flow/gates.md').read_text(encoding='utf-8')

        self.assertLessEqual(len(agents_tpl.splitlines()), 100, 'templates/zh/AGENTS.md 应保持约 100 行以内（D12/D16）')
        self.assertLessEqual(len(en_agents_tpl.splitlines()), 100, 'templates/en/AGENTS.md should stay within ~100 lines')
        self.assertIn('**F22 ', discovery)
        self.assertIn('**F15 ', gates)
        for tier in ('小改动', '紧急修复', '新功能', '新项目'):
            self.assertIn(tier, tiers)
            self.assertIn(tier, agents_tpl)

        shared_invariants = {
            'templates/zh/AGENTS.md': (
                agents_tpl,
                ('F22', 'packOptions.ignore', '复用', '调用方', '旧错误样板', '复发转硬规则', '无具体触发反例不提问题', '未检查范围'),
            ),
            'templates/en/AGENTS.md': (
                en_agents_tpl,
                ('F22', 'stale bad patterns', 'static rule, lint check, unit test, or validation script', 'concrete counterexamples', 'unexamined scope'),
            ),
            'templates/zh/feature/review-outcome.md': (
                zh_review_tpl,
                ('旧错误样板', '第 2 次及以上'),
            ),
            'templates/en/feature/review-outcome.md': (
                en_review_tpl,
                ('stale bad patterns', 'second time or more'),
            ),
            'templates/zh/hotfix/recovery-report.md': (
                zh_recovery_tpl,
                ('旧错误样板', '第 2 次及以上'),
            ),
            'templates/en/hotfix/recovery-report.md': (
                en_recovery_tpl,
                ('stale bad patterns', 'second time or more'),
            ),
            'templates/skill/SKILL.md': (
                skill_md,
                ('Use when', 'Do not use', 'F22', 'F17', 'F15/F16', 'review-bundle', 'piton.py', 'coverage.md'),
            ),
            'templates/skill/record-checklist.md': (
                checklist,
                ('Omit unnecessary additions', 'Reuse project code', 'Non-negotiable floor', 'Look beyond the diff', 'expected load', 'Stale bad-pattern cleanup', 'Encode recurring fixes as hard checks', 'Concrete counterexamples', 'Unexamined scope'),
            ),
        }
        for label, (text, phrases) in shared_invariants.items():
            for phrase in phrases:
                with self.subTest(file=label, invariant=phrase):
                    self.assertIn(phrase, text, f'{label} 缺失核心不变量：{phrase}')

        version_match = re.search(r'^\s*version:\s*"(\d+\.\d+\.\d+)"\s*$', skill_md, re.M)
        self.assertIsNotNone(version_match, 'SKILL.md metadata.version 必须为合法 X.Y.Z 版本号')
        root_version = (ROOT / 'VERSION').read_text(encoding='utf-8').strip()
        self.assertEqual(version_match.group(1), root_version, 'SKILL.md 版本号必须与根目录 VERSION 一致')


if __name__ == '__main__':
    unittest.main()
