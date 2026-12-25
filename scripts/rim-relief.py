"""Does the sheet rise or sink towards each opening? Run from the project root.

images  save grey originals once
sheet   match surface texture between photographs at trial heights, leaving every opening out
rim     triangulate the outlines themselves, for each independent reading
Heights are nominal frontal millimetres. Positive is towards the cameras, the painted outer face.
"""
import sys,json,csv
import os
from pathlib import Path
import numpy as np,cv2 as cv
sys.path.insert(0,'scripts')
cmd=sys.argv[1];args=sys.argv[2:];sys.argv=sys.argv[:1]
import prediction as P
from census import ray,project
out=Path('evidence/rim-relief');out.mkdir(exist_ok=True)
work=Path(os.environ.get('MH17_RESEARCH', 'research')) / 'retrace'
ids,views,x=P.ids,P.views,P.x;MM=1000*P.norm(P.mat[0,:3]);cv.setNumThreads(1)
data=json.loads(Path('evidence/retrace/readings.json').read_text())
READERS=['earlier']+list(data['readers']);PAIRS=[(0,1),(0,2),(1,2)]
native=lambda v,X:project(v,X)*2.25-.5
normal=P.original()[0].copy();basis=np.array(P.read('evidence/trace/model')['basis'])
eyes=[ray(v,np.array([1024.,576.]))[0] for v in views]
normal*=np.sign(((np.mean(eyes,0)-x)*normal).sum(1))[:,None]
E1=P.unit(basis[:,0]-normal*(normal@basis[:,0])[:,None]);E2=np.cross(normal,E1)
_old=[[native(v,o+d*4) for v,(o,d) in zip(views,ps)] for ps in P.polygons()]
def pix(reader,i):
 return _old[i] if reader=='earlier' else [np.array(data['readers'][reader][ids[i]][v]['outline']) for v in views]
def world(i,uvh):
 u=np.asarray(uvh,float)/MM;return x[i]+u[...,0:1]*E1[i]+u[...,1:2]*E2[i]+u[...,2:3]*normal[i]
def onplane(i,v,p,h=0.):
 o,d=ray(v,(np.asarray(p)+.5)/2.25);c=x[i]+normal[i]*h/MM
 q=o+d*(((c-o)@normal[i])/(d@normal[i]))[...,None]-x[i]
 return np.stack([q@E1[i],q@E2[i]],-1)*MM
def table(name,rows):
 with (out/(name+'.csv')).open('w') as f:
  w=csv.DictWriter(f,rows[0],lineterminator='\n');w.writeheader()
  w.writerows([{k:round(float(v),4) if isinstance(v,(float,np.floating)) else v for k,v in r.items()} for r in rows])
STEP=.3;HS=np.arange(-9,9.01,.3);WIN=17 # 5.1 mm window
def heights(i,ims,masks,box):
 """Best height per cell, for all pairs together and for each pair alone."""
 a,b,c,d=box;U,V=np.meshgrid(np.arange(a,c,STEP),np.arange(b,d,STEP))
 Z=np.full((4,len(HS))+U.shape,-1.,np.float32);D=np.zeros((len(HS),)+U.shape,np.float32)
 bf=lambda q:cv.boxFilter(q,-1,(WIN,WIN),normalize=True,borderType=cv.BORDER_CONSTANT)
 for hi,h in enumerate(HS):
  X=world(i,np.stack([U,V,np.full_like(U,h)],-1));S=[];M=[];dist=[]
  for v,im,m in zip(views,ims,masks):
   q=native(v,X).astype('f')
   S.append(cv.remap(im,q,None,cv.INTER_LINEAR));m=(cv.remap(m,q,None,cv.INTER_LINEAR)<.02).astype('f');M.append(m)
   dist.append(cv.distanceTransform(m.astype(np.uint8),cv.DIST_L2,5)*STEP)
  D[hi]=np.min(dist,0);allm=M[0]*M[1]*M[2];n=bf(allm);good=n>.3;n=np.maximum(n,1e-6)
  mu=[bf(s*allm)/n for s in S];var=[np.maximum(bf(s*s*allm)/n-m*m,0) for s,m in zip(S,mu)]
  for k,(p,q) in enumerate(PAIRS):
   z=(bf(S[p]*S[q]*allm)/n-mu[p]*mu[q])/np.sqrt(var[p]*var[q]+1.)
   Z[k+1,hi]=np.where(good&(var[p]>6)&(var[q]>6),z,-1)
  Z[0,hi]=np.where((Z[1:,hi]>-1).all(0),Z[1:,hi].mean(0),-1)
 j=Z.argmax(1);best=np.take_along_axis(Z,j[:,None],1)[:,0]
 jj=np.clip(j,1,len(HS)-2);l,m,r=[np.take_along_axis(Z,(jj+k)[:,None],1)[:,0] for k in (-1,0,1)]
 den=l-2*m+r;H=HS[jj]+np.where(abs(den)>1e-6,np.clip(.5*(l-r)/np.where(abs(den)>1e-6,den,1),-.5,.5),0)*(HS[1]-HS[0])
 edge=(j<1)|(j>len(HS)-2)
 ok=(best[0]>.6)&~edge[0]&(np.ptp(H[1:],axis=0)<1.8)&~edge[1:].any(0)
 return U,V,H[0],ok,np.take_along_axis(D,j[0][None],0)[0],best[0]
def plane(u,v,h):
 A=np.c_[u,v,np.ones_like(u)];w=np.ones(len(h),bool)
 for _ in range(6):
  c=np.linalg.lstsq(A[w],h[w],rcond=None)[0];r=h-A@c;s=1.483*np.median(abs(r[w]));w=abs(r)<max(.5,2.5*s)
 return c,1.483*np.median(abs(r[w]))
def summarise(U,V,H,ok,D,centre):
 far=ok&(D>7)&(D<24)
 if far.sum()<250:return None
 c,noise=plane(U[far],V[far],H[far]);R=H-(U*c[0]+V*c[1]+c[2]);az=np.degrees(np.arctan2(V-centre[1],U-centre[0]))%360;rows=[]
 for s in range(8):
  row=dict(sector=s*45)
  for lab,a,b in [('near',.3,2.5),('mid',2.5,5),('outer',5,8)]:
   m=ok&(D>a)&(D<=b)&(az>=s*45)&(az<s*45+45);row[lab+'_mm']=np.median(R[m]) if m.sum()>=12 else np.nan;row[lab+'_cells']=int(m.sum())
  rows.append(row)
 return c,noise,rows
def load():return [cv.imread(str(work/(v+'-grey.png')),0).astype('f') for v in views]
def images():
 import zipfile,hashlib
 src={r['view']:r for r in csv.DictReader(open('evidence/repeat/sources.csv'))}
 with zipfile.ZipFile(args[0]) as z:
  for v in views:
   raw=z.read(src[v]['source']);assert hashlib.sha256(raw).hexdigest()==src[v]['source_sha256']
   cv.imwrite(str(work/(v+'-grey.png')),cv.imdecode(np.frombuffer(raw,np.uint8),0))
def fill(polys):
 m=np.zeros((2592,4608),np.uint8)
 for p in polys:cv.fillPoly(m,[np.rint(p).astype(np.int32)],1)
 return m
def sheet():
 ims=load();holes=[fill([pix(r,i)[j] for i in range(17) for r in READERS]) for j in range(3)]
 dil=[cv.dilate(m,np.ones((3,3),np.uint8)).astype('f') for m in holes]
 rng=np.random.default_rng(4);rows=[];ctrl=[];info={}
 for i,k in enumerate(ids):
  flat=[onplane(i,v,pix(r,i)[j]) for r in READERS for j,v in enumerate(views)];pts=np.vstack(flat)
  lo,hi=pts.min(0),pts.max(0);centre=np.mean([np.mean(f,0) for f in flat],0)
  U,V,H,ok,D,z=heights(i,ims,dil,[*(lo-26),*(hi+26)])
  s=summarise(U,V,H,ok,D,centre)
  if s is None:print(k,'no usable sheet around it',ok.sum());continue
  c,noise,sec=s;info[k]=dict(plane=c.tolist(),noise=noise,tilt=np.degrees(np.arctan(np.hypot(*c[:2]))).item(),cells=int(ok.sum()))
  rows+=[dict(site=k,**r) for r in sec]
  print(k,'noise',round(noise,2),'tilt',round(info[k]['tilt'],1),'near',[r['near_mm'].round(1) if r['near_mm']==r['near_mm'] else None for r in sec],flush=True)
  # Same outline laid on nearby unbroken sheet. The answer there should be zero.
  got=0
  for _ in range(60):
   sh=rng.uniform(-60,60,2);q=pts+sh
   blank=[native(v,world(i,np.c_[flat[3+j]+sh,np.full(len(flat[3+j]),c[2])])) for j,v in enumerate(views)]
   if any((b<30).any() or (b>[4577,2561]).any() for b in blank):continue
   if any(cv.dilate(fill([b]),np.ones((25,25),np.uint8))[holes[j]>0].any() for j,b in enumerate(blank)):continue
   # Paint the false opening dark, with soft edges, and mask it slightly short as a tracing would.
   cc=[b.mean(0) for b in blank];soft=[cv.GaussianBlur(fill([b]).astype('f'),(0,0),1.1) for b in blank]
   painted=[im*(1-m)+38*m for im,m in zip(ims,soft)]
   d2=[np.maximum(m,cv.dilate(fill([(b-q0)*.97+q0]),np.ones((3,3),np.uint8))) for m,b,q0 in zip(dil,blank,cc)]
   U,V,H,ok,D,z=heights(i,painted,d2,[*(q.min(0)-26),*(q.max(0)+26)]);s2=summarise(U,V,H,ok,D,centre+sh)
   if s2 is None:continue
   ctrl+=[dict(site=k,trial=got,shift_u=sh[0],shift_v=sh[1],**r) for r in s2[2]];got+=1
   if got==2:break
 table('sheet',rows);table('sheet-control',ctrl);(out/'planes.json').write_text(json.dumps(info,indent=1)+'\n')
 for lab in ['near_mm','mid_mm','outer_mm']:
  for n,t in [('openings',rows),('blank',ctrl)]:
   a=np.array([r[lab] for r in t]);a=a[np.isfinite(a)];print(n,lab,len(a),np.percentile(a,[2.5,25,50,75,97.5]).round(2))
def resample(p,step=1.):
 q=np.vstack([p,p[:1]]);s=np.r_[0,np.cumsum(P.norm(np.diff(q,axis=0)))];t=np.arange(0,s[-1],step)
 return np.stack([np.interp(t,s,c) for c in q.T],1)
def dist(pts,poly):
 a=poly;b=np.roll(poly,-1,0)-a;d=pts[...,None,:]-a;t=np.clip((d*b).sum(-1)/np.maximum((b*b).sum(-1),1e-9),0,1)
 return P.norm(d-t[...,None]*b).min(-1)
TRIAL=np.arange(-12,12.01,.25)
def contour(i,lines,centre,ref):
 """Height of each 45 degree arc of the outline, from each starting photograph."""
 res={}
 for a,v in enumerate(views):
  p=resample(lines[a],2.);q=onplane(i,v,p,ref[2]);az=np.degrees(np.arctan2(*(q-centre).T[::-1]))%360
  o=[b for b in range(3) if b!=a]
  for s in range(8):
   m=(az>=s*45)&(az<s*45+45)
   if m.sum()<4:continue
   E=[]
   for h in TRIAL:
    hh=h+q[m]@ref[:2]+ref[2];o0,d=ray(v,(p[m]+.5)/2.25)
    X=o0+d*(((x[i]-o0)@normal[i]+hh/MM)/(d@normal[i]))[:,None]
    E.append([dist(native(views[b],X),lines[b]).mean() for b in o])
   E=np.array(E);j=E.mean(1).argmin();z=np.abs(TRIAL).argmin()
   k=[max(0,j-8),min(len(TRIAL)-1,j+8)]
   # Fit on one other view, test on the last, both ways round.
   held=np.mean([E[E[:,0].argmin(),1],E[E[:,1].argmin(),0]])
   res.setdefault(s,[]).append(dict(h=TRIAL[j],err=E[j].mean(),flat=E[z].mean(),held=held,rise=min(E[k[0]].mean(),E[k[1]].mean())-E[j].mean(),end=j in (0,len(TRIAL)-1)))
 return res
def verdict(r):
 """Usable only if all three starting photographs agree and the match is sharp."""
 if len(r)<3:return None
 h=[a['h'] for a in r]
 if any(a['end'] for a in r) or np.ptp(h)>2.5 or np.mean([a['err'] for a in r])>2 or np.mean([a['rise'] for a in r])<1:return None
 return dict(height_mm=np.median(h),spread_mm=np.ptp(h),error_px=np.mean([a['err'] for a in r]),flat_px=np.mean([a['flat'] for a in r]),held_px=np.mean([a['held'] for a in r]))
def rim():
 info=json.loads((out/'planes.json').read_text());rows=[];ctrl=[];rng=np.random.default_rng(9)
 for i,k in enumerate(ids):
  ref=np.array(info[k]['plane']);flat=[onplane(i,v,pix(r,i)[j]) for r in READERS for j,v in enumerate(views)];centre=np.mean([f.mean(0) for f in flat],0)
  for r in READERS:
   for s,a in contour(i,pix(r,i),centre,ref).items():
    d=verdict(a)
    if d:rows.append(dict(site=k,reader=r,sector=s*45,**d))
  # A flat outline seen in all three photographs, retraced with the disagreement measured between readers.
  A,B=[pix(r,i) for r in READERS[1:]]
  for t in range(6):
   base=onplane(i,views[t%3],resample(A[t%3],3.),ref[2]);X=world(i,np.c_[base,base@ref[:2]+ref[2]]);L=[]
   for j,v in enumerate(views):
    p=native(v,X);dev=dist(resample(A[j]),B[j]).mean();c=p.mean(0);th=np.arctan2(*(p-c).T[::-1])
    w=sum(rng.normal()*np.cos(n*th+rng.uniform(0,6.3)) for n in range(0,9));w*=dev*1.25/np.sqrt((w*w).mean()) if (w*w).mean()>0 else 0
    L.append(p+P.unit(p-c)*w[:,None])
   for s,a in contour(i,L,centre,ref).items():
    d=verdict(a)
    if d:ctrl.append(dict(site=k,trial=t,sector=s*45,**d))
  print(k,{r[-1]:[(q['sector'],round(q['height_mm'],1)) for q in rows if q['site']==k and q['reader']==r] for r in READERS},flush=True)
 table('rim',rows);table('rim-control',ctrl)
 for n,t in [('rim',rows),('flat control',ctrl)]:
  h=np.array([r['height_mm'] for r in t]);print(n,len(h),np.percentile(h,[2.5,16,50,84,97.5]).round(2),'held/flat px',np.median([r['held_px'] for r in t]).round(2),np.median([r['flat_px'] for r in t]).round(2))
if cmd in ['images','sheet','rim']:globals()[cmd]()
def summary():
 """Join both measurements. Compare one-sidedness and overall height with false openings on the same dented sheet."""
 num=lambda r,k:float(r[k]) if r[k] not in('','nan') else np.nan
 R=lambda n:list(csv.DictReader((out/(n+'.csv')).open()))
 sheet_,rim_,ctrl=R('sheet'),R('rim'),R('sheet-control');rows=[];rng=np.random.default_rng(3)
 M=np.array(P.mat)[:,:3]/P.norm(P.mat[0,:3])
 def harmonic(s,h):
  a=np.radians(np.array(s)+22.5);A=np.c_[np.ones_like(a),np.cos(a),np.sin(a)]
  return np.linalg.lstsq(A.T@A+np.diag([1e-6,.5,.5]),A.T@h,rcond=None)[0]
 sectors=[]
 for i,k in enumerate(ids):
  use=[]
  for s in range(0,360,45):
   t=next((r for r in sheet_ if r['site']==k and int(r['sector'])==s),None);c=[num(r,'height_mm') for r in rim_ if r['site']==k and int(r['sector'])==s]
   near=num(t,'near_mm') if t else np.nan;outer=num(t,'outer_mm') if t else np.nan
   rim=np.median(c) if len(c)>=2 and np.ptp(c)<=1.5 else np.nan
   both=np.isfinite(rim) and np.isfinite(near) and np.sign(rim)==np.sign(near) and min(abs(rim),abs(near))>=.75
   sectors.append(dict(site=k,sector=s,outline_mm=rim,readers=len(c),texture_mm=near,further_out_mm=outer,step_mm=rim-outer,confirmed=('raised' if rim>0 else 'sunken') if both else ''))
   if np.isfinite(near):use.append((s,near,rim))
  h=harmonic(*zip(*[(s,n) for s,n,_ in use])) if len(use)>=5 else [np.nan]*3
  g=[q for q in sectors if q['site']==k];d=M@(E1[i]*h[1]+E2[i]*h[2]);az=np.degrees(np.arctan2(h[2],h[1]))%360
  # Which way is the raised side in the first photograph.
  p=[native('J007',world(i,q)) for q in ([0,0,0],[h[1],h[2],0])] if np.isfinite(h[0]) else [np.zeros(2)]*2;dp=p[1]-p[0]
  rows.append(dict(site=k,sectors=len(use),mean_mm=h[0],lopsided_mm=np.hypot(h[1],h[2]),raised_side_deg=az,image_right=dp[0]/max(P.norm(dp),1e-9),image_down=dp[1]/max(P.norm(dp),1e-9),aft=d[0],starboard=d[1],up=d[2],confirmed_raised=sum(q['confirmed']=='raised' for q in g),confirmed_sunken=sum(q['confirmed']=='sunken' for q in g)))
 table('sectors',sectors);C=[]
 for key in sorted({(r['site'],r['trial']) for r in ctrl}):
  g=[(int(r['sector']),num(r,'near_mm')) for r in ctrl if (r['site'],r['trial'])==key];g=[q for q in g if np.isfinite(q[1])]
  if len(g)>=5:h=harmonic(*zip(*g));C.append(dict(site=key[0],trial=key[1],mean_mm=h[0],lopsided_mm=np.hypot(h[1],h[2]),raised_side_deg=np.degrees(np.arctan2(h[2],h[1]))%360))
 table('openings',rows);table('openings-control',C)
 for r in rows:print(r['site'],*[round(float(r[k]),2) for k in list(r)[1:]])
 good=[r for r in rows if np.isfinite(r['mean_mm'])]
 for lab in ['mean_mm','lopsided_mm']:
  a=np.array([r[lab] for r in good]);b=np.array([r[lab] for r in C]);pool=np.r_[a,b];n=len(a)
  d=np.median(a)-np.median(b);z=[np.median((q:=rng.permutation(pool))[:n])-np.median(q[n:]) for _ in range(20000)]
  print(lab,'openings',np.percentile(a,[25,50,75]).round(2),'false',len(b),np.percentile(b,[25,50,75]).round(2),'chance',np.mean(np.abs(z)>=abs(d)).round(4))
 for n,g in [('openings',good),('false',C)]:
  t=np.radians([r['raised_side_deg'] for r in g]);print(n,'raised-side agreement (0 none, 1 all alike)',abs(np.exp(1j*t).mean()).round(2),'direction',np.degrees(np.angle(np.exp(1j*t).mean())).round(),'chance',np.mean([abs(np.exp(1j*rng.uniform(0,2*np.pi,len(t))).mean())>=abs(np.exp(1j*t).mean()) for _ in range(20000)]))
 f=[q for q in sectors if np.isfinite(q['outline_mm']) and np.isfinite(q['texture_mm'])];a,b=np.array([[q['outline_mm'],q['texture_mm']] for q in f]).T
 print('both methods',len(f),'corr',np.corrcoef(a,b)[0,1].round(2),'median abs diff',np.median(abs(a-b)).round(2),'same sign when both over .75',np.mean(np.sign(a)==np.sign(b),where=(abs(a)>.75)&(abs(b)>.75)).round(2),((abs(a)>.75)&(abs(b)>.75)).sum())
if cmd=='summary':summary()
