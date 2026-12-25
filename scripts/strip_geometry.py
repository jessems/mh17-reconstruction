"""Common crop geometry for the red strip, in mm and pixels."""
import json
from pathlib import Path

import numpy as np
from corner_camera import fit_pose, fit_plane, project, rays

def read(key):
    return json.loads(Path(key+'.json').read_text())


def plane(x):
    return x.mean(0), np.linalg.svd(x-x.mean(0))[2][-1]


def lift(cam, xy, patch):
    c, r = rays(cam, xy)
    x, n = patch
    return c + r*((x-c)@n/(r@n))[:, None]


def direction(p):
    return p[1]-p[0]


def centered(matrix, offset):
    cam = np.array(matrix)
    cam[:, 3] = 1000*cam[:, 3] + cam[:, :3]@offset
    return cam


cfg = read('src/strip-tilt')
spec = read('src/red-strip')
corner = read('src/paint-corner')
record = read('evidence/red-strip/strip-cameras')
trace = np.array(read('evidence/paint-corner/model')['views']['N087']['paint'])
# Retain the intercept with the lip. Extend the last 10 rows to the torn edge.
origin = trace[0]
slope = direction(trace)/direction(trace)[1]
boundary = np.array([origin, origin+slope*(cfg['end_y87']-origin[1])])
pairs = np.array(spec['pairs'], float)
ring, fold = [np.array(spec['regions'][key])-1 for key in ('ring', 'fold')]
pose_ids = np.array(list(corner['pose']), int)-1
uv = np.array(list(corner['pose'].values()))
u, v = np.hsplit(np.array(corner['local']), 2)
target = 2
assert target not in set(np.r_[ring, fold, pose_ids])
assert not set(fold).intersection(ring)
assert np.allclose(record['main']['centres'], read('evidence/red-strip/field')['centres'])


class Fit:
    def __init__(self, data, omit=-1):
        x = np.array(data['centres'])*1000
        self.offset = x.mean(0)
        self.x = x-self.offset
        self.a, self.b = [centered(data[k], self.offset) for k in ('N087', 'N088')]
        self.mounted = {k: centered(cam, self.offset) for k, cam in record['mounted'].items()}
        self.mounted['X16'][:2] -= np.outer(spec['boxes']['X16'][:2], self.mounted['X16'][2])
        self.other = fold[~np.isin(fold, omit)]
        self.middle = plane(self.x[ring])
        self.fold = plane(self.x[self.other])
        # For each omitted fold point refit the recovered-photo camera as well.
        self.controls = np.flatnonzero(~np.isin(pose_ids, omit))
        self.profile = [self.indoor(f) for f in range(500, 2001, 25)]
        self.focal, self.d, self.error = min(self.profile, key=lambda t:t[2])
        self.upper = self.patch(self.d)
        self.planes = {'middle':self.middle, 'upper':self.upper, 'fold':self.fold}

    def indoor(self, f):
        return f, *fit_pose(self.x[pose_ids], uv, f, self.controls)

    def patch(self, cam):
        return fit_plane(self.a, u, v, self.middle, cam, np.arange(len(u)))[0]

    def at_fold(self, i, patch):
        # Same depth setting for every normal. No reading of i in the centre.
        moved = self.fold[0], patch[1]
        return project(self.b, lift(self.a, pairs[[i], :2], moved))[0]

    def centre(self, patch):
        return project(self.b, lift(self.a, pairs[[target], :2], patch))[0]
