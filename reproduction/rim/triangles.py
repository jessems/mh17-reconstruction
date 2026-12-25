"""Direct two-picture tests for the P10 upper boundary.

No camera pose, lens model, 3D coordinates, estimate of scale or previous
outline is used. The separate check recomputes weights by signed areas.
"""

from itertools import combinations, permutations

import numpy as np
from scipy.spatial import Delaunay

from layers.io_utils import table
from . import photoset as pix


def weights(points, triangle):
    rhs = np.c_[points, np.ones(len(points))].T
    return np.linalg.solve(np.c_[triangle, np.ones(3)].T, rhs).T


def transfer(point, a, b):
    mesh = Delaunay(a)
    group = mesh.find_simplex(point)
    if group == -1:
        return None
    ids = mesh.simplices[group]
    w = weights(point[None], a[ids])[0]
    return w @ b[ids], ids, w


def measure(spec, marks, curves, out):
    rows, stations, tests, controls = [], [], [], []
    for v, w in permutations(spec['main'], 2):
        names = list(marks[v])
        a, b = [np.array([marks[key][r] for r in names]) for key in (v, w)]
        pts = pix.sample(curves[v], spec['frames'][v])
        results = []
        for step, pt in enumerate(pts):
            result = transfer(pt, a, b)
            if result is None:
                raise ValueError('The sampled arc reaches outside the marked region')
            q, ids, u = result
            results.append(q)
            stations.append(
                dict(
                    start=v,
                    held=w,
                    index=step,
                    x=pt[0],
                    y=pt[1],
                    triangle=' '.join(names[i] for i in ids),
                    a=u[0],
                    b=u[1],
                    c=u[2],
                    pred_x=q[0],
                    pred_y=q[1],
                    miss=pix.distance(q, curves[w]),
                )
            )
        score = np.median(pix.distance(np.array(results), curves[w]))
        # Let even the choice of a single enclosing triangle use the held
        # picture. This deliberately optimistic result is labelled as such.
        trials = []
        for triple in combinations(range(len(a)), 3):
            ids = list(triple)
            if np.linalg.matrix_rank(np.c_[a[ids], np.ones(3)]) < 3:
                continue
            u = weights(pts, a[ids])
            if u.min() < -1e-9:
                continue
            miss = np.median(pix.distance(u @ b[ids], curves[w]))
            tests.append(dict(start=v, held=w, triangle=' '.join(names[i] for i in ids), miss=miss))
            trials.append(miss)
        # Each control must lie inside the remaining control polygon. Leave
        # exterior points blank, recording them instead of extrapolating.
        ordinary = []
        for i, name in enumerate(names):
            ids = np.delete(np.arange(len(a)), i)
            result = transfer(a[i], a[ids], b[ids])
            support, miss = '', ''
            if result is not None:
                q, indices, _ = result
                support = ' '.join(names[j] for j in ids[indices])
                miss = np.linalg.norm(q - b[i])
                ordinary.append(miss)
            controls.append(dict(start=v, held=w, control=name, triangle=support, miss=miss))
        if not trials or not ordinary:
            raise ValueError('No enclosing triangles for the comparison')
        rows.append(
            dict(
                start=v,
                held=w,
                arc_px=score,
                n_controls=len(ordinary),
                median_control_px=np.median(ordinary),
                max_control_px=max(ordinary),
                triangles=len(trials),
                best_single_px=min(trials),
            )
        )
    out.mkdir(exist_ok=True, parents=True)
    table(out / 'two-images.csv', rows)
    table(out / 'triangle-stations.csv', stations)
    table(out / 'triangle-choices.csv', tests)
    table(out / 'triangle-controls.csv', controls)
    return rows, stations


def standalone(folder, originals, out):
    spec, marks = pix.inputs(folder)
    spec['frames'] = {v: spec['frames'][v] for v in spec['main']}
    photos = pix.images(spec, None, originals)
    edges = {
        v: pix.boundary(photos[v], spec['frames'][v], spec['reference_level'], spec['sigma_px'])
        for v in spec['main']
    }
    rows, _ = measure(spec, marks, edges, out)
    table(out / 'upper-edges.csv', [dict(view=v, x=x, y=y) for v in spec['main'] for x, y in edges[v]])
    print('From  Into     edge miss   largest control miss in pixels')
    for row in rows:
        print(row['start'], row['held'], f"{row['arc_px']:10.2f} {row['max_control_px']:12.2f}")
    return edges


def verify(folder, edges, out):
    from .verify import read, check, segments

    refs = {
        (r['view'], r['id']): np.array([float(r['x']), float(r['y'])])
        for r in read(folder / 'marks.csv')
    }

    def area(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])

    def predict(r, q):
        triangle = r['triangle'].split()
        a, b, c = (refs[r['start'], k] for k in triangle)
        w = np.array([area(q, b, c), area(a, q, c), area(a, b, q)]) / area(a, b, c)
        check(w.min() > -1e-6, 'triangle membership')
        return w @ np.array([refs[r['held'], k] for k in triangle])

    stations = read(out / 'triangle-stations.csv')
    controls = read(out / 'triangle-controls.csv')
    choices = read(out / 'triangle-choices.csv')
    check(len(stations) == 54 and len(controls) == 78, 'triangle inventory')
    for r in stations:
        pos = predict(r, np.array([float(r['x']), float(r['y'])]))
        delta = pos - [float(r['pred_x']), float(r['pred_y'])]
        check(np.linalg.norm(delta) < 1e-5, 'triangle coordinates')
        err = segments(pos, edges[r['held']])
        check(abs(err - float(r['miss'])) < 1e-5, 'triangle error')
    for r in controls:
        if r['triangle']:
            check(r['control'] not in r['triangle'].split(), 'control held out')
            pos = predict(r, refs[r['start'], r['control']])
            err = np.linalg.norm(pos - refs[r['held'], r['control']])
            check(abs(err - float(r['miss'])) < 1e-5, 'control miss')
    for r in choices:
        pts = np.array(
            [
                [float(a['x']), float(a['y'])]
                for a in stations
                if a['start'] == r['start'] and a['held'] == r['held']
            ]
        )
        err = segments(np.array([predict(r, q) for q in pts]), edges[r['held']])
        check(abs(np.median(err) - float(r['miss'])) < 1e-5, 'triangle choices')
    print(
        'Checked 54 predictions, all usable controls and',
        len(choices),
        'enclosing triangles by signed areas.',
    )
