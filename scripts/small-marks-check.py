"""Chance controls and summary figure for the small marks. Run: python scripts/small-marks-check.py WORK"""
import csv,sys
sys.path.insert(0,'scripts')
import spray as s
from spray import *
import cv2
rng=np.random.default_rng(1);rk=lambda x:np.argsort(np.argsort(x));dif=lambda a,b:abs((a-b+90)%180-90)
def th(d):
 n=d['n'];u=unit(ref-n*n[:,:1]);w=np.cross(n,u);w*=np.sign(w[:,2])[:,None];return np.degrees(np.arctan2((d['t']*w).sum(1),(d['t']*u).sum(1)))%180
A3={v:th(D[v]) for v in vs};e1,e2=np.linalg.svd(X-X.mean(0),full_matrices=False)[2][:2];rows=[]
def pair(a,b,off=0):
 A,B=D[a],D[b];Z=norm(A['x'][:,None]+off-B['x'][None]);j=Z.argmin(1);i=np.arange(len(j));sz=abs(np.log(A['L']*A['B']/(B['L']*B['B'])[j]));k=(Z[i,j]<.005)&(Z.argmin(0)[j]==i)&(sz<.6);i,j=i[k],j[k];r=lambda d,k:d['L'][k]/d['B'][k];ra,rb=r(A,i),r(B,j);l=(ra>2.2);return len(i),np.corrcoef(rk(ra),rk(rb))[0,1],np.median(dif(A3[a][i],A3[b][j])[l])
for a,b in [('J007','J012'),('J007','J015'),('J012','J015')]:
 n,c,e=pair(a,b);S=[]
 for z in range(60):
  t=rng.uniform(0,2*np.pi);S.append(pair(a,b,rng.uniform(.02,.05)*(np.cos(t)*e1+np.sin(t)*e2)))
 S=np.array(S);rows.append(dict(photos=a+' '+b,matches=n,shape_rank_correlation=c,median_angle_difference_long_marks=e,slid_matches=np.median(S[:,0]),slid_shape_correlation=np.median(S[:,1]),slid_angle_difference=np.median(S[:,2])));print(rows[-1])
def tab(n,r):
 with (out/n).open('w') as f:w=csv.DictWriter(f,r[0],lineterminator='\n');w.writeheader();w.writerows(r)
tab('repeat.csv',rows)
r=np.exp(R);mean=lambda t:np.degrees(np.angle(np.exp(2j*np.radians(t)).mean()))/2%180;co=lambda t:abs(np.exp(2j*np.radians(t)).mean());B=[]
for lo in np.arange(2,3.2,.2):
 k=(X[:,0]>=lo)&(X[:,0]<lo+.2)
 if k.sum()>20:B.append(dict(aft_from=round(lo,1),marks=int(k.sum()),length_over_width=np.median(r[k]),angle_deg=mean(TH[k]),alignment=co(TH[k])));print({a:round(float(b),2) for a,b in B[-1].items()})
tab('along-panel.csv',B)
i=np.array([len(g)==3 for g in G])&(r>1.8)
print('three-photo long marks',i.sum(),{v:round(mean(np.array([A3[v][g[v]] for g,k in zip(G,i) if k])),1) for v in vs},'all long',mean(TH[r>2.2]).round(1),co(TH[r>2.2]).round(2),'within 20:',(dif(TH[r>2.2],mean(TH[r>2.2]))<20).mean().round(2),(r>2.2).sum())
# Picture: every repeated mark drawn on J015 and J012, coloured by agreement with the shared direction
im=[]
for v,box in [('J012',(620,250,4400,2592)),('J015',(0,100,3780,2442))]:
 g=cv2.cvtColor(cv2.imread(str(WORK/f'{v}-grey.png'),0),cv2.COLOR_GRAY2BGR)
 import census as C
 M=np.array(json.loads(Path('evidence/panel-place/pose.json').read_text())['measured']);S0=np.linalg.norm(M[0,:3])
 inv=lambda x:(x-M[:,3])@M[:,:3]/S0**2
 for k,q in enumerate(G):
  if v not in q or r[k]<1.8:continue
  a,b=[C.project(v,inv(X[k]+z*T[k]*.012)[None])[0]*2.25-.5 for z in (-1,1)];c=(40,90,255) if dif(TH[k],mean(TH[r>2.2]))<20 else (255,190,60)
  cv2.line(g,tuple(int(z) for z in a),tuple(int(z) for z in b),c,5,cv2.LINE_AA)
 x0_,y0,x1,y1=box;im.append(cv2.resize(g[y0:y1,x0_:x1],None,fx=.4,fy=.4,interpolation=cv2.INTER_AREA))
cv2.imwrite(str(out/'marks.jpg'),np.vstack(im),[1,84])
a=cv2.imread(str(WORK/'J012-grey.png'),0)[1500:1900,1950:2450];b=cv2.imread(str(WORK/'J015-grey.png'),0)[1400:1800,2700:3200]
cv2.imwrite(str(out/'close-up.jpg'),np.hstack([cv2.resize(z,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC) for z in (a,b)]),[1,86])
