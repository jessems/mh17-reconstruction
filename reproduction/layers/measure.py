"""Can both visible edges at T02 be traced on one flat patch of sheet?"""

from itertools import product

import numpy as np
from PIL import Image

from . import cameras as geom
from .images import HERE, observations, images, corners
from .io_utils import table, document

TARGETS = ('U', 'G', 'D')
LEVELS = (50, 60, 70, 75, 80, 90, 100, 110)


def readings(points, views, keys):
    return np.array([[points[v][k] for v in views] for k in keys])


def row_offset(points, u, g):
    left, right = np.array(points['L']), np.array(points['R'])
    row = right - left
    return (np.array(u) - g) @ row / (row @ row)


def distances(world, surface, span):
    centre, basis = surface
    h = {s: (world[s] - centre) @ basis[2] / span for s in TARGETS}
    vector = (world['U'] - world['G']) / span
    tangent = np.linalg.norm(basis[:2] @ vector)
    tilt = np.degrees(np.arctan2(abs(h['U'] - h['G']), tangent))
    return dict(
        u=h['U'],
        g=h['G'],
        d=h['D'],
        u_minus_g=h['U'] - h['G'],
        g_minus_d=h['G'] - h['D'],
        along_plane=tangent,
        separation=np.linalg.norm(vector),
        min_tilt_deg=tilt,
    )


def geometry(data, views, refs, focal, k=0.0, base=0, order=0, start=None):
    obs = readings(data['points'], views, refs)
    origin = np.array([data['frames'][v]['crop_xywh'][:2] for v in views])
    xy = obs + origin
    cam, xyz, quality = geom.fit(xy, data['centre'], focal, k, base, order, start)
    test = readings(data['points'], views, TARGETS) + origin
    targets = geom.triangulate(cam, test)
    world = dict(zip([*refs, *TARGETS], np.vstack((xyz, targets))))
    # The omitted L or R can still set the length unit after the cameras have
    # been fixed. Never feed it to the control fit or its reference plane.
    for scale_mark in ('L', 'R'):
        if scale_mark not in world:
            raw = readings(data['points'], views, [scale_mark]) + origin
            world[scale_mark] = geom.triangulate(cam, raw)[0]
    span = np.linalg.norm(world['R'] - world['L'])
    eyes = geom.centres(cam)
    surfaces = {
        label: geom.plane(np.array([world[j] for j in names if j in refs]), eyes)
        for label, names in data['planes'].items()
    }
    return dict(
        cam=cam,
        xyz=xyz,
        world=world,
        origin=origin,
        quality=quality,
        span=span,
        surfaces=surfaces,
        views=views,
        refs=refs,
        test=test,
    )


def trial_row(kind, name, sol, surface='sides'):
    cam = sol['cam']
    dist = distances(sol['world'], sol['surfaces'][surface], sol['span'])
    err = np.linalg.norm(
        geom.project(cam, np.array([sol['world'][p] for p in TARGETS])) - sol['test'], axis=2
    )
    return dict(
        trial=kind,
        choice=name,
        refs=len(sol['refs']),
        views=len(sol['views']),
        focal_px=cam['f'],
        k=cam['k'],
        **sol['quality'],
        target_rms=np.sqrt(np.mean(err**2)),
        **dist,
    )


def crosscheck(sol, C):
    """Use the five-view geometry to predict the sixth image.

    Register only on the other features in C. The rank 2 model ignores local
    height and the rank 3 model includes it. Neither sees the three test
    readings. Predict each reference again after leaving it out in C.
    """
    observed = {s: np.array(xy) for s, xy in C.items()}
    refs = [s for s in sol['refs'] if s in C]
    keys = [*refs, *TARGETS]
    a = np.array([sol['world'][s] for s in keys])
    b = np.array([observed[s] for s in keys])
    ctr, axes = sol['surfaces']['sides']
    results = []
    for rank in (2, 3):
        design = np.c_[np.ones(len(keys)), (a - ctr) @ axes[:rank].T / sol['span']]
        for i, s in enumerate(keys):
            use = [j for j in range(len(refs)) if j != i]
            fit = np.linalg.lstsq(design[use], b[use], rcond=None)[0]
            predicted = design[i] @ fit
            results.append(
                dict(
                    photo='C',
                    point=s,
                    role='test' if s in TARGETS else 'control',
                    model='volume' if rank == 3 else 'flat',
                    n_controls=len(use),
                    x=b[i, 0],
                    y=b[i, 1],
                    pred_x=predicted[0],
                    pred_y=predicted[1],
                    error=np.linalg.norm(predicted - b[i]),
                )
            )
    return results


def omit_targets(sol):
    """Use the same camera fit in each trial. Hide the three readings in turn."""
    cam, xy = sol['cam'], sol['test']
    surface = sol['surfaces']['sides']
    rows = []
    for j, v in enumerate(sol['views']):
        use = [i for i in range(len(sol['views'])) if j != i]
        # The common-offset model only ties U and G to each other.
        models = {
            'flat': geom.flatten(cam, xy, use, surface),
            'shared': geom.flatten(cam, xy[:2], use, surface, True),
            'free': geom.triangulate(cam, xy, use),
        }
        for name, points in models.items():
            predicted = geom.project(cam, points)[:, j] - sol['origin'][j]
            for i, (key, p) in enumerate(zip(TARGETS, predicted)):
                x, y = xy[i, j] - sol['origin'][j]
                rows.append(
                    dict(
                        photo=v,
                        point=key,
                        model=name,
                        x=x,
                        y=y,
                        pred_x=p[0],
                        pred_y=p[1],
                        error=np.linalg.norm(p - [x, y]),
                    )
                )
    return rows


def automatic(images, data, sol):
    rows, tests = [], []
    for level in LEVELS:
        endpoints = []
        for v in [*sol['views'], 'C']:
            points = data['points'][v]
            box = data['frames'][v]['edge_box_and_row']
            xy, n = corners(images[v], box, level)
            if xy is None:
                raise ValueError(f'No dark run at cutoff {level} in {v}')
            u, g = xy
            manual = np.array(points['U']), np.array(points['G'])
            rows.append(
                dict(
                    photo=v,
                    cutoff=level,
                    valid=n,
                    columns=box[2] - box[0],
                    ux=u[0],
                    uy=u[1],
                    gx=g[0],
                    gy=g[1],
                    u_error=np.linalg.norm(u - manual[0]),
                    g_error=np.linalg.norm(g - manual[1]),
                    fraction=row_offset(points, u, g),
                    manual_fraction=row_offset(points, *manual),
                )
            )
            if v != 'C':
                endpoints.append(xy)
        xy = np.array(endpoints).transpose(1, 0, 2) + sol['origin']
        xyz = geom.triangulate(sol['cam'], xy)
        world = {**sol['world'], 'U': xyz[0], 'G': xyz[1]}
        err = geom.project(sol['cam'], xyz) - xy
        tests.append(
            dict(
                cutoff=level,
                rms=np.sqrt(np.mean(np.sum(err**2, axis=-1))),
                **distances(world, sol['surfaces']['sides'], sol['span']),
            )
        )
    return rows, tests


def challenge(data, sol, expanded):
    views, refs = sol['views'], sol['refs']
    f = sol['cam']['f']
    rows = [trial_row('main', 'twelve round marks', sol), trial_row('references', 'expanded', expanded)]

    def run(**kw):
        return geometry(data, kw.pop('views', views), kw.pop('refs', refs), kw.pop('focal', f), **kw)

    for name in sol['surfaces']:
        rows.append(trial_row('plane', name, sol, name))
    for name in views:
        rows.append(trial_row('omit view', name, run(views=[v for v in views if v != name])))
    for name in refs:
        reduced = [s for s in refs if s != name]
        for b in (0, 2):
            fit = run(refs=reduced, base=b)
            rows.append(trial_row('omit control ' + views[b], name, fit))
    for b, v in enumerate(views):
        rows.append(trial_row('initialize from', v, run(base=b)))
    for j in range(1, 2 ** (len(views) - 1)):
        rows.append(trial_row('other start', str(j), run(order=j)))
    for focal in [2304.0, 23 * np.hypot(4608, 2592) / np.hypot(36, 24), f, 3250.0, 3800.0]:
        for k in [-0.05, 0.0, 0.05]:
            rows.append(trial_row('lens', f'{focal:.0f}, {k:+.2f}', run(focal=focal, k=k)))
    return rows


def mismatches(sol):
    """With the first identification fixed, exchange U and G in any other view."""
    rows = []
    for flags in product([0, 1], repeat=len(sol['views']) - 1):
        xy = sol['test'][:2].copy()
        exchanged = []
        for j, flag in enumerate(flags, 1):
            if flag:
                xy[:, j] = xy[::-1, j]
                exchanged.append(sol['views'][j])
        points = geom.triangulate(sol['cam'], xy)
        err = geom.project(sol['cam'], points) - xy
        rows.append(
            dict(
                swapped=' '.join(exchanged) or 'none',
                rms=np.sqrt(np.mean(np.sum(err**2, axis=2))),
                maximum=np.max(np.linalg.norm(err, axis=2)),
            )
        )
    return rows


def controls_in_turn(data, sol):
    """Refit the cameras without a control, then use it as a test point."""
    refs = sol['refs']
    result = []
    for name in refs:
        use = [j for j, k in enumerate(refs) if k != name]
        # A second initialization check in trials.csv reports the results
        # of estimates made without any camera or scene starting values.
        start = sol['cam']['R'], sol['cam']['t'], sol['xyz'][use]
        fit = geometry(data, sol['views'], [refs[j] for j in use], sol['cam']['f'], start=start)
        cam, origin = fit['cam'], fit['origin']
        xy = readings(data['points'], sol['views'], [name]) + origin
        surface = fit['surfaces']['sides']
        anchor = geom.triangulate(cam, xy)[0]
        h = (anchor - surface[0]) @ surface[1][2] / fit['span']
        for j, v in enumerate(sol['views']):
            keep = [i for i in range(len(sol['views'])) if i != j]
            a = geom.flatten(cam, xy, keep, surface)
            b = geom.triangulate(cam, xy, keep)
            delta = geom.project(cam, np.vstack([a, b]))[:, j] - xy[0, j]
            flat, free = np.linalg.norm(delta, axis=1)
            result.append(dict(photo=v, point=name, flat=flat, free=free, height=h))
    return result


def perturb(sol):
    """Shift only U and G in opposite directions to shrink or enlarge the depth difference.

    Resolve the projected normal in each image. Move each reading along
    that direction. The cameras and reference plane stay fixed.
    """
    mid, axes = sol['surfaces']['sides']
    unit = sol['span']
    cam, xy = sol['cam'], sol['test'][:2]
    points = np.array([sol['world'][s] for s in ['U', 'G']])
    direction = geom.unit(
        geom.project(cam, points + unit * 0.001 * axes[2]) - geom.project(cam, points)
    )
    direction[1] *= -1
    rows = []
    for d in [-12, -8, -5, -3, -2, -1, 0, 1, 2, 3, 5, 8, 12]:
        changed = xy + d * direction
        position = geom.triangulate(cam, changed)
        err = geom.project(cam, position) - changed
        result = (position[0] - position[1]) @ axes[2] / unit
        rows.append(dict(shift_px=d, u_minus_g=result, rms=np.sqrt(np.mean(np.sum(err**2, axis=2)))))
    return rows


def local_frame(sol):
    """Store the right, down and outward coordinates in L–R units for the diagrams."""
    mid, axes = sol['surfaces']['sides']
    up = axes[2]
    right = sol['world']['R'] - sol['world']['L']
    down = geom.unit(np.cross(right, up))
    basis = np.stack([np.cross(up, down), down, up])
    world = sol['world']
    centre = mid + np.dot(world['D'] - mid, basis[:2].T) @ basis[:2]
    return {s: basis @ (pt - centre) / sol['span'] for s, pt in world.items()}


def viewer(data, sol, images, omit, check, corners_list, rows, out):
    photos = {}
    for v, img in images.items():
        fraction = next(r for r in corners_list if r['photo'] == v and r['cutoff'] == 75)
        # Rescale the context for the viewer only. Keep original coordinates.
        copy = img.copy()
        copy.thumbnail((1024, 850), Image.Resampling.LANCZOS)
        path = out / (v + '.jpg')
        copy.save(path, 'JPEG', quality=93, subsampling=0)
        photos[v] = dict(
            size=img.size,
            observed=data['points'][v],
            auto={'U': [fraction['ux'], fraction['uy']], 'G': [fraction['gx'], fraction['gy']]},
            predictions=[r for r in [*omit, *check] if r['photo'] == v and r['point'] in TARGETS],
        )
    return dict(
        frames=photos, world=local_frame(sol), trials=[r for r in rows if r['trial'] == 'plane']
    )


def measure(public_c, out, folder=HERE, originals=None):
    design, points, roles = observations(folder)
    views = design['training_photos']
    clips = images(design, public_c, originals)
    frames = design['frames']
    size = np.array(frames[views[0]]['full_size'])
    f = size[0] * frames[views[0]]['equivalent_mm'] / 36.0
    data = dict(points=points, centre=(size - 1) / 2, frames=frames, planes=design['planes'])
    refs = [s for s in roles if roles[s] == 'round']
    extra = [s for s in roles if roles[s] == 'extra']
    out.mkdir(exist_ok=True, parents=True)
    base = geometry(data, views, refs, f)
    expanded = geometry(data, views, refs + extra, f)
    for sol in (base, expanded):
        if not (sol['quality']['positive'] and sol['quality']['converged']):
            raise ValueError('No converged positive-depth fit for primary controls')
    rows = challenge(data, base, expanded)
    table(out / 'trials.csv', rows)
    omitted = omit_targets(base)
    table(out / 'omitted.csv', omitted)
    table(out / 'swaps.csv', mismatches(base))
    table(out / 'control-omissions.csv', controls_in_turn(data, base))
    table(out / 'perturbations.csv', perturb(base))
    check = crosscheck(base, points['C'])
    table(out / 'other-photo.csv', check)
    table(out / 'extra-controls.csv', crosscheck(expanded, points['C']))
    edge_rows, sweep = automatic(clips, data, base)
    table(out / 'edges.csv', edge_rows)
    table(out / 'cutoffs.csv', sweep)
    coordinates = []
    reprojections = []
    for sol in (base, expanded):
        world = sol['world']
        inside = 'main' if sol is base else 'expanded'
        for s, pt in local_frame(sol).items():
            coordinates.append(
                dict(fit=inside, point=s, role=roles[s], right=pt[0], down=pt[1], height=pt[2])
            )
        for s, pt in world.items():
            pred = geom.project(sol['cam'], pt[None])[0] - sol['origin']
            for v, p in zip(views, pred):
                x, y = points[v][s]
                reprojections.append(
                    dict(
                        fit=inside,
                        photo=v,
                        point=s,
                        x=x,
                        y=y,
                        pred_x=p[0],
                        pred_y=p[1],
                        error=np.linalg.norm(p - [x, y]),
                    )
                )
    table(out / 'coordinates.csv', coordinates)
    table(out / 'reprojection.csv', reprojections)
    document(out / 'fit.json', base)
    document(out / 'viewer.json', viewer(data, base, clips, omitted, check, edge_rows, rows, out))
    summary = rows[0]
    print(f"Five-view control error {summary['rms']:.2f} px RMS")
    print(
        f"U minus G {summary['u_minus_g']:.4f} times L to R, minimum tilt {summary['min_tilt_deg']:.1f} degrees"
    )
    for key in TARGETS:
        pair = [r['error'] for r in check if r['point'] == key]
        print(f"Photo C, {key} error in pixels, flat {pair[0]:.2f}, with depth {pair[1]:.2f}")
