"""Try the project's methods on holes of known cause (NASA/TM-2015-218484). Run from the project root.

extract WORK photographs from the two reports in WORK/pdf
tiles WORK   anonymous, randomly rotated tiles of the 18 perforated panels (front photographs in WORK/nasa)
score WORK   compare blind outlines with the known block, flight direction and rival shapes
bullets WORK same comparison on .30 calibre holes, shape only
"""
import sys,json,csv,itertools
from pathlib import Path
import numpy as np,cv2 as cv
from shapely.geometry import Polygon
import shapely as sh
out=Path('evidence/known-damage');out.mkdir(exist_ok=True)
# Measured tilt and roll in degrees, impact speed in ft/s (Table 1). Rolls for DB214 and DB227 were unmeasured. This historical fit uses the planned zero for both.
T={'DB199':(0,-.008,342),'DB201':(44.8,30.22,319.5),'DB202':(44.8,29.128,270.6),'DB203':(44.8,30.263,228),'DB205':(44.8,2.048,274.8),'DB207':(44.8,92.109,322.5),
 'DB208':(44.8,55.945,270.4),'DB209':(44.8,64.846,200.6),'DB210':(44.8,60.854,317.4),'DB214':(44.8,0,318.7),'DB217':(30.6,1.781,269.6),'DB218':(30.6,-1.014,203.4),
 'DB220':(30.6,61.315,268.3),'DB221':(30.6,59.494,200.3),'DB223':(30.6,94.794,263.8),'DB224':(30.6,88.614,208.4),'DB227':(.5,0,310.2),'DB229':(.5,67.622,312.1)}
# Centre and half-size of each hole, picked by eye on a 230-pixel-wide preview.
C={'DB199':(100,133,65),'DB201':(108,132,60),'DB202':(112,135,60),'DB203':(104,130,55),'DB205':(97,143,62),'DB207':(109,150,60),'DB208':(102,130,58),'DB209':(103,127,50),'DB210':(107,130,58),
 'DB214':(110,145,62),'DB217':(107,137,60),'DB218':(107,137,50),'DB220':(103,133,55),'DB221':(108,140,45),'DB223':(100,143,45),'DB224':(125,143,45),'DB227':(110,130,65),'DB229':(112,137,50)}
# Use the image without the dot pattern, which is on the right for DB199.
FRONT=lambda k:k+('B' if k=='DB199' else 'F')+'.png'
CARD=63.4 # Width of the ruler card in mm, from its own 0 to 5 cm scale.
def scale(im):
 """Pixels per mm, from the white ruler card below the hole."""
 h=cv.cvtColor(im,cv.COLOR_BGR2HSV);H,Wd=im.shape[:2];g=cv.GaussianBlur(h[...,2],(5,5),0);roi=g[int(H*.55):]
 best=None
 for t in range(170,250,4):
  m=cv.morphologyEx((roi>t).astype(np.uint8),cv.MORPH_CLOSE,np.ones((15,15)))
  for c in cv.findContours(m,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0]:
   (x,y),(a,b),r=cv.minAreaRect(c);a,b=max(a,b),min(a,b)
   if 250<a<620 and 1.7<a/b<2.3 and cv.contourArea(c)>.93*a*b and (best is None or a*b>best[0]):best=(a*b,a)
 return best[1]/CARD if best else None
def extract(work):
 import pymupdf,re
 [(work/d).mkdir(exist_ok=True) for d in ('nasa','pages')];d=pymupdf.open(work/'pdf/nasa_oblique.pdf')
 for pg in d:
  m=re.search(r'Front \(left\).*?test (DB\d+)',' '.join(pg.get_text().split()))
  if not m:continue
  ims=sorted([(pg.get_image_rects(q[0])[0].x0,q[0]) for q in pg.get_images() if q[3]>500])
  for (_,ref),side in zip(ims,'FB'):
   q=pymupdf.Pixmap(d,ref);q=pymupdf.Pixmap(pymupdf.csRGB,q) if q.n!=3 else q
   cv.imwrite(str(work/'nasa'/(m[1]+side+'.png')),np.frombuffer(q.samples,np.uint8).reshape(q.h,q.w,3)[:,:,::-1])
 d=pymupdf.open(work/'pdf/ADA109290.pdf')
 for n in (18,19):
  q=d[n-1].get_pixmap(dpi=400,colorspace=pymupdf.csGRAY);cv.imwrite(str(work/'pages'/f'hi{n}.png'),np.frombuffer(q.samples,np.uint8).reshape(q.h,q.stride)[:,:q.w])
def tiles(work):
 from tracing_grid import frame
 rng=np.random.default_rng(55);(work/'tiles').mkdir(exist_ok=True);key={}
 for n,k in enumerate(rng.permutation(list(T)),1):
  im=cv.imread(str(work/'nasa'/FRONT(k)));f=im.shape[1]/230;x,y,h=np.array(C[k])*f;s=scale(im)
  # Hide the label and ruler, which would reveal which way up the panel was.
  hsv=cv.cvtColor(im,cv.COLOR_BGR2HSV);m=((hsv[...,0]>20)&(hsv[...,0]<36)&(hsv[...,1]>140)&(hsv[...,2]>110)).astype(np.uint8)
  m=cv.morphologyEx(m,cv.MORPH_OPEN,np.ones((9,9)));hide=np.zeros(im.shape[:2],np.uint8)
  cs=cv.findContours(m,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0]
  if cs:cv.fillPoly(hide,[cv.boxPoints(cv.minAreaRect(max(cs,key=cv.contourArea))).astype(np.int32)],1)
  g=cv.GaussianBlur(hsv[...,2],(5,5),0);w=((g>185)&(hsv[...,1]<40)).astype(np.uint8);w[:int(y+h*.8)]=0
  w=cv.morphologyEx(w,cv.MORPH_CLOSE,np.ones((15,15)));cs=[c for c in cv.findContours(w,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0] if cv.contourArea(c)>25000]
  for c in cs:cv.fillPoly(hide,[cv.boxPoints(cv.minAreaRect(c)).astype(np.int32)],1)
  hide=cv.dilate(hide,np.ones((25,25)));im[hide>0]=(150,150,150)
  r=rng.uniform(0,360);z=400/(h*1.3);M=cv.getRotationMatrix2D((x,y),r,z);M[:,2]+=400-np.array([x,y])
  tile=cv.warpAffine(im,M,(800,800),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE)
  yy,xx=np.mgrid[:800,:800];tile[(xx-400)**2+(yy-400)**2>398**2]=(150,150,150)
  cv.imwrite(str(work/'tiles'/f't{n:02}.png'),frame(tile,np.array([400,400])+rng.uniform(-45,45,2)));key[f't{n:02}']=dict(test=str(k),M=M.tolist(),px_per_mm=s)
  print(k,None if s is None else round(s,2))
 (work/'key.json').write_text(json.dumps(key))
L,B,A=55.88,31.75,20.83 # Block length along flight, height, width in mm.
def centred(q):
 p=Polygon(q);p=p if p.is_valid else p.buffer(0);p=max(p.geoms,key=lambda g:g.area) if p.geom_type!='Polygon' else p
 return np.array(p.exterior.coords)[:-1]-np.array(p.centroid.coords[0])
def iou(a,b):
 a,b=Polygon(a).buffer(0),Polygon(b).buffer(0);return a.intersection(b).area/a.union(b).area
def axis(q):
 q=centred(q);r=np.roll(q,-1,0);c=q[:,0]*r[:,1]-q[:,1]*r[:,0]
 m=np.einsum('i,ijk->jk',c,np.einsum('ij,ik->ijk',q,q)+np.einsum('ij,ik->ijk',r,r)+np.einsum('ij,ik->ijk',q+r,q+r))/24*np.sign(c.sum())
 w,v=np.linalg.eigh(m);return np.degrees(np.arctan2(v[1,1],v[0,1]))%180,np.sqrt(w[1]/w[0])
def width(q):
 h=np.array(sh.MultiPoint(q).convex_hull.exterior.coords);e=np.diff(h,axis=0);e/=np.hypot(*e.T)[:,None];return np.ptp(h@np.stack([-e[:,1],e[:,0]]),axis=0).min()
turn=lambda a,b:min((a-b)%180,(b-a)%180)
def shadow(parts,h,tilt,az):
 t,u=np.radians([tilt,az]);m=np.array([[np.cos(t)*np.cos(u),np.cos(t)*np.sin(u),-np.sin(t)],[-np.sin(u),np.cos(u),0]])
 return centred(sh.union_all([sh.MultiPoint(np.vstack([np.c_[q,np.full(len(q),z)] for z in (-h/2,h/2)])@m.T).convex_hull for q in parts]).exterior.coords[:-1])
def solid(a,b,h,waist=None):
 if waist is None:parts=[np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*[a/2,b/2]]
 else:
  f=np.array([[-1,-1],[0,-waist],[1,-1],[1,1],[0,waist],[-1,1]])*[a/2,b/2];parts=[f[[0,1,4,5]],f[[1,2,3,4]]]
 return [shadow(parts,h,t,z) for t in (0,30,60,90) for z in ((0,) if not t else (0,45,90,135))]
def disk(d):
 t=np.arange(72)*np.pi/36;return [d/2*np.stack([np.cos(t),np.sin(t)],1)]
FAMILY={'True block':solid(A,B,L),'Block 25% smaller':solid(A*.75,B*.75,L*.75),'Block 25% larger':solid(A*1.25,B*1.25,L*1.25),
 'Bow-tie, same envelope':solid(B,A,L,.55),'Mix of three other blocks':solid(20,20,12.5)+solid(15,15,20.5)+solid(32.5,32.5,20),'Mix with a bow-tie':solid(20,20,12.5)+solid(15,15,20.5)+solid(32.5,32.5,20,.55),
 **{f'{d} mm round':disk(d) for d in (20,23,25,27,30,35,40)}}
K=72;TH=(np.arange(K)+.37)*2*np.pi/K;DIR=np.stack([np.cos(TH),np.sin(TH)],1)
def radial(q,dirs=DIR):
 a,b=q.T;da,db=np.roll(a,-1)-a,np.roll(b,-1)-b;den=dirs[:,0,None]*db-dirs[:,1,None]*da;den=np.where(abs(den)<1e-12,1e-12,den)
 r=(a*db-b*da)/den;u=(dirs[:,1,None]*a-dirs[:,0,None]*b)/den
 return abs((np.where((r>0)&(u>=0)&(u<1),np.sign(den)*r*r,0)).sum(1)) # abs: outlines may run either way round
def load(work):
 key=json.loads((work/'key.json').read_text());R={}
 folder=work/'readings' if (work/'readings').exists() else Path('reproduction/widths/readings')
 for f in sorted(folder.glob('*.json')):
  for t,r in json.loads(f.read_text()).items():
   k=key[t];M=np.array(k['M']);p=(np.array(r['outline'],float)-M[:,2])@np.linalg.inv(M[:,:2]).T/k['px_per_mm']
   R.setdefault(f.stem,{})[k['test']]=centred(p)
 return R
def table(name,rows):
 with (out/(name+'.csv')).open('w') as f:
  w=csv.DictWriter(f,rows[0],lineterminator='\n');w.writeheader();w.writerows([{k:round(float(v),4) if isinstance(v,(float,np.floating)) else v for k,v in r.items()} for r in rows])
def squeeze(q,th,ph):
 """Undo the lengthening of a clean cut made at angle th from square-on, travelling along ph in the photograph."""
 d=np.array([np.cos(np.radians(ph)),np.sin(np.radians(ph))]);return q-(q@d)[:,None]*d*(1-np.cos(np.radians(th)))
def score(work):
 R=load(work);names=list(R);json.dump({r:{k:v.round(2).tolist() for k,v in q.items()} for r,q in R.items()},(out/'outlines.json').open('w'),separators=(',',':'))
 rows=[]
 for k,(tilt,roll,speed) in T.items():
  c,s=np.cos(np.radians(roll)),np.sin(np.radians(roll));box=np.array([[-A,-B],[A,-B],[A,B],[-A,B]])/2
  for r in names:
   q=R[r][k];ax,el=axis(q);best={}
   for sg in (1,-1): # The roll sign convention relative to the photograph is not stated, so report both.
    p=box@np.array([[c,sg*s],[-sg*s,c]]);p=p*[1,1/np.cos(np.radians(tilt))];best[sg]=iou(q,centred(p));
    if sg==1:pa=axis(p)[0]
    else:pb=axis(p)[0]
   rows.append(dict(test=k,reader=r,tilt=tilt,roll=roll,speed_fps=speed,area_ratio=Polygon(q).area/(A*B/np.cos(np.radians(tilt))),clean_cut_overlap_plus=best[1],clean_cut_overlap_minus=best[-1],
    axis_from_flight_deg=turn(ax,90) if tilt>1 else np.nan,elongation=el,clean_cut_axis_plus=turn(pa,90),clean_cut_axis_minus=turn(pb,90),readers_overlap=iou(R[names[0]][k],R[names[1]][k])))
 table('holes',rows)
 for r in rows:
  if r['reader']==names[0]:print(*[v if isinstance(v,str) else round(float(v),2) for v in r.values()])
 a=np.array([r['axis_from_flight_deg'] for r in rows if r['tilt']>1]);print('axis error mean/median',a.mean().round(1),np.median(a).round(1),'over 45:',np.mean(a>45).round(2))
 # Fit one shared direction and any orientation per hole, without telling the fit anything about the test.
 res=[];FI={}
 groups={'45 degrees':[k for k in T if T[k][0]>40],'30 degrees':[k for k in T if 20<T[k][0]<40],'Square-on':[k for k in T if T[k][0]<1]}
 bank={}
 for f,pp in FAMILY.items():
  rolls=[0] if 'round' in f else np.arange(0,360,10);b=[]
  for p in pp:
   for t in np.radians(rolls):b.append(p@np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]]))
  bank[f]=(b,np.array([radial(p) for p in b]))
 grid=[(0,0)]+[(th,ph) for th in range(10,75,5) for ph in range(0,180,10)]
 for g,kk in groups.items():
  desc={r:np.array([[radial(squeeze(R[r][k],*d)) for d in grid] for k in kk]) for r in names}
  for f,(b,S) in bank.items():
   for r,o in [names,names[::-1]]:
    X=desc[r];sc=np.empty((len(kk),len(grid)));ix=np.empty_like(sc,int)
    for i in range(len(kk)):
     mn=np.minimum(X[i][:,None],S[None]).sum(-1);v=mn/(X[i].sum(-1)[:,None]+S.sum(-1)[None]-mn);ix[i]=v.argmax(1);sc[i]=v.max(1)
    j=sc.mean(0).argmax();test=[iou(squeeze(R[o][k],*grid[j]),b[ix[i,j]]) for i,k in enumerate(kk)]
    th,ph=grid[j];true=T[kk[0]][0]
    u=lambda t,p:np.array([np.sin(np.radians(t))*np.cos(np.radians(p)),np.sin(np.radians(t))*np.sin(np.radians(p)),np.cos(np.radians(t))])
    # The sheet pattern looks the same for ph and ph+180, so take the nearer of the two.
    ang=min(np.degrees(np.arccos(np.clip(u(th,ph+z)@u(true,90),-1,1))) for z in (0,180))
    res.append(dict(group=g,holes=len(kk),family=f,fitted_on=r,tested_on=o,score=np.mean(test),fitted_tilt=th,fitted_heading=ph,direction_error_deg=ang))
 table('families',res)
 for g in groups:
  print('\n',g)
  for f in FAMILY:
   z=[r for r in res if r['group']==g and r['family']==f];print(f'{f:28}',round(100*np.mean([r['score'] for r in z]),1),[(r['fitted_tilt'],r['fitted_heading'],round(r['direction_error_deg'])) for r in z])
def bullets(work):
 """Shape only, size ignored and true impact angle given: do block shapes also beat a round one on real bullet holes?"""
 # Hole positions in the 400 dpi renderings of pages 18 and 19 of ADA109290 (.30 calibre AP into 2.3 mm 7075-T6).
 F=400/110;B_={'827 fps, 0':(18,448,273,0),'1028 fps, 0':(18,643,271,0),'1615 fps, 0':(18,442,479,0),'2550 fps, 0':(18,625,487,0),'1037 fps, 40':(19,735*1.1,189*1.1,40),'1074 fps, 60':(19,538*1.1,372*1.1,60)}
 names=['Round','True block','Bow-tie, same envelope','Mix of three other blocks'];S={}
 for f in names:
  pp=disk(20) if f=='Round' else FAMILY[f];b=[]
  for q in pp:
   for t in np.radians([0] if f=='Round' else np.arange(0,360,10)):b.append(centred(q@np.array([[np.cos(t),np.sin(t)],[-np.sin(t),np.cos(t)]]))/np.sqrt(Polygon(q).area))
  S[f]=(b,np.array([radial(q) for q in b]))
 def best(q,th,heads):
  o={}
  for f,(b,D) in S.items():
   v=0
   for ph in heads:
    z=centred(squeeze(q,th,ph));z=z/np.sqrt(Polygon(z).buffer(0).area);d=radial(z);m=np.minimum(d,D).sum(1);v=max(v,iou(z,b[(m/(d.sum()+D.sum(1)-m)).argmax()]))
   o[f]=v
  return o
 rows=[];outl={}
 for k,(pg,x,y,th) in B_.items():
  g=cv.imread(str(work/'pages'/f'hi{pg}.png'),0);r=230 if th==60 else 110;c=np.array([x*F,y*F]);w=(g[int(c[1])-r:int(c[1])+r,int(c[0])-r:int(c[0])+r]<128).astype(np.uint8)
  cs=[q for q in cv.findContours(w,cv.RETR_EXTERNAL,cv.CHAIN_APPROX_NONE)[0] if cv.contourArea(q)>250]
  q=max(cs,key=cv.contourArea)[:,0].astype(float);outl[k]=q.tolist();q=centred(q)
  rows.append(dict(cause='bullet',hole=k,tilt=th,narrowest=width(q),**best(q,th,[0] if th==0 else [90]),elongation=axis(q)[1],axis_from_flight_deg=turn(axis(q)[0],90) if th else np.nan))
 R=load(work);r0=list(R)[0]
 for k,(th,roll,sp) in T.items():rows.append(dict(cause='block',hole=k,tilt=th,narrowest=width(R[r0][k])/A,**best(R[r0][k],th,[90]),elongation=axis(R[r0][k])[1],axis_from_flight_deg=turn(axis(R[r0][k])[0],90) if th>1 else np.nan))
 # Relative to a different hole in the print. These entries are NOT object-size ratios.
 # See WIDTH-CHECK.md for the calibration audit and the repeat on adjacent pages.
 ref=next(r['narrowest'] for r in rows if '2550' in r['hole'])
 for r in rows:
  if r['cause']=='bullet':r['narrowest']/=ref
 table('shape-only',rows);json.dump(outl,(out/'bullet-outlines.json').open('w'),separators=(',',':'))
 for r in rows:print(r['cause'],r['hole'],*[round(100*r[f],1) for f in names],('width/reference hole' if r['cause']=='bullet' else 'width/block'),round(r['narrowest'],2),'elong',round(r['elongation'],2),'axis',r['axis_from_flight_deg'])
 for c in ('bullet','block'):print(c,{f:round(100*np.mean([r[f] for r in rows if r['cause']==c]),1) for f in names})
if sys.argv[1]=='bullets':bullets(Path(sys.argv[2]))
if sys.argv[1]=='score':score(Path(sys.argv[2]))
if sys.argv[1]=='tiles':tiles(Path(sys.argv[2]))
if sys.argv[1]=='extract':extract(Path(sys.argv[2]))
