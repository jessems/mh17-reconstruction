"""Independent shorter-line and parallel-shift checks for the P11 stripe."""
import csv
import hashlib
import itertools
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares

out = Path('evidence/trace-companion')
out.mkdir(exist_ok=True)
original = Path('evidence/trace')
source = json.loads((original/'model.json').read_text())
photos = json.loads(Path('src/trace.json').read_text())['photos']
rim = json.loads(Path('src/cockpit-damage.json').read_text())
picks = {n: np.array(v,float) for n,v in json.loads(Path('src/trace-companion.json').read_text())['ends'].items()}
names = list(picks)
gray = {}
for r in csv.DictReader((original/'sources.csv').read_text().splitlines()):
    n = r['view']
    if n in names:
        path = original/(n+'-long.png')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==r['crop_sha256']
        gray[n] = np.asarray(Image.open(path).convert('L'),float)

norm = np.linalg.norm
def unit(v):
    return v/norm(v)


def write(name,fields,records):
    with (out/(name+'.csv')).open('w',newline='') as file:
        w = csv.writer(file,lineterminator='\n')
        w.writerow(fields.split())
        for row in records:
            assert len(row)==len(fields.split())
            w.writerow([round(float(v),8) if isinstance(v,(float,np.floating)) else v for v in row])


# Use the previous local frame and cameras, without fitting the short mark to P11.
center,B,pitch,f,k = map(np.asarray,[source[q] for q in ['center','basis','unit','f','k']])
C = {n: np.array(source['camera'][n]) for n in names}
O = {n: np.array([2303.5,1295.5])-photos[n]['box'][:2] for n in names}
long_line = np.array(source['tests'][0]['seg'])
direction = unit(long_line[1]-long_line[0])


def abc(n,x):
    return (center+pitch*np.array(x)@B.T)@C[n][:,:3].T+C[n][:,3]


def project(n,x,raw=False):
    p = abc(n,x)
    assert np.all(p[...,2]>0)
    uv = p[...,:2]/p[...,2:]
    if raw:
        return O[n]+f*uv*(1+k*np.sum(uv**2,axis=-1,keepdims=True))
    return f*uv


def ideal(n,xy):
    v = (xy-O[n])/f
    u = v.copy()
    for i in range(10):
        u = v/(1+k*(u*u).sum(-1,keepdims=True))
    return f*u


def tri(use):
    return np.array([least_squares(lambda x: np.concatenate([project(n,x,True)-picks[n][i] for n in use]),
                                   long_line.mean(0)).x for i in range(2)])


def values(n,points):
    return map_coordinates(gray[n],np.moveaxis(points[...,::-1],-1,0),order=1)


def sample(n,w,smooth,trim):
    a,b = picks[n]
    t = unit(b-a)
    across = t[::-1]*[-1,1]
    v = np.linspace(trim,1-trim,41)
    guide = a+v[:,None]*(b-a)
    step = np.arange(-w,w+.01,.125)
    pix = guide[:,None,None,:]+step[None,:,None,None]*across+np.arange(-smooth,smooth+1)[None,None,:,None]*t
    score = values(n,pix).mean(2)
    shift = step[score.argmax(1)]
    return guide+shift[:,None]*across


def residual(seg,n,obs):
    a,b = project(n,seg)
    return (obs[n]-a)@(unit(b-a)[::-1]*[-1,1])


def fit(use,obs,anchor,parallel):
    ref = anchor[0] + ((anchor-anchor[0])@direction)[:,None]*direction
    y = unit(np.cross(direction,[0.,0.,1.]))
    transverse = np.array([y,np.cross(direction,y)])
    def seg(p):
        return ref+p.reshape(-1,2)@transverse
    u = least_squares(lambda p: np.concatenate([residual(seg(p),n,obs) for n in use]),
                      np.zeros(2 if parallel else 4))
    assert u.success
    return seg(u.x)


def polygons(n):
    if n in rim['views']:
        xy = np.array(rim['outlines'][n]['narrow'])+rim['views'][n][:2]-np.array(photos[n]['box'][:2])
    else:
        xy = np.array(photos[n]['outline'])
    return ideal(n,xy)


boundaries = {n:polygons(n) for n in names}


def intervals(seg):
    # Intersect every projected 2D segment with the line in corrected pixel
    # space. Backsolve the corresponding signed 3D distance at each crossing.
    a,b = seg
    axis = unit(b-a)
    result = [(-np.inf,np.inf)]
    for n,poly in boundaries.items():
        p,q = project(n,seg)
        perp = unit(q-p)[::-1]*[-1,1]
        v = (poly-p)@perp
        crosses = []
        A = abc(n,a)
        D = pitch*C[n][:,:3]@B@axis
        for i in np.flatnonzero((v>0)!=(np.roll(v,1)>0)):
            uv = poly[i-1]+(poly[i]-poly[i-1])*v[i-1]/(v[i-1]-v[i])
            den = f*D[:2]-uv*D[2]
            t = (uv*A[2]-f*A[:2])@den/(den@den)
            assert norm(project(n,a+t*axis)-uv)<1.e-6
            crosses.append(t)
        crosses.sort()
        assert len(crosses)%2==0
        result = [(max(s,l),min(t,r)) for s,t in result for l,r in zip(crosses[::2],crosses[1::2]) if max(s,l)<min(t,r)]
    return result


def length(seg):
    return sum(b-a for a,b in intervals(seg))


def offset(seg):
    q = seg.mean(0)
    return q-long_line[0]-(direction@(q-long_line[0]))*direction


def line_status(seg):
    v = unit(seg[1]-seg[0])
    return [np.degrees(np.arctan2(v[1],v[0]))%180,np.degrees(np.arccos(np.clip(abs(v@direction),0.,1.))),
            norm(offset(seg)),length(seg)]


def sample_pair(par,anchor):
    # Stations span the central 70% of the manually triangulated short mark.
    # Test both ridges and their geometric midpoint at fixed positions.
    delta = offset(par)
    first,last = (anchor-long_line[0])@direction
    records,summary = [],[]
    for n in names:
        v = []
        for frac in np.linspace(.15,.85,15):
            t = (1-frac)*first+frac*last
            p = long_line[0]+direction*t
            xy = project(n,[p,p+delta*.5,p+delta,p-delta],True)
            wide,mid,short,other = values(n,xy)
            contrast = min(wide,short)-mid
            sep = norm(xy[2]-xy[0])
            v.append([sep,contrast,short-other])
            records.append([n,frac,t,*xy.ravel(),wide,mid,short,other,contrast])
        sep,contrast,advantage = np.array(v).T
        summary.append([n,np.median(sep),np.median(contrast),sum(contrast>0),sum(contrast>10),
                        np.median(advantage),sum(advantage>0)])
    write('pixels','view fraction station long_x long_y mid_x mid_y short_x short_y mirrored_x mirrored_y long_grey mid_grey short_grey mirrored_grey trough',records)
    write('profile','view median_px median_trough positive above_ten median_vs_mirror brighter_than_mirror',summary)


def main():
    anchor = tri(names)
    raw,endpoint,summary,fitrows,examples = [],[],[],[],{}
    cols = 'bearing difference_3d offset inside'
    for omitted in ['none',*names]:
        use = [n for n in names if n!=omitted]
        pair = tri(use)
        endpoint.append([omitted,*line_status(pair),*[e for n in names for e in norm(project(n,pair,True)-picks[n],axis=1)]])
    write('endpoints','omitted '+cols+' a7 b7 a12 b12 a15 b15 a14 b14',endpoint)
    for w,smooth,trim in itertools.product([1.5,2.,2.5],[0,1,2],[.1,.2]):
        pts = {n:sample(n,w,smooth,trim) for n in names}
        obs = {n:ideal(n,pts[n]) for n in names}
        primary = (w,smooth,trim)==(2.,1,.1)
        if primary:
            for n in names:
                raw.extend([[n,*p] for p in pts[n]])
        for omitted in ['none',*names]:
            use = [n for n in names if n!=omitted]
            for mode in ['free','parallel']:
                seg = fit(use,obs,anchor,mode=='parallel')
                err = [np.sqrt(np.mean(residual(seg,n,obs)**2)) for n in names]
                fitrows.append([w,smooth,trim,omitted,mode,*line_status(seg),*err])
                if primary and omitted=='none':
                    examples[mode] = seg
    write('ridge','view x y',raw)
    write('fits','radius smoothing trim omitted mode '+cols+' rms7 rms12 rms15 rms14',fitrows)
    par = examples['parallel']
    sample_pair(par,anchor)
    examples.update(manual=anchor,original=long_line)
    for key,seg in examples.items():
        summary.append([key,*seg.ravel(),*line_status(seg)])
    write('lines','model ax ay az bx by bz '+cols,summary)
    # Slide the measured main line towards the companion and past both.
    mirror = long_line-offset(par)
    write('mirror','ax ay az bx by bz '+cols,[[*mirror.ravel(),*line_status(mirror)]])
    u = unit(offset(par))
    records = []
    for j in range(-300,301):
        seg = long_line+(j/1000)*u
        records.append([j/1000,length(seg)])
    write('translation','signed_offset inside',records)
    # Independently check overlap by testing dense 3D samples in every image.
    # Their rays cross each polygon interior an odd number of times.
    for seg in [*examples.values(),mirror]:
        t = np.arange(-3.,0.,.0002)
        q = seg[0]+t[:,None]*unit(seg[1]-seg[0])
        common = np.ones(len(t),bool)
        for n,p in boundaries.items():
            x,y = project(n,q).T
            inside = np.zeros(len(t),bool)
            for (a,b),(c,d) in zip(p,np.roll(p,-1,axis=0)):
                if b!=d:
                    inside ^= ((b>y)!=(d>y))&(x<a+(y-b)*(c-a)/(d-b))
            common &= inside
        assert abs(common.sum()*.0002-length(seg))<.0002


if __name__=='__main__':
    main()
