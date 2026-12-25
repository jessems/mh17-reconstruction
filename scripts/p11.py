"""Bound what the cameras can see through the P11 outline. Run from the repo root."""
import argparse
import csv
import hashlib
import io
import json
import zipfile
from itertools import combinations, product
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image
from scipy.optimize import linprog
from scipy.spatial import ConvexHull

import behind as rear

cv.setNumThreads(1)
out = Path('evidence/p11')
out.mkdir(exist_ok=True)
damage = json.loads(Path('src/cockpit-damage.json').read_text())
readings = json.loads(Path('src/p11-readings.json').read_text())
names = list(damage['views'])
boxes = {**damage['views'], **readings['additionalCrops']}
outline = {n: damage['outlines'][n]['narrow'] for n in names}
peaks = readings['peaks']
assert names == list(peaks) == ['J007', 'J012', 'J015']
widths = readings['widths']
norm = rear.norm


def table(name, columns, rows):
    with (out / name).open('w', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(columns.split())
        writer.writerows([[round(float(x), 7) if isinstance(x, (float, np.floating)) else x
                           for x in row] for row in rows])


def source(n):
    return (Path('evidence/cockpit') if n in names else out) / (n+'.png')


def verify(archive):
    files = []
    for n, box in boxes.items():
        meta = rear.front[n]
        path = source(n)
        if archive:
            with zipfile.ZipFile(archive) as z:
                raw = z.read(meta['source'])
            assert hashlib.sha256(raw).hexdigest() == meta['sourceHash']
            photo = Image.open(io.BytesIO(raw))
            assert photo.size == (4608, 2592)
            crop = photo.crop(box)
            if n not in names:
                crop.save(path)
            assert np.array_equal(crop, Image.open(path))
        with Image.open(path) as im:
            assert im.size == (box[2]-box[0], box[3]-box[1])
            if n in names:
                im.crop(readings['displayCrops'][n]).save(out / (n+'.png'))
        files.append([n, path, *box, hashlib.sha256(path.read_bytes()).hexdigest(),
                      meta['source'], meta['sourceHash']])
    if not archive:
        saved = list(csv.DictReader((out/'sources.csv').read_text().splitlines()))
        assert {r['id']: r['crop_sha256'] for r in saved} == {r[0]: r[-3] for r in files}
    table('sources.csv', 'id file x0 y0 x1 y1 crop_sha256 source source_sha256', files)


def frame(n, xy):
    return (np.array(xy) + boxes[n][:2] + .5) / rear.scale


def crop_pixel(n, xyz):
    return rear.project(rear.views[n], xyz, rear.focal)*rear.scale - .5 - boxes[n][:2]


def point(obs):
    return rear.triangulate({n: frame(n, xy) for n, xy in obs.items()})


def eye(n):
    p = rear.views[n]
    return -p[:, :3].T @ p[:, 3]


# The local coordinate system uses the same thirteen centres as CAUSE.md.
anchors = {k: point(dict(zip(names, row)))[0] for k, row in damage['controls'].items()}
centres = np.array(list(anchors.values()))
origin = centres.mean(0)
normal = np.linalg.svd(centres-origin, full_matrices=False)[2][-1]
normal *= np.sign(normal @ (eye(names[0])-origin))
unit = np.median([norm(anchors['r'+str(i+1)]-anchors['r'+str(i)]) for i in range(1, 4)])
along = anchors['r4']-anchors['r1']
along -= normal * (normal @ along)
along /= norm(along)
axes = np.stack([along, np.cross(along, normal), -normal], axis=1)
p11 = rear.openings()[2]
zero = p11 - normal*((p11-origin) @ normal)


def expanded(n, polygon, radius):
    # Convex enclosure of radially corrected corners at each picked vertex.
    corners = np.array([[-1,-1],[-1,1],[1,-1],[1,1]])
    pix = (np.array(polygon)[:, None, :] + radius*corners).reshape(-1, 2)
    return rear.rays(frame(n, pix), rear.focal)


def cone(n, polygon, radius):
    h = ConvexHull(expanded(n, polygon, radius)).equations
    p = rear.views[n]
    # If z_camera > 0 then a*u + b*v + c <= 0 becomes a*x + b*y + c*z <= 0.
    m = np.vstack([h @ p, -p[2]])
    return np.c_[m[:, :3], (m[:, :3] @ origin + m[:, 3]) / unit]


def constraints(regions, width):
    return np.vstack([cone(n, xy, width) for n, xy in regions.items()])


def furthest(h, direction=normal, center=origin):
    # The LP variable is (world - origin) / unit. No particular backing is required.
    sol = linprog(direction, h[:, :3], -h[:, 3], bounds=(None, None), method='highs',
                  options={'primal_feasibility_tolerance': 1e-9, 'dual_feasibility_tolerance': 1e-9})
    if sol.status == 2:
        return None
    assert sol.success, sol.message
    return (center-origin) @ direction/unit - sol.fun


def box_size(reads):
    # Smallest common per-axis allowance under which all point boxes intersect.
    regions = {n: [p] for n, p in reads.items()}
    lo, hi = 0., 20.
    assert furthest(constraints(regions, hi)) is not None
    for _ in range(17):
        mid = (lo+hi)/2
        if furthest(constraints(regions, mid)) is None:
            lo = mid
        else:
            hi = mid
    return hi


def section_rays(n, xy, width):
    uv = expanded(n, xy, width)
    directions = np.c_[uv, np.ones(len(uv))] @ rear.views[n][:, :3]
    assert np.all(directions @ normal < 0)
    start = eye(n) + directions * (((zero-eye(n)) @ normal) / (directions @ normal))[:, None]
    rate = directions @ axes[:, :2] / (-directions @ normal)[:, None]
    coords = (start-zero) @ axes[:, :2] / unit
    return np.c_[coords, rate][ConvexHull(coords).vertices]


def aperture():
    limits, drawings, rows = {}, {}, []
    for width in widths:
        limits[width] = {}
        drawings[width] = {n: section_rays(n, outline[n], width) for n in names}
        for ids in [*combinations(names, 2), tuple(names)]:
            h = constraints({n: outline[n] for n in ids}, width)
            depth = furthest(h)
            key = '+'.join(ids)
            limits[width][key] = depth
            rows.append([key, width, depth, -furthest(h, -normal)])
    table('overlap.csv', 'views padding_px max_behind min_behind', rows)
    # Change only the reference plane. Keep all rays and the original pitch fixed.
    near = sorted(anchors, key=lambda k: norm(anchors[k]-p11))
    planes = [('all', list(anchors))]
    planes += [('omit_'+k, [a for a in anchors if a != k]) for k in anchors]
    planes += [('nearest_'+str(count), near[:count]) for count in (5, 7, 9)]
    rows = []
    for label, keys in planes:
        pts = np.array([anchors[k] for k in keys])
        center = pts.mean(0)
        axis = np.linalg.svd(pts-center, full_matrices=False)[2][-1]
        axis *= np.sign(axis @ normal)
        angle = np.degrees(np.arccos(np.clip(axis @ normal, -1, 1)))
        rows.append([label, '+'.join(keys), angle, *[furthest(constraints(outline, w), axis, center)
                                                    for w in (0, 2.5, 4)]])
    table('planes.csv', 'plane anchors change_deg as_traced pad_2_5 pad_4', rows)
    # How much sensitivity is gained or lost by choosing other images?
    rows = []
    for left, right in combinations(boxes, 2):
        a, b = eye(left)-p11, eye(right)-p11
        angle = np.degrees(np.arccos(a @ b/(norm(a)*norm(b))))
        other = p11 - a*unit/(a @ normal)
        rows.append([left, right, angle, norm(crop_pixel(right, other)-crop_pixel(right, p11))])
    table('screen.csv', 'from to angle_deg shift_one_spacing_px', rows)
    return dict(bounds=limits, rays=drawings)


def colour_region(n, key):
    image = np.asarray(Image.open(source(n)), dtype=np.int16)
    r, g, b = np.moveaxis(image, 2, 0)
    shape = cv.fillPoly(np.zeros(g.shape, np.uint8), [np.int32(damage['outlines'][n][key])], 1)
    size = 2*readings['erosion']+1
    return cv.erode(shape, np.ones((size, size), np.uint8)) > 0, g-np.maximum(r, b)


def colours():
    rows, pixels = [], {}
    for n in names:
        inside, excess = colour_region(n, 'narrow')
        pixels[n] = np.argwhere(inside & (excess >= 4))[:, ::-1]
        rows.append([n, inside.sum(), excess[inside].max(),
                     *[(inside & (excess >= t)).sum() for t in [4,8,12,16]]])
    table('colour.csv', 'view interior max_excess at_least_4 at_least_8 at_least_12 at_least_16', rows)
    return pixels[names[2]], excess


def other_openings():
    # A second camera may see the same point through a neighbouring opening.
    rows, selected = [], []
    masks = {}
    for n, key in product(names, ['top', 'below', 'narrow']):
        inside, excess = colour_region(n, key)
        masks[n, key] = np.argwhere(inside & (excess >= readings['greenThreshold']))[:, ::-1]
    for size in (2, 3):
        for frames in combinations(names, size):
            for marks in product(['narrow', 'top', 'below'], repeat=size):
                if 'narrow' not in marks or len(set(marks)) < 2:
                    continue
                outlines = {n: damage['outlines'][n][k] for n, k in zip(frames, marks)}
                greens = {n: masks[n,k] for n, k in zip(frames, marks)}
                for w in [0, 2.5, 4, 6]:
                    h = constraints(outlines, w)
                    upper = furthest(h)
                    lower = -furthest(h, -normal) if upper is not None else None
                    # Convex enclosures provide a conservative rejection test only.
                    green_bound = None
                    if all(len(x) for x in greens.values()):
                        green_bound = furthest(constraints(greens, w))
                    if size == 2 and green_bound is not None and green_bound > 0:
                        a, b = frames
                        for u in greens[a]:
                            if furthest(constraints({a: [u], b: greens[b]}, w)) is None:
                                continue
                            for v in greens[b]:
                                pair = constraints({a: [u], b: [v]}, w)
                                far = furthest(pair)
                                if far is not None and far > 0:
                                    selected.append([a, marks[0], *u, b, marks[1], *v, w,
                                                     -furthest(pair, -normal), far])
                    rows.append(['+'.join(frames), '+'.join(marks), w, lower, upper,
                                 '+'.join(str(len(v)) for v in greens.values()), green_bound])
    table('cross.csv', 'views openings padding_px min_behind max_behind green_counts green_hull_max_behind', rows)
    table('cross-pixels.csv', 'first mark_1 x1 y1 second mark_2 x2 y2 padding_px min_behind max_behind', selected)


def spot_checks():
    rows, fits = [], []
    first, second, last = names
    for key, row in {**damage['controls'], **damage['tests']}.items():
        rows.append([key, box_size(dict(zip(names, row)))])
    table('controls.csv', 'mark minimum_box_px', rows)
    comparisons = []
    for i, j in product([0, 1], repeat=2):
        pair = {first: peaks[first][i], second: peaks[second][j]}
        xyz, err = point(pair)
        predicted = crop_pixel(last, xyz)
        if i == j:
            fits.append(predicted)
        for k in [0, 1]:
            obs = peaks[last][k]
            comparisons.append([i+1, j+1, k+1, box_size(pair), err*rear.scale, (xyz-origin)@normal/unit,
                                *predicted, *obs, norm(predicted-obs), box_size({**pair, last: obs})])
    table('pairings.csv', 'J007 J012 J015 pair_min_box_px pair_max_error_px toward_front predicted_x predicted_y read_x read_y miss_px triple_min_box_px', comparisons)
    pixels, excess = colours()
    counts, accepted, depth = [], [], []
    for i in range(2):
        for w in [1, 2, 2.5, 3, 4, 6]:
            h = constraints({n: [peaks[n][i]] for n in names[:2]}, w)
            depth.append([i+1, w, -furthest(h), furthest(h, -normal)])
            if w not in [2.5, 3, 4]:
                continue
            # Test real pixel centres individually. A hull around all green pixels
            # would erroneously admit the uncoloured gaps between separate groups.
            allowed = []
            for x, y in pixels:
                joint = np.vstack([h, cone(last, [[x, y]], w)])
                far = furthest(joint)
                if far is not None:
                    allowed.append(excess[y, x])
                    accepted.append([i+1, w, x, y, excess[y, x], -furthest(joint, -normal), far])
            counts.append([i+1, w, *[sum(c >= t for c in allowed) for t in [4,8,12,16]]])
    table('spots-depth.csv', 'pair padding_px min_toward_front max_toward_front', depth)
    table('compatible.csv', 'pair padding_px x y green_excess min_behind max_behind', accepted)
    table('green.csv', 'pair padding_px at_least_4 at_least_8 at_least_12 at_least_16', counts)
    return dict(peaks=peaks, forecast=fits, green=[[x, y] for x, y in pixels if excess[y,x]>=readings['greenThreshold']])


def strip_checks():
    # Rebuild all the rear poses from the previous study. Compare the convex hull
    # of actually measured texture with the unlimited extension of its plane.
    lm = {i: rear.triangulate(rear.picks[i]) for i in rear.controls+[rear.check]}
    rows = []
    limits = [constraints({n: outline[n] for n in ids}, 4) for ids in combinations(names, 2)]
    old = list(csv.DictReader((rear.E/'sensitivity.csv').read_text().splitlines()))
    for trial in old:
        if trial['opening'] != 'P11':
            continue
        label, multiplier = trial['fit'], float(trial['rear_focal_multiplier'])
        use = list(rear.controls)
        if label == 'front_error_under_4':
            use = [n for n in use if lm[n][1] < 4]
        if label == 'first_ten':
            use = use[:10]
        if label == 'include_fold':
            use.append(rear.check)
        if label.startswith('omit_'):
            use.remove(label[5:])
        contrast = int(label != 'raw_contrast')
        fit = rear.solve(lm, rear.openings(), use, multiplier, 'linear' if label == 'linear' else 'soft_l1', contrast)
        assert np.max(np.abs(fit['centres'][:,2].ravel() - [float(trial[k]) for k in ['J058_x','J058_y','J075_x','J075_y']])) < .001
        samples = np.loadtxt(rear.E/f'rail{contrast}.csv', delimiter=',', skiprows=1)
        pairs = np.unique(samples[:, :4], axis=0).reshape(-1, 2, 2)
        uv = rear.rays((pairs + rear.offset + .5) / rear.scale, rear.focal*multiplier)
        pts = cv.triangulatePoints(*fit['cameras'], uv[:,0].T.copy(), uv[:,1].T.copy()).T
        xyz = pts[:, :3]/pts[:, 3:]
        center = xyz.mean(0)
        axis = np.linalg.svd(xyz-center, full_matrices=False)[2][-1]
        axis *= np.sign(normal @ axis)
        near = [-furthest(h, axis, center) for h in limits]
        far = [furthest(h, -axis, center) for h in limits]
        for n in names:
            hull = cv.convexHull(np.float32(crop_pixel(n, xyz)))
            ring = cv.convexHull(np.float32(outline[n]))
            area, _ = cv.intersectConvexConvex(hull, ring)
            rows.append([label, multiplier, len(use), n, len(xyz), fit['stereoMedian'],
                         area/cv.contourArea(ring), *near, *far])
    table('strip.csv', 'fit rear_focal n view texture_pairs stereo_median_px overlap_fraction min_7_12 min_7_15 min_12_15 max_7_12 max_7_15 max_12_15', rows)


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--archive', type=Path, help='Optional July 23 ZIP to check or extract native crops')
    verify(cli.parse_args().archive)
    results = dict(views=names, outlines=outline, **aperture(), **spot_checks())
    other_openings()
    strip_checks()
    def encode(v):
        if isinstance(v, np.ndarray):
            return v.round(9).tolist()
        return v.item()
    (out/'model.json').write_text(json.dumps(results, default=encode, allow_nan=False, separators=(',', ':'))+'\n')
    print('Verified original-pixel crops and computed visibility limits, 8 peak assignments and 33 strip fits.')
