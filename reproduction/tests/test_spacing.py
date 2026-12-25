"""Small exact cases for the shared-row test. Run with python -S."""

import csv
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from spacing.geometry import allowed, contained, first, inside, touch


class Rows(unittest.TestCase):
    def test_affine_cross(self):
        s = [(4, 3), (5, 3), (6, 3), (7, 3)]
        l = [(3, 5), (3, 7), (3, 9)]
        self.assertEqual(allowed([s, l], 0, 'affine', (10, 10)), [(3, 3, 1)])
        self.assertFalse(allowed([s, l], 0, 'affine', (2, 10)))
        self.assertEqual(first(lambda t: allowed([s, l], t, 'affine', (10, 10))), 0)

    def test_unequal_half_steps(self):
        a = [(7, 4), (9, 4), (11, 4), (13, 4)]
        b = [(6, 10), (6, 14), (6, 18)]
        self.assertEqual(allowed([a, b], 0, 'affine', (20, 20), [1, 3]), [(6, 4, 1)])
        self.assertFalse(allowed([a, b], 0, 'affine', (20, 20)))
        with self.assertRaises(ValueError):
            allowed([a, b], 0, 'affine', (20, 20), [0, 3])

    def test_perspective_only(self):
        a = [(630, 420), (700, 420), (735, 420), (756, 420)]
        b = [(420, 630), (420, 700), (420, 735)]
        self.assertFalse(allowed([a, b], 0, 'affine', (800, 800)))
        self.assertEqual(allowed([a, b], 0, 'perspective', (800, 800)), [(420, 420, 1)])

    def test_concave_trace(self):
        ring = [(0, 0, 1), (8, 0, 1), (8, 8, 1), (5, 8, 1), (5, 3, 1), (3, 3, 1), (3, 8, 1), (0, 8, 1)]
        left, right = (3, 8, 2), (19, 12, 3)
        for vertex in [left, right]:
            self.assertTrue(inside(vertex, ring))
            self.assertTrue(contained([vertex], ring[::-1]))
        self.assertFalse(contained([left, right], ring))
        self.assertFalse(inside((12, 12, 4), ring))
        self.assertFalse(inside((1, 0, 1), ring))
        self.assertTrue(touch((1, 1, 1), (1, 6, 1), (1, 3, 1), (1, 6, 1)))
        self.assertFalse(touch((1, 1, 1), (1, 2, 1), (1, 3, 1), (1, 6, 1)))

    def test_j012(self):
        # Original integer centres in tenths of pixels. This can be checked
        # with the seven points printed in SPACING.md without an image library.
        s = [(3680, 2530), (4340, 2190), (4980, 1860), (5560, 1550)]
        l = [(3280, 3460), (3510, 4160), (3730, 4820)]

        def region(t):
            return allowed([s, l], t, 'perspective', (6490, 6190))

        self.assertEqual(first(region), 18)
        with (HERE.parent / 'evidence/spacing-check/traces.csv').open(encoding='utf8') as stream:
            trace = [
                (round(1000 * float(r['x'])), round(1000 * float(r['y'])), 100)
                for r in csv.DictReader(stream)
                if r['view'] == 'J012' and r['outline'] == 'readerB'
            ]
        self.assertTrue(contained(region(58), trace))
        self.assertFalse(contained(region(59), trace))
