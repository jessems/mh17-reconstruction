"""Does metal exposed inside three openings carry small marks like the skin around it? Run: python scripts/under-layer.py WORK"""
import sys,csv,json
from pathlib import Path
import numpy as np,cv2
W=Path(sys.argv[1]);rng=np.random.default_rng(5);out=Path('evidence/marks-or-holes');im=cv2.imread(str(W/'J009-grey.png'),0);K=json.load(open('src/under-layer.json'));Z=np.load(W/'six.npz')
f=im.astype(np.float32);d=(cv2.medianBlur(im,41).astype(np.float32)-cv2.GaussianBlur(f,(0,0),1));bg=cv2.medianBlur(im,41).astype(np.float32)
dark=cv2.dilate(cv2.morphologyEx((im<70).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9),np.uint8)),np.ones((25,25),np.uint8))>0
def spots(sign,cut):
 b=(sign*d>cut*bg).astype(np.uint8);n,lab,st,c=cv2.connectedComponentsWithStats(b,connectivity=8);k=(st[1:,4]>=20)&(st[1:,4]<=900)&(st[1:,2:4].max(1)<=110);return c[1:][k]
def mask(p):
 m=np.zeros_like(im);cv2.fillPoly(m,[np.int32(np.rint(p))],255);return m
IN={k:cv2.erode(mask(np.array(v['outline'])),np.ones((21,21),np.uint8)) for k,v in K['layers'].items()}
for k,v in K['layers'].items():
 for x,y,r in v['fasteners']:cv2.circle(IN[k],(x,y),r+10,0,-1)
anywhere=np.zeros_like(im)
for v in K['layers'].values():anywhere|=mask(np.array(v['outline']))
anywhere=cv2.dilate(anywhere,np.ones((25,25),np.uint8))>0
allm=np.zeros_like(im);cv2.fillPoly(allm,[np.int32(K['skin'])],255);skin=(allm>0)&~dark&~anywhere;rows=[]
mm=float(np.median(Z['J009_mmpp']))
for cut in(.06,.093,.13):
 S={'dark':spots(1,cut),'bright':spots(-1,cut)}
 for k,m in IN.items():
  ys,xs=np.nonzero(m);A=len(xs);r=dict(opening=k,contrast=cut,area_dm2=A*mm**2/1e4,layer_grey=float(np.median(im[m>0])))
  for t,c in S.items():
   ij=np.int32(np.rint(c));n=int((m[ij[:,1],ij[:,0]]>0).sum());C=[]
   for _ in range(20000):
    if len(C)>=300:break
    a,b=rng.integers(-900,901,2);y,x=ys+b,xs+a
    if y.min()<0 or x.min()<0 or y.max()>=im.shape[0] or x.max()>=im.shape[1]:continue
    o=skin[y,x].mean()
    if o<.85:continue
    u=ij-[a,b];g=(u>=0).all(1)&(u[:,0]<im.shape[1])&(u[:,1]<im.shape[0]);u,q=u[g],ij[g];C.append((m[u[:,1],u[:,0]].astype(bool)&skin[q[:,1],q[:,0]]).sum()/o)
   C=np.array(C);r.update({t+'_found':n,t+'_expected':C.mean(),t+'_chance_as_few':(C<=n).mean()});r['places']=len(C)
  rows.append(r);print({a:b if isinstance(b,(str,int)) else round(float(b),3) for a,b in r.items()})
 print(cut,{t:(sum(r[t+'_found'] for r in rows[-len(IN):]),round(sum(r[t+'_expected'] for r in rows[-len(IN):]),1)) for t in S})
with open(out/'under-layer.csv','w') as h:w=csv.DictWriter(h,rows[0],lineterminator='\n');w.writeheader();w.writerows([{a:round(float(b),3) if isinstance(b,(float,np.floating)) else b for a,b in q.items()} for q in rows])
v=cv2.cvtColor(im,cv2.COLOR_GRAY2BGR);s=spots(1,.093);dr=[]
for k,q in K['layers'].items():cv2.polylines(v,[np.int32(q['outline'])],True,(0,150,255),3,cv2.LINE_AA)
for x,y in np.int32(s):
 if skin[y,x] or any(m[y,x] for m in IN.values()):cv2.circle(v,(x,y),9,(60,60,230),2,cv2.LINE_AA)
for k,(cx,cy) in K['centres'].items():p=v[cy-260:cy+260,cx-260:cx+260].copy();cv2.putText(p,k,(12,36),0,1.1,(255,255,255),6,cv2.LINE_AA);cv2.putText(p,k,(12,36),0,1.1,(30,30,30),2,cv2.LINE_AA);dr.append(p)
cv2.imwrite(str(out/'under-layer.jpg'),np.hstack(dr),[1,86])
