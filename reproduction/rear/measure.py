"""Which rear photographs could show the 17 outlined sites?

The cameras are fitted from front image coordinates and 15 potential ties to
the backs. No 3D placement, aircraft dimensions or inferred paths enter.
"""

import json
import numpy as np
import cv2 as cv
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

from layers import cameras as geo
from layers.io_utils import table
from . import post
from .inputs import HERE, audit, inputs, photographs, read

cv.setNumThreads(1)


def length(a):
    return np.linalg.norm(a, axis=-1)


def post_distance(point, polygon):
    """Positive inside, negative outside. Euclidean distance to nearest side."""
    a = np.asarray(polygon, float)
    b = np.roll(a, -1, axis=0)
    d = b - a
    u = point - a
    t = np.clip((d * u).sum(1) / (d * d).sum(1), 0, 1)
    margin = length(u - d * t[:, None]).min()
    cross = d[:, 0] * u[:, 1] - d[:, 1] * u[:, 0]
    return margin if np.all(cross >= 0) else -margin


def classify(point, spec, v):
    if not all(0 <= q < r for q, r in zip(point, spec['size'])):
        return 'off frame'
    if post_distance(point, spec['post_interiors'][v]) >= 0:
        return 'post'
    return 'unchecked'


def target_points(cam, front, data):
    result = []
    for group in ('link', 'A-area', 'A-box', 'B-area', 'B-box', 'detail'):
        for label, obs in data[group].items():
            use = [i for i, v in enumerate(front) if v in obs]
            xy = np.array([obs.get(v, [0, 0]) for v in front])[None]
            # Each location has its own 3D point. Nothing is fitted to the backs here.
            xyz = geo.triangulate(cam, xy, use)[0]
            if np.min((cam['R'][:, 2] @ xyz + cam['t'][:, 2])[use]) <= 0:
                raise ValueError('Point behind a front camera')
            pred = geo.project(cam, xyz[None])[0]
            err = length((pred - xy[0])[use])
            result.append(dict(group=group, point=label, xyz=xyz, max_front_px=err.max()))
    return result


def rear_camera(xyz, obs, f, k, centre, loss):
    # Start from unit focal length coordinates, then minimise in observed pixels.
    rays = geo.rays(obs, centre, f, k)
    ok, rot, translation = cv.solvePnP(
        xyz, (rays[:, :2] / rays[:, 2:]).copy(), np.eye(3), None, flags=cv.SOLVEPNP_SQPNP
    )
    if not ok:
        raise ValueError('No rear pose')

    def camera(p):
        return dict(
            R=Rotation.from_rotvec(p[:3]).as_matrix()[None], t=p[3:][None], f=f, k=k, centre=centre
        )

    def residual(p):
        return (geo.project(camera(p), xyz)[:, 0] - obs).ravel()

    fit = least_squares(residual, np.r_[rot.ravel(), translation.ravel()], loss=loss, f_scale=3.0)
    if not fit.success:
        raise ValueError('Rear fit did not converge')
    return camera(fit.x)


def variants(spec):
    # These are one-at-a-time challenges, not a random sample or a posterior.
    yield 'main', {}
    for focal in spec['focals']:
        for k in spec['radial']:
            if (focal, k) == (spec['focal'], spec['distortion']):
                continue
            yield f'lens-{focal}-{k:g}', dict(focal=focal, radial=k)
    for j, v in enumerate(spec['front'][1:], 1):
        yield 'start-' + v, dict(base=j)
    for i in range(1, 4):
        yield 'orientation-' + str(i), dict(order=i)
    for name in spec['front_controls']:
        yield 'front-' + name, dict(drop_front=name)
    for name in spec['rear_controls']:
        yield 'rear-' + name, dict(drop_rear=name)
    yield 'rear-squared', dict(loss='linear')
    yield 'include-fold', dict(add=True)
    for scale in (0.9, 1.1):
        yield f'rear-zoom-{scale:g}', dict(scale=scale)


def fit_front(spec, data, choice):
    visible = [n for n in spec['front_controls'] if n != choice.get('drop_front')]
    front = spec['front']
    xy = np.array([[data['front'][n][v] for v in front] for n in visible])
    centre = np.array(spec['size']) / 2
    f = choice.get('focal', spec['focal'])
    k = choice.get('radial', spec['distortion'])
    camera, points, quality = geo.fit(xy, centre, f, k, choice.get('base', 0), choice.get('order', 0))
    if not quality['positive'] or not quality['converged']:
        raise ValueError('Front fit failed to converge with positive depth')
    loc = target_points(camera, front, data)
    return dict(names=visible, cam=camera, xyz=points, points=loc, rms=quality['rms'])


def fit_rear(spec, data, view, front, choice, omit=None):
    main = front['cam']
    f = main['f'] * choice.get('scale', 1)
    k = main['k']
    labels = [n for n in spec['rear_controls'] if n != choice.get('drop_rear')]
    if choice.get('add'):
        labels.append(spec['holdout'])
    if omit in labels:
        labels.remove(omit)
    X = {p['point']: p['xyz'] for p in front['points'] if p['group'] == 'link'}
    loc = np.array([X[n] for n in labels])
    points = np.array([data['link'][n][view] for n in labels])
    camera = rear_camera(loc, points, f, k, main['centre'], choice.get('loss', 'soft_l1'))
    all_x = np.array([p['xyz'] for p in front['points']])
    if np.min(all_x @ camera['R'][0, 2] + camera['t'][0, 2]) <= 0:
        raise ValueError('Point behind rear camera')
    observations = geo.project(camera, all_x)[:, 0]
    return camera, labels, observations


def transfer_plane(spec, data, v, maps):
    """Rival model using image positions alone. Allow the plane to fit every link."""
    groups = spec['rear_controls']

    def xy(ids, photo):
        return np.array([data['link'][p][photo] for p in ids])

    def solve(ids, key):
        a, b = xy(ids, 'J012'), xy(ids, v)
        h = geo.homography(a, b)
        # Normalise the denominator near the measured area. Optimise image error.
        ref = a.mean(0)
        den = h[2] @ np.r_[ref, 1]
        H = h @ np.array([[1, 0, ref[0]], [0, 1, ref[1]], [0, 0, 1]]) / den

        def send(x, p):
            m = np.r_[p, 1.0].reshape(3, 3)
            predicted = m @ np.r_[x - ref, 1.0]
            return predicted[:2] / predicted[2]

        def residual(p):
            return (np.array([send(x, p) for x in a]) - b).ravel()

        result = least_squares(residual, H.ravel()[:-1], loss='soft_l1', f_scale=3.0)
        if not result.success:
            raise ValueError('Flat fit failed')
        maps[key] = np.r_[result.x, 1].reshape(3, 3) @ np.array(
            [[1, 0, -ref[0]], [0, 1, -ref[1]], [0, 0, 1]]
        )
        return lambda x: send(x, result.x)

    main = solve(groups, 'main')
    for name in groups + [spec['holdout']]:
        other = solve([i for i in groups if i != name], name) if name in groups else main
        x, y = other(np.array(data['link'][name]['J012']))
        dist = length(np.array([x, y]) - data['link'][name][v])
        yield dict(view=v, group='link', point=name, x=x, y=y, held_error=dist)
    for group in ('A-area', 'B-area', 'detail'):
        for n, pts in data[group].items():
            x, y = main(np.array(pts['J012']))
            yield dict(view=v, group=group, point=n, x=x, y=y, held_error='')


def summarize(spec, site_names, projections, tests, omissions):
    for v in spec['rear']:
        held = [
            r['error_px']
            for r in tests
            if r['view'] == v
            and r['used'] == 0
            and (r['run'] == 'main' or r['run'] == 'rear-' + r['point'])
        ]
        if len(held) != len(spec['rear_controls']) + 1:
            raise ValueError('Incomplete omitted landmark check')
        largest = max(r['error_px'] for r in omissions if r['view'] == v)
        for name in [*site_names, 'U', 'G', 'D', 'T']:
            values = [r for r in projections if r['view'] == v and r['point'] == name]
            main = next(r for r in values if r['run'] == 'main' and r['group'] in ('A-area', 'detail'))
            d = [r['post_margin_px'] for r in values]
            yield dict(
                view=v,
                point=name,
                x=main['x'],
                y=main['y'],
                main=main['where'],
                n=len(values),
                post=sum(r['where'] == 'post' for r in values),
                off=sum(r['where'] == 'off frame' for r in values),
                min_x=min(r['x'] for r in values),
                max_x=max(r['x'] for r in values),
                min_y=min(r['y'] for r in values),
                max_y=max(r['y'] for r in values),
                smallest_margin=min(d),
                largest_margin=max(d),
                median_check_px=np.median(held),
                max_check_px=max(held),
                clearance_px=min(d) - max(held),
                max_stress_px=largest,
                stress_clearance_px=min(d) - largest,
                min_fraction=min(r['fraction'] for r in values),
                max_fraction=max(r['fraction'] for r in values),
                outside_hull_px=main['outside_hull_px'],
            )


def measure(folder, out, originals=None, check=False):
    out.mkdir(parents=True, exist_ok=True)
    spec, data = inputs(folder)
    if check:
        audit(read(HERE / 'design.json'))
    images = dict(photographs(spec, originals))
    if set(images) != set(spec['front'] + spec['rear']):
        raise ValueError('Missing photo')
    print(
        'Identified all seven working photos. Fitting', len(spec['front_controls']), 'front landmarks.'
    )
    tests = post.prepare(spec, originals)
    # Some rejected pairs sit close to the projective horizon of the bad map.
    # Keep all available digits, even for this failed alternative.
    maps = {label: H.tolist() for label, (H, _) in tests.items()}
    (out / 'maps.json').write_text(json.dumps(maps, indent=2, allow_nan=False) + '\n', encoding='utf8')
    table(out / 'texture.csv', [p for H, rows in tests.values() for p in rows])
    planes = {}
    depths, omissions = [], []
    fronts = {}
    result = dict(fronts=fronts, rear=[])
    trials, checks, dots = [], [], []
    for run, choice in variants(spec):
        key = run if set(choice) & {'order', 'base', 'drop_front', 'focal', 'radial'} else 'main'
        try:
            if key not in fronts:
                fronts[key] = fit_front(spec, data, choice)
        except ValueError as e:
            if run == 'main':
                raise
            trials.append(dict(run=run, status=str(e), front=key, rms_px='', focal='', k=''))
            continue
        frame = fronts[key]
        main = frame['cam']
        trials.append(
            dict(run=run, status='fit', front=key, rms_px=frame['rms'], focal=main['f'], k=main['k'])
        )
        backs = [fit_rear(spec, data, v, frame, choice) for v in spec['rear']]
        for variant, (H, rows) in tests.items():
            response, frac, surface = post.plane(
                spec, run, [b[0] for b in backs], frame['points'], variant, rows
            )
            depths.extend(response)
            if variant == 'native-80':
                fractions = frac
                planes[run] = surface
        for i, (v, (cam, names, xy)) in enumerate(zip(spec['rear'], backs)):
            hull = cv.convexHull(np.float32([data['link'][n][v] for n in names]))
            # Predict each link from the remaining points, logging the read
            # position even when that point was absent from the chosen fit.
            for j, q in enumerate(frame['points']):
                if q['group'] != 'link':
                    continue
                point = q['point']
                if point in names:
                    test_camera, _, test_xy = fit_rear(spec, data, v, frame, choice, point)
                    x, y = test_xy[j]
                else:
                    test_camera = cam
                    x, y = xy[j]
                a, b = data['link'][point][v]
                omissions.append(
                    dict(
                        run=run,
                        view=v,
                        point=point,
                        x=x,
                        y=y,
                        error_px=np.hypot(x - a, y - b),
                        **{'r' + str(k): val for k, val in enumerate(test_camera['R'].ravel())},
                        **{'t' + str(k): val for k, val in enumerate(test_camera['t'].ravel())},
                    )
                )
            result['rear'].append(dict(view=v, run=run, front=key, names=names, cam=cam))
            for j, (q, (x, y)) in enumerate(zip(frame['points'], xy, strict=True)):
                point = q['point']
                if q['group'] == 'link':
                    a, b = data['link'][point][v]
                    checks.append(
                        dict(
                            view=v,
                            run=run,
                            point=point,
                            used=int(point in names),
                            x=x,
                            y=y,
                            observed_x=a,
                            observed_y=b,
                            error_px=np.hypot(x - a, y - b),
                        )
                    )
                else:
                    d = post_distance([x, y], spec['post_interiors'][v])
                    dots.append(
                        dict(
                            view=v,
                            run=run,
                            group=q['group'],
                            point=point,
                            x=x,
                            y=y,
                            max_front_px=q['max_front_px'],
                            where=classify([x, y], spec, v),
                            post_margin_px=d,
                            fraction=fractions[i, j],
                            outside_hull_px=-cv.pointPolygonTest(hull, (float(x), float(y)), True),
                        )
                    )
    result['flat'] = {v: {} for v in spec['rear']}
    flat = [r for v in spec['rear'] for r in transfer_plane(spec, data, v, result['flat'][v])]
    summary = list(summarize(spec, data['A-area'], dots, checks, omissions))
    result['post'] = planes
    # Preserve all digits here too, especially for the failed map's ill-conditioned
    # intersections. The CSV files report rounded results.
    (out / 'cameras.json').write_text(
        json.dumps(result, default=lambda x: x.tolist(), allow_nan=False, separators=(',', ':')) + '\n',
        encoding='utf8',
    )
    for name, rows in [
        ('summary', summary),
        ('trials', trials),
        ('controls', checks),
        ('projections', dots),
        ('plane', flat),
        ('depths', depths),
        ('omissions', omissions),
    ]:
        table(out / (name + '.csv'), rows)
    for r in summary:
        if r['point'] in ('T02', 'T01', 'P10'):
            print(
                r['view'],
                r['point'],
                r['main'],
                'inside',
                r['post'],
                'of',
                r['n'],
                'smallest margin',
                round(r['smallest_margin'], 1),
                'largest omitted-point error across all fits',
                round(r['max_stress_px'], 1),
            )
