"""A different result is distinguishable from a malformed table."""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from compare import compare_csv


class Tables(unittest.TestCase):
    def compare(self, old, new, tolerance=None):
        with tempfile.TemporaryDirectory() as tmp:
            a = Path(tmp) / 'reference.csv'
            b = Path(tmp) / 'measurement.csv'
            a.write_text('id,distance\n' + old, encoding='utf8')
            b.write_text('id,distance\n' + new, encoding='utf8')
            return compare_csv(a, b, tolerance)

    def test_shorter_and_longer(self):
        for old, new in [('a,1\n', ''), ('', 'a,1\n')]:
            result = self.compare(old, new)
            self.assertEqual(result[:4], (1, 1, 2, 0.0))
            self.assertIn('row counts', result[4])
        self.assertIn('2 to 1', self.compare('a,1\nb,3\n', 'a,2\n')[4])

    def test_width(self):
        with self.assertRaisesRegex(ValueError, 'row length'):
            self.compare('a,1\n', 'a,1,2\n')
        with self.assertRaisesRegex(ValueError, 'row length'):
            self.compare('', 'a\n')

    def test_tolerance_cannot_erase_text(self):
        self.assertEqual(self.compare('A,1\n', 'B,1.0001\n', 0.001)[:3], (1, 1, 1))
        self.assertEqual(self.compare('A,1\n', 'A,1.0001\n', 0.001)[:3], (1, 0, 0))


if __name__ == '__main__':
    unittest.main()
