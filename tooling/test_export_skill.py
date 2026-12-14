"""验证标准 Agent Skill 导出脚本与导出产物的独立可运行性。"""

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
        self.out = self.base / 'piton-zh'

    def export(self, lang='zh', output=None, force=False, check=False):
        command = [sys.executable, '-B', str(TOOLING / 'export_skill.py'), '--lang', lang]
        if force:
            command.append('--force')
        if check:
            command.append('--check')
        command.append(str(output or self.out))
        return subprocess.run(command, capture_output=True, text=True)

    def test_install_and_export_skip_finder_metadata(self):
        source = self.base / 'source'
        for directory in ('locales', 'templates', 'zh'):
            shutil.copytree(ROOT / directory, source / directory)
        (source / 'tooling').mkdir()
        for script in TOOLING.glob('*.py'):
            shutil.copyfile(script, source / 'tooling' / script.name)
        shutil.copyfile(TOOLING / 'messages.en.json', source / 'tooling/messages.en.json')
        noise = ('templates/zh/feature/.DS_Store', 'zh/flow/.DS_Store', 'zh/profiles/.DS_Store')
        for relative in noise:
            (source / relative).write_bytes(b'Finder metadata')

        export = [sys.executable, '-B', str(source / 'tooling/export_skill.py'), '--lang', 'zh']
        result = subprocess.run([*export, str(self.out)], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        with self.subTest(entry='export'):
            self.assertEqual(list(self.out.rglob('.DS_Store')), [])
        checked = subprocess.run([*export, '--check', str(self.out)], capture_output=True, text=True)
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)

        for relative in ('assets/templates/zh/feature/.DS_Store', 'references/flow/.DS_Store',
                         'references/profiles/.DS_Store'):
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
        text = skill_md.read_text(encoding='utf-8')
        self.assertTrue(text.startswith('---\n'))
        self.assertIn('name: piton-zh\n', text)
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
        self.assertTrue((project / 'piton/constitution/constitution.md').is_file())
        self.assertTrue((project / 'piton/profiles/react.md').is_file())
        self.assertFalse((project / 'piton/profiles/java.md').exists())
        agents = (project / 'piton/templates/AGENTS.md').read_text(encoding='utf-8')
        commands = re.findall(r'"\$PITON_SCRIPTS/(check_\w+\.py)"', agents)
        self.assertEqual(set(commands), {p.name for p in (self.out / 'scripts').glob('check_*.py')})
        self.assertEqual(len(commands), 4)
        install_help = subprocess.run(
            [sys.executable, '-B', str(self.out / 'scripts/install.py'), '--help'],
            capture_output=True, text=True,
        )
        self.assertEqual(install_help.returncode, 0, install_help.stdout + install_help.stderr)
        self.assertIn('安装或安全升级 Piton', install_help.stdout)
        help_text = subprocess.run(
            [sys.executable, '-B', str(self.out / 'scripts/check_small_change.py'), '--help'],
            capture_output=True, text=True,
        )
        self.assertEqual(help_text.returncode, 0, help_text.stdout + help_text.stderr)
        self.assertIn('只读校验小改动档', help_text.stdout)
        manifest = json.loads((project / 'piton/.piton-manifest.json').read_text(encoding='utf-8'))
        self.assertEqual(manifest['kit_version'], (ROOT / 'VERSION').read_text(encoding='utf-8').strip())
        self.assertEqual(manifest['profiles'], ['react'])

        checked = subprocess.run(
            [sys.executable, '-B', str(self.out / 'scripts/check_small_change.py'), str(project)],
            capture_output=True, text=True,
        )
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
        self.assertIn('跳过｜F1 档位与理由（没有适用的记录）', checked.stdout)
        self.assertNotIn('Traceback', checked.stdout + checked.stderr)

        # Single-language exported Skill can also install without repeating --lang
        auto_proj = self.base / 'auto-lang-project'
        auto_proj.mkdir()
        auto_installed = subprocess.run(
            [sys.executable, '-B', str(self.out / 'scripts/install.py'), str(auto_proj)],
            capture_output=True, text=True,
        )
        self.assertEqual(auto_installed.returncode, 0, auto_installed.stdout + auto_installed.stderr)
        self.assertTrue((auto_proj / 'piton/locales/zh.json').is_file())

        # Cross-language checker call produces a clear error rather than raw FileNotFoundError
        en_skill = self.base / 'piton'
        en_exported = self.export(lang='en', output=en_skill)
        self.assertEqual(en_exported.returncode, 0, en_exported.stdout + en_exported.stderr)
        cross = subprocess.run(
            [sys.executable, '-B', str(en_skill / 'scripts/check_small_change.py'), str(project)],
            capture_output=True, text=True,
        )
        self.assertEqual(cross.returncode, 2, cross.stdout + cross.stderr)
        self.assertIn('zh', cross.stdout)
        self.assertNotIn('FileNotFoundError', cross.stdout + cross.stderr)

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
        self.assertIn('不存在', missing_dir.stdout)

        exported = self.export()
        self.assertEqual(exported.returncode, 0, exported.stdout + exported.stderr)

        in_sync = self.export(check=True)
        self.assertEqual(in_sync.returncode, 0, in_sync.stdout + in_sync.stderr)
        self.assertIn('完全一致', in_sync.stdout)

        # .DS_Store inside exported subdirectories must not trigger false drift
        ds_store = self.out / 'references/.DS_Store'
        ds_store.write_bytes(b'macOS metadata')
        still_sync = self.export(check=True)
        self.assertEqual(still_sync.returncode, 0, still_sync.stdout + still_sync.stderr)
        ds_store.unlink()

        # 模拟修改、删除与多余文件
        (self.out / 'SKILL.md').write_text('drifted\n', encoding='utf-8')
        (self.out / 'scripts/install.py').unlink()
        (self.out / 'scripts/extra.py').write_text('# extra\n', encoding='utf-8')

        drifted = self.export(check=True)
        self.assertEqual(drifted.returncode, 1)
        self.assertIn('不一致：SKILL.md', drifted.stdout)
        self.assertIn('缺少：scripts/install.py', drifted.stdout)
        self.assertIn('多余：scripts/extra.py', drifted.stdout)

        conflict = self.export(force=True, check=True)
        self.assertEqual(conflict.returncode, 2)

    def test_invalid_lang_or_repo_root_is_rejected(self):
        bad_lang = self.export(lang='invalid')
        self.assertEqual(bad_lang.returncode, 2)
        self.assertFalse(self.out.exists())

        bad_root = self.export(output=ROOT, force=True)
        self.assertEqual(bad_root.returncode, 2)
        self.assertIn('根目录', bad_root.stderr)

        wrong_name = self.base / 'piton'
        rejected = self.export(output=wrong_name)
        self.assertEqual(rejected.returncode, 2)
        self.assertIn('piton-zh', rejected.stderr)
        self.assertFalse(wrong_name.exists())

    def test_derived_entrypoints_keep_core_invariants(self):
        """派生入口哨兵校验：确保业务项目模板、Skill 入口与速查未丢失源规则关键不变量。"""
        agents_tpl = (ROOT / 'templates/zh/AGENTS.md').read_text(encoding='utf-8')
        skill_md = (ROOT / 'templates/skill/zh/SKILL.md').read_text(encoding='utf-8')
        checklist = (ROOT / 'templates/skill/zh/record-checklist.md').read_text(encoding='utf-8')
        discovery = (ROOT / 'zh/flow/discovery.md').read_text(encoding='utf-8')
        tiers = (ROOT / 'zh/flow/tiers.md').read_text(encoding='utf-8')
        gates = (ROOT / 'zh/flow/gates.md').read_text(encoding='utf-8')

        self.assertLessEqual(len(agents_tpl.splitlines()), 100, 'templates/zh/AGENTS.md 应保持约 100 行以内（D12/D16）')
        self.assertIn('**F22 ', discovery)
        self.assertIn('**F15 ', gates)
        for tier in ('小改动', '紧急修复', '新功能', '新项目'):
            self.assertIn(tier, tiers)
            self.assertIn(tier, agents_tpl)

        # 双产线共同必须守住的高频关键不变量
        shared_invariants = {
            'templates/zh/AGENTS.md': (
                agents_tpl,
                ('F22', 'packOptions.ignore', '复用', '调用方', '无具体触发反例不提问题', '未检查范围'),
            ),
            'templates/skill/zh/SKILL.md': (
                skill_md,
                ('F22', 'F17', 'F15/F16', 'packOptions.ignore', '复用阶梯', '关联调用方'),
            ),
            'templates/skill/zh/record-checklist.md': (
                checklist,
                ('能否不加', '复用项目已有', '不可削减底线', '不止看 diff', '假设负载', '无具体反例不提问题', '未检查范围'),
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
