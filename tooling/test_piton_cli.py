#!/usr/bin/env python3
"""Tests for the unified pure-stdlib Piton CLI (tooling/piton.py)."""

import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
PITON_CLI = ROOT / 'tooling' / 'piton.py'


def run_cli(*args, cwd=None):
    return subprocess.run(
        [sys.executable, '-B', str(PITON_CLI), *map(str, args)],
        cwd=cwd,
        capture_output=True,
        text=True,
    )


class PitonCliTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix='piton-cli-')
        self.addCleanup(self.tmp.cleanup)
        self.project = Path(self.tmp.name) / 'demo-app'
        self.project.mkdir()

    def test_install_new_task_and_check_end_to_end_en(self):
        installed = run_cli('install', '--lang', 'en', self.project)
        self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
        self.assertTrue((self.project / 'piton/locales/en.json').is_file())

        # Freshly installed empty status.md passes aggregated check and lists unavailable CI gates
        checked = run_cli('check', self.project)
        self.assertEqual(checked.returncode, 0, checked.stdout + checked.stderr)
        self.assertIn('UNAVAILABLE | C6', checked.stdout)
        self.assertIn('UNAVAILABLE | C11', checked.stdout)

        # JSON output format
        as_json = run_cli('check', self.project, '--json')
        self.assertEqual(as_json.returncode, 0, as_json.stdout + as_json.stderr)
        payload = json.loads(as_json.stdout)
        self.assertEqual(payload['exit_code'], 0)
        self.assertEqual(len(payload['checkers']), 4)
        self.assertGreaterEqual(len(payload['project_gates_unavailable']), 7)

        # Scaffold small-change (auto ID 1), feature (auto ID 2), hotfix (auto ID 3)
        t1 = run_cli('new-task', self.project, '--tier', 'small-change', '--title', 'Fix icon')
        self.assertEqual(t1.returncode, 0, t1.stdout + t1.stderr)
        self.assertTrue((self.project / 'piton/tasks/1.md').is_file())
        self.assertIn('Task ID = 1', (self.project / 'piton/tasks/1.md').read_text(encoding='utf-8'))

        t2 = run_cli('new-task', self.project, '--tier', 'feature', '--title', 'Add export')
        self.assertEqual(t2.returncode, 0, t2.stdout + t2.stderr)
        self.assertTrue((self.project / 'piton/tasks/2.md').is_file())
        self.assertTrue((self.project / 'piton/tasks/2/specification.md').is_file())
        self.assertTrue((self.project / 'piton/tasks/2/confirmations/feature.md').is_file())
        self.assertIn('2/specification.md', (self.project / 'piton/tasks/2.md').read_text(encoding='utf-8'))

        t3 = run_cli('new-task', self.project, '--tier', 'hotfix', '--title', 'Patch crash')
        self.assertEqual(t3.returncode, 0, t3.stdout + t3.stderr)
        self.assertTrue((self.project / 'piton/tasks/3/recovery-report.md').is_file())

        # Duplicate ID rejected
        dup = run_cli('new-task', self.project, '--tier', 'small-change', '--title', 'Dup', '--id', '1')
        self.assertEqual(dup.returncode, 1, dup.stdout + dup.stderr)

        # Status table has all 3 rows
        status = (self.project / 'piton/status.md').read_text(encoding='utf-8')
        self.assertIn('| 1 | Small change | In progress | [Fix icon](tasks/1.md) |', status)
        self.assertIn('| 2 | New feature | In progress | [Add export](tasks/2.md) |', status)
        self.assertIn('| 3 | Hotfix | In progress | [Patch crash](tasks/3.md) |', status)

        # Unfilled scaffolds cause check to return 1
        failed = run_cli('check', self.project)
        self.assertEqual(failed.returncode, 1, failed.stdout + failed.stderr)

    def test_project_scaffold_zh_and_review_bundle_diff_hash(self):
        installed = run_cli('install', '--lang', 'zh', self.project)
        self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)

        proj_task = run_cli('new-task', self.project, '--tier', 'project', '--title', '新项目启动')
        self.assertEqual(proj_task.returncode, 0, proj_task.stdout + proj_task.stderr)
        self.assertTrue((self.project / 'piton/prd.md').is_file())
        self.assertTrue((self.project / 'piton/overview.md').is_file())
        self.assertTrue((self.project / 'piton/tasks/1/confirmations/tier.md').is_file())
        self.assertTrue((self.project / 'piton/tasks/1/confirmations/intent.md').is_file())
        self.assertTrue((self.project / 'piton/tasks/1/confirmations/tech.md').is_file())

        # Initialize git repo to test immutable worktree-diff hash without unauthorized commit
        subprocess.run(['git', 'init', '-q'], cwd=self.project, check=True)
        subprocess.run(['git', 'config', 'user.email', 'test@example.com'], cwd=self.project, check=True)
        subprocess.run(['git', 'config', 'user.name', 'Test'], cwd=self.project, check=True)
        (self.project / 'app.py').write_text('print("v1")\n', encoding='utf-8')
        subprocess.run(['git', 'add', 'app.py'], cwd=self.project, check=True)
        subprocess.run(['git', 'commit', '-q', '-m', 'init'], cwd=self.project, check=True)

        # Clean tree produces commit:<sha>
        clean_bundle = run_cli('review-bundle', self.project, '--task', '1')
        self.assertEqual(clean_bundle.returncode, 0, clean_bundle.stdout + clean_bundle.stderr)
        self.assertRegex(clean_bundle.stdout, r'Change version: `commit:[0-9a-f]+`')

        # Uncommitted edit produces immutable worktree-diff:<hash>@<head>
        (self.project / 'app.py').write_text('print("v2")\n', encoding='utf-8')
        out_file = self.project / 'piton/tasks/1/bundle.md'
        dirty_bundle = run_cli('review-bundle', self.project, '--task', '1', '--out', out_file)
        self.assertEqual(dirty_bundle.returncode, 0, dirty_bundle.stdout + dirty_bundle.stderr)
        self.assertTrue(out_file.is_file())
        bundle_text = out_file.read_text(encoding='utf-8')
        self.assertRegex(bundle_text, r'Change version: `worktree-diff:[0-9a-f]{12}@[0-9a-f]+`')
        self.assertIn('`app.py`', bundle_text)
        self.assertIn('stale bad patterns', bundle_text)
        self.assertIn('hard checks', bundle_text)

    def test_p2_1_review_bundle_expands_canonical_spec_thin_pointers(self):
        installed = run_cli('install', '--lang', 'en', self.project)
        self.assertEqual(installed.returncode, 0, installed.stdout + installed.stderr)
        t1 = run_cli('new-task', self.project, '--tier', 'feature', '--title', 'Thin pointer feature')
        self.assertEqual(t1.returncode, 0, t1.stdout + t1.stderr)

        canonical = self.project / 'openspec/changes/demo/spec.md'
        canonical.parent.mkdir(parents=True)
        canonical.write_text('# Demo Change\n\n## Scenarios\n- Works.\n', encoding='utf-8')

        (self.project / 'piton/tasks/1/specification.md').write_text(
            'Material version = v1\n'
            'Specification change = Increment\n'
            'Canonical spec = [Demo Spec](../../../openspec/changes/demo/spec.md)\n'
            'Acceptance scenarios = [Demo Scenarios](../../../openspec/changes/demo/spec.md#scenarios)\n',
            encoding='utf-8',
        )
        bundle = run_cli('review-bundle', self.project, '--task', '1')
        self.assertEqual(bundle.returncode, 0, bundle.stdout + bundle.stderr)
        self.assertIn('`piton/tasks/1/specification.md`', bundle.stdout)
        self.assertIn('`openspec/changes/demo/spec.md`', bundle.stdout)


if __name__ == '__main__':
    unittest.main()
