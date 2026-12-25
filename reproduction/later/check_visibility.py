"""Independent depth check by exact integer elimination on the published matrices.

python -S reproduction/later/check_visibility.py evidence/later-check
This calculation needs no vision library, floating point solver or mesh.
"""

import argparse
import csv
from fractions import Fraction
import json
from pathlib import Path


def read_table(path):
    with path.open(encoding='utf8') as stream:
        return list(csv.DictReader(stream))


def require(claim, what):
    if not claim:
        raise ValueError(what)


def close(a, b, tol=2e-8):
    require(abs(float(a) - float(b)) < tol, f'Inconsistent sightline calculation ({a}, {b})')


def backproject(camera, rect, allow):
    # Each vector is one homogeneous inequality with left hand side >= 0.
    # Multiply by two so half-pixel edges give integer coefficients.
    require(
        len(camera) == 3 and all(len(row) == 4 and all(type(k) is int for k in row) for row in camera),
        'Expected three integer projection rows',
    )
    require(Fraction(allow) >= 0, 'Negative allowance')
    extra = 2 * Fraction(allow) + 1
    require(extra.denominator == 1, 'Use a whole number of half pixels')
    h = []
    for k in (0, 1):
        low = 2 * rect[k] - int(extra)
        high = 2 * rect[k + 2] + int(extra)
        h.append(tuple(2 * a - low * z for a, z in zip(camera[k], camera[2])))
        h.append(tuple(high * z - 2 * a for a, z in zip(camera[k], camera[2])))
    return h


def remove_first(rows):
    # Fourier–Motzkin elimination. Each lower bound on the first variable
    # has to be <= each upper bound. Preserve inequalities independent of it.
    up, down, rest = [], [], []
    for r in rows:
        if r[0] > 0:
            up.append(r)
        elif r[0] < 0:
            down.append(r)
        else:
            rest.append(r[1:])
    for a in up:
        for b in down:
            rest.append(tuple(a[0] * y - b[0] * x for x, y in zip(a[1:], b[1:])))
    return rest


def interval(rows):
    low = high = None
    for slope, constant in remove_first(remove_first(rows)):
        if slope == 0:
            if constant < 0:
                return None
        elif slope > 0:
            if low is None or -constant * low[1] > low[0] * slope:
                low = (-constant, slope)
        else:
            if high is None or constant * high[1] < high[0] * (-slope):
                high = (constant, -slope)
        if low and high and low[0] * high[1] > high[0] * low[1]:
            return None
    require(low is not None and high is not None, 'Unbounded viewing region')
    return Fraction(*low), Fraction(*high)


def spans(left, right):
    accepted = []
    for a in left:
        for b in right:
            z = interval(a + b)
            if z is not None:
                accepted.append(z)
    result = []
    for low, high in sorted(accepted):
        if result and result[-1][1] >= low:
            result[-1][1] = max(high, result[-1][1])
        else:
            result.append([low, high])
    return len(accepted), result


def check_point(row, mats, parts):
    pos = [float(row[n]) for n in 'XYZ'] + [1.0]
    close(row['furthest'], pos[2])
    for i, key in enumerate(('early', row['shift'])):
        camera = mats[key]
        index = int(row['first_run' if i == 0 else 'second_run'])
        require(0 <= index < len(parts[i]), 'Invalid strip index')
        a = parts[i][index]
        allowance = 0.5 + float(row['early_allow' if i == 0 else 'late_allow'])
        projected = [sum(v * k for v, k in zip(pos, r)) for r in camera]
        require(projected[2] > 0, 'Point behind the camera')
        for j, col in enumerate(('x', 'y')):
            u = projected[j] / projected[2]
            close(row[col + str(15 + i)], u, 2e-6)
            require(
                a[j] - allowance - 2e-6 <= u <= a[2 + j] + allowance + 2e-6,
                'Point outside a permitted strip',
            )


def pixels(region):
    result = set()
    for l0, y, last, y2 in region:
        require(y == y2 and l0 <= last, 'Invalid pixel strip')
        for x in range(l0, last + 1):
            require((x, y) not in result, 'Duplicate mask pixel')
            result.add((x, y))
    return result


def check(out, full=False):
    data = json.loads((out / 'slot-models.json').read_text(encoding='utf8'))
    cases = read_table(out / 'slot-bounds.csv')
    saved = read_table(out / 'slot-intervals.csv')
    masks = data['masks']
    sizes = {k: tuple(len(pixels(f)) for f in both) for k, both in masks.items()}
    # Compare the J016 masks against the independently recounted native pixels.
    rgb = read_table(out / 'pixels.csv')
    green = {(int(r['x']), int(r['y'])) for r in rgb if r['channel'] == 'green'}
    right = pixels(masks['green'][1])
    lower = pixels(masks['lower-control'][1])
    require(right.isdisjoint(lower) and right | lower == green, 'Different later green pixels')
    require(masks['green'][0] == masks['lower-control'][0], 'Control changed the early input')
    all_entries = set()
    verified = points = checks = 0
    used = 0
    for row in cases:
        name = row['test']
        selection = row['selection']
        p = masks[selection]
        mat = data['cameras'][name]
        shift = row['shift']
        label = (shift, selection, row['early_allow'], row['late_allow'])
        require((name, label) not in all_entries, 'Repeated test')
        all_entries.add((name, label))
        require((int(row['early_px']), int(row['late_px'])) == sizes[selection], 'Mask size differs')
        require(len(p[0]) * len(p[1]) == int(row['pairs']), 'Pair count differs')
        require(
            bool(row['furthest']) == (int(row['feasible']) > 0), 'Missing or spurious extreme point'
        )
        if row['furthest']:
            check_point(row, mat, p)
            points += 1
        if not full and name != 'main':
            continue
        one = [backproject(mat['early'], r, row['early_allow']) for r in p[0]]
        two = [backproject(mat[shift], r, row['late_allow']) for r in p[1]]
        n, depths = spans(one, two)
        close(n, row['feasible'])
        close(len(depths), row['intervals'])
        if depths:
            close(depths[0][0], row['nearest'])
            close(depths[-1][1], row['furthest'])
        else:
            require(not row['furthest'] and not row['nearest'], 'Spurious range')
        for d, key in [(0, 'at_zero'), (1, 'at_one')]:
            close(any(a <= d <= b for a, b in depths), row[key])
        if name == 'main':
            keep = [
                e
                for e in saved
                if tuple(e[k] for k in ('shift', 'selection', 'early_allow', 'late_allow')) == label
            ]
            for (lo, hi), item in zip(depths, keep, strict=True):
                close(lo, item['nearest'])
                close(hi, item['furthest'])
                used += 1
        verified += 1
        checks += len(one) * len(two)
    require(len(saved) == used and len(all_entries) == 416, 'Unexpected sweep of viewing tests')
    print(
        'Checked',
        points,
        'furthest points. Exact elimination verified',
        checks,
        'strip pairs across',
        verified,
        'settings.',
    )


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument(
        '--full', action='store_true', help='Recompute every sensitivity row by integer elimination'
    )
    args = parser.parse_args()
    check(args.output, args.full)
