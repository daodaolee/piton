#!/usr/bin/env python3
"""Tests for external engine support: thin-state repos, action.yml, and pyproject.toml."""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

try:
    import tomllib
except ImportError:  # pragma: no cover - Python < 3.11
    tomllib = None


ROOT = Path(__file__).resolve().parents[1]
PITON_CLI = ROOT / 'tooling' / 'piton.py'
ACTION_YML = ROOT / 'action.yml'
PYPROJECT = ROOT / 'pyproject.toml'


def run_cli(*args, cwd=None):
    return subprocess.run(
        [sys.executable, '-B', str(PITON_CLI), *map(str, args)],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


def init_git(root):
    for cmd in (
        ['git', 'init', '-q', '-b', 'main'],
        ['git', 'config', 'user.email', 'test@example.com'],
        ['git', 'config', 'user.name', 'Test'],
        ['git', 'add', '.'],
        ['git', 'commit', '-q', '-m', 'init'],
    ):
        subprocess.run(cmd, cwd=root, check=True)


def extract_action_run_script(text):
    match = re.search(r'(?ms)^      run: \|\n((?:        .*|\n)+)$', text)
    if not match:
        raise AssertionError('Could not extract run: block from action.yml')
    lines = match.group(1).splitlines()
    return '\n'.join(line[8:] if line.startswith('        ') else line for line in lines) + '\n'


def write_thin_repo(root, lang, *, manifest_key='language', with_manifest=True, with_task=False):
    piton = root / 'piton'
    (piton / 'tasks').mkdir(parents=True, exist_ok=True)
    (piton / 'constitution.md').write_text('# Constitution\n', encoding='utf-8')
    if with_manifest:
        manifest = {'kit_version': '0.6.0', manifest_key: lang, 'engine_mode': 'external'}
        (piton / '.piton-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
    if lang == 'zh':
        status = '# 任务总览\n\n| 任务编号 | 当前档位 | 当前状态 | 任务记录链接 |\n| --- | --- | --- | --- |\n'
        if with_task:
            status += '| 1 | 小改动 | 已交付 | [修正标签](tasks/1.md) |\n'
            (piton / 'tasks/1.md').write_text(
                '任务编号 = 1\n档位与理由 = 小改动。仅调整界面文案\n当前状态 = 已交付\n'
                '完成标准 = 文案显示正确\n做了什么 = 更新标签\n交付说明 = 已验证文案修正\n\n## 已验证\n- 改后：单测通过\n'
                '  命令 = python3 -B -m unittest\n  输出 = Ran 1 test. OK\n\n'
                '未验证 = 无\n已知问题 = 无\n例外登记 = 无\n待办 = 无\n',
                encoding='utf-8',
            )
    else:
        status = '# Task Status\n\n| Task ID | Current tier | Current status | Task record link |\n| --- | --- | --- | --- |\n'
        if with_task:
            status += '| 1 | Small change | Delivered | [Fix label](tasks/1.md) |\n'
            (piton / 'tasks/1.md').write_text(
                'Task ID = 1\nTier and rationale = Small change. Copy tweak only\nCurrent status = Delivered\n'
                'Completion criteria = Label renders cleanly\nWork completed = Updated label\n'
                'Delivery note = Verified label copy tweak\n\n## Verified\n'
                '- After: unit test passes\n  Command = python3 -B -m unittest\n  Output = Ran 1 test. OK\n\n'
                'Unverified = None\nKnown issues = None\nExceptions = None\nTo do = None\n',
                encoding='utf-8',
            )
    (piton / 'status.md').write_text(status, encoding='utf-8')


class ExternalEngineTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='piton-external-')
        self.addCleanup(self.tmp.cleanup)
        self.base = Path(self.tmp.name)

    def test_thin_state_check_zh_and_en_with_and_without_base(self):
        cases = (
            ('zh', 'language', '通过｜F4', '失败｜DIFF'),
            ('en', 'lang', 'PASS | F4', 'FAIL | DIFF'),
        )
        for lang, key, pass_marker, diff_fail_marker in cases:
            with self.subTest(lang=lang):
                proj = self.base / f'thin-{lang}'
                proj.mkdir()
                write_thin_repo(proj, lang, manifest_key=key, with_task=True)
                (proj / 'src').mkdir()
                (proj / 'src/app.py').write_text('x = 1\n', encoding='utf-8')
                init_git(proj)
                for forbidden in ('scripts', 'locales', 'flow', 'paradigms', 'templates'):
                    self.assertFalse((proj / 'piton' / forbidden).exists())

                plain = run_cli('check', proj, '--today', '2026-12-28')
                self.assertEqual(plain.returncode, 0, plain.stdout + plain.stderr)
                self.assertIn(pass_marker, plain.stdout)
                self.assertNotIn('缺少', plain.stdout)
                self.assertNotIn('missing', plain.stdout.lower())

                clean_base = run_cli('check', proj, '--base', 'main', '--today', '2026-12-28')
                self.assertEqual(clean_base.returncode, 0, clean_base.stdout + clean_base.stderr)

                (proj / 'src/app.py').write_text('x = 2\n', encoding='utf-8')
                blocked = run_cli('check', proj, '--base', 'main')
                self.assertEqual(blocked.returncode, 1, blocked.stdout + blocked.stderr)
                self.assertIn(diff_fail_marker, blocked.stdout)

    def test_thin_state_no_manifest_autodetect_and_lang_flag(self):
        proj = self.base / 'no-manifest-en'
        proj.mkdir()
        write_thin_repo(proj, 'en', with_manifest=False, with_task=True)
        auto = run_cli('check', proj)
        self.assertEqual(auto.returncode, 0, auto.stdout + auto.stderr)
        self.assertIn('PASS | F4', auto.stdout)
        self.assertNotRegex(auto.stdout, r'[\u4e00-\u9fff]')

        explicit = run_cli('check', proj, '--lang', 'en', '--today', '2026-12-28')
        self.assertEqual(explicit.returncode, 0, explicit.stdout + explicit.stderr)
        self.assertIn('PASS | F4', explicit.stdout)

    def test_thin_state_new_task_falls_back_to_builtin_templates(self):
        for lang, expected_field in (('zh', '任务编号 = 1'), ('en', 'Task ID = 1')):
            with self.subTest(lang=lang):
                proj = self.base / f'new-task-{lang}'
                proj.mkdir()
                write_thin_repo(proj, lang, manifest_key='language', with_task=False)
                delta_tpl = proj / 'piton/templates/delta-spec.md'
                delta_tpl.parent.mkdir(parents=True)
                delta_tpl.write_text('# Project Delta Spec Template\n', encoding='utf-8')

                created = run_cli('new-task', proj, '--tier', 'feature', '--title', 'Thin feature')
                self.assertEqual(created.returncode, 0, created.stdout + created.stderr)
                self.assertIn(expected_field, (proj / 'piton/tasks/1.md').read_text(encoding='utf-8'))
                self.assertTrue((proj / 'piton/tasks/1/specification.md').is_file())
                self.assertTrue((proj / 'piton/tasks/1/confirmations/feature.md').is_file())
                self.assertTrue(delta_tpl.is_file())

    def test_action_yml_structure_and_safe_bash_execution(self):
        text = ACTION_YML.read_text(encoding='utf-8')
        for token in ('using: composite', 'path:', 'base:', 'today:', 'lang:', 'fetch-depth: 0',
                      'PYTHONDONTWRITEBYTECODE=1', 'python3 -B', 'INPUT_PATH:', 'INPUT_BASE:',
                      'INPUT_TODAY:', 'INPUT_LANG:', 'PITON_ACTION_PATH:'):
            self.assertIn(token, text)
        run_script = extract_action_run_script(text)
        self.assertNotIn('${{', run_script)

        proj = self.base / 'action-thin'
        proj.mkdir()
        write_thin_repo(proj, 'en', manifest_key='language', with_task=True)
        init_git(proj)
        base_env = {**os.environ, 'PITON_ACTION_PATH': str(ROOT), 'PYTHONDONTWRITEBYTECODE': '1'}

        good = subprocess.run(
            ['bash', '-c', run_script],
            env={**base_env, 'INPUT_PATH': str(proj), 'INPUT_BASE': 'main',
                 'INPUT_TODAY': '2026-12-28', 'INPUT_LANG': 'en'},
            capture_output=True, text=True,
        )
        self.assertEqual(good.returncode, 0, good.stdout + good.stderr)
        self.assertIn('PASS | F4', good.stdout)

        marker = self.base / 'injected-marker'
        for field, payload in (
            ('INPUT_PATH', f'$(touch {marker})'),
            ('INPUT_BASE', f'main; touch {marker}'),
            ('INPUT_TODAY', f'2026-12-28`touch {marker}`'),
            ('INPUT_LANG', f'en; touch {marker}'),
        ):
            with self.subTest(field=field):
                env = {**base_env, 'INPUT_PATH': str(proj), 'INPUT_BASE': '',
                       'INPUT_TODAY': '', 'INPUT_LANG': '', field: payload}
                bad = subprocess.run(['bash', '-c', run_script], env=env, capture_output=True, text=True)
                self.assertNotEqual(bad.returncode, 0, bad.stdout + bad.stderr)
                self.assertFalse(marker.exists(), f'Command injection triggered via {field}')

    def test_pyproject_toml_syntax_and_zero_dependencies(self):
        self.assertTrue(PYPROJECT.is_file())
        version = (ROOT / 'VERSION').read_text(encoding='utf-8').strip()
        if tomllib is not None:
            data = tomllib.loads(PYPROJECT.read_text(encoding='utf-8'))
            self.assertEqual(data['project']['name'], 'piton')
            self.assertEqual(data['project']['version'], version)
            self.assertEqual(data['project']['dependencies'], [])
            self.assertEqual(data['project']['scripts']['piton'], 'piton_kit.tooling.piton:main')
            force_include = data['tool']['hatch']['build']['targets']['wheel']['force-include']
            for src in force_include:
                self.assertTrue((ROOT / src).exists(), f'Missing wheel source: {src}')

    def test_install_external_mode_and_upgrade_preservation(self):
        proj = self.base / 'ext-install'
        proj.mkdir()
        res = run_cli('install', '--external', '--lang', 'en', proj)
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        piton = proj / 'piton'
        self.assertTrue((piton / 'status.md').is_file())
        self.assertTrue((piton / 'constitution.md').is_file())
        self.assertTrue((piton / 'README.md').is_file())
        self.assertTrue((piton / 'tasks').is_dir())
        for absent in ('flow', 'paradigms', 'locales', 'templates', 'profiles'):
            self.assertFalse((piton / absent).exists())

        manifest_path = piton / '.piton-manifest.json'
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        self.assertEqual(manifest['engine_mode'], 'external')
        self.assertEqual(manifest['lang'], 'en')
        self.assertNotIn('managed_files', manifest)

        manifest['diff_gate'] = {'code_globs': ['src/**']}
        manifest_path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')
        upgraded = run_cli('install', '--upgrade', proj)
        self.assertEqual(upgraded.returncode, 0, upgraded.stdout + upgraded.stderr)
        after = json.loads(manifest_path.read_text(encoding='utf-8'))
        self.assertEqual(after['engine_mode'], 'external')
        self.assertEqual(after['diff_gate'], {'code_globs': ['src/**']})
        self.assertFalse((piton / 'flow').exists())

        checked = run_cli('check', proj)
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)

    def test_switch_external_to_vendored_clears_engine_mode(self):
        proj = self.base / 'ext-to-vendored'
        proj.mkdir()
        self.assertEqual(run_cli('install', '--external', '--lang', 'en', proj).returncode, 0)
        switched = run_cli('install', '--lang', 'en', '--profiles', 'python', proj)
        self.assertEqual(switched.returncode, 0, switched.stdout + switched.stderr)
        self.assertIn('cleared engine_mode', switched.stdout)

        manifest_path = proj / 'piton/.piton-manifest.json'
        mid = json.loads(manifest_path.read_text(encoding='utf-8'))
        self.assertNotIn('engine_mode', mid)
        self.assertEqual(mid['profiles'], ['python'])
        self.assertIn('profiles/python.md', mid['managed_files'])

        upgraded = run_cli('install', '--upgrade', proj)
        self.assertEqual(upgraded.returncode, 0, upgraded.stdout + upgraded.stderr)
        after = json.loads(manifest_path.read_text(encoding='utf-8'))
        self.assertNotIn('engine_mode', after)
        self.assertEqual(after['profiles'], ['python'])
        self.assertIn('profiles/python.md', after['managed_files'])

    def test_invalid_manifest_lang_fails_cleanly_in_check_and_install(self):
        proj = self.base / 'bad-manifest-lang'
        proj.mkdir()
        write_thin_repo(proj, 'en', manifest_key='language', with_task=False)
        manifest_path = proj / 'piton/.piton-manifest.json'
        manifest_path.write_text(json.dumps({'kit_version': '0.6.0', 'language': 'fr'}) + '\n', encoding='utf-8')

        checked = run_cli('check', proj)
        self.assertEqual(checked.returncode, 2, checked.stdout + checked.stderr)
        self.assertIn("'fr'", checked.stdout)

        installed = run_cli('install', '--upgrade', proj)
        self.assertEqual(installed.returncode, 2, installed.stdout + installed.stderr)
        self.assertIn("'fr'", installed.stderr)


if __name__ == '__main__':
    unittest.main()
