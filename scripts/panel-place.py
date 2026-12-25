"""Was the panel bent after July? Fit one rigid July panel to corrected matches in the two front hangar photographs.

Run from the project root. Writes evidence/panel-place/ and the placement the project page uses.
"""
import sys,json,csv
from pathlib import Path
import numpy as np,cv2
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation as Ro
sys.path.insert(0,'scripts')
import census as C,assembly as A
out=Path('evidence/panel-place');out.mkdir(exist_ok=True)
read=lambda p:json.loads(Path(p).read_text());norm=lambda x:np.linalg.norm(x,axis=-1)
K=read('src/panel-place.json');strip=read('src/panel-scale.json')['july']
J=np.array([C.fit({v:(np.array(p[i])+.5)/2.25 for v,p in strip.items() if p[i]}) for i in range(13)])
old=A.state['panel'];X={r['id']:np.array(r['x']) for r in A.sites};X.update({k:np.array(r['x']) for k,r in old.items() if k not in X})
q16={k:np.array(v)/2.88 for k,v in K['X16'].items()};q12={k:np.array(v) for k,v in K['H12'].items()};scr=np.array(K['screws_X16'])/2.88
M0=A.prior[:,:3]/norm(A.prior[0,:3]);S=norm(A.air[0,:3]);c=J.mean(0);a0=A.xform((np.linalg.inv(A.h(A.air))@A.h(np.array(read('evidence/assembly/registration.json')['front'])))[:3],c)
def mat(p):
 R=Ro.from_rotvec(p[:3]).as_matrix()@M0*np.exp(p[6])/S;return np.c_[R,a0+p[3:6]-R@c]
def solve(k16,k12,size=None,screws=True,shift=0):
 P=[X[k] for k in k16];Y=[q16[k] for k in k16]
 if screws:P=list(J[3+shift:12+shift])+P;Y=list(scr)+Y
 P,Y=np.array(P),np.array(Y);P2,Y2=np.array([X[k] for k in k12]),np.array([q12[k] for k in k12])
 full=lambda q:np.r_[q[:6],q[6] if size is None else np.log(size)]
 def err(q):
  M=mat(full(q));e=[(A.project('H16',A.xform(M,P))-Y).ravel()]
  if len(P2):e.append((A.project('H12',A.xform(M,P2))-Y2).ravel())
  return np.concatenate(e)
 best=None
 for t in [(0,0,0),(.3,0,0),(-.3,0,0),(0,.3,0),(0,-.3,0),(0,0,.3),(0,0,-.3)]:
  s=least_squares(err,np.r_[t,0,0,0,[np.log(.54)] if size is None else []],x_scale=[.1]*3+[.05]*3+([.1] if size is None else []),loss='soft_l1',f_scale=1.5,max_nfev=300)
  if best is None or s.cost<best.cost:best=s
 p=full(best.x);return mat(p),float(np.exp(p[6]))
def miss(M,k,v):return float(norm(A.project(v,A.xform(M,X[k]))-(q16 if v=='H16' else q12)[k]))
def table(n,h,rows):
 with (out/n).open('w') as f:w=csv.writer(f,lineterminator='\n');w.writerow(h);w.writerows([[round(float(x),4) if isinstance(x,(float,np.floating)) else x for x in r] for r in rows])
a,b=list(q16),list(q12);M,size=solve(a,b)
pool=lambda M:[miss(M,k,'H16') for k in a]+[miss(M,k,'H12') for k in b];rms=lambda e:float(np.sqrt(np.mean(np.square(e))))
print('size',size,'rms',rms(pool(M)),'median',np.median(pool(M)),'max',max(pool(M)))
# Each opening left out of both photographs.
rows=[];sz=[]
for k in a:
 m,z=solve([j for j in a if j!=k],[j for j in b if j!=k]);sz.append(z);rows.append([k,miss(M,k,'H16'),miss(m,k,'H16'),miss(M,k,'H12') if k in b else '',miss(m,k,'H12') if k in b else '',z])
table('left-out.csv',['opening','fit_H16_px','left_out_H16_px','fit_H12_px','left_out_H12_px','size'],rows)
lo=[r[2] for r in rows]+[r[4] for r in rows if r[4]!=''];print('left out median',np.median(lo),'max',max(lo),'size',min(sz),max(sz))
# Whole regions left out.
reg=[]
for name,ks in {'Red area':['R1','red','E05','E06','P12','P13'],'Top':['upper','notch','T01','T02'],'Below the window':['P10','scoop','Below P10']}.items():
 m,z=solve([j for j in a if j not in ks],[j for j in b if j not in ks]);e=[miss(m,k,'H16') for k in ks if k in a]+[miss(m,k,'H12') for k in ks if k in b];reg.append([name,len(ks),float(np.median(e)),max(e),z]);print(reg[-1])
m,z=solve(a,b,screws=False);reg.append(['Window screws',9,float(np.median(norm(A.project('H16',A.xform(m,J[3:12]))-scr))),float(norm(A.project('H16',A.xform(m,J[3:12]))-scr).max()),z]);print(reg[-1])
table('regions.csv',['left_out','marks','median_px','max_px','size'],reg)
sizes=[]
for z in [.48,.4947,.52,size,.5667,.584,.62]:
 m,_=solve(a,b,z);sizes.append([z,rms(pool(m)),float(np.median(pool(m)))]);print('size',np.round(sizes[-1],3))
table('sizes.csv',['size','rms_px','median_px'],sizes)
print('screws shifted by one',[ (sh,round(rms(pool(solve(a,b,shift=sh)[0])),2)) for sh in (-1,)],'H16 alone',solve(a,[])[1])
# The nine earlier details against the corrected panel.
ctrl=[k for k,r in old.items() if r['keep'] and 'X16' in r['obs'] and 'H12' in r['obs']];o=[]
for k in ctrl:o.append([k,norm(A.project('H16',A.xform(M,np.array(old[k]['x'])))-np.array(old[k]['obs']['X16'])/2.88),norm(A.project('H12',A.xform(M,np.array(old[k]['x'])))-np.array(old[k]['obs']['H12']))])
table('earlier-details.csv',['detail','H16_px','H12_px'],o);print([(r[0],round(r[1],1),round(r[2],1)) for r in o])
# Side photograph: its camera was fitted without any mark on this panel (LEFT-CONTROLS.md).
inv=np.linalg.inv(A.h(A.air));side=[];ties=list(csv.DictReader(open('evidence/left-controls/controls.csv')));near={'floating piece red crest','floating piece white mark','blue tab high end','blue tab white square'}
poses={'Corrected':M,**{n:(inv@A.h(np.array(read('evidence/assembly/registration.json')[k])))[:3] for n,k in [('Frontal trial','front'),('Larger trial','fixedScale'),('Side trial','side')]}}
marks=[k for k,r in old.items() if r['keep'] and 'H03' in r['obs']]
def camfit(P,uv):
 best=None
 def pr(p,Y):
  q=(Y-Y0)@Ro.from_rotvec(p[:3]).as_matrix().T+[p[3],p[4],np.exp(p[5])];return q[:,:2]/q[:,2:]*np.exp(p[6])+[600,389.5]
 Y0=P.mean(0);rng=np.random.default_rng(0)
 for i in range(60):
  r0=Ro.random(random_state=i).as_rotvec()
  s=least_squares(lambda p:(pr(p,P)-uv).ravel(),np.r_[r0,0,0,np.log(4),np.log(2000)],max_nfev=200)
  if best is None or s.cost<best.cost-1e-6:best=s
 return best.x,lambda Y:pr(best.x,Y)
# Solve the side camera from the panel alone, then predict 21 other parts already located from the front pair.
uv=np.array([old[k]['obs']['H03'] for k in marks],float)
for n,m in poses.items():
 P=A.xform(m,np.array([old[k]['x'] for k in marks]));f=camfit(P,uv)[1];e={}
 for r in ties:
  Y=A.triang({v:np.array([float(r[v.lower()+'_x']),float(r[v.lower()+'_y'])]) for v in ['H12','H16']});e[r['feature']]=norm(f(Y[None])[0]-[float(r['h03_x']),float(r['h03_y'])])
 side.append([n,float(np.median(norm(f(P)-uv))),float(np.median([e[k] for k in near])),float(np.median(list(e.values())))]);print('side photograph',side[-1])
table('side.csv',['placement','panel_median_px','four_nearest_parts_px','all_21_parts_px'],side)
# Openings never matched by hand: do they fall on dark spots more often than the same pattern shifted by 10 to 40 pixels?
src=Path(sys.argv[1]) if len(sys.argv)>1 else None
if src:
 g=cv2.GaussianBlur(cv2.cvtColor(cv2.imread(str(src)),cv2.COLOR_BGR2GRAY),(0,0),1.2).astype(float)
 free=[k for k in X if k not in q16 and k not in old and k not in ('R2',)];uv=np.array([A.project('H16',A.xform(M,X[k]))*2.88 for k in free])
 def dark(uv):
  r=[]
  for x,y in np.rint(uv).astype(int):
   near=g[y-5:y+6,x-5:x+6].min();r.append(near-np.median(g[y-25:y+26,x-25:x+26]))
  return float(np.mean(r))
 real=dark(uv);ctl=[dark(uv+[dx,dy]) for dx in range(-40,41,4) for dy in range(-40,41,4) if 10<=np.hypot(dx,dy)<=40]
 print('unmatched openings',free,'darkness',real,'shifted mean',np.mean(ctl),'as dark',np.mean(np.array(ctl)<=real),len(ctl))
 table('unmatched.csv',['openings','darkness','shifted_mean','shifted_at_least_as_dark','shifts'],[[len(free),real,float(np.mean(ctl)),float(np.mean(np.array(ctl)<=real)),len(ctl)]])
full=(A.h(A.air)@A.h(M))[:3];(out/'pose.json').write_text(json.dumps(dict(measured=full.tolist(),size=size))+'\n')
reg0={k:np.array(m) for k,m in read('evidence/assembly/registration.json').items()};pts=np.array(list(X.values()))
print('P10',A.xform(full,X['P10']),{k:round(float(norm(A.xform(full,pts)-A.xform(m,pts)).max()),3) for k,m in {**{i:reg0[i] for i in ['front','side','fixedScale']}}.items()})
