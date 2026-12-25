"""Were the small marks made before or after the openings? Count marks beside each end and side of an opening.
Run after steep-view.py: python scripts/marks-or-holes.py WORK N088.jpg"""
import sys,importlib.util,json,csv
from pathlib import Path
import numpy as np,cv2
WORK=Path(sys.argv[1]);N88=sys.argv[2];sys.path.insert(0,'scripts')
def mod(n,f,a):
 sys.argv=a;q=importlib.util.spec_from_file_location(n,f);m=importlib.util.module_from_spec(q);q.loader.exec_module(m);return m
R=mod('relief','scripts/rim-relief.py',['x','none']);V=mod('sv','scripts/steep-view.py',['x',str(WORK),N88]);s=V.s;unit=s.unit;rng=np.random.default_rng(11)
out=Path('evidence/marks-or-holes');out.mkdir(exist_ok=True);M=np.array(json.load(open('evidence/panel-place/pose.json'))['measured']);K=np.linalg.norm(M[0,:3])*1000/R.MM # relief millimetres to ours
mesh=json.load(open('evidence/assembly/mesh.json'))['July panel'];VX=np.array(mesh['vertices'])[:,:3];F=np.array(mesh['faces']);Z=np.load(WORK/'six.npz');g=V.frozen['trend']
def allowed(v):
 """The parts of a photograph where small-marks.py could have found a mark."""
 im=cv2.imread(str(WORK/f'{v}-grey.png'),0);m=np.zeros_like(im);uv=R.project(v,VX)*2.25-.5
 for t in F:cv2.fillConvexPoly(m,np.int32(np.rint(uv[t])),255)
 m=cv2.erode(m,np.ones((31,31),np.uint8));m[cv2.medianBlur(im,41)<=95]=0
 big=cv2.morphologyEx((im<70).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8));m[cv2.dilate(big,np.ones((25,25),np.uint8))>0]=0;return m
data={}
for v in R.views:
 k=(Z[v+'_inc']<50)&(Z[v+'_L']*Z[v+'_B']>2);data[v]=(allowed(v),Z[v+'_uv'][k],Z[v+'_x'][k])
def slope(i):
 """Streak direction at an opening, in its own plane, pointing up and forward."""
 x=R.x[i]@M[:,:3].T+M[:,3];n=unit(R.normal[i]@M[:,:3].T);u=unit(s.ref-n*(n@s.ref));w=np.cross(n,u);w*=np.sign(w[2]);h=g[0]+(x-s.x0)[[0,2]]@g[1:3];t=unit((np.cos(h)*u+np.sin(h)*w)@M[:,:3]);t=np.array([t@R.E1[i],t@R.E2[i]]);t/=np.hypot(*t);up=(t[0]*R.E1[i]+t[1]*R.E2[i])@M[:,:3].T;return t*np.sign(up[2])
NEAR,FAR=3.,15. # millimetres from the edge
ZONE=['up-forward end','sides','down-aft end'];HALF=75;ax=np.arange(-HALF,HALF+.1,1.);GU,GV=np.meshgrid(ax,ax)
def zones(poly,t):
 """Zone of each cell of a 1 mm grid around an outline: 0, 1, 2 or -1."""
 q=np.int32(np.rint(poly+HALF));m=np.ones(GU.shape,np.uint8);cv2.fillPoly(m,[q],0);d,lab=cv2.distanceTransformWithLabels(m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL)
 zy,zx=np.nonzero(m==0);near=np.zeros((lab.max()+1,2));near[lab[zy,zx]]=np.c_[zx,zy]-HALF;e=np.stack([GU,GV],-1)-near[lab];c=(e@t)/np.maximum(np.hypot(e[...,0],e[...,1]),1e-6);z=np.where(c>.707,0,np.where(c<-.707,2,1));z[(d<NEAR)|(d>FAR)]=-1;return z,m==0
def view(i):
 inc=[];
 for v in R.views:
  e=R.ray(v,np.array([1024.,576.]))[0]-R.x[i];inc.append(np.degrees(np.arccos(e@R.normal[i]/np.linalg.norm(e))))
 return int(np.argmin(inc)),min(inc)
S=[]
for i,k in enumerate(R.ids):
 j,inc=view(i);v=R.views[j]
 if inc>50:print(k,'only seen steeply');continue
 mask,uv,_=data[v];poly=R.onplane(i,v,R.pix('earlier',i)[j])*K;P=R.native(v,R.world(i,np.stack([GU/K,GV/K,0*GU],-1)));ok=cv2.remap(mask,P.astype('f'),None,cv2.INTER_NEAREST)>0
 every=[R.onplane(i,v,R.pix('earlier',o)[j])*K for o in range(len(R.ids))];holes=np.zeros(GU.shape,np.uint8)
 for p in every:
  if abs(p).max()<400:cv2.fillPoly(holes,[np.int32(np.rint(p+HALF))],1)
 grow=cv2.dilate(holes,np.ones((7,7),np.uint8))>0;ok&=~grow;mk=R.onplane(i,v,uv)*K;mk=mk[(abs(mk)<HALF).all(1)];ij=np.int32(np.rint(mk+HALF));C=np.zeros(GU.shape,int);np.add.at(C,(ij[:,1],ij[:,0]),1);C[~ok]=0
 S.append(dict(k=k,v=v,inc=inc,poly=poly,t=slope(i),ok=ok,C=C,hole=grow))
def tally(q,shift=(0,0)):
 z,h=zones(q['poly']+shift,q['t'])
 return np.array([[q['C'][z==a].sum(),(q['ok']&(z==a)).sum()/1e4] for a in range(3)]),h
rows=[];T=np.zeros((3,2))
for q in S:
 a,_=tally(q);T+=a;q['a']=a;rows.append(dict(opening=q['k'],photo=q['v'],view_from_square=round(q['inc']),**{n+x:round(float(y),3) for n,r in zip(ZONE,a) for x,y in zip([' marks',' dm2'],r)}))
print('pooled',[(n,int(r[0]),round(r[1],2),round(r[0]/r[1])) for n,r in zip(ZONE,T)])
ratio=lambda T:np.array([np.log((T[a,0]+.5)/T[a,1]/((T[1,0]+.5)/T[1,1])) for a in(0,2)]+[np.log((T[0,0]+.5)/T[0,1]/((T[2,0]+.5)/T[2,1]))])
bank=[]
for q in S:
 b=[];n=0
 while len(b)<60 and n<4000:
  n+=1;sh=rng.uniform(-45,45,2)
  if np.hypot(*sh)<8 or abs(q['poly']+sh).max()>HALF-FAR:continue
  a,h=tally(q,sh)
  if (h&q['hole']).any() or a[:,1].min()<.5*max(q['a'][:,1].min(),.002):continue
  b.append(a)
 bank.append(b);print(q['k'],q['v'],'marks',q['a'][:,0].astype(int),'controls',len(b),flush=True)
use=[i for i,b in enumerate(bank) if len(b)>=10 and S[i]['a'][:,0].sum()>0];real=sum(S[i]['a'] for i in use);null=np.array([ratio(sum(bank[i][rng.integers(len(bank[i]))] for i in use)) for _ in range(4000)]);obs=ratio(real)
print('openings used',len(use),[(n,int(r[0]),round(r[1],2),round(r[0]/r[1])) for n,r in zip(ZONE,real)])
res=[]
for n,o,c in zip(['up-forward end against sides','down-aft end against sides','up-forward against down-aft end'],obs,null.T):
 res.append(dict(comparison=n,ratio=np.exp(o),control_median=np.exp(np.median(c)),control_low=np.exp(np.percentile(c,5)),control_high=np.exp(np.percentile(c,95)),share_of_controls_as_low=(c<=o).mean()));print({k:x if isinstance(x,str) else round(float(x),3) for k,x in res[-1].items()})
# How strong would shelter have to be to show? Remove a share of the marks at the down-aft end of real shapes placed on unbroken metal.
for cut in(.3,.5,.7):
 h=0
 for _ in range(1500):
  t=sum(bank[i][rng.integers(len(bank[i]))] for i in use).copy();t[2,0]=rng.binomial(int(t[2,0]),1-cut);h+=ratio(t)[1]<np.percentile(null[:,1],5)
 res.append(dict(comparison=f'chance of noticing {int(cut*100)}% shelter at one end',ratio=h/1500,control_median='',control_low='',control_high='',share_of_controls_as_low=''));print('shelter',cut,'noticed',round(h/1500,2))
# How much shelter would the measured edges give, if they had stood before the marks were made?
sec=list(csv.DictReader(open('evidence/rim-relief/sectors.csv')))
def sheltered(q,sign,deg):
 """Cells hidden behind a raised edge from paths coming along sign*t, deg from square."""
 h=np.zeros(8);[h.__setitem__(int(r['sector'])//45,float(r['outline_mm'])*K) for r in sec if r['site']==q['k'] and r['outline_mm'] not in('','nan') and float(r['outline_mm'])>0 and r['confirmed']=='raised']
 hid=np.zeros(GU.shape,bool);inner=np.zeros(GU.shape,np.uint8);cv2.fillPoly(inner,[np.int32(np.rint(q['poly']+HALF))],1);c=q['poly'].mean(0);edge=cv2.morphologyEx(inner,cv2.MORPH_GRADIENT,np.ones((3,3),np.uint8));y,x=np.nonzero(edge)
 for a,b in np.c_[x,y]-HALF:
  l=h[int(np.round(np.degrees(np.arctan2(b-c[1],a-c[0]))/45))%8]*np.tan(np.radians(deg))
  for d in np.arange(0,l,.5):
   p=np.int32(np.rint(np.array([a,b])-sign*q['t']*d+HALF))
   if (p>=0).all() and (p<len(ax)).all():hid[p[1],p[0]]=True
 return hid
for deg in(65,75):
 for name,sign in[('from up and forward',1),('from down and aft',-1)]:
  lost=tot=0;box=[0,0.]
  for q in S:
   z,_=zones(q['poly'],q['t']);b=z==(2 if sign>0 else 0);h=sheltered(q,sign,deg)&q['ok'];den=q['C'][q['ok']&(z>=0)].sum()/max((q['ok']&(z>=0)).sum(),1);tot+=(q['ok']&b).sum()*den;lost+=(h&b).sum()*den;o=h&~(cv2.dilate(np.uint8(cv2.fillPoly(np.zeros(GU.shape,np.uint8),[np.int32(np.rint(q['poly']+HALF))],1)),np.ones((3,3),np.uint8))>0);box[0]+=q['C'][o].sum();box[1]+=o.sum()*den
  res.append(dict(comparison=f'share of end marks the raised edges would hide, paths {name}, {deg} deg from square',ratio=lost/tot,control_median='',control_low='',control_high='',share_of_controls_as_low=''));print(deg,name,'share hidden %.2f'%(lost/tot),'marks in the hidden strips: found %d, expected %.1f if not hidden'%tuple(box))
def tab(n,r):
 with open(out/n,'w') as f:w=csv.DictWriter(f,r[0],lineterminator='\n');w.writeheader();w.writerows([{a:round(float(b),3) if isinstance(b,(float,np.floating)) else b for a,b in q.items()} for q in r])
tab('openings.csv',rows);tab('shelter.csv',res)
