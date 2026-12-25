"""Do models fitted only to the roadside panel predict the streaks on the ring strip? Run: python scripts/ring-strip-test.py N088.jpg"""
import sys,io,contextlib,csv,json
sys.path.insert(0,'scripts')
from pathlib import Path
import importlib.util,numpy as np
sp=importlib.util.spec_from_file_location('strip','scripts/ring-strip.py');s=importlib.util.module_from_spec(sp)
with contextlib.redirect_stdout(io.StringIO()):sp.loader.exec_module(s)
unit,mean,dif=s.unit,s.mean,s.dif;rng=np.random.default_rng(8)
cr=lambda M,p:(lambda u:u[:2]/u[2])(M@np.r_[p,1])
def place(aft,P=s.P,Q=s.Q,E=s.E,ang=None):
 so,phi=s.pose(P,Q,E,mean(s.th[s.L]) if ang is None else ang);n,t=[x for x in so if x[0][1]<0][0];H=s.cv2.findHomography(P,Q,0)[0];o,d=s.A.ray('H16',cr(H,s.centre)/2.88);o=s.A.xform(s.A.air,o);d=d@s.A.air[:,:3].T;return unit(n),unit(t),o+d*(aft-o[0])/d[0],phi
def angle(n,d):
 u=unit(np.array([1.,0,0])-n*n[0]);w=np.cross(n,u);w*=np.sign(w[2]);return np.degrees(np.arctan2(d@w,d@u))%180
n,t,x,phi=place(1.2);obs=angle(n,t)
B=[]
for _ in range(500):
 i,j=rng.integers(0,len(s.P),len(s.P)),rng.integers(0,len(s.E),len(s.E));k=rng.choice(np.flatnonzero(s.L),s.L.sum())
 if len(set(i))<7:continue
 try:a,b,_,_=place(1.2,s.P[i],s.Q[i],s.E[j],mean(s.th[k]));B.append(angle(a,b))
 except Exception:pass
B=np.array(B);e=(B-obs+90)%180-90;print('strip normal',n.round(2),'centre',x.round(2),'observed angle %.0f'%obs,'90%% range %.0f to %.0f'%tuple(obs+np.percentile(e,[5,95])))
T=[]
def add(name,pred,p=None):
 T.append(dict(model=name,predicted_deg=round(float(pred),1),observed_deg=round(float(obs),1),miss_deg=round(float(dif(pred,obs)),1),angle_from_square_deg='' if p is None else round(float(np.degrees(np.arccos(np.clip(unit(p-x)@n,-1,1)))),1)));print(T[-1])
M={r['model']:r for r in csv.DictReader(open('evidence/small-marks/models.csv')) if r['data']=='direction'};q=np.array([float(M['point'][k]) for k in('aft','right','up')]);add('Point, all panel marks',angle(n,q-x),q)
for r in csv.DictReader(open('evidence/small-marks/same-marks.csv')):
 q=np.array([float(r[k]) for k in('aft','right','up')]);add('Point, %s angles (marks shared by %s)'%(r['angles_from'],r['marks_shared_by']),angle(n,q-x),q)
qp=[3.04,.37];d=np.array([np.cos(qp[1])*np.cos(qp[0]),np.cos(qp[1])*np.sin(qp[0]),np.sin(qp[1])]);add('Parallel paths, all panel marks',angle(n,d))
add('One fixed slope',np.degrees(2.71));X=np.array([[float(r[k]) for k in('aft','right','up')] for r in csv.DictReader(open('evidence/small-marks/marks.csv'))]);dx=(x-X.mean(0))[[0,2]];add('Smooth change continued off the panel',np.degrees(2.67+dx@[.217,.506]))
# how easy is this test? points anywhere outside the skin within 6 m of the panel
z=[];c=X.mean(0)
while len(z)<20000:
 p=c+unit(rng.normal(size=3))*rng.uniform(.5,6)
 if (p-x)@n>0 and (p-c)@[-.47,-.84,.28]>0:z.append(dif(angle(n,p-x),obs))
z=np.array(z);print('random outside points within 5°: %.0f%%, within 10°: %.0f%%'%(100*(z<5).mean(),100*(z<10).mean()))
for aft in (1.05,1.35):
 a,b,y,_=place(aft);print('strip centre aft',aft,'point miss %.1f'%dif(angle(a,np.array([float(M['point'][k]) for k in('aft','right','up')])-y),angle(a,b)))
with open('evidence/ring-strip/predictions.csv','w') as f:w=csv.DictWriter(f,T[0],lineterminator='\n');w.writeheader();w.writerows(T)
