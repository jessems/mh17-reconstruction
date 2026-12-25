"""Surface axes and an independent stripe check on the July sill panel."""
import argparse
import csv
import hashlib
import io
import itertools
import json
from pathlib import Path
import zipfile

import cv2
import numpy as np
from PIL import Image
from scipy.optimize import least_squares
import behind as cam

d = Path('evidence/trace')
d.mkdir(exist_ok=True)
ph = json.loads(Path('src/trace.json').read_text())['photos']
src = json.loads(Path('src/cockpit-damage.json').read_text())
views = list(src['views'])
ids = [n for n in ph if 'ends' in ph[n]]
keys = ['top','below','narrow']
norm = np.linalg.norm
unit = lambda x: x/norm(x)
angle = lambda x: np.degrees(np.arctan2(x[1],x[0]))%180
dist = lambda x,y: abs((x-y+90)%180-90)
orig = lambda n: np.array(ph[n]['box'][:2])
base = lambda n: np.array(src['views'][n][:2])
f = cam.focal*cam.scale


def save(file,header,rows):
    with (d/(file+'.csv')).open('w') as fp:
        w = csv.writer(fp,lineterminator='\n')
        w.writerow(header.split())
        for r in rows:
            assert len(r)==len(header.split())
            w.writerow([round(float(v),8) if isinstance(v,(float,np.floating)) else v for v in r])


def verify(archive):
    rows = []
    for n,item in ph.items():
        c = cam.front[n]
        path = d/(n+'-long.png')
        assert c['k']==cam.radial and c['focal']==cam.focal*2
        if archive:
            with zipfile.ZipFile(archive) as z:
                raw = z.read(c['source'])
            assert hashlib.sha256(raw).hexdigest()==c['sourceHash']
            im = Image.open(io.BytesIO(raw))
            im.crop(item['box']).save(path)
            if n in views:
                assert np.array_equal(np.asarray(im.crop(src['views'][n])),np.asarray(Image.open('evidence/cockpit/'+n+'.png')))
        rows.append([n,c['source'],c['sourceHash'],*item['box'],hashlib.sha256(path.read_bytes()).hexdigest()])
    save('sources','view original original_sha256 x y right bottom crop_sha256',rows)


def triang(obs):
    return cam.triangulate({n:(x+.5)/cam.scale for n,x in obs.items()})[0]


def project(n,t):
    return cam.project(cam.views[n],t,cam.focal)*cam.scale-.5-orig(n)


def ideal(n,t):
    return cam.rays((np.array(t)+orig(n)+.5)/cam.scale,cam.focal)*f


def frame(use):
    points = {k:triang({n:base(n)+p for n,p in zip(views,v) if n in use})
              for k,v in {**src['controls'],**src['tests']}.items()}
    refs = np.array([points[k] for k in src['controls']])
    center = refs.mean(0)
    z = np.linalg.svd(refs-center)[2][-1]
    z *= np.sign(-z@cam.views['J007'][2,:3])
    row = points['r4']-points['r1']
    x = unit(row-z*(z@row))
    B = np.column_stack([x,np.cross(x,z),z])
    pitch = np.median(norm(np.diff(refs[:4],axis=0),axis=1))
    return center,B,pitch,{k:(p-center)@B/pitch for k,p in points.items()}


center,B,pitch,pts = frame(views)
world = lambda x: center+pitch*np.asarray(x)@B.T
local = lambda x: (np.asarray(x)-center)@B/pitch


def rect(n,q):
    M = cam.views[n]
    eye = local(-M[:,:3].T@M[:,3])
    ray = np.r_[ideal(n,base(n)+q-orig(n))/f,1]@M[:,:3]@B
    return (eye-ray*eye[2]/ray[2])[:2]


def ends(points):
    return np.array([[points[k+s] for s in ['Left','Right']] for k in keys])


def trio():
    # Compare axes at the same three locations within each individual fit.
    runs = []
    def test(kind,view,centres,degs):
        a = np.radians(degs)
        U = np.stack((np.cos(a),np.sin(a)),axis=1)
        N = U[:,::-1]*[-1,1]
        C = np.array(centres)
        b = (N*C).sum(1)
        origin = C.mean(0)
        axis = unit(U.mean(0))
        meet = np.linalg.lstsq(N,b,rcond=None)[0]
        pairs = []
        for i,j,k in [(0,1,2),(0,2,1),(1,2,0)]:
            point = np.linalg.solve(N[[i,j]],b[[i,j]])
            pairs.append(dict(pair=[i,j],other=k,point=point,along=(point-origin)@axis,
                              miss=abs(N[k]@point-b[k]),delta=dist(angle(point-C[k]),degs[k])))
        assert np.ptp(degs)<90
        runs.append(dict(kind=kind,view=view,C=C,angles=degs,meet=meet,along=(meet-origin)@axis,
                         rms=np.mean((N@meet-b)**2)**.5,parallel=np.ptp(degs)/2,pairs=pairs))
    for use in [views,*itertools.combinations(views,2)]:
        tips = ends(frame(use)[3])[:,:,:2]
        test('span','+'.join(use),tips.mean(1),[angle(q-p) for p,q in tips])
    outlines = {}
    for j,n in enumerate(views):
        polys = [np.array([rect(n,p) for p in src['outlines'][n][k]]) for k in keys]
        outlines[n] = polys
        centres,degs = [],[]
        for poly in polys:
            a = cv2.moments(np.float32(poly))
            centres.append([a['m10']/a['m00'],a['m01']/a['m00']])
            degs.append(np.degrees(.5*np.arctan2(2*a['mu11'],a['mu20']-a['mu02']))%180)
        test('outline',n,centres,degs)
        tips = np.array([[rect(n,src['tests'][k+s][j]) for s in ['Left','Right']] for k in keys])
        test('flat_span',n,tips.mean(1),[angle(q-p) for p,q in tips])
    save('axes','method views P10 below P11 parallel_halfwidth projected_x projected_y along rms',
         [[a['kind'],a['view'],*a['angles'],a['parallel'],*a['meet'],a['along'],a['rms']] for a in runs])
    save('pairs','method views first second held x y along held_miss held_angle',
         [[a['kind'],a['view'],*[keys[j] for j in p['pair']],keys[p['other']],*p['point'],p['along'],p['miss'],p['delta']]
          for a in runs for p in a['pairs']])
    return runs,outlines


def ridge(n,width,smooth,trim):
    # Pick the brightest row near the longer pale trace at each column.
    im = np.array(Image.open(d/(n+'-long.png')).convert('L'),float)
    a,b = np.array(ph[n]['ends'])
    lo,hi = ph[n]['core']
    out = []
    for x in range(lo+trim,hi-trim+1):
        y = round(a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0]))
        v = im[:,x-smooth:x+smooth+1].mean(1)
        i = y-width+v[y-width:y+width+1].argmax()
        out.append([x,i,v[i],v[i-5],v[i+5]])
    return np.array(out)


def linefit(obs,use,anchor):
    # Two free transverse coordinates at each of two fixed stations.
    # The stations fix the parametrisation of an unbounded line.
    start,stop = anchor
    x = unit(stop-start)
    y = unit(np.cross(x,[0,0,1]))
    plane = np.array([y,np.cross(x,y)])
    def at(u):
        return anchor+u.reshape(2,2)@plane
    def error(u):
        seg = world(at(u))
        rows = []
        for n in use:
            a,b = ideal(n,project(n,seg))
            normal = unit(b-a)[::-1]*[-1,1]
            rows.extend((obs[n]-a)@normal/np.sqrt(len(obs[n])))
        return rows
    fit = least_squares(error,np.zeros(4))
    assert fit.success
    return at(fit.x)


def detail(seg):
    a,b = seg
    left,right = ends(pts)[2]
    ang = angle(b-a)
    delta = dist(ang,angle(right-left))
    def miss(q):
        return norm(np.cross(unit(b-a),q-a))
    # Closest points on the fitted line and the finite P11 span.
    u,v = np.linalg.lstsq(np.column_stack((b-a,left-right)),left-a,rcond=None)[0]
    v = np.clip(v,0,1)
    q = left+v*(right-left)
    return [ang,delta,miss(left),miss((left+right)/2),miss(right),v,miss(q)]


def outline(n):
    if n in views:
        return np.array(src['outlines'][n]['narrow'])+base(n)-orig(n)
    return np.array(ph[n]['outline'])


def through(seg):
    # Each edge and camera centre define a plane. Intersect with our 3D
    # line, keep hits on the finite edge, then test every resulting interval.
    start = seg[0]
    axis = unit(seg[1]-seg[0])
    polygons = {n:ideal(n,outline(n)) for n in ids}
    breaks = []
    for n,p in polygons.items():
        M = cam.views[n]
        a = M@np.r_[world(start),1]
        b = M[:,:3]@B@axis*pitch
        for l,r in zip(p,np.roll(p,-1,axis=0)):
            plane = np.cross(np.r_[l,f],np.r_[r,f])
            t = -(a@plane)/(b@plane)
            pt = a+t*b
            if pt[2]<=0:
                continue
            u = (pt[:2]*f/pt[2]-l)@(r-l)/((r-l)@(r-l))
            if 0<=u<=1:
                breaks.append(t)
    breaks.sort()
    def inside(n,x):
        uv = ideal(n,project(n,world(x)))
        return cv2.pointPolygonTest(np.float32(polygons[n]),tuple(uv),True)
    spans = {n:[] for n in [*ids,'three','four']}
    for a,b in zip(breaks,breaks[1:]):
        q = start+axis*(a+b)/2
        hit = {n:inside(n,q)>0 for n in ids}
        hit.update(three=all(hit[n] for n in views),four=all(hit[n] for n in ids))
        for n,v in hit.items():
            if v:
                if spans[n] and spans[n][-1][1]==a:
                    spans[n][-1][1] = b
                else:
                    spans[n].append([a,b])
    # Radial clearance at the best sampled common point, in corrected pixels.
    pts = start+axis*np.linspace(-2,0,2001)[:,None]
    margin = []
    for n in ids:
        pix = ideal(n,project(n,world(pts)))
        p = np.float32(polygons[n])
        margin.append([cv2.pointPolygonTest(p,tuple(q),True) for q in pix])
    minima = np.minimum.reduce(margin)
    i = minima.argmax()
    return spans,pts[i],minima[i]


def profiles(test):
    # Sample at one-column steps from projected rim to the last core column.
    # Sample the measured line itself, never seek a brighter neighbour here.
    from scipy.ndimage import map_coordinates
    from scipy.optimize import brentq
    hist,table = [],[]
    a,b = test['seg']
    axis = unit(b-a)
    test['lines'] = {}
    for n in ids:
        im = np.asarray(Image.open(d/(n+'-long.png')).convert('L'),float)
        def uv(t):
            return project(n,world(a+axis*t))
        t0 = test['spans'][n][-1][1]
        start = uv(t0)
        lo,hi = ph[n]['core']
        rows = []
        for x in range(int(np.ceil(start[0])),hi+1):
            t = brentq(lambda t:uv(t)[0]-x,t0,2.5)
            q = uv(t)
            side = unit(uv(t+.0001)-uv(t-.0001))[::-1]*[-1,1]
            def sample(offset):
                pos = q+np.array(offset)[:,None]*side
                return map_coordinates(im,pos[:,::-1].T,order=1).mean()
            left,middle,right = [sample(g) for g in [[-6,-5,-4],[-1,0,1],[4,5,6]]]
            diff = middle-max(left,right)
            hist.append([n,x,q[1],t,left,middle,right,diff,'gap' if x<lo else 'core'])
            rows.append([x,q[1],diff])
        test['lines'][n] = rows
        for tag,part in [('gap',[r for r in rows if r[0]<lo]),('core',[r for r in rows if r[0]>=lo])]:
            v = np.array([r[-1] for r in part])
            for cutoff in [0,5,10]:
                runs = [(i,len(list(g))) for i,g in itertools.groupby(v<=cutoff)]
                longest = max([r for low,r in runs if low]+[0])
                table.append([n,tag,cutoff,len(v),*start,np.median(v),sum(v>cutoff),longest])
    save('contrast','view x y station left centre right brighter region',hist)
    save('bridge','view region cutoff columns rim_x rim_y median_brighter count_above longest_at_or_below',table)


def main(archive):
    verify(archive)
    runs,polys = trio()
    anchor = local([triang({n:orig(n)+ph[n]['ends'][i] for n in ids}) for i in (0,1)])
    checks,images,raw,tests = [],[],[],[]
    for width,smooth,trim in itertools.product([3,4,5],[0,1,2],[0,4]):
        trace = {n:ridge(n,width,smooth,trim) for n in ids}
        obs = {n:ideal(n,t[:,:2]) for n,t in trace.items()}
        primary = (width,smooth,trim)==(4,1,0)
        for omit in ['none',*ids]:
            use = [n for n in ids if n!=omit]
            seg = linefit(obs,use,anchor)
            miss = []
            for n in ids:
                a,b = ideal(n,project(n,world(seg)))
                v = unit(b-a)[::-1]*[-1,1]
                err = (obs[n]-a)@v
                miss.append(np.sqrt(np.mean(err**2)))
            spans,witness,margin = through(seg)
            checks.append([width,smooth,trim,omit,*detail(seg),*miss,
                           *[sum(b-a for a,b in spans[n]) for n in ['three','four']],margin,*witness])
            if primary:
                tests.append(dict(omit=omit,seg=seg,err=miss,stats=detail(seg)))
        if primary:
            for n in ids:
                raw.extend([[n,*r] for r in trace[n]])
                cen = obs[n].mean(0)
                direct = np.linalg.svd(obs[n]-cen,full_matrices=False)[2][0]
                left,right = ideal(n,project(n,world(ends(pts)[2])))
                dev = (np.array([left,(left+right)/2,right])-cen)@(direct[::-1]*[-1,1])
                images.append([n,len(obs[n]),dist(angle(direct),angle(right-left)),*abs(dev),
                               np.mean(trace[n][:,2]>trace[n][:,3:].max(1))])
    head = 'bearing delta left centre right fraction closest'
    save('sweep','radius smoothing trim omitted '+head+' rms7 rms12 rms15 rms14 length3 length4 clearance x y z',checks)
    save('ridge','view x y grey upper lower',raw)
    save('image','view columns angle_delta left_px midpoint_px right_px bright_fraction',images)
    tests.append(dict(omit='ends',seg=anchor,stats=detail(anchor)))
    # For each original traced polygon test whether its corrected vertices
    # straddle the projected, infinitely extended stripe.
    records = []
    intervals = []
    for t in tests:
        spans,q,margin = through(t['seg'])
        t.update(spans=spans,q=q,margin=margin)
        for name,part in spans.items():
            for a,b in part:
                z = t['seg'][0]+np.array([a,b])[:,None]*unit(t['seg'][1]-t['seg'][0])
                intervals.append([t['omit'],name,a,b,b-a,*z.ravel()])
        t['witness'] = {n:project(n,world(q)) for n in ph}
        t['screens'] = {}
        for n in ph:
            q = project(n,world(t['seg']))
            t['screens'][n] = q
            if n not in views:
                continue
            a,b = ideal(n,q)
            poly = ideal(n,np.array(src['outlines'][n]['narrow'])+base(n)-orig(n))
            off = (poly-a)@(unit(b-a)[::-1]*[-1,1])
            records.append([t['omit'],n,min(off),max(off),int(min(off)<=0<=max(off))])
    save('intervals','omitted view start end length x0 y0 z0 x1 y1 z1',intervals)
    save('outline','omitted view min_px max_px intersects',records)
    profiles(tests[0])
    data = dict(center=center,basis=B,unit=pitch,points=pts,axes=runs,polys=polys,tests=tests,
                tips=ends(pts),camera={n:cam.views[n] for n in ph},k=cam.radial,f=f)
    (d/'model.json').write_text(json.dumps(data,default=lambda a:a.tolist(),allow_nan=False)+'\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive',type=Path)
    main(parser.parse_args().archive)
