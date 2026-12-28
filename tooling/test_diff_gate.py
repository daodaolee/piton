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

    def test_p1_1_blocks_status_whitespace_padding_non_table_pipe_and_revert(self):
        # Seed baseline with an existing delivered task 1 in main
        git(self.repo, 'checkout', '-q', 'main')
        status_path = self.repo / 'piton/status.md'
        status_path.write_text(
            '| Task ID | Current tier | Current status | Task record link |\n'
            '| --- | --- | --- | --- |\n'
            '| 1 | Small change | Delivered | [Initial](tasks/1.md) |\n',
            encoding='utf-8',
        )
        (self.repo / 'piton/tasks/1.md').write_text(
            'Task ID = 1\nCurrent status = Delivered\n'
            'Tier and rationale = Small change. Initial seed\n'
            'Completion criteria = ok\nWork completed = init\n'
            'Verification results\nVerified\n- After: ok\n  Command = echo ok\n  Output = ok\n'
            'Unverified\n- None\nKnown issues\n- None\nExceptions = None\nTo do = None\n',
            encoding='utf-8',
        )
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-q', '-m', 'chore: add task 1 baseline')
        git(self.repo, 'checkout', '-q', '-b', 'feat/p1-1')

        # Counterexample 1: whitespace padding on existing row must NOT satisfy DIFF
        (self.repo / 'src/app.py').write_text('def run():\n    return 99\n', encoding='utf-8')
        status_path.write_text(status_path.read_text(encoding='utf-8').replace('| 1 |', '| 1  |'), encoding='utf-8')
        res_ws = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(res_ws.returncode, 1, res_ws.stdout + res_ws.stderr)
        self.assertIn('FAIL | DIFF Base diff gate', res_ws.stdout)

        # Counterexample 2: non-table pipe comment lacking trailing '|' must NOT satisfy DIFF
        base_status = git(self.repo, 'show', 'main:piton/status.md').stdout
        status_path.write_text(base_status + '| 2 | <!-- comment without trailing pipe -->\n', encoding='utf-8')
        res_comment = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(res_comment.returncode, 1, res_comment.stdout + res_comment.stderr)
        self.assertIn('FAIL | DIFF Base diff gate', res_comment.stdout)

        # Counterexample 3: commit a task row then revert status.md in worktree back to base
        status_path.write_text(
            base_status + '| 2 | Small change | In progress | [Temp](tasks/2.md) |\n',
            encoding='utf-8',
        )
        git(self.repo, 'add', 'src/app.py', 'piton/status.md')
        git(self.repo, 'commit', '-q', '-m', 'feat: temp status row')
        status_path.write_text(base_status, encoding='utf-8')
        res_rev = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(res_rev.returncode, 1, res_rev.stdout + res_rev.stderr)
        self.assertIn('FAIL | DIFF Base diff gate', res_rev.stdout)

    def test_p1_2_non_ascii_paths_waiver_scoping_and_monorepo_subdir(self):
        # Counterexample 1: non-ASCII filename under src/ must NOT bypass via core.quotePath
        (self.repo / 'src/账单模块.py').write_text('x = 1\n', encoding='utf-8')
        git(self.repo, 'add', 'src/账单模块.py')
        git(self.repo, 'commit', '-q', '-m', 'feat: add non-ascii source file')
        res_utf8 = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(res_utf8.returncode, 1, res_utf8.stdout + res_utf8.stderr)
        self.assertIn('src/账单模块.py', res_utf8.stdout)

        # Counterexample 2: earlier Piton-Waive commit must NOT bleed to later unwaived commits or dirty worktree
        git(self.repo, 'checkout', '-q', 'main')
        git(self.repo, 'checkout', '-q', '-b', 'feat/waive-bleed')
        (self.repo / 'src/app.py').write_text('def run():\n    return 10\n', encoding='utf-8')
        git(self.repo, 'add', 'src/app.py')
        git(self.repo, 'commit', '-q', '-m', 'chore: tweak\n\nPiton-Waive: formatting only')

        # Uncommitted dirty worktree edit must NOT be waived by earlier commit
        (self.repo / 'src/app.py').write_text('def run():\n    return 11\n', encoding='utf-8')
        res_dirty = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(res_dirty.returncode, 1, res_dirty.stdout + res_dirty.stderr)
        self.assertIn('FAIL | DIFF Base diff gate', res_dirty.stdout)

        # Committing an unwaived second commit must NOT be waived by earlier commit
        git(self.repo, 'add', 'src/app.py')
        git(self.repo, 'commit', '-q', '-m', 'feat: unwaived runtime change')
        res_bleed = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(res_bleed.returncode, 1, res_bleed.stdout + res_bleed.stderr)
        self.assertIn('FAIL | DIFF Base diff gate', res_bleed.stdout)

        # Counterexample 3: monorepo subdirectory (apps/web) must work cleanly with --base
        git(self.repo, 'checkout', '-q', 'main')
        sub = self.repo / 'apps/web'
        sub.mkdir(parents=True)
        inst_sub = run_py('install.py', '--lang', 'en', sub)
        self.assertEqual(inst_sub.returncode, 0, inst_sub.stdout + inst_sub.stderr)
        (sub / 'src').mkdir()
        (sub / 'src/index.ts').write_text('export const x = 1;\n', encoding='utf-8')
        git(self.repo, 'add', 'apps/web')
        git(self.repo, 'commit', '-q', '-m', 'chore: add apps/web')
        git(self.repo, 'checkout', '-q', '-b', 'feat/monorepo')

        (sub / 'src/index.ts').write_text('export const x = 2;\n', encoding='utf-8')
        git(self.repo, 'add', 'apps/web/src/index.ts')
        git(self.repo, 'commit', '-q', '-m', 'feat: edit apps/web src without task')
        res_sub_fail = run_py('check_feature_records.py', sub, '--base', 'main')
        self.assertEqual(res_sub_fail.returncode, 1, res_sub_fail.stdout + res_sub_fail.stderr)
        self.assertIn('src/index.ts', res_sub_fail.stdout)

        sub_status = (sub / 'piton/status.md').read_text(encoding='utf-8').rstrip()
        (sub / 'piton/status.md').write_text(
            sub_status + '\n| 1 | New feature | In progress | [Web update](tasks/1.md) |\n',
            encoding='utf-8',
        )
        (sub / 'piton/tasks/1.md').write_text(
            'Task ID = 1\nCurrent status = In progress\nPending decisions = None\n'
            'Tier and rationale = New feature. Update web entry\n'
            'Work completed = Updated src/index.ts\nVerification results = None\n'
            'Exceptions = None\nTo do = None\n',
            encoding='utf-8',
        )
        git(self.repo, 'add', 'apps/web/piton')
        git(self.repo, 'commit', '-q', '-m', 'chore: register apps/web task')
        res_sub_ok = run_py('check_feature_records.py', sub, '--base', 'main')
        self.assertEqual(res_sub_ok.returncode, 0, res_sub_ok.stdout + res_sub_ok.stderr)
        self.assertIn('PASS | DIFF Base diff gate', res_sub_ok.stdout)

    def test_p3_1_diff_gate_meets_c6_line_budget(self):
        lines = (TOOLING / 'diff_gate.py').read_text(encoding='utf-8').splitlines()
        self.assertLessEqual(len(lines), 300, f'diff_gate.py has {len(lines)} lines (> 300 C6 cap)')

    def test_n1_status_column_swap_fails_and_non_zero_id_col_passes(self):
        git(self.repo, 'checkout', '-q', 'main')
        status_path = self.repo / 'piton/status.md'
        status_path.write_text(
            '| Task ID | Current tier | Current status | Task record link |\n'
            '| --- | --- | --- | --- |\n'
            '| 1 | Small change | Delivered | [Initial](tasks/1.md) |\n',
            encoding='utf-8',
        )
        (self.repo / 'piton/tasks/1.md').write_text(
            'Task ID = 1\nCurrent status = Delivered\n'
            'Tier and rationale = Small change. Initial seed\n'
            'Completion criteria = ok\nWork completed = init\n'
            'Verification results\nVerified\n- After: ok\n  Command = echo ok\n  Output = ok\n'
            'Unverified\n- None\nKnown issues\n- None\nExceptions = None\nTo do = None\n',
            encoding='utf-8',
        )
        git(self.repo, 'add', '.')
        git(self.repo, 'commit', '-q', '-m', 'chore: seed task 1 for n1')
        git(self.repo, 'checkout', '-q', '-b', 'feat/n1-col-swap')

        # N1a: swapping columns 2 and 3 with unregistered src/ edit must FAIL DIFF
        (self.repo / 'src/app.py').write_text('def run():\n    return 42\n', encoding='utf-8')
        status_path.write_text(
            '| Task ID | Current status | Current tier | Task record link |\n'
            '| --- | --- | --- | --- |\n'
            '| 1 | Delivered | Small change | [Initial](tasks/1.md) |\n',
            encoding='utf-8',
        )
        res_swap = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(res_swap.returncode, 1, res_swap.stdout + res_swap.stderr)
        self.assertIn('FAIL | DIFF Base diff gate', res_swap.stdout)

        # N1b: non-zero-index Task ID column with genuinely added task 2 must PASS DIFF
        status_path.write_text(
            '| Current status | Task ID | Current tier | Task record link |\n'
            '| --- | --- | --- | --- |\n'
            '| Delivered | 1 | Small change | [Initial](tasks/1.md) |\n'
            '| In progress | 2 | New feature | [Real task](tasks/2.md) |\n',
            encoding='utf-8',
        )
        (self.repo / 'piton/tasks/2.md').write_text(
            'Task ID = 2\nCurrent status = In progress\nPending decisions = None\n'
            'Tier and rationale = New feature. Update run return\n'
            'Work completed = Updated src/app.py\nVerification results = None\n'
            'Exceptions = None\nTo do = None\n',
            encoding='utf-8',
        )
        res_ok = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(res_ok.returncode, 0, res_ok.stdout + res_ok.stderr)
        self.assertIn('PASS | DIFF Base diff gate', res_ok.stdout)

    def test_n3_merge_waiver_clean_merge_laundering_and_evil_merge(self):
        # N3a: clean git merge main into a waived branch must PASS (SKIP | DIFF)
        git(self.repo, 'checkout', '-q', 'main')
        git(self.repo, 'checkout', '-q', '-b', 'feat/n3-clean-merge')
        (self.repo / 'src/app.py').write_text('def run():\n    return 20\n', encoding='utf-8')
        git(self.repo, 'add', 'src/app.py')
        git(self.repo, 'commit', '-q', '-m', 'chore: fmt tweak\n\nPiton-Waive: formatting only')

        git(self.repo, 'checkout', '-q', 'main')
        (self.repo / 'src/other.py').write_text('other = 1\n', encoding='utf-8')
        git(self.repo, 'add', 'src/other.py')
        git(self.repo, 'commit', '-q', '-m', 'feat: main advances')

        git(self.repo, 'checkout', '-q', 'feat/n3-clean-merge')
        git(self.repo, 'merge', '-q', '--no-edit', 'main')
        res_clean = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(res_clean.returncode, 0, res_clean.stdout + res_clean.stderr)
        self.assertIn('SKIP | DIFF Base diff gate', res_clean.stdout)

        # N3b: unwaived side-branch commit merged --no-ff with Piton-Waive on merge commit must FAIL
        git(self.repo, 'checkout', '-q', 'main')
        git(self.repo, 'checkout', '-q', '-b', 'feat/n3-side')
        (self.repo / 'src/backdoor.py').write_text('x = 1\n', encoding='utf-8')
        git(self.repo, 'add', 'src/backdoor.py')
        git(self.repo, 'commit', '-q', '-m', 'feat: unwaived side branch change')

        git(self.repo, 'checkout', '-q', 'main')
        git(self.repo, 'checkout', '-q', '-b', 'feat/n3-launder')
        git(self.repo, 'merge', '-q', '--no-ff', 'feat/n3-side', '-m', 'merge side\n\nPiton-Waive: laundered')
        res_launder = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(res_launder.returncode, 1, res_launder.stdout + res_launder.stderr)
        self.assertIn('FAIL | DIFF Base diff gate', res_launder.stdout)

        # N3c: evil-merge edit touching code without Piton-Waive must FAIL
        git(self.repo, 'checkout', '-q', 'feat/n3-clean-merge')
        git(self.repo, 'reset', '-q', '--hard', 'HEAD~1')
        git(self.repo, 'merge', '-q', '--no-commit', '--no-ff', 'main')
        (self.repo / 'src/evil.py').write_text('evil = True\n', encoding='utf-8')
        git(self.repo, 'add', 'src/evil.py')
        git(self.repo, 'commit', '-q', '-m', 'merge main with sneaky edit')
        res_evil = run_py('check_feature_records.py', self.repo, '--base', 'main')
        self.assertEqual(res_evil.returncode, 1, res_evil.stdout + res_evil.stderr)
        self.assertIn('FAIL | DIFF Base diff gate', res_evil.stdout)


if __name__ == '__main__':
    unittest.main()
