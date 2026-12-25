"""Can a flat reference predict the upper edge of P10 in another photograph?"""

from itertools import product

import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree

from layers import cameras as cam
from layers.io_utils import document, table
from . import fit, triangles, photoset as pix

MODELS = ('plane', 'highest', 'raised')


def grid(spec):
    lo, hi, step = (spec[k] for k in ('height_min', 'height_max', 'step'))
    return np.linspace(lo, hi, round((hi - lo) / step) + 1)


def observations(spec, photos, level, sigma):
    return {
        k: pix.boundary(photos[k], spec['frames'][k], level, sigma)
        for k in spec['frames']
        if k in photos
    }


def pair_tests(spec, sol, curves, details=None):
    """Leave out all target pixels in the test view. Its controls remain in use."""
    heights = grid(spec)
    levels = np.r_[0.0, sol['highest'], heights]
    views = sol['views']
    scores, all_views = [], {}
    for anchor, v in enumerate(views):
        samples = pix.sample(curves[v], spec['frames'][v])
        model, pred = fit.transfer(sol, anchor, samples, levels)
        costs = {
            j: pix.distance(pred[:, 2:, j], curves[k]).mean(0)
            for j, k in enumerate(views)
            if j != anchor
        }
        for match, cost in costs.items():
            held = 3 - anchor - match
            target = views[held]
            best = np.argmin(cost)
            lines = dict(zip(MODELS, pred[:, [0, 1, best + 2], held].transpose(1, 0, 2)))
            errors = {
                model: np.median(pix.distance(line, curves[target])) for model, line in lines.items()
            }
            record = dict(
                start=v,
                match=views[match],
                held=target,
                height=heights[best],
                above_highest=heights[best] - levels[1],
                fit_mean_px=cost[best],
                at_limit=bool(best in (0, len(heights) - 1)),
                **errors,
            )
            scores.append(record)
            if details is not None:
                details.append(dict(**record, samples=samples, pred=lines, cost=cost))
        # This separate fit to the other two close views is used only when
        # testing an additional camera. None of its edge pixels enter the fit.
        joint = np.argmin(sum(costs.values()))
        all_views[v] = (
            dict(zip(MODELS, model[:, [0, 1, 2 + joint]].transpose(1, 0, 2))),
            heights[joint],
        )
    return scores, all_views


def evidence(spec, photos, sol, curves, out):
    """Probe light on both sides of the predicted edge. Never slide the probe."""
    details = []
    tests, shapes = pair_tests(spec, sol, curves, details)
    table(out / 'pairs.csv', tests)
    contrasts = []
    for entry in details:
        image = photos[entry['held']].convert('L')
        for blur in (0.8, 1.3, 2.0):
            gray = nd.gaussian_filter(np.asarray(image, float), blur)
            for step in (1, 2, 3):
                strengths = {k: pix.contrast(gray, line, step) for k, line in entry['pred'].items()}
                contrasts.append(
                    dict(
                        start=entry['start'], held=entry['held'], blur=blur, distance=step, **strengths
                    )
                )
    table(out / 'contrast.csv', contrasts)
    costs = [
        dict(start=r['start'], match=r['match'], height=h, mean_px=err)
        for r in details
        for h, err in zip(grid(spec), r.pop('cost'))
    ]
    table(out / 'profiles.csv', costs)
    return details, shapes


def checks(spec, marks, sol, curves, shapes, out):
    """Keep the three extra exposures out of the height estimation."""
    rows, poses, plots = [], [], []
    for v in spec['extra']:
        if v not in curves:
            continue
        frame = spec['frames'][v]
        main_f = frame.get('trial_focal_px', spec['focal_px'])
        tests = [('base', main_f, None)]
        tests += [
            ('focal', f, None)
            for f in ([1000, 1500, 3000, 4500, 6000] if v == 'C' else [2600, 3200, 3600])
        ]
        tests += [('omit', main_f, k) for k in marks[v]]
        for kind, focal, skip in tests:
            points = {k: p for k, p in marks[v].items() if k != skip}
            project, names, residuals = fit.extra_pose(sol, points, frame, focal)
            error = np.sqrt(np.mean(residuals**2))
            unused = ''
            if skip:
                xyz = sol['P'][sol['names'].index(skip)]
                unused = np.linalg.norm(project(xyz[None])[0] - marks[v][skip])
            poses.append(
                dict(
                    view=v,
                    trial=kind,
                    omitted=skip or '',
                    focal=focal,
                    n=len(names),
                    rms_px=error,
                    omitted_px=unused,
                )
            )
            edge = cKDTree(curves[v])
            for anchor, (xyz, h) in shapes.items():
                lines = {k: project(x) for k, x in xyz.items()}
                errors = {k: np.median(edge.query(line)[0]) for k, line in lines.items()}
                rows.append(
                    dict(
                        view=v,
                        trial=kind,
                        omitted=skip or '',
                        focal=focal,
                        start=anchor,
                        height=h,
                        **errors,
                    )
                )
                if kind == 'base':
                    plots.append(dict(start=anchor, held=v, height=h, pred=lines, **errors))
    table(out / 'other-poses.csv', poses)
    table(out / 'other-photos.csv', rows)
    return plots


def summarise(short, label, sol, rows):
    return dict(
        trial=short,
        choice=label,
        n=len(sol['P']),
        rms_px=sol['quality']['rms'],
        highest=sol['highest'],
        min_height=min(r['height'] for r in rows),
        max_height=max(r['height'] for r in rows),
        above=sum(int(r['above_highest'] > 0) for r in rows),
        at_limit=sum(r['at_limit'] for r in rows),
        beats_plane=sum(int(r['raised'] < r['plane']) for r in rows),
        beats_highest=sum(int(r['raised'] < r['highest']) for r in rows),
    )


def alternatives(spec, marks, photos, sol, curves, out):
    summary, all_rows = [], []

    def store(case, label, test, edges):
        rows, _ = pair_tests(spec, test, edges)
        all_rows.extend(dict(trial=case, choice=label, **r) for r in rows)
        summary.append(summarise(case, label, test, rows))

    store('main', '13 marks', sol, curves)
    settings = []
    for level, sigma in product(spec['levels'], (0.8, spec['sigma_px'], 2.0)):
        edges = {}
        for v in spec['main']:
            reason = ''
            try:
                edges[v] = pix.boundary(photos[v], spec['frames'][v], level, sigma)
            except ValueError as exc:
                reason = str(exc)
            settings.append(dict(level=level, sigma=sigma, view=v, available=v in edges, reason=reason))
        if len(edges) == len(spec['main']):
            store('edge', f'{level} at {sigma}', sol, edges)
    table(out / 'edge-attempts.csv', settings)
    for f, k in product((2600, 2944, 3200, 3600), (-0.05, 0.0, 0.05)):
        test = fit.solve(spec, marks, focal=f, k=k)
        if not test['quality']['positive'] or not test['quality']['converged'] or not test['same_side']:
            raise ValueError(f'Unsettled lens fit {f} {k}')
        store('lens', f'f {f} k {k}', test, curves)
    omitted = []
    for name in sol['names']:
        test = fit.solve(spec, marks, omit=name)
        if not test['quality']['positive'] or not test['quality']['converged'] or not test['same_side']:
            raise ValueError('Unsettled control fit after dropping ' + name)
        store('omit', name, test, curves)
        obs = np.array([marks[v][name] for v in spec['main']]) + test['origin']
        pt = cam.triangulate(test['cam'], obs[None])[0]
        h = (pt - test['mid']) @ test['axes'][2] / test['unit']
        for i, held in enumerate(spec['main']):
            # An ordinary control, withheld from the camera fit in all views.
            q = cam.triangulate(test['cam'], obs[None], [k for k in range(3) if k != i])
            miss = np.linalg.norm(cam.project(test['cam'], q)[0, i] - obs[i])
            omitted.append(dict(control=name, held=held, height_all_three=h, omitted_px=miss))
    starts = []
    for base, order in product(range(3), range(4)):
        test = fit.solve(spec, marks, base=base, order=order)
        ok = test['quality']['positive'] and test['quality']['converged'] and test['same_side']
        starts.append(
            dict(base=spec['main'][base], order=order, **test['quality'], same_side=test['same_side'])
        )
        if ok:
            store('start', f'{spec["main"][base]} {order}', test, curves)
    table(out / 'controls.csv', omitted)
    table(out / 'starts.csv', starts)
    table(out / 'trials.csv', summary)
    table(out / 'sensitivity.csv', all_rows)
    return summary


def measure(public, out, folder=pix.HERE, originals=None):
    spec, marks = pix.inputs(folder)
    photos = pix.images(spec, public, originals)
    sol = fit.solve(spec, marks)
    if not (sol['quality']['positive'] and sol['quality']['converged'] and sol['same_side']):
        raise ValueError('Check base camera fit before interpreting heights')
    out.mkdir(exist_ok=True, parents=True)
    curves = observations(spec, photos, spec['reference_level'], spec['sigma_px'])
    details, shapes = evidence(spec, photos, sol, curves, out)
    extras = checks(spec, marks, sol, curves, shapes, out)
    two, stations = triangles.measure(spec, marks, curves, out)
    for entry in details:

        def same(row):
            return row['start'] == entry['start'] and row['held'] == entry['held']

        entry['direct'] = next(row for row in two if same(row))
        entry['transfer'] = [row for row in stations if same(row)]
    table(out / 'heights.csv', [dict(id=k, height=h) for k, h in zip(sol['names'], sol['heights'])])
    document(out / 'geometry.json', {k: v for k, v in sol.items() if k != 'quality'})
    document(out / 'three-view.json', {k: dict(height=h, xyz=p) for k, (p, h) in shapes.items()})
    header = {}
    for v in spec['frames']:
        if v not in photos:
            continue
        photos[v].save(out / (v + '.jpg'), quality=95, subsampling=0)
        header[v] = dict(
            size=photos[v].size,
            marks=marks[v],
            bounds=spec['frames'][v]['search_ltrb'],
            edge=curves[v],
            source=spec['frames'][v]['source'],
        )
    document(
        out / 'viewer.json',
        dict(
            main=spec['main'],
            pairs=details,
            other=extras,
            highest=sol['highest'],
            frames=header,
            step=spec['step'],
        ),
    )
    print('From 13 round centres alone, RMS', round(sol['quality']['rms'], 3), 'px')
    print('Start   Fit  Hold     offset   plane    highest     raised   (errors in native pixels)')
    for r in details:
        print(
            r['start'],
            r['match'],
            r['held'],
            *(f"{r[k]:9.3f}" for k in ('height', 'plane', 'highest', 'raised')),
        )
    trials = alternatives(spec, marks, photos, sol, curves, out)
    print(
        'Ran', len(trials), 'choices of edge, lens, marks and initialization, including the base case.'
    )
