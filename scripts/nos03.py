"""NOS03 camera stress test. Run with optional --extract to rebuild feature candidates."""
from pathlib import Path
import numpy as np, cv2 as cv, runpy, json, csv, sys, hashlib
E=Path('evidence/nos03')
src=Path('evidence/nos-front/NOS03.webp')
assert hashlib.sha256(src.read_bytes()).hexdigest()==next(x['sha256'] for x in csv.DictReader(open('evidence/nos-front/sources.csv')) if x['id']=='NOS03')
s=runpy.run_path('scripts/abc04-pose.py')
center=np.array([704.,396.])
s['fit'].__globals__.update(size=[1408,792],centre=center)
def query(name):
    if name!='ABC04':return s['features'](name)
    im=cv.imread(str(src),0)
    kp,d=cv.SIFT_create(contrastThreshold=.018).detectAndCompute(im,None)
    return np.array([[*k.pt,k.angle,k.size] for k in kp])+[.5,.5,0,0],np.sqrt(d/np.maximum(d.sum(axis=1,keepdims=True),1e-9))
s['features'].__globals__['features']=query
pairs=E/'matches.json'
if '--extract' in sys.argv:
    pairs.write_text(json.dumps(s['matches']())+'\n')
rows=json.loads(pairs.read_text())
X=np.array([s['points'][r[1]][1:4] for r in rows])
u=np.array([r[4:6] for r in rows])
p=s['fit'](X,u)
err=np.linalg.norm(s['projection'](p,X)-u,axis=1)
def table(file,header,data):
    with (E/file).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(header.split())
        w.writerows(data)
def inside(x,y): return 1030<=x<=1260 and 190<=y<=520
table('automatic.csv','donor sample x y in_nose miss_px',[[r[3],r[1]+1,*xy,int(inside(*xy)),e] for r,xy,e in zip(rows,u,err)])
print(s['summary'](err),sum(inside(*xy) for xy in u),sum(inside(*xy) and e<=4 for xy,e in zip(u,err)))
# Outer window, then visible lower corners of middle side window.
win=json.load(open('evidence/aircraft/windows.json'))
obs=[(0,0,1145,324),(0,1,1171,333),(0,4,1139,283),(0,5,1129,284),(1,0,1176,331),(1,3,1186,323)]
P=np.asarray([win[g]['points'][i]['x'] for g,i,*_ in obs])
U=np.float64([v[2:] for v in obs])
def fixed(f,mask):
    K=np.array([[f,0,704.],[0,f,396.],[0,0,1.]])
    ok,r,t=cv.solvePnP(P[mask],U[mask],K,None,flags=cv.SOLVEPNP_SQPNP)
    r,t=cv.solvePnPRefineLM(P[mask],U[mask],K,None,r,t)
    v=P@cv.Rodrigues(r)[0].T+t.ravel()
    assert (v[:,2]>0).all()
    return np.r_[r.ravel(),t.ravel(),f]
records=[]
for f in (600.,850.,1100.,1450.,1800.,2400.,3200.):
    for j in range(-1,len(obs)):
        mask=np.arange(len(obs))!=j
        trial=fixed(f,mask)
        pred=s['projection'](trial,P)
        dist=np.linalg.norm(pred-U,axis=1)
        camera=-cv.Rodrigues(trial[:3])[0].T@trial[3:6]
        d=np.linalg.norm(s['projection'](trial,X)-u,axis=1)
        records.append([f,j,np.sqrt(np.mean(dist[mask]**2)),dist[j] if j>=0 else '',*camera,int((d<=4).sum())])
    print(records[-7], 'holdouts',np.round([v[3] for v in records[-6:]],2))
table('trials.csv','focal omitted rmse held_error camera_X camera_Y camera_Z matches_within4',records)
table('readings.csv','group index x y',obs)
# A second local fit with all-point initialization is diagnostic only.
# A held mark influences this starting pose. Report both branches.
diagnostic=[]
for f in (600.,850.,1100.,1450.,1800.,2400.,3200.):
    q=fixed(f,np.ones(len(P),dtype=bool))
    for j in range(len(obs)):
        mask=np.arange(len(obs))!=j
        first=fixed(f,mask)
        K=np.array([[f,0,704.],[0,f,396.],[0,0,1.]])
        r,t=cv.solvePnPRefineLM(P[mask],U[mask],K,None,q[:3].copy(),q[3:6].copy())
        second=np.r_[r.ravel(),t.ravel(),f]
        def direction(v):
            a=-cv.Rodrigues(v[:3])[0].T@v[3:6]-P.mean(axis=0)
            return a/np.linalg.norm(a)
        angle=np.degrees(np.arccos(np.clip(direction(first)@direction(second),-1,1)))
        d=np.linalg.norm(s['projection'](second,P)-U,axis=1)
        diagnostic.append([f,j,angle,np.sqrt(np.mean(d[mask]**2)),d[j]])
table('branches.csv','focal omitted camera_angle_deg seeded_rmse seeded_miss',diagnostic)
