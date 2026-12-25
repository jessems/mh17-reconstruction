"""Fit pre-crash roof silhouettes, then test the fixed roadside predictions.
Run from the project root. All crops needed for the calculation are local.
"""
import csv
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.optimize import least_squares

cv.setNumThreads(1)
out = Path('evidence/roof-curvature')


def load(name):
    return json.loads(Path(name + '.json').read_text())


def rows(name):
    with open('evidence/' + name + '.csv') as f:
        return list(csv.DictReader(f))


def save(name, table):
    with (out / (name + '.csv')).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(table[0]), lineterminator='\n')
        w.writeheader()
        for row in table:
            w.writerow({k: round(float(v), 7) if isinstance(v, (float, np.floating)) else v
                        for k, v in row.items()})


spec = load('src/roof-curvature')
frames = load('src/airframe-cockpit')
photos = load('evidence/airframe/sources')
cameras = load('evidence/airframe/fits')
cockpit = load('evidence/airframe/cockpit')
windows = np.array(cockpit['referenceXYZ'])
rim = [2, 3, 6, 7, 9, 10]
views = [k for k in spec if 'columns' in spec[k]]
images, matrix, inverse, edges = {}, {}, {}, {}


def project(k, xyz):
    m = matrix[k]
    p = xyz @ m[:, :3].T + m[:, 3]
    return p[:, :2] / p[:, 2:]


def trace(k):
    # The guide limits the search band. Only the measured gradients enter the fit.
    gray = cv.cvtColor(images[k], cv.COLOR_BGR2GRAY).astype(float)
    grad = np.diff(cv.GaussianBlur(gray, (0, 0), 1.8), axis=0)
    x = np.linspace(.5, 4.5, 200)
    uv = project(k, np.c_[x, x*0, 1.65 + .54*(x-2.5) - .09*(x-2.5)**2])
    cols = np.arange(*spec[k]['columns'], 3)
    guide = np.interp(cols, *uv[np.argsort(uv[:, 0])].T)
    picks = []
    for u, v in zip(cols, guide):
        lo = int(v) - 13
        j = lo + np.argmax(grad[lo:lo+26, u])
        l, p, r = grad[j-1:j+2, u]
        assert lo < j < lo+25 and p > 0
        picks.append([u, j + .5 + .5*(l-r)/(l+r-2*p), p])
    return np.array(picks)


for k in views:
    folder = Path('evidence/airframe') if k in frames else out
    images[k] = cv.imread(str(folder / (k + '-nose.png')))
    box = (frames[k] if k in frames else spec[k])['box']
    assert images[k].shape[:2] == (box[3]-box[1], box[2]-box[0])
    # Undo the earlier image resampling about pixel centres, then crop.
    m = np.array(cameras[k]['matrix'])
    scale = np.array(photos[k]['size']) / photos[k]['workingSize']
    offset = (np.array(cameras[k]['offset'])+.5)*scale - .5 - box[:2]
    m[:2] = m[:2]*scale[:, None] + offset[:, None]*m[2]
    matrix[k], inverse[k] = m, np.linalg.inv(m[:, :3])
    edges[k] = trace(k)


def height(q, x, y):
    a, b, c, d, e = q
    return a + b*(x-2.5) + c*(x-2.5)**2 - d*y*y*(1+e*y*y)


def tangent(q, k, uv):
    # Minimise ray height minus roof height along each camera ray.
    inv = inverse[k]
    o = -inv @ matrix[k][:, 3]
    rays = np.c_[uv, np.ones(len(uv))] @ inv.T
    x, y, z = o
    u, v, w = rays.T
    a, b, c, d, e = q
    g = w - b*u - 2*c*(x-2.5)*u + 2*d*y*v
    h = 2*(d*v*v - c*u*u)
    t = -g/h
    if e:
        for _ in range(5):
            Y = y + t*v
            t -= (g+h*t+4*d*e*v*Y**3)/(h+12*d*e*v*v*Y**2)
    p = o + t[:, None]*rays
    X, Y, Z = p.T
    n = np.c_[-b-2*c*(X-2.5), 2*d*Y*(1+2*e*Y**2), np.ones(len(t))]
    # Derivative in the vertical image direction at the minimum.
    return (Z-height(q, X, Y))/(-t*(n @ inv[:, 1])), p


def outline(q, k):
    uv = edges[k][:, :2].copy()
    for _ in range(3):
        uv[:, 1] += tangent(q, k, uv)[0]
    err, p = tangent(q, k, uv)
    assert max(abs(err)) < 1e-5
    return uv[:, 1] - edges[k][:, 1], p


def rim_gap(q, ids=rim, xyz=windows):
    x, y, z = xyz[ids].T
    return height(q, x, y) - z


def fit(omit=None, ids=rim, straight=False, e=0., lip=0., xyz=windows, weight=125, local=False, offsets=False):
    # Fit the ray tangency residual in pixel units. Reproject exactly for scoring.
    def params(v):
        a, b, c, d = v[:4]
        return np.array([a, b, 0. if straight else c, d, e])

    def loss(v):
        q = params(v)
        data = []
        for k in views:
            if k == omit:
                continue
            r, _ = tangent(q, k, edges[k][:, :2])
            if local:
                # Crop by station once using the main fit, never during minimisation.
                r = r[local_mask[k]]
            if offsets:
                r = r - r.mean()
            data.append(r)
        return np.concatenate(data + [(rim_gap(q, ids, xyz)-lip)*weight])

    result = least_squares(loss, [1.65, .5, -.1, .45], loss='soft_l1', f_scale=2.,
                           bounds=([1, 0, -1, .05], [2.4, 1, 0, 2]))
    assert result.success
    return params(result.x)


base = fit()
local_mask = {k: np.abs(outline(base, k)[1][:, 0]-2.5) <= .65 for k in views}
trials = {'main': base, **{'omit '+k: fit(omit=k) for k in views},
          'front corners': fit(ids=[6, 9, 10]), 'rear corners': fit(ids=[2, 3, 7]),
          'rim +50 mm': fit(lip=.05), 'rim -50 mm': fit(lip=-.05),
          'softer sides': fit(e=-.065), 'steeper sides': fit(e=.25),
          'half rim weight': fit(weight=62.5), 'double rim weight': fit(weight=250),
          'local': fit(local=True), 'free image heights': fit(offsets=True),
          'outlines only': fit(ids=[])}
for k in views:
    trials['outlines without '+k] = fit(omit=k, ids=[])
checks, contours = [], []
for k in views:
    test = trials['omit '+k]
    err, p = outline(base, k)
    held, _ = outline(test, k)
    control, _ = outline(fit(omit=k, straight=True), k)
    checks.append(dict(view=k, columns=len(err), fit_px=np.mean(abs(err)),
                       held_px=np.mean(abs(held)), bias_px=np.mean(held),
                       straight_px=np.mean(abs(control)), max_right_m=max(abs(p[:, 1]))))
    for (u, v, g), b, h, c, (x, y, z) in zip(edges[k], err, held, control, p):
        contours.append(dict(view=k, u=int(u), v=v, gradient=g, fitted_v=v+b,
                             withheld_v=v+h, straight_v=v+c, aft=x, right=y, up=z))
save('outlines', contours)
save('withheld', checks)

# Independent predictions are frozen before testing the seven lines.
marks = load('evidence/grey-skin/model')
panel = rows('steep-view/refits')


def xyz(row):
    return np.array([float(row[k]) for k in ['aft', 'right', 'up']])


sources = {'first': xyz(next(r for r in rows('small-marks/models')
                             if r['data'] == 'direction' and r['model'] == 'point')),
           'refit': xyz(next(r for r in panel if r['readings'] == 'All six' and r['limit'] == '35'))}


def unit(v):
    return v / np.linalg.norm(v)


# Join the measured side outlines to the picks along the windows and nose.
sky = {}
for k in ('N13', 'Z97'):
    uv = np.vstack((edges[k][:, :2], spec[k]['forward']))
    sky[k] = uv[np.argsort(uv[:, 0])]


def above(k, start, end):
    # The projected segment and each part of the outline are straight in the
    # image. Their smallest vertical separation occurs at a knot or an end.
    pts = project(k, np.array([start, end]))
    (u, v), (u1, v1) = pts[np.argsort(pts[:, 0])]
    x, y = sky[k].T
    if u < min(x) or u1 > max(x):
        return None
    knots = np.r_[u, x[(x > u) & (x < u1)], u1]
    return min(np.interp(knots, x, y) - np.interp(knots, [u, u1], [v, v1]))


def path(q, m, source):
    x, y, z0 = m['x']
    z = height(q, x, y)
    p = np.array([x, y, z])
    old, axis = np.array(m['n']), np.array(m['axis'])
    a, b, c, d, e = q
    normal = np.array([-b-2*c*(x-2.5), 2*d*y*(1+2*e*y*y), 1])
    n = unit(normal)
    v = np.cross(old, n)
    axis = axis*(old@n) + np.cross(v, axis) + v*(v@axis)/(1+old@n)
    delta = source - p
    dx, dy, dz = delta
    tangent_axis = unit(delta-n*(delta@n))
    miss = np.degrees(np.arccos(np.clip(abs(axis@tangent_axis), 0, 1)))
    elev = np.degrees(np.arcsin(unit(delta)@n))
    # t=0 at the mark. Stop at the forward boundary of the local approximation.
    # Construct the distance polynomial about the mark to avoid cancellation.
    stop = (1.8-x)/dx
    assert 0 < stop < 1 and max(abs(y), abs(y+stop*dy)) < 1.1
    G = np.polynomial.Polynomial([0., normal@delta, -c*dx**2+d*dy**2*(1+6*e*y*y),
                                  4*d*e*y*dy**3, d*e*dy**4])
    critical = [r.real for r in G.deriv().roots() if abs(r.imag) < 1e-10 and 0 < r.real < stop]
    t = min([0., stop] + critical, key=G)
    # Numerical cross-check against direct evaluations, including both endpoints.
    ts = np.linspace(0, stop, 501)
    gaps = z + dz*ts - height(q, x+dx*ts, y+dy*ts)
    assert max(abs(gaps - G(ts))) < 1e-10 and -1e-10 < gaps.min()-G(t) < 2e-6
    assert (elev < 0) == (G(t) < 0)
    cross = -y/dy
    return dict(aft=x, right=y, up=z, shift_mm=1000*(z-z0), miss_deg=miss,
                elevation_deg=elev, below_mm=-1000*G(t) if t else 0.,
                distance_to_min_m=t*np.linalg.norm(delta),
                centre_mm=1000*G(cross) if 0 < cross <= stop else None,
                forward_mm=1000*G(stop), stop=stop,
                **{k+'_sky_px': above(k, p+stop*delta, source) for k in sky})


def stats(records):
    def values(col):
        return [r[col] for r in records if r[col] is not None]
    return dict(blocked=sum(d > 0 for d in values('below_mm')), mean_miss=np.mean(values('miss_deg')),
                mean_elev=np.mean(values('elevation_deg')), min_elev=min(values('elevation_deg')),
                max_elev=max(values('elevation_deg')), deepest_mm=max(values('below_mm')),
                low_centre_mm=min(values('centre_mm'), default=None),
                high_centre_mm=max(values('centre_mm'), default=None))


profiles, paths, results, refits = [], [], [], []
for name, q in trials.items():
    ma = [np.mean(abs(outline(q, k)[0])) for k in views]
    profiles.append(dict(trial=name, **dict(zip('abcde', q)), **dict(zip(views, ma)),
                         rim_mae_mm=1000*np.mean(abs(rim_gap(q)))))
    for label, s in sources.items():
        lines = [dict(trial=name, model=label, mark=k, **path(q, m, s)) for k, m in marks.items()]
        paths.extend(lines)
        results.append(dict(trial=name, model=label, **stats(lines)))
for r in panel:
    refits.append(dict(readings=r['readings'], limit=r['limit'],
                       **stats([path(base, m, xyz(r)) for m in marks.values()])))
save('shapes', profiles)
save('paths', paths)
save('results', results)
save('panel', refits)

# HKG uses a different viewpoint. Reproject the apparent arc over the windows.
# Fit only the corners, never the arc. Treat its unknown sweep as a scenario.
hk = spec['HKG']
uv = np.array(hk['corners'], float)
object_points = np.vstack([windows, windows[4:]*[1,-1,1]])
arc = np.array(hk['seam'])
u = arc[:, 0]
s = (u - u.mean()) / np.ptp(u)


def mounted_seam():
    # Repeat the grey-skin transfer from the saved, accepted feature pairs.
    import assembly
    xy = np.array([[float(r[k]) for k in ('x', 'y', 'wide_x', 'wide_y')]
                   for r in rows('grey-skin/close-ups') if r['photo'] == 'N007'])
    close_to_wide = cv.findHomography(xy[:, :2], xy[:, 2:])[0]
    points = load('src/grey-skin')['centres']
    pairs = np.array([[p[0], p[4]] for p in points.values() if p[4] is not None])
    wide_to_roof = cv.findHomography(pairs[:, 0], pairs[:, 1])[0]
    original = np.array(load('src/neighbour-marks')['gouges']['N007']['seam'], float)
    ends = cv.perspectiveTransform(original.reshape(1, 2, 2), wide_to_roof @ close_to_wide)[0]
    controls = assembly.guidepoints()['Roof']
    i = next(i for i, pt in enumerate(controls) if np.allclose(pt, assembly.state['roof']['pit']['x']))
    controls[i] = assembly.triang({'H16': (np.array(points['H'][2])+[1100,300])/2.88,
                                   'D590': points['H'][4]})
    back = assembly.surface('Roof', assembly.getcloud(), {'Roof': controls})[0]
    return back(ends)


seam = mounted_seam()
save('mounted-seam', [dict(aft=x, right=y, up=z) for x, y, z in seam])
sweep, x0 = np.polyfit(seam[:, 1]**2, seam[:, 0], 1)


def orient(indices, f):
    K = np.eye(3)
    K[0, 0] = K[1, 1] = f
    K[:2, 2] = np.array(hk['size'])/2 - hk['box'][:2]
    a, b = object_points[indices], uv[indices]
    ok, rv, t = cv.solvePnP(a, b, K, None, flags=cv.SOLVEPNP_SQPNP)
    assert ok
    rv, t = cv.solvePnPRefineLM(a, b, K, None, rv, t)

    def proj(xyz):
        return cv.projectPoints(xyz, rv, t, K, None)[0][:, 0]
    return proj, np.linalg.norm(proj(object_points)-uv, axis=1)


def sag(y):
    # Drop from the middle to the mean of the two ends of the best quadratic.
    return .25*np.polyfit(s, y, 2)[0]


def curve(proj, q, bend):
    y = np.linspace(-1.2, 1.2, 401)
    x = x0 + bend*y*y
    U, V = proj(np.c_[x, y, height(q, x, y)]).T
    assert min(U) <= min(u) and max(U) >= max(u) and np.all(np.diff(U) < 0)
    return np.interp(u, U[::-1], V[::-1])


def remove_line(y):
    return y - np.polyval(np.polyfit(s, y, 1), s)


poses = []
arc_tests = []
all_corners = np.arange(len(uv))
for drop in range(-1, 5):
    ix = all_corners[all_corners//4 != drop]
    candidates = []
    for f in [1000, 1500, 3000, 6000, 12000, 24000]:
        proj, errors = orient(ix, f)
        rmse = np.sqrt(np.mean(errors[ix]**2))
        candidates.append((rmse, f, proj, errors))
        poses.append(dict(omit=drop, focal_px=f, rms_px=rmse,
                          held_mae_px=np.mean(errors[all_corners//4 == drop]) if drop != -1 else None))
    best = min(candidates, key=lambda row: row[0])
    if drop == -1:
        main_proj = best[2]
    for rmse, f, proj, errors in (candidates if drop == -1 else [best]):
        for trial in ['main', 'front corners', 'softer sides', 'steeper sides', 'outlines only', 'flat across']:
            q = trials[trial] if trial in trials else base*[1, 1, 1, 0, 0]
            for bend in (0., sweep):
                pred = curve(proj, q, bend)
                diff = pred-arc[:, 1]
                arc_tests.append(dict(omit=drop, focal_px=f, best=int(f == best[1]), trial=trial,
                                      sweep=bend, observed_sag_px=sag(arc[:, 1]), model_sag_px=sag(pred),
                                      vertical_bias_px=diff.mean(), shape_mae_px=np.mean(abs(remove_line(diff)))))
save('front-camera', poses)
save('seam', arc_tests)

# Perturb the original placement coherently. Withhold the affected camera's
# entire silhouette so that its old projection cannot bias the new roof.
placement = []
inv0 = np.linalg.inv(np.vstack([cockpit['matrix'], [0, 0, 0, 1]]))
for key, tr in cockpit['drop'].items():
    transform = np.array(tr['matrix']) @ inv0
    M, shift = transform[:, :3], transform[:, 3]
    moved = {k: dict(x=M@m['x']+shift, n=unit(M@m['n']), axis=unit(M@m['axis']))
             for k, m in marks.items()}
    W = windows @ M.T + shift
    omit = key.split('-')[0]
    q = fit(omit=omit, xyz=W)
    for label, src in sources.items():
        lines = [path(q, m, M@src+shift) for m in moved.values()]
        placement.append(dict(perturbation=key, model=label, max_window_m=tr['max_m'],
                              rim_mae_mm=1000*np.mean(abs(rim_gap(q, xyz=W))), **stats(lines)))
save('placement', placement)

# Review plates. Image coordinates are reported in the original crops.
gold, blue = (64, 183, 255), (255, 209, 62)
ink = (34, 28, 24)


def draw(frame, offset, size, uv, color, dots=False):
    pts = np.int32(np.round((np.array(uv) - offset + .5)*size - .5))
    for c, w in [(ink, 4), (color, 2)]:
        if dots:
            for p in pts:
                cv.circle(frame, p, w+1, c, -1, cv.LINE_AA)
        else:
            cv.polylines(frame, [pts], False, c, w, cv.LINE_AA)


def title(frame, text):
    frame = cv.copyMakeBorder(frame, 37, 0, 0, 0, cv.BORDER_CONSTANT, value=ink)
    cv.putText(frame, text, (14, 25), cv.FONT_HERSHEY_SIMPLEX, .6, (245, 245, 245), 1, cv.LINE_AA)
    return frame


tiles = []
for r in checks:
    k = r['view']
    data = [p for p in contours if p['view'] == k]
    x, y = {'N13':(63, 43), 'Z98':(130, 117), 'Z03':(5, 12), 'Z97':(70, 30)}[k]
    frame = cv.resize(images[k][y:y+168, x:x+288], None, fx=2, fy=2, interpolation=cv.INTER_CUBIC)
    for field, color in [('withheld_v', blue), ('v', gold)]:
        draw(frame, [x,y], 2, [[p['u'], p[field]] for p in data], color, field == 'v')
    tiles.append(title(frame, f"{k}    /    {r['held_px']:.1f} px"))
cv.imwrite(str(out/'outlines.png'), np.vstack([np.hstack(tiles[:2]), np.hstack(tiles[2:])]))

hkg_image = cv.imread(str(out/'HKG-nose.png'))
hkg_image = cv.resize(hkg_image[263:445,171:521], None, fx=3, fy=3, interpolation=cv.INTER_CUBIC)
hkg_image = cv.convertScaleAbs(hkg_image, alpha=1.28, beta=-68)
pred = curve(main_proj, base, 0)
tile = hkg_image.copy()
draw(tile, [171,263], 3, np.c_[u,pred], blue)
draw(tile, [171,263], 3, arc, gold, True)
draw(tile, [171,263], 3, uv, gold, True)
draw(tile, [171,263], 3, main_proj(object_points), blue, True)
cv.imwrite(str(out/'front.png'), title(tile, 'HKG    /    Unshifted prediction, constant seam station'))
# Separate obstruction check against the 12 other displayed parts. A ray test
# against a triangle also works for a segment when t is restricted to (0, 1).
def intersections(triangles, p, end):
    a, b, c = triangles.transpose(1, 0, 2)
    e1, e2, delta = b-a, c-a, end-p
    normal = np.cross(e1, e2)
    denom = normal @ delta
    good = abs(denom) > 1e-12
    den = np.where(good, denom, 1.)
    t = np.sum(normal*(a-p), axis=1) / den
    tmp = np.cross(delta, p-a)
    u = (tmp*e2).sum(axis=1) / den
    v = -(tmp*e1).sum(axis=1) / den
    return int(np.sum(good & (t > 0) & (t < 1) & (u >= 0) & (v >= 0) & (u+v <= 1)))


test = np.array([[[0.,0.,0.], [1.,0.,0.], [0.,1.,0.]]])
assert intersections(test, np.array([.2,.3,1]), np.array([.2,.3,-1])) == 1
assert intersections(test, np.array([.2,.3,1]), np.array([.2,.3,.1])) == 0
assert intersections(test, np.array([.8,.3,1]), np.array([.8,.3,-1])) == 0
mesh = load('evidence/assembly/mesh')
mesh['Nose-ring strip'] = load('evidence/ring-strip/mesh')
panel_pose = np.array(load('evidence/joint/model')['poses']['measured'])
collisions = []
for part, data in mesh.items():
    if part == 'Roof':
        continue
    verts = np.array(data['vertices'])[:, :3]
    if part == 'July panel':
        verts = verts @ panel_pose[:, :3].T + panel_pose[:, 3]
    tris = verts[np.array(data['faces'])]
    for line in paths:
        if line['trial'] == 'main':
            hits = intersections(tris, xyz(line), sources[line['model']])
            collisions.append(dict(part=part, model=line['model'], mark=line['mark'],
                                   triangles=len(tris), hits=hits))
save('other-parts', collisions)

print(f'{len(contours)} column readings, {len(placement)} placement tests, {len(paths)} roof paths')
for r in results[:2]:
    print(r['model'], r['blocked'], 'below roof, maximum', round(r['deepest_mm'], 2), 'mm')

# The most restrictive forward margin for each point in each photograph.
tiles = []
for k, (left, top) in [('N13', (25, 72)), ('Z97', (243, 86))]:
    view = cv.resize(images[k][top:top+160, left:left+228], None, fx=2.5, fy=2.5,
                     interpolation=cv.INTER_CUBIC)
    draw(view, [left,top], 2.5, sky[k], (221,229,234))
    for label, color in [('first',gold), ('refit',blue)]:
        line = min((r for r in paths if r['trial']=='main' and r['model']==label),
                   key=lambda r:r[k+'_sky_px'])
        p, end = xyz(line), sources[label]
        segment = project(k, np.array([p+line['stop']*(end-p), end]))
        draw(view, [left,top], 2.5, segment, color)
        draw(view, [left,top], 2.5, segment, color, True)
    tiles.append(title(view, k + '    /    Forward segments'))
cv.imwrite(str(out/'forward.png'), np.hstack(tiles))
