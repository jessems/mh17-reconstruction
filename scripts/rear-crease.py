"""Is the July panel creased near its rear edge, and could the nearby point reach the marks there before that?
Run after steep-view.py: python scripts/rear-crease.py WORK N088.jpg"""
import sys,json,csv,importlib.util,io,contextlib
sys.path.insert(0,'scripts');q=importlib.util.spec_from_file_location('v','scripts/steep-view.py');v=importlib.util.module_from_spec(q);q.loader.exec_module(v);s,np=v.s,v.np
from pathlib import Path
from scipy.stats import spearmanr
v.out=Path('evidence/rear-crease');v.out.mkdir(exist_ok=True);unit=s.unit;P='direction';rng=np.random.default_rng(4)
M=np.array(json.load(open('evidence/panel-place/pose.json'))['measured']);place=lambda x:x@M[:,:3].T+M[:,3]
V=place(np.array(json.load(open('evidence/assembly/mesh.json'))['July panel']['vertices'])[:,:3])
def turn(n):return np.degrees(np.arctan2(-n[...,0],-n[...,1])),np.degrees(np.arcsin(n[...,2])) # towards the nose, and up
def plane(p,w):
 o=np.median(p,0);k=np.ones(len(p),bool)
 for _ in range(4):
  o=p[k].mean(0);n=np.linalg.svd(p[k]-o)[2][2];e=abs((p-o)@n);k=e<max(3*np.median(e[k])*1.48,.003)
 return n*-np.sign(n[1])
BINS=np.arange(2.70,3.31,.08)
def strip(p,lo=.05,hi=.60,half=.06):
 r=[]
 for a in BINS:
  k=(abs(p[:,0]-a)<half)&(p[:,2]>lo)&(p[:,2]<hi);r.append(turn(plane(p[k],.1))[0] if k.sum()>=12 else np.nan)
 return np.array(r)
# 1. The crease, from separate sets of measured points
J=json.load(open('evidence/aircraft/panel-points.json'));X=place(np.array([p[1:4] for p in J],float));ph=[{o[0] for o in p[9]} for p in J];half=rng.random(len(X))<.5
sets={'All points':np.ones(len(X),bool),'Random half':half,'Other half':~half,'Seen by J015':np.array(['J015' in h for h in ph]),'Not seen by J015':np.array(['J015' not in h for h in ph])}
rows=[]
for hname,lo,hi in[('whole height',.05,.6),('lower',.05,.32),('upper',.32,.6)]:
 for n,k in sets.items():
  if hname!='whole height' and n!='All points':continue
  r=strip(X[k],lo,hi);rows.append(dict(points=n+('' if hname=='whole height' else ', '+hname),number=int(k.sum()),**{'aft_%.2f'%a:b for a,b in zip(BINS,r)}));print(n,hname,k.sum(),r.round(0))
r=strip(V);rows.append(dict(points='Joined surface',number=len(V),**{'aft_%.2f'%a:b for a,b in zip(BINS,r)}));print('mesh',r.round(0));v.tab('crease.csv',rows)
# 2. Three guesses at the surface before the crease
B=(2.94,9.) # part of the panel to restore
def quad(k):
 f=lambda p:np.c_[np.ones(len(p)),(p[:,0]-2.7),(p[:,2]-.4),(p[:,0]-2.7)**2,(p[:,0]-2.7)*(p[:,2]-.4),(p[:,2]-.4)**2];c=np.linalg.lstsq(f(V[k]),V[k,1],rcond=None)[0]
 def n(p):a,b=p[:,0]-2.7,p[:,2]-.4;return unit(np.c_[c[1]+2*c[3]*a+c[4]*b,-np.ones(len(p)),c[2]+c[4]*a+2*c[5]*b])
 return n
prof=np.array([[(x-356.8)*62.94/541.4,(1006.4-(a+b)/2)/8.6,(b-a)/17.2,w*3.1/27.4] for x,a,b,w in json.load(open('src/airframe.json'))['profile']])
def drawing(p):
 def half(a,z):
  c,h,w=[np.interp(a,prof[:,0],prof[:,i]) for i in(1,2,3)];return -w*np.sqrt(np.clip(1-((z-c)/h)**2,1e-4,1))
 e=.12;return unit(np.c_[(half(p[:,0]+e,p[:,2])-half(p[:,0]-e,p[:,2]))/(2*e),-np.ones(len(p)),(half(p[:,0],p[:,2]+e)-half(p[:,0],p[:,2]-e))/(2*e)])
smooth={'Smooth curve through the whole panel':quad((V[:,0]<2.94)|(V[:,0]>3.12)),'Smooth curve from the front part only':quad(V[:,0]<2.94),'Maker\'s outline drawing':drawing}
t=np.c_[BINS,np.zeros(len(BINS)),np.full(len(BINS),.35)]
for k,f in smooth.items():print(k,'outward direction turned to nose',turn(f(t))[0].round(0),'up',turn(f(t))[1].round(0))
def rot(a,b,x):
 """Turn x by the smallest rotation taking a to b, row by row."""
 c=(a*b).sum(1)[:,None];w=np.cross(a,b);return x*c+np.cross(w,x)+w*((w*x).sum(1)/(1+c[:,0]))[:,None]
def reframe(n,t):
 s.N[:]=n;s.T[:]=unit(t-n*(t*n).sum(1)[:,None]);s.U[:]=unit(s.ref-n*(n@s.ref)[:,None]);s.Q[:]=np.cross(n,s.U);s.Q*=np.sign(s.Q[:,2])[:,None]
sys.argv=['x',v.N88];q=importlib.util.spec_from_file_location('t','scripts/ring-strip-test.py');T=importlib.util.module_from_spec(q)
with contextlib.redirect_stdout(io.StringIO()):q.loader.exec_module(T)
out=[]
def run(name,change):
 """change(n,x) gives the new outward direction of marks on the rear part."""
 v.load(v.vs,35,1.,True);rear=(s.X[:,0]>=B[0])&(s.X[:,0]<B[1]);n0=s.N.copy();t0=s.T.copy();n=n0.copy();n[rear]=change(n0[rear],s.X[rear]);reframe(n,rot(n0,n,t0));f=s.blocks();r=dict(surface=name,rear_marks=int(rear.sum()))
 tot={m:0 for m in v.MODELS};pen=0;away=0;rr={m:0 for m in v.MODELS}
 for k in range(8):
  i,j=np.flatnonzero(f==k),np.flatnonzero(f!=k)
  for m in v.MODELS:
   g=s.fit(m,j,P);l=v.ll(m,g,i)
   if m=='point':c=(unit(s.path('point',g,i))*s.N[i]).sum(1);p=-200*np.minimum(c-.05,0)**2;l=l-p;pen+=p.sum();away+=int((c<0).sum())
   tot[m]+=l.sum();rr[m]+=l[rear[i]].sum()
 g=s.fit('point',v.A(),P);p=s.loc(g);pub=s.loc(v.frozen['point']);sq=lambda p:np.degrees(np.arccos((unit(p-s.X)*s.N).sum(1)))
 band=(s.X[:,0]>2.96)&(s.X[:,0]<3.11)&(s.X[:,2]<.6)
 r.update({'hidden_'+m:x for m,x in tot.items()},facing_away_when_hidden=away,facing_away_penalty=pen,**{'rear_'+m:x for m,x in rr.items()},band_marks=int(band.sum()),band_from_square_published=np.median(sq(pub)[band]),band_from_square_refit=np.median(sq(p)[band]),aft=p[0],right=p[1],up=p[2],strip_miss=abs(T.dif(T.angle(T.n,p-T.x),T.obs)))
 out.append(r);print({k:x if isinstance(x,(str,int)) else round(float(x),1 if abs(x)>5 else 2) for k,x in r.items()},flush=True)
run('As measured',lambda n,x:n)
for k,f in smooth.items():run(k,lambda n,x,f=f:f(x))
f=smooth['Smooth curve through the whole panel']
run('Control: bent as far the wrong way',lambda n,x:rot(f(x),n,n))
v.tab('surfaces.csv',out)
