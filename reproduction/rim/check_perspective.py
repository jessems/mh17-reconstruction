"""Independently check the perspective results with integer arithmetic.

No solver, projective fitting code, NumPy or SciPy is used here. Optional
--images needs Pillow to read the three crop files before recalculating the
edge contours. Otherwise the proof starts at the rounded coordinates.
"""

from argparse import ArgumentParser
import csv
from fractions import Fraction
from hashlib import sha256
from itertools import permutations
import json
from math import exp, floor, fsum, gcd
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCALE = 100000  # 100 pixels in units of 1/1000 pixel


def require(test, message):
    if not test:
        raise ValueError('Perspective check failed at ' + message)


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def rows(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def image_values(frame, sigma, filelike=False):
    """Direct scalar convolution with half-sample reflection at the boundary."""
    from PIL import Image

    with Image.open(frame['copy'] if filelike else ROOT / frame['copy']) as image:
        image = image.convert('RGB')
        require(sha256(image.tobytes()).hexdigest() == frame['rgb_sha256'], 'native pixels')
        # Match the input definition of grey with Pillow. No other image
        # operations are shared with the main calculation.
        crop = image.crop(frame['search_ltrb']).convert('L')
        w, h = crop.size
        data = list(crop.tobytes())
    radius = int(4 * sigma + 0.5)
    offsets = range(-radius, radius + 1)
    values = [exp(-0.5 * (i / sigma) ** 2) for i in offsets]
    kernel = [k / fsum(values) for k in values]

    def reflect(i, n):
        j = i % (2 * n)
        return j if j < n else 2 * n - j - 1

    def smooth(row):
        return [
            fsum(row[reflect(i + j, len(row))] * k for k, j in zip(kernel, offsets))
            for i in range(len(row))
        ]

    horizontal = [smooth(data[i : i + w]) for i in range(0, w * h, w)]
    return [smooth(column) for column in zip(*horizontal)]


def edge_samples(columns, frame, threshold):
    """Flood fill in plain Python. Interpolate the upper boundary by column."""
    todo = {(i, j) for i, col in enumerate(columns) for j, value in enumerate(col) if value < threshold}
    winner = set()
    while todo:
        queue = [todo.pop()]
        for x, y in queue:
            for i in (x - 1, x, x + 1):
                for j in (y - 1, y, y + 1):
                    if (i, j) in todo:
                        queue.append((i, j))
                        todo.remove((i, j))
        if len(queue) > len(winner):
            winner = set(queue)
    left, top, _, _ = frame['search_ltrb']
    lo, hi = frame['upper_columns']
    first = {}
    for x, y in winner:
        if lo <= x + left <= hi:
            first[x] = min(first.get(x, y), y)
    curve = {}
    for x, y in sorted(first.items()):
        require(y > 0, 'unclipped edge')
        a, b = columns[x][y - 1 : y + 1]
        curve[x + left] = top + y - (threshold - b) / (a - b)

    def at(x):
        i = floor(x)
        return curve[i] if i == x else curve[i] + (x - i) * (curve[i + 1] - curve[i])

    a, b = frame['sample_columns']
    xx = [a + (b - a) * k / 8 for k in range(9)]
    return dict(
        edge=[[x * 1000, round(y * 1000)] for x, y in curve.items()],
        points=[[round(x * 1000), round(at(x) * 1000)] for x in xx],
    )


def observe(folder, data, images):
    spec = read(folder / 'design.json')
    views = spec['main']
    require(data['groups'] == spec.get('omit_groups', []), 'group selection')
    levels = data['levels']
    require(len(set(views)) == 3 and len(views) == 3, 'photo count')
    require(
        levels[0] == spec['reference_level'] and sorted(levels) == sorted(spec['levels']), 'cutoffs'
    )
    m = rows(folder / 'marks.csv')
    require(len(data['names']) == len(set(data['names'])) == 13, '13 centres')
    for view in views:
        by_name = {
            row['id']: [round(1000 * float(row[k])) for k in ('x', 'y')]
            for row in m
            if row['view'] == view
        }
        require([by_name[k] for k in data['names']] == data['controls'][view], 'centre readings')
        frame = spec['frames'][view]
        gray = image_values(frame, spec['sigma_px']) if images else None
        for cutoff in levels:
            curve = data['curves'][str(cutoff)][view]
            require(len(curve['points']) == 9 and len(curve['edge']) >= 2, 'curve size')
            require(
                all(type(n) is int for key in ('points', 'edge') for pt in curve[key] for n in pt),
                'curve units',
            )
            if images:
                require(edge_samples(gray, frame, cutoff) == curve, view + ' contour ' + str(cutoff))
    return views


def weighted(cert, a, b, origin, t, ps=None, curve=None, spans=None):
    """Sum valid inequalities. A centre index names one of its four bounds.

    A curve constraint [station,nx,ny] names a supporting line of the allowed
    portion of that curve. An arbitrary normal works. Check the furthest
    vertex directly, then enlarge its dot product by the allowed box.
    """
    denominator, terms = cert
    require(type(denominator) is int and denominator > 0 and terms, 'weight denominator')
    X = [0, 0, 0]
    Y = [0, 0, 0]
    Z = [0, 0, 0]
    for source, weight in terms:
        require(type(weight) is int and weight > 0, 'nonnegative combination')
        if type(source) is int:
            require(0 <= source < 4 * len(a), 'centre bound index')
            i, side = divmod(source, 4)
            nx, ny = [(1, 0), (-1, 0), (0, 1), (0, -1)][side]
            point = a[i]
            high = nx * b[i][0] + ny * b[i][1] + t
        else:
            i, nx, ny = source
            require(
                ps is not None
                and all(type(z) is int for z in source)
                and 0 <= i < len(ps)
                and (nx or ny),
                'curve normal',
            )
            point = ps[i]
            left, r = spans[i]
            high = max(nx * x + ny * y for x, y in curve[left : r + 1]) + t * (abs(nx) + abs(ny))
        vector = (point[0] - origin[0], point[1] - origin[1], 1)
        for j, z in enumerate(vector):
            X[j] += weight * nx * z
            Y[j] += weight * ny * z
            Z[j] += weight * high * z
    return X, Y, Z, denominator


def impossible(proof, a, b, t, ps=None, curve=None, spans=None):
    """Each split is exhaustive. Reject a proof that omits even one interval."""
    if ps is not None and spans is None:
        spans = [(0, len(curve) - 1)] * len(ps)
    if len(proof) == 2:
        x, y, z, _ = weighted(proof, a, b, a[0], t, ps, curve, spans)
        require(x == y == [0, 0, 0] and z[:2] == [0, 0] and z[2] < 0, 'strict contradiction')
        return 1
    i, mid, left, right = proof
    require(spans is not None and 0 <= i < len(spans), 'split station')
    lo, hi = spans[i]
    require(type(mid) is int and lo < mid < hi, 'split covers both halves')
    return sum(
        impossible(node, a, b, t, ps, curve, spans[:i] + [sub] + spans[i + 1 :])
        for node, sub in [(left, (lo, mid)), (right, (mid, hi))]
    )


def station_bound(a, b, q, curve, t, directions, limits, certs):
    for (u, v), cap, cert in zip(directions, limits, certs, strict=True):
        x, y, z, d = weighted(cert, a, b, q, t)
        require(x == [0, 0, d * u] and y == [0, 0, d * v] and z[:2] == [0, 0], 'projection identity')
        require(type(cap) is int and (cap - 1) * d < z[2] <= cap * d, 'outward rounding')

    # A point of the segment lies on or above the smaller endpoint projection.
    # Dividing by |nx|+|ny| gives a bound in the same per-coordinate norm.
    def one(p, q):
        return max(
            [0]
            + [
                (min(x * p[0] + y * p[1], x * q[0] + y * q[1]) - cap) // (abs(x) + abs(y))
                for (x, y), cap in zip(directions, limits)
            ]
        )

    return min(one(p, q) for p, q in zip(curve, curve[1:]))


def project(H, origin, point):
    require(all(type(x) is int for x in H), 'integer map')
    a, b, c, d, e, f, g, h, i = H
    require(
        a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g) > 0, 'nondegenerate example'
    )
    x, y = point[0] - origin[0], point[1] - origin[1]
    U, V, W = [r * x + s * y + j * SCALE for r, s, j in (H[:3], H[3:6], H[6:])]
    require(W > 0, 'front of camera')
    return U * SCALE, V * SCALE, W


def distance(p, curve):
    """Exact square radius for a point to reach at least one line segment.

    Grow the segment by a square. The enclosing sides have normals horizontal,
    vertical or perpendicular to the segment. Test all three intervals.
    """
    u, v, w = p

    def segment(x, y, X, Y):
        horizontal = max(0, min(x, X) * w - u, u - max(x, X) * w)
        vertical = max(0, min(y, Y) * w - v, v - max(y, Y) * w)
        dx, dy = X - x, Y - y
        perp = abs(dx * (v - w * y) - dy * (u - w * x))
        return max(Fraction(max(horizontal, vertical), w), Fraction(perp, w * (abs(dx) + abs(dy))))

    return min(segment(*a, *b) for a, b in zip(curve, curve[1:]))


def attained(example, a, b, ps, curve, t, joint):
    H = example['H']
    centres = 0
    for p, q in zip(a, b, strict=True):
        x, y, w = project(H, a[0], p)
        centres = max(centres, Fraction(max(abs(x - q[0] * w), abs(y - q[1] * w)), w))
    errors = [distance(project(H, a[0], p), curve) for p in ps]
    require(centres <= t and (not joint or max(errors) <= t), 'claimed upper bound')
    for field, exact in [('control_px', centres), ('edge_px', max(errors))]:
        require(abs(float(exact) / 1000 - example[field]) < 0.00000051, 'rounded witness error')


def verify(out, folder=HERE, images=False):
    data = read(out / 'envelopes.json')
    proofs = read(out / 'certificates.json')
    views = observe(folder, data, images)
    normals = [[x, y] for x in range(-2, 3) for y in range(-2, 3) if gcd(x, y) == 1]
    require(normals == data['directions'], '16 projection directions')
    tests = leaves = stations = 0
    trial_rows = rows(out / 'trials.csv')
    swap_rows = rows(out / 'swaps.csv')
    swaps = 0
    main_rows = rows(out / 'pairs.csv')
    station_rows = rows(out / 'stations.csv')
    require(len(data['pairs']) == len(proofs) == len(main_rows) == 6, 'six ordered pairs')
    for k, (v, w) in enumerate(permutations(views, 2)):
        pair, proof = data['pairs'][k], proofs[k]
        require((v, w) == (pair['start'], pair['held']) == (proof['start'], proof['held']), 'pair')
        cases = [(lv, None, False) for lv in data['levels']] + [
            (data['levels'][0], name, solo) for solo in (False, True) for name in data['names']
        ]
        cases.extend((data['levels'][0], ' '.join(group['marks']), False) for group in data['groups'])
        for j, ((level, drop, solo), item, cert) in enumerate(
            zip(cases, pair['cases'], proof['trials'], strict=True)
        ):
            require(
                (level, drop, solo) == (item['level'], item['omit'], item['solo']), 'challenged input'
            )
            a, b = [
                [
                    p
                    for name, p in zip(data['names'], data['controls'][key], strict=True)
                    if name not in (drop or '').split()
                ]
                for key in (v, w)
            ]
            curves = data['curves'][str(level)]
            ps = curves[v]['points']
            if solo:
                ps = [ps[4]]
            curve = curves[w]['edge']
            t, u = item['base'], item['full']
            require(
                type(t) is int and type(u) is int and 0 < t <= u and t % 100 == u % 100 == 0, '0.1 grid'
            )
            leaves += impossible(cert['controls'], a, b, t - 100)
            attained(item['plain'], a, b, ps, curve, t, False)
            if u > t:
                leaves += impossible(cert['edge'], a, b, u - 100, ps, curve)
            attained(item['joint'], a, b, ps, curve, u, True)
            row = trial_rows[tests]
            require(
                [row[f] for f in ('start', 'held', 'level', 'omit')] == [v, w, str(level), drop or ''],
                'table IDs',
            )
            for f, exact in [('centres_px', t), ('with_edge_px', u), ('extra_px', u - t)]:
                require(Fraction(row[f]) * 1000 == exact, 'tabulated threshold')
            require(int(row['stations']) == len(ps), 'station count')
            if solo:
                r = swap_rows[swaps]
                ref = pair['cases'][0]['base']
                require(
                    (r['start'], r['held'], r['omit']) == (v, w, drop)
                    and [
                        Fraction(r[f]) * 1000
                        for f in ('thirteen_marks_px', 'twelve_and_one_px', 'extra_px')
                    ]
                    == [ref, u, u - ref],
                    'one-for-one comparison',
                )
                swaps += 1
            tests += 1
            if j:
                continue
            primary = main_rows[k]
            require(all(primary[f] == row[f] for f in row), 'summary row')
            for f, g in [('joint_mark_max', 'control_px'), ('joint_edge_max', 'edge_px')]:
                require(float(primary[f]) == item['joint'][g], 'summary joint maximum')
            for i, (q, sides, limit, weights) in enumerate(
                zip(ps, pair['limits'], pair['bounds'], proof['supports'], strict=True)
            ):
                require(
                    station_bound(a, b, q, curve, t, normals, sides, weights) == limit,
                    'edge lower bound',
                )
                r = station_rows[stations]
                require(
                    [r[f] for f in ('start', 'held', 'index')] == [v, w, str(i)]
                    and [Fraction(r[f]) * 1000 for f in ('x', 'y', 'lower_bound_px')] == q + [limit]
                    and r['excluded'] == str(limit > t),
                    'tabulated station',
                )
                stations += 1
            require(
                Fraction(primary['median_lower_px']) * 1000 == median(pair['bounds'])
                and int(primary['excluded']) == sum(value > t for value in pair['bounds']),
                'summary bounds',
            )
    require(
        len(trial_rows) == tests and len(station_rows) == stations and len(swap_rows) == swaps,
        'row counts',
    )
    print(
        f'Checked {tests} trials, {2 * tests} attainable maps, {leaves} contradiction sums '
        f'and {stations * len(normals)} supporting lines.'
    )


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('directory', type=Path)
    parser.add_argument('--readings', type=Path, default=HERE)
    parser.add_argument('--images', action='store_true')
    args = parser.parse_args()
    try:
        verify(args.directory, args.readings, args.images)
    except (ValueError, KeyError, IndexError, TypeError, OSError) as exc:
        parser.exit(1, str(exc) + '\n')
