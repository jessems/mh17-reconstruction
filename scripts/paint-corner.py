"""Check the upper paint corner. Run from the project root, after nose-curve.py."""
import csv
from hashlib import sha256
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from numpy.linalg import inv, norm
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import brentq, least_squares
from corner_camera import fit_pose, fit_plane, project, rays, rms

out = Path('evidence/paint-corner')
cfg = json.loads(Path('src/paint-corner.json').read_text())
field = json.loads(Path('evidence/red-strip/field.json').read_text())
spec = json.loads(Path('src/red-strip.json').read_text())
nose = json.loads(Path('src/nose-curve.json').read_text())['field']
cv.setNumThreads(1)


def save(name, rows):
    with (out/(name+'.csv')).open('w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys())
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 7) if isinstance(v, (float, np.floating)) else v for k, v in row.items()})


def photo(key, path):
    assert sha256(path.read_bytes()).hexdigest() == cfg[key]['sha256']
    return cv.imread(str(path)).astype(float)


a = photo('N087', Path('evidence/red-strip/N087.png'))
b = photo('D302', out/'D302.jpg')
# Centre and change units to mm before camera fitting.
world = np.array(field['centres'])*1000
m = np.array(field['camera87'])
m[:, 3] = 1000*m[:, 3] + m[:, :3]@world.mean(0)
world -= world.mean(0)
ids = np.array(list(cfg['pose']), int)
xyz = world[ids-1]
observed = np.array(list(cfg['pose'].values()), float)
u, v = np.hsplit(np.array(cfg['local'], float), 2)
ring = world[np.array(spec['regions']['ring'])-1]
middle = ring.mean(0), np.linalg.svd(ring-ring.mean(0))[2][-1]


def lift(cam, xy, plane):
    o, vectors = rays(cam, xy)
    centre, n = plane
    return o + vectors*((centre-o)@n/(vectors@n))[:, None]


def angle(a, b):
    dot = (a*b).sum(axis=-1)/(norm(a, axis=-1)*norm(b, axis=-1))
    return np.degrees(np.arccos(np.clip(dot, -1, 1)))


def trace(data, t, expected, halfwidth, sign, sigma):
    # Search perpendicular to each run. Interpolate the gradient peak with
    # three points. This is only a sample location, not subpixel accuracy.
    g = sign*gaussian_filter1d(data, sigma, axis=1, order=1)
    base = expected.round().astype(int)
    strip = g[t[:, None], base[:, None] + np.arange(-halfwidth, halfwidth+1)]
    peak = base + strip.argmax(1) - halfwidth
    left, mid, right = [g[t, peak+i] for i in [-1, 0, 1]]
    return np.c_[t, peak + .5*(left-right)/(left-2*mid+right)]


# Paint runs in y in N087 and in x in D302. The bare lip runs across it.
t = np.arange(380, 666)
white_a = trace(a[:, :, 2]-a[:, :, 1], t, 54+(672-t)*.317, 10, 1, 2)
t = np.arange(267, 360)
white_b = trace((b[:, :, 2]-b[:, :, 1]).T, t, 100+(t-261)*.078, 4, 1, 1)
t = np.arange(36, 706)
rim_a = trace(a.mean(2).T, t, np.maximum(685, 685+(t-90)*.337), 8, -1, 1.5)
t = np.arange(94, 284)
rim_b = trace(b.mean(2), t, 257.8+np.minimum.reduce([0*t, (t-102)*.52, (112-t)*.295]), 4, 1, .85)


def crossing(paint, rim, first, blur=1, shift=0, trim=0):
    t, x = paint[trim:len(paint)-trim].T
    h = t-t.mean()
    scale = 1.5 if first else .6
    fit = least_squares(lambda z: z[0]*h + z[1]-x, np.polyfit(h, x, 1), loss='soft_l1', f_scale=scale)
    slope, intercept = fit.x
    def pigment(y):
        return intercept + slope*(y-t.mean()) + shift
    along, height = rim.T
    smooth = gaussian_filter1d(height, 2*scale*blur)
    def edge(x):
        return np.interp(x, along, smooth)
    start = brentq(lambda x: x-pigment(edge(x)), along[0], along[len(rim)//4])
    end = t[0] if first else t[-1]
    xy = np.array([[start, edge(start)], [pigment(end), end]])
    sample = np.c_[along, smooth]
    return (xy, sample) if first else (xy[:, ::-1], sample[:, ::-1])


paint, lip = crossing(white_a, rim_a, True)
indoor, lip_b = crossing(white_b, rim_b, False)
traces = []
for key, lines in [('N087', [white_a[:, ::-1], lip]), ('D302', [white_b, lip_b])]:
    for label, samples in zip(['paint', 'lip'], lines):
        traces.extend(dict(view=key, edge=label, x=x, y=y) for x, y in samples)
save('traces', traces)


def camera(f, keep, centre=(245, 245)):
    return fit_pose(xyz, observed, f, keep, centre)


def local(cam, keep):
    return fit_plane(m, u, v, middle, cam, keep)


def transfer(keep):
    h, _ = cv.findHomography(u[keep], v[keep], method=0)
    def apply(points):
        return cv.perspectiveTransform(points[None].copy(), h)[0]
    return apply, rms(apply(u[keep])-v[keep])


def estimate(cam, plane, line, edge, lengths):
    # Straight chord lengths in mm from the actual intercept on the traced
    # lip. Intersect each segment with the requested sphere about that point.
    x, y = lift(cam, line, plane)
    axis = 0 if cam is m else 1
    forward = edge[edge[:, axis] > line[0, axis]]
    r = np.vstack([x, lift(cam, forward, plane)])-x
    d = norm(r, axis=1)
    assert d[-1] >= max(lengths)
    j = np.argmax(d[:, None] >= lengths, axis=0)
    left, step = r[j-1], r[j]-r[j-1]
    aa, bb = (step*step).sum(1), (step*left).sum(1)
    cc = (left*left).sum(1)-np.square(lengths)
    frac = (np.sqrt(bb*bb-aa*cc)-bb)/aa
    delta = left + frac[:, None]*step
    assert np.allclose(norm(delta, axis=1), lengths)
    return angle(y-x, -delta), project(cam, x+delta)


def intact(lengths):
    with Path('evidence/nose-curve/seam.csv').open() as file:
        contacts = list(csv.DictReader(file))
    x, y, z = np.array([[float(q[k]) for k in ('aft','right','up')] for q in contacts])*1000
    aft = np.array([float(contacts[0][k]) for k in ('daft','dright','dup')])
    def delta(s):
        return s*(y-x) + .5*s*(s-1)*(x-2*y+z)
    chords = np.array([delta(brentq(lambda t: norm(delta(t))-length, 0, 1)) for length in lengths])
    return angle(aft, -chords)


all_pose, all_local = np.arange(len(ids)), np.arange(len(u))
focals = np.arange(500, 2001, 25)


def best(keep, center=(245, 245)):
    trials = [(int(f), *camera(f, keep, center)) for f in focals]
    return min(trials, key=lambda row: row[2]), trials


(focal, main, error), trials = best(all_pose)
near, near_error = local(main, all_local)
homography, warp_error = transfer(all_local)
lengths = np.arange(10, 101, 5)
old, old_xy = estimate(m, middle, paint, lip, lengths)
new, new_xy = estimate(m, near, paint, lip, lengths)
later, later_xy = estimate(main, near, indoor, lip_b, lengths)
before = intact(lengths)
spans = [dict(mm=int(length), middle_deg=x, nearby_deg=y, intact_deg=z, indoor_nearby_deg=w,
              middle_x=e[0], middle_y=e[1], nearby_x=g[0], nearby_y=g[1])
         for length, x, y, z, w, e, g in zip(lengths, old, new, before, later, old_xy, new_xy)]
save('spans', spans)


def predicted(cam, plane):
    return project(cam, lift(m, paint[:1], plane))[0]


def gap(q):
    return norm(q-indoor[0])


def summary(label, f, cam, err, subset=all_local):
    patch, fit = local(cam, subset)
    warp, hfit = transfer(subset)
    a, b, c = predicted(cam, middle), predicted(cam, patch), warp(paint)[0]
    tmp, _ = estimate(m, patch, paint, lip, [10, 30, 70])
    return dict(test=label, focal_px=f, pose_rms_px=err, nearby_rms_px=fit, warp_rms_px=hfit,
                middle_miss_px=gap(a), nearby_miss_px=gap(b), warp_miss_px=gap(c),
                nearby_10_deg=tmp[0], nearby_30_deg=tmp[1], nearby_70_deg=tmp[2])


checks = [summary('main', focal, main, error)]
checks.extend(summary('focal', f, cam, err) for f, cam, err in trials)
for cx in [145, 345]:
    for cy in [145, 345]:
        result, _ = best(all_pose, (cx, cy))
        checks.append(summary('centre %d %d' % (cx, cy), *result))
omissions = []
for i in all_pose:
    result, _ = best(all_pose[all_pose != i])
    key = 'R%02d' % ids[i]
    checks.append(summary('omit '+key, *result))
    omitted = project(result[1], xyz[i:i+1])[0]
    omissions.append(dict(mark=key, method='camera', held_out_px=norm(omitted-observed[i])))
for i in all_local:
    subset = all_local[all_local != i]
    key = 'L%02d' % (i+1)
    checks.append(summary('omit '+key, focal, main, error, subset))
    apply, _ = transfer(subset)
    patch, _ = local(main, subset)
    for method, pred in [('nearby', project(main, lift(m, u[i:i+1], patch))[0]), ('warp', apply(u[i:i+1])[0])]:
        omissions.append(dict(mark=key, method=method, held_out_px=norm(pred-v[i])))
save('checks', checks)
save('omissions', omissions)

# How much is visible without either camera model? Measure both traces in
# N087 pixel coordinates. Use the inverse map only on the local area.
mapping, _ = cv.findHomography(u, v, method=0)
def to_field(xy):
    return cv.perspectiveTransform(xy[None].copy(), inv(mapping))[0]


def pixel_angle(line, rim, span):
    x, y = line
    point = np.array([x[0]+span, np.interp(x[0]+span, *rim.T)])
    return angle(y-x, x-point)


def turn(label, h):
    inverse = inv(h)
    line, edge = [cv.perspectiveTransform(x[None].copy(), inverse)[0] for x in (indoor, lip_b)]
    assert np.all(np.diff(edge[:, 0]) > 0)
    short, mid, long = [pixel_angle(line, edge, px) for px in [35,105,280]]
    point = cv.perspectiveTransform(paint[None].copy(), h)[0,0]
    return dict(test=label, miss_px=gap(point), short_deg=short, medium_deg=mid,
                long_deg=long, change_deg=short-long)


affine = np.linalg.lstsq(np.c_[u, np.ones(len(u))], v, rcond=None)[0].T
turns = [turn('main', mapping), turn('affine', np.vstack([affine,[0,0,1]]))]
for i in all_local:
    keep = all_local != i
    turns.append(turn('omit L%02d' % (i+1), cv.findHomography(u[keep], v[keep], method=0)[0]))
save('alignment', turns)


def readings(name, line_a=paint, edge_a=lip, line_b=indoor, edge_b=lip_b):
    x = line_a[0]
    trial = to_field(line_b)
    edge = to_field(edge_b)
    assert np.all(np.diff(edge[:, 0]) > 0)
    def miss(q):
        return norm(q-line_b[0])
    old = project(main, lift(m, x[None], middle))[0]
    nearby = project(main, lift(m, x[None], near))[0]
    item = dict(test=name, x87=x[0], y87=x[1], x302=line_b[0,0], y302=line_b[0,1],
                middle_miss_px=miss(old), nearby_miss_px=miss(nearby), warp_miss_px=miss(homography(line_a)[0]))
    for label, line, rim in [('N087', line_a, edge_a), ('D302_in_N087', trial, edge)]:
        for length in [35, 105, 280]:
            item[label+'_'+str(length)+'px_deg'] = pixel_angle(line, rim, length)
    for label, patch in [('middle', middle), ('nearby', near)]:
        angles, _ = estimate(m, patch, line_a, edge_a, [10, 30, 70])
        for s, value in zip([10, 30, 70], angles):
            item[label+'_'+str(s)+'mm_deg'] = value
    return item


tests = [readings('main')]
for name, change in [('half blur', dict(blur=.5)), ('double blur', dict(blur=2)),
                     ('short paint', dict(trim=18)), ('shift left', dict(shift=-1)), ('shift right', dict(shift=1))]:
    tests.append(readings('N087 '+name, *crossing(white_a, rim_a, True, **change)))
    tests.append(readings('D302 '+name, paint, lip, *crossing(white_b, rim_b, False, **change)))
save('edge-tests', tests)

# Keep the original calculation separate from the common-length comparisons.
original = np.array([*nose['upper'], nose['edge'][1], nose['edge'][-2]])
x0, x1, x2, x3 = lift(m, original, middle)
assert abs(angle(x1-x0, x2-x3)-96.3757751) < .001
predictions = {'observed': indoor[0], 'middle': predicted(main, middle),
               'nearby': predicted(main, near), 'warp': homography(paint)[0]}
save('corner', [dict(test=key, x302=q[0], y302=q[1], miss_px=gap(q)) for key, q in predictions.items()])
model = dict(points=predictions, local=v, pose=observed, spans=spans, focal=focal)
# Matched detail plate and the two independent edge traces.
def panel(image, box, factor, pts, anchors, colour, boundary, rim, title):
    x, y, w, h = box
    pic = cv.resize(image[y:y+h, x:x+w].astype('uint8'), None, fx=factor, fy=factor, interpolation=cv.INTER_CUBIC)
    def xy(p):
        return np.rint((p-[x,y]+.5)*factor-.5).astype('int32')
    def stroke(path, col):
        for width, tone in [(5,(24,31,38)), (2,col)]:
            cv.polylines(pic, [xy(path)], False, tone, width, cv.LINE_AA)
    stroke(boundary, (44,205,255))
    stroke(rim, (225,238,74))
    for p in anchors:
        cv.circle(pic, xy(p), 7, (29,29,29), 3, cv.LINE_AA)
        cv.circle(pic, xy(p), 7, (255,255,255), 2, cv.LINE_AA)
    for i, p in enumerate(pts):
        c = xy(p)
        for weight, col in [(4,(18,29,33)), (2,colour)]:
            cv.circle(pic, c, 8, col, weight, cv.LINE_AA)
            cv.putText(pic, str(i+1), c+[7,-6], cv.FONT_HERSHEY_SIMPLEX, .51, col, weight-1, cv.LINE_AA)
    pic = cv.copyMakeBorder(pic, 45, 0, 0, 0, cv.BORDER_CONSTANT, value=(34,29,24))
    cv.putText(pic, title, (16,29), cv.FONT_HERSHEY_SIMPLEX, .65, (248,244,240), 1, cv.LINE_AA)
    return pic


plate = np.hstack([panel(a, (0,240,720,540), 1, u, np.array(spec['pairs'])[ids-1,:2],
                        (65,250,255), paint, lip, 'N087   /   Field   /   Jeroen Akkermans'),
                   panel(b, (225,65,264,180), 3, v, observed, (65,250,255), indoor, lip_b,
                         'D302   /   Recovered piece   /   Dutch Safety Board')])
assert cv.imwrite(str(out/'pairs.jpg'), plate, [cv.IMWRITE_JPEG_QUALITY,94])
print(checks[0])

# The viewer compares image directions with a common horizontal span.
# D302 is resampled once. Held-out points remain in its original pixels.
box = [0, 350, 465, 465]
translation = np.eye(3)
translation[:2, 2] = -np.array(box[:2])
views = {}
for key, image, line, edge in [('N087', a[350:815, :465], paint, lip),
                               ('D302', cv.warpPerspective(b, translation@inv(mapping), (465,465)), to_field(indoor), to_field(lip_b))]:
    assert cv.imwrite(str(out/(key+'.webp')), image.astype('uint8'), [cv.IMWRITE_WEBP_QUALITY, 96])
    series = []
    for span in range(35, 281, 5):
        x = line[0, 0]+span
        series.append(dict(px=span, angle=round(pixel_angle(line, edge, span), 5),
                           end=[round(x,5), round(np.interp(x, *edge.T),5)]))
    views[key] = dict(paint=line, edge=edge, series=series)
model.update(views=views, box=box)
(out/'model.json').write_text(json.dumps(model, separators=(',', ':'), allow_nan=False,
                                        default=lambda arr: arr.round(5).tolist())+'\n')
