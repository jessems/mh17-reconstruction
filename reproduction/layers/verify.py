"""Cross-check saved coordinates without using the fitting or plotting code.

The inhomogeneous least-squares intersection here is linear in XYZ. It is
deliberately different from minimizing reprojection error in the first fit.
The check shares the fitted cameras, so it cannot establish their accuracy.
"""

import csv
import json
from pathlib import Path

import numpy as np


def rows(p):
    with p.open(encoding='utf8') as stream:
        return list(csv.DictReader(stream))


def require(ok, where):
    if not ok:
        raise ValueError('T02 check failed at ' + where)


def verify(out: Path, folder: Path):
    fit = json.loads((out / 'fit.json').read_text(encoding='utf8'))
    spec = json.loads((folder / 'design.json').read_text(encoding='utf8'))
    marks = {
        (r['photo'], r['point']): np.array([float(r['x']), float(r['y'])])
        for r in rows(folder / 'points.csv')
    }
    views = fit['views']
    require(views == spec['training_photos'] and len(views) == 5, 'source IDs')
    require(len(fit['refs']) == 12 and not set('UGD') & set(fit['refs']), 'separate camera controls')
    cam = fit['cam']
    require(cam['k'] == 0 and cam['f'] == 2944.0, 'main intrinsics')
    R = np.array(cam['R'])
    t = np.array(cam['t'])
    require(
        np.max(abs(R @ R.transpose(0, 2, 1) - np.eye(3))) < 1e-7
        and np.min(np.linalg.det(R)) > 0.999999,
        'rotation',
    )
    K = np.array([[2944.0, 0, 2303.5], [0, 2944.0, 1295.5], [0, 0, 1.0]])
    P = K @ np.concatenate([R, t[..., None]], axis=2)
    origin = np.array([spec['frames'][s]['crop_xywh'][:2] for s in views])

    def pixel(x):
        r = P @ np.r_[x, 1]
        require(np.min(r[:, 2]) > 0, 'point behind camera')
        return r[:, :2] / r[:, 2:] - origin

    def linear(key, omit=None):
        lhs = []
        for i, v in enumerate(views):
            if i == omit:
                continue
            x, y = marks[v, key] + origin[i]
            lhs.extend([P[i, 0] - x * P[i, 2], P[i, 1] - y * P[i, 2]])
        z = np.array(lhs)
        return np.linalg.lstsq(z[:, :3], -z[:, 3], rcond=None)[0]

    world = {s: np.array(p) for s, p in fit['world'].items()}
    span = np.linalg.norm(world['L'] - world['R'])
    require(abs(span - fit['span']) < 1e-7, 'reference span')
    errors = []
    for label in fit['refs']:
        residual = pixel(world[label]) - [marks[v, label] for v in views]
        errors.extend(np.sum(residual**2, axis=1))
    require(abs(np.sqrt(np.mean(errors)) - 1.3598) < 0.002, 'image residuals')
    # Fit the reference plane to the direct linear reconstruction.
    xyz = {s: linear(s) for s in world}
    points = np.array([xyz[k] for k in spec['planes']['sides']])
    mid = points.mean(0)
    _, vectors = np.linalg.eigh((points - mid).T @ (points - mid))
    normal = vectors[:, 0]
    # The first camera is at the origin.
    normal *= np.sign(-mid @ normal)
    h = {s: (xyz[s] - mid) @ normal / np.linalg.norm(xyz['L'] - xyz['R']) for s in 'UGD'}
    gap = h['U'] - h['G']
    trials = rows(out / 'trials.csv')
    base = trials[0]
    require(0.17 < gap < 0.19 and abs(gap - float(base['u_minus_g'])) < 0.005, 'linear depth ratio')
    require(all(abs(h[k] - float(base[k.lower()])) < 0.005 for k in 'UGD'), 'individual depths')
    valid = [r for r in trials if r['positive'] == r['converged'] == 'True']
    starts = [r for r in valid if r['trial'] in ('other start', 'initialize from')]
    require(
        any(float(r['u_minus_g']) < 0 for r in starts)
        and all(float(r['rms']) > 4.5 for r in starts if float(r['u_minus_g']) < 0),
        'reversed fit',
    )
    for label, count in [
        ('omit view', 5),
        ('plane', 5),
        ('lens', 15),
        ('omit control J007', 12),
        ('omit control J012', 12),
        ('initialize from', 5),
    ]:
        rr = [r for r in valid if r['trial'] == label]
        require(len(rr) == count and all(0.11 < float(r['u_minus_g']) < 0.20 for r in rr), label)
    omit = {(r['photo'], r['point'], r['model']): float(r['error']) for r in rows(out / 'omitted.csv')}
    require(len(omit) == 40, 'omitted count')
    for i, v in enumerate(views):
        for s in 'UGD':
            err = np.linalg.norm(pixel(linear(s, i))[i] - marks[v, s])
            require(
                omit[v, s, 'free'] < omit[v, s, 'flat'] and err < omit[v, s, 'flat'],
                f'omitted {s} in {v}',
            )
            if s != 'D':
                require(omit[v, s, 'free'] < omit[v, s, 'shared'], f'shared {s} in {v}')
    check = {(r['point'], r['model']): float(r['error']) for r in rows(out / 'other-photo.csv')}
    require(len(check) == 30, 'sixth-photo count')
    # Solve the sixth photo's volume fit with the pseudoinverse of the raw
    # coordinates, independently of any choice of a local sheet plane.
    design = np.array([np.r_[world[k], 1] for k in fit['refs']])
    matrix = np.linalg.pinv(design) @ np.array([marks['C', s] for s in fit['refs']])
    for s in 'UGD':
        err = np.linalg.norm(np.r_[world[s], 1] @ matrix - marks['C', s])
        require(abs(err - check[s, 'volume']) < 0.001 and err < check[s, 'flat'], 'sixth-photo ' + s)
    swaps = rows(out / 'swaps.csv')
    require(
        len(swaps) == 16
        and float(swaps[0]['rms']) < 1.6
        and min(float(r['rms']) for r in swaps[1:]) > 14.0,
        'swapped corners',
    )
    controls = rows(out / 'control-omissions.csv')
    require(
        len(controls) == 60 and sum(float(r['free']) < float(r['flat']) for r in controls) == 48,
        'reference curvature',
    )
    levels = rows(out / 'cutoffs.csv')
    require(
        len(levels) == 8
        and float(levels[0]['rms']) > 12
        and 0.17 < float(levels[3]['u_minus_g']) < 0.19,
        'cutoff sensitivity',
    )
    print(
        f'Linear triangulation {gap:.4f} L–R. Checked predictions for five omissions, the sixth photo and all 16 pairings.'
    )
