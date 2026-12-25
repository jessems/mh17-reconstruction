"""Read each small mark only where a photograph sees it well, then compare the models again.
WORK holds J007, J008, J009, J012, J014 and J015 -grey.png, and pits.npz from small-marks.py. N088 is the close view of the ring strip.
Run: python scripts/steep-view.py WORK N088.jpg"""
import sys,csv,io,contextlib,inspect
from pathlib import Path
WORK,N88=Path(sys.argv[1]),sys.argv[2];sys.path.insert(0,'scripts');sys.argv=['x',str(WORK)]
import numpy as np
out=Path('evidence/steep-view');out.mkdir(exist_ok=True);vs=['J007','J012','J015','J008','J009','J014'];new=vs[3:];store=WORK/'six.npz'
if not store.exists():
 import importlib,census as C
 m=importlib.import_module('small-marks');V,F,SN=m.V,m.F,m.SN;Z={}
 exec(compile(inspect.getsource(C.project).replace(' assert (a[...,2]>0).all()\n',''),'p','exec'),C.__dict__) # J008 stands so close that part of the panel is behind it
 src=inspect.getsource(m.marks).replace('inc<60','inc<72');assert 'inc<72' in src;exec(src,m.__dict__)
 for v in vs:
  q=np.array(C.cams[v]['M']);a=V@q[:,:3].T+q[:,3];ok=(a[:,2]>.12)&(np.hypot(a[:,0],a[:,1])<1.3*a[:,2]);n=np.cumsum(ok)-1
  m.V,m.SN,m.F=V[ok],SN[ok],n[F[ok[F].all(1)]]
  for k,b in m.marks(v).items():Z[v+'_'+k]=b
  print(v,len(Z[v+'_L']),flush=True)
 np.savez(store,**Z)
sys.argv=['x',str(WORK)];import spray as s
from spray import unit
P='direction';A=lambda:np.arange(len(s.X));MODELS=['fixed','parallel','trend','point'];rng=np.random.default_rng(2)
frozen={m:s.fit(m,A(),P) for m in MODELS} # the models already published, from J007, J012 and J015
Z=np.load(store);Z={k:Z[k] for k in Z.files if k[5:] in ('x','n','t','L','B','inc')}
def load(use,hi=90,rmin=1.,best=False):
 """Put one set of readings into the model code. best: when photographs share a mark, keep the squarest reading only."""
 c={k:[] for k in ['x','n','t','L','B','inc']};w=[]
 for v in use:
  a=Z[v+'_L']*Z[v+'_B'];k=(Z[v+'_inc']<hi)&(Z[v+'_L']/Z[v+'_B']>rmin)&(a>2)&(a<40)
  for q in c:c[q].append(Z[v+'_'+q][k])
  w+=[v]*int(k.sum())
 c={k:np.concatenate(v) for k,v in c.items()};w=np.array(w)
 if best:
  from scipy.spatial import cKDTree
  keep=np.ones(len(w),bool)
  for i,j in cKDTree(c['x']).query_pairs(.005,output_type='ndarray'):
   if w[i]!=w[j]:keep[i if c['inc'][i]>c['inc'][j] else j]=False
  c={k:v[keep] for k,v in c.items()};w=w[keep]
 s.X=c['x'];s.Y=s.X-s.x0;s.N=unit(c['n']);s.N*=-np.sign(s.N[:,1])[:,None];s.T=unit(c['t']-s.N*(c['t']*s.N).sum(1)[:,None]);s.R=np.log(c['L']/c['B']);s.U=unit(s.ref-s.N*(s.N@s.ref)[:,None]);s.Q=np.cross(s.N,s.U);s.Q*=np.sign(s.Q[:,2])[:,None];return w,c['inc']
ll=lambda m,q,i=None:s.loglike(m,q,A() if i is None else i,P)
def heading():return np.degrees(np.arctan2((s.T*s.Q).sum(1),(s.T*s.U).sum(1)))%180
def pred(m,q):
 if m in('fixed','trend'):return np.degrees(q[0]+s.Y[:,[0,2]]@(q[1:3]*(m=='trend')))%180
 d=unit(s.path(m,q,A()));u=unit(d-s.N*(d*s.N).sum(1)[:,None]);return np.degrees(np.arctan2((u*s.Q).sum(1),(u*s.U).sum(1)))%180
mean=lambda a:np.degrees(np.angle(np.exp(2j*np.radians(a)).mean()))/2%180
wrap=lambda a:(a+90)%180-90
def tab(n,r):
 with open(out/n,'w') as h:w=csv.DictWriter(h,r[0],lineterminator='\n');w.writeheader();w.writerows([{a:(round(float(b),2) if isinstance(b,(float,np.floating)) else b) for a,b in q.items()} for q in r])
if __name__=='__main__':
 rows=[];print('1. Models fixed earlier, scored on photographs')
 def score(name,sel=None):
  i=A() if sel is None else np.flatnonzero(sel);d=ll('point',frozen['point'],i)-ll('parallel',frozen['parallel'],i);b=s.kmeans2(s.Y[i][:,[0,2]],8,seed=3,minit='++')[1];h=np.array([d[b==k].sum() for k in range(8)]);lo,hi=np.percentile([h[rng.integers(0,8,8)].sum() for _ in range(2000)],[5,95])
  rows.append(dict(readings=name,marks=len(i),point_over_parallel=d.sum(),low=lo,high=hi,trend_over_parallel=(ll('trend',frozen['trend'],i)-ll('parallel',frozen['parallel'],i)).sum()));print('  ',{k:v if isinstance(v,(str,int)) else round(float(v),1) for k,v in rows[-1].items()},flush=True)
 w,inc=load(new);score('J008, J009 and J014 together')
 for v in new:score(v,w==v)
 for v in vs[:3]:
  w,inc=load([v]);score(f'{v} seen within 35 degrees of square',inc<35);score(f'{v} seen more steeply',inc>=35)
 tab('frozen.csv',rows)
 print('2. Cells, long marks seen within 35 degrees');w,inc=load(vs,35,1.8,True);t=heading();p={m:pred(m,frozen[m]) for m in MODELS};cells=[]
 for lo,hi in[(-.2,.35),(.35,.55),(.55,.75),(.75,1.1)]:
  for a in np.arange(2,3.4,.2):
   k=(s.X[:,0]>=a)&(s.X[:,0]<a+.2)&(s.X[:,2]>=lo)&(s.X[:,2]<hi)
   if k.sum()<15:continue
   o=mean(t[k]);e=np.std([wrap(mean(rng.choice(t[k],k.sum()))-o) for _ in range(300)]);cells.append(dict(aft=s.X[k,0].mean(),up=s.X[k,2].mean(),marks=int(k.sum()),observed=o,error=e,**{m:mean(p[m][k]) for m in MODELS},**{v:mean(t[k&(w==v)]) if (k&(w==v)).sum()>9 else '' for v in vs}))
 tab('cells.csv',cells);g=lambda k:np.array([c[k] for c in cells]);z=1/(g('error')**2+16);print('   cells',len(cells),{m:round(float(np.sqrt((wrap(g('observed')-g(m))**2*z).sum()/z.sum())),1) for m in MODELS},'observed %.0f-%.0f'%(g('observed').min(),g('observed').max()))
 sp=[[wrap(c[a]-c[b]) for a in vs for b in vs if a<b and c[a]!='' and c[b]!=''] for c in cells];sp=np.abs(sum(sp,[]));print('   photographs in one cell differ by median %.1f, max %.1f, pairs %d'%(np.median(sp),sp.max(),len(sp)))
 print('3. Refitted from well-seen marks, areas hidden in turn');import importlib.util
 sys.argv=['x',N88];q=importlib.util.spec_from_file_location('t','scripts/ring-strip-test.py');T=importlib.util.module_from_spec(q)
 with contextlib.redirect_stdout(io.StringIO()):q.loader.exec_module(T)
 fits=[]
 def refit(name,use,hi):
  load(use,hi,1.,True);f=s.blocks();r=dict(readings=name,limit=hi,marks=len(s.X))
  for m in MODELS:
   r['hidden_'+m]=sum(ll(m,s.fit(m,np.flatnonzero(f!=k),P),np.flatnonzero(f==k)).sum() for k in range(8))
  b=s.loc(s.fit('point',A(),P));c=s.fit('parallel',A(),P);r.update(aft=b[0],right=b[1],up=b[2],strip_miss_point=abs(T.dif(T.angle(T.n,b-T.x),T.obs)),strip_miss_parallel=abs(T.dif(T.angle(T.n,s.sph(*c[:2])),T.obs)));fits.append(r);print('  ',{k:v if isinstance(v,(str,int)) else round(float(v),2) for k,v in r.items()},flush=True)
 for h in(25,30,35,45):refit('All six',vs,h)
 for v in vs:refit('Without '+v,[u for u in vs if u!=v],35)
 refit('Only J008, J009, J014, J015',['J015']+new,45);refit('Only J008, J009, J014',new,72);tab('refits.csv',fits)
