"""Pinhole pose and local plane used by the upper paint corner and strip tilt studies."""
import cv2 as cv
import numpy as np
from numpy.linalg import inv, norm
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation


def project(cam, x):
    y = x@cam[:, :3].T + cam[:, 3]
    assert np.all(y[:, 2] > 0)
    return y[:, :2]/y[:, 2:]


def rays(cam, xy):
    r = inv(cam[:, :3])
    return -r@cam[:, 3], np.c_[xy, np.ones(len(xy))]@r.T


def rms(errors):
    return norm(errors)/np.sqrt(len(errors))


def fit_pose(xyz, observed, f, keep, centre=(245, 245)):
    k = np.array([[f, 0., centre[0]], [0., f, centre[1]], [0., 0., 1.]])
    x, y = xyz[keep].copy(), observed[keep].copy()
    ok, r, t = cv.solvePnP(x, y, k, None, flags=cv.SOLVEPNP_SQPNP)
    assert ok
    def matrix(q):
        return k@np.c_[Rotation.from_rotvec(q[:3]).as_matrix(), q[3:]]
    def errors(q):
        return (project(matrix(q), x)-y).ravel()
    fit = least_squares(errors, np.r_[r.ravel(), t.ravel()], loss='soft_l1', f_scale=2)
    assert fit.success
    return matrix(fit.x), rms(fit.fun.reshape(-1, 2))


def fit_plane(m, u, v, middle, cam, keep):
    # Parameterise the plane in inverse depths along N087 rays, optimising
    # D302 residuals directly. Both images are assumed to show a rigid sheet.
    centre, r = rays(m, u[keep])
    offset = (cam@np.r_[centre, 1])
    direction = r@cam[:, :3].T
    def errors(q):
        y = direction + (r@q)[:, None]*offset
        return (y[:, :2]/y[:, 2:]-v[keep]).ravel()
    x, n = middle
    fit = least_squares(errors, n/((x-centre)@n), loss='soft_l1', f_scale=1.25)
    assert fit.success
    q = fit.x
    return (centre+q/(q@q), q/norm(q)), rms(fit.fun.reshape(-1, 2))
