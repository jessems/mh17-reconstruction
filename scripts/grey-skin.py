"""Locate the November close-ups on the roof. Run from the project root:
python scripts/grey-skin.py FOLDER  (N007, N011, N012, N015, N060 original JPEGs)
"""
import csv
import hashlib
import itertools
import json
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
import assembly as a
from assembly import norm, unit, angle, xform

folder = Path(sys.argv[1])
out = Path('evidence/grey-skin')
out.mkdir(exist_ok=True)
picks = a.read('src/grey-skin')
gouges = a.read('src/neighbour-marks')['gouges']
tags = list(picks['centres'])
main = list('ABCHIJK')
names = [k for k in tags if k != 'C']
obs = {v: {k: np.array(p[i]) for k, p in picks['centres'].items() if p[i] is not None}
       for i, v in enumerate(picks['views'])}
cv.setNumThreads(1)
cv.setRNGSeed(40)


def table(name, rows):
    with (out / (name + '.csv')).open('w') as stream:
        w = csv.DictWriter(stream, rows[0].keys(), lineterminator='\n')
        w.writeheader()
        for row in rows:
            w.writerow({k: round(float(v), 5) if isinstance(v, (np.floating, float)) else v
                        for k, v in row.items()})


def read_csv(name):
    with Path('evidence', name + '.csv').open() as f:
        return list(csv.DictReader(f))


def apply(H, pts):
    p = np.array(pts, float)
    return cv.perspectiveTransform(p.reshape(1, -1, 2), H).reshape(p.shape)


def mapping(view, keys):
    return cv.findHomography(*[np.array([obs[v][k] for k in keys])
                               for v in ('N012', view)], 0)[0]


# Close-ups to the wide November photograph. Check for collapsed transforms,
# which can pass a simple inlier count on repeated rows of fasteners.
for k, (_, sha) in picks['originals'].items():
    assert hashlib.sha256((folder / (k + '.jpg')).read_bytes()).hexdigest() == sha, k
sift = cv.SIFT_create(nfeatures=4500, contrastThreshold=.02)


def features(k, scale):
    g = cv.imread(str(folder / (k + '.jpg')), cv.IMREAD_REDUCED_GRAYSCALE_2)
    top = 380 if k == 'N012' else 0
    if top:
        g = g[top:900]
    g = cv.resize(g, None, fx=scale, fy=scale, interpolation=cv.INTER_AREA)
    g = cv.createCLAHE(2, (16, 8)).apply(g)
    pts, desc = sift.detectAndCompute(g, None)
    return 2 * (np.array([p.pt for p in pts]) / scale + [0, top]), desc


def supported(points, cloud):
    hull = cv.convexHull(np.float32(cloud))
    return all(cv.pointPolygonTest(hull, tuple(p), False) >= 0 for p in points)


wide, descriptors = features('N012', 1)
ties, transferred, hulls = [], {}, {}
for photo, scale in [('N007', .55), ('N011', .30), ('N015', .58), ('N060', None)]:
    if scale:
        uv, desc = features(photo, scale)
        matches = cv.BFMatcher().knnMatch(desc, descriptors, k=2)
        pairs = [(i.queryIdx, i.trainIdx) for i, j in matches if i.distance < .78 * j.distance]
        x, y = uv[[i for i, j in pairs]], wide[[j for i, j in pairs]]
        H, mask = cv.findHomography(x, y, cv.RANSAC, 8)
        x, y = x[mask.ravel() > 0], y[mask.ravel() > 0]
    else:
        pairs = np.array(picks['N060_to_N012'], float)
        x, y = pairs[:, :2] * 4608 / 1300, pairs[:, 2:]
        H = cv.findHomography(x, y, 0)[0]
    assert len(x) >= 10 and min(np.ptp(y, axis=0)) > 130, photo
    corners = apply(H, [[0, 0], [4608, 0], [4608, 2592], [0, 2592]])
    assert cv.isContourConvex(np.float32(corners)) and cv.contourArea(np.float32(corners), oriented=True) > 0
    errs = []
    for i, (p, q) in enumerate(zip(x, y)):
        keep = np.arange(len(x)) != i
        h = cv.findHomography(x[keep], y[keep], 0)[0]
        err = norm(apply(h, p) - q)
        errs.append(err)
        ties.append(dict(photo=photo, x=p[0], y=p[1], wide_x=q[0], wide_y=q[1], omitted_px=err))
    print(photo, len(x), 'matches, omitted px median, p90', np.percentile(errs, [50, 90]).round(2))
    hulls[photo] = x
    transferred[photo] = {k: apply(H, np.reshape(seg, (2, 2))) for k, seg in gouges[photo].items()}
table('close-ups', ties)

# Independent photographs. Use just five positions to identify the patch.
# H and I are the two ends of the paint lines. No bearings enter a fit.
anchors = ['round', 'open', 'scuff', 'H', 'I']
checks = []
for v in ['D595', 'X16', 'L08', 'D590']:
    H = mapping(v, anchors)
    for k, point in obs[v].items():
        pred = apply(H, obs['N012'][k])
        leave = mapping(v, [t for t in obs[v] if t != k])
        checks.append(dict(view=v, detail=k, use='fit' if k in anchors else 'test',
                           x=point[0], y=point[1], five_x=pred[0], five_y=pred[1],
                           five_error_px=norm(pred-point), omitted_px=norm(apply(leave, obs['N012'][k])-point)))
    subset = [r for r in checks if r['view'] == v]
    print(v, 'median on remaining centres, all left out in turn',
          round(np.median([r['five_error_px'] for r in subset if r['use']=='test']), 2),
          round(np.median([r['omitted_px'] for r in subset]), 2))
table('identification', checks)
stereo = {k: a.triang({'H16': (obs['X16'][k]+[1100, 300])/2.88,
                       'D590': obs['D590'][k]}) for k in names}
old = a.state['roof']['pit']
pit = []
for label, p in [('Old pit', np.array(old['x'])), ('Paint line H', stereo['H'])]:
    px = a.project('H12', p)
    pit.append(dict(reading=label, X16_crop_x=a.project('H16', p)[0]*2.88-1100,
                    H12_x=px[0], H12_y=px[1], error_to_H_px=norm(px-picks['H12_H']),
                    **dict(zip(['aft', 'right', 'up'], xform(a.air, p)))))
print('H12 old/new error', [round(float(v['error_to_H_px']),2) for v in pit])
table('pit', pit)

# L08 does not enter the registration or the angle test. Orient it on
# previously surveyed landmarks, withholding all seven target gouges.
landmarks = a.read('evidence/assembly/features')
keys = [k for k, r in a.state['roof'].items() if r['keep'] and k != 'pit']
W = np.array([landmarks[k]['x'] for k in keys])
U = np.array([a.state['roof'][k]['obs']['L08'] for k in keys])
V = mapping('D590', names)
guides = a.guidepoints()
original = guides['Roof']
index = next(i for i, p in enumerate(original) if np.allclose(p, old['x']))
cloud = a.getcloud()


def roof(pts):
    return a.surface('Roof', cloud, {'Roof': pts})[0]


corrected = original[:index]+[stereo["H"]]+original[index+1:]
back = roof(corrected)
centres = np.array([transferred['N007'][k].mean(0) for k in main])
target = back(apply(V, centres))
observed = np.array([obs['L08'][k] for k in main])
trials = []
for ratio in [.75, 1, 1.5, 2, 3, 5, 8]:
    f = 1024 * ratio
    K = np.array([[f,0,512],[0,f,384],[0,0,1.]])
    ok, r, t = cv.solvePnP(W, U, K, None, flags=cv.SOLVEPNP_SQPNP)
    assert ok
    r, t = cv.solvePnPRefineLM(W, U, K, None, r, t)
    def project(q):
        return cv.projectPoints(q, r, t, K, None)[0][:,0]
    trials.append((np.sqrt(np.mean(norm(project(W)-U)**2)), ratio, project(target)))
held = []
for rms, ratio, p in sorted(trials):
    for k, u, y in zip(main, p, observed):
        held.append(dict(f_over_width=ratio, train_rms=rms, mark=k, predicted_x=u[0],
                         predicted_y=u[1], seen_x=y[0], seen_y=y[1], error_px=norm(u-y)))
table('lift', held)
rms, ratio, pred = min(trials, key=lambda q: q[0])
perms = np.array([norm(pred-obs2).mean() for obs2 in itertools.permutations(observed)])
print('L08 f/w', ratio, 'errors', norm(pred-observed).round(1), 'mean, median shuffled, as good',
      perms[0], np.median(perms), sum(perms <= perms[0]))

# Predictions frozen in the small-mark studies. The parallel parameters are
# those used in ring-strip-test.py (azimuth and elevation, radians).
def coords(row):
    return np.array([float(row[k]) for k in ('aft','right','up')])


first = coords(next(r for r in read_csv('small-marks/models')
                    if r['data']=='direction' and r['model']=='point'))
refits = read_csv('steep-view/refits')
refit = coords(next(r for r in refits if r['readings']=='All six' and r['limit']=='35'))
az, el = 3.04, .37
parallel = np.array([np.cos(el)*np.cos(az), np.cos(el)*np.sin(az), np.sin(el)])
models = {'first': first, 'refit': refit, 'parallel': parallel}


def surface_points(uv, surface=back, weights=None):
    q = uv.mean(0) + [[0,0],[1,0],[0,1]]
    x, i, j, b, c = surface(np.vstack([q, uv]), *([] if weights is None else [weights]))
    n = unit(np.cross(i-x, j-x))
    return x, n*np.sign(n[2]), unit(c-b), norm(c-b)


def measure(pos, params=models):
    x, n, axis, length = pos
    row, directions = {}, {}
    for name, value in params.items():
        d = value if name == 'parallel' else value-x
        directions[name] = unit(d-n*(d@n))
        row[name+'_miss'] = angle(axis, directions[name])
        row[name+'_elevation'] = np.degrees(np.arcsin(unit(d)@n))
    return row, dict(x=x, n=n, axis=axis, length=length, **directions)


def patch(H=V, surface=back, weights=None, photo='N007'):
    return {k: surface_points(apply(H, pts), surface, weights)
            for k, pts in transferred[photo].items() if k != 'seam'}


summary, detail = [], []
baseline = patch()
for photo in transferred:
    marks = patch(photo=photo)
    for k, pos in marks.items():
        row, info = measure(pos)
        pts = transferred[photo][k]
        detail.append(dict(photo=photo, mark=k,
                           inside_close_matches=supported(np.reshape(gouges[photo][k], (2, 2)).astype(float), hulls[photo]),
                           inside_roof_matches=supported(pts, list(obs['N012'][i] for i in names)),
                           **dict(zip(['x1','y1','x2','y2'],pts.ravel())),
                           **dict(zip(['aft','right','up'],info['x'])), **row))
    print(photo, 'misses', [round(float(d['first_miss']),1) for d in detail if d['photo']==photo])
table('gouges', detail)
display = {k: measure(p)[1] for k, p in baseline.items()}
(out/'model.json').write_text(json.dumps(display, default=lambda x:x.tolist(), indent=1)+'\n')


def compare(name, positions):
    rows = [measure(pos)[0] for pos in positions.values()]
    for model in models:
        err = [r[model+'_miss'] for r in rows]
        side = [r[model+'_elevation'] for r in rows]
        summary.append(dict(trial=name, model=model, count=len(err), mean_miss=np.mean(err),
                            median_miss=np.median(err), mean_elevation=np.mean(side),
                            min_elevation=min(side), max_elevation=max(side),
                            facing_away=sum(x<0 for x in side)))


compare('Roof', baseline)
for k, w in back.trials.items():
    compare(k, patch(weights=w))
for k, p in [('Remove pit', original[:index]+original[index+1:]),
             ('Old pit', original)]:
    compare(k, patch(surface=roof(p)))
for k in names:
    compare('Omit '+k, patch(mapping('D590', [i for i in names if i != k])))
compare('Five anchors', patch(mapping('D590', anchors)))
compare('No target centres', patch(mapping('D590', [i for i in names if i not in main])))
compare('N011 repeats', {k:p for k,p in patch(photo='N011').items() if k in main})
compare('N007 repeated subset', {k:p for k,p in baseline.items() if k in 'ABC'})

# Compare the fitted roof with a plane through just the local stereo picks.
# Also try a perspective camera without using any of the seven centres.
xyz = {k:xform(a.air,p) for k,p in stereo.items()}
local = np.array([xyz[k] for k in main if k in xyz])
for j in [None, *range(len(local))]:
    pts = local if j is None else np.delete(local,j,axis=0)
    o = pts.mean(0)
    normal = np.linalg.svd(pts-o)[2][-1]
    normal *= np.sign(normal[2])
    def flatten(uv):
        eye, rays = a.ray('D590', uv)
        eye, rays = xform(a.air,eye), rays@a.air[:,:3].T
        return eye + rays * (((o-eye)@normal)/(rays@normal))[:,None]
    compare('Local plane' if j is None else 'Local omit '+str(j), patch(surface=flatten))

for scale in [.85, 1, 1.15]:
    f = scale*4608*51/36  # N012 EXIF 35 mm equivalent. Approximate for this crop.
    K = np.array([[f,0,2304],[0,f,1296],[0,0,1.]])
    keys = [k for k in names if k not in main]
    points = np.array([xyz[k] for k in keys])
    pixels = np.array([obs['N012'][k] for k in keys])
    ok, r, t = cv.solvePnP(points, pixels, K, None, flags=cv.SOLVEPNP_SQPNP)
    assert ok
    r,t = cv.solvePnPRefineLM(points,pixels,K,None,r,t)
    R = cv.Rodrigues(r)[0]
    eye = -R.T@t.ravel()
    other = {}
    for k,(x,n,axis,length) in baseline.items():
        rays = np.c_[(transferred['N007'][k]-K[:2,2])/f, np.ones(2)]@R
        assert (eye-x)@n > 0 and max(rays@n)<0
        b,c = eye + rays*(((x-eye)@n)/(rays@n))[:,None]
        other[k] = (x,n,unit(c-b),norm(c-b))
    compare('Camera '+str(scale), other)

# Sensitivity to the nominal intact shell in src/airframe-model.mjs.
# Keep aft and starboard fixed, turn the axis by the shortest rotation
# between normals. This is a scenario, not a recovery of the original shape.
profile = np.array([[(x-356.8)*62.94/541.4, (1006.4-(u+v)/2)/8.6,
                     (v-u)/17.2, w*3.1/27.4]
                    for x,u,v,w in a.read('src/airframe')['profile']])


def top_height(x,y):
    c,h,w = [np.interp(x,profile[:,0],profile[:,i]) for i in (1,2,3)]
    return c+h*np.sqrt(1-(y/w)**2)


nominal, offsets = {}, []
for k,(p,n,axis,length) in baseline.items():
    x,y,z = p
    e = .12
    b = unit(np.array([top_height(x-e,y)-top_height(x+e,y),
                       top_height(x,y-e)-top_height(x,y+e),2*e]))
    c = np.cross(n,b)
    spun = axis*(n@b)+np.cross(c,axis)+c*(c@axis)/(1+n@b)
    nominal[k] = (np.array([x,y,top_height(x,y)]),b,spun,length)
    offsets.append(top_height(x,y)-z)
compare('Intact guide', nominal)
print('Nominal roof height minus mounted, m', np.round(offsets,3))

table('trials', summary)
for r in summary[:3]:
    print(r['model'], 'angle, elevation, away', round(float(r['mean_miss']), 2), round(float(r['mean_elevation']), 2), r['facing_away'])
table('panel-refits', [dict(readings=r['readings'],limit=r['limit'],
       mean_miss=np.mean([measure(p, {'fit':coords(r)})[0]['fit_miss'] for p in baseline.values()]),
       mean_elevation=np.mean([measure(p, {'fit':coords(r)})[0]['fit_elevation'] for p in baseline.values()]))
       for r in refits])

# Coordinates stay on the fitted roof. Replace the low-resolution texture in
# the detail view only. The crop is a field of view, not a fracture outline.
n12 = cv.imread(str(folder/'N012.jpg'))
x0, y0, width, height = 1550, 895, 1560, 625
patch_image = n12[y0:y0+height,x0:x0+width]
cv.imwrite(str(out/'patch.webp'), patch_image, [cv.IMWRITE_WEBP_QUALITY, 88])
nx, ny = 25, 13
px, py = np.meshgrid(np.linspace(x0,x0+width,nx), np.linspace(y0,y0+height,ny))
uv = np.c_[px.ravel(),py.ravel()]
vertices = np.c_[back(apply(V,uv)), uv]
faces = []
for i in range(ny-1):
    for j in range(nx-1):
        m = i*nx+j
        faces.extend([[m,m+1,m+nx],[m+1,m+nx+1,m+nx]])
(out/'mesh.json').write_text(json.dumps(dict(view='N012', crop=[x0,y0,width,height],
    vertices=vertices.round(6).tolist(),faces=faces),separators=(',',':'))+'\n')

# Annotated source crops. All circles denote readings, never hole outlines.
gold, blue, white, ink = (80,190,255), (250,212,85), (245,245,245), (32,27,23)
def label(im, words, p, color=white, size=.7):
    cv.putText(im, words, p, cv.FONT_HERSHEY_SIMPLEX, size, color, 2, cv.LINE_AA)


def frame(image, text, w, h, region):
    x,y,s,t = region
    im = np.full((h+54,w,3), ink, np.uint8)
    im[54:] = cv.resize(image[y:y+t,x:x+s],(w,h),interpolation=cv.INTER_CUBIC)
    label(im, text, (17,35))
    def locate(p):
        return tuple(np.rint((p-[x,y])*[w/s,h/t]+[0,54]).astype(int))
    return im, locate


def callout(im, pt, name, offset, color=gold, radius=12):
    x,y = pt
    q = (x+offset[0], y+offset[1])
    start = tuple(np.rint(pt+unit(np.array(offset))*radius).astype(int))
    for c,t in [(ink,4),(color,2)]:
        cv.circle(im, pt, radius, c, t, cv.LINE_AA)
        cv.line(im, start, q, c, t, cv.LINE_AA)
    cv.circle(im, q, 16, ink, -1, cv.LINE_AA)
    label(im, name,(q[0]-8,q[1]+7),color,.64)


top, loc = frame(n12, 'N012    /    In the field, 10 November 2014', 1280,360,(0,740,3328,936))
for k, name, shift in [('open','1',(-60,-58)),('H','2',(0,-63)),('I','3',(0,65)),('scuff','4',(-60,0)),('A','5',(46,-48))]:
    callout(top,loc(obs['N012'][k]),name,shift,blue if k=='A' else gold,23 if k=='open' else 14)
bottom = []
for v, path, title, box, offsets in [
    ('D595','D595.jpg','D595    /    Roof detail',(274,95,400,400),
     [(-70,0),(59,-45),(56,-45),(-48,45),(55,-35)]),
    ('X16','X16-roof.png','X16    /    Above the right windscreen',(556,72,544,544),
     [(-45,-56),(60,-30),(-27,66),(-49,-39),(62,40)])]:
    im,loc = frame(cv.imread('evidence/cockpit-state/'+path),title,636,636,box)
    for j,(k,offset) in enumerate(zip(['open','H','I','scuff','A'],offsets)):
        callout(im,loc(obs[v][k]),str(j+1),offset,blue if k=='A' else gold,23 if j==0 else 13)
    bottom.append(im)
match = np.vstack((top,np.hstack((bottom[0],np.full((690,8,3),ink,np.uint8),bottom[1]))))
cv.imwrite(str(out/'match.jpg'),match,[cv.IMWRITE_JPEG_QUALITY,93])
lift,loc = frame(cv.imread('evidence/cockpit-state/L08.jpg'),
                 'L08    /    Seven predictions (blue) and readings (gold)',1200,520,(215,0,360,156))
for u,y in zip(pred,observed):
    c = loc(u)
    cv.circle(lift, c, 10, ink, 5, cv.LINE_AA)
    cv.circle(lift, c, 10, blue, 3, cv.LINE_AA)
    cv.circle(lift,loc(y),6,ink,-1,cv.LINE_AA)
    cv.circle(lift,loc(y),4,gold,-1,cv.LINE_AA)
cv.imwrite(str(out/'lift.jpg'),lift)
photo,loc = frame(cv.imread(str(folder/'N007.jpg')),'N007    /    Seven readings used in the test',1260,756,(1040,190,3528,2117))
for k, offset in zip(main,[(0,-64),(75,24),(-64,-24),(-68,-45),(-65,-42),(52,47),(-120,-4)]):
    q = np.reshape(gouges['N007'][k],(2,2))
    for col,weight in [(ink,5),(gold,2)]:
        cv.line(photo,loc(q[0]),loc(q[1]),col,weight,cv.LINE_AA)
    pos = np.array(loc(q.mean(0))) + offset
    cv.circle(photo,tuple(pos),17,ink,-1,cv.LINE_AA)
    label(photo,k,(pos[0]-7,pos[1]+7),gold)
cv.imwrite(str(out/'seven.jpg'),photo)

# The earlier fastener correction used neither the hangar nor the 3D roof.
# Its reference is the seam, so compare angles relative to that same line.
seam_rows = []
for photo in ['N007','N011']:
    seam = transferred[photo]['seam']
    for r in read_csv('neighbour-marks/gouges'):
        if r['photo'] != photo or r['mark']=='seam':
            continue
        k = r['mark']
        p, n, axis, length = patch(photo=photo)[k]
        # Map the seam endpoints, then project their difference on the local tangent.
        b,c = back(apply(V, seam))
        seen = angle(axis, (c-b)-n*((c-b)@n))
        seam_rows.append(dict(photo=photo,mark=k,fasteners=float(r['to_seam']),
                              roof=seen,difference=abs(seen-float(r['to_seam'])),
                              earlier_low=float(r['low']),earlier_high=float(r['high'])))
table('seam',seam_rows)

panels = []
for v,path,region in [('X16','cockpit-state/X16-roof.png',(824,127,258,168)),
                      ('H12','aircraft/H12.jpg',(467,0,96,63))]:
    img,loc = frame(cv.imread('evidence/'+path),v+'    /    H and the old reading',574,375,region)
    now = obs[v]['H'] if v=='X16' else np.array(picks['H12_H'])
    then = np.array(old['obs'][v])-([1100,300] if v=='X16' else [0,0])
    callout(img, loc(now), 'H',(-44,60),gold,21)
    callout(img, loc(then), 'x',(40,61),blue,16)
    panels.append(img)
cv.imwrite(str(out/'pit.jpg'),np.hstack(panels))
