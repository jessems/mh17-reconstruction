"""Shape of every small dark mark on the July panel, corrected to the sheet. Run: python scripts/small-marks.py WORK"""
import sys,json
from pathlib import Path
import numpy as np,cv2
sys.path.insert(0,'scripts')
WORK=Path(sys.argv[1]);sys.argv=sys.argv[:1]
import census as C
norm=lambda x:np.linalg.norm(x,axis=-1);unit=lambda x:x/norm(x)[...,None]
mesh=json.loads(Path('evidence/assembly/mesh.json').read_text())['July panel'];V=np.array(mesh['vertices'])[:,:3];F=np.array(mesh['faces'])
M=np.array(json.loads(Path('evidence/panel-place/pose.json').read_text())['measured']);S=np.linalg.norm(M[0,:3])
fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]);vn=np.zeros_like(V)
for i in range(3):np.add.at(vn,F[:,i],fn)
def sheet_normals(r):
 N=[]
 for v,g in zip(V,vn):
  P=V[norm(V-v)<r];w=np.linalg.svd(P-P.mean(0))[2][2];N.append(w if w@g>0 else -w)
 return np.array(N)
SN=sheet_normals(.12)
BLUR=1. # px, smoothing applied before thresholding; also removed again from the moments
def marks(v,contrast=14):
 g=cv2.imread(str(WORK/f'{v}-grey.png'),0);uv=C.project(v,V)*2.25-.5;m=np.zeros_like(g)
 for t in F:cv2.fillConvexPoly(m,np.int32(np.rint(uv[t])),255)
 m=cv2.erode(m,np.ones((31,31),np.uint8));f=g.astype(np.float32);bg=cv2.medianBlur(g,41).astype(np.float32);d=bg-cv2.GaussianBlur(f,(0,0),BLUR)
 b=((d>contrast*bg/150)&(m>0)&(bg>95)).astype(np.uint8)
 big=cv2.morphologyEx((g<70).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8));b[cv2.dilate(big,np.ones((25,25),np.uint8))>0]=0
 n,lab,st,cen=cv2.connectedComponentsWithStats(b,connectivity=8);R=[]
 for i in range(1,n):
  x,y,w,h,a=st[i]
  if a<20 or a>900 or max(w,h)>110:continue
  yy,xx=np.nonzero(lab[y:y+h,x:x+w]==i);p=np.c_[xx+x,yy+y].astype(float);q=np.cov((p-p.mean(0)).T)
  if a/(4*np.pi*np.sqrt(max(np.linalg.det(q),1e-6)))<.72:continue # solid ellipse gives 1; bent and forked shapes give less
  R.append((*p.mean(0),q[0,0],q[0,1],q[1,1],a))
 R=np.array(R);p=R[:,:2];o,d=C.ray(v,(p+.5)/2.25);X=[];N=[]
 for q,r in zip(p,d):
  k=np.argsort(norm(uv-q))[:8];c=V[k].mean(0);w=unit(SN[k].sum(0));X.append(o+r*(((c-o)@w)/(r@w)));N.append(w)
 X,N=np.array(X),np.array(N);cam=o;e1=unit(np.cross(N,[0.3,.5,.8]));e2=np.cross(N,e1);h=1e-3
 J=np.stack([(C.project(v,X+h*e)-C.project(v,X-h*e))*2.25/(2*h) for e in (e1,e2)],2) # px per July unit
 K=np.linalg.inv(J);Q=np.stack([np.stack([R[:,2],R[:,3]],1),np.stack([R[:,3],R[:,4]],1)],1)
 Qs=K@Q@K.transpose(0,2,1)*(S*1000)**2 # mm^2
 l,E=np.linalg.eigh(Qs);t=E[:,0,1,None]*e1+E[:,1,1,None]*e2
 inc=np.degrees(np.arccos(abs((unit(cam-X)*N).sum(1))));det=abs(np.linalg.det(J))
 out=dict(uv=p,x=X@M[:,:3].T+M[:,3],n=unit(N@M[:,:3].T),t=unit(t@M[:,:3].T),L=4*np.sqrt(l[:,1]),B=4*np.sqrt(np.maximum(l[:,0],1e-6)),inc=inc,px=R[:,5],mmpp=S*1000/np.sqrt(det))
 k=inc<60;return {a:b[k] for a,b in out.items()}
if __name__=='__main__':
 D={v:marks(v) for v in ['J007','J012','J015']};np.savez(WORK/'pits.npz',**{f'{v}_{k}':a for v,d in D.items() for k,a in d.items()})
 for v,d in D.items():
  r=d['L']/d['B'];s=(d['L']*d['B']>3)&(d['L']*d['B']<25);print(v,len(r),'mm/px',np.median(d['mmpp']).round(2),'size-matched',s.sum())
  for a in np.arange(1.8,3.4,.2):
   k=s&(d['x'][:,0]>=a)&(d['x'][:,0]<a+.2)
   if k.sum()>8:print('  aft %.1f n %d aspect median %.2f  share>2.5 %.2f  inc %.0f  width %.1f length %.1f px %.0f'%(a,k.sum(),np.median(r[k]),(r[k]>2.5).mean(),np.median(d['inc'][k]),np.median(d['B'][k]),np.median(d['L'][k]),np.median(d['px'][k])))
