from pathlib import Path
import unittest
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]


class Release(unittest.TestCase):
    def test_package(self):
        names = ['SKILL.md', 'references/best-practices.md', 'scripts/scan.py']
        with ZipFile(ROOT / 'docs/optimize-storage.zip') as archive:
            self.assertCountEqual(archive.namelist(), ['optimize-storage/' + n for n in names])
            for name in names:
                self.assertEqual(archive.read('optimize-storage/' + name), (ROOT / 'skills/optimize-storage' / name).read_bytes())

    def test_public_files(self):
        expected = {'index.html', 'player-license.txt', 'optimize-storage.zip',
                    'share.json', 'player.9588432bec.js'}
        self.assertEqual({p.name for p in (ROOT / 'docs').iterdir()}, expected)
        for name in expected:
            path = ROOT / 'docs' / name
            self.assertTrue(path.is_file() and not path.is_symlink())
