"""Arithmetic checks on the later photograph and synthetic viewing directions."""

from contextlib import redirect_stdout
from fractions import Fraction
import io
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from later import check_visibility as c, verify as v  # noqa: E402

OUT = HERE.parent / 'evidence/later-check'
# Simple cameras see (X, Y) and (X+Z, Y) respectively.
A = [[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1]]
B = [[1, 0, 1, 0], [0, 1, 0, 0], [0, 0, 0, 1]]


class Strips(unittest.TestCase):
    def test_square_and_allowance(self):
        for extra, expected in [('0', 1), ('2.5', 6)]:
            a = c.backproject(A, [0, 0, 0, 0], extra)
            b = c.backproject(B, [0, 0, 0, 0], extra)
            self.assertEqual(c.interval(a + b), (-expected, expected))
        self.assertEqual(
            c.interval(c.backproject(A, [0, 0, 0, 0], 0) + c.backproject(B, [3, 0, 3, 0], 0)), (2, 4)
        )

    def test_disjoint_and_touching(self):
        a = c.backproject(A, [0, 0, 0, 0], 0)
        other = [c.backproject(B, [x, y, x, y], 0) for x, y in [(0, 0), (2, 1), (5, 0), (8, 2)]]
        # y=1 touches the first pixel at its boundary, y=2 cannot.
        self.assertEqual(c.spans([a], other), (3, [[-1, 3], [4, 6]]))
        self.assertEqual(c.spans([a], []), (0, []))

    def test_reject_impossible_input(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate'):
            c.pixels([[1, 1, 2, 1], [2, 1, 3, 1]])
        for extra in (-1, Fraction(1, 3)):
            with self.assertRaises(ValueError):
                c.backproject(A, [0, 0, 1, 0], extra)

    def test_original_slot_pixels(self):
        original = v.read(OUT.parent / 'rear-slot/pixels.json')['points']
        masks = v.read(OUT / 'slot-models.json')['masks']
        self.assertEqual(c.pixels(masks['green'][0]), {(x + 39, y + 289) for x, y in original})
        self.assertEqual(
            [len(c.pixels(masks[k][1])) for k in ['green', 'lower-control', 'cut-15']], [51, 96, 0]
        )

    def test_real_extreme(self):
        row = next(
            r
            for r in v.rows(OUT / 'slot-bounds.csv')
            if r['test'] == 'main'
            and r['shift'] == 'sill'
            and r['selection'] == 'green'
            and r['early_allow'] == r['late_allow'] == '0'
        )
        model = v.read(OUT / 'slot-models.json')
        parts = model['masks']['green']
        camera = model['cameras']['main']
        c.check_point(row, camera, parts)
        a, b = [
            c.backproject(camera[k], parts[i][int(row[key])], 0)
            for i, (k, key) in enumerate([('early', 'first_run'), ('sill', 'second_run')])
        ]
        self.assertAlmostEqual(float(c.interval(a + b)[1]), float(row['furthest']), places=8)
        with self.assertRaises(ValueError):
            c.check_point(dict(row, x16=0), camera, parts)


class Later(unittest.TestCase):
    def test_saved_predictions(self):
        with redirect_stdout(io.StringIO()):
            v.verify(OUT)

    def test_pose_must_exclude_the_mark_being_scored(self):
        with TemporaryDirectory() as path:
            d = Path(path)
            for name in ['fits.csv', 'projections.csv', 'assignments.csv']:
                shutil.copyfile(OUT / name, d / name)
            poses = v.read(OUT / 'cameras.json')
            ties = poses['main']['controls']
            ties['P11'] = ties.pop(next(iter(ties)))
            (d / 'cameras.json').write_text(json.dumps(poses), encoding='utf8')
            with self.assertRaisesRegex(ValueError, 'Target used'):
                v.verify(d)


if __name__ == '__main__':
    unittest.main()
