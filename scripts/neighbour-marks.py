"""Small dark marks on the pieces around the July panel, measured in the 5184 px hangar photograph X16.
Run: python scripts/neighbour-marks.py X16.jpg"""
import sys,json,csv
from pathlib import Path
import numpy as np,cv2
X16=sys.argv[1];OUT=sys.argv[2] if len(sys.argv)>2 else None;sys.argv=sys.argv[:1];sys.path.insert(0,'scripts')
import assembly as A
out=Path('evidence/neighbour-marks');out.mkdir(exist_ok=True)
norm=lambda x:np.linalg.norm(x,axis=-1);unit=lambda x:x/norm(x)[...,None]
I=np.linalg.inv(A.h(A.air))[:3];K=2.88
def P(x):return A.project('H16',A.xform(I,x))*K
def ray(p):
 o,d=A.ray('H16',np.asarray(p)/K);return A.xform(A.air,o),unit(d@A.air[:,:3].T)
mesh=json.loads(Path('evidence/assembly/mesh.json').read_text());mv=lambda k,s=1:np.array(mesh[k]['vertices'])[:,:3]*[1,s,1]
# Hand-drawn regions in X16 pixels. They follow visible edges, not the marks.
REG=json.loads(Path('src/neighbour-marks.json').read_text())['regions']
img=cv2.imread(X16);g=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY);f=g.astype(np.float32);sm=cv2.GaussianBlur(f,(0,0),1.);bg=cv2.medianBlur(g,31).astype(np.float32)
def surface(name):
 k=REG[name];V=mv(k['mesh'],-1 if k.get('mirror') else 1);return V
def detect(poly,contrast=.13,sign=1):
 m=np.zeros_like(g);cv2.fillPoly(m,[np.int32(poly)],255);m=cv2.erode(m,np.ones((7,7),np.uint8));d=(bg-sm)*sign
 b=((d>contrast*bg)&(m>0)).astype(np.uint8);n,lab,st,cen=cv2.connectedComponentsWithStats(b,connectivity=8);R=[]
 for i in range(1,n):
  x,y,w,h,a=st[i]
  if a<14 or a>700 or max(w,h)>80:continue
  yy,xx=np.nonzero(lab[y:y+h,x:x+w]==i);p=np.c_[xx+x,yy+y].astype(float);q=np.cov((p-p.mean(0)).T);l,E=np.linalg.eigh(q)
  if a/(4*np.pi*np.sqrt(max(np.linalg.det(q),1e-6)))<.68:continue
  R.append((*p.mean(0),*E[:,1],np.sqrt(l[1]/max(l[0],.08)),a))
 return np.array(R).reshape(-1,6)
def local(V,p):
 """Smoothed local plane of the surface where the sight line meets it."""
 U=P(V);k=np.argsort(norm(U-p))[:25];c=V[k].mean(0);n=np.linalg.svd(V[k]-c)[2][2];return c,n
def lift(V,p,e):
 X=[];T=[];N=[]
 for q,t in zip(p,e):
  c,n=local(V,q);o,d=ray(np.array([q-3*t,q,q+3*t]));z=o+d*(((c-o)@n)/(d@n))[:,None];X.append(z[1]);T.append(unit(z[2]-z[0]));n=n*np.sign((o-c)@n);N.append(n)
 return np.array(X),np.array(T),np.array(N)
mean=lambda t:np.degrees(np.angle(np.exp(2j*np.radians(t)).mean()))/2%180;coh=lambda t:abs(np.exp(2j*np.radians(t)).mean())
if __name__=='__main__':
 rows=[];vis=img.copy();summ=[]
 pose=np.array(json.loads(Path('evidence/panel-place/pose.json').read_text())['measured'])
 for k,r in REG.items():
  R=detect(r['poly']);V=mv(k)@pose[:,:3].T+pose[:,3] if k=='July panel' else surface(k);th=[];ra=[];inc=[]
  for q in R:
   c,nn=local(V,q[:2]);o,d=ray(q[:2]);x=o+d*(((c-o)@nn)/(d@nn));e1=unit(np.cross(nn,[.3,.5,.8]));e2=np.cross(nn,e1);J=np.linalg.inv(np.stack([(P(x+1e-3*e)-P(x-1e-3*e))/2 for e in(e1,e2)],1))
   e=q[2:4];n2=np.array([-e[1],e[0]]);l=q[5]/np.pi/4;Q=l*q[4]*np.outer(e,e)+l/q[4]*np.outer(n2,n2);w,E=np.linalg.eigh(J@Q@J.T);t=E[0,1]*e1+E[1,1]*e2
   u=unit(np.array([1.,0,0])-nn*nn[0]);v=np.cross(nn,u);v*=np.sign(v[2]);th.append(np.degrees(np.arctan2(t@v,t@u))%180);ra.append(np.sqrt(w[1]/w[0]));inc.append(np.degrees(np.arccos(abs(d@nn))))
  th,ra=np.array(th),np.array(ra);z=th[ra>1.8];s=dict(region=k,view_angle_deg=np.median(inc),marks=len(R),long_marks=len(z),sheet_angle_deg=mean(z),alignment=coh(z),chance_p=np.exp(-len(z)*coh(z)**2));summ.append(s);print({a:(round(float(b),3) if not isinstance(b,str) else b) for a,b in s.items()});e=R[R[:,4]>1.8]
  cv2.polylines(vis,[np.int32(r['poly'])],True,(255,255,0),4)
  for q in e:cv2.line(vis,tuple(int(z) for z in q[:2]-q[2:4]*14),tuple(int(z) for z in q[:2]+q[2:4]*14),(40,90,255),4)
  rows+=[dict(region=k,x=q[0],y=q[1],dx=q[2],dy=q[3],ratio=q[4],pixels=q[5]) for q in R]
 for n,r in [('marks',rows),('regions',summ)]:
  with (out/f'hangar-{n}.csv').open('w') as h:w=csv.DictWriter(h,r[0],lineterminator='\n');w.writeheader();w.writerows([{a:(round(float(b),4) if not isinstance(b,str) else b) for a,b in x.items()} for x in r])
 if OUT:cv2.imwrite(OUT,cv2.resize(vis[700:2500,600:4900],None,fx=.46,fy=.46,interpolation=cv2.INTER_AREA))
