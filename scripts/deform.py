"""Cross-view stress tests for contour distortion. These are kinematic proxies, not measured strain."""
import sys,runpy,ctypes,tempfile,subprocess,json,csv,time
import numpy as np,shapely as sh
from pathlib import Path
base=runpy.run_path('scripts/profile-origin.py')
ids,views,x,ctr,poses,scale,obs,frames=[base[k] for k in ('ids','views','x','ctr','poses','scale','obs','frames')]
repeat=base['repeat']
root=Path('evidence/deform')
out=root/('repeat' if repeat else '.');out.mkdir(exist_ok=True,parents=True)
families=['9N314M','9N314','3 boxes','3 disks','Bow13','Box13','20mm','23mm','25mm','27mm','30mm']
rules=[('clean',0.)]+[(r,k) for r in ('extend','redistribute') for k in (.25,.5,1.)]+[('visible',k) for k in (.85,.7,.55,.4)]
def table(key,rows):
 with (out/(key+'.csv')).open('w') as fp:
  w=csv.DictWriter(fp,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
def write(k,obj):
 (out/(k+'.json')).write_text(json.dumps(obj,default=lambda a:a.round(7).tolist(),allow_nan=False,separators=(',',':')))
def law(kind,k):
 def transform(src):
  inv,c=base['transforms'](src)
  if kind=='clean':return inv,c
  if kind=='visible':return inv/k,c/k**2
  d=base['unit'](src[:,None,:3]-(x-ctr)*src[:,None,3:])
  a=np.einsum('bik,ijk->bij',d,frames)
  aa=a[...,None]*a[...,None,:];u=1+k*np.sum(a*a,-1)
  # The extra in-plane deformation uses the projected direction, fading at normal incidence.
  if kind=='extend':
   comp=np.eye(2)-aa*(k/u)[...,None,None]
   return inv@comp,c/u
  assert kind=='redistribute'
  comp=u[...,None,None]*np.eye(2)-aa*(k*(u+1)/u)[...,None,None]
  return inv@comp,c
 return transform
def width_check():
 rows=[]
 for row in csv.DictReader(open('evidence/profile-origin/widths.csv')):
  w=float(row['max_width'])
  for mm in [20,23,25,27,30]:
   ratio=min(w/mm,1.)
   # A strip centred on a disk maximises intersection at fixed strip width.
   frac=2/np.pi*(np.arcsin(ratio)+ratio*np.sqrt(1.-ratio**2))
   rows.append(dict(scale=row['scale'],site=row['site'],diameter_mm=mm,widest_min_width_mm=w,min_missing_width_mm=max(mm-w,0.),min_missing_disk_fraction=max(0.,1-frac)))
 table('strip-bounds',rows)
def solve():
 ref={mode:np.array([[sh.Polygon(q*scale[mode]) for q in cc] for cc in obs]) for mode in poses}
 temp=tempfile.TemporaryDirectory();path=temp.name+'/profile.so'
 subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','scripts/profile-search.cpp','-o',path],check=True)
 lib=ctypes.CDLL(path);lib.search_profiles.restype=None
 L=base['lookups']();bank=base['bank'](True);src=base['trials']()
 tic=time.time();fits=[];sites=[];best={}
 for kind,k in rules:
  transform=law(kind,k)
  S=base['scores'](src,L,{m:bank for m in poses},lib,transform)
  for m,M in poses.items():
   for key in families:
    for fold,held in enumerate(views+['All']):
     sc,_=base['screen'](m,bank,S[m],key,fold)
     for par in [False,True]:
      method='parallel' if par else 'point'
      v,iou,pred,settings,approx=base['refine'](m,key,bank,src,sc,fold,par,L,lib,transform,ref)
      tr=iou[:,[j for j in range(3) if j!=fold]].mean()
      te=None if fold==3 else iou[:,fold].mean()
      p=None if par else M[:,:3]@(ctr+v[:3]/v[3])+M[:,3]
      D=base['unit'](M[:,:3]@v[:3]);dist=None if par else scale[m]/1000/v[3]
      fits.append(dict(scale=m,family=key,model=method,excluded=held,kind=kind,parameter=k,train=tr,test=te,range_m=dist,aft=None if par else p[0],right=None if par else p[1],up=None if par else p[2],dir_aft=D[0],dir_right=D[1],dir_up=D[2]))
      for i,site in enumerate(ids):
       sites.append(dict(scale=m,family=key,model=method,excluded=held,kind=kind,parameter=k,site=site,J007=iou[i,0],J012=iou[i,1],J015=iou[i,2],**{a:settings[i].get(a) for a in ['type','tilt','azimuth','roll','waist']}))
      for choice in ['clean','extend','redistribute','visible','combined']:
       if not (kind=='clean' or choice==kind or (choice=='combined' and kind!='visible')):continue
       name=(m,key,method,held,choice)
       if name not in best or best[name]['train']<tr:
        best[name]=dict(train=tr,test=te,kind=kind,parameter=k,range=dist,p=p,d=D,poly=pred,settings=settings,iou=iou)
  print(kind,k,round(time.time()-tic,2),flush=True)
 table('fits',fits);table('sites',sites)
 stats=[];selected=[];payload={}
 for m in poses:
  payload[m]={}
  for key in families:
   payload[m][key]={}
   for method in ['point','parallel']:
    pack=payload[m][key][method]={}
    for choice in ['clean','extend','redistribute','visible','combined']:
     records=[best[m,key,method,held,choice] for held in views+['All']]
     for held,r in zip(views+['All'],records):
      selected.append(dict(scale=m,family=key,model=method,trial=choice,excluded=held,**{a:r[a] for a in ['kind','parameter','range','train','test']}))
     full=records[-1]
     scores=np.array([r['iou'][:,j] for j,r in enumerate(records[:3])]).T
     stats.append(dict(scale=m,family=key,model=method,trial=choice,overlap=scores.mean(),all_views_range_m=full['range'],all_views_rule=full['kind'],parameter=full['parameter']))
     pack[choice]=dict(scores=scores,**{k:full[k] for k in ['kind','parameter','p','d','range','settings','poly','iou']},folds=[dict(p=r['p'],range=r['range'],kind=r['kind'],parameter=r['parameter'],poly=r['poly'],settings=r['settings']) for r in records[:3]])
 table('summary',stats);table('selected',selected)
 if not repeat:write('model',dict(results=payload,obs=obs,ids=ids,views=views,x=x,scale=scale,poses=poses))
if __name__=='__main__':
 width_check();solve()
