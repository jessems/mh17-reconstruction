"""Audit of nine opening outlines in the July field coordinates, in row spacings."""
import csv,json,itertools,hashlib
from pathlib import Path
import cv2 as cv
import numpy as np
from scipy.spatial import ConvexHull
import behind as cam
def read(name): return json.loads(Path(name+'.json').read_text())
out=Path('evidence/nine')
out.mkdir(exist_ok=True)
def save(name,fields,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        for row in rows:
            assert len(row)==len(fields.split())
            w.writerow([round(float(v),7) if isinstance(v,(float,np.floating)) else v for v in row])
T=read('evidence/trace/model')
B=np.array(T['basis'])
scale=T['unit']
base=np.array(T['center'])
def local(x):return (x-base)@B/scale
views=['J007','J012','J015']
extra=read('src/extra-rims')
regions=read('src/repeat')['areas']
geometry=read('evidence/repeat/geometry')
ids=['P10','Below P10','P11','H1','H2','V1','V2','R1','R2']
def unit(v):return v/np.linalg.norm(v,axis=-1,keepdims=True)
def back(view,poly,center,normal):
    m=cam.views[view]
    u=cam.rays((poly+.5)/cam.scale,cam.focal)
    ray=np.c_[u,np.ones(len(poly))]@m[:,:3]
    eye=-m[:,:3].T@m[:,3]
    return eye+ray*((center-eye)@normal/(ray@normal))[:,None]
def ellipse(poly):
    m=cv.moments(np.float32(poly))
    c=np.array([m['m10'],m['m01']])/m['m00']
    values,v=np.linalg.eigh([[m['mu20'],m['mu11']],[m['mu11'],m['mu02']]])
    return c,v[:,1],np.sqrt(values[1]/values[0])
def coords(key):
    if key in ids[:3]:
        return np.zeros(3),np.eye(3),[np.array(T['polys'][v][ids.index(key)]) for v in views]
    src=extra[key];region=src['region'];g=geometry[region]
    origin=np.array(g['center']);frame=np.array(g['basis'])
    polys=[]
    for view in views:
        poly=np.array(src[view])+regions[region]['boxes'][view][:2]
        world=back(view,poly,origin,frame[:,2])
        polys.append((world-origin)@frame[:,:2]/scale)
    return local(origin),B.T@frame,polys
def angles(a):return np.degrees(np.arctan2(a[...,1],a[...,0]))%180
def diff(a,b):return abs((a-b+90)%180-90)
def calc(key):
    o,M,polys=coords(key)
    center,axes,ratio=map(np.array,zip(*(ellipse(p) for p in polys)))
    direction=axes@M[:,:2].T
    direction*=np.where(direction[:,0,None]<0,-1,1)
    direction*=np.where((direction@direction[0])[:,None]<0,-1,1)
    centers=o+center@M[:,:2].T
    rings=[o+p@M[:,:2].T for p in polys]
    normal=M[:,2]
    mean=unit(direction.sum(0))
    spread=np.degrees(np.arccos(np.clip(np.abs(direction@direction.T),0,1))).max()
    return dict(id=key,centers=centers,c=centers.mean(0),axes=direction,d=mean,n=normal,rings=rings,ratio=ratio,spread=spread,az=angles(direction),angle=angles(mean))
holes=list(map(calc,ids))
for h in holes:
    print(h['id'],np.round(h['c'],2),np.round(h['n'],2),np.round(h['az'],1),np.round(h['ratio'],1),round(h['spread'],2))
rear=read('evidence/rearline/model')
rp=read('evidence/rear-path/model')
offset=np.array(list(read('src/behind')['rear'].values()))[:,:2]
def camera(placement,points):
    world=points@B.T*scale+base
    camQ=np.c_[world,np.ones(len(points))]@np.array(placement['cameras']).transpose(0,2,1)
    assert (camQ[:,:,2]>0).all()
    q=camQ[:,:,:2]/camQ[:,:,2:]
    return ((q*(1+rear['radial']*(q*q).sum(2,keepdims=True))*placement['focal']+[512,288])*4.5-.5)-offset[:,None,:]
def stereo(placement,pix):
    z=((pix+offset+.5)/4.5-[512,288])/placement['focal']
    u=z.copy()
    for _ in range(10):u=z/(1+rear['radial']*(u*u).sum(-1,keepdims=True))
    q=cv.triangulatePoints(*np.array(placement['cameras']),u[:,0].T.copy(),u[:,1].T.copy()).T
    return local(q[:,:3]/q[:,3:])
pts=np.array([h['c'] for h in holes])
for h,(u,v) in zip(holes,camera(rear['poses'][0],pts).transpose(1,0,2)):
    print(h['id'],np.round(u),np.round(v))
# Test the finite area sampled on the strip, with a separate camera-ray check.
uv=np.unique(np.loadtxt('evidence/behind/rail1.csv',delimiter=',',skiprows=1)[:,:4],axis=0).reshape(-1,2,2)
assert len(uv)==82
post=np.array([[0,328],[96,338],[210,345],[307,351],[432,362],[546,371],[650,379],[804,387]])
pix=[];fits=[];cross=[]
for j,pose in enumerate(rear['poses']):
    cloud=stereo(pose,uv)
    if j==0:assert np.allclose(cloud,rp['planes']['rail1']['samples'],atol=1e-6)
    m=cloud.mean(0)
    f=np.linalg.svd(cloud-m,full_matrices=False)[2]
    hull=ConvexHull((cloud-m)@f[:2].T)
    patch=m+hull.points[hull.vertices]@f[:2]
    if j==0:main_patch=patch
    eyes=np.array(pose['eyes'])
    mid=camera(pose,pts);mid[1,:,0]+=280
    pix.append(mid)
    for i,h in enumerate(holes):
        c=h['c'];n=h['n'];a=h['d']
        # The fan is the entire plane containing the centre, normal and axis.
        # Crossing that plane is necessary, never sufficient, for a matching path.
        hits=[];slack=[]
        for d in [a,*h['axes']]:
            side=(patch-c)@unit(np.cross(n,d))
            hits.append(int(side.min()<=0<=side.max()))
            slack.append(min(side.max(),-side.min()))
        cov=[]
        for eye in eyes:
            t=(m-eye)@f[2]/((c-eye)@f[2])
            q=(eye+t*(c-eye)-m)@f[:2].T
            cov.append(int(0<t<1 and (hull.equations[:,:2]@q+hull.equations[:,2]<=0).all()))
        u,v=mid[1,i]
        margin=u-np.interp(v,*post.T)
        assert 0<=v<805
        fits.append([h['id'],j,*mid[:,i].flatten(),margin,*cov,*hits,slack[0]])
        cross.append([*hits,*cov,margin])
save('reverse','id pose J058x J058y J075wide_x J075wide_y post_offset_px J058_strip J075_strip mean_plane J007_plane J012_plane J015_plane mean_margin',fits)
cross=np.array(cross).reshape(-1,9,7)
pix=np.array(pix)
for i,h in enumerate(holes):
    col=cross[:,i];margin=col[:,-1]
    h['screen']=dict(hits=col[:,:4].sum(0),covered=col[:,4:6].sum(0),post=int((margin<0).sum()),range=[margin.min(),margin.max()],pixels=pix[:,:,i])
    print(h['id'],'hits',col[:,:6].sum(0),'post',sum(margin<0),round(margin.min()),round(margin.max()))
save('axes','id view x y z dx dy dz nx ny nz azimuth aspect local_spread',[[h['id'],v,*c,*a,*h['n'],angles(a),r,h['spread']] for h in holes for v,c,a,r in zip(views,h['centers'],h['axes'],h['ratio'])])
# Necessary directional condition: a line through c with a specified tangent
# component must be in span(d,n). Clip that plane to the measured strip hull.
def section(c,d,n,patch):
    side=(patch-c)@unit(np.cross(d,n))
    bounds=[]
    for a,b,u,v in zip(patch,np.roll(patch,-1,axis=0),side,np.roll(side,-1)):
        if (u<0)!=(v<0):bounds.append(a+(b-a)*u/(u-v))
    if not bounds:return None
    assert len(bounds)==2
    p,q=bounds
    # Clip to the negative side of the local reference plane.
    x,y=(np.array(bounds)-c)@n
    if min(x,y)>=0:return None
    if x>=0:p=p+(q-p)*x/(x-y)
    if y>=0:q=q+(p-q)*y/(y-x)
    v=np.array([p,q])-c
    theta=np.degrees(np.arctan2(abs(v@n),abs(v@d)))
    return dict(ends=[p,q],lo=theta.min(),hi=90 if np.prod(v@d)<0 else theta.max())
srows=[]
for j,pose in enumerate(rear['poses']):
    for dataset in ['rail1','rail0']:
        raw=np.unique(np.loadtxt('evidence/behind/'+dataset+'.csv',delimiter=',',skiprows=1)[:,:4],axis=0).reshape(-1,2,2)
        xyz=stereo(pose,raw)
        m=xyz.mean(0);f=np.linalg.svd(xyz-m,full_matrices=False)[2]
        hull=ConvexHull((xyz-m)@f[:2].T)
        patch=m+hull.points[hull.vertices]@f[:2]
        for h in holes:
            for v,c,d in zip(['mean',*views], [h['c'],*h['centers']],[h['d'],*h['axes']]):
                q=section(c,d,h['n'],patch)
                srows.append([h['id'],j,dataset,v,int(bool(q)),q['lo'] if q else '',q['hi'] if q else ''])
                if j==0 and dataset=='rail1':
                    h.setdefault('sections',[]).append(q)
save('angles','id pose sample view reaches min_tilt_deg max_tilt_deg',srows)
for h in holes:
    h['reach']=[]
    for k in ['rail1','rail0']:
        vals=np.array([r[4] for r in srows if r[0]==h['id'] and r[2]==k]).reshape(-1,4)
        h['reach'].append([int(vals[:,0].sum()),int(vals[:,1:].all(1).sum()),int(vals[:,1:].any(1).sum())])
    print(h['id'],h['reach'],['%.1f–%.1f'%(s['lo'],s['hi']) if s else '-' for s in h['sections']])
def default(v):return v.tolist() if hasattr(v,'tolist') else float(v)
model=dict(holes=holes,patch=main_patch,post=post,views=views)
# Nearest projected direction from each centre to the finite convex patch.
# If the exact plane misses, the nearest angle is at a vertex (projected
# directions along each straight edge are monotone when not through zero).
turns=[]
for h in holes:
    c,n,d=h['c'],h['n'],h['d']
    assert ((main_patch-c)@n<0).all()
    def turn(p):
        r=p-c
        return np.degrees(np.arctan2(abs(r@np.cross(n,d)),abs(r@d)))
    q=main_patch[turn(main_patch).argmin()]
    h['near']=q
    h['turn']=0 if h['sections'][0] else turn(q)
    turns.append([h['id'],h['angle'],h['spread'],h['turn'],*h['reach'][0],*h['reach'][1],*h['screen']['covered'],h['screen']['post']])
save('summary','id projected_axis_deg spread_deg turn_to_patch_deg mean82 all82 any82 mean76 all76 any76 sight58 sight75 post75',turns)
# Distinct targets: the proposed rear speck and nine ordinary head centres.
# Test them *individually* rather than allowing any point inside the sampled hull.
candidates=[]
for j,p in enumerate(rear['poses']):
    marks=stereo(p,np.array(rp['markPixels']))
    if j==0:assert np.allclose(marks,rp['marks'])
    for h in holes:
        for index,q in enumerate(marks):
            w=q-h['c'];n=h['n']
            d=unit(w-n*(w@n))
            errors=np.degrees(np.arccos(np.clip(abs(h['axes']@d),0,1)))
            mean=np.degrees(np.arccos(np.clip(abs(h['d']@d),0,1)))
            tilt=np.degrees(np.arcsin(abs(unit(w)@n)))
            candidates.append([h['id'],j,index,tilt,mean,*errors,max(errors),int(w@n<0)])
save('targets','id pose mark tilt mean_miss J007 J012 J015 max_miss behind',candidates)
for h in holes:
    matches=np.array([r[1:] for r in candidates if r[0]==h['id']]).reshape(-1,10,9)
    assert matches[0,:,-1].min()>0
    errors=np.where(matches[:,:,-1]>0,matches[:,:,-2],np.inf)
    valid=np.isfinite(errors[:,0])&np.isfinite(errors[:,1:].min(1))
    winner=np.argmin(errors[0,1:])+1
    h['control']={'main':errors[0,0],'head':int(winner),'best':errors[0,winner],'valid':int(valid.sum()),'better':int(((errors[:,1:].min(1)<errors[:,0])&valid).sum())}
    print(h['id'],round(errors[0,0],2),winner,round(errors[0,winner],2),h['control']['better'])
s=np.array(rp['marks'][0])-rp['F']
model['pair']=dict(tilt=np.degrees(np.arcsin(abs(unit(s)[2]))),azimuth=angles(s),errors=diff(angles(s),holes[0]['az']))
print(model['pair'])
(out/'model.json').write_text(json.dumps(model,default=default,indent=1)+'\n')
