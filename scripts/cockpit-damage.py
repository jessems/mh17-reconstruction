"""Check shape and relief of three selected marks using the July field photographs."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile

import cv2
import numpy as np
from PIL import Image
from scipy.optimize import least_squares

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('--archive', type=Path, help='Optional original July 23 ZIP to regenerate the native crops')
args = parser.parse_args()
data = json.loads(Path('src/cockpit-damage.json').read_text())
cameras = json.loads(Path('evidence/aircraft/cameras.json').read_text())['panel']
out = Path('evidence/cockpit')
out.mkdir(exist_ok=True)
crops = {**data['views'], **data['upper'], **{k: v['crop'] for k, v in data['red'].items()}}
if args.archive:
    with zipfile.ZipFile(args.archive) as archive:
        for name, box in crops.items():
            camera = cameras[name]
            raw = archive.read(camera['source'])
            assert hashlib.sha256(raw).hexdigest() == camera['sourceHash']
            im = Image.open(io.BytesIO(raw))
            assert im.size == (4608, 2592) and im.getexif().get(274, 1) == 1
            im.crop(box).save(out / (name + '.png'))

for name, (left, top, right, bottom) in crops.items():
    with Image.open(out / (name + '.png')) as im:
        assert im.size == (right-left, bottom-top)
        im.verify()

views = list(data['views'])
origin = np.array([crops[name][:2] for name in views])
P = np.array([cameras[name]['M'] for name in views])
k = np.array([[cameras[name]['k']] for name in views])
f = np.array([[cameras[name]['focal']] for name in views])
assert all(cameras[name]['size'] == [2048, 1152] for name in views)
scale = 4608 / 2048
# Integer crop coordinates denote pixel centres. COLMAP's origin is a pixel corner.
def directions(x):
    q = ((origin + x + 0.5) / scale - [1024, 576]) / f
    a = q.copy()
    for _ in range(8):
        a = q / (1 + k * (a*a).sum(1, keepdims=True))
    return a

def project(X):
    v = P @ np.r_[X, 1]
    assert (v[:, 2] > 0).all()
    q = v[:, :2] / v[:, 2:]
    distorted = f * q * (1 + k * (q*q).sum(1, keepdims=True))
    return (distorted + [1024, 576]) * scale - origin - 0.5

def triangulate(x, use):
    system = (P[:, :2] - P[:, 2:] * directions(x)[:, :, None])[use].reshape(-1, 4)
    initial = np.linalg.lstsq(system[:, :3], -system[:, 3], rcond=None)[0]
    fit = least_squares(lambda X: (project(X) - x)[use].ravel(), initial)
    assert fit.success
    return fit.x

picks = {**data['controls'], **data['tests']}
def reconstruct(use):
    points = {a: triangulate(x, use) for a, x in picks.items()}
    ref = np.array([points[a] for a in data['controls']])
    centre = ref.mean(0)
    normal = np.linalg.svd(ref-centre)[2][-1]
    normal *= np.sign(-normal @ P[0, 2, :3])
    row = points['r4'] - points['r1']
    row -= row @ normal * normal
    row /= np.linalg.norm(row)
    basis = np.column_stack((row, np.cross(row, normal)))
    pitch = np.median([np.linalg.norm(points['r'+str(i+1)] - points['r'+str(i)]) for i in range(1,4)])
    return points, centre, normal, basis, pitch

def major_axis(poly):
    m = cv2.moments(np.float32(poly))
    assert m['m00'] > 0
    return 0.5 * np.degrees(np.arctan2(2*m['mu11'], m['mu20'] - m['mu02'])) % 180

def angle(vector):
    return np.degrees(np.arctan2(vector[1], vector[0])) % 180

def write(name, rows):
    with (out / name).open('w', newline='') as file:
        csv.writer(file, lineterminator='\n').writerows(rows)

angles = [['method', 'view', 'opening', 'degrees_from_row']]
checks = [['omitted_camera', 'point', 'offset_in_row_spacings', 'max_fit_error_native_px', 'held_out_error_native_px']]
for omit in [*range(3), None]:
    use = [i for i in range(3) if i != omit]
    points, centre, normal, basis, pitch = reconstruct(use)
    label = 'none' if omit is None else views[omit]
    for a, X in points.items():
        error = np.linalg.norm(project(X) - picks[a], axis=1)
        checks.append([label, a, round((X-centre) @ normal / pitch, 4), round(max(error[use]), 2),
                       '' if omit is None else round(error[omit], 2)])
    for a in ['top', 'below', 'narrow']:
        span = points[a+'Right'] - points[a+'Left']
        angles.append(['span', '+'.join(views[i] for i in use), a, round(angle(span @ basis), 2)])

# The last fit uses all three views. Rectify each traced boundary separately.
for j, view in enumerate(views):
    R = P[j, :, :3]
    eye = -R.T @ P[j, :, 3]
    def local(x):
        ray = R.T @ np.r_[directions(x)[j], 1]
        distance = ((centre-eye) @ normal) / (ray @ normal)
        assert distance > 0
        return (eye + distance * ray - centre) @ basis / pitch

    for a, outline in data['outlines'][view].items():
        angles.append(['outline', view, a, round(major_axis([local(x) for x in outline]), 2)])
        span = local(data['tests'][a+'Right'][j]) - local(data['tests'][a+'Left'][j])
        angles.append(['flat_span', view, a, round(angle(span), 2)])

write('angles.csv', angles)
write('checks.csv', checks)
rows = [['view', 'column', 'model', 'controls', 'rms_px', 'one_step_x', 'one_step_y', 'two_steps_x', 'two_steps_y']]
for name, red in data['red'].items():
    for side in ['left', 'right']:
        for count in [3, 4, 5]:
            pts = np.array(red[side][:count])
            index = np.arange(count)[:, None]
            a, b = np.linalg.lstsq(np.c_[np.ones(count), index], pts, rcond=None)[0]
            def predict(w, i):
                return (w[:2] + w[2:4]*i) / (1 + w[4]*i)
            params = {'linear': np.r_[a, b, 0]}
            if count == 5:
                params['perspective'] = least_squares(
                    lambda w: (predict(w, index) - pts).ravel(), params['linear']).x
            for model, w in params.items():
                rms = np.linalg.norm(predict(w, index)-pts) / np.sqrt(count)
                rows.append([name, side, model, count, round(rms, 2),
                             *np.round(predict(w, -1), 1), *np.round(predict(w, -2), 1)])
write('rows.csv', rows)
