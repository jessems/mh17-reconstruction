"""Recheck every baseline height by two-dimensional plane maps.

This verification does not use fit.py, the ray-plane intersection code or a
fitted outline. It shares the saved cameras and extracted edge coordinates.
"""

from collections import defaultdict
import csv
import json

import numpy as np


def read(path):
    with path.open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def check(condition, where):
    if not condition:
        raise ValueError('Rim cross-check failed at ' + where)


def segments(points, contour):
    """Perpendicular distance inside each segment, distance to its ends otherwise."""
    down = contour[1:] - contour[:-1]
    length = np.linalg.norm(down, axis=1)
    unit = down / length[:, None]
    delta = points[..., None, :] - contour[:-1]
    along = np.einsum('...ij,ij->...i', delta, unit)
    across = np.einsum('...ij,ij->...i', delta, unit[:, ::-1] * [1, -1])
    extra = np.maximum(np.maximum(-along, along - length), 0)
    return np.sqrt((across**2 + extra**2).min(-1))


def verify(out, folder):
    g = json.loads((out / 'geometry.json').read_text(encoding='utf8'))
    story = json.loads((out / 'viewer.json').read_text(encoding='utf8'))
    cfg = json.loads((folder / 'design.json').read_text(encoding='utf8'))
    views = g['views']
    check(views == cfg['main'] and len(g['P']) == 13, 'inventory')
    check(g['cam']['k'] == 0, 'plane map assumes zero distortion in the main fit')
    f = g['cam']['f']
    all_marks = {
        (r['view'], r['id']): [float(r['x']), float(r['y'])] for r in read(folder / 'marks.csv')
    }
    R, t = np.array(g['cam']['R']), np.array(g['cam']['t'])
    K = np.array(
        [
            [[f, 0, cx], [0, f, cy], [0, 0, 1]]
            for cx, cy in np.array(g['cam']['centre']) - np.array(g['origin'])
        ]
    )
    cams = K @ np.concatenate((R, t[:, :, None]), axis=2)
    points = np.array(g['P'])
    q = cams @ np.c_[points, np.ones(len(points))].T
    uv = (q[:, :2] / q[:, 2:]).transpose(0, 2, 1)
    e = uv - np.array([[all_marks[v, k] for k in g['names']] for v in views])
    rms = np.sqrt(np.sum(e**2) / 39)
    check(abs(rms - float(read(out / 'trials.csv')[0]['rms_px'])) < 0.00003, 'camera residuals')
    unit = np.median(np.linalg.norm(np.diff(points[:4], axis=0), axis=-1))
    check(abs(unit - g['unit']) < 1e-8, 'r1 to r4 unit')
    ref = points.mean(0)
    axes = np.array(g['axes'])
    check(np.max(abs(axes @ axes.T - np.eye(3))) < 1e-7, 'reference directions')
    high = ((points - ref) @ axes[2] / unit).max()
    check(abs(high - story['highest']) < 1e-6, 'highest control')
    profiles = defaultdict(list)
    for row in read(out / 'profiles.csv'):
        profiles[row['start'], row['match']].append([float(row['height']), float(row['mean_px'])])

    def plane_maps(heights):
        # Map coordinates in the test plane straight to crop pixels.
        B = np.zeros((len(heights), 4, 3))
        B[:, :3, :2] = axes[:2].T * unit
        B[:, :3, 2] = ref + heights[:, None] * unit * axes[2]
        B[:, 3, 2] = 1.0
        return cams[:, None] @ B[None]

    def edge(v):
        return np.array(story['frames'][v]['edge'])

    count = 0
    for rec in story['pairs']:
        a, b, c = (rec[key] for key in ('start', 'match', 'held'))
        check(set((a, b, c)) == set(views), 'separate target view')
        table = np.array(profiles[a, b])
        heights = np.r_[0.0, high, table[:, 0]]
        H = plane_maps(heights)
        source = np.c_[np.array(rec['samples']), np.ones(9)].T
        source_map = np.linalg.inv(H[views.index(a)]) @ source

        def send(v):
            xyz = H[views.index(v)] @ source_map
            return (xyz[:, :2] / xyz[:, 2:]).transpose(0, 2, 1)

        cost = segments(send(b)[2:], edge(b)).mean(1)
        check(np.max(abs(cost - table[:, 1])) < 0.00005, 'full height sweep ' + a + ' to ' + b)
        best = np.argmin(cost)
        count += len(cost)
        check(abs(table[best, 0] - rec['height']) < 0.000001, 'minimum chosen before using ' + c)
        for name, pts in zip(('plane', 'highest', 'raised'), send(c)[[0, 1, best + 2]]):
            check(np.max(abs(pts - rec['pred'][name])) < 0.00005, 'displayed line in ' + c)
            miss = np.median(segments(pts, edge(c)))
            check(abs(miss - rec[name]) < 0.00005, 'recomputed miss in ' + c)
    for rec in story['other']:
        contour = edge(rec['held'])
        for name, pts in rec['pred'].items():
            distance = np.linalg.norm(np.array(pts)[:, None] - contour, axis=-1)
            check(abs(np.median(distance.min(1)) - rec[name]) < 0.00001, 'extra view ' + rec['held'])
    check(len(profiles) == 6 and len(story['pairs']) == 6, 'pair count')
    check(len(story['other']) == (len(story['frames']) - 3) * 3, 'other count')
    from . import triangles

    triangles.verify(folder, {v: edge(v) for v in views}, out)
    print(
        f'Checked {count} height scores by plane maps. Verified all projected lines in the main tests.'
    )
