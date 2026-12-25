"""Verify the P06 comparison without importing the image search or mapping code."""
import csv
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import label
from scipy.spatial import Delaunay


def read(table):
    with Path('reverse-' + table + '.csv').open() as f:
        return list(csv.DictReader(f))


def close(a, b, tol=0.00001):
    np.testing.assert_allclose(np.asarray(a, float), np.asarray(b, float), rtol=0, atol=tol)


def mapped(h, xy):
    x, y = np.asarray(xy, float).T
    u, v, d = (a*x + b*y + c for a, b, c in h)
    return np.column_stack([u/d, v/d])


def distances(a, b):
    return np.linalg.norm(np.asarray(a, float) - np.asarray(b, float), axis=-1)


def rms(errors):
    return np.sqrt(np.mean(np.square(errors)))


data = json.loads(Path('src/reverse.json').read_text())
picks = json.loads(Path('src/reverse-readings.json').read_text())
front, first, second = picks['views']
marks = json.loads(Path('src/path-readings.json').read_text())['grids'][front]['marks']
points = picks['landmarks'] + picks['checks']
columns = np.array([r[2:] for r in points]).reshape(-1, 3, 2)
src = columns[:, 0]
assert Delaunay(src[:10]).find_simplex(marks[1]) < 0
screen, fits, controls, light, matches = map(read, ['screen','fits','controls','light','matches'])
assert list(map(len, [screen, fits, controls, light])) == [620, 31, 434, 56]
for key, winner in [(front, 'J007'), (first, second)]:
    rows = [r for r in screen if r['reference'] == key]
    assert len({r['candidate'] for r in rows} - {key}) == 310
    assert max(rows, key=lambda r: int(r['inliers_4px'] or 0))['candidate'] == winner

for j, key in enumerate([first, second], start=1):
    summary = data[key]
    centres = {}
    for f in (v for v in fits if v['image'] == key):
        name = f['fit']
        rows = [r for r in controls if r['image'] == key and r['fit'] == name]
        assert [r['id'] for r in rows] == [r[0] for r in points]
        target = columns[:, j].copy()
        if name == 'other_C03':
            target[8] = picks['secondC03']
        close([[r['target_x'], r['target_y']] for r in rows], target)
        used = np.array([r['used'] == '1' for r in rows])
        assert used.sum() == int(f['num_points'])
        h = np.array([[float(f[f'h{a}{b}']) for b in range(3)] for a in range(3)])
        pred = mapped(h, src)
        errors = distances(pred, target)
        close(pred, [[r['prediction_x'], r['prediction_y']] for r in rows])
        close(errors, [r['error_px'] for r in rows])
        close(rms(errors[used]), f['rms_px'])
        projected = mapped(h, marks)
        close(projected, [[f[t+'_x'], f[t+'_y']] for t in ['left','middle','right']])
        assert np.linalg.det(h) / (h[2] @ np.r_[marks[1], 1])**3 < 0
        centres[name] = projected[1]
        if name == 'projective':
            assert used.tolist() == [True]*10 + [False]*4
            close(h, summary['fit'])
            close(projected, summary['xy'])
            close(rms(errors[used]), summary['rms'])
            close(pred[~used], summary['checks'])
            close(errors[~used], summary['checkErrors'])
            nearest = min(distances(projected[[0, 2]], projected[1]))
            assert np.count_nonzero(errors[~used] > nearest) >= 2
            print(key, 'nearest projected flank', round(nearest, 3), 'largest check miss', round(max(errors[~used]), 3))
    assert len(centres) == (16 if j == 1 else 15)
    omitted = np.asarray([centres['omit_'+r[0]] for r in picks['landmarks']])
    close(omitted, summary['omit'])
    close(max(distances(omitted, centres['projective'])), summary['maxShift'])
    close(centres['affine'], summary['alt'])

    # Decode the JPEG separately. SciPy labels components independently of OpenCV.
    rgb = np.asarray(Image.open('evidence/paths/'+key+'.jpg').convert('RGB'))
    names = ['left','middle','right'] + [row[0] for row in picks['checks']]
    probes = dict(zip(names, summary['xy'] + summary['checks']))
    for cutoff in [160, 180, 200, 220]:
        groups, _ = label((rgb > cutoff).all(axis=2), structure=np.ones((3, 3)))
        counts = np.bincount(groups.ravel())
        counts[0] = 0
        xy = np.argwhere(counts[groups] >= 3)[:, ::-1]
        rows = [r for r in light if r['image'] == key and int(r['threshold']) == cutoff]
        assert {r['id'] for r in rows} == set(probes)
        for r in rows:
            pt = probes[r['id']]
            close(pt, [r['prediction_x'], r['prediction_y']])
            d = distances(xy, pt)
            close(d.min(), r['distance_px'])
            close(xy[d.argmin()], [r['nearest_x'], r['nearest_y']])
            close(d.min()*2 / distances(summary['xy'][0], summary['xy'][2]), r['distance_in_half_spacings'])

rear = data['repeat']
assert len(matches) == rear['pairs'] == 127
keep = np.array([r['inlier'] == '1' for r in matches])
assert keep.sum() == rear['inliers'] == 103
prediction = mapped(rear['fit'], [[r['x'], r['y']] for r in matches])
errors = distances(prediction, [[r['target_x'], r['target_y']] for r in matches])
close(errors, [r['error_px'] for r in matches], 0.00003)
close(rms(errors[keep]), rear['rms'])
repeat = mapped(rear['fit'], data[first]['xy'])
close(repeat, rear['xy'])
close(distances(repeat, data[second]['xy']), rear['errors'])
assert rear['errors'][1] > nearest
print('Verified 31 maps, 434 point projections, 56 brightness checks and the rear pair transfer.')
