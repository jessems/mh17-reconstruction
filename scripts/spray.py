"""Repeat small marks between photographs, then test point, parallel and purely descriptive models.
Run after small-marks.py: python scripts/spray.py WORK"""
import sys,csv,json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from scipy.special import ive
from scipy.cluster.vq import kmeans2
WORK=Path(sys.argv[1]);out=Path('evidence/small-marks');out.mkdir(exist_ok=True)
norm=lambda x:np.linalg.norm(x,axis=-1);unit=lambda x:x/norm(x)[...,None]
Z=np.load(WORK/'pits.npz');vs=['J007','J012','J015'];D={v:{k:Z[f'{v}_{k}'] for k in ['uv','x','n','t','L','B','inc','px']} for v in vs}
G=[];used={}
for a,b in [('J007','J012'),('J007','J015'),('J012','J015')]:
 A,B=D[a],D[b];X=norm(A['x'][:,None]-B['x'][None]);j=X.argmin(1);i=np.arange(len(j));sa,sb=A['L']*A['B'],B['L']*B['B'];k=(X[i,j]<.005)&(X.argmin(0)[j]==i)&(abs(np.log(sa/sb[j]))<.6)
 for p,q in zip(i[k],j[k]):
  g=used.get((a,p),used.get((b,q)))
  if g is None:g=len(G);G.append({})
  for v,m in [(a,p),(b,q)]:
   if v not in G[g] and (v,m) not in used:G[g][v]=m;used[v,m]=g
G=[g for g in G if len(g)>1]
def merge(k):
 r=[]
 for g in G:
  a=np.array([D[v][k][m] for v,m in g.items()])
  if k=='t':r.append(np.linalg.eigh(a.T@a)[1][:,2])
  else:r.append(np.exp(np.log(a).mean(0)) if k in 'LB' else a.mean(0))
 return np.array(r)
X=merge('x');N=unit(merge('n'));T=merge('t');T=unit(T-N*(T*N).sum(1)[:,None]);L,B=merge('L'),merge('B');R=np.log(L/B)
N*=-np.sign(N[:,1])[:,None] # outward, to port
ref=np.array([1.,0,0]);U=unit(ref-N*(N@ref)[:,None]);Q=np.cross(N,U);Q*=np.sign(Q[:,2])[:,None]
TH=np.degrees(np.arctan2((T*Q).sum(1),(T*U).sum(1)))%180
if __name__=='__main__':
 with (out/'marks.csv').open('w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow('aft right up length_mm width_mm angle_deg photos'.split())
  for i,g in enumerate(G):w.writerow([*X[i].round(4),L[i].round(2),B[i].round(2),TH[i].round(1),' '.join(g)])
 print('marks',len(G),'in three',sum(len(g)==3 for g in G))
x0=X.mean(0);Y=X-x0
sph=lambda a,b:np.array([np.cos(b)*np.cos(a),np.cos(b)*np.sin(a),np.sin(b)])
def path(name,q,i,n=None):
 """Vector pointing from each mark back along the path."""
 if name=='parallel':return np.tile(sph(*q[:2]),(len(i),1))
 return sph(q[0],q[1])-np.exp(-q[2])*Y[i] # q[2] is log distance from the panel centre
def loglike(name,q,i,part='both'):
 n=N[i]
 if name in ['fixed','trend']:
  h=q[0]+Y[i][:,[0,2]]@(q[1:3]*(name=='trend'));u=np.cos(h)[:,None]*U[i]+np.sin(h)[:,None]*Q[i];m=q[3]+(Y[i][:,[0,2]]@q[4:6] if name=='trend' else 0);pen=0
 else:
  d=path(name,q,i);d=unit(d);c=(d*n).sum(1);pen=-200*np.minimum(c-.05,0)**2 # source must be on the outer side
  u=unit(d-n*c[:,None]);m=q[3]+np.exp(q[4])*-np.log(np.clip(c,.05,1))
 k=np.exp(q[6])*(np.exp(R[i])-1);p=1/(1+np.exp(-q[7]));c2=2*(u*T[i]).sum(1)**2-1
 a=np.log(p*np.exp(k*(c2-1))/ive(0,k)+1-p) if part!='shape' else 0
 s=np.exp(q[8]);z=(R[i]-m)/s;b=-np.log(s)-3*np.log1p(z*z/5) if part!='direction' else 0
 return a+b+pen
def fit(name,i,part='both',seeds=None):
 if name in ['fixed','trend']:S=[[np.radians(a),0,0,.6,0,0] for a in [30,90,150]]
 else:S=[[np.radians(a),np.radians(e),l,.3,-.5,0] for a in [190,220,250,280,310,340] for e in [-50,-15,20,50] for l in ([0] if name=='parallel' else [-.4,.8])]
 S=[np.r_[s,-.3,1,-1.] for s in S];o=lambda q:-loglike(name,q,i,part).sum()+.01*(q[6]**2+q[7]**2+(q[8]+1)**2+q[4]**2)+(.5*max(q[2]-4,0)**2 if name=='point' else 0)
 if seeds is not None:S=seeds
 else:S=sorted(S,key=o)[:5]
 return min((minimize(o,s,method='L-BFGS-B',options=dict(maxiter=400)) for s in S),key=lambda r:r.fun).x
al=np.arange(len(X));loc=lambda q:x0+sph(q[0],q[1])*np.exp(q[2])
def blocks(k=8,seed=3):return kmeans2(Y[:,[0,2]]*1.,k,seed=seed,minit='++')[1]
if __name__=='__main__':
 res={};rows=[];f=blocks();print('block sizes',np.bincount(f))
 for part in ['both','direction','shape']:
  for name in ['fixed','trend','parallel','point']:
   q=fit(name,al,part);H=np.array([loglike(name,fit(name,al[f!=k],part),al[f==k],part).sum() for k in range(8)]);res[part,name]=H
   row=dict(data=part,model=name,fit=loglike(name,q,al,part).sum(),hidden=H.sum(),aft=None,right=None,up=None)
   if name=='point':row.update(zip(['aft','right','up'],loc(q)))
   rows.append(row);print(part,name,'fit %.1f hidden %.1f'%(row['fit'],H.sum()),H.round(0),loc(q).round(2) if name=='point' else sph(*q[:2]).round(2) if name=='parallel' else '',q.round(2))
 with (out/'models.csv').open('w') as g:
  w=csv.DictWriter(g,rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
 for p in ['both','direction','shape']:
  d=res[p,'point']-res[p,'parallel'];print(p,'point-parallel',d.sum().round(1),'blocks better',(d>0).sum())
