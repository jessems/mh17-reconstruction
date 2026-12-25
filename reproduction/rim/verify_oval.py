"""Check saved candidate scores directly with scalar arithmetic.

This checks contrast at each selected position and conversion to image units.
It does not rerun the full search for maxima or validate landmark identity.
"""

from base64 import b64decode
from io import BytesIO
import json
from math import sin, cos, radians, pi, floor, hypot
from PIL import Image
from centres import TILES, rows
from .check_perspective import image_values, require


def score(gray, r):
    x, y = [float(r[key]) for key in ('x', 'y')]
    a, b = [float(r[key]) for key in ('radius_a', 'radius_b')]
    deg = radians(float(r['angle']))

    def sample(x, y):
        i, j = floor(x), floor(y)
        return sum(
            (1 - abs(x - u)) * (1 - abs(y - v)) * gray[u][v] for u in (i, i + 1) for v in (j, j + 1)
        )

    scores = []
    for k in range(24):
        u, v = cos(k * pi / 12), sin(k * pi / 12)
        px = x + a * u * cos(deg) - b * v * sin(deg)
        py = y + a * u * sin(deg) + b * v * cos(deg)
        # A perpendicular to the ellipse tangent.
        dx = b * u * cos(deg) - a * v * sin(deg)
        dy = b * u * sin(deg) + a * v * cos(deg)
        scale = 1.5 / hypot(dx, dy)
        scores.append(
            abs(sample(px + scale * dx, py + scale * dy) - sample(px - scale * dx, py - scale * dy))
        )
    return sum(min(20, x, y) for x, y in zip(scores[:12], scores[12:])) / 12


def check_scores(folder):
    tiles = json.loads(TILES.read_text(encoding='utf8'))
    ellipses = rows(folder / 'ellipses.csv')
    ovals = rows(folder / 'oval.csv')
    mid = rows(folder / 'midpoint.csv')
    for tile, shape, r, blank in zip(tiles, ellipses, ovals, mid, strict=True):
        require(tile['tile'] == r['tile'] == shape['tile'] == blank['tile'], 'tile ID')
        require((shape['x'], shape['y']) == (r['x'], r['y']), 'ellipse positions')
        require(float(blank['x']) == float(blank['y']) == (tile['side'] - 1) / 2, 'centre of crop')
        with Image.open(BytesIO(b64decode(tile['png']))) as image:
            values = image_values(
                dict(
                    copy=BytesIO(b64decode(tile['png'])),
                    rgb_sha256=tile['rgb_sha256'],
                    search_ltrb=(0, 0, image.width, image.height),
                ),
                1.0,
                filelike=True,
            )
        require(abs(score(values, shape) - float(shape['score'])) < 1e-6, 'contrast ' + r['tile'])
    print('Checked the chosen oval scores in all', len(tiles), 'crops.')
