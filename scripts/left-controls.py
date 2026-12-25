"""Check oblique-to-front sightlines using controls outside the sill strip."""
import json
from pathlib import Path
import numpy as np
import cv2 as cv
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[1]
out = ROOT/'evidence/left-controls'
out.mkdir(exist_ok=True)
cameras = json.loads((ROOT/'evidence/aircraft/cameras.json').read_text())['nose']
# Manual image points on separate sections, using the working copies throughout.
# group, feature, H03, H12, H16. Tentative correspondences are retained for diagnosis.
picks = [
('window','forward glass upper turn',505,141,841,155,1140,349),
('window','glass aft upper turn',596,109,934,157,1247,350),
('window','glass brown patch',553,223,958,246,1282,464),
('window','glass lower forward end',423,276,871,264,1187,491),
('window','glass lower aft end',568,282,1001,299,1341,530),
('frame','forward divider upstand tip',419,69,810,65,1091,238),
('frame','forward upper joint',495,110,832,121,1125,311),
('frame','aft upper joint',603,75,942,116,1254,302),
('frame','aft upstand tip',655,9,953,54,1247,216),
('rail','upper yellow fastener',965,21,1037,155,1357,344),
('rail','middle yellow fastener',988,76,1052,186,1375,383),
('rail','lower yellow fastener',907,108,1090,250,1425,463),
('lower','blue spur top',314,429,905,382,1232,640),
('lower','blue spur red to blue',313,491,956,442,1295,715),
('lower','blue spur bottom of bend',311,519,979,522,1324,815),
('lower','floating piece red crest',505,443,1031,431,1379,695),
('lower','floating piece white mark',484,497,1027,467,1373,750),
('lower','blue tab high end',446,536,1031,501,1384,786),
('lower','blue tab white square',460,578,1043,551,1399,848),
('nose','red to blue at rim',161,507,865,424,1202,697),
('nose','blue to grey at rim',167,604,864,515,1194,811),
]
def mats(k):
    a=cameras[k]
    f=a['focal']
    x,y=np.array(a['size'])/2
    return np.array([[f,0,x],[0,f,y],[0,0,1]])@a['M']
F=np.stack([mats(k) for k in ('H12','H16')])
M=np.array(cameras['H12']['M'])
P=np.array([p[2:] for p in picks]).reshape(-1,3,2)
model=json.loads((ROOT/'evidence/cockpit-state/model.json').read_text())['panel']
H={k:[o['H03'],o['H12'],np.array(o['X16'])/2.88] for k,v in model.items() if 'X16' in (o:=v['obs'])}
T=np.array(list(H.values()))
def xy(x):
    return x[...,:2]/x[...,2:]
def init(f):
    R=cv.Rodrigues(np.array([.27,1.25,.1]))[0]@M[:,:3]
    c=M[:,:3].T@(np.array([.65,0,6.1])-M[:,3])
    C=c-R.T@np.array([0,0,f/800])
    return np.r_[cv.Rodrigues(R)[0].ravel(),C]
def epip(q,f,p):
    r=cv.Rodrigues(q[:3])[0]
    d=np.c_[p[:,0]-[600,389.5],np.full(len(p),f)]@r
    a=F@np.r_[q[3:],1]
    b=d@F[:,:,:3].transpose(0,2,1)
    l=np.cross(a[:,None],b).transpose(1,0,2)
    l=l/np.linalg.norm(l[:,:,:2],axis=-1,keepdims=True)
    return np.sum(l[:,:,:2]*p[:,1:],axis=-1)+l[:,:,2]
def solve(f,p):
    z=least_squares(lambda q:epip(q,f,p).ravel(),init(f),x_scale='jac',loss='soft_l1',f_scale=4,max_nfev=300)
    return z.x
def allcam(q,f):
    r=cv.Rodrigues(q[:3])[0]
    a=np.array([[f,0,600],[0,f,389.5],[0,0,1]])@np.c_[r,-r@q[3:]]
    return np.array([a,*F])
def tri(A,p):
    z=A[:,:2]-A[:,None,2]*p[:,:,:,None]
    z=z.reshape(len(p),-1,4)
    return np.array([np.linalg.lstsq(i[:,:3],-i[:,3],rcond=None)[0] for i in z])
def joint(f,p,q=None):
    if q is None:q=solve(f,p)
    x=tri(allcam(q,f),p)
    def res(v):
        a=allcam(v[:6],f)
        return (xy((np.c_[v[6:].reshape(-1,3),np.ones(len(p))]@a.transpose(0,2,1)).transpose(1,0,2))-p).ravel()
    r=least_squares(res,np.r_[q,x.ravel()],x_scale='jac',loss='soft_l1',f_scale=3,max_nfev=200)
    if not r.success:
        raise RuntimeError(r.message)
    points=np.c_[r.x[6:].reshape(-1,3),np.ones(len(p))]
    if np.any(points@allcam(r.x[:6],f)[:,2,:].T<=0):
        raise ValueError("A control is behind a camera")
    return r.x[:6],r.cost,r.fun.reshape(-1,3,2)

def table(name,head,rows):
    import csv
    with (out/name).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head.split())
        for row in rows:
            w.writerow([round(float(x),5) if isinstance(x,(float,np.floating)) else x for x in row])

def main():
    trials={}
    for f in [600,1000,1400,2000,3000,5000]:
        trials[f]=joint(f,P)
    base=min(trials,key=lambda f:trials[f][1])
    q,c,r=trials[base]
    g=np.array([p[0] for p in picks])
    distances=epip(q,base,P)
    controls=[]
    for pick,d,e in zip(picks,distances,np.linalg.norm(r,axis=-1)):
        controls.append([*pick,*d,*e])
    table('controls.csv','group feature h03_x h03_y h12_x h12_y h16_x h16_y signed_h12 signed_h16 reproj_h03 reproj_h12 reproj_h16',controls)
    panel=[]
    for k,p,d in zip(H,T,epip(q,base,T)):
        panel.append([k,*p.ravel(),*d])
    table('held-out.csv','feature h03_x h03_y h12_x h12_y h16_x h16_y signed_h12 signed_h16',panel)
    a=allcam(q,base)
    (out/'diagnostic-camera.json').write_text(json.dumps(dict(
        use='Diagnostic only. Approximate manual ties. Coordinates in mounted nose reconstruction.',
        focal_px=base,H03_working_size=[1200,779],H03_projection=a[0].tolist(),
        front_source='evidence/aircraft/cameras.json nose H12 and H16'),indent=2)+'\n')
    runs=[]
    def row(name,f,mask,fit):
        v,c,r=fit
        e=epip(v,f,P)
        target=abs(epip(v,f,np.array([H[k] for k in ['P10','below','P11']])))
        a=allcam(v,f)
        x=tri(a,P[mask])
        z=np.c_[x,np.ones(len(x))]@a[:,2,:].T
        runs.append([name,f,sum(mask),c,*np.median(abs(e[mask]),axis=0),
                     *(np.median(abs(e[~mask]),axis=0) if (~mask).any() else ['','']),
                     *target.ravel(),int((z.min(axis=1)>0).sum())])
    for f,fit in trials.items():
        row('all',f,np.ones(len(P),bool),fit)
    for drop in ['window','frame','rail','lower','nose','window+frame','outliers']:
        mask=(np.max(abs(distances),axis=1)<=15 if drop=='outliers' else ~np.isin(g,drop.split('+')))
        row('drop_'+drop,base,mask,joint(base,P[mask]))
    table('sensitivity.csv','fit focal_px n soft_l1_cost fit_med12 fit_med16 drop_med12 drop_med16 P10_h12 P10_h16 below_h12 below_h16 P11_h12 P11_h16 positive_control_depths',runs)

if __name__=='__main__':
    main()
