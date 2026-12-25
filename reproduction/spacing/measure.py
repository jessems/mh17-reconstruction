"""Does one more step along two rows of round marks fall inside P10?

A fit in one picture has no knowledge of any opening or of the other views.
We compare the answers with three outlines only after fitting. Crop dimensions
and contour names are explicit. No aircraft model or impact geometry enters.
"""

import csv
import json
from fractions import Fraction as F
from functools import lru_cache
from hashlib import sha256
from itertools import product
from math import dist
from pathlib import Path

import numpy as np
from rim import oval, photoset
from scipy import ndimage as nd
from scipy.spatial import ConvexHull

from .geometry import allowed, contained, first, inside

ROOT = Path(__file__).resolve().parents[2]
UNIT = 1000
STEP = 100
SOURCES = ['src/cockpit-damage.json', 'evidence/retrace/readings.json']


def emit(folder, name, rows):
    def fmt(x):
        return round(float(x), 9) if isinstance(x, (F, float, np.floating)) else x

    with (folder / (name + '.csv')).open('w', encoding='utf8', newline='') as stream:
        out = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
        out.writeheader()
        for row in rows:
            out.writerow({k: fmt(v) for k, v in row.items()})


def scale(point):
    return tuple(int(round(float(v) * UNIT)) for v in point)


def xy(p):
    return [F(n, p[2] * UNIT) for n in p[:2]]


def choose(area):
    return [sum(values, F(0)) / len(area) for values in zip(*map(xy, area))]


def witness(q, points, tick, model):
    """One feasible explanation for a particular shared point. Prefer g=0."""
    floor = F(-999, 1000 * len(points))
    ceiling = None
    bounds = []
    for axis in (0, 1):
        lower = []
        upper = []
        for j, p in enumerate(points, 1):
            a, b = F(p[axis] - tick * STEP, UNIT), F(p[axis] + tick * STEP, UNIT)
            lower.append(((a - q[axis]) / j, a))
            upper.append(((b - q[axis]) / j, b))
        for (d, k), (e, m) in product(lower, upper):
            if k > m:
                cap = (e - d) / (k - m)
                ceiling = cap if ceiling is None else min(cap, ceiling)
            elif k < m:
                floor = max(floor, (d - e) / (m - k))
            elif d > e:
                raise ValueError('Slope bounds cross')
        bounds.append((lower, upper))
    g = max(floor, 0)
    if ceiling is not None:
        g = min(g, ceiling)
    if g < floor or (model == 'affine' and g != 0):
        raise ValueError('Invalid row denominator')
    slopes = []
    for lo, hi in bounds:
        a = max(x + y * g for x, y in lo)
        b = min(x + y * g for x, y in hi)
        if a > b:
            raise ValueError('No example through this point')
        slopes.append((a + b) / 2)
    return [*slopes, g]


def outlines(metadata):
    direct, archive = [json.loads((ROOT / p).read_text()) for p in SOURCES]
    out = {}
    for v in metadata['main']:
        left, top = metadata['frames'][v]['crop_xywh'][:2]
        if [left, top] != direct['views'][v][:2]:
            raise ValueError('An earlier trace used a different crop origin')
        traces = {'first': direct['outlines'][v]['top']}
        for label, read in archive['readers'].items():
            traces[label] = [[x - left, y - top] for x, y in read['P10'][v]['outline']]
        out[v] = {k: [(*scale(pt), 1) for pt in poly] for k, poly in traces.items()}
    return out


def placements(readings, images, hand):
    with (readings / 'windows.csv').open(encoding='utf8') as f:
        tiles = list(csv.DictReader(f))
    marks = {v: {'earlier': {k: scale(p) for k, p in hand[v].items()}} for v in images}
    sizes = {}
    for r in tiles:
        if int(r['repeat']):
            continue
        v = r['view']
        x, y, side = (int(r[key]) for key in ('left', 'top', 'side'))
        tile = images[v].crop((x, y, x + side, y + side))
        if sha256(tile.tobytes()).hexdigest() != r['rgb_sha256']:
            raise ValueError('Different pixels in ' + r['tile'])
        _, (u, w), _, _, _ = oval.estimate(tile)
        mid = (side - 1) / 2
        for key, p in [('ellipse', [u + x, w + y]), ('window', [mid + x, mid + y])]:
            marks[v].setdefault(key, {})[r['mark']] = scale(p)
        sizes[v] = max(sizes.get(v, 0), side)
    return marks, sizes


def forecast(meta, points, curves):
    """Predict the next position with a line through three equally spaced readings."""
    rows = []
    for name in 'rsl':
        sequence = [name + str(i) for i in range(1, 4 if name == 'l' else 5)]
        checks = [(sequence[:3], None)] if name in 'sl' else []
        if name in 'rs':
            checks += [(sequence[1:], sequence[0]), (sequence[::-1][1:], sequence[3])]
        for given, hidden in checks:
            p = [points[k] for k in given]
            q = [4 * a + b - 2 * c for a, b, c in zip(*p)]
            guess = (q[0], q[1], 3)
            u, v = xy(guess)
            miss = dist([u, v], [x / UNIT for x in points[hidden]]) if hidden else ''
            score = (
                sum(inside(guess, poly) for poly in curves.values()) if curves and not hidden else ''
            )
            rows.append(
                dict(
                    **meta,
                    row=name,
                    start=given[0],
                    end=given[-1],
                    hidden=hidden or 'next',
                    x=u,
                    y=v,
                    miss_px=miss,
                    inside_of_three=score,
                )
            )
    return rows


def spans(spec, images, sizes, curves):
    """Distance between the two farthest dark pixel centres, including cropped cases."""
    results, runs = [], []
    for v, image in images.items():
        left, top, right, bottom = spec['frames'][v]['search_ltrb']
        raw = np.asarray(image.crop((left, top, right, bottom)).convert('L'), float)
        scopes = {'box': True}
        if v in curves:
            scopes['shared'] = np.array(
                [
                    [
                        all(inside((x * UNIT, y * UNIT, 1), poly) for poly in curves[v].values())
                        for x in range(left, right)
                    ]
                    for y in range(top, bottom)
                ]
            )
        for sigma in (0, spec['sigma_px']):
            data = nd.gaussian_filter(raw, sigma)
            for level, (scope, allowed_pixels) in product(spec['levels'], scopes.items()):
                labelled, n = nd.label((data < level) & allowed_pixels, np.ones((3, 3)))
                if not n:
                    raise ValueError('Missing dark patch')
                index = np.argmax(np.bincount(labelled.ravel())[1:]) + 1
                peak = labelled == index
                source = dict(view=v, sigma=sigma, level=level, scope=scope)
                # Publish the mask as rows of inclusive pixel intervals.
                for j, line in enumerate(peak):
                    breaks = np.flatnonzero(np.diff(line.astype(np.int8), prepend=0, append=0))
                    for start, stop in breaks.reshape(-1, 2):
                        runs.append(dict(**source, y=top + j, left=left + start, right=left + stop - 1))
                pts = np.argwhere(peak)[:, ::-1] + [left, top]
                hull = pts[ConvexHull(pts).vertices]
                sq = ((hull[None, :, :] - hull[:, None, :]) ** 2).sum(axis=2)
                a, b = min(
                    (min(tuple(hull[i]), tuple(hull[j])), max(tuple(hull[i]), tuple(hull[j])))
                    for i, j in np.argwhere(sq == sq.max())
                )
                cut = int(peak[0].any() or peak[-1].any() or peak[:, 0].any() or peak[:, -1].any())
                results.append(
                    dict(
                        **source,
                        n=len(pts),
                        clipped=cut,
                        x1=a[0],
                        y1=a[1],
                        x2=b[0],
                        y2=b[1],
                        span=dist(a, b),
                        tile_side=sizes.get(v, ''),
                        diagonal=sizes[v] * 2**0.5 if v in sizes else '',
                    )
                )
    return results, runs


def measure(folder, out, public, originals):
    design, hand = photoset.inputs(folder)
    views = [*design['main'], 'C']
    images = photoset.images(dict(frames={v: design['frames'][v] for v in views}), public, originals)
    out.mkdir(exist_ok=True, parents=True)
    methods, sizes = placements(folder, images, hand)
    centres, forecasts, results, phases, areas, examples = [], [], [], [], [], []
    lines = outlines(design)
    for v in views:
        shape = images[v].size
        dims = tuple((n - 1) * UNIT for n in shape)
        for method, coords in methods[v].items():
            meta = dict(view=v, reading=method)
            curves = lines.get(v, {})
            for mark, (x, y) in coords.items():
                centres.append(dict(**meta, point=mark, x=x / UNIT, y=y / UNIT))
            forecasts.extend(forecast(meta, coords, curves))
            s = [coords['s' + str(i)] for i in range(1, 5)]
            other = [coords['l' + str(i)] for i in range(1, 4)]
            rows = [s, other]
            for model in ['perspective', 'affine']:
                case = dict(**meta, model=model)
                one = [first(lambda t: allowed([row], STEP * t, model, dims)) for row in rows]

                @lru_cache(maxsize=None)
                def region(t):
                    return allowed(rows, STEP * t, model, dims)

                start = first(region)
                if start < max(one):
                    raise ValueError('Common fit better than a single row')
                levels = {}
                for i, j in product([1, 2, 3, 4], repeat=2):
                    tick = first(lambda t: allowed(rows, STEP * t, model, dims, [i, j]))
                    levels[i, j] = tick
                    phases.append(dict(**case, steps_s=i / 2, steps_l=j / 2, minimum=tick / 10))
                if levels.pop((2, 2)) != start:
                    raise ValueError('Inconsistent start')
                change = {
                    k: first(lambda t: not contained(region(t), poly), start - 1)
                    for k, poly in curves.items()
                }
                stop = max([start + 30] + [t + 5 for t in change.values()])
                q = choose(region(start))
                luminance = images[v].convert('L').getpixel(tuple(round(n) for n in q))
                best = min(levels.values())
                results.append(
                    dict(
                        **case,
                        s_min=one[0] / 10,
                        l_min=one[1] / 10,
                        minimum=start / 10,
                        next_best=best / 10,
                        alternatives_at_least_as_good=sum(h <= start for h in levels.values()),
                        x=q[0],
                        y=q[1],
                        grey=luminance,
                        **{
                            k: change[k] / 10 if k in change else ''
                            for k in ['first', 'readerA', 'readerB']
                        },
                        earliest_exit=min(change.values()) / 10 if change else '',
                        display_max=stop / 10,
                    )
                )
                for tick in range(start, stop + 1):
                    poly = region(tick)
                    origin = choose(poly)
                    codes = dict(**case, allowance=tick / 10)
                    params = {}
                    for label, series in zip(('s', 'l'), rows):
                        a, b, g = witness(origin, series, tick, model)
                        params.update({label + 'x': a, label + 'y': b, label + 'g': g})
                    examples.append(dict(**codes, x=origin[0], y=origin[1], **params))
                    for j, p in enumerate(poly):
                        x, y = xy(p)
                        areas.append(dict(**codes, vertex=j, x=x, y=y))
                region.cache_clear()
    shapes = [
        dict(view=v, outline=label, vertex=i, x=x / UNIT, y=y / UNIT)
        for v, traces in lines.items()
        for label, poly in traces.items()
        for i, (x, y, _) in enumerate(poly)
    ]
    widths, runs = spans(design, images, sizes, lines)
    for label, tab in [
        ('centres', centres),
        ('forecasts', forecasts),
        ('common', results),
        ('steps', phases),
        ('traces', shapes),
        ('areas', areas),
        ('examples', examples),
        ('spans', widths),
        ('runs', runs),
    ]:
        emit(out, label, tab)
    for r in results:
        if r['model'] == 'perspective':
            print(
                r['view'],
                r['reading'],
                'common',
                r['minimum'],
                'next best',
                r['next_best'],
                'first outline reached',
                r['earliest_exit'] or 'no trace',
            )
    return images
