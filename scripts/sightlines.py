"""Test the fixed image maps one landmark at a time, without any surface constraint.
Execute at project root with NumPy, SciPy and OpenCV.
"""
from pathlib import Path
import csv, itertools, json
import cv2 as cv
import numpy as np
from scipy.optimize import least_squares
from image_bounds import solve

out=Path('evidence/sightlines')
out.mkdir(exist_ok=True)
def table(name,head,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head.split())
        w.writerows(rows)

def read(f):return json.loads(Path(f+'.json').read_text())
A=read('evidence/airframe/cockpit')
P=read('evidence/cockpit-state/model')['panel']
names=read('evidence/origin/panel-frame')['keys']
C=read('evidence/aircraft/cameras')['nose']
target=['P10','below','P11']
side=read('src/sill-registration')['picks']
K=[i for i,p in enumerate(side) if p is not None]
pts=np.array(A['referenceXYZ'])[:8]
def affine(m):return np.vstack([m,[0.,0.,0.,1.]])
def cloud(X):return np.c_[X,np.ones(len(X))]
X=cloud(pts)@np.linalg.inv(affine(A['matrix'])).T
def maps(tag='main',drop=-1):
    plane=affine((A if tag=='main' else A['drop'][tag])['matrix'])
    ids=[i for i in K if i!=drop]
    W=(X@plane.T)[ids][:,[0,2,3]]
    l=np.linalg.lstsq(W,np.array([side[i] for i in ids]),rcond=None)[0]
    M=np.zeros((3,4))
    M[:2,[0,2,3]]=l.T
    M[2,3]=1
    R={'H03':M}
    for name in ['H12','H16']:
        c=C[name]; f=c['focal']
        u,v=np.array(c['size'])/2
        R[name]=np.array([[f,0,u],[0,f,v],[0,0,1]])@c['M']@np.linalg.inv(plane)
    return R
def observed(name):
    p=P[name]['obs']
    return dict(H03=np.array(p['H03']),H12=np.array(p['H12']),H16=np.array(p['X16'])/2.88)
def perspective(tag,drop,foc):
 plane=affine((A if tag=='main' else A['drop'][tag])['matrix'])
 ids=[i for i in K if i!=drop]
 W=(X@plane.T)[ids,:3]*[1.,-1.,1.]
 O=np.array([side[i] for i in ids],float)
 c=np.array([600,389.5])
 def proj(p):
  x=W@cv.Rodrigues(p[:3])[0].T+p[3:]
  return c+foc*x[:,:2]/x[:,2:]
 t=np.array([0.,0.,foc/280])
 q=cv.Rodrigues(np.array([[1.,0.,0.],[0.,0.,-1.],[0.,1.,0.]]))[0].ravel()
 init=np.r_[q,t-cv.Rodrigues(q)[0]@np.array([2.5,-1.3,.2])]
 fit=least_squares(lambda p:(proj(p)-O).ravel(),init,x_scale='jac')
 rm=np.sqrt(2*fit.cost/len(W))
 p=fit.x
 R=cv.Rodrigues(p[:3])[0]
 L=np.array([[foc,0,c[0]],[0,foc,c[1]],[0,0,1]])@np.c_[R,p[3:]]
 return L,rm,-R.T@p[3:]

def uv(M,x):
    p=M@x
    assert p[2]>0
    return p[:2]/p[2]

# For two views, compatibility requires a zero 4x4 determinant. The
# determinant is affine in each of the four readings separately, hence
# its extrema on a pixel box occur at the sixteen corners.
signs=np.array(list(itertools.product([-1,1],repeat=4)))
def determinants(M,obs,keys,b):
    m=np.stack([M[k] for k in keys])
    z=np.array([obs[k] for k in keys])+b*signs.reshape(-1,2,2)
    a=m[None,:,:2,:]-z[:,:,:,None]*m[None,:,2:,:]
    return np.linalg.det(a.reshape(-1,4,4))
def epiline(M,o,k):
    # H03 maps (X,Z) to pixels. Eliminate Y by crossing the two
    # projected homogeneous vectors on the same transverse line.
    h=M['H03']
    x,z=np.linalg.solve(h[:2,[0,2]],o['H03']-h[:2,3])
    line=np.cross(M[k]@[x,0,z,1],M[k][:,1])
    return line/np.linalg.norm(line[:2])

def sweep(tag,kind,omit,focal=None):
    m=maps(tag,omit)
    ids=[i for i in K if i!=omit]
    a=affine((A if tag=='main' else A['drop'][tag])['matrix'])
    w=(X@a.T)[ids]*[1,-1,1,1]
    marks=np.array([side[i] for i in ids])
    if kind=='affine3':
        m['H03'][:2]=np.linalg.lstsq(w,marks,rcond=None)[0].T
    if kind=='pinhole':
        m['H03'],_,eye=perspective(tag,omit,focal)
        assert eye[1]<0
    pred=np.array([uv(m['H03'],p) for p in w])
    rms=np.sqrt(np.mean(np.sum((pred-marks)**2,axis=1)))
    return [tag,kind,omit,focal or '',rms,*[solve(m,observed(k),list(m))[0] for k in target]]

M=maps()
assert np.allclose(M['H03'][:2,[0,2,3]].T,read('evidence/origin/sill-fit')[0]['windowMap'])
assert all(C[k]['k']==0 for k in ('H12','H16'))
results={}
rows=[]
pairs=[]
for n in names:
    o=observed(n)
    record=dict(obs=o,fit={},lines={})
    for keys in [*itertools.combinations(M,2),tuple(M)]:
        b,x=solve(M,o,keys)
        label='+'.join(keys)
        prediction={k:uv(M[k],x) for k in M}
        record['fit'][label]=dict(bound=b,xyz=x[:3],prediction=prediction)
        rows.append([n,label,b,*x[:3],*[v for k in M for v in [*o[k],*prediction[k]]]])
        if len(keys)==2:
            lo=b-.001
            y=determinants(M,o,keys,lo)
            assert lo>0 and y.max()*y.min()>0
            pairs.append([n,label,lo,y.min(),y.max(),b])
    for k in ['H12','H16']:
        line=epiline(M,o,k)
        record['lines'][k]=dict(line=line,px=abs(line@np.r_[o[k],1]))
    results[n]=record
table('solutions','mark cameras radius_px X Y Z '+' '.join(k+'_'+item for k in M for item in ['read_u','read_v','fit_u','fit_v']),rows)
table('pair-check','mark cameras smaller_box_px min_det max_det feasible_px',pairs)
variants=[sweep(t,'affine2',-1) for t in ['main',*A['drop']]]
variants.extend(sweep('main','affine2',i) for i in K)
variants.extend(sweep('main','affine3',i) for i in [-1,*K])
variants.extend(sweep('main','pinhole',-1,f) for f in [600,900,1200,1800,2400,3200,5000,9000,20000])
table('sensitivity','alignment side_camera omitted_corner focal_px window_rms_px P10 below P11',variants)
def native(a):
    if isinstance(a,np.ndarray):return a.tolist()
    raise TypeError(type(a))
(out/'model.json').write_text(json.dumps(dict(matrices=M,marks=results),default=native,allow_nan=False,indent=1)+'\n')
for n in target:
    print(n,results[n]['lines'],results[n]['fit']['H03+H12+H16']['bound'])
for kind in ['affine2','affine3','pinhole']:
    z=np.array([v[-3:] for v in variants if v[1]==kind])
    print(kind,len(z),z.min(),z.max())

# Do neighboring landmarks share the same discrepancy? Predict the three
# signed errors with all three openings excluded, then omit one control.
controls=[n for n in names if n not in target]
checks=[]
for k in ['H12','H16']:
    d={n:epiline(M,observed(n),k)@np.r_[observed(n)[k],1] for n in names}
    for skip in ['none',*controls]:
        kept=[n for n in controls if n!=skip]
        coords=np.array([observed(n)['H03'] for n in kept])
        y=np.array([d[n] for n in kept])
        coef=np.linalg.lstsq(cloud(coords),y,rcond=None)[0]
        for n in target+([] if skip=='none' else [skip]):
            pred=coef@np.r_[observed(n)['H03'],1]
            checks.append([k,skip,n,d[n],np.median(y),pred,d[n]-pred])
table('offsets','camera omitted mark signed_px median_px linear_prediction_px remaining_px',checks)

# Transfer the three right-windscreen guides to the original Z97 crop, with
# the intact camera and the eight-side-corner alignment unchanged.
order=[9,10,11,8]
I=read('src/airframe-cockpit')
rims=read('evidence/aircraft/windows')
idx=np.array(I['guides'])[order]
guides={'front_pair':np.array(read('evidence/cockpit-state/model')['guides']['right']),
        'with_ABC04':np.array(read('evidence/abc04/window')['right']),
        'rim_study':np.array([rims[g]['points'][i]['x'] for g,i in idx])}
Z=read('evidence/airframe/fits')['Z97']
meta=read('evidence/airframe/sources')['Z97']
m=read('src/aircraft-rims')
windowobs={'D616':np.array([m[g]['D616'][i] for g,i in idx]),'Z97':np.array(I['Z97']['pixels'])[order]}
wrows=[]
for label,points in guides.items():
    mar=cloud(points)@affine(A['matrix']).T
    for v,obs in windowobs.items():
        if v=='D616':
            c=C[v]
            q=cloud(points)@np.array(c['M']).T
            pr=c['focal']*q[:,:2]/q[:,2:]+np.array(c['size'])/2
        else:
            q=mar@np.array(Z['matrix']).T
            pr=(q[:,:2]/q[:,2:]+Z['offset']+.5)*np.array(meta['size'])/meta['workingSize']-.5-I[v]['box'][:2]
        e=np.linalg.norm(pr-obs,axis=1)
        if v=='Z97' and label=='rim_study':
            assert np.allclose(e,np.array(A['errors']['Z97'])[order])
        for i in range(4):
            wrows.append([label,v,int(v=='D616' and label=='rim_study'),i,*obs[i],*pr[i],e[i]])
table('intact-check','guide view corner_used corner read_x read_y fit_x fit_y miss_px',wrows)
