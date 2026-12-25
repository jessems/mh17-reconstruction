"""How far do repeat tracings move the results? Run after retrace.py collect.

agree  compare outlines in the plane of the sheet
bearings  repeat the direction test with each reading's long axes
fit    rerun the origin and shape comparison on every reading (slow; --measured uses the size from PANEL-SCALE.md)
stats  put error ranges on the shape scores
"""
import sys,json,csv,importlib.util,ctypes,subprocess,tempfile,time
from pathlib import Path
import numpy as np
from shapely.geometry import Polygon
sys.path.insert(0,'scripts')
cmd=sys.argv[1];args=sys.argv[2:];sys.argv=sys.argv[:1]+[a for a in args if a=='--measured']
import prediction as P
from census import ray
out=Path('evidence/retrace');data=json.loads((out/'readings.json').read_text())
ids,views,x=P.ids,P.views,P.x;MM=1000*P.norm(P.mat[0,:3])
normal=P.original()[0]
basis=np.array(P.read('evidence/trace/model')['basis'])
E1=P.unit(basis[:,0]-normal*(normal@basis[:,0])[:,None]);E2=P.unit(np.cross(normal,E1));E2[E2@basis[:,1]<0]*=-1
F=np.stack([E1,E2],axis=1)
def rays(reader):
 if reader=='earlier':return [list(p) for p in P.polygons()]
 r=data['readers'][reader]
 return [[ray(v,(np.array(r[k][v]['outline'])+.5)/2.25) for v in views] for k in ids]
def flat(reader):
 """Outlines in nominal millimetres on each opening's own sheet plane, not centred."""
 return [[(o-c+d*(((c-o)@n)/(d@n))[:,None])@f.T*MM for o,d in ps] for c,n,f,ps in zip(x,normal,F,rays(reader))]
def iou(a,b):
 a,b=Polygon(a).buffer(0),Polygon(b).buffer(0);return a.intersection(b).area/a.union(b).area
def shape(q):
 p=Polygon(q);h=np.array(p.convex_hull.exterior.coords)
 d=P.norm(h[:,None]-h).max();e=P.unit(np.diff(h,axis=0));w=np.ptp(h@np.stack([-e[:,1],e[:,0]]),axis=0).min()
 # Second moments of area by triangulating about the centroid.
 c=np.array(p.centroid.coords[0]);a=np.array(p.exterior.coords)[:-1]-c;b=np.roll(a,-1,0);cr=a[:,0]*b[:,1]-a[:,1]*b[:,0]
 M=sum(k*(np.outer(u,u)+np.outer(v,v)+np.outer(u+v,u+v)) for k,u,v in zip(cr,a,b))/24
 _,V=np.linalg.eigh(M*np.sign(cr.sum()))
 return dict(area=p.area,span=d,width=w,axis=np.degrees(np.arctan2(V[1,1],V[0,1]))%180)
turn=lambda a,b:min(abs(a-b)%180,180-abs(a-b)%180)
def table(name,rows):
 with (out/(name+'.csv')).open('w') as f:
  w=csv.DictWriter(f,rows[0],lineterminator='\n');w.writeheader()
  w.writerows([{k:round(v,5) if isinstance(v,(float,np.floating)) else v for k,v in r.items()} for r in rows])
READERS=['earlier']+list(data['readers'])
def agree():
 rows=[];Q={r:flat(r) for r in READERS}
 for i,k in enumerate(ids):
  for j,v in enumerate(views):
   S={r:shape(Q[r][i][j]) for r in READERS}
   for a in range(3):
    for b in range(a+1,3):
     A,B=READERS[a],READERS[b]
     rows.append(dict(site=k,view=v,first=A,second=B,overlap=iou(Q[A][i][j],Q[B][i][j]),area_ratio=S[B]['area']/S[A]['area'],span_ratio=S[B]['span']/S[A]['span'],width_ratio=S[B]['width']/S[A]['width'],axis_deg=turn(S[A]['axis'],S[B]['axis'])))
 table('agreement',rows)
 syn=[]
 for key,t in data['truth'].items():
  s,v=key.split('-');T=shape(t)
  for r in READERS[1:]:
   q=data['readers'][r][s][v]['outline'];S=shape(q)
   syn.append(dict(reader=r,site=s,view=v,overlap=iou(q,t),area_ratio=S['area']/T['area'],span_ratio=S['span']/T['span'],width_ratio=S['width']/T['width'],axis_deg=turn(S['axis'],T['axis'])))
 table('synthetic',syn)
 sh=[dict(reader=r,site=k,view=v,**shape(Q[r][i][j])) for r in READERS for i,k in enumerate(ids) for j,v in enumerate(views)]
 table('shapes',sh)
 def show(l,rr):print(f'{l:22}',{f:np.round(np.percentile([r[f] for r in rr],[10,50,90]),3).tolist() for f in ['overlap','area_ratio','width_ratio','axis_deg']})
 for a,b in [(0,1),(0,2),(1,2)]:show(READERS[a]+' '+READERS[b],[r for r in rows if (r['first'],r['second'])==(READERS[a],READERS[b])])
 for r in READERS[1:]:show('synthetic '+r,[s for s in syn if s['reader']==r])
 for r in READERS:
  print(r,'overlap between views',round(np.mean([iou(Q[r][i][a]-np.array(Polygon(Q[r][i][a]).centroid.coords[0]),Q[r][i][b]-np.array(Polygon(Q[r][i][b]).centroid.coords[0])) for i in range(17) for a,b in [(0,1),(0,2),(1,2)]]),3),
   'width median/max mm',np.round(np.percentile([s['width'] for s in sh if s['reader']==r],[50,100]),1),'axis spread',round(np.median([max(turn(shape(Q[r][i][a])['axis'],shape(Q[r][i][b])['axis']) for a,b in [(0,1),(0,2),(1,2)]) for i in range(17)]),1))
FAM=['9N314M','9N314','3 boxes','3 disks','Square8','Box13','20mm','23mm','25mm','27mm','30mm']
def fit():
 reader,seed=args[0],int(args[1])
 spec=importlib.util.spec_from_file_location('po','scripts/profile-origin.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
 m.repeat=bool(seed)
 if reader!='earlier':
  m.obs=[[m.center(q/MM) for q in a] for a in flat(reader)];m.obsArea=np.array([[m.area(q) for q in a] for a in m.obs])
 tmp=tempfile.TemporaryDirectory();so=tmp.name+'/p.so'
 subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','scripts/profile-search.cpp','-o',so],check=True)
 lib=ctypes.CDLL(so);lib.search_profiles.restype=None
 L=m.lookups();bank=m.bank(True);src=m.trials();rows=[];t=time.time()
 import shapely as sh
 measured='--measured' in args
 for mode in ['measured'] if measured else ['front','fixedScale']:
  m.ref={mode:np.array([[sh.Polygon(q*m.scale[mode]) for q in c] for c in m.obs])}
  S=m.scores(src,L,{mode:bank},lib)
  for fam in FAM:
   for fold,v in enumerate(views):
    base,_=m.screen(mode,bank,S[mode],fam,fold)
    for par in [False,True]:
     s,ov,*_=m.refine(mode,fam,bank,src,base,fold,par,L,lib)
     rows+=[dict(reader=reader,seed=seed,scale=mode,family=fam,model='parallel' if par else 'point',held=v,site=k,score=ov[i,fold]) for i,k in enumerate(ids)]
   print(reader,seed,mode,fam,round(time.time()-t),round(100*np.mean([r['score'] for r in rows[-102:] if r['model']=='point']),2),flush=True)
 if measured:Path('evidence/panel-scale/fits').mkdir(exist_ok=True)
 (out/'fits').mkdir(exist_ok=True);table(f'../panel-scale/fits/{reader}-{seed}' if measured else f'fits/{reader}-{seed}',rows)
def stats():
 rr=[r for f in sorted((out/'fits').glob('*.csv')) for r in csv.DictReader(f.open())]
 seeds=['0','1'];A={}
 for r in rr:A.setdefault((r['scale'],r['family'],r['model']),np.full((3,2,17,3),np.nan))[READERS.index(r['reader']),int(r['seed']),ids.index(r['site']),views.index(r['held'])]=float(r['score'])
 assert all(np.isfinite(a).all() for a in A.values())
 rng=np.random.default_rng(1);N=4000;groups=list(P.zones.values());gi=[[ids.index(k) for k in g] for g in groups]
 # Resample whole neighbourhoods of openings, then readers and search seeds.
 picks=[np.concatenate([gi[g] for g in rng.integers(0,5,5)]) for _ in range(N)];rd=rng.integers(0,3,(N,3));sd=rng.integers(0,2,(N,3))
 def boot(a):
  b=a.mean(-1);return np.array([b[r[:,None],s[:,None],p].mean() for r,s,p in zip(rd,sd,picks)])
 rows=[]
 for (sc,f,mo),a in A.items():
  by=a.mean((1,2,3));q=np.percentile(boot(a),[2.5,97.5]);ref=A[sc,'9N314M',mo]
  d=np.percentile(boot(a-ref),[2.5,97.5])
  rows.append(dict(scale=sc,family=f,model=mo,score=a.mean(),low=q[0],high=q[1],**{r:by[i] for i,r in enumerate(READERS)},seed_range=np.ptp(a.mean((2,3)),axis=1).max(),minus_9N314M=(a-ref).mean(),diff_low=d[0],diff_high=d[1]))
 table('scores',rows)
 for r in rows:
  if r['model']=='point':print(r['scale'],r['family'],*[round(100*r[k],1) for k in ['score','low','high']+READERS+['seed_range','minus_9N314M','diff_low','diff_high']])
def bearings():
 """Repeat the 17-opening direction test, leaving out one neighbourhood at a time, with each reading's long axes."""
 rows=[]
 for r in READERS:
  Q=flat(r);t=np.radians([[shape(q)['axis'] for q in a] for a in Q])
  a=np.cos(t)[...,None]*E1[:,None]+np.sin(t)[...,None]*E2[:,None]
  fits,_,site=P.run(r,normal,a)
  for m in ['point','parallel']:
   p=fits['All'][m]['p'];b=P.body(p) if p is not None else [np.nan]*3
   rows.append(dict(reader=r,model=m,train_deg=fits['All'][m]['mae'],held_deg=np.mean([q['mae'] for q in site if q['excluded']!='none' and q['model']==m]),aft=b[0],starboard=b[1],up=b[2]))
   print(*[v if isinstance(v,str) else round(float(v),2) for v in rows[-1].values()])
 table('bearings',rows)
{'agree':agree,'fit':fit,'stats':stats,'bearings':bearings}[cmd]()
