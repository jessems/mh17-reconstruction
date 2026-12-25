"""A second calculation for the spacing test.

Keep all eight original unknowns. Solve directly with linear programs,
independently of the interval elimination and exact clipping used to publish
the tables. Use a separate flood fill for each reported dark span.
"""

import csv
import json
from collections import defaultdict
from math import dist, hypot

import numpy as np
from field.check_colour import cluster
from scipy.optimize import linprog


def check(valid, key):
    if not valid:
        raise ValueError('Spacing check failed at ' + str(key))


def read(folder, name):
    with (folder / (name + '.csv')).open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def within(x, y, tol=1e-6):
    check(abs(float(x) - float(y)) < tol, (x, y))


def lp(series, shape, model, t, steps=(1, 1), edge=None, goal=(0, 0)):
    # Pixel units. Each row uses a projected step of length one in index space.
    # The intercept is shared. The last variable indexes a segment if needed.
    var = 2 + 3 * len(series) + (1 if edge is not None else 0)
    bounds = [(0, q - 1) for q in shape]
    inequalities = []
    rhs = []
    for n, seq in enumerate(series):
        start = steps[n]
        bounds.extend(
            [(None, None)] * 2
            + ([(0, 0)] if model == 'affine' else [(-0.999 / (start + len(seq) - 1), None)])
        )
        for j, p in enumerate(seq):
            position = start + j
            for axis in range(2):
                for sign in (-1, 1):
                    row = [0.0] * var
                    b = sign * p[axis] + t
                    row[axis] = sign
                    row[2 + 3 * n + axis] = sign * position
                    row[4 + 3 * n] = -b * position
                    inequalities.append(row)
                    rhs.append(b)
    equal = None
    pos = None
    if edge is not None:
        a, b = edge
        bounds.append((0, 1))
        equal = np.zeros((2, var))
        equal[0, 0] = equal[1, 1] = 1
        equal[:, -1] = np.array(a) - b
        pos = a
    result = linprog(
        [-goal[0], -goal[1]] + [0] * (var - 2), inequalities, rhs, equal, pos, bounds, method='highs-ds'
    )
    if result.status == 2:
        return None
    if not result.success:
        raise ValueError('No answer from second solver ' + result.message)
    return result.x[:2]


def is_inside(point, poly):
    # Count crossings of a vertical half-line. Touching a segment fails the
    # separate segment-feasibility check, regardless of this winding result.
    x, y = point
    hits = 0
    for (u, v), (a, b) in zip(poly, poly[1:] + poly[:1]):
        if min(u, a) <= x < max(u, a):
            hits += int(v + (b - v) * (x - u) / (a - u) > y)
    return hits % 2 == 1


def check_enclosure(poly, lines, size, model, allowance):
    """Compare the displayed polygon to the LP along all edge normals."""
    normals = [(1, 0), (-1, 0), (0, 1), (0, -1)]
    for a, b in zip(poly, poly[1:] + poly[:1]):
        v = b[1] - a[1], a[0] - b[0]
        if hypot(*v) > 1e-6:
            normals.append(np.array(v) / hypot(*v))
            if len(poly) == 2:
                normals.append(-normals[-1])
    for normal in normals:
        q = lp(lines, size, model, allowance, goal=normal)
        check(q is not None, 'missing solution')
        within(np.dot(q, normal), max(np.dot(p, normal) for p in poly), 0.0001)


def verify_areas(out, images, coordinates):
    curves = defaultdict(lambda: defaultdict(list))
    points = defaultdict(list)
    for row in read(out, 'traces'):
        curves[row['view']][row['outline']].append([float(row['x']), float(row['y'])])

    def key(r):
        return r['view'], r['reading'], r['model']

    for row in read(out, 'areas'):
        points[key(row), float(row['allowance'])].append([float(row['x']), float(row['y'])])

    def lines_for(k):
        pts = coordinates[k[:2]]
        return [[pts[f'{name}{i}'] for i in range(1, n + 1)] for name, n in [('s', 4), ('l', 3)]]

    def minimum(series, size, m, t, steps=(1, 1)):
        check(lp(series, size, m, t, steps) is not None, 'no fit at ' + str(t))
        if t > 0:
            check(lp(series, size, m, t - 0.1, steps) is None, 'earlier fit at ' + str(t - 0.1))

    trials = read(out, 'steps')
    settings = defaultdict(dict)
    for r in trials:
        k = key(r)
        step = float(r['steps_s']), float(r['steps_l'])
        check(step not in settings[k], 'repeated phase alternative')
        t = float(r['minimum'])
        minimum(lines_for(k), images[k[0]].size, k[2], t, step)
        settings[k][step] = t
    examined = set()
    for r in read(out, 'examples'):
        k = key(r)
        t = float(r['allowance'])
        check((k, t) not in examined, 'duplicate region')
        examined.add((k, t))
        x, y = float(r['x']), float(r['y'])
        within(x, np.mean(points[k, t], axis=0)[0])
        within(y, np.mean(points[k, t], axis=0)[1])
        for name, row in zip('sl', lines_for(k)):
            dx, dy, g = [float(r[name + a]) for a in 'xyg']
            if k[2] == 'affine':
                within(g, 0)
            for i, (u, v) in enumerate(row, 1):
                d = 1 + g * i
                check(d >= 0.000999, 'invalid denominator')
                check(
                    max(abs((x + i * dx) / d - u), abs((y + i * dy) / d - v)) <= t + 0.00002,
                    'example error',
                )
    check(examined == set(points), 'unpaired envelope')
    runs = read(out, 'common')
    check(len(runs) == len(settings) == len(images) * 2 + 12, 'row family count')
    for r in runs:
        k = key(r)
        view, method, model = k
        rows = lines_for(k)
        size = images[view].size
        start = float(r['minimum'])
        for row, name in zip(rows, 'sl'):
            minimum([row], size, model, float(r[name + '_min']))
        alternatives = settings[k].copy()
        check(len(alternatives) == 16 and alternatives.pop((1, 1)) == start, 'missing step choices')
        within(min(alternatives.values()), r['next_best'])
        within(sum(q <= start for q in alternatives.values()), r['alternatives_at_least_as_good'])
        budgets = {start, float(r['display_max'])}
        check(
            {t for case, t in examined if case == k}
            == {i / 10 for i in range(round(start * 10), round(float(r['display_max']) * 10) + 1)},
            'missing display step',
        )
        stop = []
        for label, boundary in curves[view].items():
            change = float(r[label])
            stop.append(change)
            for t in (round(change - 0.1, 1), change):
                if t < start:
                    continue
                budgets.add(t)
                chosen = lp(rows, size, model, t)
                # A convex feasible set that includes an interior point
                # can escape a simple polygon only by intersecting its edge.
                outside = not is_inside(chosen, boundary) or any(
                    lp(rows, size, model, t, edge=segment) is not None
                    for segment in zip(boundary, boundary[1:] + boundary[:1])
                )
                check(outside == (t >= change), (k, label, t))
        if stop:
            within(min(stop), r['earliest_exit'])
        for t in budgets:
            check_enclosure(points[k, t], rows, size, model, t)
        x, y = np.mean(points[k, start], axis=0)
        within(x, r['x'])
        within(y, r['y'])
        within(images[view].convert('L').getpixel((round(x), round(y))), r['grey'])
    for r in read(out, 'forecasts'):
        names = coordinates[r['view'], r['reading']]
        a, b = r['start'], r['end']
        signs = 1 if b > a else -1
        given = [names[a[0] + str(int(a[1]) + signs * j)] for j in range(3)]
        guess = np.linalg.lstsq(np.c_[np.ones(3), [1, 2, 3]], given, rcond=None)[0][0]
        within(guess[0], r['x'])
        within(guess[1], r['y'])
        if r['hidden'] != 'next':
            within(dist(guess, names[r['hidden']]), r['miss_px'])
        elif curves[r['view']]:
            within(sum(is_inside(guess, c) for c in curves[r['view']].values()), r['inside_of_three'])
    print(
        'Verified',
        len(trials),
        'minimum allowances and',
        len(points),
        'displayed examples, including boundary contacts.',
    )


def strictly_in(x, y, poly):
    # Vertical crossing test in integer units, with a separate boundary test.
    x, y = 1000 * x, 1000 * y
    crossings = 0
    for (a, b), (u, v) in zip(poly, poly[1:] + poly[:1]):
        if not min(a, u) <= x <= max(a, u):
            continue
        d = (u - a) * (y - b) - (v - b) * (x - a)
        if d == 0 and min(b, v) <= y <= max(b, v):
            return False
        if x < max(a, u) and d * (u - a) > 0:
            crossings += 1
    return bool(crossings % 2)


def verify_spans(out, metadata, images):
    def field(image, sigma):
        if not sigma:
            return image
        radius = round(4 * sigma)
        kernel = np.exp(-0.5 * (np.arange(-radius, radius + 1) / sigma) ** 2)
        kernel /= kernel.sum()
        for axis in range(2):
            image = np.apply_along_axis(
                lambda a: np.convolve(np.pad(a, radius, mode='symmetric'), kernel, mode='valid'),
                axis,
                image,
            )
        return image

    outlines = defaultdict(lambda: defaultdict(list))
    for r in read(out, 'traces'):
        outlines[r['view']][r['outline']].append(tuple(round(float(r[k]) * 1000) for k in ('x', 'y')))
    masks = {}
    for view, traces in outlines.items():
        lft, t, rgt, b = metadata['frames'][view]['search_ltrb']
        masks[view] = {
            (x, y)
            for x in range(lft, rgt)
            for y in range(t, b)
            if all(strictly_in(x, y, poly) for poly in traces.values())
        }

    def index(row):
        return tuple(row[k] for k in ('view', 'sigma', 'level', 'scope'))

    runs = defaultdict(list)
    for r in read(out, 'runs'):
        runs[index(r)].append((int(r['y']), int(r['left']), int(r['right'])))
    cases = read(out, 'spans')
    check(
        len(cases) == (len(images) + len(masks)) * 2 * len(metadata['levels']),
        'wrong number of span trials',
    )
    for r in cases:
        key = r['view']
        box = metadata['frames'][key]['search_ltrb']
        left, top, right, bottom = box
        data = np.asarray(images[key].crop(box).convert('L'), float)
        keep = field(data, float(r['sigma'])) < float(r['level'])
        selected = {(x + left, y + top) for x, y in zip(*np.where(keep.T))}
        if r['scope'] == 'shared':
            selected &= masks[key]
        else:
            check(r['scope'] == 'box', 'unknown area')
        area = max(cluster(selected, 1).values(), key=len)
        ranges = runs.pop(index(r))
        pixels = {(x, y) for y, u, v in ranges for x in range(u, v + 1)}
        check(pixels == set(area) and sum(v - u + 1 for y, u, v in ranges) == len(area), index(r))
        within(len(area), r['n'])
        edge = any(x == left or x == right - 1 or y == top or y == bottom - 1 for x, y in area)
        within(int(edge), r['clipped'])
        limits = defaultdict(list)
        for x, y in area:
            limits[y].append(x)
        extremes = [(f(xs), y) for y, xs in limits.items() for f in (min, max)]
        within(max(dist(p, q) for p in extremes for q in extremes), r['span'])
        ends = [(int(r['x' + i]), int(r['y' + i])) for i in ('1', '2')]
        check(all(pt in area for pt in ends), 'missing endpoint')
        within(dist(*ends), r['span'])
    check(not runs, 'unclaimed masks')
    print('Recomputed', len(cases), 'dark spans from the source photographs.')


def verify(out, folder, images):
    coordinates = defaultdict(dict)
    for row in read(out, 'centres'):
        coordinates[row['view'], row['reading']][row['point']] = [float(row['x']), float(row['y'])]
    verify_areas(out, images, coordinates)
    verify_spans(out, json.loads((folder / 'design.json').read_text()), images)
