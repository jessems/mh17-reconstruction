"""Synthetic CSV cases exercise the reading protocol. No human readings."""

from contextlib import redirect_stdout
from copy import deepcopy
from pathlib import Path
from tempfile import TemporaryDirectory
import io
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import centres


class Readers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.windows = centres.rows(centres.WINDOWS)
        cls.ref = {(r['view'], r['id']): r for r in centres.rows(centres.ORIGINAL)}
        cls.mock = []
        for w in cls.windows:
            old = cls.ref[w['view'], w['mark']]
            x = float(old['x']) - int(w['left'])
            y = float(old['y']) - int(w['top'])
            if int(w['repeat']):
                x += 1
            cls.mock.append(
                dict(tile=w['tile'], rgb_sha256=w['rgb_sha256'], state='read', x=str(x), y=str(y))
            )

    def test_schedule(self):
        self.assertEqual(len(self.mock), 48)
        seen = {}
        for planned, w in zip(centres.planned(), self.windows, strict=True):
            for key in planned:
                self.assertEqual(str(planned[key]), w[key])
            name = (w['view'], w['mark'])
            if name in seen:
                self.assertGreaterEqual(int(w['tile'][1:]) - seen[name], 12)
                self.assertEqual(w['repeat'], '1')
            else:
                seen[name] = int(w['tile'][1:])
                self.assertEqual(w['repeat'], '0')
        self.assertEqual(len(seen), 39)

    def test_originals_recovered(self):
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            file = Path(tmp) / 'data.csv'
            out = Path(tmp) / 'output'
            centres.csv_file(file, self.mock)
            self.assertTrue(centres.readings(file, out))
            self.assertEqual(centres.rows(out / 'windows.csv'), self.windows)
            for row in centres.rows(out / 'marks.csv'):
                orig = self.ref[row['view'], row['id']]
                for k in ('x', 'y'):
                    self.assertEqual(float(row[k]), float(orig[k]))
            repeats = centres.rows(out / 'repeats.csv')
            self.assertEqual(len(repeats), 9)
            self.assertTrue(all(float(r['difference_px']) == 1 for r in repeats))
            with self.assertRaisesRegex(ValueError, 'fresh'):
                centres.readings(file, out)

    def test_skipped_primary_never_filled_from_repeat(self):
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            file = Path(tmp) / 'data.csv'
            out = Path(tmp) / 'output'
            data = deepcopy(self.mock)
            i = next(i for i, w in enumerate(self.windows) if w['mark'] == 's1')
            data[i].update(state='skip', x='', y='')
            centres.csv_file(file, data)
            self.assertFalse(centres.readings(file, out))
            self.assertFalse((out / 'marks.csv').exists())
            self.assertTrue((out / 'session.csv').exists())

    def test_uncertain(self):
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            file = Path(tmp) / 'data.csv'
            out = Path(tmp) / 'out'
            data = deepcopy(self.mock)
            data[0]['state'] = 'uncertain'
            centres.csv_file(file, data)
            self.assertFalse(centres.readings(file, out, True))
            self.assertTrue(centres.readings(file, Path(tmp) / 'accepted'))

    def test_invalid(self):
        for key, value in [
            ('x', 'NaN'),
            ('x', '1.1'),
            ('x', '-0.5'),
            ('x', '9000'),
            ('rgb_sha256', 'wrong'),
            ('state', 'wrong'),
        ]:
            data = deepcopy(self.mock)
            data[0][key] = value
            with self.assertRaises(ValueError):
                centres.decode(data, self.windows)
        with self.assertRaises(ValueError):
            centres.decode(self.mock[::-1], self.windows)


if __name__ == '__main__':
    unittest.main()
