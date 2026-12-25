"""Streaks on the strip beside the front ring: measure in N088, place with X16, combine with the roadside panel.
Run: python scripts/ring-strip.py N088.jpg [PICTURE.jpg]"""
import sys,json,csv
from pathlib import Path
import numpy as np,cv2
src=sys.argv[1];pic=sys.argv[2] if len(sys.argv)>2 else None;sys.argv=sys.argv[:1];sys.path.insert(0,'scripts')
import assembly as A
out=Path('evidence/ring-strip');out.mkdir(exist_ok=True);K=json.loads(Path('src/ring-strip.json').read_text());rng=np.random.default_rng(5)
unit=lambda x:x/np.linalg.norm(x,axis=-1)[...,None]
c=cv2.rotate(cv2.imread(src)[450:1950,1950:4150],cv2.ROTATE_90_CLOCKWISE);g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY)
P,Q=np.array(K['matches']['N088']),np.array(K['matches']['X16']);E=np.array(K['fasteners'])
# ---- streaks: dark, solid, elongated
sm=cv2.GaussianBlur(g.astype(np.float32),(0,0),1);bg=cv2.medianBlur(g,41).astype(np.float32);m=np.zeros_like(g);cv2.fillPoly(m,[np.int32(K['paint'])],255)
b=((bg-sm>.13*bg)&(m>0)).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(b,connectivity=8);R=[]
for i in range(1,n):
 x,y,w,h,a=st[i]
 if a<22 or a>4000:continue
 yy,xx=np.nonzero(lab[y:y+h,x:x+w]==i);p=np.c_[xx+x,yy+y].astype(float);q=np.cov((p-p.mean(0)).T)+np.eye(2)/12
 if a/(4*np.pi*np.sqrt(np.linalg.det(q)))<.62 or min(np.hypot(*(E[:,:2]-p.mean(0)).T)/E[:,2])<1.4:continue
 R.append((*p.mean(0),q[0,0],q[0,1],q[1,1]))
R=np.array(R)
def squash(E):
 """Mean log stretch of the round fasteners; returns the matrix taking N088 pixels to the flat sheet."""
 l=np.log(E[:,2]/E[:,3]);t=2*np.radians(E[:,4]);v=np.array([(l*np.cos(t)).mean(),(l*np.sin(t)).mean()]);k=np.hypot(*v);t=np.arctan2(v[1],v[0])/2;r=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]);return r@np.diag([1,np.exp(k)])@r.T
mean=lambda t:np.degrees(np.angle(np.exp(2j*np.radians(t)).mean()))/2%180;coh=lambda t:abs(np.exp(2j*np.radians(t)).mean());dif=lambda a,b:abs((a-b+90)%180-90)
def lines(M,cut=2.2):
 q=np.stack([np.stack([R[:,2],R[:,3]],1),np.stack([R[:,3],R[:,4]],1)],1);l,V=np.linalg.eigh(M@q@M.T);r=np.sqrt(l[:,1]/l[:,0]);return np.degrees(np.arctan2(V[:,1,1],V[:,0,1]))%180,r,r>cut
M=squash(E);th,r,L=lines(M);print('marks',len(R),'long',L.sum(),'sheet angle %.1f align %.2f'%(mean(th[L]),coh(th[L])),'within 20°: %.2f'%(dif(th[L],mean(th[L]))<20).mean())
# ---- how the strip faces, from its shape in X16
cam=A.cam['H16'];f=cam['focal']*2.88;pp=cam['pp']*2.88;Rm=cam['M'][:,:3]@np.linalg.inv(A.air[:,:3]);Rm/=np.cbrt(np.linalg.det(Rm)) # aircraft axes -> camera axes
centre=np.array([740.,1250.])
def pose(P,Q,E,ang):
 """Returns outward normal, and the 3D direction of the sheet line at angle ang (degrees, flat sheet)."""
 H=cv2.findHomography(P,Q,0)[0];z=lambda p:(lambda u:u[:2]/u[2])(H@np.r_[p,1]);q0=z(centre);J=np.stack([(z(centre+d)-z(centre-d))/2 for d in np.eye(2)],1)@np.linalg.inv(squash(E)) # X16 px per flat unit
 v=unit(np.r_[(q0-pp)/f,1]);e1=unit(np.cross([0,1,0],v));e2=np.cross(v,e1);G=np.c_[e1,e2] # small camera turn so the sight line is the axis
 T=np.stack([[ (np.eye(3)[i]-(q0-pp)[i]/f*np.eye(3)[2])@e for e in (e1,e2)] for i in (0,1)]);J=np.linalg.inv(T)@J
 U,s,W=np.linalg.svd(J);phi=np.arccos(s[1]/s[0]);sol=[]
 for sg in (1,-1):
  a=W.T@np.diag([1,1]) # sheet axes
  B=np.zeros((3,2));B[:,0]=G@U[:,0];B[:,1]=np.cos(phi)*(G@U[:,1])+sg*np.sin(phi)*v # 3D images of the two principal sheet axes
  t=B@(W@np.array([np.cos(np.radians(ang)),np.sin(np.radians(ang))]));nn=np.cross(B[:,0],B[:,1]);nn*=-np.sign(nn@v);sol.append((nn@Rm,t@Rm))
 return sol,np.degrees(phi)
sol,phi=pose(P,Q,E,mean(th[L]));print('tilt from the sight line %.0f'%phi);[print('  normal',unit(a).round(2),'streak',unit(b).round(2)) for a,b in sol]
if __name__=='__main__':
 vis=c.copy()
 for u,t,k in zip(R,th,L):
  if k:
   e=np.linalg.inv(M)@[np.cos(np.radians(t)),np.sin(np.radians(t))];e=e/np.hypot(*e)*26;cv2.line(vis,tuple(int(z) for z in u[:2]-e),tuple(int(z) for z in u[:2]+e),(40,90,255) if dif(t,mean(th[L]))<20 else (255,200,40),4)
 cv2.imwrite(str(out/'streaks.jpg'),cv2.resize(vis,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA),[1,84])
def solve(NN,TT):
 """Direction shared by two path planes (each spanned by a surface normal and its streak). Returned as travel, into both surfaces."""
 d=np.cross(np.cross(NN[0],TT[0]),np.cross(NN[1],TT[1]));s=np.linalg.norm(d);d=d/s;d*=-np.sign(d@NN[0]);return d,[float(-d@n) for n in NN],s
if __name__=='__main__':
 import csv
 F=list(csv.DictReader(open('evidence/small-marks/marks.csv')));Xp=np.array([[float(q[k]) for k in ('aft','right','up')] for q in F]);ang=np.array([float(q['angle_deg']) for q in F]);rat=np.array([float(q['length_mm'])/float(q['width_mm']) for q in F])
 S=json.loads(Path('evidence/assembly/mesh.json').read_text())['July panel'];Pm=np.array(json.loads(Path('evidence/panel-place/pose.json').read_text())['measured']);V=np.array(S['vertices'])[:,:3]@Pm[:,:3].T+Pm[:,3]
 def panel(centre,rad,angle):
  p=V[np.linalg.norm(V-centre,axis=1)<rad];n=np.linalg.svd(p-p.mean(0))[2][2];n*=-np.sign(n[1]);u=unit(np.array([1.,0,0])-n*n[0]);w=np.cross(n,u);w*=np.sign(w[2]);a=np.radians(angle);return n,np.cos(a)*u+np.sin(a)*w
 def report(tag,sel):
  a0=mean(ang[sel]);ce=Xp[sel].mean(0);n1,t1=panel(ce,.45,a0);s,_=pose(P,Q,E,mean(th[L]));s=[x for x in s if x[0][1]<0][0];d,inn,sn=solve([n1,s[0]],[t1,s[1]]);B=[]
  Zl=np.flatnonzero(L);Sl=np.flatnonzero(sel)
  for _ in range(600):
   i=rng.integers(0,len(P),len(P));j=rng.integers(0,len(E),len(E));k=rng.choice(Zl,len(Zl))
   if len(set(i))<7:continue
   try:o,_=pose(P[i]+rng.normal(0,3,P[i].shape),Q[i],E[j],mean(th[k])+rng.normal(0,4))
   except Exception:continue
   o=[x for x in o if x[0][1]<0]
   if not o:continue
   n2,t2=panel(ce+rng.normal(0,.05,3),rng.uniform(.25,.5),mean(ang[rng.choice(Sl,len(Sl))])+rng.normal(0,4))
   e,q,_=solve([n2,o[0][0]],[t2,o[0][1]]);B.append((*e,*q))
  B=np.array(B);az=lambda d:np.degrees(np.arctan2(-d[1],-d[0])) # where it came from
  c=np.degrees(np.arccos(np.clip(B[:,:3]@d,-1,1)));print(tag,'panel slope %.0f'%a0,'normal',n1.round(2),'| strip normal',s[0].round(2),'streak',s[1].round(2),'\n  travel',d.round(2),'into panel %.2f strip %.2f'%tuple(inn),'both inward in %.0f%%'%(100*((B[:,3]>0)&(B[:,4]>0)).mean()),'spread median %.0f 90%% %.0f'%(np.median(c),np.percentile(c,90)));return d,inn,B
 long=rat>2.2;ok=dif(ang,mean(ang[long]))<200
 report('all long',long);report('front half',long&(Xp[:,0]<2.4));report('rear half',long&(Xp[:,0]>=2.4));report('nearest 30 cm',long&(Xp[:,0]<2.25))
 o,dd=A.ray('H16',cv2.findHomography(P,Q,0)[0]@np.r_[centre,1]/(cv2.findHomography(P,Q,0)[0]@np.r_[centre,1])[2]*1 if False else (lambda u:u[:2]/u[2]/2.88)(cv2.findHomography(P,Q,0)[0]@np.r_[centre,1]))
 o=A.xform(A.air,o);dd=dd@A.air[:,:3].T
 for x in (1.0,1.1,1.2,1.3):print('strip centre if aft =',x,(o+dd*(x-o[0])/dd[0]).round(2))
