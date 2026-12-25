"""Project features across a greater than ninefold change of lens setting.

Use the original 2D measurements from the rear-view exercise for the front
cameras. No late observation of P10, Below P10 or P11 enters a pose or shift.
"""

from itertools import permutations
import json

import numpy as np
from scipy.spatial import ConvexHull

from layers import cameras as geo
from layers.io_utils import table, document
from rear import measure as previous
from .inputs import HERE

ROOT = HERE.parents[1]


def point(cam, views, measurements):
    xy = np.zeros((1, len(views), 2))
    subset = []
    for view, value in measurements.items():
        i = views.index(view)
        xy[0, i] = value
        subset.append(i)
    pt = geo.triangulate(cam, xy, subset)[0]
    if np.min((cam['R'][:, 2] @ pt + cam['t'][:, 2])[subset]) <= 0:
        raise ValueError('Triangulated point behind its camera')
    return pt


def reconstruct(rear, data, spec, sill, choice):
    # The 13 earlier controls use 1024-wide, corner-origin coordinates.
    front = previous.fit_front(rear, data, choice)
    cam = front['cam']
    views = rear['front']
    controls = dict(zip(front['names'], front['xyz']))
    if name := choice.get('drop_front'):
        controls[name] = point(cam, views, data['front'][name])
    targets = {}
    for item in front['points']:
        name, kind = item['point'], item['group']
        if name in spec['labels'] and kind in ('A-area', 'B-area', 'A-box', 'B-box'):
            targets.setdefault(kind, {})[name] = item['xyz']
        if kind == 'A-area' and name in spec['control_names']:
            controls[name] = item['xyz']
    controls = {n: controls[n] for n in spec['control_names']}
    # These and the 13 round centres use native JPEG pixel centres as integers.
    screws = {}
    for n in spec['screws']:
        obs = {
            v: (sill[v][n] + spec['frames'][v]['ltrb'][:2] + 0.5) / 4.5 for v in spec['screw_photos']
        }
        screws[n] = point(cam, views, obs)
    return front, controls, screws, targets


def local_points(cam, views):
    other = json.loads((ROOT / 'src/cockpit-damage.json').read_text(encoding='utf8'))
    ans = {}
    for group in ('controls', 'tests'):
        for n, readings in other[group].items():
            obs = {
                v: (np.array(q) + other['views'][v][:2] + 0.5) / 4.5
                for v, q in zip(['J007', 'J012', 'J015'], readings, strict=True)
            }
            ans[n] = (group, point(cam, views, obs))
    return ans


def variants(rear, spec):
    yield 'main', {}, {}
    for f in rear['focals']:
        for k in rear['radial']:
            if (f, k) != (rear['focal'], rear['distortion']):
                yield f'early-{f}-{k:g}', dict(focal=f, radial=k), {}
    for n in rear['front_controls']:
        yield 'early-omit-' + n, dict(drop_front=n), {}
    for n in spec['control_names']:
        yield 'late-omit-' + n, {}, dict(drop=n)
    for scale in (0.9, 1.1):
        yield f'late-{scale:g}', {}, dict(scale=scale)
    yield 'squared', {}, dict(loss='linear')
    yield 'fit-with-screws', {}, dict(extra=True)
    for n in spec['screws']:
        yield 'shift-omit-' + n, {}, dict(omit_screw=n)


def pose(frame, xyz, marks, scale=1.0, loss='soft_l1'):
    names = list(xyz)
    f = frame['equivalent_mm'] * 4608 / 36 * scale
    centre = np.array([2303.5, 1295.5]) - frame['ltrb'][:2]
    obs = np.array([marks[n] for n in names])
    return previous.rear_camera(np.array(list(xyz.values())), obs, f, 0, centre, loss)


def project(cam, points):
    xyz = np.array(list(points.values()))
    if np.min(xyz @ cam['R'][0, 2] + cam['t'][0, 2]) <= 0:
        raise ValueError('Point behind the late camera')
    return dict(zip(points, geo.project(cam, xyz)[:, 0]))


def distance_to_hull(xy, points):
    """Distance beyond the measured control polygon in the late photograph."""
    p = np.array(points)
    v = p[ConvexHull(p).vertices]
    return max(0.0, -previous.post_distance(xy, v))


def offset(screws, marks, omit=None):
    return np.median([marks[k] - x for k, x in screws.items() if k != omit], axis=0)


def line(n, raw, obs, shift):
    return dict(
        label=n,
        x=raw[0],
        y=raw[1],
        read_x=obs[0],
        read_y=obs[1],
        miss_px=np.linalg.norm(raw - obs),
        corrected_x=raw[0] + shift[0],
        corrected_y=raw[1] + shift[1],
        corrected_miss_px=np.linalg.norm(raw + shift - obs),
    )


def contrast(gray, q):
    x, y = q
    left = max(0, int(x) - 7)
    top = max(0, int(y) - 7)
    patch = gray[top : int(y) + 8, left : int(x) + 8]
    yy, xx = np.indices(patch.shape)
    d2 = (xx + left - x) ** 2 + (yy + top - y) ** 2
    return patch[(d2 > 16) & (d2 <= 36)].mean() - patch[d2 <= 4].mean()


def checks(spec, rear, late, front, cam, controls, screws, marks, shift, image, out):
    rows = []
    for n, pt in project(cam, controls).items():
        partial = {k: x for k, x in controls.items() if k != n}
        unseen = project(pose(late, partial, marks), {n: controls[n]})[n]
        rows.append(
            dict(
                role='fit',
                **line(n, pt, marks[n], shift),
                omitted_error_px=np.linalg.norm(unseen - marks[n]),
            )
        )
    for n, pt in screws.items():
        reduced = offset(screws, marks, n)
        rows.append(
            dict(
                role='screw',
                **line(n, pt, marks[n], shift),
                omitted_error_px=np.linalg.norm(pt + reduced - marks[n]),
            )
        )
    table(out / 'controls.csv', rows)
    gray = image.mean(axis=2)
    points = local_points(front['cam'], rear['front'])
    placed = project(cam, {k: v for k, (_, v) in points.items()})
    rows = []
    for n, q in placed.items():
        is_round = points[n][0] == 'controls'
        rows.append(
            dict(
                label=n,
                role='round' if is_round else 'edge',
                x=q[0],
                y=q[1],
                corrected_x=q[0] + shift[0],
                corrected_y=q[1] + shift[1],
                surround_minus_centre=contrast(gray, q) if is_round else '',
                shifted_surround_minus_centre=contrast(gray, q + shift) if is_round else '',
            )
        )
    table(out / 'local.csv', rows)


def geometry(spec, marks, image, out, check):
    rear, data = previous.inputs(previous.HERE)
    if check:
        previous.audit(rear)
    late = spec['frames'][spec['late']]
    obs = marks[spec['late']]
    # Separate the readings used to estimate 3D points, the late pose and the
    # local shift from those used to score it. No target coordinates in fit().
    sill = {v: {n: marks[v][n] for n in spec['screws']} for v in spec['screw_photos']}
    ties = {k: obs[k] for k in spec['control_names'] + spec['screws']}
    if set(ties).intersection(spec['labels']) or set(spec['labels']).intersection(
        rear['front_controls']
    ):
        raise ValueError('Target leakage into pose')
    baseline = reconstruct(rear, data, spec, sill, {})
    rows = []
    fits = []
    permutations_table = []
    cameras = {}
    models = {}
    for name, earlier, settings in variants(rear, spec):
        front, controls, bolts, targets = (
            reconstruct(rear, data, spec, sill, earlier) if earlier else baseline
        )
        xyz = {k: p for k, p in controls.items() if k != settings.get('drop')}
        if settings.get('extra'):
            xyz.update(bolts)
        cam = pose(late, xyz, ties, settings.get('scale', 1), settings.get('loss', 'soft_l1'))
        screws = project(cam, bolts)
        shift = offset(screws, ties, settings.get('omit_screw'))
        models[name] = (front, cam, shift)
        predicted = project(cam, xyz)
        delta = [np.linalg.norm(p - ties[k]) for k, p in predicted.items()]
        fits.append(
            dict(
                test=name,
                early_f=front['cam']['f'],
                early_k=front['cam']['k'],
                early_rms_px_1024=front['rms'],
                late_f=cam['f'],
                poses_from=len(xyz),
                late_control_rms_px=np.sqrt(np.mean(np.square(delta))),
                dx=shift[0],
                dy=shift[1],
                screws_in_median=len(screws) - int('omit_screw' in settings),
            )
        )
        cameras[name] = dict(
            pose=cam,
            controls=xyz,
            screws=bolts,
            targets=targets,
            omitted_screw=settings.get('omit_screw'),
        )
        if name == 'main':
            checks(spec, rear, late, front, cam, controls, screws, ties, shift, image, out)
        for group, locations in targets.items():
            pr = project(cam, locations)
            for n in spec['labels']:
                q = pr[n]
                rows.append(
                    dict(
                        test=name,
                        group=group,
                        **line(n, q, obs[n], shift),
                        beyond_hull_px=distance_to_hull(q, [ties[k] for k in xyz]),
                    )
                )
            if name == 'main' and group == 'A-area':
                for correction, change in [('none', np.zeros(2)), ('sill', shift)]:
                    for perm in permutations(spec['labels']):
                        d = [
                            np.linalg.norm(pr[n] + change - obs[t])
                            for n, t in zip(spec['labels'], perm)
                        ]
                        permutations_table.append(
                            dict(
                                shift=correction,
                                P10=perm[0],
                                below=perm[1],
                                P11=perm[2],
                                rms_px=np.sqrt(np.mean(np.square(d))),
                            )
                        )
    table(out / 'fits.csv', fits)
    table(out / 'projections.csv', rows)
    table(out / 'assignments.csv', permutations_table)
    document(out / 'cameras.json', cameras)
    print(len(fits), 'camera and alignment choices.', len(rows), 'withheld centre projections.')
    return [row for row in rows if row['test'] == 'main' and row['group'] == 'A-area'], rear, models
