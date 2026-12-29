import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'skills/optimize-storage'))
from scripts import scan


class Scanner(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.file = self.root / 'дані 1.bin'
        self.file.write_bytes(b'a' * 4096)

    def test_duplicates(self):
        (self.root / 'copy').write_bytes(self.file.read_bytes())
        (self.root / 'different').write_bytes(b'b' * 4096)
        (self.root / 'small').write_bytes(b'a' * 4095)
        before = {p: p.read_bytes() for p in self.root.iterdir()}
        self.assertEqual(scan.scan(self.root), dict(files=3, logical_bytes=12288,
                         duplicate_files=1, duplicate_bytes=4096, errors=0, limit_reached=False))
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.iterdir()})

    def test_exclusions(self):
        for name in ('.ssh', '.aws', '.git', 'vendor', 'node_modules'):
            directory = self.root / name
            directory.mkdir()
            (directory / 'copy').write_bytes(self.file.read_bytes())
        (self.root / '.env').write_bytes(self.file.read_bytes())
        self.assertEqual(scan.scan(self.root)['files'], 1)

    def test_hardlink(self):
        os.link(self.file, self.root / 'second')
        self.assertEqual(scan.scan(self.root)['files'], 0)

    def test_links(self):
        target = self.root / 'target'
        target.mkdir()
        (target / 'child').mkdir()
        link = self.root / 'alias'
        try:
            link.symlink_to(target, target_is_directory=True)
            (target / 'copy').symlink_to(self.file)
        except OSError:
            self.skipTest('Symlink creation unavailable')
        for path in (link, link / 'child'):
            with self.assertRaises(ValueError):
                scan.scan(path)
        self.assertEqual(scan.scan(self.root)['files'], 1)

    def test_changed_input(self):
        previous = self.file.stat()
        self.file.write_bytes(b'b')
        with self.assertRaises(OSError):
            scan.fingerprint(self.file, previous)

    def test_partial(self):
        with patch.object(scan, 'fingerprint', side_effect=PermissionError):
            self.assertEqual(scan.scan(self.root)['errors'], 1)

    def test_private_cli(self):
        for root in (self.root, self.root / 'missing'):
            result = subprocess.run([sys.executable, '-I', '-B', scan.__file__, root],
                                    capture_output=True)
            self.assertNotIn(str(self.root).encode(), result.stdout + result.stderr)
            if root == self.root:
                self.assertEqual(result.returncode, 0)
                self.assertEqual(json.loads(result.stdout)['files'], 1)
            else:
                self.assertNotEqual(result.returncode, 0)

    def test_limit(self):
        with patch.object(scan, 'MAX_UNIQUE', 1):
            (self.root / 'copy').write_bytes(self.file.read_bytes())
            report = scan.scan(self.root)
            self.assertFalse(report['limit_reached'])
            self.assertEqual(report['duplicate_files'], 1)
            (self.root / 'other').write_bytes(b'z' * 4096)
            report = scan.scan(self.root)
            self.assertTrue(report['limit_reached'])
            self.assertEqual(report['files'], report['duplicate_files'] + 1)
            self.assertEqual(report['logical_bytes'], report['files'] * 4096)

    def test_depth(self):
        (self.root / 'nested').mkdir()
        with patch.object(scan, 'MAX_DEPTH', 0):
            self.assertEqual(scan.scan(self.root)['errors'], 1)

    def test_large_file(self):
        self.file.write_bytes(b'a' * 1048577)
        (self.root / 'other').write_bytes(b'a' * 1048576 + b'b')
        self.assertEqual(scan.scan(self.root)['duplicate_files'], 0)
