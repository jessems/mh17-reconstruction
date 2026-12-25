"""Independent check in normalized camera coordinates. Run from project root."""
from pathlib import Path
import csv
import json

import numpy as np
from PIL import Image
from scipy.optimize import least_squares


def table(name):
    with open(name+'.csv') as f:
        return list(csv.DictReader(f))


def array(row, keys):
    return np.array([float(row[k]) if row[k] else np.nan for k in keys])


def close(x, y, tol=1e-5):
    np.testing.assert_allclose(x, y, atol=tol, rtol=0, equal_nan=True)


def dehom(v):
    return v[..., :2]/v[..., 2:]


names = ['J012', 'J007', 'J008']
photos = ['110', '111', '114']
camera = table('three-cameras')
data = json.loads(Path('src/relief.json').read_text())
g = json.loads(Path('src/path-readings.json').read_text())['grids']
extra = json.loads(Path('src/row-readings.json').read_text())
g['J008'] = extra['J008']
sites = {}
images = []
for k in names:
    l, m, r = g[k]['marks']
    row = g[k]['rows']
    for label, p in zip(['L', 'M', 'R', 'U', 'R1', 'L2', 'R2', 'L3', 'R3', 'L4'],
                        [l, m, r, g[k].get('upper') or extra['upper'][k],
                         row[0][1], *row[1], *row[2], row[3][0]]):
        sites.setdefault(label, []).append(p or [np.nan, np.nan])
    im = np.asarray(Image.open('evidence/paths/'+k+'.jpg'))
    x, y, w, h = json.loads(Path('src/streak.json').read_text())[k]['tile']
    assert np.array_equal(im[y:y+h, x:x+w], np.asarray(Image.open('evidence/paths/'+k+'-streak.png')))
    images.append(im[:, :, 1].astype(float))

sites = {key: np.array(val) for key, val in sites.items()}
sets = dict(near='R L R1 L2 R2', lower='R1 L2 R2 L3 R3 L4', no_left='R R1 L2 R2',
            above='R L U R1 L2 R2', extended='R L R1 L2 R2 L3 R3 L4')
planes = table('relief-planes')
checks = {(r['fit'], r['group'], r['held']): r for r in table('relief-checks')}
edges = table('relief-edges')
grid = table('relief-dark')
assert [len(t) for t in [planes, checks, edges, grid]] == [272, 232, 480, 1352]


def solve_point(A, points):
    # Linear initialisation from the stacked camera equations, followed by LM.
    good = np.isfinite(points[:, 0])
    B, p = A[good], points[good]
    mat = (B[:, :2] - p[..., None]*B[:, 2:3]).reshape(-1, A.shape[-1])
    u = np.linalg.svd(mat)[2][-1]
    res = least_squares(lambda a: (dehom(B @ np.r_[a, 1])-p).ravel(), u[:-1]/u[-1],
                        method='lm', ftol=1e-13)
    assert res.success
    q = dehom(A @ np.r_[res.x, 1])
    return q, np.linalg.norm(q-points, axis=1)


def bilinear(G, points):
    x, y = points.T
    u, v = np.floor(points).astype(int).T
    assert u.min() >= 0 and v.min() >= 0 and u.max()+1 < 1024 and v.max()+1 < 576
    return ((1+u-x)*((1+v-y)*G[v, u]+(y-v)*G[v+1, u]) +
            (x-u)*((1+v-y)*G[v, u+1]+(y-v)*G[v+1, u+1]))


def pixels(H, xy):
    return dehom(np.c_[xy, np.ones(len(xy))] @ H.T)


def check_edges(fit, H):
    middle = np.array([dehom(np.linalg.solve(h, np.r_[p, 1])) for h, p in zip(H, sites['M'])])
    if fit == 'repeat':
        close(middle, data['middle'], .000051)
        close(H, data['H'])
    x = np.arange(441*40, 451*40+1)/40
    rows = [r for r in edges if r['fit'] == fit]
    assert len(rows) == 60
    for r in rows:
        alt, y, cutoff = int(r['registration'] == 'centres'), int(r['row']), int(r['green'])
        offset = alt*(middle-middle[0])
        columns, first = [], []
        for h, img, channel, shift in zip(H, images, photos, offset):
            xy = np.c_[x, np.full_like(x, y)] + shift
            levels = bilinear(img, pixels(h, xy))
            crossings = np.flatnonzero(np.diff((levels > cutoff).astype(int)) == 1)
            assert len(crossings) == int(r['n'+channel]) > 0
            for target, j in [(columns, crossings[-1]), (first, crossings[0])]:
                target.append(np.interp(cutoff, levels[j:j+2], x[j:j+2]))
        close(columns, array(r, ['x'+p for p in photos]))
        close(np.ptp(columns), float(r['spread']))
        comp.setdefault((fit, y, cutoff), {})[alt] = (np.ptp(columns), np.ptp(first))
        if fit == 'repeat' and cutoff == 100:
            close(columns, np.array(data['edge'])[alt, :, y-361], .000051)


comp, passing = {}, {}
for fit in sorted(set(r['fit'] for r in camera)):
    P = np.stack([array(next(r for r in camera if r['fit'] == fit and r['image'] == k),
                        [f'p{i}{j}' for i in range(3) for j in range(4)]).reshape(3, 4) for k in names])
    free = solve_point(P, sites['M'])[1].max()
    for r in [r for r in planes if r['fit'] == fit]:
        group, omit = r['group'], r['omitted']
        coeff = array(r, 'abc')
        A = P[:, :, :3] + P[:, :, 3:]*coeff
        q, err = solve_point(A, sites['M'])
        close(q.ravel(), array(r, [k+p for p in photos for k in 'xy']))
        close(err, array(r, ['e'+p for p in photos]))
        close([err.max(), free], array(r, ['worst', 'free']))
        # Independently optimise each reference at the reported plane.
        refs = [s for s in sets[group].split() if s != omit]
        pairs = [solve_point(A, sites[s]) for s in refs]
        close(np.sqrt(np.nanmean([e**2 for _, e in pairs])), float(r['rms']))
        # At the fitted references the derivative of SSE w.r.t. plane tilt
        # and offset should be zero. Check in units of each column norm.
        gradient, norms = np.zeros(3), np.zeros(3)
        for name, (pred, _) in zip(refs, pairs):
            uv = np.linalg.solve(A[0], np.r_[pred[0], 1])
            uv /= uv[2]
            derivative = (P[:, :2, 3]-P[:, 2:, 3]*pred)/(A @ uv)[:, 2:]
            gradient += np.nansum((pred-sites[name])*derivative)*uv
            norms += np.sum(derivative**2)*uv**2
        assert max(abs(gradient/np.sqrt(norms))) < 1e-4
        if omit != 'none':
            check = checks[fit, group, omit]
            errors = solve_point(A, sites[omit])[1]
            close(errors, array(check, ['e'+p for p in photos]))
            close(np.nanmax(errors), float(check['worst']))
            continue
        if fit == 'repeat' and group in ('near', 'lower'):
            close(q, data[group]['q'], .000051)
            close(err, data[group]['errors'], .000051)
            close(free, data['free'], .000051)
            close(max(float(checks[fit, group, n]['worst']) for n in refs), data[group]['check'], .000051)
        if group != 'near':
            continue
        H = A @ np.linalg.inv(A[0])
        check_edges(fit, H)
        locations = [s for s in grid if s['fit'] == fit]
        xy = np.array([array(s, ['x110', 'y110']) for s in locations])
        assert set(map(tuple, xy)) == {(x, y) for x in range(434, 447) for y in range(359, 372)}
        spots = np.stack([pixels(h, xy) for h in H])
        green = np.stack([bilinear(img, t) for img, t in zip(images, spots)])
        for j, s in enumerate(locations):
            close(spots[1:, j].ravel(), array(s, ['x111', 'y111', 'x114', 'y114']))
            close(green[:, j], array(s, ['g'+p for p in photos]))
            close(green[:, j].max(), float(s['maximum']))
        passing[fit] = set(map(tuple, xy[green.max(axis=0) <= 40]))
        if fit == 'repeat':
            for i, spot in enumerate([(441, 365), (438, 364)]):
                j = list(map(tuple, xy)).index(spot)
                close(spots[:, j], np.array(data['example'])[:, i], .000051)
                close(green[:, j], np.array(data['green'])[:, i], .00051)
assert len(comp) == 240 and len(passing) == 8
assert len(passing['repeat']) == data['count'] == 12
assert len(set.intersection(*passing.values())) == 5
assert sum((441, 365) in p for p in passing.values()) == 5
assert all((438, 364) in p for p in passing.values())
for alt in range(2):
    close(np.median([comp['repeat', y, 100][alt][0] for y in range(361, 367)]),
          data['spreads'][alt], .000051)
exceptions = [k for k, t in comp.items() if t[0][0] >= t[1][0]]
assert set(exceptions) == {('width1', 361, 120), ('width1.25', 361, 120), ('width1.25', 365, 120)}
first_exceptions = {k for k, t in comp.items() if t[0][1] >= t[1][1]}
assert first_exceptions == {(fit, 366, 90) for fit in passing}
# Keep the same crossings and translate each set horizontally only.
distances = np.array(data['edge'][0]) - np.array(data['middle'])[:, 0, None]
close(np.median(np.ptp(distances, axis=0)), 4.32, .005)
print('Reversals using last and first crossings', len(exceptions), len(first_exceptions))
print('Verified 272 plane fits, 232 excluded sites, 480 edge profiles and 1,352 grid samples')
