"""验证维护性脚本（profiles 复核时效、版本号对齐与发布打包脚本）。"""

import subprocess
import sys
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class MaintenanceOpsTests(unittest.TestCase):
    def test_profiles_stale_check_warns_or_fails_on_old_entries(self):
        # 使用远期日期触发既有条目的超期提醒
        warned = subprocess.run(
            [
                sys.executable, '-B', str(ROOT / 'maintenance/profiles/check.py'),
                '--today', '2027-06-01', '--max-age-days', '90',
            ],
            capture_output=True, text=True,
        )
        self.assertEqual(warned.returncode, 0, warned.stdout + warned.stderr)
        self.assertIn('提示｜复核时效', warned.stdout)

        failed = subprocess.run(
            [
                sys.executable, '-B', str(ROOT / 'maintenance/profiles/check.py'),
                '--today', '2027-06-01', '--max-age-days', '90', '--fail-on-stale',
            ],
            capture_output=True, text=True,
        )
        self.assertEqual(failed.returncode, 1, failed.stdout + failed.stderr)
        self.assertIn('失败｜复核时效', failed.stdout)

    def test_release_script_builds_tar_zip_and_checksums(self):
        with tempfile.TemporaryDirectory(prefix='release-test-') as tmp:
            out_dir = Path(tmp) / 'dist'
            result = subprocess.run(
                [
                    sys.executable, '-B', str(ROOT / 'maintenance/release.py'),
                    '--allow-dirty', '--skip-verify', '--output-dir', str(out_dir),
                ],
                capture_output=True, text=True,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            version = (ROOT / 'VERSION').read_text(encoding='utf-8').strip()
            stem = f'piton-v{version}'
            tar_path = out_dir / f'{stem}.tar.gz'
            zip_path = out_dir / f'{stem}.zip'
            sha_path = out_dir / f'{stem}.sha256'
            self.assertTrue(tar_path.is_file())
            self.assertTrue(zip_path.is_file())
            self.assertTrue(sha_path.is_file())

            with tarfile.open(tar_path, 'r:gz') as archive:
                names = set(archive.getnames())
            self.assertIn('piton/SKILL.md', names)
            self.assertIn('piton/scripts/piton.py', names)
            self.assertIn('piton/scripts/install.py', names)

            with zipfile.ZipFile(zip_path, 'r') as archive:
                znames = set(archive.namelist())
            self.assertIn('piton/SKILL.md', znames)
            self.assertIn('piton/references/en/constitution/constitution.md', znames)
            self.assertIn('piton/references/zh/constitution/constitution.md', znames)

            checksum_text = sha_path.read_text(encoding='utf-8')
            self.assertIn(tar_path.name, checksum_text)
            self.assertIn(zip_path.name, checksum_text)


if __name__ == '__main__':
    unittest.main()
