"""Red paint beside the nose ring. Run from the project root with the bundled
crops or pass the directory of N087.jpg, N088.jpg and X16.jpg to refresh them.
"""
import csv
import hashlib
import json
import sys
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.optimize import brentq, least_squares
from scipy.spatial import Delaunay
from scipy.spatial.transform import Rotation
import assembly as A
from assembly import norm, unit, xform

cv.setNumThreads(1)
out = Path('evidence/red-strip')
out.mkdir(exist_ok=True)
spec = A.read('src/red-strip')
boxes = spec['boxes']
pairs = np.array(spec['pairs'], float)
ids = [f'R{i+1:02d}' for i in range(len(pairs))]
regions = {k: np.array(v)-1 for k, v in spec['regions'].items()}
target = ids.index('R03')


def rows(name):
    with open('evidence/' + name + '.csv') as f:
        return list(csv.DictReader(f))


def save(name, data):
    with (out / (name+'.csv')).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator='\n')
        w.writeheader()
        for row in data:
            w.writerow({k: round(float(v), 7) if isinstance(v, (float, np.floating)) else v
                        for k, v in row.items()})


def refresh(folder):
    hashes = {r['id']: r['sha256'] for r in rows('census/sources')}
    hashes['X16'] = next(r['source_sha256'] for r in rows('cockpit-state/sources') if r['id']=='H16')
    for k, (x, y, right, bottom) in boxes.items():
        src = folder/(k+'.jpg')
        assert hashlib.sha256(src.read_bytes()).hexdigest() == hashes[k]
        assert cv.imwrite(str(out/(k+'.png')), cv.imread(str(src))[y:bottom, x:right])

    def features(photo, scale):
        gray = cv.imread(str(folder/(photo+'.jpg')), 0)
        gray = cv.resize(gray, None, fx=scale, fy=scale, interpolation=cv.INTER_AREA)
        pts, desc = cv.SIFT_create(nfeatures=5500, contrastThreshold=.024).detectAndCompute(gray, None)
        return (np.array([p.pt for p in pts])+.5)/scale-.5, desc

    # Keep this small enough to run on a 2 GB host.
    ties = []
    for scale in (.32, .48):
        a, x = features('N087', scale)
        b, y = features('N088', scale)
        for i, j in cv.BFMatcher().knnMatch(x, y, k=2):
            if i.distance < .82*j.distance:
                ties.append([*a[i.queryIdx], *b[i.trainIdx], i.distance/j.distance])
    np.savetxt(out/'features.csv', ties, delimiter=',', header='x87,y87,x88,y88,ratio', comments='')


if len(sys.argv) > 1:
    refresh(Path(sys.argv[1]))
photo = {k: cv.imread(str(out/(k+'.png'))) for k in boxes}
photo.update({k:cv.imread('evidence/aircraft/'+k+'.jpg') for k in ['H03','H12']})


def camera(f, x, y):
    return np.array([[f, 0., x], [0., f, y], [0., 0., 1.]])


def project(m, p):
    q = xform(m, p)
    return q[..., :2]/q[..., 2:]


# The wide side view is constrained by the corrected panel and independent
# details on the display. Exclude both nose-ring ties, including the paint line.
inv = np.linalg.inv(A.h(A.air))


def hangar(k, scale=1.):
    m = A.cam[k]
    assert m['k'] == 0
    return camera(m['focal']*scale, *(m['pp']*scale)) @ m['M'] @ inv


def side_camera():
    skip = {'aft upstand tip', 'upper yellow fastener', 'middle yellow fastener',
            'lower yellow fastener', 'blue spur bottom of bend'}
    ties = [r for r in rows('left-controls/controls') if r['feature'] not in skip and r['group'] != 'nose']
    obs = {k: np.array([[float(r[k.lower()+s]) for s in ('_x','_y')] for r in ties])
           for k in ('H03','H16','H12')}
    initial = np.array([xform(A.air, A.triang({'H16':i, 'H12':j})) for i,j in zip(obs['H16'], obs['H12'])])
    panel = [r for r in A.state['panel'].values() if r['keep'] and 'H03' in r['obs']]
    xyz = xform(np.array(A.read('evidence/panel-place/pose')['measured']), np.array([p['x'] for p in panel]))
    uv = np.array([p['obs']['H03'] for p in panel])
    m = np.array(A.read('evidence/left-controls/diagnostic-camera')['H03_projection']) @ inv
    ext = np.linalg.inv(camera(3000, 600, 389.5)) @ m
    ext /= norm(ext[0, :3])
    def matrix(z):
        return camera(np.exp(z[6]),600,389.5) @ np.c_[Rotation.from_rotvec(z[:3]).as_matrix(), z[3:6]]
    def residual(z):
        y = z[7:].reshape(-1,3)
        return np.vstack([project(matrix(z), xyz)-uv, project(matrix(z), y)-obs['H03'],
                          project(hangar('H16'), y)-obs['H16'], project(hangar('H12'), y)-obs['H12']]).ravel()
    start = np.r_[Rotation.from_matrix(ext[:, :3]).as_rotvec(), ext[:, 3], np.log(3000), initial.ravel()]
    fit = least_squares(residual, start, loss='soft_l1', f_scale=2, x_scale='jac', max_nfev=400)
    assert fit.success
    return matrix(fit.x)


cams = {'H03':side_camera(), 'X16':hangar('H16',2.88), 'H12':hangar('H12')}
other_side = np.array(A.read('evidence/left-controls/diagnostic-camera')['H03_projection']) @ inv
# Match the field backgrounds first. Exclude the entire red crop in N087.
features = np.loadtxt(out/'features.csv', delimiter=',', skiprows=1)
x0, y0, right, bottom = boxes['N087']
outside = (features[:,0]<x0)|(features[:,0]>right)|(features[:,1]<y0)|(features[:,1]>bottom)
a, b = features[outside,:2].copy(), features[outside,2:4].copy()
K = camera(spec['focal'],2304,1296)
E, mask = cv.findEssentialMat(a,b,K,method=cv.USAC_MAGSAC,prob=.999,threshold=3.,maxIters=10000)
count, rotation, translation, mask = cv.recoverPose(E,a,b,K,mask=mask)
initial_pose = np.r_[cv.Rodrigues(rotation)[0].ravel(),translation.ravel()]
scene = np.c_[a,b][mask.ravel()>0]
assert count >= 15
np.savetxt(out/'background.csv', scene, delimiter=',', header='x87,y87,x88,y88', comments='', fmt='%.6f')


def stereo(focal, background_only=False, omit=()):
    # Robustly refine relative orientation using corresponding centres, never
    # the measured axes. R03 is held out, as are the two suspect pairings.
    K = camera(focal,2304,1296)
    data = pairs + [x0,y0,0,0]
    skip = [target, *[ids.index(k) for k in spec['controls']], *omit]
    p = scene if background_only else np.vstack([scene,np.delete(data,skip,axis=0)])
    r, s = [np.c_[q, np.ones(len(q))] @ np.linalg.inv(K).T for q in (p[:,:2],p[:,2:])]
    def pose(z):
        return cv.Rodrigues(z[:3])[0], unit(z[3:])
    def loss(z):
        rot, t = pose(z)
        plane = np.cross(r @ rot.T, t)
        return focal*np.sum(plane*s,axis=1)/norm(plane[:,:2])
    fit = least_squares(loss, initial_pose, loss='soft_l1', f_scale=2.)
    assert fit.success
    rot, t = pose(fit.x)
    first = camera(focal,2304-x0,1296-y0) @ np.eye(3,4)
    second = K @ np.c_[rot,t]
    q = cv.triangulatePoints(first, second, pairs[:,:2].T.copy(),pairs[:,2:].T.copy())
    q = (q[:3]/q[3:]).T
    assert min(q[:,2])>0 and min(xform(np.c_[rot,t],q)[:,2])>0
    return q, first, second


# Estimate one rigid similarity from the two field views to the hangar.
# Fit broad red controls in H03 and the narrower end in X16. H12 stays out.
def place(q, omit=None, side=None, seed=None):
    cameras = dict(cams)
    if side is not None:
        cameras['H03'] = side
    ref = q.mean(0)
    groups = []
    for k in ['H03','X16']:
        labels = [v for v in spec[k] if v != omit]
        groups.append((cameras[k], [ids.index(v) for v in labels],
                       np.array([spec[k][v] for v in labels]), 3 if k=='H03' else 1))

    def matrix(z):
        rot = Rotation.from_rotvec(z[:3]).as_matrix()*np.exp(z[6])
        return np.c_[rot,z[3:6]-rot@ref]
    def residual(z):
        xyz = xform(matrix(z),q)
        return np.concatenate([((project(m, xyz[ii])-obs)*w).ravel() for m,ii,obs,w in groups])
    starts = [np.r_[Rotation.random(random_state=i).as_rotvec(),.98,-.86,.03,np.log(.6)] for i in range(9)]
    if seed is not None:
        starts = [seed]
    fits = [least_squares(residual,z,loss='soft_l1',f_scale=3,max_nfev=300) for z in starts]
    best = min(fits,key=lambda fit:fit.cost)
    assert best.success
    return matrix(best.x),best.x


field = stereo(spec['focal'])
W, start = place(field[0])
world = xform(W,field[0])
# Preserve the triangulated field centres and crop projection for the
# separate unfolding study. The transfer table uses local plane estimates.
field_data = dict(centres=world.tolist(),
                  camera87=(field[1] @ np.linalg.inv(A.h(W))).tolist())
(out/'field.json').write_text(json.dumps(field_data,allow_nan=False,separators=(',',':'))+'\n')
# Carry the camera estimates into the strip tilt study. Keep the original
# field record unchanged for the unfolding and upper corner studies.
def transfer_frame(q, placement):
    return dict(centres=xform(placement, q[0]),
                N087=q[1] @ np.linalg.inv(A.h(placement)),
                N088=q[2] @ np.linalg.inv(A.h(placement)))


projections = dict(mounted={**cams, 'D609':hangar('D609'), 'D616':hangar('D616')},
                   main=transfer_frame(field, W), omitted={}, calibration={})
registration = []
omissions = {}
for k, m in cams.items():
    for label, obs in spec[k].items():
        j = ids.index(label)
        if label not in omissions:
            omissions[label] = place(field[0],label,seed=start)[0]
        pred = project(m,world[j])
        held = project(m,xform(omissions[label],field[0][j]))
        registration.append(dict(photo=k,mark=label,used=int(k!='H12'),x=obs[0],y=obs[1],
                            fit_px=norm(pred-obs),omitted_x=held[0],omitted_y=held[1],omitted_px=norm(held-obs)))
save('registration',registration)
print('Background pairs',count,'R03 position',world[target].round(3))

# Local geometry and transfers. The hypothesis points do not enter these fits.
def patch(field, W, indices):
    q, left, right = field
    cloud = q[indices]
    centre = cloud.mean(0)
    n = np.linalg.svd(cloud-centre)[2][-1]
    n *= -np.sign(n@centre)
    def lift(uv):
        d = np.c_[uv, np.ones(len(uv))] @ np.linalg.inv(left[:,:3]).T
        return xform(W, d*((centre@n)/(d@n))[:,None])
    return unit(W[:,:3]@n), lift, right @ np.linalg.inv(A.h(W))


def zone(i):
    return list(regions)[np.searchsorted(spec['zoneEnds'],i,side='right')]


def evaluate_geometry(field, W, i, local=None):
    name = zone(i)
    indices = regions[name] if local is None else np.array(local)
    n, lift, right = patch(field,W,indices[indices!=i])
    p, a, b = lift(pairs[i,:2]+np.array([[0,0],[1,0],[0,1]]))
    D = np.c_[a-p,b-p]
    uv = project(right,np.array([p,a,b]))
    D2 = D @ np.linalg.inv((uv[1:]-uv[0]).T)
    return p, n, D, D2, uv[0]


geo = [evaluate_geometry(field,W,i) for i in range(len(ids))]
transfers = []
for i, (x, n, D, D2, pixel) in enumerate(geo):
    u, v = pairs[i,:2], pairs[i,2:]
    controls = regions[zone(i)]
    hull = cv.convexHull(np.float32(pairs[controls[controls!=i],:2]))
    distance = norm(pairs[:,2:]-pixel)
    transfers.append(dict(mark=ids[i],region=zone(i),x87=u[0],y87=u[1],x88=v[0],y88=v[1],
                          predicted_x88=pixel[0],predicted_y88=pixel[1],
                          miss_px=distance[i],next_px=np.delete(distance,i).min(),
                          inside_hull=int(cv.pointPolygonTest(hull,tuple(u),False)>=0),
                          fit_camera=int(i!=target and ids[i] not in spec['controls']),
                          aft=x[0],right=x[1],up=x[2]))
save('transfer',transfers)


# Start with the grey-strip rule. On red paint we can also track loss of
# redness without assuming the centre of a mark must be darker than the paint.
def contrast(im, band):
    if band == 'grey':
        g = cv.cvtColor(im,cv.COLOR_BGR2GRAY)
    elif band == 'red':
        g = im[:,:,2]
    else:
        g = np.clip(im[:,:,2].astype(float)-im[:,:,:2].mean(2),0,255).astype(np.uint8)
    bg = cv.medianBlur(g,41).astype(np.float32)
    return (bg-cv.GaussianBlur(g.astype(np.float32),(0,0),1.))/np.maximum(1.,bg)


def component(pt, diff, cut):
    x,y = map(int,pt)
    offset = [max(0,x-44), max(0,y-44)]
    mask = (diff[offset[1]:y+44,offset[0]:x+44]>cut).astype(np.uint8)
    num, labels, stats, _ = cv.connectedComponentsWithStats(mask,connectivity=8)
    hits = []
    for i in range(1,num):
        l,t,w,h,area = stats[i]
        if area<22 or area>4000 or l*t==0 or l+w>=mask.shape[1] or t+h>=mask.shape[0]:
            continue
        xy = np.argwhere(labels==i)[:,::-1]+offset
        cov = np.cov(xy.T)+np.eye(2)/12
        if area/(4*np.pi*np.sqrt(np.linalg.det(cov)))<.62:
            continue
        distance = norm(xy.mean(0)-pt)
        if distance<=10:
            hits.append((distance,xy))
    return min(hits,key=lambda hit:hit[0])[1] if hits else None


def component_axes(blob, J):
    if blob is None:
        return None
    cov = J @ (np.cov(blob.T)+np.eye(2)/12) @ J.T
    ev, axes = np.linalg.eigh(cov)
    return np.sqrt(ev[-1]/ev[-2]), axes[:,-1], len(blob)*norm(np.cross(*J.T))


def angle(a, b):
    return np.degrees(np.arccos(np.clip(abs(a@b),0.,1.)))


def coords(r):
    return np.array([float(r[k]) for k in ('aft','right','up')])


points = {'first':coords(next(r for r in rows('small-marks/models') if r['data']=='direction' and r['model']=='point')),
          'refit':coords(next(r for r in rows('steep-view/refits') if r['readings']=='All six' and r['limit']=='35'))}
parallel = np.array([np.cos(3.04)*np.cos(.37),np.sin(3.04)*np.cos(.37),np.sin(.37)])


def directions(x,n):
    v = {name:unit(point-x) for name,point in points.items()}
    v['parallel'] = parallel
    return {name:(unit(d-n*(n@d)), np.degrees(np.arcsin(n@d))) for name,d in v.items()}


def reading(blobs,geometry):
    x,n,J,L,_ = geometry
    a,b = (component_axes(blob,d) for blob,d in zip(blobs,[J,L]))
    result = dict(pixels87=0 if blobs[0] is None else len(blobs[0]),pixels88=0 if blobs[1] is None else len(blobs[1]),
                  ratio87=a[0] if a else None,ratio88=b[0] if b else None,area_ratio=None,axis_gap=None,
                  long_both=0,repeat=0,first=None,refit=None,parallel=None)
    if not a or not b:
        return result,None
    gap = angle(a[1],b[1])
    area = max(a[2],b[2])/min(a[2],b[2])
    long = min(a[0],b[0])>2.2
    result.update(axis_gap=gap,area_ratio=area,long_both=int(long),repeat=int(long and gap<=15 and area<=2))
    axis = unit(a[1]+np.sign(a[1]@b[1])*b[1])
    for key,(d,el) in directions(x,n).items():
        result[key] = angle(axis,d)
    return result,(axis,a[1],b[1])


samples, masks = [], {}
for band, thresholds in [('grey',[.13]),('red',[.13]),('colour',[.25,.30,.35,.40,.45])]:
    diffs = [contrast(photo[k],band) for k in ('N087','N088')]
    for cut in thresholds:
        records = []
        for i, name in enumerate(ids):
            blobs = [component(pt,diff,cut) for pt,diff in zip(pairs[i].reshape(2,2),diffs)]
            masks[band,cut,i] = blobs
            r, axes = reading(blobs,geo[i])
            records.append(dict(method=band,threshold=cut,mark=name,**r))
        samples.extend(records)
        print(band,cut,'matched',sum(r['axis_gap'] is not None for r in records),
              'long',[r['mark'] for r in records if r['long_both']],
              'repeat',[r['mark'] for r in records if r['repeat']])
save('marks',samples)

# Compare both points and the parallel control in the same local plane.
# Each local fit deliberately excludes the mark being measured.
trials = []
def compare(trial, geom, band='colour', cut=.35):
    x,n,J,L,px = geom
    r,axes = reading(masks[band,cut,target],geom)
    assert axes is not None
    for name,(d,elev) in directions(x,n).items():
        trials.append(dict(trial=trial,model=name,observed_gap=r['axis_gap'],
                           miss87=angle(axes[1],d),miss88=angle(axes[2],d),mean_axis_miss=angle(axes[0],d),
                           elevation=elev,transfer_px=norm(px-pairs[target,2:]),aft=x[0],right=x[1],up=x[2],
                           nx=n[0],ny=n[1],nz=n[2]))


baseline = geo[target]
compare('main',baseline)
for cut in [.25,.30,.40,.45]:
    compare('colour '+str(cut),baseline,cut=cut)
compare('red channel',baseline,'red',.13)
for label, m in omissions.items():
    projections['omitted'][label] = A.h(m) @ np.linalg.inv(A.h(W))
    compare('omit '+label,evaluate_geometry(field,m,target))
for i in regions['fold']:
    q = stereo(spec['focal'],omit=[i])
    m = place(q[0],seed=start)[0]
    projections['calibration'][ids[i]] = transfer_frame(q, m)
    compare('without neighbour '+ids[i],evaluate_geometry(q,m,target,regions['fold'][regions['fold']!=i]))
for group in np.array_split(regions['fold'], 3):
    q = stereo(spec['focal'],omit=group)
    m = place(q[0],seed=start)[0]
    projections['calibration'][' '.join(ids[i] for i in group)] = transfer_frame(q,m)
for f in [3200,3400,3600,3800,None]:
    q = stereo(f or spec['focal'],background_only=f is None)
    m = place(q[0],seed=start)[0]
    projections['calibration'][str(f or 'background')] = transfer_frame(q, m)
    compare('focal '+str(f) if f else 'background only', evaluate_geometry(q,m,target))
(out/'strip-cameras.json').write_text(json.dumps(projections, default=lambda a:a.tolist(),
                                                  separators=(',', ':'), allow_nan=False)+'\n')
compare('other side camera',evaluate_geometry(field,place(field[0],side=other_side,seed=start)[0],target))
compare('six neighbours',evaluate_geometry(field,W,target,[1,3,4,5,6,7]))
compare('wide fold',evaluate_geometry(field,W,target,np.arange(1,17)))
for dx in [-.15,.15]:
    x,n,J,L,uv = baseline
    compare('aft shift '+str(dx),(x+[dx,0,0],n,J,L,uv))
# R01 initially mixed up two neighbouring specks. Retain the failed pair and
# test the alternative separately. This encloses the target in the controls.
alternative = pairs.copy()
alternative[0,2:] = [36,282]
first, second = field[1:]
fixed = cv.triangulatePoints(first,second,alternative[:,:2].copy().T,alternative[:,2:].copy().T)
corrected = ((fixed[:3]/fixed[3:]).T,first,second)
compare('alternative R01', evaluate_geometry(corrected,W,target,np.r_[0,regions['fold']]))

# What does the earlier "red to blue at rim" landmark actually follow?
# Detect the colour change over several vertical samples at each column.
boundary = []
old = next(r for r in rows('left-controls/controls') if r['feature']=='red to blue at rim')
for k,(x,y) in {'X16':(3430,2005),'H03':(169,507),'H12':(862,424)}.items():
    im = photo[k]
    ox,oy = boxes.get(k,[0,0])[:2]
    src = 'h16' if k=='X16' else k.lower()
    earlier = np.array([float(old[src+'_x']),float(old[src+'_y'])])*(2.88 if k=='X16' else 1.)
    chroma = im[:,:,2].astype(float)-im[:,:,0]
    pred = project(cams[k],xform(omissions['R37'],field[0][36]))
    for limit in [12,24,36]:
        width = 45 if k=='X16' else 14
        band = chroma[y-6-oy:y+7-oy, x-width-ox:x+width+1-ox]
        ok = (band[:5].mean(0)>limit)&(band[-5:].mean(0)<-limit)
        runs = np.split(np.flatnonzero(ok),np.where(np.diff(np.flatnonzero(ok))>1)[0]+1)
        keep = max(runs,key=len)
        if not len(keep):
            continue
        lo, hi = keep[[0,-1]]+x-width
        boundary.append(dict(view=k,threshold=limit,start_x=lo,end_x=hi,old_x=earlier[0],old_y=earlier[1],
                             predicted_x=pred[0],predicted_y=pred[1],error_to_start=abs(lo-pred[0])))
save('boundary',boundary)

# Test orientation separately. Turn both camera mappings along the shortest
# rotation between normals, without moving the centre or changing either point.
x,n,J,L,uv = baseline
grey_mesh = np.array(A.read('evidence/ring-strip/mesh')['vertices'])[:,:3]
ng = np.linalg.svd(grey_mesh-grey_mesh.mean(0))[2][-1]
ng *= -np.sign(ng[1])
def rotate_patch(geom, other):
    pos, normal, j1, j2, pixel = geom
    turn = Rotation.from_rotvec(unit(np.cross(normal,other))*np.arccos(normal@other)).as_matrix()
    assert norm(turn@normal-other)<1e-6
    return (pos,other,turn@j1,turn@j2,pixel),turn

adjacent = patch(field,W,regions['ring'])[0]
ring_geom,turn = rotate_patch(baseline,adjacent)
compare('normal ring',ring_geom)
compare('normal end',rotate_patch(baseline,patch(field,W,regions['end'])[0])[0])
compare('normal grey',rotate_patch(baseline,ng)[0])
# Test whether the order at the ring is sensitive to one of the seven
# controls or to the chosen colour threshold. Neither point moves.
for cut in [.25,.30,.40,.45]:
    compare('ring colour '+str(cut),ring_geom,cut=cut)
compare('ring red channel',ring_geom,'red',.13)
for i in regions['ring']:
    q = stereo(spec['focal'],omit=[i])
    m = place(q[0],omit=ids[i],seed=start)[0]
    nearby = patch(q,m,regions['ring'][regions['ring']!=i])[0]
    geom = evaluate_geometry(q,m,target)
    compare('field omit neighbour '+ids[i],geom)
    compare('ring omit neighbour '+ids[i],rotate_patch(geom,nearby)[0])
save('trials',trials)

# Export the same local surface with two independent sets of photograph pixels.
r,axes = reading(masks['colour',.35,target],baseline)
model = dict(x=x, n=n, axis=axes[0], **{k:v[0] for k,v in directions(x,n).items()}, views={})
# Only the outline changes with the colour threshold. Use one surface,
# centre and set of point predictions throughout.
outlines = {}
for percent in range(25,46,5):
    cut = percent/100
    blobs = masks['colour',cut,target]
    measurement,ax = reading(blobs,baseline)
    assert measurement['repeat']
    outlines[percent] = {}
    for j,(k,D) in enumerate([('N087',J),('N088',L)]):
        centre = x+D@(blobs[j].mean(0)-(pairs[target,:2] if j==0 else uv))
        length = np.ptp((blobs[j]@D.T)@ax[j+1])
        outlines[percent][k] = dict(x=centre,axis=ax[j+1],length=length)
model['outlines'] = outlines
n, lift, right = patch(field,W,regions['fold'])
# Restrict both images to the same footprint. At the fold the left edge
# of N088 crosses the box in N087, so intersect it with each grid row.
u0,v0 = pairs[target,:2]
def visible_row(v):
    def margin(u):
        return project(right,lift(np.array([[u,v]])))[0,0] - 1
    lo,hi = u0-80,u0+80
    if margin(lo)<0:
        lo = brentq(margin,lo,hi)
    return np.c_[np.linspace(lo,hi,11),np.full(11,v)]
uv87 = np.vstack([visible_row(v) for v in np.linspace(v0-72,v0+72,11)])
xyz = lift(uv87)
faces = [v for j in range(10) for i in range(10) for a in [j*11+i]
         for v in [[a,a+1,a+11],[a+11,a+1,a+12]]]
for k,tex in [('N087',uv87),('N088',project(right,xyz))]:
    im = photo[k]
    assert np.all(tex>=0) and np.all(tex<im.shape[1::-1])
    a,b = np.maximum(0,np.floor(tex.min(0)-3).astype(int))
    u,v = np.ceil(tex.max(0)+3).astype(int)
    crop = im[b:v,a:u]
    cv.imwrite(str(out/(k+'-detail.png')),crop)
    model['views'][k] = dict(view=k+'-detail',
        vertices=np.c_[xyz,tex], faces=faces, crop=[int(a),int(b),crop.shape[1],crop.shape[0]])

# Sparse field geometry for orientation in the cockpit view only. Never
# bridge the torn gap between the two groups or infer an outer edge.
keep = [i for i,k in enumerate(ids) if k not in spec['controls']]
loc = world.copy()
loc[target] = x
tex = pairs[keep,:2]
triangles = []
for block in [np.flatnonzero(np.array(keep)<29),np.flatnonzero(np.array(keep)>=29)]:
    for face in block[Delaunay(tex[block]).simplices]:
        p = tex[face]
        if np.max(np.linalg.norm(p-np.roll(p,1,axis=0),axis=1)) <= 215:
            triangles.append(face)
a,b = tex.min(0).astype(int)-3
u,v = tex.max(0).astype(int)+4
overview = photo['N087'][b:v,a:u]
cv.imwrite(str(out/'N087-overview.webp'),overview,[cv.IMWRITE_WEBP_QUALITY,88])
model['overview'] = dict(view='N087-overview',vertices=np.c_[loc[keep],tex],
                         faces=triangles,crop=[int(a),int(b),int(u-a),int(v-b)])

# A sensitivity test only. Rotate about the centre of R03 to face the same
# way as the piece by the ring. Never move the points to improve either fit.
model['ring'] = dict(turn=turn, n=adjacent, axis=turn@axes[0],
                     **{k:v[0] for k,v in directions(x,adjacent).items()})
(out/'model.json').write_text(json.dumps(model,default=lambda obj:obj.tolist(),allow_nan=False,separators=(',',':'))+'\n')

# Review plates. Source pixels stay unaltered in the archived crops.
ink,gold,blue = (33,28,23),(66,181,255),(255,215,103)
def panel(k,centre,span,width,title,marks):
    im = photo[k]
    x,y = np.rint(np.array(centre)-np.array(span)/2).astype(int)
    crop = im[y:y+span[1],x:x+span[0]]
    h = int(round(width*span[1]/span[0]))
    assert crop.shape[:2]==tuple(span[::-1])
    tile = cv.resize(crop,(width,h),interpolation=cv.INTER_AREA if width<span[0] else cv.INTER_CUBIC)
    def loc(uv):
        return tuple(np.int32(np.round((np.array(uv)-[x,y]+.5)*[width,h]/span-.5)))
    for pt,color,radius in marks:
        cv.circle(tile,loc(pt),radius,ink,4,cv.LINE_AA)
        cv.circle(tile,loc(pt),radius,color,2,cv.LINE_AA)
    tile = cv.copyMakeBorder(tile,36,0,0,0,cv.BORDER_CONSTANT,value=ink)
    cv.putText(tile,title,(12,24),cv.FONT_HERSHEY_SIMPLEX,.56,(245,245,245),1,cv.LINE_AA)
    return tile

tiles = []
for j,k in enumerate(['N087','N088']):
    q = pairs[target,2*j:2*j+2]
    matches = [(p[2*j:2*j+2],gold,7) for p in pairs[regions['fold']]]
    tiles.append(panel(k,[567,306] if not j else [120,360],[240,252],504,k+'    /    '+('R03' if not j else 'Predicted centre'),
                       matches+[(uv if j else q,blue,18)]))
cv.imwrite(str(out/'pair.png'),np.hstack(tiles))

def placement_plate():
    # Gold circles show the pair by the ring and the paint boundary. The
    # blue circle indicates the position of R03, too small to read in H03.
    marks = [20,21,36]
    a = panel('N087',[680,542],[1360,1084],650,'N087    /    Red paint',[(pairs[i,:2],gold,11) for i in marks]+[(pairs[target,:2],blue,14)])
    b = panel('H03',[186,466],[108,117],478,'H03    /    Position on the display',[(spec['H03'][ids[i]],gold,10) for i in marks]+[(project(cams['H03'],x),blue,14)])
    return np.hstack([a,b])
cv.imwrite(str(out/'place.jpg'),placement_plate(),[cv.IMWRITE_JPEG_QUALITY,94])

plates = []
for r in boundary:
    if r['threshold']!=24:
        continue
    k=r['view']
    centre,span={'X16':([215,325],[112,84]), 'H03':([167,507],[40,30]),'H12':([862,424],[40,30])}[k]
    o=boxes.get(k,[0,0])[:2]
    plates.append(panel(k,centre,span,370,k,[(np.array([r['old_x'],r['old_y']])-o,gold,10),
                                               (np.array([r['predicted_x'],r['predicted_y']])-o,blue,10)]))
cv.imwrite(str(out/'boundary.png'),np.hstack(plates))
