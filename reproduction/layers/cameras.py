"""A small calibrated structure-from-motion fit built from the image coordinates.

No prior camera or wreckage model enters this module. Units are set by the
first control's depth. The caller converts to lengths relative to a reference
span. Array indices are point, view and then coordinate.
"""

from itertools import product

import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation


def norm(v):
    return np.linalg.norm(v, axis=-1, keepdims=True)


def unit(v):
    return v / norm(v)


def rays(xy, centre, f, k):
    raw = (xy - centre) / f
    u = raw.copy()
    for _ in range(16):
        u = raw / (1 + k * (u * u).sum(-1, keepdims=True))
    return unit(np.concatenate([u, np.ones_like(u[..., :1])], axis=-1))


def project(cam, points):
    """Project model points to original pixel centres."""
    xyz = np.einsum('vij,pj->pvi', cam['R'], points) + cam['t']
    u = xyz[..., :2] / xyz[..., 2:]
    return cam['centre'] + cam['f'] * u * (1 + cam['k'] * np.sum(u * u, axis=-1, keepdims=True))


def homography(a, b):
    """Initial planar map, centred and rescaled to limit round-off."""

    def normalise(p):
        c = p.mean(0)
        s = 1 / np.std(p)
        return np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1.0]]), (p - c) * s

    left, u = normalise(a)
    right, v = normalise(b)
    h = np.c_[u, np.ones(len(u))]
    z = np.zeros_like(h)
    design = np.vstack([np.c_[h, z, -u * v[:, 0, None]], np.c_[z, h, -u * v[:, 1, None]]])
    terms = np.linalg.lstsq(design, v.T.ravel(), rcond=None)[0]
    matrix = np.r_[terms, 1].reshape(3, 3)
    return np.linalg.solve(right, matrix @ left)


def orientations(a, b):
    """There are two possible tilts for a plane seen in a pair of views.

    Scale the map so its middle singular value is one. The middle right
    singular vector and either of two unit vectors in the remaining plane
    retain their lengths. Those pairs span possible tangent planes.
    """
    m = homography(a, b)
    m *= np.sign(np.linalg.det(m))
    _, g, vt = np.linalg.svd(m)
    m /= g[1]
    s = g / g[1]
    v = vt[1]
    u = vt[0] * np.sqrt((1 - s[2] ** 2) / (s[0] ** 2 - s[2] ** 2))
    w = vt[2] * np.sqrt((s[0] ** 2 - 1) / (s[0] ** 2 - s[2] ** 2))
    for x in (u + w, u - w):
        n = np.cross(v, x)
        rot = np.array([m @ v, m @ x, np.cross(m @ v, m @ x)]).T @ np.array([v, x, n])
        n *= np.sign(n @ np.r_[a.mean(0), 1])
        yield n, rot, (m - rot) @ n


def initial(xy, centre, f, k, base=0, order=0):
    directions = rays(xy, centre, f, k)
    u = directions[:, :, :2] / directions[:, :, 2:]
    pairs = [list(orientations(u[:, base], u[:, j])) for j in range(u.shape[1]) if j != base]
    # Prefer the combinations whose estimates of the base normal agree.
    ranked = sorted(product(*pairs), key=lambda case: -np.linalg.norm(sum(p[0] for p in case)))
    selected = ranked[order]
    n = unit(sum(item[0] for item in selected))
    d = directions[:, base]
    xyz = d / (d @ n)[:, None]
    rot = np.insert(np.array([item[1] for item in selected]), base, np.eye(3), axis=0)
    trans = np.insert(np.array([item[2] for item in selected]), base, np.zeros(3), axis=0)
    # Fix gauge freedoms. Camera zero is the reference even if seeded elsewhere.
    xyz = xyz @ rot[0].T + trans[0]
    rot = rot @ rot[0].T
    trans = trans - rot @ trans[0]
    return rot, trans / xyz[0, 2], xyz / xyz[0, 2]


def fit(xy, centre, f, k, base=0, order=0, start=None):
    """Allow each point to take its own depth. Fit on controls alone."""
    n, views = xy.shape[:2]
    rot, trans, xyz = initial(xy, centre, f, k, base, order) if start is None else start
    x0 = np.r_[
        Rotation.from_matrix(rot[1:]).as_rotvec().ravel(), trans[1:].ravel(), np.delete(xyz.ravel(), 2)
    ]
    a = 3 * (views - 1)

    def unpack(p):
        r = np.concatenate([np.eye(3)[None], Rotation.from_rotvec(p[:a].reshape(-1, 3)).as_matrix()])
        t = np.r_[[[0.0, 0.0, 0.0]], p[a : 2 * a].reshape(-1, 3)]
        z = np.insert(p[2 * a :], 2, 1.0).reshape(-1, 3)
        return dict(R=r, t=t, f=f, k=k, centre=centre), z

    result = least_squares(
        lambda p: (project(*unpack(p)) - xy).ravel(), x0, method='lm', ftol=1e-10, max_nfev=160
    )
    cam, points = unpack(result.x)
    depths = np.einsum('vi,pi->pv', cam['R'][:, 2], points) + cam['t'][:, 2]
    quality = dict(
        rms=np.sqrt(np.sum(result.fun**2) / (n * views)),
        positive=bool(np.all(depths > 0)),
        converged=bool(result.success),
    )
    return cam, points, quality


def centres(cam):
    return -np.einsum('vcr,vc->vr', cam['R'], cam['t'])


def triangulate(cam, xy, use=None):
    """Least squared perpendicular distance to rays, then refine in pixels."""
    if use is None:
        use = list(range(xy.shape[1]))
    ray = rays(xy, cam['centre'], cam['f'], cam['k'])
    d = np.einsum('pvc,vci->pvi', ray, cam['R'])[:, use]
    proj = np.eye(3) - d[:, :, :, None] * d[:, :, None, :]
    rhs = np.einsum('pvij,vj->pi', proj, centres(cam)[use])
    xyz = np.linalg.solve(proj.sum(1), rhs[:, :, None])[:, :, 0]

    def residual(x):
        return (project(cam, x.reshape(-1, 3))[:, use] - xy[:, use]).ravel()

    return least_squares(residual, xyz.ravel(), method='lm').x.reshape(-1, 3)


def plane(points, eyes):
    mid = points.mean(0)
    axes = np.linalg.svd(points - mid)[2]
    axes[2] *= np.sign((eyes.mean(0) - mid) @ axes[2])
    return mid, axes


def flatten(cam, xy, use, surface, free_together=False):
    """Fit positions on a given plane or on one common parallel plane."""
    mid, axes = surface
    flat = (triangulate(cam, xy, use) - mid) @ axes[:2].T
    x0 = np.r_[flat.ravel(), 0.0] if free_together else flat.ravel()

    def points(x):
        height = x[-1] if free_together else 0.0
        return mid + x[: flat.size].reshape(-1, 2) @ axes[:2] + height * axes[2]

    def residual(x):
        return (project(cam, points(x))[:, use] - xy[:, use]).ravel()

    return points(least_squares(residual, x0, method='lm').x)
