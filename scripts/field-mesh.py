"""Field-only multi-view surface estimates. Every XYZ frame has its own arbitrary scale."""
import cv2 as cv, json, numpy as np
from pathlib import Path
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from PIL import Image
cv.setNumThreads(1)
A=Path('evidence/aircraft')
D=Path('evidence/wreckage')
read=lambda p:json.loads(Path(p).read_text())
def save(p,d): (D/p).write_text(json.dumps(d,default=lambda a:a.item(),separators=(',',':'))+'\n')
cam={**read(A/'cameras.json')['panel'],**read(A/'cameras.json')['yard']}
cam['J030']=read(D/'J030-pnp.json')['cam']
for n in ('A072','A005','A006'):
 cam[n]=dict(M=np.eye(3,4).tolist(),focal=1441,k=-.022)
def getP(cam):return np.array(cam['M'])
def project(cam,X,depth=False):
 P=getP(cam);v=X@P[:,:3].T+P[:,3];q=v[:,:2]/v[:,2:]
 uv=[1024,576]+q*cam['focal']*(1+cam['k']*np.sum(q*q,axis=1,keepdims=True))
 return (uv,v[:,2]) if depth else uv
def norm(cam,x):
 v=(x-[1024,576])/cam['focal'];a=v.copy()
 for i in range(6):a=v/(1+cam['k']*(a*a).sum(axis=1,keepdims=True))
 return a
def triang(a,b,x,y):
 def origin(c):P=getP(c);return -P[:,3]@P[:,:3]
 A=cv.triangulatePoints(getP(a),getP(b),norm(a,x).T,norm(b,y).T).T;X=A[:,:3]/A[:,3:]
 u,z=project(a,X,1);v,w=project(b,X,1)
 err=np.maximum(np.linalg.norm(u-x,axis=1),np.linalg.norm(v-y,axis=1));err[(z<=0)|(w<=0)]=1e6
 dr=lambda o:(X-o)/np.linalg.norm(X-o,axis=1,keepdims=True)
 angles=np.degrees(np.arccos(np.clip(abs(np.sum(dr(origin(a))*dr(origin(b)),axis=1)),0,1)))
 return X,err,angles

def relative(a,b,v):
 # The two 20 July pairs have separate baselines. RANSAC followed by robust Sampson refinement.
 x=np.c_[norm(cam[a],v[:,:2]),np.ones(len(v))]
 y=np.c_[norm(cam[b],v[:,2:]),np.ones(len(v))]
 f=cam[a]['focal']*1200/2048
 E,mask=cv.findEssentialMat(x[:,:2],y[:,:2],np.eye(3),method=cv.RANSAC,prob=.9999,threshold=3.5/f,maxIters=20000)
 _,R,t,_=cv.recoverPose(E,x[:,:2],y[:,:2],np.eye(3),mask=mask)
 def mat(p):return np.column_stack([Rotation.from_rotvec(p[:3]).as_matrix(),p[3:]/np.linalg.norm(p[3:])])
 def loss(p):
  B=mat(p);t=B[:,3]
  u=np.cross(t,x@B[:,:3].T);w=np.cross(y,t)@B[:,:3]
  return f*np.sum(y*u,axis=1)/np.sqrt(np.sum(u[:,:2]**2+w[:,:2]**2,axis=1))
 res=least_squares(loss,np.r_[Rotation.from_matrix(R).as_rotvec(),t.ravel()],loss='cauchy',f_scale=1.45)
 cam[b]['M']=mat(res.x).tolist()
 return triang(cam[a],cam[b],v[:,:2],v[:,2:])[0]
regions=read('src/field-regions.json')
picked=read('src/field-picks.json')
picks=read('src/field-mrd.json')
picked['marking']=picks
def calibrate():
 Q={k:relative('A072',k,np.array(v)*2048/1200) for k,v in picks.items()}
 # Same points on the red corner, paint boundary, dark spot and adjoining rib.
 same=[[26,4],[27,3],[28,5],[30,8],[31,11],[9,16],[10,18]]
 ratios=np.array([Q['A006'][i,2]/Q['A005'][j,2] for i,j in same])
 scale=float(np.median(ratios))
 P=getP(cam['A005']);P[:,3]*=scale;cam['A005']['M']=P.tolist()
 print('Baseline ratios',ratios.round(4),'median',scale)
 save('calibration.json',dict(ratios=ratios.tolist(),pairs=same,baseline=scale,cameras={n:{k:v[k] for k in ['focal','k','M']} for n,v in cam.items()}))
def inputxy(n,uv):
 o={'J010':[460,70,1],'J014':[440,75,1075/650],'J012':[0,0,2048/1050],'J046':[0,0,2048/1050]}.get(n,[0,0,2048/(1200 if n[0]=='A' else 720)])
 return uv*o[-1]+o[:2]
def refxy(s,uv):
 return (uv-s['origin'])*(1 if s['ref']=='J010' else s['width']/2048)
def measurements(g):
 s=regions[g];a=s['ref'];data=[];review=[]
 if g!='marking':
  for i,r in enumerate(read(A/(g+'-points.json'))):
   if r[7]<5 or r[8]>1.25:continue
   data.append([r[1:4],[[n,u,v] for n,u,v,_ in r[-1]],i+1])
 for typ,items in [('click',picked[g]),('sift',read(D/(g+'-candidates.json')) if g!='panel' else {})]:
  for b,h in items.items():
   v=np.array(h)
   x,y=v[:,:2],v[:,2:4]
   if typ=='click':x=inputxy(a,x);y=inputxy(b,y)
   X,err,ang=triang(cam[a],cam[b],x,y)
   good=(ang>=4)&(err<=(5.5 if typ=='click' else 1.8))
   if typ=='sift':good&=v[:,4]<.82
   if typ=='click' and g=='yard':
    # Repetitive stiffeners and ambiguous outer contours. Use only distinctive corners.
    keep={'J001':[2,3,6,10],'J045':[2,3,4,5,6,7,8],'J030':[6,8,9,14,15,19,20,22]}
    good&=np.isin(np.arange(len(v)),keep[b])
   if g=='marking' and typ=='click':
    if b=='A006':good[[1,4,6,8,16,17,25]]=False
    else:good[[14,17,19]]=False
   for j,pt in enumerate(X):
    if typ=='click':review.append([b,j,round(float(err[j]),4),round(float(ang[j]),3),bool(good[j])])
    if good[j]:data.append([pt.tolist(),[[a,*x[j]],[b,*y[j]]],typ+':'+b+':'+str(j)])
 save(g+'-review.json',review)
 return data
def region_mask(s,poly):
 mask=np.zeros((s['height'],s['width']),np.uint8)
 for j,r in enumerate(poly):cv.fillPoly(mask,[np.asarray(r,np.int32)],int(j==0))
 return mask

def clean(g,s,data):
 X=np.array([q[0] for q in data]);uv,z=project(cam[s['ref']],X,1)
 uv=refxy(s,uv);idx=np.arange(len(X))
 selected=[];parts=[]
 for j,poly in enumerate(s['pieces']):
  mask=region_mask(s,poly)
  lo,hi={'panel':(5.8,7.15),'yard':(4.2,9.3),'marking':[(1.1,1.38),(.67,1.06),(.615,1.13)][min(j,2)]}[g]
  x,y=np.rint(uv).astype(int).T
  good=idx[(x>=0)&(x<s['width'])&(y>=0)&(y<s['height'])&(z>lo)&(z<hi)]
  enlarged=cv.dilate(mask,np.ones((13,13),np.uint8))
  good=good[enlarged[y[good],x[good]]>0]
  # Avoid mixing observations from different folds across empty space.
  if g=='marking':
   good=np.array([i for i in good if (
    (j==0 and uv[i,1]<435 and (uv[i,0]<530 or data[i][1][-1][0]=='A006')) or
    (j==1 and data[i][1][-1][0]=='A006' and uv[i,0]<905) or
    (j==2 and uv[i,0]<730 and (data[i][1][-1][0]=='A005' or uv[i,0]<520)))])
  else:
   for _ in range(2):
    dd,ii=cKDTree(uv[good]).query(uv[good],k=13)
    dev=abs(z[good]-np.median(z[good[ii[:,1:]]],axis=1))
    keep=dev<(.058+dd[:,-1]*.0045 if g=='panel' else .37+dd[:,-1]*.008)
    manual=np.array([str(data[i][2]).startswith('click') for i in good])
    good=good[keep|manual]
  # Prefer hand landmarks at the silhouette and the best-spaced automatic observations.
  order=sorted(good,key=lambda i:(not str(data[i][2]).startswith('click'),-len(data[i][1])))
  seen=set();uniq=[]
  for i in order:
   cell=tuple(np.rint(uv[i]/(3 if g=='panel' else 4)).astype(int))
   if cell not in seen:seen.add(cell);uniq.append(i)
  good=np.array(uniq);print(g,j,len(good),'depth',np.round(np.percentile(z[good],[0,25,50,75,100]),3))
  parts.append((mask,uv[good],z[good],len(selected)))
  selected.extend([dict(origin=data[i][2],world=data[i][0],xy=uv[i].round(4).tolist(),obs=data[i][1],part=j) for i in good])
 return selected,parts

def surface(g,s,parts,small=False):
 # Fit inverse depth locally. Constrain extrapolation, retain openings and never join mask islands.
 vertices=[];faces=[];owners=[];radii=[];islands=[]
 for j,(mask,xy,z,base) in enumerate(parts):
  step=s['step'] if not small else {'panel':8,'yard':13,'marking':11}[g]
  grid=np.mgrid[0:s['height']:step,0:s['width']:step].transpose(1,2,0)[:,:,::-1]
  grid=grid.astype(float)
  if small:mask=cv.erode(mask,np.ones((3,3),np.uint8))
  inside=mask[grid[:,:,1].astype(int),grid[:,:,0].astype(int)]>0
  uv=grid[inside]
  tour=cKDTree(xy)
  dis,ix=tour.query(uv,k=min(len(xy),18))
  scale=np.clip(dis[:,min(6,dis.shape[1]-1)]*.65,step*1.45,105)
  delta=(xy[ix]-uv[:,None])/scale[:,None,None]
  features=np.concatenate([np.ones((*delta.shape[:2],1)),delta],axis=2)
  weights=1/(.12+np.sum(delta*delta,axis=2))**1.4
  inv=1/z[ix]
  for r in range(2):
   if r:
    residual=np.abs((features*fit[:,None]).sum(-1)-inv)
    weights=weights/np.maximum(1,residual/np.maximum(np.median(residual,axis=1)[:,None]*2,.004*np.median(inv)))
   q=features.transpose(0,2,1)*weights[:,None]
   mat=q@features+np.diag([0,.065,.065])
   fit=np.linalg.solve(mat,q@inv[:,:,None])[:,:,0]
  iz=np.clip(fit[:,0],inv.min(1)*.985,inv.max(1)*1.015)
  keep=(dis[:,0]<s['reach'])&(dis[:,2]<s['reach']*1.64)
  # Median cleanup and a short diffusion pass inside each mask to suppress isolated depth spikes.
  from scipy.ndimage import convolve
  field=np.full(inside.shape,np.nan);field[inside]=1/iz
  active=np.isfinite(field)
  import warnings
  with warnings.catch_warnings():
   warnings.simplefilter('ignore',RuntimeWarning)
   from numpy.lib.stride_tricks import sliding_window_view
   mid=np.nanmedian(sliding_window_view(np.pad(field,1,constant_values=np.nan),(3,3)),axis=(2,3))
   field[active]=mid[active]
  kernel=np.array([[1,2,1],[2,4,2],[1,2,1]],float)
  mass=convolve(active.astype(float),kernel)
  for i in range((2 if small else 6) if g=='yard' else (1 if small else 3)):
   field[active]=(convolve(np.nan_to_num(field),kernel)/np.maximum(1,mass))[active]
  iz=1/field[inside]
  # Trace the actual 2D contours instead of keeping stair steps on a regular grid.
  from scipy.spatial import Delaunay
  contours=cv.findContours(mask,cv.RETR_LIST,cv.CHAIN_APPROX_NONE)[0]
  boundary=[]
  for contour in contours:
   line=cv.approxPolyDP(contour,1.15,True)[:,0,:]
   for a,b in zip(line,np.roll(line,-1,axis=0)):
    n=max(1,round(np.linalg.norm(a-b)/step))
    boundary.extend(np.linspace(a,b,n,endpoint=False))
  edge=np.unique(np.rint(boundary),axis=0)
  dd,ii=cKDTree(uv).query(edge,k=4)
  ie=np.average(iz[ii],axis=1,weights=1/(dd**2+2))
  safe=(cKDTree(edge).query(uv)[0]>step*.55)&keep
  uv=np.vstack([uv[safe],edge]);iz=np.r_[iz[safe],ie]
  dis,ix=tour.query(uv,k=3)
  keep=(dis[:,0]<s['reach'])&(dis[:,2]<s['reach']*1.64)
  tr=Delaunay(uv).simplices
  tr=tr[keep[tr].all(1)]
  tr=tr[np.max(np.linalg.norm(uv[tr]-np.roll(uv[tr],1,axis=1),axis=2),axis=1)<step*1.92]
  for weights in ([1,1,1],[1,1,0],[0,1,1],[1,0,1]):
   mid=np.rint(np.average(uv[tr],axis=1,weights=weights)).astype(int)
   tr=tr[mask[mid[:,1],mid[:,0]]>0]
  p=np.c_[norm(cam[s['ref']],inputxy(s['ref'],uv)),np.ones(len(uv))]/iz[:,None]
  # Remove depth jumps where locally fitted surfaces approach each other in projection.
  sz=cam[s['ref']]['focal']*(s['width']/2048 if g!='panel' else 1)
  jump=np.ptp(p[tr,2],axis=1)*sz/np.mean(p[tr,2],axis=1)
  tr=tr[jump<step*(6 if g=='yard' else 5)]
  from scipy.sparse import coo_matrix
  from scipy.sparse.csgraph import connected_components
  edge=coo_matrix((np.ones(3*len(tr)),(tr.ravel(),np.roll(tr,1,axis=1).ravel())),shape=(len(uv),len(uv)))
  _,group=connected_components(edge,directed=False)
  tr=tr[np.bincount(group)[group[tr[:,0]]]>=max(9,round(600/(step**2)))]
  used,ind=np.unique(tr.ravel(),return_inverse=True)
  faces.extend((ind.reshape(-1,3)+len(vertices)).tolist())
  vertices.extend(np.c_[p[used],uv[used]/[s['width'],s['height']]].tolist())
  owners.extend((ix[used,0]+base).tolist());radii.extend(dis[used,0].round(2).tolist())
  islands.extend([j]*len(used))
 return dict(vertices=np.array(vertices).round(7).tolist(),faces=faces,anchor=owners,distance=radii,part=islands)
if __name__=='__main__':
 calibrate()
 for g,s in regions.items():
  selected,parts=clean(g,s,measurements(g));save(g+'-anchors.json',selected)
  for mini in (False,True):
   mesh=surface(g,s,parts,mini)
   print(g,'small' if mini else 'full',len(mesh['vertices']),len(mesh['faces']),np.percentile(mesh['distance'],[50,90,100]))
   save(g+('-small' if mini else '')+'.json',mesh)
