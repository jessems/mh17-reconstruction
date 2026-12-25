"""Fit an origin, common profile and individual rotations. Run from the repository root."""
import runpy,ctypes,tempfile,subprocess,sys
from prediction import np,read,Path,json,csv,ids,x,views,original,polygons,unit,zones,norm
from scipy.stats import qmc
import shapely as sh
from functools import lru_cache
repeat='--repeat' in sys.argv
out=Path('evidence/profile-origin')/('repeat' if repeat else '.');out.mkdir(exist_ok=True)
profile=runpy.run_path('scripts/outline-fit.py')['profile']
basis=np.array(read('evidence/trace/model')['basis'])
poses={k:np.array(m) for k,m in read('evidence/assembly/registration').items() if k in ['front','fixedScale']}
if '--measured' in sys.argv:poses['measured']=np.array(read('evidence/panel-place/pose')['measured']) # see PANEL-PLACE.md
scale={k:1000*norm(m[0,:3]) for k,m in poses.items()}
ctr=x.mean(0);n=original()[0];e=unit(basis[:,0]-n*(n@basis[:,0])[:,None]);f=unit(np.cross(n,e))
f[f@basis[:,1]<0]*=-1
frames=np.stack([e,f],axis=1)
def area(p):
 return abs(np.sum(p[...,0]*np.roll(p[...,1],1,axis=-1)-p[...,1]*np.roll(p[...,0],1,axis=-1),axis=-1))*.5
def center(q):
 a=sh.Polygon(q);assert a.is_valid
 return q-np.array(a.centroid.coords)[0]
obs=[[center((o-c+r*((c-o)@nn/(r@nn))[:,None])@F.T) for o,r in ps] for c,nn,F,ps in zip(x,n,frames,polygons())]
def tab(key,rows):
 with (out/(key+'.csv')).open('w') as fp:
  w=csv.DictWriter(fp,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
def write(key,obj):
 (out/(key+'.json')).write_text(json.dumps(obj,default=lambda a:a.round(6).tolist(),allow_nan=False,separators=(',',':')))
def prism(name,w=.55):
 # Each silhouette is the parallel projection of a solid onto the plane perpendicular to travel.
 a,b,h={'Square8':(8,8,5),'Filler6':(6,6,8.2),'Bow13':(13,13,8),'Box13':(13,13,8)}[name]
 waist=name=='Bow13'
 if waist:face=np.array([[-1,-1],[0,-w],[1,-1],[1,1],[0,w],[-1,1]])*[a/2,b/2]
 else:face=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*[a/2,b/2]
 # Split a waisted solid into two convex prisms for the union of their shadows.
 parts=[face[[0,1,4,5]],face[[1,2,3,4]]] if waist else [face]
 for tilt in [0,30,60,90]:
  for az in ([0] if not tilt else ([0,45,90,135] if waist else [0,45])):
   t,u=np.radians([tilt,az]);m=np.array([[np.cos(t)*np.cos(u),np.cos(t)*np.sin(u),-np.sin(t)],[-np.sin(u),np.cos(u),0]])
   pp=[]
   for q in parts:
    corners=np.vstack([np.c_[q,np.full(len(q),z)] for z in [-h/2,h/2]])
    pp.append(sh.MultiPoint(corners@m.T).convex_hull)
   poly=sh.union_all(pp)
   assert poly.geom_type=='Polygon' and not poly.interiors
   yield center(np.array(poly.exterior.coords)[:-1]),dict(tilt=tilt,azimuth=az,waist=w if waist else None)
K=48
theta=(np.arange(K)+.371)*2*np.pi/K
directions=np.stack([np.cos(theta),np.sin(theta)],axis=1)
def radial(q):
 # Integrate signed triangles about the centroid. Retain total area per ray even on non-star rims.
 a,b=q.T;da=np.roll(a,-1)-a;db=np.roll(b,-1)-b
 den=directions[:,0,None]*db-directions[:,1,None]*da
 den=np.where(abs(den)<1e-14,1e-14,den)
 r=(a*db-b*da)/den
 u=(directions[:,1,None]*a-directions[:,0,None]*b)/den
 return abs(np.sum(np.where((r>0)&(u>=0)&(u<1),np.sign(den)*r*r,0),axis=1))
def bank(physical):
 labels=[];meta=[];pp=[];ofs=[]
 def group(name,r=None):
  labels.append((name,r));ofs.append(len(pp))
 def add(q,d={},span=180):
  if not physical:q=q/np.sqrt(area(q))
  for roll in np.arange(0,span,360/K):
   t=np.radians(roll);c,s=np.cos(t),np.sin(t)
   pp.append(q@np.array([[c,s],[-s,c]]))
   meta.append(dict(**d,roll=float(roll),type=labels[-1][0]))
 for name in ['Square8','Filler6','Box13','Bow13','Bow35','Bow75']:
  group(name)
  for q,d in prism('Bow13' if name.startswith('Bow') else name,{'Bow35':.35,'Bow75':.75}.get(name,.55)):add(q,d)
 if physical:
  for side in [6,8,13]:
   group('disk'+str(side))
   add(profile('Circle',1.)*side,span=1)
  for mm in [20,23,25,27,30]:
   t=np.arange(96)*2*np.pi/96;group(str(mm)+'mm')
   add(mm/2*np.stack([np.cos(t),np.sin(t)],axis=1),span=1)
 else:
  for name in ['Circle','Square','Ellipse','Capsule','Rectangle','Diamond','Triangle','Taper','Waisted']:
   rr=[1.] if name in ['Circle','Square'] else [1.,1.5,2.,2.5,3.,3.5,4.]
   if name in ['Triangle','Taper','Waisted']:rr=[1/val for val in rr[:0:-1]]+rr
   for r in rr:
    group(name,r);add(profile(name,r),dict(ratio=r),1 if name=='Circle' else 360 if name in ['Triangle','Taper'] else 180)
 ofs.append(len(pp));assert len(pp)<32767
 groups={k:[i for i,(a,b) in enumerate(labels) if k==a] for k,r in labels}
 for k,elems in [('9N314M',['Square8','Filler6','Bow13']),('9N314',['Square8','Box13']),('3 boxes',['Square8','Filler6','Box13'])]:
  groups[k]=[groups[nm][0] for nm in elems]
 sig=np.array([radial(p) for p in pp]);ar=np.array([area(p) for p in pp])
 sig*=ar[:,None]/sig.sum(1,keepdims=True)
 if physical:
  groups['3 disks']=[groups['disk'+str(a)][0] for a in [6,8,13]]
  for k in ['Bow35','Bow75']:groups['Mix'+k[3:]]=[groups[v][0] for v in ['Square8','Filler6',k]]
 return labels,meta,pp,np.int32(ofs),np.float32(sig),np.float32(ar),groups
def transforms(src):
 # Source as unit direction from panel centre plus inverse range in local units (zero = parallel).
 d=unit(src[:,None,:3]-(x-ctr)*src[:,None,3:])
 c=np.maximum(abs((d*n).sum(-1)),1e-8)
 a=np.einsum('bik,ijk->bij',d,frames)
 inv=np.eye(2)-a[...,None]*a[...,None,:]/(1+c[...,None,None])
 return inv,c
# Compute deprojected radial descriptors by sampling the outlines in their original 2-D coordinates.
def lookups():
 global directions
 old=directions
 t=np.arange(4096)*np.pi/2048;directions=np.stack([np.cos(t),np.sin(t)],axis=1)
 result=np.array([[radial(q) for q in a] for a in obs]);directions=old
 return result
obsArea=np.array([[area(q) for q in a] for a in obs])
def descriptors(src,L,transform=transforms):
 inv,c=transform(src)
 dirs=directions@np.linalg.inv(inv)
 idx=np.rint(np.arctan2(dirs[...,1],dirs[...,0])*2048/np.pi).astype(int)%4096
 z=L[np.arange(len(x))[None,:,None,None],np.arange(3)[None,None,:,None],idx[:,:,None,:]]/np.sum(dirs**2,-1)[:,:,None,:]
 return z/z.sum(-1,keepdims=True),obsArea*c[:,:,None]
def trials():
 z=qmc.Sobol(3,scramble=True,seed=170715 if repeat else 170714).random_base2(11)
 def sphere(z):
  a=2*np.pi*z[:,0];b=2*z[:,1]-1;r=np.sqrt(1-b*b)
  return np.stack([np.cos(a)*r,np.sin(a)*r,b],axis=1)
 # Uniform in solid angle, log-spaced ranges in frontal nominal metres.
 return np.vstack([np.c_[sphere(z),scale['front']/(1000*.08*1000**z[:,2])],np.c_[sphere(z[:512]),np.zeros(512)]])
def scores(src,L,banks,lib,transform=transforms):
 result={}
 for mode,(labels,meta,pp,ofs,sig,ar,groups) in banks.items():
  result[mode]=(np.empty((len(src),len(ids),len(labels),4),np.float32),np.empty((len(src),len(ids),len(labels),4),np.int16))
 for ii in range(0,len(src),128):
  sl=slice(ii,ii+128);d,a=descriptors(src[sl],L,transform)
  for mode,(labels,meta,pp,ofs,sig,ar,groups) in banks.items():
   aa=np.ones_like(a) if mode=='shape' else a*scale[mode]**2
   arrs=[ofs,sig,ar,np.ascontiguousarray(d*aa[...,None],dtype='f'),np.ascontiguousarray(aa,dtype='f'),*[j[sl] for j in result[mode]]]
   assert all(z.flags.c_contiguous for z in arrs)
   lib.search_profiles(len(d)*len(x),len(labels),*[ctypes.c_void_p(z.ctypes.data) for z in arrs])
 return result
def screen(mode,bank,S,group,fold):
 labels,meta,pp,ofs,sig,ar,groups=bank
 a,ix=S;gg=groups[group]
 sub=a[:,:,:,fold][:,:,gg]
 if group in ['9N314M','9N314','3 boxes','3 disks','Mix35','Mix75']:
  best=np.argmax(sub,axis=-1)
  return sub.max(-1).mean(1),np.take(gg,best)
 best=sub.mean(1).argmax(1)
 return np.take_along_axis(sub.mean(1),best[:,None],1)[:,0],np.broadcast_to(np.take(gg,best)[:,None],(len(a),len(ids)))
def run():
 import time
 temp=tempfile.TemporaryDirectory()
 path=temp.name+'/profile.so'
 subprocess.run(['g++','-O3','-march=native','-ffast-math','-fopenmp','-shared','-fPIC','scripts/profile-search.cpp','-o',path],check=True)
 lib=ctypes.CDLL(path);lib.search_profiles.restype=None
 L=lookups();bank0=bank(False);bank1=bank(True)
 banks={'shape':bank0,'front':bank1,'fixedScale':bank1}
 src=trials();tic=time.time()
 S=scores(src,L,banks,lib)
 print('initial seconds',time.time()-tic,flush=True)
 report(src,S,banks,L,lib)
def subset(bank,key):
 labels,meta,pp,ofs,sig,ar,groups=bank
 ii=groups[key]
 ix=np.concatenate([np.arange(ofs[j],ofs[j+1]) for j in ii])
 return ([labels[j] for j in ii],[meta[j] for j in ix],[pp[j] for j in ix],np.int32(np.r_[0,np.cumsum([ofs[j+1]-ofs[j] for j in ii])]),sig[ix],ar[ix],{key:list(range(len(ii)))})
def exact(s,mode,P,transform=transforms,reference=None):
 if reference is None:reference=ref
 inv,c=transform(s);M=np.linalg.inv(inv)
 if mode=='shape':M*=np.sqrt(c[...,None,None])
 pred=[[p@a for p,a in zip(row,T)] for row,T in zip(P,M)]
 # Edge-on prism projections may contain vertices one floating-point step apart.
 # Remove those redundant edges before clipping, preserving all resolved geometry.
 candidates=sh.simplify(np.array([sh.Polygon(p.round(10)) for row in pred for p in row]),1e-9).reshape(len(s),len(x),1)
 assert sh.is_valid(candidates).all()
 intr=sh.area(sh.intersection(candidates,reference[mode]))
 return intr/(sh.area(candidates)+sh.area(reference[mode])-intr),pred
def refine(mode,key,bank,src,base,fold,par,L,lib,transform=transforms,reference=None):
 # Work on just this profile family. Include the best starting point in every refinement.
 sub=subset(bank,key)
 order=np.flatnonzero((src[:,3]==0)==par)
 order=order[np.argsort(-base[order])[:5]]
 seeds=src[order]
 rng=np.random.default_rng(20261222+fold+int(repeat)*43)
 for step in [.085,.026,.008]:
  size=44
  v=seeds[np.arange(size)%len(seeds)].copy()
  v[:,:3]=unit(v[:,:3]+step*rng.normal(size=(size,3)))
  if not par:v[:,3]=np.clip(v[:,3]*np.exp(4*step*rng.normal(size=size)),scale['front']/80000,scale['front']/80)
  test=np.vstack([seeds,v])
  S=scores(test,L,{mode:sub},lib,transform)[mode]
  val,groupix=screen(mode,sub,S,key,fold)
  seeds=test[np.argsort(-val)[:4]]
 chosen=np.argsort(-val)[:4]
 j=S[1][chosen[:,None],np.arange(len(x)),groupix[chosen],fold]
 iou,pred=exact(test[chosen],mode,[[sub[2][i] for i in row] for row in j],transform,reference)
 train=[v for v in range(3) if v!=fold]
 t=iou[:,:,train].mean((1,2)).argmax()
 return test[chosen[t]],iou[t],pred[t],[sub[1][i] for i in j[t]],float(val[chosen[t]])
def report(src,S,banks,L,lib):
 import time
 tic=time.time()
 global ref
 ref={mode:np.array([[sh.Polygon(q*scale[mode] if mode!='shape' else q/np.sqrt(area(q))) for q in cc] for cc in obs]) for mode in banks}
 rows=[];detail=[];stats=[];payload={}
 for mode,bank1 in banks.items():
  pose=poses['front' if mode=='shape' else mode]
  payload[mode]={}
  for key in bank1[-1]:
   if key.startswith('disk'):continue
   case=payload[mode][key]={}
   held={False:[],True:[]}
   for fold,view in enumerate(views+['All']):
    base,_=screen(mode,bank1,S[mode],key,fold)
    for par in [False,True]:
     method='parallel' if par else 'point'
     v,iou,pred,settings,approx=refine(mode,key,bank1,src,base,fold,par,L,lib)
     P=None if par else pose[:,:3]@(ctr+v[:3]/v[3])+pose[:,3]
     D=unit(pose[:,:3]@v[:3]);dist=None if par else scale['front' if mode=='shape' else mode]/1000/v[3]
     training=iou[:,[i for i in range(3) if i!=fold]].mean()
     test=None if fold==3 else iou[:,fold].mean()
     if fold!=3:held[par].append(iou[:,fold])
     assert np.all((iou>=0)&(iou<1.00001))
     rows.append(dict(mode=mode,family=key,model=method,excluded=view,train=training,test=test,screen=approx,range_m=dist,aft=None if par else P[0],right=None if par else P[1],up=None if par else P[2],dir_aft=D[0],dir_right=D[1],dir_up=D[2]))
     for i,k in enumerate(ids):
      detail.append(dict(mode=mode,family=key,model=method,excluded=view,site=k,J007=iou[i,0],J012=iou[i,1],J015=iou[i,2],**{a:settings[i].get(a) for a in ['type','ratio','roll','tilt','azimuth','waist']}))
     if fold==3:case[method]=dict(p=P,d=D,range=dist,score=training,sites=[dict(poly=q,setting=s,iou=z) for q,s,z in zip(pred,settings,iou)])
   for par in [False,True]:
    case['parallel' if par else 'point']['test']=np.array(held[par]).T
   tr,pr=case['point'],case['parallel']
   stats.append(dict(mode=mode,family=key,train=tr['score'],test=tr['test'].mean(),parallel=pr['test'].mean(),gain_pp=(tr['test']-pr['test']).mean()*100,range_m=tr['range'],aft=tr['p'][0],right=tr['p'][1],up=tr['p'][2]))
   print(round(time.time()-tic,1),mode,key,np.round([tr['test'].mean()*100,pr['test'].mean()*100,tr['range']],2),flush=True)
 tab('fits',rows);tab('sites',detail);tab('summary',stats)
 write('model',dict(ids=ids,views=views,obs=obs,results=payload,poses=poses,x=x,scale=scale))
if __name__=='__main__':run()
