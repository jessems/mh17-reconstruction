"""Fit an H03 pinhole camera in the local July panel frame. Run at the project root."""
import csv
import hashlib
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.optimize import least_squares

cv.setNumThreads(1)
out = Path('evidence/field-pose')
out.mkdir(exist_ok=True)
with Path('evidence/cockpit-state/sources.csv').open() as f:
    source = next(r for r in csv.DictReader(f) if r['id'] == 'H03')
photo = Path(source['path'])
assert hashlib.sha256(photo.read_bytes()).hexdigest() == source['sha256']
center = np.array(cv.imread(str(photo)).shape[1::-1]) / 2
panel = json.loads(Path('evidence/cockpit-state/model.json').read_text())['panel']
tests = ['P10', 'below', 'P11']
controls = [k for k, p in panel.items() if p['keep'] and k not in tests]
names = controls + tests
assert len(controls) == 10 and all(panel[n]['keep'] for n in tests)
train = np.arange(len(controls))
x = np.array([panel[n]['x'] for n in names])
uv = np.array([panel[n]['obs']['H03'] for n in names])
origin = x[train].mean(axis=0)
X = x - origin
_, singular, axes = np.linalg.svd(X[train], full_matrices=False)
# Define the sign of the panel normal for reporting only.
M = np.array(json.loads(Path('evidence/aircraft/cameras.json').read_text())['panel']['J012']['M'])
if axes[2] @ (-M[:, :3].T @ M[:, 3] - origin) < 0:
    axes[2] *= -1
normal = axes[2]


def norm(a):
    return np.linalg.norm(a, axis=-1)


def angle(a, b):
    return np.degrees(np.arccos(np.clip(a @ b / (norm(a)*norm(b)), -1, 1)))


def seeds(a, b, c, f):
    k = np.array([[f, 0., c[0]], [0., f, c[1]], [0., 0., 1.]])
    _, rotations, translations, _ = cv.solvePnPGeneric(a, b, k, None, flags=cv.SOLVEPNP_SQPNP)
    for r, t in zip(rotations, translations):
        yield np.r_[r.ravel(), t.ravel()]
    # Start on both sides of the shallow-plane tilt ambiguity, then restore relief.
    m = a.mean(axis=0)
    _, _, basis = np.linalg.svd(a - m, full_matrices=False)
    if np.linalg.det(basis) < 0:
        basis[2] *= -1
    q = (a - m) @ basis.T
    q[:, 2] = 0
    _, rotations, translations, _ = cv.solvePnPGeneric(q, b, k, None, flags=cv.SOLVEPNP_IPPE)
    for r, t in zip(rotations, translations):
        rotation = cv.Rodrigues(r)[0] @ basis
        yield np.r_[cv.Rodrigues(rotation)[0].ravel(), t.ravel() - rotation @ m]


def project(a, p, f, c):
    q = a @ cv.Rodrigues(p[:3])[0].T + p[3:6]
    return q[:, :2] * f / q[:, 2:] + c


def fit(a, b, c, fixed=None):
    """Only training observations enter this function, including seed and branch selection."""
    results = []
    for f in ([fixed] if fixed else [450., 1500., 6000.]):
        for seed in seeds(a, b, c, f):
            res = least_squares(lambda p: (project(a, p, f, c) - b).ravel(), seed, x_scale='jac')
            if fixed is None:
                res = least_squares(lambda p: (project(a, p, np.exp(p[6]), c) - b).ravel(),
                                    np.r_[res.x, np.log(f)], x_scale='jac',
                                    bounds=([-np.inf]*6 + [np.log(300)], [np.inf]*6 + [np.log(20000)]))
            p = res.x[:6]
            R = cv.Rodrigues(p[:3])[0]
            v = -R.T @ p[3:]
            if res.success and (a @ R[2] + p[5]).min() > 0:
                results.append((norm(res.fun) / np.sqrt(len(a)), fixed or np.exp(res.x[6]), v, p))
    unique = []
    for result in sorted(results, key=lambda s: s[0]):
        _, f, v, _ = result
        if not any(abs(np.log(f/g)) < .001 and angle(v, w) < .01 for _, g, w, _ in unique):
            unique.append(result)
    assert unique
    return unique


rows, errors, models = [], [], {}


def run(tag, idx=train, c=center, fixed=None, points=X):
    solutions = fit(points[idx], uv[idx], c, fixed)
    for i, (rms, f, v, p) in enumerate(solutions, 1):
        key = f'{tag}-{i}'
        R = cv.Rodrigues(p[:3])[0]
        depth = points @ R[2] + p[5]
        assert depth.min() > 0
        pred = project(points, p, f, c)
        d = norm(pred - uv)
        assert abs(np.sqrt(np.mean(d[idx]**2)) - rms) < 1e-7
        transform = np.c_[R, p[3:] - R @ origin]
        q = (points + origin) @ transform[:, :3].T + transform[:, 3]
        assert np.allclose(pred, c + f * q[:, :2]/q[:, 2:])
        models[key] = dict(M=transform.tolist(), eye=(v + origin).tolist(),
                           principal=c.tolist(), focal=f, training=[names[j] for j in idx],
                           flattened=points is not X)
        rows.append([key, len(idx), *c, f, norm(v), angle(v, normal), angle(v, solutions[0][2]),
                     rms, *d[-3:]])
        for j, name in enumerate(names):
            role = 'control' if j in idx else 'opening' if name in tests else 'omitted'
            errors.append([key, name, role, *uv[j], *pred[j], d[j], depth[j]])


run('free')
for f in [300, 450, 600, 800, 1000, 1200, 1500, 1800, 2400, 3200, 5000, 10000, 20000]:
    run(f'f{f}', fixed=float(f))
for j in train:
    run(f'omit-{names[j]}', idx=train[train != j])
for dx in (-120, 0, 120):
    for dy in (-80, 0, 80):
        if dx or dy:
            run(f'offset{dx:+d}{dy:+d}', c=center+[dx, dy])
run('flat', points=X - np.outer(X @ normal, normal))


def table(name, header, values):
    with (out/name).open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header.split())
        for row in values:
            writer.writerow([round(float(v), 6) if isinstance(v, (np.floating, float)) else v for v in row])


table('fits.csv', 'fit n cx cy focal_px range_local normal_deg from_best_deg control_rms_px P10_px below_px P11_px', rows)
table('errors.csv', 'fit feature role x y predicted_x predicted_y miss_px depth_local', errors)
(out/'poses.json').write_text(json.dumps(dict(origin=origin.tolist(), normal=normal.tolist(),
                                             singular=singular.tolist(), poses=models), indent=2)+'\n')
print(len(rows), 'camera fits. Primary solution', rows[0])
