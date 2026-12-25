"""Independently project template vertices along each fitted path and re-score every saved geometry."""
import csv,json,runpy
from pathlib import Path
import numpy as np,shapely as sh
d=runpy.run_path('scripts/profile-origin.py')
root=Path('evidence/profile-origin')
banks={}
for mode in ['shape','front']:
 names,meta,pp,*_=d['bank'](mode!='shape')
 banks[mode]={(v['type'],v.get('ratio'),v.get('tilt'),v.get('azimuth'),v['roll']):p for v,p in zip(meta,pp)}
def arr(r,names):return np.array([float(r[n]) for n in names.split()])
def num(u):return float(u) if u else None
widths=list(csv.DictReader(open('evidence/opening-shape/measurements.csv')))
caps=[]
for mode in ['front','fixed']:
 for k in d['ids']:
  rr=[float(r['width_'+mode+'_mm']) for r in widths if r['site']==k]
  assert len(rr)==12
  caps.append(dict(scale=mode,site=k,min_width=min(rr),max_width=max(rr),**{'all_below_'+str(mm):int(max(rr)<mm) for mm in (20,23,25,27,30)}))
d['tab']('widths',caps)
for folder in [root,root/'repeat']:
 def get(f):return list(csv.DictReader(open(folder/(f+'.csv'))))
 def key(r):return tuple(r[k] for k in ['mode','family','model','excluded'])
 fits={key(r):r for r in get('fits')}
 groups={k:[] for k in fits}
 for r in get('sites'):groups[key(r)].append(r)
 n=d['n'];x=d['x'];frames=d['frames'];solidity=[]
 for k,fit in fits.items():
  mode,family,model,held=k
  pose=d['poses']['front' if mode=='shape' else mode];R=pose[:,:3];R=R/np.linalg.norm(R[0])
  if model=='point':
   p=arr(fit,'aft right up')
   xyz=x@pose[:,:3].T+pose[:,3]
   assert abs(np.linalg.norm(p-xyz.mean(0))-float(fit['range_m']))<1e-6
   travel=(p-xyz)@R
  else:travel=np.tile(arr(fit,'dir_aft dir_right dir_up')@R,(len(x),1))
  travel=d['unit'](travel)
  assert len(groups[k])==17
  tt=[];score=[]
  for i,r in enumerate(groups[k]):
   assert r['site']==d['ids'][i]
   profile=banks['shape' if mode=='shape' else 'front'][r['type'],num(r['ratio']),num(r['tilt']),num(r['azimuth']),float(r['roll'])]
   # Rotate tangent plane into the transverse plane, then project along the path to the sheet.
   a=n[i];v=travel[i]*np.sign(a@travel[i]);w=np.cross(a,v)
   u=profile@frames[i]
   rotated=u+np.cross(w,u)+np.cross(w,np.cross(w,u))/(1+a@v)
   assert abs(rotated@v).max()<1e-6
   q=(rotated-(rotated@a)[:,None]*v/(a@v))@frames[i].T
   if mode=='shape':q=q/np.sqrt(sh.Polygon(q).area)
   P=sh.Polygon(q.round(10)).simplify(1e-9)
   if r['type']=='Bow13' and family=='9N314M' and held=='All' and model=='point':
    solidity.append(dict(mode=mode,site=r['site'],tilt=r['tilt'],azimuth=r['azimuth'],area_fraction_of_hull=P.area/P.convex_hull.area))
   for view,L in zip(d['views'],d['obs'][i]):
    Q=sh.Polygon(L/np.sqrt(sh.Polygon(L).area) if mode=='shape' else L*d['scale'][mode])
    val=P.intersection(Q).area/P.union(Q).area
    assert abs(val-float(r[view]))<1e-6
    (tt if view==held else score).append(val)
  assert abs(np.mean(score)-float(fit['train']))<1e-6
  if tt:assert abs(np.mean(tt)-float(fit['test']))<1e-6
 if folder==root:d['tab']('bow-projections',solidity)
 print(folder,len(fits)*17*3,'polygon overlaps verified')
