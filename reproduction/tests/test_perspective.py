"""Small checks on the perspective certificates, using only standard Python."""

from fractions import Fraction
from pathlib import Path
import sys
import unittest

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from rim import check_perspective as check


class Perspective(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = HERE.parent / 'evidence/perspective-check'
        cls.model = check.read(data / 'envelopes.json')
        cls.proof = check.read(data / 'certificates.json')[3]
        cls.trial = cls.model['pairs'][3]['cases'][0]
        cls.a = cls.model['controls']['J012']
        cls.b = cls.model['controls']['J015']
        cls.ps = cls.model['curves']['90']['J012']['points']
        cls.curve = cls.model['curves']['90']['J015']['edge']

    def test_square_radius(self):
        self.assertEqual(check.distance((2, 2, 1), [[0, 0], [4, 4]]), 0)
        self.assertEqual(check.distance((0, 1, 1), [[0, 0], [2, 2]]), Fraction(1, 2))
        self.assertEqual(check.distance((3, 7, 2), [[1, 1], [1, 2]]), Fraction(3, 2))
        self.assertEqual(check.distance((100, 0, 1), [[0, 0], [2, 2], [100, 0]]), 0)

    def test_changed_proof(self):
        lower = self.proof['trials'][0]['controls']
        check.impossible(lower, self.a, self.b, self.trial['base'] - 100)
        with self.assertRaisesRegex(ValueError, 'strict contradiction'):
            check.impossible(lower, self.a, self.b, self.trial['base'])
        invalid = [lower[0], lower[1][1:]]
        with self.assertRaisesRegex(ValueError, 'strict contradiction'):
            check.impossible(invalid, self.a, self.b, self.trial['base'] - 100)

    def test_missing_segments(self):
        proof = self.proof['trials'][0]['edge']
        check.impossible(proof, self.a, self.b, self.trial['full'] - 100, self.ps, self.curve)
        # Inserting a split at the final vertex would leave an empty interval.
        bad = [1, len(self.curve) - 1, proof, proof]
        with self.assertRaisesRegex(ValueError, 'split covers'):
            check.impossible(bad, self.a, self.b, self.trial['full'] - 100, self.ps, self.curve)

    def test_example_and_limits(self):
        check.attained(
            self.trial['joint'], self.a, self.b, self.ps, self.curve, self.trial['full'], True
        )
        with self.assertRaisesRegex(ValueError, 'upper bound'):
            check.attained(
                self.trial['joint'], self.a, self.b, self.ps, self.curve, self.trial['full'] - 100, True
            )
        caps = self.model['pairs'][3]['limits'][4]

        def bound(limits):
            return check.station_bound(
                self.a,
                self.b,
                self.ps[4],
                self.curve,
                self.trial['base'],
                self.model['directions'],
                limits,
                self.proof['supports'][4],
            )

        self.assertEqual(bound(caps), 12609)
        with self.assertRaisesRegex(ValueError, 'rounding'):
            bound([caps[0] - 1, *caps[1:]])


if __name__ == '__main__':
    unittest.main()
