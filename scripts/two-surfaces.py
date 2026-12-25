"""Joint position from the panel marks and the ring strip. Run: python scripts/two-surfaces.py WORK N088.jpg"""
import sys,io,contextlib,csv
WORK,N88=sys.argv[1:3];sys.path.insert(0,'scripts')
import numpy as np
from pathlib import Path
sys.argv=['x',WORK]
import spray as s
from scipy.optimize import minimize
import importlib.util
sys.argv=['x',N88];sp=importlib.util.spec_from_file_location('t','scripts/ring-strip-test.py');t=importlib.util.module_from_spec(sp)
with contextlib.redirect_stdout(io.StringIO()):sp.loader.exec_module(t)
rng=np.random.default_rng(3);keep=s.T.copy();SD=6. # degrees, strip slope incl. placement
def toq(p):
 d=p-s.x0;r=np.linalg.norm(d);d=d/r;return [np.arctan2(d[1],d[0]),np.arcsin(d[2]),np.log(r)]
def panel_ll(p,i):
 """Direction score with the point held fixed; only scatter and share of strays are free."""
 g=toq(p);o=lambda z:-s.loglike('point',np.r_[g,.3,0,0,z,-1.],i,'direction').sum()+.01*(z@z);m=minimize(o,[.4,1.9],method='Nelder-Mead',options=dict(xatol=.02,fatol=.02));return -m.fun
def strip_ll(p,x,n,obs):
 return -.5*(t.dif(t.angle(n,p-x),obs)/SD)**2 if (p-x)@n>.02 else -200.
def setang(v,i):
 T=keep.copy();T[i]=np.array([s.D[v]['t'][s.G[k][v]] for k in i]);s.T[:]=s.unit(T-s.N*(T*s.N).sum(1)[:,None])
rows=[];p0=t.np.array([float(t.M['point'][k]) for k in('aft','right','up')])
print('Is the point allowed by each photograph? score relative to that photograph\'s best parallel fit')
for v in s.vs:
 i=np.array([k for k,g in enumerate(s.G) if v in g]);setang(v,i);par=s.fit('parallel',i,'direction');free=s.fit('point',i,'direction');a=s.loglike('parallel',par,i,'direction').sum();b=s.loglike('point',free,i,'direction').sum();c=panel_ll(p0,i);rows.append(dict(photo=v,marks=len(i),best_point_gain=b-a,fixed_point_gain=c-a));print(rows[-1])
s.T[:]=keep
def joint(i,x,n,obs,start):
 o=lambda p:-panel_ll(p,i)-strip_ll(p,x,n,obs);return minimize(o,start,method='Nelder-Mead',options=dict(xatol=.02,fatol=.05,maxiter=140,initial_simplex=start+np.array([[0,0,0],[.35,0,0],[0,-.35,0],[0,0,.35]])))
R=[]
m=joint(s.al,t.x,t.n,t.obs,p0);print('all marks + strip',m.x.round(2),'panel only gain',(panel_ll(m.x,s.al)-panel_ll(p0,s.al)).round(1));R.append(dict(trial='All panel marks and the strip',aft=m.x[0],right=m.x[1],up=m.x[2]))
for v in s.vs:
 i=np.array([k for k,g in enumerate(s.G) if v in g]);setang(v,i);m=min((joint(i,t.x,t.n,t.obs,q) for q in (p0,p0+[-1.5,-1.5,1.5])),key=lambda m:m.fun);par=s.loglike('parallel',s.fit('parallel',i,'direction'),i,'direction').sum();R.append(dict(trial=f'{v} angles and the strip',aft=m.x[0],right=m.x[1],up=m.x[2]));print(R[-1],'gain over parallel (panel only) %.1f'%(panel_ll(m.x,i)-par))
s.T[:]=keep
f=s.blocks();B=[]
for z in range(24):
 u=rng.integers(0,8,8);i=np.concatenate([s.al[f==k] for k in u]);m=joint(i,t.x+rng.normal(0,.04,3),t.n,t.obs+rng.normal(0,3),p0);B.append(m.x)
B=np.array(B);print('resampled areas: median',np.median(B,0).round(2),'5-95%',np.percentile(B,[5,95],axis=0).round(2).tolist());[R.append(dict(trial=f'Resample {k+1}',aft=b[0],right=b[1],up=b[2])) for k,b in enumerate(B)]
def tab(n,r):
 with open('evidence/ring-strip/'+n,'w') as h:w=csv.DictWriter(h,r[0],lineterminator='\n');w.writeheader();w.writerows([{a:(round(float(b),3) if not isinstance(b,(str,int)) else b) for a,b in q.items()} for q in r])
tab('photographs.csv',rows);tab('positions.csv',R)
