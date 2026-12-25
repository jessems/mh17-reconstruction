"""Fit three camera poses and a reference from nearby centres only."""

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
from layers import cameras as cam


def solve(spec, marks, omit=None, focal=None, k=0.0, base=0, order=0):
    views = spec['main']
    names = [m for m in marks[views[0]] if m != omit]
    xy = np.array([[marks[v][key] for v in views] for key in names])
    frames = spec['frames']
    origin = np.array([frames[v]['crop_xywh'][:2] for v in views])
    centre = (np.array(frames[views[0]]['full_size']) - 1) * 0.5
    c, points, quality = cam.fit(xy + origin, centre, float(focal or spec['focal_px']), k, base, order)
    eyes = cam.centres(c)
    mid, axes = cam.plane(points, eyes)
    z = axes[2]
    world = dict(zip(names, points))
    # Only pairs still present contribute to the spacing. The omitted
    # measurement cannot set either camera geometry or the length scale.
    available = [
        (a, b) for a, b in zip(('r1', 'r2', 'r3'), ('r2', 'r3', 'r4')) if a in world and b in world
    ]
    spacing = np.median([np.linalg.norm(world[b] - world[a]) for a, b in available])
    heights = (points - mid) @ z / spacing
    return dict(
        views=views,
        names=names,
        origin=origin,
        cam=c,
        P=points,
        mid=mid,
        axes=axes,
        unit=spacing,
        eyes=eyes,
        quality=quality,
        heights=heights,
        highest=heights.max(),
        same_side=bool(np.all((eyes - mid) @ z > 0)),
    )


def transfer(sol, eye, xy, heights):
    """Intersect each starting ray with planes at a sequence of offsets."""
    c = sol['cam']
    ray = cam.rays(xy + sol['origin'][eye], c['centre'], c['f'], c['k']) @ c['R'][eye]
    start = sol['eyes'][eye]
    normal = sol['axes'][2]
    length = ((sol['mid'] - start) @ normal + np.asarray(heights) * sol['unit']) / (ray @ normal)[
        :, None
    ]
    xyz = start + length[:, :, None] * ray[:, None, :]
    pixels = cam.project(c, xyz.reshape(-1, 3)).reshape(len(xy), -1, 3, 2) - sol['origin']
    return xyz, pixels


def extra_pose(sol, marks, frame, focal):
    """Independent camera, using only its visible subset of known centres.

    Initialise by mapping the reference plane, then restore each 3D centre
    and minimise image errors with six pose parameters. Scale is fixed.
    """
    names = [key for key in sol['names'] if key in marks]
    P = sol['P'][[sol['names'].index(key) for key in names]]
    Q = np.array([marks[key] for key in names])
    cen = (np.array(frame['full_size']) - 1) * 0.5 - np.array(frame['crop_xywh'][:2])
    axes = sol['axes'].copy()
    axes[2] = np.cross(axes[0], axes[1])

    def local(x):
        return (x - sol['mid']) @ axes.T / sol['unit']

    xy = local(P)
    H = cam.homography(xy[:, :2], (Q - cen) / focal)
    H *= 2 / (np.linalg.norm(H[:, 0]) + np.linalg.norm(H[:, 1]))
    A = np.column_stack([H[:, 0], H[:, 1], np.cross(H[:, 0], H[:, 1])])
    u, _, vt = np.linalg.svd(A)
    initial = np.r_[Rotation.from_matrix(u @ vt).as_rotvec(), H[:, 2]]

    def project(z, x):
        tmp = x @ Rotation.from_rotvec(z[:3]).as_matrix().T + z[3:]
        return tmp[:, :2] / tmp[:, 2:] * focal + cen

    result = least_squares(lambda z: (project(z, xy) - Q).ravel(), initial, method='lm')
    if not result.success or result.x[5] <= 0:
        raise ValueError('Check extra pose fit')
    residual = np.linalg.norm(result.fun.reshape(-1, 2), axis=1)
    return lambda x: project(result.x, local(x)), names, residual
