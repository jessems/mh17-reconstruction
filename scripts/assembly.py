"""Photographic surface and placement tests. Run from the repository root."""
import csv, json, struct
from pathlib import Path
import numpy as np, cv2 as cv
from scipy.spatial.transform import Rotation
from scipy.optimize import least_squares
from scipy.spatial import Delaunay
cv.setNumThreads(1)
out=Path('evidence/assembly')
def read(p):return json.loads(Path(p+'.json').read_text())
def write(name,d): (out/(name+'.json')).write_text(json.dumps(d,default=lambda x:x.tolist(),allow_nan=False,separators=(',',':'))+'\n')
def table(name,header,rows):
 with (out/(name+'.csv')).open('w') as f:
  w=csv.writer(f,lineterminator='\n');w.writerow(header.split());w.writerows(rows)
def norm(x):return np.linalg.norm(x,axis=-1)
def unit(x):return x/norm(x)[...,None]
def xform(m,x):return np.array(x)@m[:,:3].T+m[:,3]
def h(m):return np.vstack((m,[0,0,0,1]))
cam=read('evidence/aircraft/cameras')['nose'];cam['ABC04']=read('evidence/abc04/pose')['camera']
cam['J010']=read('evidence/aircraft/cameras')['panel']['J010']
body=read('evidence/airframe/cockpit')
air=np.array(body['matrix']);old=np.array(read('evidence/origin/sill-fit')[0]['final'])
prior=(np.linalg.inv(h(air))@h(old))[:3]
for c in cam.values():
 c['M']=np.array(c['M']);c['pp']=np.array(c['size'])/2
def project(v,x):
 c=cam[v];q=xform(c['M'],x); f=q[...,:2]/q[...,2:]
 return c['pp']+f*c['focal']*(1+c['k']*(f*f).sum(axis=-1,keepdims=True))
def ray(v,uv):
 c=cam[v];m=c['M'];a=(np.array(uv)-c['pp'])/c['focal'];u=a.copy()
 for i in range(8):u=a/(1+c['k']*(u*u).sum(axis=-1,keepdims=True))
 return -m[:,3]@m[:,:3],np.concatenate([u,np.ones(u.shape[:-1]+(1,))],axis=-1)@m[:,:3]
def triang(obs):
 A=np.zeros((3,3));b=np.zeros(3)
 for v,p in obs.items():
  o,d=ray(v,p);mat=np.eye(3)-np.outer(d,d)/(d@d);A+=mat;b+=mat@o
 return least_squares(lambda x:np.ravel([project(v,x)-p for v,p in obs.items()]),np.linalg.solve(A,b)).x
def angle(a,b):return np.degrees(np.arccos(np.clip(abs(unit(a)@unit(b)),0,1)))
state=read('evidence/cockpit-state/model');picks=read('src/cockpit-state')
bulk=read('evidence/nos-front/bulkhead')
roster=read('evidence/census/data')['rows']
sites=[r for r in roster if r.get('hold')!=None and r['max']<=6 and r['hold']<=12]
def panel_alignment():
 panel={k:r for k,r in state['panel'].items() if r['keep'] and 'X16' in r['obs'] and 'H12' in r['obs']}
 target=['P10','P11','below'];ctrl=[k for k in panel if k not in target]
 assert len(ctrl)==9
 M=prior[:,:3];s=norm(M[0])
 X={k:np.array(r['x']) for k,r in panel.items()}
 points=np.array([r['x'] for r in sites])
 Y={v:{k:np.array(r['obs'][name])/f for k,r in panel.items()} for v,name,f in [('H16','X16',2.88),('H12','H12',1)]}
 def solve(keys,free=True,loss='linear'):
  anchor=np.mean([X[k] for k in keys],axis=0)
  def matrix(p):
   r=Rotation.from_rotvec(p[:3]).as_matrix()@M*(np.exp(p[6]) if free else 1)
   return np.c_[r,xform(prior,anchor)+p[3:6]-r@anchor]
  def err(p):
   q=xform(matrix(p),np.array([X[k] for k in keys]))
   return np.ravel([project(v,q)-[Y[v][k] for k in keys] for v in Y])
  sol=least_squares(err,np.zeros(7 if free else 6),loss=loss,f_scale=3)
  return matrix(sol.x)
 main=solve(ctrl);poses={'front':main,'side':prior,'fixedScale':solve(ctrl,False),'robust':solve(ctrl,loss='soft_l1')}
 poses.update({'omit_'+k:solve([j for j in ctrl if j!=k]) for k in ctrl})
 mat={};rows=[]
 for name,m in poses.items():
  a=(h(air)@h(m))[:3];mat[name]=a
  err={k:[norm(project(v,xform(m,X[k]))-Y[v][k]) for v in Y] for k in panel}
  delta=norm(xform(a,points)-xform(mat['front'],points))
  keys=[k for k in ctrl if name!='omit_'+k]
  rms=lambda ks: np.sqrt(np.mean(np.array([err[k] for k in ks])**2))
  print(name, 'scale, train, test, max shift',np.round([norm(a[0,:3]),rms(keys),rms(target),delta.max()],4))
  for k in panel:rows.append([name,k,'test' if k in target else 'omitted' if k not in keys else 'fit',*np.round(err[k],4),*xform(a,X[k]).round(6),round(norm(a[0,:3]),6)])
 table('registration','fit site role H16_px H12_px aft_m right_m up_m metres_per_July_unit',rows)
 write('registration',mat)
 return mat
data=read('src/assembly')
def getcloud():
 b={}
 for row in read('evidence/aircraft/nose-points'):
  if row[7]<5 or row[8]>1.25 or any(t[0]=='D616' for t in row[9]):continue
  for v,*_ in row[9]:b.setdefault(v,[]).append(row[1:4])
 return {v:np.array(x) for v,x in b.items()}
def inside(uv,p):
 return np.array([cv.pointPolygonTest(np.float32(p),tuple(z),False)>=0 for z in uv])
def mask(uv,part):
 v,p,holes=data['parts'][part]
 k=inside(uv,p)
 for poly in holes:k&=~inside(uv,np.array(picks['windows']['X16'][poly])/2.88 if isinstance(poly,str) else poly)
 return k
def obs(d):
 return {('H16' if v=='X16' else v):np.array(p)/(2.88 if v=='X16' else 1) for v,p in d.items() if v in cam or v=='X16'}
def features():
 f={};rows=[]
 for k,r in state['roof'].items():
  if r['keep']:f[k]=dict(name='Roof · '+k,part='Roof',obs=obs(r['obs']))
 for r in bulk['points']:f[r['name']]=dict(name='Plate · '+r['name'],part='Front plate',obs=obs(r['obs']))
 f.update(data['features'])
 for k,r in f.items():
  y=r['obs'];fit={v:p for v,p in y.items() if v!='ABC04'}
  x=triang(fit);r['x']=xform(air,x);r['max']=max(norm(project(v,x)-p) for v,p in fit.items())
  r['held']={}; r['angle']=max(angle(ray(v,p)[1],ray(w,q)[1]) for v,p in fit.items() for w,q in fit.items())
  for v,p in y.items():
   miss=norm(project(v,x)-p)
   if v=='ABC04':r['held'][v]=miss
   elif len(fit)>2:r['held'][v]=norm(project(v,triang({w:q for w,q in fit.items() if w!=v}))-p)
   rows.append([k,v,*p,*r['x'],r['angle'],miss,'external' if v=='ABC04' else 'fit',r['held'].get(v,'')])
  print(k,'angle, fit, held',np.round([r['angle'],r['max'],*r['held'].values()],2))
 table('checks','feature view u v aft_m right_m up_m max_angle_deg miss_px role withheld_miss_px',rows)
 return f
def guidepoints():
 frames=read('evidence/aircraft/windows')
 g={}
 for k,r in zip(['Outer window','Middle window'],frames):
  g[k]=[triang({v:[x,y] for v,x,y,*_ in t['obs'] if v!='D616'}) for t in r['points'] if t['keep']]
 g['Right screen']=[np.array([float(t[a]) for a in 'XYZ']) for t in csv.DictReader(open('evidence/abc04/window-guides.csv')) if t['camera']=='H16' and t['fit']=='three']
 g['Left screen']=np.array(state['guides']['left']).tolist()+[t['x'] for t in frames[-1]['points'] if t['keep']]
 g['Left side frame']=[triang(t) for t in data['sideCorners']]
 g['Roof']=[r['x'] for r in state['roof'].values() if r['keep']]+[x for k in ['Outer window','Middle window','Right screen'] for x in g[k] if project('D590',x)[1]<475]
 return g
# Fit inverse optical depth in normalized pixel coordinates. A linear fit corresponds to a plane.
def design(q,deg):
 u,v=q.T;cols=[np.ones(len(u)),u,v]
 if deg==2:cols.extend([u*u,v*v,u*v])
 return np.array(cols).T
def surface(name,cloud,gs):
 v,p,_=data['parts'][name];c=cam[v];mid=np.mean(p,0);deg=2 if name in ['Roof','Right sill'] else 1
 x=cloud[v];uv=project(v,x);x=x[mask(uv,name)]
 if name=='Front plate':x=x[~mask(project(v,x),'Folded cover')]
 g=np.array(gs.get(name,[])).reshape(-1,3)
 useG=name in ['Roof','Right screen','Left screen','Left side frame']
 train=g if useG else x
 def depth(X):return xform(c['M'],X)[:,2]
 def A(q):return design((q-mid)/300,deg)
 def fit(X):
  z=depth(X);a=A(project(v,X))
  w=np.linalg.lstsq(a,1/z,rcond=None)[0]
  return least_squares(lambda b:(a@b-1/z)*z*z,w,loss='soft_l1',f_scale=.025).x
 # Drop each spatial tile in turn for an internal interpolation diagnostic.
 blocks=np.floor(project(v,train)/85).astype(int);fold=(blocks[:,0]+2*blocks[:,1])%5
 errors=[]
 for b in range(5):
  if sum(fold!=b)<A(np.array([mid])).shape[1] or not sum(fold==b):continue
  T=train[fold==b];a=A(project(v,train[fold!=b]))
  if np.linalg.matrix_rank(a)<a.shape[1]:continue
  errors.extend(abs(1/(A(project(v,T))@fit(train[fold!=b]))-depth(T)))
 w=fit(train)
 def back(q,w=w):
  o,d=ray(v,q);z=1/(A(q)@w)
  return xform(air,o+d*z[:,None])
 scale=norm(air[0,:3]);err=abs(depth(train)-1/(A(project(v,train))@w))*scale
 diag=[name,v,'landmarks' if useG else 'matches',len(train),deg,*np.percentile(err,[50,90]),len(errors),*(np.percentile(errors,[50,90])*scale if errors else ['',''])]
 print(*[np.round(e,3) if isinstance(e,float) else e for e in diag])
 if name in ['Right screen','Left screen','Roof','Front plate']:
  back.trials={}
  for i in range(5):
   sub=train[fold!=i]
   if len(sub)==len(train) or np.linalg.matrix_rank(A(project(v,sub)))<len(w):continue
   back.trials['block'+str(i)]=fit(sub)
  if name=='Left screen':
   back.trials['two_view_only']=fit(g[:4])
   back.trials['three_view_only']=fit(g[4:])
 return back,diag
def buildmesh(name,back,step):
 v,p,holes=data['parts'][name]
 l,t=np.min(p,axis=0);r,b=np.max(p,axis=0)
 step=step if name in ['Roof','Right sill'] else step*2
 u,y=np.meshgrid(np.arange(l+step/2,r,step),np.arange(t+step/2,b,step))
 grid=np.c_[u.ravel(),y.ravel()]
 pts=[grid[mask(grid,name)]]
 for poly in [p]+holes:
  a=np.array(picks['windows']['X16'][poly])/2.88 if isinstance(poly,str) else np.array(poly)
  for i,j in zip(a,np.roll(a,1,axis=0)):
   pts.append(np.linspace(i,j,max(1,int(np.ceil(norm(i-j)/step))),endpoint=False))
 uv=np.unique(np.vstack(pts),axis=0);faces=Delaunay(uv).simplices
 faces=faces[mask(np.mean(uv[faces],axis=1),name)]
 # Reject triangles crossing a cutout or an outer concavity.
 for i in range(3):
  probe=(uv[faces[:,i]]+uv[faces[:,i-1]])*.49+.02*uv[faces[:,i-2]]
  faces=faces[mask(probe,name)]
 used,ids=np.unique(faces.ravel(),return_inverse=True);uv=uv[used]
 return v,np.c_[back(uv),uv],ids.reshape(-1,3)
def panelmesh():
 panel=read('evidence/wreckage/panel-small');u=np.array(panel['vertices']);m=cam['J010']['M']
 x=(u[:,:3]-m[:,3])@m[:,:3];uv=u[:,3:]*[670,470]+[460,70]
 assert np.max(norm(project('J010',x)-uv))<.001
 return 'J010',np.c_[x,uv],np.array(panel['faces'])
def panel_axes():
 basis=np.array(read('evidence/trace/model')['basis'])
 orig=read('evidence/nine/convergence')['rows'];axes={}
 for i,r in enumerate(read('evidence/nine/model')['holes']):
  a=np.array(r['axes'])@basis.T
  assert np.allclose(abs(np.sum(unit(a@old[:,:3].T)*[t['a'] for t in orig[3*i:3*i+3]],axis=1)),1,atol=.0001)
  axes[r['id']]=a
 for k,r in read('evidence/census/axes').items():axes[k]=np.array(r['runs'][1]['dirs'])
 return axes
def closest(positions,axes):
 ds=np.concatenate([axes[k] for k in axes]);ps=np.repeat([positions[k] for k in axes],3,axis=0)
 proj=np.eye(3)-np.einsum('ij,ik->ijk',unit(ds),unit(ds))
 x=np.linalg.solve(proj.sum(0),np.einsum('ijk,ik->j',proj,ps))
 return x,np.sqrt(np.mean(norm(np.cross(ps-x,unit(ds)))**2))
def shape(poly,v,n,x):
 o,d=ray(v,poly);o=xform(air,o);d=d@air[:,:3].T
 q=o+d*(((x-o)@n)/(d@n))[:,None]
 a=unit(q[1]-q[0]);b=np.cross(n,a);uv=(q-x)@np.array([a,b]).T
 m=cv.moments(np.float32(uv*1000));cov=np.array([[m['mu20'],m['mu11']],[m['mu11'],m['mu02']]])/m['m00']
 e,W=np.linalg.eigh(cov)
 return W[:,1]@np.array([a,b]),np.sqrt(e[1]/e[0])
def check(f,surfs,poses):
 axes=panel_axes();pos={s['id']:s['x'] for s in sites}
 ctr,rms=closest(pos,axes);assert np.allclose(xform(old,ctr),read('evidence/census/convergence')['results'][11]['point'])
 fits={};rows=[]
 for k,m in poses.items():
  p=xform(m,ctr);s=norm(m[0,:3]);fits[k]=dict(p=p,rms=rms*s)
  rows.append([k,*p,rms*s,norm(p-fits['front']['p'])])
 table('closest','pose aft_m right_m up_m rms_m shift_from_front_m',rows)
 rims=data['rims'].copy()
 for side in ['right','left']:
  k=side+'Gap';rims[k]=obs({v:r[k] for v,r in picks['windows'].items()})
  if side=='right':rims[k]['ABC04']=np.array(read('src/oblique')['ABC04'][k])
  uv=np.mean(rims[k]['H16'],0);name=side.title()+' screen'
  f[k]=dict(name=name+' gap',part=name,x=surfs[name](uv[None,:])[0],obs={v:np.mean(p,0) for v,p in rims[k].items()})
 rows=[];checks=[];rng=np.random.default_rng(1709)
 for k,r in rims.items():
  feat=f[k];x=feat['x'];part=feat['part'];v=data['parts'][part][0];u=feat['obs'][v]
  p,i,j=surfs[part](np.array(u)+np.array([[0,0],[1,0],[0,1]]))
  n=unit(np.cross(i-p,j-p));dirs=[];feat.update(n=n,shapes={})
  for v,poly in r.items():
   a,ratio=shape(poly,v,n,x);dirs.append(a)
   pert=[shape(np.array(poly)+rng.uniform(-1,1,np.shape(poly)),v,n,x)[0] for _ in range(300)]
   spread=np.percentile([angle(a,t) for t in pert],90)
   feat['shapes'][v]=dict(axis=a,ratio=ratio,perturb=spread,rim=poly,diff={})
   for fit,item in fits.items():
    vec=item['p']-x;w=vec-n*(n@vec);diff=angle(w,a);miss=abs(np.cross(n,a)@vec)
    feat['shapes'][v]['diff'][fit]=diff
    rows.append([k,v,fit,ratio,spread,diff,miss,norm(w),*a,*n])
  for trial,w in surfs[part].trials.items():
   z,a1,a2=surfs[part](np.array(u)+np.array([[0,0],[1,0],[0,1]]),w)
   alt=unit(np.cross(a1-z,a2-z));anchor=z if k.endswith('Gap') else x
   vec=fits['front']['p']-anchor
   for view,poly in r.items():
    axis,aspect=shape(poly,view,alt,anchor)
    checks.append([k,trial,view,angle(n,alt),norm(z-p),angle(axis,vec-alt*(vec@alt)),aspect])
  feat['spread']=max(angle(a,b) for a in dirs for b in dirs)
  print(k,'view spread',round(feat['spread'],2),'ratios, perturb, diff',[(v,np.round([q['ratio'],q['perturb'],*[q['diff'][a] for a in ('front','fixedScale','side')]],1).tolist()) for v,q in feat['shapes'].items()])
 table('sensitivity','site withheld view normal_change_deg surface_shift_m bearing_difference_deg aspect',checks)
 table('directions','site view pose aspect perturb90_deg bearing_difference_deg plane_miss_m tangent_distance_m ax ay az nx ny nz',rows)
 for s in sites:
  k=s['id'];f[k]=dict(part='July panel',name=k,obs=s['pts'],x=s['x'],axes=axes.get(k,[]),kind=s['kind'],max=s['max'],held=s['leave'])
 return fits
def main():
 poses=panel_alignment()
 f=features();g=guidepoints();c=getcloud()
 surfs={};diagnostics=[];meshes={}
 for k in data['parts']:
  back,d=surface(k,c,g);surfs[k]=back;diagnostics.append(d);meshes[k]=buildmesh(k,back,12)
 meshes['July panel']=panelmesh()
 table('surfaces','part texture support count degree median_depth_m p90_depth_m withheld_count withheld_median_depth_m withheld_p90_depth_m',diagnostics)
 fits=check(f,surfs,poses)
 write('features',f);write('fits',fits)
 write('mesh',{k:dict(view=v,vertices=u.round(6),faces=t) for k,(v,u,t) in meshes.items()})
 rows=[]
 for k,r in f.items():
  ispanel=r['part']=='July panel'
  v,u,t=meshes[r['part']]
  for label in (poses if ispanel else ['mounted']):
   m=poses[label] if ispanel else np.eye(4)[:3]
   x=xform(m,r['x']);gap=min(norm(xform(m,u[:,:3])-x))
   rows.append([k,r['part'],label,*x,gap])
 table('locations','mark patch placement aft_m right_m up_m nearest_vertex_m',rows)
if __name__=='__main__':main()
