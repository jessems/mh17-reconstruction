"""Small marks and long gouges on a second piece of outer skin, November 2014 originals.
Round fastener heads correct the camera angle. Run: python scripts/second-skin.py FOLDER (N007.jpg ... N082.jpg)"""
import sys,json,csv
from pathlib import Path
import numpy as np,cv2
F=Path(sys.argv[1]);vis_dir=sys.argv[2] if len(sys.argv)>2 else None;out=Path('evidence/neighbour-marks');out.mkdir(exist_ok=True)
K=json.loads(Path('src/neighbour-marks.json').read_text());rng=np.random.default_rng(4)
def shape(e):
 x,y,a,b,t=e;t=np.radians(t);R=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]);l,S=np.log(a/b),None
 return l*np.array([np.cos(2*t),np.sin(2*t)]) # log stretch and its double angle
def field(E,p):
 """Stretch at p: weighted mean of the fastener readings."""
 E=np.array(E);w=1/(((E[:,:2]-p)**2).sum(1)+700.**2);v=(np.array([shape(e) for e in E])*w[:,None]).sum(0)/w.sum();d=(E[:,2]*w).sum()/w.sum()*2
 l=np.hypot(*v);t=np.arctan2(v[1],v[0])/2;R=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]);return R@np.diag([1,np.exp(l)])@R.T,d # undo the squash across the long axis
def moments(M,q):
 l,E=np.linalg.eigh(M@q@M.T);return np.sqrt(l[1]/max(l[0],1e-6)),np.degrees(np.arctan2(E[1,1],E[0,1]))%180,4*np.sqrt(l[1])
def find(g,poly,scale,win,contrast,amin,amax):
 h=cv2.resize(g,None,fx=1/scale,fy=1/scale,interpolation=cv2.INTER_AREA);m=np.zeros_like(h);cv2.fillPoly(m,[np.int32(np.array(poly)/scale)],255);s=cv2.GaussianBlur(h.astype(np.float32),(0,0),1);bg=cv2.medianBlur(h,win).astype(np.float32)
 b=((bg-s>contrast*bg)&(m>0)).astype(np.uint8);n,lab,st,_=cv2.connectedComponentsWithStats(b,connectivity=8);R=[]
 for i in range(1,n):
  x,y,w,H,a=st[i]
  if a<amin or a>amax or m[max(y-3,0):y+H+3,max(x-3,0):x+w+3].min()==0:continue
  yy,xx=np.nonzero(lab[y:y+H,x:x+w]==i);p=np.c_[xx+x,yy+y].astype(float);q=np.cov((p-p.mean(0)).T)+np.eye(2)/12
  if a/(4*np.pi*np.sqrt(np.linalg.det(q)))<.62:continue
  R.append((p.mean(0)*scale,q*scale**2))
 return R
mean=lambda t:np.degrees(np.angle(np.exp(2j*np.radians(t)).mean()))/2%180;coh=lambda t:abs(np.exp(2j*np.radians(t)).mean());dif=lambda a,b:abs((a-b+90)%180-90)
rows=[];allm=[]
# Fasteners left out: should come back round
T=[]
for k,E in K['fasteners']['photos'].items():
 for i,e in enumerate(E):
  if len(E)<3:continue
  M,d=field(E[:i]+E[i+1:],np.array(e[:2]));t=np.radians(e[4]);R=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]);T.append(dict(photo=k,fastener=i,before=e[2]/e[3],after=moments(M,R@np.diag([e[2]**2,e[3]**2])@R.T)[0]))
print('fastener length/width before',np.median([t['before'] for t in T]).round(2),'after, left out',np.median([t['after'] for t in T]).round(2),'max',max(t['after'] for t in T))
for k,E in K['fasteners']['photos'].items():
 im=cv2.imread(str(F/f'{k}.jpg'));g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY);poly=K['november_paint'][k]
 for size,args in [('small',(2,41,.16,16,900)),('large',(8,61,.16,40,6000))]:
  r=[]
  for p,q in find(g,poly,*args):
   if min(np.hypot(*(p-np.array(e[:2]))) for e in E)<1.3*E[0][2]:continue # fastener rims
   M,d=field(E,p);a,t,L=moments(M,q);L/=d
   if (size=='small' and .04<L<.5) or (size=='large' and L>.8):r.append((*p,a,t,L,moments(np.eye(2),q)[1]))
  r=np.array(r).reshape(-1,6);z=r[r[:,2]>2.2];th=z[:,3]
  rows.append(dict(photo=k,size=size,marks=len(r),long_marks=len(z),angle_deg=mean(th) if len(z) else np.nan,alignment=coh(th) if len(z) else np.nan,chance=np.percentile([coh(rng.uniform(0,180,len(z))) for _ in range(500)],95) if len(z) else np.nan));allm+=[(k,size,*u) for u in r]
  if vis_dir:
   for u in z:
    t=np.radians(u[5]);v=np.array([np.cos(t),np.sin(t)])*(45 if size=='small' else 170);cv2.line(im,tuple(int(c) for c in u[:2]-v),tuple(int(c) for c in u[:2]+v),(40,90,255) if size=='small' else (255,200,40),7 if size=='small' else 16)
 if vis_dir:cv2.imwrite(f'{vis_dir}/v-{k}.jpg',cv2.resize(im,(1150,647),interpolation=cv2.INTER_AREA))
 a,b=rows[-2:];print(k,'small %d of %d: %.0f° align %.2f (chance %.2f) | large %d of %d: %.0f° align %.2f (chance %.2f) | apart %.0f°'%(a['long_marks'],a['marks'],a['angle_deg'],a['alignment'],a['chance'],b['long_marks'],b['marks'],b['angle_deg'],b['alignment'],b['chance'],dif(a['angle_deg'],b['angle_deg'])))
def tab(n,r):
 with (out/n).open('w') as f:w=csv.DictWriter(f,r[0],lineterminator='\n');w.writeheader();w.writerows([{a:(round(float(b),4) if isinstance(b,(float,np.floating)) else b) for a,b in x.items()} for x in r])
tab('second-skin.csv',rows);tab('fasteners.csv',T);tab('second-skin-marks.csv',[dict(zip('photo size x y ratio angle_deg length_in_heads image_angle_deg'.split(),m)) for m in allm])
# Long gouges marked by hand from end to end. Same letters in N007 and N011 are the same gouge.
def bearing(E,q,noise=0):
 q=np.array(q,float)+rng.normal(0,noise,4) if noise else np.array(q,float);M,d=field(E,(q[:2]+q[2:])/2);v=M@(q[2:]-q[:2]);return np.degrees(np.arctan2(v[1],v[0]))%180,np.hypot(*v)/d
O=[]
for k,g in K['gouges'].items():
 E=K['fasteners']['photos'][k];raw=lambda q:np.degrees(np.arctan2(q[3]-q[1],q[2]-q[0]))%180
 b={n:bearing(E,q) for n,q in g.items()};t=np.array([b[n][0] for n in g if n!='seam']);c=[coh(np.array([bearing([E[j] for j in rng.integers(0,len(E),len(E))],q,15)[0] for n,q in g.items() if n!='seam'])) for _ in range(300)]
 ch=np.percentile([coh(rng.uniform(0,180,len(t))) for _ in range(4000)],95)
 print(k,'gouges',len(t),'%.0f° align %.2f [%.2f-%.2f] chance %.2f'%(mean(t),coh(t),*np.percentile(c,[5,95]),ch),{n:round(b[n][0]) for n in g})
 for n,q in g.items():
  s=[] if 'seam' not in g else [abs(dif(bearing(e,q,15)[0],bearing(e,g['seam'],15)[0])) for _ in range(300) for e in [[E[j] for j in rng.integers(0,len(E),len(E))]]]
  O.append(dict(photo=k,mark=n,image_angle=raw(q),sheet_angle=b[n][0],length_in_heads=b[n][1],to_seam=dif(b[n][0],b['seam'][0]) if 'seam' in g else '',low=np.percentile(s,5) if s else '',high=np.percentile(s,95) if s else ''))
tab('gouges.csv',O)
for n in 'ABC':print(n,'angle to seam',[(o['photo'],round(o['to_seam']),round(o['low']),round(o['high']),'length %.1f'%o['length_in_heads']) for o in O if o['mark']==n and o['photo'] in('N007','N011')])
