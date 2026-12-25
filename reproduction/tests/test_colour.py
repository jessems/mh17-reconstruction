"""Tests for the July-first colour study. No optional packages required."""

import io
import shutil
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from field import check_colour as c


class ColourTable(unittest.TestCase):
    def test_diagonal_and_undersize(self):
        # Preserve the original scan numbers, even if the first dot falls out.
        self.assertEqual(c.cluster({(1, 1), (3, 3), (4, 4)}, 2), {2: {(3, 3), (4, 4)}})

    def test_distance_to_closest_pixel(self):
        strip = {(1, 0), (3, 0)}
        self.assertEqual(c.band(strip, [0, 0, 6, 1], [2, 2]), {(5, 0)})
        self.assertEqual(c.band(strip, [0, 0, 5, 1], [1, 2]), {(0, 0), (2, 0), (4, 0)})

    def test_reference_includes_ties(self):
        pixels = [(10, 20, 30), (10, 20, 29), (10, 20, 31)]
        ref = c.reference(pixels, 0.95)
        self.assertEqual(ref, ((10, 20, 30), 1.0))
        c.confirm(dict(distance=1, n=3, within=3), pixels, ref)

    def test_missing_or_corrupted_mask(self):
        source = HERE.parent / 'evidence/colour-check'
        with TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            folder = Path(temp)
            for p in source.glob('*.csv'):
                shutil.copyfile(p, folder / p.name)
            masks = c.audit(folder)
            self.assertEqual(len(masks), 12)
            self.assertEqual(sum(map(len, masks['base', 'both', 60].values())), 1173)
            path = folder / 'pixels.csv'
            rows = path.read_text().splitlines()
            path.write_text('\n'.join(rows + [rows[1]]) + '\n')
            with self.assertRaisesRegex(ValueError, 'overlap'):
                c.audit(folder)


if __name__ == '__main__':
    unittest.main()
