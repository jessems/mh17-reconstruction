"""Repeat camera projections with arithmetic and check the native pixel groups.

python -S reproduction/later/verify.py evidence/later-check
Omit -S and add --images to check the supplied crops with Pillow. This code
uses no fit, image measurement, NumPy, OpenCV or SciPy functions from the run.
"""

import argparse
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import permutations
import json
from math import dist, hypot, isclose, sqrt
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent


def read(p):
    return json.loads(p.read_text(encoding='utf8'))


def rows(p):
    with p.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def need(c, why):
    if not c:
        raise ValueError(why)


def close(a, b, tol=2e-5):
    if not isclose(float(a), float(b), abs_tol=tol):
        raise ValueError(f'Late-view values disagree ({a}, {b})')


def xy(row, prefix=''):
    return tuple(float(row[prefix + s]) for s in 'xy')


def pinhole(pose, xyz):
    r = pose['R'][0]
    p = [
        sum(u * v for u, v in zip(row, xyz, strict=True)) + t
        for row, t in zip(r, pose['t'][0], strict=True)
    ]
    need(p[2] > 0 and pose['k'] == 0, 'Unexpected projection model')
    return tuple(o + pose['f'] * a / p[2] for o, a in zip(pose['centre'], p[:2], strict=True))


def add(p, q):
    return (p[0] + q[0], p[1] + q[1])


def projections(spec, readings, out):
    obs = readings[spec['late']]
    cameras = read(out / 'cameras.json')
    fits = rows(out / 'fits.csv')
    positions = rows(out / 'projections.csv')
    allowed = set(spec['control_names'] + spec['screws'])
    need(
        len(cameras) == len(fits) == len(set(r['test'] for r in fits)) == 51,
        'Incomplete sensitivity sweep',
    )
    by_key = {(r['test'], r['group'], r['label']): r for r in positions}
    need(len(by_key) == len(positions) == len(fits) * 12, 'Missing projections')
    for row in fits:
        key = row['test']
        run = cameras[key]
        pose = run['pose']
        need(
            set(run['controls']) <= allowed and not set(spec['labels']).intersection(allowed),
            'Target used in late pose',
        )
        need(set(run['screws']) == set(spec['screws']), 'Wrong sill sample')
        need(len(run['controls']) == int(row['poses_from']), 'Incorrect number of pose ties')
        close(row['late_f'], pose['f'])
        errors = [dist(pinhole(pose, p), obs[n]) for n, p in run['controls'].items()]
        close(row['late_control_rms_px'], sqrt(mean(d * d for d in errors)))
        offsets = []
        for n, p in run['screws'].items():
            if n != run['omitted_screw']:
                h, v = pinhole(pose, p)
                offsets.append((obs[n][0] - h, obs[n][1] - v))
        need(len(offsets) == int(row['screws_in_median']), 'Wrong number of shift measurements')
        shift = tuple(median(u) for u in zip(*offsets))
        close(shift[0], row['dx'])
        close(shift[1], row['dy'])
        for group in ('A-area', 'B-area', 'A-box', 'B-box'):
            for n in spec['labels']:
                at = pinhole(pose, run['targets'][group][n])
                r = by_key[key, group, n]
                close(dist(obs[n], xy(r, 'read_')), 0)
                for prefix, delta in [('', (0, 0)), ('corrected_', shift)]:
                    close(dist(xy(r, prefix), add(at, delta)), 0)
                    close(r[prefix + 'miss_px'], dist(add(at, delta), obs[n]))
    # All alternative orderings must be kept, even the poor ones.
    all_pairs = {(u, p) for p in permutations(spec['labels']) for u in ('none', 'sill')}
    for r in rows(out / 'assignments.csv'):
        names = (r['P10'], r['below'], r['P11'])
        need((r['shift'], names) in all_pairs, 'Wrong assignment comparison')
        all_pairs.remove((r['shift'], names))
        tag = 'corrected_' if r['shift'] == 'sill' else ''
        distances = [
            dist(xy(by_key['main', 'A-area', n], tag), obs[m]) for n, m in zip(spec['labels'], names)
        ]
        close(r['rms_px'], sqrt(mean(d * d for d in distances)))
    need(not all_pairs, 'Missing permutations')
    print('Checked', len(positions), 'projections, the sill offsets, and all 12 assignment errors.')


def components(selected):
    """Flood fill by rows and diagonals, independent of OpenCV."""
    pending = set(selected)
    sizes = []
    while pending:
        pile = [pending.pop()]
        group = set(pile)
        while pile:
            h, v = pile.pop()
            for x in range(h - 1, h + 2):
                for y in range(v - 1, v + 2):
                    if (x, y) in pending:
                        pile.append((x, y))
                        group.add((x, y))
                        pending.remove((x, y))
        sizes.append(group)
    return sorted(sizes, key=centroid)


def centroid(group):
    return tuple(mean(a) for a in zip(*group))


def green(pixel):
    r, g, b = pixel
    return min(g - r, g - b)


def originals(spec, late, out):
    left, t, r, b = spec['search_ltrb']
    main = spec['main_rule']
    counts = rows(out / 'counts.csv')
    patches = rows(out / 'patches.csv')
    pix = rows(out / 'pixels.csv')
    expected = set()
    checks = 0
    for channel, levels in [('green', spec['thresholds']), ('dark', spec['dark_levels'])]:
        for cutoff in levels:

            def matches(row):
                return (
                    int(row['sigma_px']) == 0
                    and row['channel'] == channel
                    and int(row['cutoff']) == cutoff
                )

            selected = set()
            for y in range(t, b):
                for x in range(left, r):
                    rgb = late[x, y]
                    if green(rgb) >= cutoff if channel == 'green' else sum(rgb) < cutoff * 3:
                        selected.add((x, y))
            groups = components(selected)
            keep = [p for p in groups if len(p) >= main['area']]
            (row,) = [r for r in counts if matches(r)]
            for name, a in [
                ('selected', len(selected)),
                ('all_groups', len(groups)),
                ('kept', len(keep)),
                ('kept_px', sum(map(len, keep))),
            ]:
                close(row[name], a)
            chosen = [r for r in patches if matches(r)]
            for i, (p, q) in enumerate(zip(keep, chosen, strict=True), 1):
                close(q['order'], i)
                close(q['pixels'], len(p))
                close(dist(centroid(p), xy(q)), 0)
                close(q['max_excess'], max(green(late[a]) for a in p))
                close(q['min_mean'], min(sum(late[a]) / 3 for a in p))
                checks += 1
                if cutoff == main[channel]:
                    expected.update((channel, i, x, y, *late[x, y]) for x, y in p)
    actual = {
        (r['channel'], *(int(r[f]) for f in ['order', 'x', 'y', 'red', 'green', 'blue'])) for r in pix
    }
    need(actual == expected and len(actual) == len(pix), 'Retained RGB pixels differ')
    print(
        'Checked', checks, 'raw components over nine cutoffs and', len(actual), 'retained RGB samples.'
    )


def discs(spec, readings, v, px, table):
    data = readings[v]
    labels = spec['labels']
    scale = dist(data[labels[0]], data[labels[-1]])
    for n in labels:
        h, k = data[n]
        w = int(scale * 0.31) + 2
        radius = {
            (x, y): hypot(x - h, y - k) / scale
            for x in range(int(h) - w, int(h) + w + 1)
            for y in range(int(k) - w, int(k) + w + 1)
        }
        ring = {a for a, d in radius.items() if 0.24 < d <= 0.30}
        for size in spec['radii']:
            points = {a for a, d in radius.items() if d <= size}
            for level in spec['thresholds']:
                r = table[v, n, size, level]
                selected = {a for a in points if green(px[a]) >= level}
                dark = {a for a in selected if sum(px[a]) < 420}
                close(r['total'], len(points))
                close(r['radius_px'], size * scale)
                close(r['maximum_excess'], max(green(px[a]) for a in points))
                close(r['green_px'], len(selected))
                close(r['below_140'], len(dark))
                close(r['below_100'], sum(sum(px[a]) < 300 for a in selected))
                close(r['largest'], max(map(len, components(selected)), default=0))
                close(r['largest_below_140'], max(map(len, components(dark)), default=0))
                close(r['ring_green'], sum(green(px[a]) >= level for a in ring))
                close(r['ring_px'], len(ring))


def verify(out, folder=HERE, images=False):
    spec = read(folder / 'design.json')
    readings = defaultdict(dict)
    for r in rows(folder / 'readings.csv'):
        need(r['label'] not in readings[r['photo']], 'Duplicate image position')
        readings[r['photo']][r['label']] = xy(r)
    projections(spec, readings, out)
    if images:
        from PIL import Image

        raw = rows(out / 'discs.csv')
        table = {
            (r['photo'], r['label'], float(r['radius_fraction']), int(r['cutoff'])): r for r in raw
        }
        need(
            len(raw)
            == len(table)
            == (len(spec['frames']) - 1)
            * len(spec['labels'])
            * len(spec['radii'])
            * len(spec['thresholds']),
            'Incomplete comparison table',
        )
        windows = {w['photo']: w for w in rows(out / 'windows.csv')}
        for v, f in spec['frames'].items():
            with Image.open(HERE / 'photos' / (v + '.png')) as source:
                need(sha256(source.tobytes()).hexdigest() == f['rgb_sha256'], 'Crop changed ' + v)
                w = windows[v]
                bounds = [int(w[k]) for k in ('left', 'top', 'right', 'bottom')]
                with Image.open(out / (v + '.png')) as tile:
                    need(
                        sha256(tile.tobytes()).hexdigest() == w['rgb_sha256']
                        and tile.tobytes() == source.crop(bounds).tobytes(),
                        'Display pixels differ ' + v,
                    )
                px = source.load()
                if v == spec['late']:
                    originals(spec, px, out)
                    with Image.open(out / 'box-0.png') as native:
                        need(
                            native.tobytes() == source.crop(spec['search_ltrb']).tobytes(),
                            'Box pixels differ',
                        )
                if v != spec['companion']:
                    discs(spec, readings, v, px, table)
        print('Recounted', len(table), 'native colour samples without OpenCV.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    parser.add_argument('--readings', type=Path, default=HERE)
    parser.add_argument(
        '--images', action='store_true', help='Recount the unblurred pixels from PNGs with Pillow'
    )
    args = parser.parse_args()
    verify(args.output, args.readings, args.images)
