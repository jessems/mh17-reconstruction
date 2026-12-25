"""Try to break the near-point result of spray.py. Run: python scripts/spray-break.py WORK"""
import csv,json,sys
from pathlib import Path
import numpy as np
sys.path.insert(0,'scripts')
import spray as s
from spray import *
rng=np.random.default_rng(7);rows=[];P='direction'
def tab(n,r):
 with (out/n).open('w') as f:w=csv.DictWriter(f,r[0],lineterminator='\n');w.writeheader();w.writerows(r)
def gain(i,seeds=None):
 a=fit('parallel',i,P);b=fit('point',i,P,seeds);return a,b,loglike('point',b,i,P).sum()-loglike('parallel',a,i,P).sum()
qp,qb,g0=gain(al);print('all gain',g0.round(1),loc(qb).round(2),'distance',np.exp(qb[2]).round(2))
def rec(name,i):
 a,b,g=gain(i);p=loc(b);rows.append(dict(trial=name,marks=len(i),gain=g,aft=p[0],right=p[1],up=p[2],distance=np.exp(b[2])));print(name,len(i),'gain %.1f'%g,p.round(2),'d %.2f'%np.exp(b[2]),flush=True)
r=np.exp(R);size=L*B
rec('Long marks (over 2.2 times as long as wide)',al[r>2.2]);rec('Compact marks',al[r<=2.2]);rec('Small marks',al[size<np.median(size)]);rec('Large marks',al[size>=np.median(size)])
rec('Front half',al[X[:,0]<np.median(X[:,0])]);rec('Rear half',al[X[:,0]>=np.median(X[:,0])])
for a,b in [('J007','J012'),('J007','J015'),('J012','J015')]:rec(f'Seen in {a} and {b}',np.array([k for k,g in enumerate(G) if a in g and b in g]))
f=blocks()
for k in range(8):rec(f'Without block {k+1}',al[f!=k])
# One photograph at a time, using that photograph's own reading of every repeated mark
keep=s.T.copy()
for v in vs:
 i=np.array([k for k,g in enumerate(G) if v in g]);t=keep.copy();t[i]=np.array([D[v]['t'][G[k][v]] for k in i]);s.T[:]=unit(t-N*(t*N).sum(1)[:,None]);rec(f'Angles from {v} only',i)
s.T[:]=keep
# Signed disagreement between photographs, by position: a slow drift would mimic a fan
for a,b in [('J007','J012'),('J007','J015'),('J012','J015')]:
 i=np.array([k for k,g in enumerate(G) if a in g and b in g]);ang=[]
 for v in (a,b):
  t=np.array([D[v]['t'][G[k][v]] for k in i]);ang.append(np.degrees(np.arctan2((t*Q[i]).sum(1),(t*U[i]).sum(1))))
 d=(ang[0]-ang[1]+90)%180-90;m=(r[i]>2)&(abs(d)<25);A=np.c_[np.ones(m.sum()),Y[i][m][:,[0,2]]];c=np.linalg.lstsq(A,d[m],rcond=None)[0];print('drift',a,b,'offset %.1f, per metre aft %.1f, up %.1f'%tuple(c))
t=fit('trend',al,P);print('fan per metre aft/up deg',np.degrees(t[1:3]).round(1));tab('trials.csv',rows)
# Simulated sprays: same positions, elongations, share of strays, plus a slowly wandering angular error.
Dm=norm(X[:,None]-X[None]);C0=np.linalg.cholesky(np.exp(-.5*(Dm/.15)**2)+1e-6*np.eye(len(X)));sim=[]
def simulate(d,q,wander):
 u=unit(d-N*(d*N).sum(1)[:,None]);h=np.arctan2((u*Q).sum(1),(u*U).sum(1))+np.radians(wander)*(C0@rng.normal(size=len(X)))
 k=np.exp(q[6])*(r-1);p=1/(1+np.exp(-q[7]));h=h+rng.vonmises(0,k)/2;h=np.where(rng.random(len(X))<p,h,rng.uniform(0,np.pi,len(X)));return np.cos(h)[:,None]*U+np.sin(h)[:,None]*Q
for wander in [0,5,10]:
 for dist in ['parallel',1.8,5,15]:
  g=[];ds=[]
  for z in range(8):
   d=path('parallel',qp,al) if dist=='parallel' else sph(*qb[:2])-Y/dist
   s.T[:]=simulate(d,qb,wander);a,b,e=gain(al);g.append(e);ds.append(np.exp(b[2]))
  s.T[:]=keep;sim.append(dict(true_distance=dist,wander_deg=wander,gain_median=np.median(g),gain_max=max(g),recovered_low=min(ds),recovered_median=np.median(ds),recovered_high=max(ds)));print(sim[-1],flush=True)
tab('simulations.csv',sim)
# Openings were not used. Predict their long axes.
J=json.load(open('evidence/joint/model.json'))['info'];M=np.array(json.load(open('evidence/panel-place/pose.json'))['measured']);O=[]
qf=fit('fixed',al,P)
for k,o in J.items():
 if o.get('region')!='Panel' or 'axes' not in o:continue
 x=np.array(o['x'])@M[:,:3].T+M[:,3];n=unit(np.array(o['n'])@M[:,:3].T);n*=-np.sign(n[1]);a=unit(np.array(o['axes'])@M[:,:3].T);u0=unit(ref-n*(n@ref));v0=np.cross(n,u0);v0*=np.sign(v0[2])
 e=lambda d:np.degrees(np.arccos(np.clip(abs(a@unit(d-n*(d@n))),0,1))).mean();hd=lambda h:np.cos(h)*u0+np.sin(h)*v0
 O.append(dict(site=k,point=e(sph(*qb[:2])*np.exp(qb[2])+x0-x),parallel=e(sph(*qp[:2])),trend=e(hd(t[0]+(x-x0)[[0,2]]@t[1:3])),fixed=e(hd(qf[0])),random=45))
tab('openings.csv',O);print('openings',len(O),{k:(np.mean([o[k] for o in O]).round(1),np.median([o[k] for o in O]).round(1)) for k in ['point','parallel','trend','fixed']})
