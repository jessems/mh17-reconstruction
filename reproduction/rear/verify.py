"""Check results with Python 3.11 alone, independently of the fitting code.

Run: python reproduction/rear/verify.py evidence/rear-check
For a new set of image readings append --readings PATH. This checks the
saved geometry and its summaries. It cannot establish material identity,
test every possible camera, or decide which matches were really the post.
"""

import argparse
import csv
import json
from collections import defaultdict
from math import atan2, cos, dist, hypot, isclose, sin, sqrt
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent


def load(path):
    return json.loads(path.read_text(encoding='utf8'))


def rows(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def close(a, b, tag, tol=0.0002):
    if not isclose(float(a), float(b), abs_tol=tol, rel_tol=1e-6):
        raise ValueError(f'{tag} differs: {a} versus {b}')


def dot(a, b):
    return sum(u * v for u, v in zip(a, b, strict=True))


def minus(a, b):
    return [x - y for x, y in zip(a, b, strict=True)]


def plus(a, b):
    return [x + y for x, y in zip(a, b, strict=True)]


def scale(k, p):
    return [k * x for x in p]


def multiply(R, p):
    return [dot(r, p) for r in R]


def direction(d):
    return scale(1 / hypot(*d), d)


def project(cam, X, index=0):
    x, y, z = plus(multiply(cam['R'][index], X), cam['t'][index])
    need(z > 0, 'Non-positive depth')
    lever = cam['f'] / z * (1 + cam['k'] * (x * x + y * y) / (z * z))
    return plus(cam['centre'], scale(lever, [x, y]))


def warp(H, xy):
    x, y, t = multiply(H, [*xy, 1])
    return [x / t, y / t]


def xy(row):
    return float(row['x']), float(row['y'])


def cross(p, q, r):
    x, y = minus(q, p)
    u, v = minus(r, p)
    return x * v - y * u


def hull(points):
    def chain(order):
        out = []
        for p in order:
            while len(out) >= 2 and cross(out[-2], out[-1], p) <= 0:
                out.pop()
            out.append(p)
        return out[:-1]

    a = sorted(points)
    return chain(a) + chain(a[::-1])


def margin(p, region):
    inside = True
    closest = float('inf')
    for a, b in zip(region, region[1:] + region[:1]):
        if cross(a, b, p) < 0:
            inside = False
        if dot(minus(p, a), minus(b, a)) <= 0:
            d = dist(p, a)
        elif dot(minus(p, b), minus(a, b)) <= 0:
            d = dist(p, b)
        else:
            d = abs(cross(a, b, p)) / dist(a, b)
        closest = min(closest, d)
    return closest if inside else -closest


def centre(camera):
    return multiply(zip(*camera['R'][0]), scale(-1, camera['t'][0]))


def ray(camera, point):
    # Invert radial magnification by Newton steps on radius.
    x, y = scale(1 / camera['f'], minus(point, camera['centre']))
    r = r0 = hypot(x, y)
    for _ in range(12):
        k = camera['k'] * r * r
        r -= (r * (1 + k) - r0) / (1 + 3 * k)
    s = r / r0 if r0 else 1.0
    return direction(multiply(zip(*camera['R'][0]), [x * s, y * s, 1.0]))


def midpoint(cameras, eyes, pair):
    a, b = eyes
    u, v = [ray(c, p) for c, p in zip(cameras, pair)]
    w = minus(b, a)
    q = dot(u, v)
    s = (dot(w, u) - q * dot(w, v)) / (1 - q * q)
    t = (q * dot(w, u) - dot(w, v)) / (1 - q * q)
    return scale(0.5, plus(plus(a, scale(s, u)), plus(b, scale(t, v))))


def plane(points):
    # Jacobi rotations diagonalise the 3 by 3 scatter matrix. The normal
    # is the direction with the smallest sum of squared projections.
    avg = [sum(t) / len(points) for t in zip(*points)]
    cols = list(zip(*(minus(p, avg) for p in points)))
    A = [[dot(x, y) for y in cols] for x in cols]
    basis = [[float(i == j) for j in range(3)] for i in range(3)]
    for _ in range(32):
        i, j = max(((0, 1), (1, 2), (0, 2)), key=lambda k: abs(A[k[0]][k[1]]))
        if abs(A[i][j]) < 1e-16:
            break
        theta = 0.5 * atan2(2 * A[i][j], A[j][j] - A[i][i])
        u, v = cos(theta), sin(theta)

        def rotate(a, b):
            return (minus(scale(u, a), scale(v, b)), plus(scale(v, a), scale(u, b)))

        A[i], A[j] = rotate(A[i], A[j])
        for row in A:
            row[i], row[j] = u * row[i] - v * row[j], v * row[i] + u * row[j]
        basis[i], basis[j] = rotate(basis[i], basis[j])
    eig = sorted((A[i][i], basis[i]) for i in range(3))
    return avg, eig[0][1], sqrt(max(0, eig[0][0]) / eig[1][0])


def back_check(camera, observed, areas, points, r, withheld):
    key = r['point']
    if withheld:
        R = [float(r['r' + str(i)]) for i in range(9)]
        t = [float(r['t' + str(i)]) for i in range(3)]
        camera = dict(camera, R=[[R[:3], R[3:6], R[6:]]], t=[t])
    else:
        need(bool(int(r['used'])) == (key in areas), 'Wrong control set')
        close(r['observed_x'], observed[0], key)
        close(r['observed_y'], observed[1], key)
    q = project(camera, points['link', key])
    close(dist(q, xy(r)), 0, 'Control projection')
    close(dist(q, observed), r['error_px'], 'Control error')


def verify(base, folder=HERE):
    design = load(folder / 'design.json')
    front, rear = design['front'], design['rear']
    inputs = {(r['group'], r['name'], r['photo']): xy(r) for r in rows(folder / 'points.csv')}

    def table(name):
        return rows(base / (name + '.csv'))

    cams = load(base / 'cameras.json')
    all_points = {}
    for label, frame in cams['fronts'].items():
        front_cam = frame['cam']
        e = [
            dist(project(front_cam, X, i), inputs['front', name, v]) ** 2
            for name, X in zip(frame['names'], frame['xyz'], strict=True)
            for i, v in enumerate(front)
        ]
        close(sqrt(sum(e) / len(e)), frame['rms'], 'Front RMS')
        pos = {}
        for r in frame['points']:
            group, k, p = r['group'], r['point'], r['xyz']
            pos[group, k] = p
            misses = [
                dist(project(front_cam, p, i), inputs[group, k, v])
                for i, v in enumerate(front)
                if (group, k, v) in inputs
            ]
            close(max(misses), r['max_front_px'], 'Position error')
        all_points[label] = pos
    backs = {(r['run'], r['view']): r for r in cams['rear']}
    controls, omissions = table('controls'), table('omissions')
    for series, held in [(controls, False), (omissions, True)]:
        seen = set()
        for r in series:
            run, v, name = r['run'], r['view'], r['point']
            seen.add((run, v, name))
            cfg = backs[run, v]
            back_check(
                cfg['cam'], inputs['link', name, v], cfg['names'], all_points[cfg['front']], r, held
            )
        need(len(seen) == len(series) == len(backs) * 16, 'Missing control or omission')
    # Check the planar alternative point by point, including the withheld points.
    for r in table('plane'):
        v, k, group = r['view'], r['point'], r['group']
        maps = cams['flat'][v]
        H = maps[k] if group == 'link' and k in maps else maps['main']
        q = warp(H, inputs[group, k, 'J012'])
        close(dist(q, xy(r)), 0, 'Planar transfer', 0.001)
        if group == 'link':
            close(dist(q, inputs[group, k, v]), r['held_error'], 'Planar omission', 0.001)
    textures = defaultdict(list)
    maps = load(base / 'maps.json')
    for r in table('texture'):
        method = r['trial']
        q = (float(r['u']), float(r['v']))
        miss = dist(warp(maps[method], q), xy(r))
        close(r['miss_px'], miss, 'Post map distance', 0.002)
        textures[method].append((q, xy(r), int(r['used'])))
        if method == 'reuse-90':
            need(bool(int(r['used'])) == (miss <= 1.2), 'Wrong reused map inclusion')
    need(maps['native-80'] == maps['reuse-90'], 'Changed map in reuse test')
    need(
        [p[:2] for p in textures['native-90']] == [p[:2] for p in textures['reuse-90']],
        'Candidate sets differ',
    )
    depth = {(r['run'], r['view'], r['texture']): r for r in table('depths')}
    ratios = {}
    for trial in table('trials'):
        if trial['status'] != 'fit':
            continue
        run = trial['run']
        frame = trial['front']
        close(cams['fronts'][frame]['rms'], trial['rms_px'], 'Trial RMS')
        cameras = [backs[run, v]['cam'] for v in rear]
        eyes = [centre(c) for c in cameras]
        for label, pairs in textures.items():
            picks = sorted({(p, q) for p, q, use in pairs if use})
            points = [midpoint(cameras, eyes, pair) for pair in picks]
            mid, n, thin = plane(points)
            for i, v in enumerate(rear):
                row = depth[run, v, label]
                need(
                    len(pairs) == int(row['candidates'])
                    and len(picks) == int(row['positions'])
                    and sum(p[2] for p in pairs) == int(row['matches']),
                    'Wrong texture count',
                )
                misses = [dist(project(cameras[i], p), pair[i]) for p, pair in zip(points, picks)]
                close(row['median_px'], median(misses), 'Post median')
                close(row['max_px'], max(misses), 'Post maximum')
                close(row['thickness_ratio'], thin, 'Scatter ratio')
                eye = eyes[i]
                values = []
                if label == 'native-80':
                    saved = cams['post'][run]
                    close(dist(eye, saved['eyes'][i]), 0, 'Rear centre')
                    close(dist(mid, saved['centre']), 0, 'Post centre')
                    close(abs(dot(n, saved['normal'])), 1, 'Normal')
                for (group, name), p in all_points[frame].items():
                    frac = dot(minus(mid, eye), n) / dot(minus(p, eye), n)
                    if name in ('T02', 'U', 'G', 'D'):
                        values.append(frac)
                    if label == 'native-80':
                        ratios[run, v, group, name] = frac
                close(row['min_T02'], min(values), 'Minimum T02 ratio', 0.0003)
                close(row['max_T02'], max(values), 'Maximum T02 ratio', 0.0003)
    clouds = defaultdict(list)
    locations = table('projections')
    seen = set()
    for r in locations:
        run, v, group, k = (r[label] for label in ('run', 'view', 'group', 'point'))
        seen.add((run, v, group, k))
        cfg = backs[run, v]
        p = all_points[cfg['front']][group, k]
        q = project(cfg['cam'], p)
        close(dist(q, xy(r)), 0, 'Projection')
        d = margin(q, design['post_interiors'][v])
        close(d, r['post_margin_px'], 'Post outline')
        close(ratios[run, v, group, k], r['fraction'], 'Depth order')
        bounded = all(0 <= x < s for x, s in zip(q, design['size']))
        need(
            r['where'] == ('off frame' if not bounded else 'post' if d >= 0 else 'unchecked'),
            'Wrong region',
        )
        support = hull([inputs['link', n, v] for n in cfg['names']])
        close(-margin(q, support), r['outside_hull_px'], 'Extrapolation')
        clouds[v, k].append(r)
    need(len(seen) == len(locations) == len(backs) * 72, 'Wrong number of predicted locations')
    summaries = table('summary')
    need(len(summaries) == len(clouds) == 42, 'Missing summaries')
    for row in summaries:
        v, name = row['view'], row['point']
        obs = clouds[v, name]
        baseline = next(r for r in obs if r['run'] == 'main' and r['group'] in ('A-area', 'detail'))
        close(dist(xy(row), xy(baseline)), 0, 'Main location')
        close(row['outside_hull_px'], baseline['outside_hull_px'], 'Main extrapolation')
        need(len(obs) == int(row['n']) and row['main'] == baseline['where'], 'Wrong summary')
        for zone, key in [('off frame', 'off'), ('post', 'post')]:
            need(sum(r['where'] == zone for r in obs) == int(row[key]), 'Wrong regional count')
        errors = [float(r['error_px']) for r in omissions if r['view'] == v]
        main = [float(r['error_px']) for r in omissions if r['view'] == v and r['run'] == 'main']
        close(row['max_stress_px'], max(errors), 'Largest omission')
        close(row['max_check_px'], max(main), 'Main maximum')
        close(row['median_check_px'], median(main), 'Main median')
        for metric, lo, hi in [
            ('x', 'min_x', 'max_x'),
            ('y', 'min_y', 'max_y'),
            ('fraction', 'min_fraction', 'max_fraction'),
            ('post_margin_px', 'smallest_margin', 'largest_margin'),
        ]:
            arr = [float(r[metric]) for r in obs]
            close(min(arr), row[lo], lo)
            close(max(arr), row[hi], hi)
        close(float(row['smallest_margin']) - max(main), row['clearance_px'], 'Clearance')
        close(
            float(row['smallest_margin']) - max(errors), row['stress_clearance_px'], 'Stress clearance'
        )
    print(
        'Checked',
        len(locations),
        'locations,',
        len(omissions),
        'omissions,',
        len(depth),
        'post comparisons and',
        len(clouds),
        'summaries.',
    )


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('folder', type=Path)
    cli.add_argument('--readings', type=Path, default=HERE)
    args = cli.parse_args()
    try:
        verify(args.folder, args.readings)
    except (OSError, KeyError, ValueError, ZeroDivisionError) as error:
        cli.exit(1, str(error) + '\n')
