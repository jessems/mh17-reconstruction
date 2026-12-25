"""Conditional display registration. Run after scripts/origin-aircraft.py."""
import csv
import json
import subprocess
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation

def load(name):
    return json.loads(Path(name+'.json').read_text())

out=Path('evidence/origin')
panel=load('evidence/cockpit-state/model')['panel']
trace=load('evidence/trace/model')
cockpit=load('evidence/airframe/cockpit')
cameras=load('evidence/aircraft/cameras')['nose']
corners=load('src/sill-registration')['picks']
ids=[i for i,q in enumerate(corners) if q]
picks=np.array([corners[i] for i in ids])
reference=np.asarray(cockpit['referenceXYZ'])[ids]
# Mirroring the measured right-hand windows preserves their aft and up coordinates.
W=np.c_[reference[:,0],reference[:,2],np.ones(len(ids))]
names=[k for k,q in panel.items() if q['keep']]
holes=['P10','below','P11']
train=np.array([k not in holes for k in names])
assert train.sum()==10
Q=np.array([panel[k]['x'] for k in names])
obs=np.array([panel[k]['obs']['H03'] for k in names])
base=np.asarray(trace['center'])
basis=np.asarray(trace['basis'])
mid=np.r_[np.mean(trace['axes'][0]['C'],axis=0),0.]
shell=np.array(json.loads(subprocess.check_output(['node','--input-type=module','-e',"""
import fs from 'node:fs'
import {airframe} from './src/airframe-model.mjs'
const read=n=>JSON.parse(fs.readFileSync(n+'.json'))
console.log(JSON.stringify(airframe(read('src/airframe'), read('evidence/airframe/fits'),12).Fuselage.map(f=>f.slice(0,3))))
"""])))
a,b,c=shell.transpose(1,0,2)
e=b-a
f=c-a

def cast(p,n):
    h=np.cross(n,f)
    k=np.cross(p-a,e)
    dot=lambda x,y:(x*y).sum(-1)
    det=dot(e,h)
    with np.errstate(divide='ignore',invalid='ignore'):
        x,y,t=dot(p-a,h)/det,dot(n,k)/det,dot(f,k)/det
    ok=(abs(det)>1e-12)&(x>=-1e-10)&(y>=-1e-10)&(x+y<=1+1e-10)
    assert ok.any()
    i=int(np.argmin(np.where(ok,abs(t),np.inf)))
    return p+t[i]*n,i,float(t[i])

def left(x,z):
    point,i,_=cast(np.array([x,-3.,z]),np.array([0.,1.,0.]))
    assert point[1]<0
    return point,i

def move(M,x):
    return x@M[:,:3].T+M[:,3]

def solve(omit):
    use=np.array(ids)!=omit
    L=np.linalg.lstsq(W[use],picks[use],rcond=None)[0]
    rms=np.linalg.norm(W[use]@L-picks[use])/np.sqrt(use.sum())
    xz=(obs[train]-L[2])@np.linalg.inv(L[:2])
    X=Q[train]
    Y=np.array([left(x,z)[0] for x,z in xz])
    u=X-X.mean(0)
    v=Y-Y.mean(0)
    R,_=Rotation.align_vectors(v,u)
    scale=(v*R.apply(u)).sum()/(u*u).sum()
    F=np.c_[scale*R.as_matrix(),Y.mean(0)-scale*R.apply(X.mean(0))]
    origin=base+trace['unit']*basis@mid
    p=move(F,origin)
    # Test the three omitted July landmarks before imposing centre contact.
    def project(points):
        return np.c_[points[:,0],points[:,2],np.ones(len(points))]@L
    raw=np.linalg.norm(project(move(F,Q))-obs,axis=1)
    skin,i=left(p[0],p[2])
    n=np.cross(e[i],f[i])
    n/=np.linalg.norm(n)
    if n[1]>0:n=-n
    old=R.apply(basis[:,2])
    correction,_=Rotation.align_vectors(n,old)
    assert np.dot(old,n)>.95
    G=correction.as_matrix()@F[:,:3]
    final=np.c_[G,skin-G@origin]
    pitch=scale*trace['unit']
    plane=G@basis/scale
    assert np.allclose(n,plane[:,2])
    pred=move(final,Q)
    residual=np.linalg.norm(project(pred)-obs,axis=1)
    A=np.array(cockpit['matrix'])
    B=np.array(load('evidence/origin/panel-frame')['fieldToMounted'])
    front=[]
    for camera,label,factor in [('H12','H12',1.),('H16','X16',2.88)]:
        cam=cameras[camera]
        xy=np.array([panel[k]['obs'].get(label,[np.nan,np.nan]) for k in names])/factor
        for pts in [np.linalg.solve(A[:,:3],(pred-A[:,3]).T).T,move(B,Q)]:
            yz=move(np.array(cam['M']),pts)
            uv=yz[:,:2]*cam['focal']/yz[:,2:]+np.array(cam['size'])/2
            front.append(np.linalg.norm(uv-xy,axis=1))
    return dict(omit=omit,rms=rms,fit=F,final=final,plane=plane,skin=skin,pitch=pitch,
                triangle=i,adjust=skin-p,turn=np.degrees(correction.magnitude()),raw=raw,
                residual=residual,front=np.array(front),windowMap=L)

results=[solve(i) for i in [-1,*ids]]
def serial(v):
    return v.tolist() if isinstance(v,np.ndarray) else v

fields=['omit','rms','fit','final','plane','skin','pitch','triangle','adjust','turn','windowMap']
record=[{k:serial(r[k]) for k in fields} for r in results]
(out/'sill-fit.json').write_text(json.dumps(record,indent=2,allow_nan=False)+'\n')
with (out/'sill-errors.csv').open('w') as fp:
    w=csv.writer(fp,lineterminator='\n')
    w.writerow('omitted_corner mark used_for_panel_fit H03_before_px H03_final_px H12_final_px H12_original_px H16_final_px H16_original_px'.split())
    for r in results:
        for j,name in enumerate(names):
            w.writerow([r['omit'],name,int(train[j]),r['raw'][j],r['residual'][j],
                       *['' if np.isnan(t) else t for t in r['front'][:,j]]])
r=results[0]
print('Training',np.array(names)[train])
print('Test',np.array(names)[~train],r['raw'][~train],r['residual'][~train])
print('Scale',r['pitch'],'m, centre',r['skin'],'shift',r['adjust'],'angle',r['turn'])
print('Front medians (new, original)',np.nanmedian(r['front'],axis=1))
