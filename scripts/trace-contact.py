"""Compare the P11 stripe with finite geometry reconstructed from two rear views.

Run from the project root after trace.py and rearline.py. No survey, weapon,
report interpretation, mesh scale or candidate origin enters these tests.
"""
import csv
import itertools
import json
import runpy
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.spatial import ConvexHull

import behind as cam


def load(path):
    return json.loads(Path(path).read_text())


front = load('evidence/trace/model.json')
rear = load('evidence/rearline/model.json')
spec = load('src/behind.json')
target = Path('evidence/trace-contact')
target.mkdir(exist_ok=True)
names = list(spec['rear'])
modes = ['poses', 'locked']
main = front['tests'][0]
tips = np.array(front['tips'][2])
norm = lambda v: np.linalg.norm(v, axis=-1)
unit = lambda v: v/norm(v)
world = lambda m,q: np.asarray(q)@np.array(m['basis']).T*m['unit']+m['center']
local = lambda q: (q-front['center'])@np.array(front['basis'])/front['unit']
assert np.allclose(np.array(front['basis']).T@front['basis'],np.eye(3))
assert rear['radial']==cam.radial==front['k']


def save(file, header, records):
    keys = header.split()
    with (target/(file+'.csv')).open('w') as fp:
        writer = csv.writer(fp,lineterminator='\n')
        writer.writerow(keys)
        for row in records:
            assert len(row)==len(keys)
            writer.writerow([round(float(k),8) if isinstance(k,(float,np.floating)) else k for k in row])


def pairs(tag):
    if tag=='heads':
        return np.array(spec['heads']).transpose(1,0,2)
    raw = np.loadtxt('evidence/behind/'+tag+'.csv',delimiter=',',skiprows=1)
    return np.unique(raw[:,:4],axis=0).reshape(-1,2,2)


def project(p,q):
    return np.array([cam.project(np.array(m),world(front,q),p['focal'])*cam.scale-.5-cam.offset[j]
                     for j,m in enumerate(p['cameras'])])


def stereo(p,uv):
    coords = cam.rays((uv+cam.offset+.5)/cam.scale,p['focal'])
    xyz = cv.triangulatePoints(*np.array(p['cameras']),coords[:,0].T.copy(),coords[:,1].T.copy()).T
    return local(xyz[:,:3]/xyz[:,3:])


def hull_clearance(xyz,a,x):
    # A line's minimum distance to the convex hull of a point cloud equals
    # the distance of the origin to the hull projected across the line.
    u = unit(np.cross(x,[0,0,1]))
    xy = (xyz-a)@np.column_stack((u,np.cross(x,u)))
    hull = ConvexHull(xy)
    if max(hull.equations[:,-1])<=1.e-10:
        return 0.
    q = xy[hull.vertices]
    v = np.roll(q,-1,axis=0)-q
    t = np.clip(-(q*v).sum(1)/(v*v).sum(1),0.,1.)
    return norm(q+v*t[:,None]).min()


def along(first,axis,xyz):
    # Clip the infinite stripe against every facet half-space of the 3D hull.
    eq = ConvexHull(xyz).equations
    d = eq[:,:3]@axis
    b = -(eq[:,:3]@first+eq[:,3])
    lo = max(b[d<0]/d[d<0])
    hi = min(b[d>0]/d[d>0])
    return [lo,hi] if lo<=hi else [None,None]


def angles(pt,axis,xyz):
    # Cut the 3D convex hull with the plane containing the postulated
    # reference point, the surface bearing and the reference-plane normal.
    u = unit(np.r_[axis[:2],0])
    d = (xyz-pt)@np.cross([0,0,1],u)
    neg,pos = np.flatnonzero(d<0),np.flatnonzero(d>0)
    i,j = np.repeat(neg,len(pos)),np.tile(pos,len(neg))
    if not len(i):
        return [None]*6
    # Every hull edge is among the complete set of pairs. Interior
    # segments cannot enlarge the envelope of the section.
    h = xyz[i]-pt+(xyz[j]-xyz[i])*(d[i]/(d[i]-d[j]))[:,None]
    r,z = h@u,h[:,2]
    if min(r)<=0<=max(r):
        return [None,None,min(r),max(r),min(z),max(z)]
    theta = (np.degrees(np.arctan2(z,r))+90)%180-90
    return [min(theta),max(theta),min(r),max(r),min(z),max(z)]


def compare(xyz,p,seg):
    a,b = np.array(seg)
    x = unit(b-a)
    cen = xyz.mean(0)
    V = np.linalg.svd(xyz-cen,full_matrices=False)[2]
    normal = V[-1]*np.sign(V[-1,2])
    S = V[:2].T
    xy = (xyz-cen)@S
    footprint = xy[ConvexHull(xy).vertices]
    t = (cen-a)@normal/(normal@x)
    hit = a+t*x
    margin = cv.pointPolygonTest(np.float32(footprint),tuple((hit-cen)@S),True)
    # Secondary patch is expressed in a different local frame. Enclose
    # only the measured contour edges, not their extension to unknown areas.
    amber = local(world(rear,np.array(p['contour'])[:,1:].reshape(-1,3)))
    clearance = hull_clearance(xyz,a,x)
    interval = along(a,x,xyz)
    assert (interval[0] is not None)==(clearance<1.e-8)
    return [clearance,*interval,min(norm(np.cross(x,xyz-a))),t,margin,*hit,
            *project(p,hit).ravel(),hull_clearance(amber,a,x)]


def matches(p,tag,obs):
    # Pick an apparently near point in just one view, then test the prediction
    # in the opposite view without sliding to a different position on the line.
    a,b = np.array(main['seg'])
    x = unit(b-a)
    lower = main['spans']['four'][0][0]
    out = []
    for i,pair in enumerate(obs):
        for j in (0,1):
            def distance(t):
                return norm(project(p,a+t*x)[j]-pair[j])
            ans = minimize_scalar(distance,bounds=(lower,norm(b-a)),method='bounded')
            assert ans.success
            r = project(p,a+ans.x*x)
            out.append([tag,i+1,names[j],*pair.ravel(),ans.x,*r.ravel(),*norm(r-pair)])
    return out


def alternatives():
    # Reproduce the entire stored stripe sensitivity grid without regenerating
    # the parent analysis files. Fix to exactly the same line parametrisation.
    t = runpy.run_path('scripts/trace.py')
    anchor = np.array(front['tests'][-1]['seg'])
    ids = t['ids']
    with open('evidence/trace/sweep.csv') as fp:
        expected = {tuple(row[:4]):float(row[4]) for row in list(csv.reader(fp))[1:]}
    for width,smooth,trim in itertools.product([3,4,5],[0,1,2],[0,4]):
        obs = {n:t['ideal'](n,t['ridge'](n,width,smooth,trim)[:,:2]) for n in ids}
        for omit in ['none',*ids]:
            seg = t['linefit'](obs,[n for n in ids if n!=omit],anchor)
            tag = [width,smooth,trim,omit]
            assert abs(t['angle'](seg[1]-seg[0])-expected[tuple(map(str,tag))])<1.e-5
            yield tag,seg


def certificate(xyz,seg):
    # Independent closest-point check directly in 3D. Exhibit a point on
    # a finite segment and a common supporting normal for the whole hull.
    a,b = np.array(seg)
    x = unit(b-a)
    i,j = np.triu_indices(len(xyz),1)
    u = np.cross(xyz[i]-a,x)
    v = np.cross(xyz[j]-xyz[i],x)
    t = np.clip(-(u*v).sum(1)/(v*v).sum(1),0,1)
    pt = xyz[i]+t[:,None]*(xyz[j]-xyz[i])
    gap = norm(np.cross(pt-a,x))
    k = np.argmin(gap)
    q = pt[k]
    station = (q-a)@x
    on_line = a+x*station
    N = unit(q-on_line)
    offsets = (xyz-a)@N
    assert abs(N@x)<1.e-9
    assert abs(min(offsets)-gap[k])<1.e-9
    assert abs(gap[k]-hull_clearance(xyz,a,x))<1.e-9
    save('support','start end fraction station strip_x strip_y strip_z line_x line_y line_z nx ny nz min_offset max_offset',
         [[i[k]+1,j[k]+1,t[k],station,*q,*on_line,*N,min(offsets),max(offsets)]])


def run():
    comparison,windows,points,parallax,stress = [],[],[],[],[]
    variants = list(alternatives())
    assert len(variants)==90
    for mode in modes:
        for k,p in enumerate(rear[mode]):
            prefix = [mode,k,p['name']]
            for tag in ['rail1','rail0','heads']:
                obs = pairs(tag)
                xyz = stereo(p,obs)
                if mode=='poses' and k==0:
                    if tag=='rail1':
                        certificate(xyz,main['seg'])
                    projection = project(p,xyz).transpose(1,0,2)
                    for i,pair in enumerate(obs):
                        points.append([tag,i+1,*pair.ravel(),*xyz[i],*norm(pair-projection[i])])
                    parallax.extend(matches(p,tag,obs))
                if tag=='heads':
                    continue
                comparison.append([*prefix,tag,len(obs),*compare(xyz,p,main['seg'])])
                if tag!='rail1':
                    continue
                a,b = np.array(main['seg'])
                x = unit(b-a)
                l,r = main['spans']['four'][0]
                for tag2,pt,vec in [('stripe',main['q'],x),('start',a+l*x,x),
                                  ('end',a+r*x,x),('tips',tips.mean(0),tips[1]-tips[0])]:
                    windows.append([*prefix,tag2,*angles(pt,vec,xyz)])
                for params,seg in variants:
                    aa,bb = seg
                    gap = hull_clearance(xyz,aa,unit(bb-aa))
                    stress.append([*prefix,*params,gap])
    save('patch','group id name sample n gap hull_start hull_end nearest_sample plane_station margin x y z u58 v58 u75 v75 amber_gap',comparison)
    save('windows','group id name origin min_tilt max_tilt min_along max_along min_z max_z',windows)
    save('samples','sample index x58 y58 x75 y75 x y z miss58 miss75',points)
    save('parallax','sample index first x58 y58 x75 y75 station u58 v58 u75 v75 miss58 miss75',parallax)
    save('sweep','group id name width smooth trim omit gap',stress)
    print('Verified 90 stripe fits. Tested',len(comparison),'finite patches and',len(stress),'stripe and rear pose combinations.')


if __name__=='__main__':
    run()
