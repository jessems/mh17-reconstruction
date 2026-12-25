"""Reconstruct candidate axes from the published two-view NLR scan illustration.

Run from the repository root. Uses the image-line extraction and camera
calibration from estimate.py. Does not read a previous estimate or target.
"""
import csv
import itertools
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import label

from estimate import L, R, calibrate, backproject, pixel, bounds

# Approximate rows where each extracted trace disappears near the cockpit.
# S3 is especially ambiguous where its trace overlaps S2. The rows set a
# drawing reference and rank examples. They do not determine line directions.
T = np.array([424, 393, 373, 455, 458, 455])
S = np.array([365, 365, 344, 374, 313, 325])
perms = np.array(list(itertools.permutations(range(6))))
idx = np.arange(6)


def candidates(P, Q):
    planes = backproject(P, Q)
    # T1...T6 in the oblique panel, S1...S6 in the side panel, ordered by slope.
    B = np.array([[[a, b, np.array([0, 1, -y]) @ P] for b in planes[6:]]
                  for a, y in zip(planes[:6], T)])
    # Set the arbitrary origin on each infinite line at the chosen oblique row.
    anchors = np.linalg.solve(B[..., :3], -B[..., 3, None])[..., 0]
    axes = np.cross(B[:, :, 0, :3], B[:, :, 1, :3])
    axes /= np.linalg.norm(axes, axis=-1, keepdims=True)
    # Orient away from the visible endpoints toward decreasing image row.
    axes *= np.sign(axes[:, :, 2:])
    for camera, lines in [(P, L[:, None]), (Q, R[None])]:
        for step in (0, 1, 3):
            x, y = np.moveaxis(pixel(camera, anchors + step * axes), -1, 0)
            assert np.max(abs(x - lines[..., 0] * y - lines[..., 1])) < 1e-6
        assert (pixel(camera, anchors + axes)[..., 1] < pixel(camera, anchors)[..., 1]).all()
    return anchors, axes, pixel(Q, anchors)[..., 1]


def closest(E, D):
    # Residual = (I - d d^T)(point - anchor). Solve all assignments in batch.
    M = np.eye(3) - D[..., None] * D[..., None, :]
    points = np.linalg.solve(M.sum(1), (M @ E[..., None]).sum(1))[..., 0]
    offset = points[:, None] - E
    distance = np.sum(offset * D, axis=2)
    miss = offset - distance[..., None] * D
    assert np.max(abs(miss.sum(1))) < 1e-8
    assert distance.min() > 0
    return points, distance, np.linalg.norm(miss, axis=2)


def score(rows, side=S):
    # Criterion uses only image endpoint rows, before any concurrency fit.
    return np.mean(((rows - side) ** 2)[idx, perms], axis=1) ** .5


def bundle_spread(E, D, p):
    # Scatter in planes normal to the mean direction through p + s*n.
    n = D.mean(axis=1)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    result = []
    for s in [-4, -2, 0, 2, 4]:
        along = ((p[:, None] - E) * n[:, None]).sum(2) + s
        t = along / (D * n[:, None]).sum(2)
        assert t.min() > 0
        q = E + t[..., None] * D
        result.append(np.mean(((q - q.mean(1, keepdims=True)) ** 2).sum(2), axis=1) ** .5)
    return np.array(result).T


def shapes():
    # A diagnostic of local contrast and shape, separate from the 3D fit.
    grey = np.array(Image.open('evidence/010.jpg').convert('L'))
    seeds = [(476, 383), (769, 282), (534, 625)]
    result = []
    for x, y in seeds:
        measurements = []
        for threshold in [35, 45, 55, 65, 75]:
            components, _ = label(grey < threshold, np.ones((3, 3)))
            assert components[y, x]
            v, u = np.where(components == components[y, x])
            w, a = np.linalg.eigh(np.cov([u, v]))
            angle = np.degrees(np.arctan2(*a[::-1, 1])) % 180
            measurements.append([threshold, len(v), angle, np.sqrt(w[1] / w[0])])
        values = np.array(measurements)
        print('Photo seed', x, y, 'threshold, area, angle, ratio\n', values.round(2))
        # Reject a connected area that changes more than twofold over the sweep.
        if values[:, 1].max() < 2 * values[:, 1].min():
            result.append([x, y, *values[2, 2:].round(2).tolist()])
    assert len(result) == 2
    return result


def paired_gaps(E, D):
    """Closest approaches of two half-lines at a time, with no six-line fit."""
    gaps = []
    with open('pairwise.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['first', 'second', 'angle_deg', 'infinite_t1_m', 'infinite_t2_m',
                         'back_t1_m', 'back_t2_m', 'back_gap_m', 'mid_x_m', 'mid_y_m', 'mid_z_m'])
        for i, j in itertools.combinations(range(6), 2):
            A = np.stack([D[i], -D[j]], axis=1)
            b = E[j] - E[i]
            t = np.linalg.lstsq(A, b, rcond=None)[0]
            # Convex quadratic on the quadrant. Test the interior and both boundaries.
            feasible = [[max(D[i] @ b, 0), 0], [0, max(-D[j] @ b, 0)]]
            if min(t) >= 0:
                feasible.append(t)
            u = np.array(min(feasible, key=lambda v: np.linalg.norm(A @ v - b)))
            gap = np.linalg.norm(A @ u - b)
            gaps.append(gap)
            mid = np.mean(E[[i, j]] + D[[i, j]] * u[:, None], axis=0)
            angle = np.degrees(np.arccos(np.clip(D[i] @ D[j], -1, 1)))
            writer.writerow([f'T{i+1}', f'T{j+1}', *np.round([angle, *t, *u, gap, *mid], 8)])
    print('Two-ray gaps, min / median / max', min(gaps), np.median(gaps), max(gaps))


def main():
    e, d, rows = candidates(*calibrate()[:2])
    errors = score(rows)
    ranking = errors.argsort()
    k = ranking[0]
    E, D = e[idx, perms], d[idx, perms]
    paired_gaps(E[k], D[k])
    p, lengths, miss = closest(E, D)
    rms = np.sqrt(np.mean(miss ** 2, axis=1))
    scatter = bundle_spread(E, D, p)
    print('Pairing, endpoint row RMS px, position m, individual line misses m, RMS m')
    for j in ranking[:2]:
        print(perms[j] + 1, errors[j], p[j], miss[j], rms[j])
    print('Across all assignments', bounds(p), 'line RMS extrema', bounds(rms))
    print('Reference distances along backward rays', lengths.min(), lengths.max())
    print('Transverse RMS at -4, -2, 0, 2, 4 m', scatter[k], bounds(scatter))
    for r in [336, 354, 365]:
        v = S.copy()
        v[2] = r
        j = score(rows, v).argmin()
        print('S3 at', r, perms[j] + 1, p[j])
    keep = np.array([idx[idx != i] for i in idx])
    withheld = closest(E[k][keep], D[k][keep])[0]
    print('Omit one pair', bounds(withheld))
    offsets = withheld - E[k]
    print('Held-out misses', np.linalg.norm(np.cross(offsets, D[k]), axis=1))
    trials = []
    for width, cx, cy in itertools.product([.9, 1, 1.1], [297, 397, 497], [246, 346, 446]):
        a, b, _ = candidates(*calibrate(width=width, principal=(cx, cy))[:2])
        trials.extend(closest(a[idx, perms], b[idx, perms])[0])
    print('Camera x assignment trials', len(trials), bounds(trials))

    with open('trajectories.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['oblique', 'side', 'example', 'T_slope', 'T_intercept', 'S_slope',
                         'S_intercept', 'T_row_px', 'S_row_px', 'predicted_S_row_px', 'anchor_x_m',
                         'anchor_y_m', 'anchor_z_m', 'back_dx', 'back_dy', 'back_dz', 'example_miss_m'])
        for i, j in itertools.product(idx, idx):
            picked = perms[k, i] == j
            writer.writerow([f'T{i+1}', f'S{j+1}', int(picked), *L[i], *R[j], T[i], S[j],
                             rows[i, j], *e[i, j], *d[i, j], miss[k, i] if picked else ''])
    with open('assignments.csv', 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['row_rms_rank', *[f'T{i+1}_side' for i in idx], 'row_rms_px',
                         'x_m', 'y_m', 'z_m', 'line_rms_m', *[f'T{i+1}_miss_m' for i in idx],
                         *[f'spread_{s}m' for s in [-4, -2, 0, 2, 4]]])
        for rank, j in enumerate(ranking):
            writer.writerow([rank+1, *[f'S{i+1}' for i in perms[j]],
                             *np.round([errors[j], *p[j], rms[j], *miss[j], *scatter[j]], 8)])
    # The viewer recomputes the 720 fits locally. Round only the display inputs.
    data = dict(anchor=e.round(9).tolist(), axis=d.round(9).tolist(), side=rows.round(5).tolist(),
                obliqueRows=T.tolist(), sideRows=S.tolist(), shapes=shapes(),
                sample=(perms[k] + 1).tolist(), point=p[k].round(6).tolist(), sensitivity=bounds(trials))
    Path('src/tracks.json').write_text(json.dumps(data, separators=(',', ':')) + '\n')


if __name__ == '__main__':
    main()
