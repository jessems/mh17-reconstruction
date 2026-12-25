"""Test a local plane at P06 in 1024 px images. Projective coordinates only."""
import csv
import json
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares

ids = ['J012', 'J007', 'J008']  # 110, 111, 114
labels = ['M', 'R', 'U', 'R1', 'L2', 'R2', 'L3', 'R3', 'L4', 'L']
sets = dict(near=[1, 9, 3, 4, 5], lower=[3, 4, 5, 6, 7, 8],
            no_left=[1, 3, 4, 5], above=[1, 9, 2, 3, 4, 5],
            extended=[1, 9, 3, 4, 5, 6, 7, 8])
T = np.array([[1/400, 0, -512/400], [0, 1/400, -288/400], [0, 0, 1.]])
base = Path('evidence/paths')


def load():
    hashes = {r['id']: r['sha256'] for r in csv.DictReader((base/'inventory.csv').open())}
    green = []
    for k in ids:
        path = base/(k+'.jpg')
        assert sha256(path.read_bytes()).hexdigest() == hashes[k]
        green.append(np.asarray(Image.open(path))[:, :, 1])
        assert green[-1].shape == (576, 1024)
    data = json.loads(Path('src/three.json').read_text())
    grids = json.loads(Path('src/path-readings.json').read_text())['grids']
    points = np.array([data[k]['controls'] + [grids[k]['marks'][0] if k != 'J008'
                          else [np.nan, np.nan]] for k in ids], float)
    cameras = {}
    for r in csv.DictReader(Path('three-cameras.csv').open()):
        cameras.setdefault(r['fit'], {})[r['image']] = np.array(
            [r[f'p{i}{j}'] for i in range(3) for j in range(4)], float).reshape(3, 4)
    return points, green, {k: np.stack([v[i] for i in ids]) for k, v in cameras.items()}


def save(name, columns, rows):
    with open('relief-'+name+'.csv', 'w', newline='') as f:
        table = csv.writer(f, lineterminator='\n')
        table.writerow(columns.split())
        for row in rows:
            table.writerow(['' if isinstance(a, float) and np.isnan(a) else a for a in row])


def project(P, X):
    a = X @ P.transpose(0, 2, 1)
    return a[..., :2] / a[..., 2:]


def solve(fun, start):
    result = least_squares(fun, start, ftol=1e-11, xtol=1e-11)
    assert result.success
    return result.x


def free_point(P, observed):
    mask = np.isfinite(observed[:, 0])
    cam, p = P[mask], observed[mask]
    mat = (cam[:, :2] - p[:, :, None]*cam[:, 2:]).reshape(-1, 4)
    start = np.linalg.lstsq(mat[:, [0, 1, 3]], -mat[:, 2], rcond=None)[0]

    def point(z):
        return np.array([z[0], z[1], 1, z[2]])

    return point(solve(lambda x: (project(cam, point(x))-p).ravel(), start))


def fit_plane(P, points, X, refs):
    # t = a*u + b*v + c for a point (u,v,1,t) in the existing projective frame.
    start = np.linalg.lstsq(X[refs, :3], X[refs, 3], rcond=None)[0]

    def residual(z):
        uv1 = np.c_[z[3:].reshape(-1, 2), np.ones(len(refs))]
        delta = project(P, np.c_[uv1, uv1 @ z[:3]]) - points[:, refs]
        return delta[np.isfinite(delta)]

    z = solve(residual, np.r_[start, X[refs, :2].ravel()])
    return z[:3], np.sqrt(2*np.mean(residual(z)**2))


def homographies(P, plane):
    return P @ np.vstack([np.eye(3), plane]) @ T


def warp(h, p):
    a = p @ h[:, :2].T + h[:, 2]
    return a[..., :2]/a[..., 2:]


def predict(H, xy):
    return np.stack([warp(h, xy) for h in H])


def constrained(H, p):
    def residual(xy):
        d = predict(H, xy) - p
        return d[np.isfinite(d)]
    return predict(H, solve(residual, p[0]))


def brightness(green, q):
    return np.stack([map_coordinates(g, xy[:, ::-1].T, order=1, output=float)
                     for g, xy in zip(green, q)])


def edges(fit, green, H, offsets, rows):
    # Align on the landmarks, then repeat with translations to align the old M picks.
    x = np.linspace(441, 451, 401)
    lines = [[], []]
    for mode, shift in [('plane', np.zeros_like(offsets)), ('centres', offsets)]:
        for y in range(361, 367):
            XY = np.c_[x, np.full_like(x, y)]
            G = brightness(green, np.stack([warp(h, XY+d) for h, d in zip(H, shift)]))
            for cut in [80, 90, 100, 110, 120]:
                crosses = []
                counts = []
                for v in G:
                    indices = np.where((v[:-1] <= cut) & (v[1:] > cut))[0]
                    counts.append(len(indices))
                    if len(indices):
                        i = indices[-1]
                        crosses.append(x[i]+(cut-v[i])*(x[i+1]-x[i])/(v[i+1]-v[i]))
                    else:
                        crosses.append(np.nan)
                rows.append([fit, mode, y, cut, *crosses, np.ptp(crosses), *counts])
                if cut == 100:
                    lines[int(mode == 'centres')].append(crosses)
    return np.transpose(lines, (0, 2, 1))


def main():
    points, green, cameras = load()
    planes, checks, boundaries, dark = [], [], [], []
    ui = {}
    for fit, P in cameras.items():
        X = np.stack([free_point(P, p) for p in points.transpose(1, 0, 2)])
        free = project(P, X[0])
        free_max = np.max(np.linalg.norm(free-points[:, 0], axis=1))
        for name, refs in sets.items():
            held = []
            for omit in [None]+refs:
                keep = [i for i in refs if i != omit]
                plane, rms = fit_plane(P, points, X, keep)
                H = homographies(P, plane)
                q = constrained(H, points[:, 0])
                err = np.linalg.norm(q-points[:, 0], axis=1)
                tag = labels[omit] if omit is not None else 'none'
                planes.append([fit, name, tag, *plane, rms, *q.ravel(), *err, max(err), free_max])
                if omit is not None:
                    z = constrained(H, points[:, omit])
                    test = np.linalg.norm(z-points[:, omit], axis=1)
                    held.append(np.nanmax(test))
                    checks.append([fit, name, tag, *test, held[-1]])
                    continue
                if fit == 'repeat' and name in ('near', 'lower'):
                    ui[name] = dict(refs=refs, q=q.round(4).tolist(), errors=err.round(4).tolist())
                if name != 'near':
                    continue
                m = np.stack([warp(np.linalg.inv(h), p) for h, p in zip(H, points[:, 0])])
                line = edges(fit, green, H, m-m[0], boundaries)
                xy = np.indices((13, 13)).reshape(2, -1).T[:, ::-1]+[434, 359]
                samples = predict(H, xy)
                values = brightness(green, samples)
                for j in range(len(xy)):
                    dark.append([fit, *xy[j], *samples[1:, j].ravel(), *values[:, j], max(values[:, j])])
                if fit == 'repeat':
                    i = [np.where((xy == loc).all(axis=1))[0].item() for loc in [[441, 365], [438, 364]]]
                    ui.update(left=points[:2, 9].tolist(), free=round(free_max, 4),
                              example=samples[:, i].round(4).tolist(), green=values[:, i].round(3).tolist(),
                              count=int(sum(values.max(axis=0) <= 40)), middle=m.round(4).tolist(),
                              edge=line.round(4).tolist(), H=H.tolist())
            if fit == 'repeat' and name in ui:
                ui[name]['check'] = round(max(held), 4)
    save('planes', 'fit group omitted a b c rms x110 y110 x111 y111 x114 y114 e110 e111 e114 worst free', planes)
    save('checks', 'fit group held e110 e111 e114 worst', checks)
    save('edges', 'fit registration row green x110 x111 x114 spread n110 n111 n114', boundaries)
    save('dark', 'fit x110 y110 x111 y111 x114 y114 g110 g111 g114 maximum', dark)
    main_edges = [r[7] for r in boundaries if r[0] == 'repeat' and r[3] == 100]
    ui['spreads'] = [round(float(np.median(s)), 4) for s in np.split(np.array(main_edges), 2)]
    Path('src/relief.json').write_text(json.dumps(ui, separators=(',', ':'), allow_nan=False)+'\n')
    print('planes, checks, edge scans, grid locations', *map(len, [planes, checks, boundaries, dark]))


if __name__ == '__main__':
    main()
