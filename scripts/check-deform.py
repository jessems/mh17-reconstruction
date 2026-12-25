"""Audit the saved fits with an independent 3D ray projection and a second polygon clipping pass."""
import csv,runpy,numpy as np,shapely as sh
from pathlib import Path
d=runpy.run_path('scripts/profile-origin.py')
names,meta,pp,*_=d['bank'](True)
profiles={(v['type'],v.get('tilt'),v.get('azimuth'),v['roll']):p for v,p in zip(meta,pp)}
def arr(r,names):return np.array([float(r[n]) for n in names.split()])
def num(v):return float(v) if v else None
def rd(p):return list(csv.DictReader(p.open()))
ref={m:np.array([[sh.Polygon(q*s) for q in cc] for cc in d['obs']]) for m,s in d['scale'].items()}
for suffix in ['','repeat']:
 root=Path('evidence/deform')/suffix
 clean={(r['mode'],r['family'],r['model'],r['excluded']):r for r in rd(Path('evidence/profile-origin')/suffix/'fits.csv')}
 sites=iter(rd(root/'sites.csv'))
 fits=rd(root/'fits.csv');scores={}
 for fit in fits:
  mode,key,method,held,kind=(fit[t] for t in ['scale','family','model','excluded','kind'])
  k=float(fit['parameter'])
  tag=(mode,key,method,held)
  if kind=='clean':assert abs(float(fit['train'])-float(clean[tag]['train']))<1e-7
  M=d['poses'][mode];R=M[:,:3]/np.linalg.norm(M[0,:3])
  if method=='point':travel=(arr(fit,'aft right up')-(d['x']@M[:,:3].T+M[:,3]))@R
  else:travel=np.tile(arr(fit,'dir_aft dir_right dir_up')@R,(17,1))
  travel=d['unit'](travel);P=[];target=[]
  for i,(v,a,F) in enumerate(zip(travel,d['n'],d['frames'])):
   row=next(sites);assert row['site']==d['ids'][i] and row['kind']==kind and row['excluded']==held
   p=profiles[row['type'],num(row['tilt']),num(row['azimuth']),float(row['roll'])]
   v=v*np.sign(a@v);w=np.cross(a,v);u=p@F
   rot=u+np.cross(w,u)+np.cross(w,np.cross(w,u))/(1+a@v)
   q=(rot-(rot@a)[:,None]*v/(a@v))@F.T
   if kind=='visible':q*=k
   elif kind!='clean':
    axis=v@F.T;factor=1+k*(axis@axis);axis/=np.linalg.norm(axis)
    parallel=(q@axis)[:,None]*axis
    q=parallel*factor+(q-parallel)/(factor if kind=='redistribute' else 1.)
   P.append(sh.Polygon(q.round(10)).simplify(1e-9))
   target.append(arr(row,'J007 J012 J015'))
  pred=np.array(P)[:,None];Q=ref[mode]
  checks=sh.area(sh.intersection(pred,Q))/sh.area(sh.union(pred,Q))
  assert abs(checks-target).max()<1e-6,(fit,abs(checks-target).max(),np.unravel_index(abs(checks-target).argmax(),checks.shape),checks[0],target[0])
  train=checks[:,[j for j,v in enumerate(d['views']) if v!=held]].mean()
  assert abs(train-float(fit['train']))<1e-6
  if held!='All':assert abs(checks[:,d['views'].index(held)].mean()-float(fit['test']))<1e-6
  scores.setdefault(tag,[]).append(fit)
 assert next(sites,None) is None
 for r in rd(root/'selected.csv'):
  rows=scores[tuple(r[k] for k in ['scale','family','model','excluded'])]
  best=max((s for s in rows if s['kind'] in ['clean',r['trial']] or (r['trial']=='combined' and s['kind']!='visible')),key=lambda s:float(s['train']))
  assert all(r[t]==best[t] for t in ['kind','parameter','train','test'])
 print(root,len(fits)*51,'overlaps checked')
