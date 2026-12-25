"""Check the main result by a different calculation.

This file intentionally imports no functions from measure.py or SciPy.
The data flow here starts at the photographs and coordinates. Only after
measuring do we compare against any published numbers or the first program.
"""

from fractions import Fraction
import csv
import json
from math import floor
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


def ensure(condition, message):
    if not condition:
        raise ValueError(message)


def groups(image, design):
    x0, y0, x1, y1 = design['box']
    waiting = set()
    for y in range(y0, y1):
        for x in range(x0, x1):
            r, g, b = image.getpixel((x, y))
            if g - r >= design['green'] and g - b >= design['green']:
                waiting.add((x, y))
    found = []
    while waiting:
        group = {waiting.pop()}
        frontier = list(group)
        while frontier:
            x, y = frontier.pop()
            for i in range(x - 1, x + 2):
                for j in range(y - 1, y + 2):
                    if (i, j) in waiting:
                        waiting.remove((i, j))
                        group.add((i, j))
                        frontier.append((i, j))
        if len(group) >= design['area']:
            found.append(group)
    return sorted(found, key=lambda g: sum(x for x, _ in g) / len(g))


def mapping(view, rows):
    """Algebraic start in centred coordinates, then analytic Gauss-Newton."""
    p = np.array(
        [
            [float(row[k]) for k in ('Bx', 'By', view + 'x', view + 'y')]
            for row in rows
            if row['role'] == 'fit'
        ]
    )
    centre = p.mean(axis=0)
    scaled = (p - centre) / 100
    xy = np.c_[scaled[:, :2], np.ones(len(p))]
    zero = np.zeros_like(xy)
    u, v = scaled[:, 2:].T

    def jac(a, b):
        left = np.c_[xy, zero, -xy[:, :2] * a[:, None]]
        right = np.c_[zero, xy, -xy[:, :2] * b[:, None]]
        return np.vstack((left, right))

    theta = np.linalg.lstsq(jac(u, v), np.r_[u, v], rcond=None)[0]
    for _ in range(30):
        denominator = 1 + xy[:, :2] @ theta[6:]
        a = xy @ theta[:3] / denominator
        b = xy @ theta[3:6] / denominator
        derivative = jac(a, b) / np.tile(denominator, 2)[:, None]
        delta = np.linalg.lstsq(derivative, np.r_[u - a, v - b], rcond=None)[0]
        theta += delta
        if np.linalg.norm(delta) < 1e-13:
            break
    else:
        raise ValueError('Second fit failed to converge')

    def at(x, y):
        x, y = (x - centre[0]) / 100, (y - centre[1]) / 100
        a, b, c, d, e, f, g, h = theta
        scale = 100 / (1 + g * x + h * y)
        return centre[2] + scale * (a * x + b * y + c), centre[3] + scale * (d * x + e * y + f)

    return at


def weighted_sum(photo, x, y):
    ix, iy = floor(x), floor(y)

    def sample(x, y):
        r, g, b = photo.getpixel((x, y))
        return 299 * r + 587 * g + 114 * b

    top = (ix + 1 - x) * sample(ix, iy) + (x - ix) * sample(ix + 1, iy)
    bottom = (ix + 1 - x) * sample(ix, iy + 1) + (x - ix) * sample(ix + 1, iy + 1)
    return (iy + 1 - y) * top + (y - iy) * bottom


def dark(photo, x, y, cutoff):
    return weighted_sum(photo, x, y) < 1000 * cutoff


def read_csv(path):
    with path.open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def verify(paths, out, readings=HERE):
    design = json.loads((readings / 'design.json').read_text(encoding='utf8'))
    inputs = read_csv(readings / 'anchors.csv')
    x0, y0, x1, y1 = design['box']
    with Image.open(paths['B']) as b:
        parts = groups(b.convert('RGB'), design)
    ensure(len(parts) == 3, 'Different number of colour components')
    masks, mappings = [], {}
    for view in ('C', 'J'):
        at = mappings[view] = mapping(view, inputs)
        with Image.open(paths[view]) as source:
            rgb = source.convert('RGB')
            masks.append(
                {
                    (x, y)
                    for x in range(x0, x1)
                    for y in range(y0, y1)
                    if dark(rgb, *at(x, y), design['dark'])
                }
            )

    def hits(dx, dy):
        return [sum((x + dx, y + dy) in m for x, y in part) for m in masks for part in parts]

    areas = [len(p) for p in parts]
    widths = set.union(*parts)
    xs, ys = zip(*widths)
    dxs = range(x0 - min(xs), x1 - max(xs))
    dys = range(y0 - min(ys), y1 - max(ys))
    totals = {(dx, dy): hits(dx, dy) for dx in dxs for dy in dys}
    scores = {d: min(Fraction(n, denom) for n, denom in zip(ns, areas * 2)) for d, ns in totals.items()}
    at_least = {d for d, s in scores.items() if s >= scores[0, 0]}
    far = {d for d in totals if d[0] ** 2 + d[1] ** 2 >= design['far'] ** 2}

    # Compare with the outputs only now. Check every translation and the
    # predicted positions of all five unused control marks, including misses.
    rows = read_csv(out / 'translations.csv')
    ensure(len(rows) == len(totals), 'Number of placements changed')
    seen = set()
    for row in rows:
        d = int(row['dx']), int(row['dy'])
        ensure(d in totals and d not in seen, f'Unexpected placement {d}')
        seen.add(d)
        ensure(abs(float(row['score']) - float(scores[d])) < 1e-6, f'Score changed at {d}')
        for key, count, denom in zip(list(row)[3:], totals[d], areas * 2):
            ensure(abs(float(row[key]) - count / denom) < 1e-6, f'Share changed for {key} at {d}')
    for row in read_csv(out / 'alignment.csv'):
        if row['fit'] != 'base':
            continue
        src = next(r for r in inputs if r['id'] == row['id'])
        x, y = mappings[row['photo']](float(src['Bx']), float(src['By']))
        ensure(
            abs(x - float(row['predictedX'])) < 0.001 and abs(y - float(row['predictedY'])) < 0.001,
            'Analytic mapping differs by more than 0.001 pixel',
        )
    actual = dict(
        areas=areas,
        hits=totals[0, 0],
        placements=len(totals),
        atLeast=len(at_least),
        far=len(far),
        farAtLeast=len(at_least & far),
    )
    expected = json.loads((HERE / 'expected.json').read_text(encoding='utf8'))
    ensure(actual == expected, f'Changed reference result. Measured {actual}, expected {expected}')
    print(f'Second implementation agrees on all {len(seen)} translations and six shares per placement.')
