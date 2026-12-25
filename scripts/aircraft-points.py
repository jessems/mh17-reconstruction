"""Reconstruct photo-supported points from frozen camera solutions and working JPEGs."""
from pathlib import Path
import numpy as np, cv2 as cv
from scipy.spatial import Delaunay,cKDTree
import json,os,sys
cv.setNumThreads(1)
root=Path(os.environ.get('PROJ','.'))
src=root/'evidence/aircraft'
regions=json.loads((root/'src/aircraft-regions.json').read_text())
cameras=json.loads((src/'cameras.json').read_text())
class Frame:
 def __init__(self,id,info):
  self.id=id
  self.size=np.array(info['size']);self.c=self.size/2
  m=np.array(info['M']);self.R=m[:,:3];self.t=m[:,3];self.O=-self.t@self.R
  self.k=info['k'];self.f=info['focal']
  self.rgb=cv.imread(str(src/info['image']))[:,:,::-1]
  self.gray=cv.cvtColor(self.rgb,cv.COLOR_RGB2GRAY)
  self.mask=np.zeros(self.gray.shape,np.uint8)
  for i,p in enumerate(regions[id]):
   poly=np.rint(np.array(p)*self.size/[400,280]).astype(np.int32)
   cv.fillPoly(self.mask,[poly],int(i==0))
  self.mask=cv.erode(self.mask,np.ones((7,7),np.uint8))
 def ray(self,uv):
  a=(uv-self.c)/self.f
  q=a.copy()
  if self.k:
   for i in range(6):q=a/(1+self.k*(q*q).sum(axis=1,keepdims=True))
  d=np.c_[q,np.ones(len(q))]@self.R
  return d/np.linalg.norm(d,axis=1,keepdims=True)
 def project(self,X):
  v=X@self.R.T+self.t
  xy=v[:,:2]/v[:,2:]
  return self.c+self.f*xy*(1+self.k*(xy*xy).sum(axis=1,keepdims=True))
 def valid(self,uv):
  x,y=np.floor(uv).astype(int).T
  return (np.minimum(uv,self.size-uv)>5).all(axis=1)&(self.mask[y.clip(0,len(self.mask)-1),x.clip(0,self.mask.shape[1]-1)]==1)
def pair(a,b,anchors,grid):
 # Sparse matches seed an image warp for the local search only. Never export the warp.
 u,v=anchors[:,:2]-.5,anchors[:,2:]-.5
 w,h=a.size
 tr=Delaunay(u);cells=tr.simplices
 U=np.concatenate([u[cells],np.ones((len(cells),3,1))],axis=2)
 span=np.linalg.norm(u[cells]-np.roll(u[cells],1,axis=1),axis=-1).max(axis=1)
 M=np.linalg.pinv(U)@v[cells]
 sv=np.linalg.svd(M[:,:2],compute_uv=False)
 valid=(np.linalg.det(M[:,:2])>0)&(sv[:,0]<5)&(sv[:,1]>.2)&(sv[:,0]<3*sv[:,1])&(span<520)
 if not valid.any():return
 # The same output pixel indices are used across all comparison views.
 cell=np.full((h,w),-1,np.int32)
 for j in np.flatnonzero(valid):cv.fillConvexPoly(cell,np.rint(u[cells[j]]*16).astype(np.int32),int(j),shift=4)
 x,y=np.where(cell.T>=0)
 ids=np.flatnonzero(cell[grid[:,1],grid[:,0]]>=0)
 if not len(ids):return
 flow=np.zeros((h,w,2),np.float32)
 for low in range(0,len(x),80000):
  xx=x[low:low+80000];yy=y[low:low+80000]
  flow[yy,xx]=np.einsum('ni,nij->nj',np.c_[xx,yy,np.ones(len(xx))],M[cell[yy,xx]])
 warped=cv.remap(b.gray,flow,None,cv.INTER_LINEAR)
 safe=cv.erode((cell>=0).astype(np.uint8),np.ones((13,13),np.uint8))
 ids=ids[safe[grid[ids,1],grid[ids,0]]==1]
 if len(ids)<5:return
 A=grid[ids].astype(np.float32)
 opt=dict(winSize=(13,13),maxLevel=1,criteria=(3,16,.015),minEigThreshold=.0002)
 B,ok,_=cv.calcOpticalFlowPyrLK(a.gray,warped,A,None,**opt)
 C,rev,_=cv.calcOpticalFlowPyrLK(warped,a.gray,B,None,**opt)
 good=(ok[:,0]==1)&(rev[:,0]==1)&(np.linalg.norm(C-A,axis=1)<.6)&(np.linalg.norm(B-A,axis=1)<14)
 ids=ids[good];A=A[good];B=B[good]
 if not len(ids):return
 x,y=B.round().astype(int).T;x=x.clip(0,w-1);y=y.clip(0,h-1)
 xy=np.einsum('ni,nij->nj',np.c_[B,np.ones(len(B))],M[cell[y,x]])+.5
 good=b.valid(xy)&(safe[y,x]==1)
 ids=ids[good];A=A[good];B=B[good];xy=xy[good]
 if not len(ids):return
 def patches(im,p):
  patch=(p[:,None,:]+np.mgrid[-5:6:2,-5:6:2].reshape(2,-1).T).astype(np.float32)
  # OpenCV remap limits the number of rows at once.
  g=np.concatenate([cv.remap(im,part,None,cv.INTER_LINEAR) for part in np.array_split(patch,len(patch)//18000+1)]).astype(float)
  return g-g.mean(axis=1,keepdims=True)
 g=patches(a.gray,A);q=patches(warped,B)
 score=(g*q).mean(axis=1)/np.maximum(1,np.std(g,axis=1)*np.std(q,axis=1))
 keep=(score>=.87)&(np.std(g,axis=1)>=6)&(np.std(q,axis=1)>=6)
 return ids[keep],xy[keep],score[keep]
def triangulate(frames,uv,score):
 # Group samples by views. Start from pairs, choose the most mutually consistent set.
 N,V=score.shape
 masks=np.zeros(N,dtype=np.int64)
 for i in range(V):masks|=(score[:,i]>0).astype(np.int64)<<i
 result=[]
 for pattern in np.unique(masks):
  vs=[i for i in range(V) if pattern&(1<<i)]
  if len(vs)<2:continue
  ids=np.flatnonzero(masks==pattern)
  F=[frames[i] for i in vs];O=np.array([c.O for c in F])
  U=uv[ids][:,vs]
  rays=np.stack([c.ray(U[:,j]) for j,c in enumerate(F)],axis=1)
  # Perpendicular-distance least squares with inverse depth weighting.
  A=np.eye(3)-rays[:,:,:,None]*rays[:,:,None,:]
  b=np.einsum('nvij,vj->nvi',A,O)
  def solve(w):
   return np.linalg.solve(np.einsum('nv,nvij->nij',w,A)+1e-13*np.eye(3),np.einsum('nv,nvi->ni',w,b)[:,:,None])[:,:,0]
  def errors(X):
   return np.stack([np.linalg.norm(c.project(X)-U[:,i],axis=1) for i,c in enumerate(F)],axis=1)
  best=np.zeros((len(ids),len(vs)),bool);quality=np.zeros(len(ids))
  for j in range(1,len(vs)):
   w=np.zeros_like(best,dtype=float);w[:,[0,j]]=1
   X=solve(w)
   e=errors(X)
   good=e<=1.65
   val=good.sum(axis=1)-np.minimum(e,1.65).mean(axis=1)*.13
   win=(val>quality)&good[:,0]&good[:,j]
   best[win]=good[win];quality[win]=val[win]
  w=best*1.
  for k in range(2):
   X=solve(w)
   depths=((X[:,None]-O)*rays).sum(axis=2)
   w=best*(np.array([c.f for c in F])/np.maximum(depths,.01))**2
  e=errors(X)
  dev=np.where(best,e,0).max(axis=1)
  angle=np.degrees(np.arccos(np.clip(np.where(best[:,:,None]&best[:,None,:],abs(rays@rays.transpose(0,2,1)),1).min(axis=(1,2)),0,1)))
  keep=(dev<=1.45)&(best.sum(axis=1)>=2)&(angle>=4)&np.all((depths>0)|~best,axis=1)
  for t in np.flatnonzero(keep):
   k=ids[t]
   result.append([X[t],angle[t],dev[t],[(F[j].id,U[t,j],score[k,vs[j]]) for j in np.flatnonzero(best[t])]])
 return result
def section(name):
 frames={k:Frame(k,v) for k,v in cameras[name].items()}
 raw=json.loads((src/(name+'-ties.json')).read_text())
 ties=[];res=[]
 for track,x,y,z,obs in raw:
  X=np.array([x,y,z]);seen={}
  for id,u,v in obs:
   c=frames[id];q=np.array([u,v])
   e=np.linalg.norm(c.project(X[None])[0]-q)
   if c.valid(q[None])[0] and (id not in seen or e<seen[id][1]):seen[id]=(q,e)
  if len(seen)<2:continue
  dev=max(e for q,e in seen.values())
  if dev>2:continue
  d=np.array([frames[i].O-X for i in seen]);d/=np.linalg.norm(d,axis=1,keepdims=True)
  angle=np.degrees(np.arccos(np.clip(abs(d@d.T).min(),0,1)))
  ties.append((X,{i:w[0] for i,w in seen.items()}))
  if angle>=4:res.append((X,angle,dev,[(i,q,-1.) for i,(q,e) in seen.items()],track))
 print(name,'retained features',len(res),flush=True)
 for index,a in enumerate(frames.values()):
  # Only use designated reference images for dense searches.
  if a.id not in ('H16','H12','H18','H07','H28','D590','D616','D609','J007','J012','J014','J015','J009','J046','J045'):continue
  step=3 if name=='nose' else 7
  w,h=a.size
  grid=np.mgrid[7:w-7:step,7:h-7:step].reshape(2,-1).T.copy()
  grid=grid[a.valid(grid+.5)]
  others=[a];uv=[grid+.5];scores=[np.ones(len(grid))]
  for b in frames.values():
   if a==b:continue
   anchors=np.array([np.r_[row[a.id],row[b.id]] for X,row in ties if a.id in row and b.id in row])
   if len(anchors)<18:continue
   m=pair(a,b,anchors,grid)
   if m is None or len(m[0])<3:continue
   ids,xy,score=m
   others.append(b);u=np.zeros((len(grid),2));u[ids]=xy;uv.append(u)
   s=np.zeros(len(grid));s[ids]=score;scores.append(s)
  more=triangulate(others,np.stack(uv,axis=1),np.stack(scores,axis=1))
  print(a.id,'pairs',[(c.id,int((s>0).sum())) for c,s in zip(others,scores)],'kept',len(more),sum(len(m[3])>=3 for m in more),flush=True)
  res.extend([(*r,0) for r in more])
 # Remove isolated estimates using local 3D neighbour support in each cloud.
 XYZ=np.array([x[0] for x in res]);tree=cKDTree(XYZ)
 radii=tree.query(XYZ,k=7)[0][:,6];cut=np.median(radii)*4
 kept=[]
 for j,(X,deg,err,obs,key) in enumerate(res):
  if radii[j]>cut:continue
  colors=[frames[i].rgb[int(q[1]),int(q[0])] for i,q,score in obs]
  color=np.median(colors,axis=0).round().astype(int).tolist()
  kept.append([key,*X.round(8),*color,round(float(deg),4),round(float(err),4),
              [[i,*q.round(4),round(float(score),4)] for i,q,score in obs]])
 print('filtered',name,len(kept),'3+',sum(len(p[-1])>=3 for p in kept),'cut',cut,flush=True)
 (src/(name+'-points.json')).write_text(json.dumps(kept,separators=(',',':'))+'\n')
if __name__=='__main__':
 for name in sys.argv[1:] or cameras:section(name)
