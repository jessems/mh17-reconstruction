"""Geometry and integrity checks for the rear-visibility study. Standard library only."""

from contextlib import redirect_stdout
import io
from math import dist
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from rear import verify as v


class Visibility(unittest.TestCase):
    def test_signed_margin(self):
        square = [(0, 0), (10, 0), (10, 10), (0, 10)]
        poly = v.hull([square[3], square[0], square[2], square[1], (2, 5), (10, 5)])
        self.assertEqual(poly, square)
        self.assertEqual(v.margin((4, 6), poly), 4)
        self.assertEqual(v.margin((11, 7), poly), -1)
        self.assertEqual(v.margin((13, -4), poly), -5)
        self.assertEqual(v.margin((0, 3), poly), 0)

    def test_independent_rays(self):
        I = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
        cameras = [dict(R=[I], t=[[-x, 0, 0]], f=800, k=-0.04, centre=[512, 288]) for x in (1, 2)]
        eyes = [v.centre(c) for c in cameras]
        points = [[i, j, 5 + 0.2 * i - 0.1 * j] for i in (0, 1, 2) for j in (0, 1, 2)]
        result = []
        for p in points:
            pair = [v.project(c, p) for c in cameras]
            q = v.midpoint(cameras, eyes, pair)
            self.assertLess(dist(p, q), 1e-10)
            result.append(q)
        mid, n, thin = v.plane(result)
        self.assertLess(thin, 1e-6)
        for p in result:
            self.assertAlmostEqual(v.dot(v.minus(p, mid), n), 0, places=9)
        # A point twice as far along the same sight line.
        end = v.plus(eyes[0], v.scale(2, v.minus(points[0], eyes[0])))
        ratio = v.dot(v.minus(mid, eyes[0]), n) / v.dot(v.minus(end, eyes[0]), n)
        self.assertAlmostEqual(ratio, 0.5, places=9)

    def test_reject_changed_measurement(self):
        folder = HERE.parent / 'evidence/rear-check'
        with TemporaryDirectory() as tmp:
            copy = Path(tmp)
            for p in folder.iterdir():
                if p.is_file() and p.suffix in ('.json', '.csv'):
                    shutil.copyfile(p, copy / p.name)
            path = copy / 'controls.csv'
            lines = path.read_text(encoding='utf8').splitlines()
            fields = lines[1].split(',')
            fields[4] = str(float(fields[4]) + 1)
            lines[1] = ','.join(fields)
            path.write_text('\n'.join(lines) + '\n', encoding='utf8')
            with (
                self.assertRaisesRegex(ValueError, 'Control projection'),
                redirect_stdout(io.StringIO()),
            ):
                v.verify(copy)
