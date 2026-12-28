#!/usr/bin/env python3
"""Unit tests for the anti-silent-skip --base diff gate (tooling/diff_gate.py)."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
TOOLING = ROOT / 'tooling'


def git(cwd, *args):
    return subprocess.run(
        ['git', *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    )


def run_py(script, *args):
    return subprocess.run(
        [sys.executable, '-B', str(TOOLING / script), *map(str, args)],
        capture_output=True,
        text=True,
    )


class DiffGateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='piton-diff-gate-')
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / 'sample-repo'
        self.repo.mkdir()
        git(self.repo, 'init', '-q', '-b', 'main')
        git(self.repo, 'config', 'user.email', 'dev@example.com')
        git(self.repo, 'config', 'user.name', 'Dev')

        installed = run_py('install.py', '--lang', 'en', self.repo)
        self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
        (self.repo / 'src').mkdir()
        (self.repo / 'src/app.py').write_text('def run():\n    return 1\n', encoding='utf-8')
        (self.repo / 'README.md').write_text('# Sample\n', encoding='utf-8')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-q', '-m', 'chore: initial baseline')
        git(self.repo, 'checkout', '-q', '-b', 'feat/demo')

    def test_unregistered_src_diff_fails_loudly_and_no_base_stays_backward_compat(self):
        (self.repo / 'src/app.py').write_text('def run():\n    return 2\n', encoding='utf-8')
        git(self.repo, 'add', 'src/app.py')
        git(self.repo, 'commit', '-q', '-m', 'feat: change runtime code without registering task')

        # Without --base: backward compatible (silent skip behavior preserved when opt-in flag omitted)
        no_base = run_py('check_feature_records.py', self.repo)
        self.assertEqual(no_base.returncode, 0, no_base.stdout + no_base.stderr)
        self.assertNotIn('DIFF', no_base.stdout)

        # With --base main: fails loudly across feature checker, small-change checker, and unified piton.py
        for script, extra in (
            ('check_feature_records.py', [self.repo, '--base', 'main']),
            ('check_small_change.py', [self.repo, '--base', 'main']),
            ('piton.py', ['check', self.repo, '--base', 'main']),
        ):
            with self.subTest(script=script):
                res = run_py(script, *extra)
                self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
                self.assertIn('FAIL | DIFF Base diff gate', res.stdout)
                self.assertIn('src/app.py', res.stdout)

    def test_registered_task_diff_passes(self):
        (self.repo / 'src/app.py').write_text('def run():\n    return 2\n', encoding='utf-8')
        status = (self.repo / 'piton/status.md').read_text(encoding='utf-8').rstrip()
        (self.repo / 'piton/status.md').write_text(
            status + '\n| 1 | New feature | In progress | [Update run](tasks/1.md) |\n',
            encoding='utf-8',
        )
        (self.repo / 'piton/tasks/1.md').write_text(
            'Task ID = 1\n'
            'Current status = In progress\n'
            'Pending decisions = None\n'
            'Tier and rationale = New feature. Adjust core return behavior\n'
            'Work completed = Updated src/app.py\n'
            'Verification results = None\n'
            'Exceptions = None\n'
            'To do = None\n',
            encoding='utf-8',
        )
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-q', '-m', 'feat: update run with task record')

        res = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn('PASS | DIFF Base diff gate (base main: 1 code file(s) changed, piton/status.md task updated)', res.stdout)

    def test_docs_tests_and_dist_only_diff_passes(self):
        (self.repo / 'README.md').write_text('# Sample updated\n', encoding='utf-8')
        (self.repo / 'docs').mkdir()
        (self.repo / 'docs/guide.md').write_text('Guide\n', encoding='utf-8')
        (self.repo / 'tests').mkdir()
        (self.repo / 'tests/test_app.py').write_text('assert True\n', encoding='utf-8')
        (self.repo / 'dist').mkdir()
        (self.repo / 'dist/bundle.js').write_text('console.log(1)\n', encoding='utf-8')
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-q', '-m', 'docs: update docs, tests, and dist only')

        res = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn('PASS | DIFF Base diff gate (base main: no substantive code path changes)', res.stdout)

    def test_allow_untracked_and_commit_waiver_and_custom_code_glob(self):
        (self.repo / 'custom').mkdir()
        (self.repo / 'custom/worker.py').write_text('x = 1\n', encoding='utf-8')
        git(self.repo, 'add', 'custom/worker.py')
        git(self.repo, 'commit', '-q', '-m', 'chore: add custom script')

        # Default globs ignore custom/
        default_res = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(default_res.returncode, 0, default_res.stdout + default_res.stderr)

        # --code-glob catches custom/
        custom_fail = run_py('check_feature_records.py', self.repo, '--base', 'main', '--code-glob', 'custom/**')
        self.assertEqual(custom_fail.returncode, 1, custom_fail.stdout + custom_fail.stderr)
        self.assertIn('custom/worker.py', custom_fail.stdout)

        # --allow-untracked explicitly waives with SKIP | DIFF
        waived_cli = run_py(
            'check_feature_records.py', self.repo, '--base', 'main',
            '--code-glob', 'custom/**', '--allow-untracked',
        )
        self.assertEqual(waived_cli.returncode, 0, waived_cli.stdout + waived_cli.stderr)
        self.assertIn('SKIP | DIFF Base diff gate', waived_cli.stdout)
        self.assertIn('--allow-untracked', waived_cli.stdout)

        # Commit trailer Piton-Waive also explicitly waives
        (self.repo / 'src/app.py').write_text('def run():\n    return 3\n', encoding='utf-8')
        git(self.repo, 'add', 'src/app.py')
        git(self.repo, 'commit', '-q', '-m', 'chore: comment tweak\n\nPiton-Waive: formatting only')
        waived_commit = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(waived_commit.returncode, 0, waived_commit.stdout + waived_commit.stderr)
        self.assertIn('SKIP | DIFF Base diff gate', waived_commit.stdout)
        self.assertIn('Piton-Waive: formatting only', waived_commit.stdout)

    def test_manifest_diff_gate_config_is_used_and_preserved_across_upgrade(self):
        manifest_path = self.repo / 'piton/.piton-manifest.json'
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        manifest['diff_gate'] = {'code_globs': ['engine/**'], 'exclude_globs': ['piton/**']}
        manifest_path.write_text(json.dumps(manifest, indent=2) + '\n', encoding='utf-8')

        upgraded = run_py('install.py', '--upgrade', self.repo)
        self.assertEqual(upgraded.returncode, 0, upgraded.stdout + upgraded.stderr)
        after = json.loads(manifest_path.read_text(encoding='utf-8'))
        self.assertEqual(after.get('diff_gate'), manifest['diff_gate'])

        (self.repo / 'engine').mkdir()
        (self.repo / 'engine/core.rs').write_text('fn main() {}\n', encoding='utf-8')
        res = run_py('check_feature_records.py', self.repo, '--base', 'HEAD')
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn('engine/core.rs', res.stdout)

    def test_invalid_base_ref_fails_cleanly(self):
        res = run_py('check_feature_records.py', self.repo, '--base', 'nonexistent-ref-xyz')
        self.assertEqual(res.returncode, 1, res.stdout + res.stderr)
        self.assertIn('FAIL | DIFF Base diff gate', res.stdout)
        self.assertNotIn('Traceback', res.stdout + res.stderr)


if __name__ == '__main__':
    unittest.main()
