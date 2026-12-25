"""Test apparent relief at P10 without imposing any connection between marks."""
import argparse
import csv
import hashlib
import io
import json
import zipfile
from itertools import combinations, permutations, product
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image
from scipy.spatial import HalfspaceIntersection

import p11 as geom
from p11 import rear, normal, origin, unit, norm

out = Path('evidence/p10')
out.mkdir(exist_ok=True)
readings = json.loads(Path('src/p10-readings.json').read_text())
crops = readings['crops']
cameras = readings['views']
main = cameras[:3]
assert main == geom.names
labels = list(readings['marks'])
obs = {k: dict(zip(cameras, pts)) for k, pts in readings['marks'].items()}
pad_values = [1.5, 2.5, 3, 4, 6, 8, 10]
centre = rear.openings()[0]
zero = centre - normal*((centre-origin)@normal)
basis = np.column_stack([geom.axes[:, :2], normal])


def save(file, header, rows):
    with (out / file).open('w', newline='') as f:
        writer = csv.writer(f, lineterminator='\n')
        writer.writerow(header.split())
        for row in rows:
            writer.writerow([round(float(v), 7) if isinstance(v, (float, np.floating)) else v for v in row])


def verify(archive):
    rows = []
    for name, box in crops.items():
        meta = rear.front[name]
        file = out / (name+'.png')
        if archive:
            with zipfile.ZipFile(archive) as z:
                raw = z.read(meta['source'])
            assert hashlib.sha256(raw).hexdigest() == meta['sourceHash']
            im = Image.open(io.BytesIO(raw))
            assert im.size == (4608,2592) and im.getexif().get(274,1) == 1
            im.crop(box).save(file)
        with Image.open(file) as im:
            assert im.size == (box[2]-box[0], box[3]-box[1])
            if name in main:
                a, b = geom.boxes[name][:2]
                with Image.open(geom.source(name)) as prior:
                    assert np.array_equal(im, prior.crop(tuple(np.array(box)-[a,b,a,b])))
        rows.append([name, *box, hashlib.sha256(file.read_bytes()).hexdigest(), meta['source'],
                     meta['sourceHash'], meta['url']])
    if not archive:
        saved = list(csv.DictReader((out/'sources.csv').read_text().splitlines()))
        assert {r['view']: r['sha256'] for r in saved} == {r[0]:r[5] for r in rows}
    save('sources.csv','view x0 y0 x1 y1 sha256 file original_sha256 url',rows)


def local(x):
    return (x-zero)@basis/unit


def project(n,x):
    return rear.project(rear.views[n], x, rear.focal)*rear.scale - .5 - crops[n][:2]


def base(n,xy):
    # Use the common full-image frame via the P11 functions' crop origins.
    return np.asarray(xy) + crops[n][:2] - np.array(geom.boxes[n][:2])


def fit(points):
    x,err = geom.point({n:base(n,p) for n,p in points.items()})
    return x, err*rear.scale


def constraints(points,w):
    return geom.constraints({n:[base(n,p)] for n,p in points.items()}, w)


def depths(h, plane=origin, axis=normal):
    low = geom.furthest(h,axis,plane)
    return None if low is None else [-low,geom.furthest(h,-axis,plane)]


def min_box(points, flat=False):
    lo,hi = 0.,40.
    for _ in range(17):
        w = (lo+hi)/2
        limits = depths(constraints(points,w))
        if limits and (not flat or limits[0] <= 0 <= limits[1]):
            hi = w
        else:
            lo = w
    assert hi < 40.
    return hi


def heldout(tag, points, rows):
    for count in range(2,len(points)+1):
        for subset in combinations(points,count):
            x,e = fit({n:points[n] for n in subset})
            for n,p in points.items():
                pred = project(n,x)
                rows.append([tag, '+'.join(subset), n, int(n not in subset), *p, *pred,
                             norm(pred-p), e, local(x)[2]])


def investigate():
    rows, tests, sensitivity, checks, model = [], [], [], [], {}
    for k,points in obs.items():
        heldout(k,points,tests)
        tri = {n:points[n] for n in main}
        x,err = fit(tri)
        second,err2 = fit(points)
        limits = {}
        for w in pad_values:
            limits[w] = depths(constraints(tri,w))
            sensitivity.append([k,w,*limits[w]])
        pred = {n:project(n,x) for n in crops}
        rows.append([k,*local(x),err,min_box(tri),min_box(tri,True),norm(pred[cameras[3]]-points[cameras[3]]),
                     local(second)[2],err2])
        model[k] = dict(position=local(x), bounds=limits, predicted=pred)
    for k,points in readings['trials'].items():
        heldout(k,points,checks)
    hdr = 'mark fit view omitted x y pred_x pred_y miss_px fit_max_px toward_front'
    save('marks.csv','mark x y toward_front max_error_px min_box_px flat_box_px J014_miss four_view_height four_view_max_error_px', rows)
    save('fits.csv',hdr,tests)
    save('junctions.csv',hdr,checks)
    save('bounds.csv','mark padding_px min_toward_front max_toward_front',sensitivity)
    return model


def overlap():
    # A prior, differently located pick on the lower left nearly coincides
    # with C in J015. Keep that view out of the two prediction fits.
    flap = {n:np.asarray(p)-base(n,[0,0]) for n,p in
            zip(geom.damage['views'],geom.damage['tests']['flap'])}
    rows = []
    predicted = {}
    for label,points in [('flap',flap),('C',obs['C'])]:
        for use in (main[:2],main,main[:2]+['J014']):
            if not set(use)<=set(points):
                continue
            picks = {n:points[n] for n in use}
            x,err = fit(picks)
            q = project('J015',x)
            if len(use)==2:
                predicted[label] = q
            for width in [2.5,4]:
                bounds = depths(constraints(picks,width))
                rows.append([label,'+'.join(use),width,local(x)[2],*bounds,err,
                             *points['J015'],*q,norm(q-points['J015'])])
    save('overlap.csv','mark fit padding_px height min_height max_height max_fit_px J015_x J015_y projected_x projected_y miss_px',rows)
    return dict(flap=flap,predicted=predicted)


def controls():
    # Refit reference planes with the pitch fixed. Do not change camera poses.
    anchors = geom.anchors
    near = sorted(anchors, key=lambda k:norm(anchors[k]-centre))
    trials = [('all',list(anchors))] + [('omit_'+k,[a for a in anchors if a!=k]) for k in anchors]
    trials += [('nearest_'+str(count),near[:count]) for count in (5,7,9)]
    points = {k:{n:d[n] for n in main} for k,d in obs.items()}
    ranges = {k:constraints(p,4) for k,p in points.items()}
    rows = []
    for title,keys in trials:
        xyz = np.array([anchors[k] for k in keys])
        m = xyz.mean(0)
        axis = np.linalg.svd(xyz-m,full_matrices=False)[2][-1]
        axis *= np.sign(axis @ normal)
        for k,p in points.items():
            x,_ = fit(p)
            rows.append([title,'+'.join(keys),k,(x-m)@axis/unit,*depths(ranges[k],m,axis)])
    save('planes.csv','trial controls mark height min_at_4_px max_at_4_px',rows)

    # A second test using only the native image readings. No fitted camera matrices.
    ctr = geom.damage['controls']
    pixels = {n:np.array([pt[j] for pt in ctr.values()])-base(n,[0,0]) for j,n in enumerate(main)}
    checks,transfers = [],[]
    for i,j in permutations(main,2):
        a,b = pixels[i],pixels[j]
        h = cv.findHomography(a,b,0)[0]
        for r,key in enumerate(ctr):
            reduced = cv.findHomography(np.delete(a,r,axis=0),np.delete(b,r,axis=0),0)[0]
            checks.append([i,j,key,norm(rear.warp(reduced,[a[r]])[0]-b[r])])
        for k,p in points.items():
            prediction = rear.warp(h,[p[i]])[0]
            delta = prediction-p[j]
            transfers.append([i,j,k,*p[j],*prediction,*delta,norm(delta)])
    save('flat-controls.csv','from to omitted error_px',checks)
    save('flat.csv','from to mark read_x read_y flat_x flat_y dx dy miss_px',transfers)


def assignments():
    # Fix J007 labels. Allow any bijection in each of the other two pictures.
    # Test all 125 candidate triples once before enumerating 120 x 120 permutations.
    records = {}
    for key in product(labels,repeat=3):
        p = {n:obs[k][n] for n,k in zip(main,key)}
        x,e = fit(p)
        records[''.join(key)] = [local(x)[2],e,{w:depths(constraints(p,w)) for w in pad_values}]
    save('triples.csv','J007_J012_J015 height max_error_px padding_px feasible min_height max_height',
         [[tag,h,e,w,int(bool(b)),*(b or ['', ''])] for tag,(h,e,limits) in records.items() for w,b in limits.items()])
    combinations_by_w = {w:[] for w in pad_values}
    for b,c in product(permutations(labels),repeat=2):
        group = [records[''.join(t)] for t in zip(labels,b,c)]
        for w in pad_values:
            intervals = [g[2][w] for g in group]
            if not all(intervals):
                continue
            a_fixed = b[0]==c[0]=='A'
            split = intervals[0][1]<0 and min(r[0] for r in intervals[1:])>0
            combinations_by_w[w].append([w,''.join(b),''.join(c),int(a_fixed),int(split),
                                         intervals[0][1], min(v[0] for v in intervals[1:])])
    save('assignments.csv','padding_px J012 J015 A_fixed signs_forced upper_A lower_BCDE',
         [r for rows in combinations_by_w.values() for r in rows])
    summary = {w:[len(rows),sum(r[3] for r in rows),sum(r[4] for r in rows)] for w,rows in combinations_by_w.items()}
    save('permutations.csv','padding_px feasible A_fixed signs_forced',[[w,*v] for w,v in summary.items()])
    return summary


def texture():
    # Extract local texture matches without using the hand picks, then report
    # every mutual candidate, including ones that cannot triangulate reliably.
    features = {}
    for n in cameras:
        im = cv.imread(str(out/(n+'.png')),cv.IMREAD_GRAYSCALE)
        keys,d = cv.SIFT_create(contrastThreshold=.008).detectAndCompute(im,None)
        features[n] = (np.float32([k.pt for k in keys]),np.sqrt(d/(d.sum(1,keepdims=True)+1e-8)))
    def match(i,j):
        (a,d),(b,t) = features[i],features[j]
        found = cv.BFMatcher().knnMatch(d,t,k=2)
        return {(tuple(a[m.queryIdx]),tuple(b[m.trainIdx])):m.distance/n.distance for m,n in found if m.distance<.85*n.distance}
    rows = []
    for i,j in combinations(cameras,2):
        f,g = match(i,j),match(j,i)
        seen = set()
        for (p,q),r in sorted(f.items(),key=lambda item:item[1]):
            if (q,p) not in g:continue
            key = tuple(np.rint([*p,*q]))
            if key in seen:continue
            seen.add(key)
            x,e = fit({i:p,j:q})
            rows.append([i,j,*p,*q,r,g[q,p],e,local(x)[2],*project('J007',x)])
    save('texture.csv','from to x1 y1 x2 y2 ratio_12 ratio_21 max_error_px height projected_7x projected_7y',rows)


def polytope(k,views,w):
    """Vertices of the region compatible with one mark's image boxes."""
    h = constraints({n:obs[k][n] for n in views},w)
    mat = h[:,:3] @ basis
    offset = h[:,3] + h[:,:3] @ ((zero-origin)/unit)
    interior = geom.linprog([0,0,0,-1],np.c_[mat,norm(mat)],-offset,
                            bounds=(None,None),method='highs')
    assert interior.success and interior.x[3] > 1e-9
    return HalfspaceIntersection(np.c_[mat,offset],interior.x[:3]).intersections


def transversal(regions):
    # A plane meets each convex body iff its vertices straddle or touch it.
    # With fixed vertex signs the allowed plane coefficients form a pointed
    # cone in R4. A nonzero cone has a ray with three independent equalities.
    vertices = np.vstack(regions)
    assert np.linalg.matrix_rank(np.c_[vertices,np.ones(len(vertices))]) == 4
    triples = np.array(list(combinations(range(len(vertices)),3)))
    a,b,c = vertices[triples].transpose(1,0,2)
    u = np.cross(b-a,c-a)
    nonzero = norm(u)>1e-12
    axes = u[nonzero]/norm(u[nonzero])[:,None]
    offsets = (axes*a[nonzero]).sum(1)
    valid = np.arange(len(axes))
    for body in regions:
        diff = axes[valid] @ body.T - offsets[valid,None]
        valid = valid[(diff.min(1)<=1e-9) & (diff.max(1)>=-1e-9)]
    if not len(valid):
        return len(axes),0,None
    # One reproducible illustration among potentially many admissible planes.
    j = valid[np.argmax(abs(axes[valid,2]))]
    return len(axes),len(valid),(axes[j],offsets[j])


def test_plane():
    checks, proof = [], []
    witness = {}
    for views in [main,cameras]:
        for w in [2.5,3,3.25,3.3,3.5,3.8,3.9,4,6]:
            bodies = [polytope(k,views,w) for k in labels]
            total,count,plane = transversal(bodies)
            checks.append(['+'.join(views),w,total,count,int(count>0)])
            if views != cameras or w != 3.9:
                continue
            axis,offset = plane
            witness.update(axis=axis,offset=offset,tilt=np.degrees(np.arccos(abs(axis[2]))),positions={},pixels={})
            for k,body in zip(labels,bodies):
                d = body @ axis - offset
                i,j = d.argmin(),d.argmax()
                pos = body[i] + (body[j]-body[i])*(-d[i]/(d[j]-d[i]))
                assert abs(pos @ axis - offset)<1e-8
                witness['positions'][k] = pos
                witness['pixels'][k] = {}
                for n in views:
                    xy = project(n,zero+unit*(basis @ pos))
                    delta = xy-obs[k][n]
                    assert np.max(abs(delta))<4
                    proof.append([k,n,*pos,*xy,*delta])
                    witness['pixels'][k][n] = xy
    save('tilt.csv','views padding_px triples_tested triples_passing feasible',checks)
    save('example.csv','mark view x y toward_front predicted_x predicted_y dx dy',proof)
    return witness


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--archive',type=Path,help='July 23 Flickr ZIP for unscaled crops')
    verify(cli.parse_args().archive)
    model = investigate()
    controls()
    texture()
    counts = assignments()
    # Draw the existing J007 outline on the reference plane for orientation only.
    n = main[0]
    trace = geom.damage['outlines'][n]['top']
    rays = rear.rays(geom.frame(n,trace),rear.focal)
    vec = np.c_[rays,np.ones(len(rays))] @ rear.views[n][:,:3]
    eye = geom.eye(n)
    rim = local(eye + vec*(((zero-eye)@normal)/(vec@normal))[:,None])
    # Camera transform for mapping the original J007 pixels onto the reference
    # plane as visual context. The viewer masks the interior of the traced rim.
    cam = rear.views[n]
    context = dict(transform=np.column_stack([cam[:,:3] @ basis[:,:2]*unit, cam[:,:3] @ zero+cam[:,3]]),
                   f=rear.focal*rear.scale, k=rear.radial, principal=rear.principal*rear.scale-.5-crops[n][:2])
    def encode(v):return v.round(8).tolist() if isinstance(v,np.ndarray) else v.item()
    (out/'model.json').write_text(json.dumps(dict(points=model,counts=counts,rim=rim,context=context,example=test_plane(),
        overlap=overlap(),controls={k:local(x) for k,x in geom.anchors.items()}),default=encode,allow_nan=False,separators=(',',':'))+'\n')
    print(counts)
