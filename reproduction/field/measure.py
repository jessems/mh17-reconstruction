"""An image-only test of a group of marks, with a movable control pattern.

The numbers come from the three decoded files and the two reading files in
this folder. Neither the viewer, prior results nor 3D models are read here.
All pixel coordinates refer to pixel centres. A box excludes its far edges.
"""

from collections import Counter
import csv
from itertools import product
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd
from scipy.optimize import least_squares

HERE = Path(__file__).resolve().parent
VIEWS = ('C', 'J')
CROSS = np.ones((3, 3), dtype=bool)  # include diagonals
NAMES = ['upper', 'lower', 'slot']  # assigned left to right, for display only


def project(matrix, xy):
    vec = xy @ matrix[:, :2].T + matrix[:, 2]
    return vec[..., :2] / vec[..., 2:]


def fit(source, target, affine=False):
    """Eight parameters. Minimize transfer error in the target photograph."""
    basis = np.column_stack((source, np.ones(len(source))))
    initial = np.vstack((np.linalg.lstsq(basis, target, rcond=None)[0].T, [0, 0, 1]))
    if affine:
        return initial

    def matrix(params):
        return np.r_[params, 1].reshape((3, 3))

    def residual(params):
        return (project(matrix(params), source) - target).ravel()

    result = least_squares(residual, initial.ravel()[:-1], x_scale='jac', ftol=1e-12)
    if not result.success:
        raise ValueError(result.message)
    return matrix(result.x)


def region(arr, box):
    x0, y0, x1, y1 = box
    return arr[y0:y1, x0:x1]


def excess(pixels):
    r, g, b = np.moveaxis(pixels.astype(np.int16), -1, 0)
    return g - np.maximum(r, b)


def brightness(rgb):
    return rgb @ np.array([0.299, 0.587, 0.114])


def components(green, threshold, area):
    ids, count = nd.label(green >= threshold, CROSS)
    parts = [np.argwhere(ids == i)[:, ::-1] for i in range(1, count + 1)]
    keep = sorted((p for p in parts if len(p) >= area), key=lambda p: p[:, 0].mean())
    return keep, sorted(len(p) for p in parts if len(p) < area)


def shifts(parts, shape):
    """Translate all islands together by every whole-pixel step within the box."""
    xy = np.vstack(parts)
    left, top = xy.min(axis=0)
    right, bottom = xy.max(axis=0)
    height, width = shape
    dx, dy = np.meshgrid(np.arange(-left, width - right), np.arange(-top, height - bottom))
    return np.c_[dx.ravel(), dy.ravel()]


def fractions(mask, parts, steps):
    """Lookup the dark mask once per projected B-pixel centre. No nearest-edge search."""
    dx, dy = steps.T[:, :, None]
    return np.stack([mask[dy + y, dx + x].mean(axis=1) for x, y in (p.T for p in parts)])


def surface(gray, matrix, grid):
    xy = project(matrix, grid)
    if (xy < 0).any() or (xy >= np.asarray(gray.shape[::-1]) - 1).any():
        raise ValueError('Grid projects beyond the photograph')
    return nd.map_coordinates(gray, np.moveaxis(xy[..., ::-1], -1, 0), order=1)


def describe(gray, parts, dark):
    # Component numbers depend on the order of scanning the rectangle.
    mask = gray < dark
    labels, _ = nd.label(mask, CROSS)
    rows = []
    for pts in parts:
        x, y = pts.T
        positive = labels[y, x]
        counts = Counter(int(label) for label in positive if label)
        winner, count = counts.most_common(1)[0] if counts else (0, 0)
        rows.append(
            dict(
                hits=int(mask[y, x].sum()),
                medianY=float(np.median(gray[y, x])),
                component=winner,
                sameComponent=count,
                componentSize=int((labels == winner).sum()) if winner else 0,
            )
        )
    return rows


def configs(anchors, design):
    base = [k for k, item in anchors.items() if item['role'] == 'fit']
    yield 'base', base, False
    yield 'affine', base, True
    for key in base:
        yield f'drop-{key}', [k for k in base if k != key], False
    yield 'alternate-u2', base, False
    yield 'no-upper-pair', [k for k in base if not k.startswith('u')], False
    sill = [k for k in base if k.startswith('s')]
    nearby = ['r1', 'r2', 'r3', 'r4']
    yield 'sill-and-nearby', sill + nearby, False
    yield 'sill-and-nearby-affine', sill + nearby, True
    yield 'all-but-edge', [k for k in base if k != 't4'] + nearby, False


def mappings(anchors, keys, name, affine, design):
    xy = {k: dict(r['points']) for k, r in anchors.items()}
    if name == 'alternate-u2':
        for key, coords in design['alternative'].items():
            xy[key].update(coords)

    def pts(view, ids):
        return np.array([xy[key][view] for key in ids], dtype=float)

    errors, matrices = [], {}
    for view in VIEWS:
        h = fit(pts('B', keys), pts(view, keys), affine)
        matrices[view] = h
        given = pts(view, anchors)
        predicted = project(h, pts('B', anchors))
        for key, observed, projected in zip(anchors, given, predicted):
            errors.append(
                dict(
                    fit=name,
                    photo=view,
                    id=key,
                    used=key in keys,
                    x=observed[0],
                    y=observed[1],
                    predictedX=projected[0],
                    predictedY=projected[1],
                    error=np.linalg.norm(projected - observed),
                )
            )
    return matrices, errors


def test(gray, parts, steps, design, green, dark, name):
    overlap = np.concatenate([fractions(gray[v] < dark, parts, steps) for v in VIEWS])
    # Require every patch in both views to overlap. One large island cannot
    # hide a miss at a small one. Every placement gets exactly the same test.
    scores = overlap.min(axis=0)
    centre = np.flatnonzero((steps == 0).all(axis=1)).item()
    far = np.linalg.norm(steps, axis=1) >= design['far']
    best = scores.argmax()
    ties_or_better = scores >= scores[centre]
    stats = dict(
        fit=name,
        green=green,
        dark=dark,
        areas=[len(p) for p in parts],
        shares=overlap[:, centre].tolist(),
        score=scores[centre],
        placements=len(steps),
        atLeast=int(ties_or_better.sum()),
        within=float(np.max(np.linalg.norm(steps[ties_or_better], axis=1))),
        far=int(far.sum()),
        farAtLeast=int(ties_or_better[far].sum()),
        bestFar=scores[far].max(),
        best=scores[best],
        bestShift=steps[best].tolist(),
    )
    return stats, scores, overlap


def rounded(value, digits=6):
    if isinstance(value, dict):
        return {k: rounded(v, digits) for k, v in value.items()}
    if isinstance(value, (list, tuple, np.ndarray)):
        return [rounded(v, digits) for v in value]
    if isinstance(value, (float, np.floating)):
        return round(float(value), digits)
    return value


def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf8') as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rounded(rows))


def read_anchors(path):
    with path.open(encoding='utf8') as stream:
        rows = list(csv.DictReader(stream))
    result = {}
    for row in rows:
        if row['id'] in result or row['role'] not in ('fit', 'check'):
            raise ValueError('Duplicate or invalid anchor')
        points = {v: [float(row[v + d]) for d in 'xy'] for v in ('B', *VIEWS)}
        result[row['id']] = dict(role=row['role'], feature=row['feature'], points=points)
    return result


def strip_rows(parts):
    """Human-readable runs of included pixels, x through xEnd inclusive."""
    result = []
    for name, part in zip(NAMES, parts):
        for y in np.unique(part[:, 1]):
            xs = np.sort(part[part[:, 1] == y, 0])
            for run in np.split(xs, np.flatnonzero(np.diff(xs) > 1) + 1):
                result.append(dict(island=name, y=int(y), x=int(run[0]), xEnd=int(run[-1])))
    return result


def measure(paths, out, *, readings=HERE):
    """Compute all primary and challenge results without reading any expected value."""
    from base64 import b64encode

    design = json.loads((readings / 'design.json').read_text(encoding='utf8'))
    anchors = read_anchors(readings / 'anchors.csv')
    out.mkdir(parents=True, exist_ok=True)
    images = {}
    for key in ('B', *VIEWS):
        with Image.open(paths[key]) as photo:
            rgb = photo.convert('RGB')
            images[key] = np.asarray(rgb)
            rgb.crop(design['viewerBoxes'][key]).save(out / f'{key}.png')
    b = images['B']
    box = design['box']
    origin = np.array(box[:2])
    green = excess(region(b, box))
    field = {v: brightness(images[v]) for v in VIEWS}
    parts, rejected = components(green, design['green'], design['area'])
    if len(parts) != len(NAMES):
        raise ValueError(f'Expected the registered three-island design, found {len(parts)} islands')
    strips = strip_rows([p + origin for p in parts])
    write_csv(out / 'islands.csv', strips)
    grid = np.moveaxis(np.indices(green.shape)[::-1], 0, -1) + origin
    steps = shifts(parts, green.shape)
    control = {}
    for name, rectangle in design['patches'].items():
        sample = region(b, rectangle)
        mask = excess(sample) >= design['green']
        control[name] = dict(
            rgb=np.median(sample, axis=(0, 1)), green=int(mask.sum()), area=int(mask.size)
        )
    patches = []
    for name, part in zip(NAMES, parts):
        xy = part + origin
        pixels = b[xy[:, 1], xy[:, 0]]
        patches.append(
            dict(
                id=name, area=len(part), centre=xy.mean(axis=0), rgb=np.median(pixels, axis=0), views={}
            )
        )
    viewer = dict(design=design, anchors=anchors, rows=strips, fits={})
    variants, residuals, controls = [], [], []
    for name, keys, affine in configs(anchors, design):
        matrices, rows = mappings(anchors, keys, name, affine, design)
        residuals.extend(rows)
        gray = {v: surface(field[v], matrices[v], grid) for v in VIEWS}
        stats, scores, overlap = test(gray, parts, steps, design, design['green'], design['dark'], name)
        variants.append(stats)
        if name in ('base', 'sill-and-nearby', 'affine', 'drop-t4'):
            # Integer floor retains the exact < cutoff test at every integer
            # threshold. The viewer shifts the pattern, never the fitted map.
            viewer['fits'][name] = dict(
                maps=rounded(matrices, 12),
                used=keys,
                stats=rounded(stats),
                samples={
                    v: b64encode(gray[v].astype(np.uint8).tobytes()).decode('ascii') for v in VIEWS
                },
            )
        if name != 'base':
            continue
        for v in VIEWS:
            hits = describe(gray[v], parts, design['dark'])
            for patch, part, details in zip(patches, parts, hits):
                patch['views'][v] = dict(
                    centre=project(matrices[v], part + origin).mean(axis=0), **details
                )
        for g, d in product(design['greenRange'], design['darkRange']):
            islands, small = components(green, g, design['area'])
            trial, _, _ = test(gray, islands, shifts(islands, green.shape), design, g, d, name)
            controls.append(dict(**trial, discarded=small))
        write_csv(
            out / 'translations.csv',
            [
                dict(
                    dx=int(dx),
                    dy=int(dy),
                    score=score,
                    **{f'{v}_{k}': s for (v, k), s in zip(product(VIEWS, NAMES), shares)},
                )
                for (dx, dy), score, shares in zip(steps, scores, overlap.T)
            ],
        )
    write_csv(out / 'alignment.csv', residuals)
    write_csv(out / 'sensitivity.csv', [dict(**row, discarded=[]) for row in variants] + controls)
    summary = rounded(
        dict(
            islands=patches,
            discarded=rejected,
            samples=control,
            alignments=variants,
            thresholds=controls,
        )
    )
    (out / 'summary.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf8')
    (out / 'viewer.json').write_text(json.dumps(viewer, separators=(',', ':')) + '\n', encoding='utf8')
    return summary
