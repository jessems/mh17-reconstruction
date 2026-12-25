"""Test how much a line can move while retaining the four-view P11 overlap."""
from pathlib import Path
import csv
import json
import itertools
import importlib.util
import numpy as np
from scipy.spatial import ConvexHull, HalfspaceIntersection
from scipy.optimize import linprog

spec = importlib.util.spec_from_file_location('photo_trace',Path(__file__).with_name('trace.py'))
tr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tr)
m = json.loads((tr.d/'model.json').read_text())
out = Path('evidence/trace-window')
out.mkdir(exist_ok=True)
A,C = np.array(m['tests'][0]['seg'])
axis = tr.unit(C-A)
side = tr.unit(np.r_[-axis[1],axis[0],0])
up = np.cross(axis,side)
names = tr.ids
picks = list(csv.DictReader((tr.d/'ridge.csv').open()))
core = {n:np.array([[float(r['x']),float(r['y'])] for r in picks if r['view']==n]) for n in names}
rim = {n:tr.outline(n) for n in names}


def save(name,header,rows):
    with (out/(name+'.csv')).open('w') as stream:
        w = csv.writer(stream,lineterminator='\n')
        w.writerow(header.split())
        for r in rows:
            assert len(r)==len(header.split())
            w.writerow([round(float(v),9) if isinstance(v,(np.floating,float)) else v for v in r])


def lift(n,offset):
    # Rays through the polygon vertices intersect the swept plane in front
    # of every camera, so the polygon edges stay straight on this plane.
    M = tr.cam.views[n]
    eye = tr.local(-M[:,:3].T@M[:,3])
    rays = np.c_[tr.ideal(n,rim[n])/tr.f,np.ones(len(rim[n]))]@M[:,:3]@tr.B
    normal = np.cross(axis,offset)
    depth = ((A-eye)@normal)/(rays@normal)
    assert min(depth)>0
    return (eye+rays*depth[:,None]-A)@np.stack([axis,offset],axis=1)


def cross(a,b):
    return a[0]*b[1]-a[1]*b[0]


def breaks(polys):
    edges = [(x,y-x) for p in polys for x,y in zip(p,np.roll(p,-1,axis=0))]
    shifts = [p[1] for p,_ in edges]
    for (a,u),(b,v) in itertools.combinations(edges,2):
        d = cross(u,v)
        if abs(d)<1.e-12:
            continue
        s,t = cross(b-a,v)/d,cross(b-a,u)/d
        if 0<s<1 and 0<t<1:
            shifts.append((a+s*u)[1])
    return sorted(set(shifts))


def intervals(polys,h):
    result = [(-np.inf,np.inf)]
    for p in polys:
        q = np.roll(p,-1,axis=0)
        mask = (p[:,1]>h)!=(q[:,1]>h)
        a,b = p[mask],q[mask]
        t = sorted(a[:,0]+(h-a[:,1])*(b[:,0]-a[:,0])/(b[:,1]-a[:,1]))
        assert len(t)%2==0
        result = [(max(i,k),min(j,l)) for i,j in result for k,l in zip(t[::2],t[1::2]) if max(i,k)<min(j,l)]
    return result


def sweep(tag,offset,rows):
    polys = [lift(n,offset) for n in names]
    values = breaks(polys)
    # Between consecutive crossings/endpoints, the active edges are fixed.
    # Evaluate at two interior stations and extrapolate to the two limits.
    cells = []
    for a,b in zip(values,values[1:]):
        if b-a<1.e-10:
            continue
        p,q = [np.array(intervals(polys,s)) for s in ((2*a+b)/3,(a+2*b)/3)]
        assert p.shape==q.shape
        for (l,r),(u,v) in zip(2*p-q,2*q-p):
            cells.append([[l,a],[r,a],[v,b],[u,b]])
            rows.append([tag,a,b,l,r,u,v])
    grid = []
    for h in np.arange(-60,61)/200:
        spans = intervals(polys,h)
        grid.append([h,sum(v-u for u,v in spans),spans])
    base = intervals(polys,0)
    np.testing.assert_allclose(base,m['tests'][0]['spans']['four'],atol=1.e-7)
    return dict(offset=offset,polys=polys,cells=cells,grid=grid)


def hull(ns,points,width):
    # Conservative convex outer envelope of all corrected pick boxes.
    H = []
    for n in ns:
        q = points[n][:,None,:]+width*np.array([[-1,-1],[-1,1],[1,-1],[1,1]])
        p = tr.ideal(n,q.reshape(-1,2))/tr.f
        M = tr.cam.views[n]
        rows = np.vstack((ConvexHull(p).equations@M,-M[2]))
        h = np.c_[rows[:,:3]@tr.B*tr.pitch,rows@np.r_[tr.center,1]]
        H.extend(h/np.linalg.norm(h[:,:3],axis=1)[:,None])
    H = np.array(H)
    sol = linprog([0,0,0,-1],np.c_[H[:,:3],np.ones(len(H))],-H[:,3],bounds=(None,None),method='highs')
    assert sol.success and sol.x[-1]>1e-8
    q = HalfspaceIntersection(H,sol.x[:3]).intersections
    assert np.isfinite(q).all() and (H@np.c_[q,np.ones(len(q))].T).max()<1e-7
    return q


def bearings():
    rows = []
    for ns in [names[:3],names]:
        for width in [0,1,2,2.5,3,4,6]:
            s,h = hull(ns,core,width),hull(ns,rim,width)
            diff = s[:,None,:]-h[None,:,:]
            assert diff[:,:,0].min()>0
            bearings = np.degrees(np.arctan2(diff[:,:,1],diff[:,:,0]))
            i,j = np.unravel_index(bearings.argmax(),bearings.shape)
            rows.append([len(ns),width,bearings.min(),bearings.max(),*s[i],*h[j]])
    save('bearing','views allowance min_deg max_deg stripe_x stripe_y stripe_z hole_x hole_y hole_z',rows)
    return [r[:4] for r in rows]


def scenes():
    source = importlib.util.spec_from_file_location('contact',Path(__file__).with_name('trace-contact.py'))
    c = importlib.util.module_from_spec(source)
    source.loader.exec_module(c)
    cases = []
    with Path('evidence/trace-contact/patch.csv').open() as fp:
        saved = [r for r in csv.DictReader(fp) if r['group']=='poses' and r['sample']=='rail1']
    for p,row in zip(c.rear['poses'],saved,strict=True):
        points = c.stereo(p,c.pairs('rail1'))
        heads = c.stereo(p,c.pairs('heads'))
        gap = float(row['gap'])
        if gap==0:
            t = (float(row['hull_start'])+float(row['hull_end']))/2
            foot = near = A+t*axis
        else:
            # A supporting segment for the closest point of the hull.
            i,j = np.triu_indices(len(points),1)
            x,y = points[i],points[j]
            r,s = np.cross(x-A,axis),np.cross(y-x,axis)
            blend = np.clip(-(r*s).sum(1)/(s*s).sum(1),0,1)
            trial = x+(y-x)*blend[:,None]
            best = np.argmin(c.norm(np.cross(trial-A,axis)))
            near = trial[best]
            foot = A+axis*((near-A)@axis)
            assert abs(c.norm(near-foot)-gap)<1.e-7
            assert ((points-near)@(near-foot)).min()>-1.e-7
        cases.append(dict(name=p['name'],points=points,heads=heads,near=near,foot=foot,gap=gap))
    return cases


if __name__=='__main__':
    rows = []
    mirror = next(csv.DictReader(Path('evidence/trace-companion/mirror.csv').read_text().splitlines()))
    delta = A-np.array([float(mirror[k]) for k in ('ax','ay','az')])
    assert abs(axis@delta)<1.e-7
    toward = tr.unit(delta-axis*(axis@delta))
    model = {tag:sweep(tag,v,rows) for tag,v in [('side',side),('up',up),('companion',toward)]}
    save('slices','family offset0 offset1 left0 right0 left1 right1',rows)
    save('slide','family offset length sections',[[tag,h,l,len(s)] for tag,t in model.items() for h,l,s in t['grid']])
    model.update(cases=scenes(),bounds=bearings(),start=A,axis=axis)
    (out/'model.json').write_text(json.dumps(model,default=lambda x:x.tolist(),allow_nan=False)+'\n')
