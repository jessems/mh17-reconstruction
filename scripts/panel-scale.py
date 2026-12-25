"""How large is the July panel? Uses the screws of the left aft window frame and their mirror images on the right.

Run from the project root. Writes evidence/panel-scale/.
"""
import sys,json,csv,itertools
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation
sys.path.insert(0,'scripts')
import census as C, assembly as A
out=Path('evidence/panel-scale');out.mkdir(exist_ok=True)
norm=lambda x:np.linalg.norm(x,axis=-1)
METRE={'low':1.66,'main':1.69,'high':1.72} # metres per hangar unit, WHOLE.md
picks=json.loads(Path('src/panel-scale.json').read_text())
# July photographs: native pixels, forward screw first.
def july(drop=None):
 X=[]
 for i in range(13):
  q={v:(np.array(p[i])+.5)/2.25 for v,p in picks['july'].items() if p[i] and v!=drop}
  X.append(C.fit(q) if len(q)>1 else [np.nan]*3)
 return np.array(X)
def pitch(X):
 """Mean gap between neighbours on the straight run, screws 2 to 12."""
 return np.nanmean(norm(np.diff(X[1:12],axis=0)))
J=july();gJ=norm(np.diff(J,axis=0));pJ=pitch(J)
miss=[]
for v in picks['july']:
 X=july(v)
 for i,p in enumerate(picks['july'][v]):
  if p and np.isfinite(X[i]).all():miss.append([v,i+1,norm(C.project(v,X[i])*2.25-.5-p)])
print('July pitch',pJ,'spread',gJ[1:11].std()/pJ,'drop',[round(pitch(july(v)),5) for v in picks['july']],'left-out px native',np.round(np.percentile([m[2] for m in miss],[50,100]),2))
D=np.array(picks['hangar']['D590']);X16={int(k):np.array(p)/2.88 for k,p in picks['hangar']['X16'].items()}
win=json.loads(Path('evidence/aircraft/windows.json').read_text())[0]['points'][:-1];W=np.array([p['x'] for p in win if p['keep']])
def onplane(P,d):
 c=P.mean(0);n=np.linalg.svd(P-c)[2][2];o,r=A.ray('D590',d)
 return o+r*(((c-o)@n)/(r@n))[:,None]
H=onplane(W,D);gH=norm(np.diff(H,axis=0))
rows=[]
def add(name,h,j=pJ,mm=1.69):rows.append(dict(method=name,spacing_mm=h*mm*1000,metres_per_July_unit=h*mm/j))
span=lambda X:norm(X[1]-X[11])/10
add('Flat window plane',span(H))
for i in range(len(W)):add(f'Flat window plane, corner {i+1} left out',span(onplane(np.delete(W,i,0),D)))
T={i:A.triang({'D590':D[i-1],'H16':X16[i]}) for i in X16};k=sorted(T)
add('Two hangar photographs, no plane',norm(T[k[0]]-T[k[-1]])/(k[-1]-k[0]))
# Fit the whole July row, mirrored, to the hangar pixels. Size, turn and position are free; the row keeps its July shape.
def row(shift=0,use=('D590','H16'),order=1,keep=None):
 Q=(J*[-1,1,1])[::order];Q=Q-Q.mean(0);idx=[i for i in range(13) if 0<=i+shift<len(ALL) and (keep is None or i in keep)]
 def err(p):
  Y=Rotation.from_rotvec(p[:3]).apply(Q)*np.exp(p[6])+p[3:6];e=[]
  if 'D590' in use:e.append((A.project('D590',Y[idx])-ALL[[i+shift for i in idx]]).ravel())
  if 'H16' in use:
   m=[i for i in idx if i+shift-1 in X16];e.append((A.project('H16',Y[m])-[X16[i+shift-1] for i in m]).ravel())
  return np.concatenate(e)
 best=None;c=H.mean(0);u=(H[11]-H[1])/norm(H[11]-H[1]);t=(Q[11]-Q[1])/norm(Q[11]-Q[1])
 R0=Rotation.align_vectors([u],[t])[0]
 for a in np.arange(0,360,30):
  s=least_squares(err,np.r_[(Rotation.from_rotvec(u*np.radians(a))*R0).as_rotvec(),c,np.log(.33)],x_scale=[.1]*3+[.05]*3+[.1])
  if best is None or s.cost<best.cost:best=s
 return np.exp(best.x[6]),np.sqrt(np.mean(best.fun**2)*2),best.x
ALL=np.vstack([picks['hangar']['D590_forward'],D,picks['hangar']['D590_aft']]);nf=len(picks['hangar']['D590_forward'])
# Which screws still lie on one line? Decided from the July photographs alone.
c=J[4:11].mean(0);u=np.linalg.svd(J[4:11]-c)[2][0];off=norm((J-c)-((J-c)@u)[:,None]*u)/pJ
flat=[i for i in range(13) if off[i]<.1];print('off the line, in gaps',off.round(2),'straight:',[i+1 for i in flat])
s,e,_=row(nf,keep=flat);add('Mirrored row, straight part',s*pJ)
s0,e0,_=row(nf);bent=dict(method='Mirrored row, all 13 screws (rejected: bent)',spacing_mm=s0*pJ*1690,metres_per_July_unit=s0*1.69)
print('row fit rms px straight',e,'all',e0,'all scale',s0*1.69)
# Metre scale on this window alone: measured over predicted edge lengths in the two photographs of the intact aircraft.
fit=json.loads(Path('evidence/airframe/cockpit.json').read_text());src=json.loads(Path('src/airframe-cockpit.json').read_text());local=[]
for v in ['Z97','Z03']:
 p=np.array(src[v]['pixels'][:4],float);q=np.array(fit['projected'][v][:4]);edge=lambda a:norm(a-np.roll(a,-1,0))
 local.append([v,edge(p)[0]/edge(q)[0],edge(p).sum()/edge(q).sum()]);print('measured/predicted',v,'bottom edge',round(local[-1][1],3),'whole outline',round(local[-1][2],3))
for r in rows:print(r['method'],round(r['spacing_mm'],1),round(r['metres_per_July_unit'],4))
v=[r['metres_per_July_unit'] for r in rows];lo,hi=min(v)*METRE['low']/1.69,max(v)*METRE['high']/1.69
main=float(np.mean([v[0],v[-2],v[-1]]));print('scale',main,'range',lo,hi)
def table(n,h,rr):
 with (out/n).open('w') as f:w=csv.writer(f,lineterminator='\n');w.writerow(h);w.writerows([[round(x,5) if isinstance(x,float) else x for x in r] for r in rr])
rows.append(bent)
table('scale.csv',list(rows[0]),[[float(x) if not isinstance(x,str) else x for x in r.values()] for r in rows])
table('screws.csv',['gap','july_over_mean','hangar_over_mean'],[[f'{i+1}-{i+2}',float(a/pJ),float(b/span(H))] for i,(a,b) in enumerate(zip(gJ,gH))])
table('left-out.csv',['photo','screw','miss_native_px'],[[a,b,float(c)] for a,b,c in miss])
table('straight.csv',['screw','off_line_in_gaps'],[[i+1,float(x)] for i,x in enumerate(off)])
(out/'result.json').write_text(json.dumps(dict(scale=main,low=float(lo),high=float(hi),pitch_july=float(pJ),pitch_mm=main*float(pJ)*1000),indent=1)+'\n')
table('metre-check.csv',['photo','bottom_edge_ratio','outline_ratio'],[[a,float(b),float(c)] for a,b,c in local])
reg={k:np.array(m) for k,m in json.loads(Path('evidence/assembly/registration.json').read_text()).items()}
place=json.loads(Path('evidence/panel-place/pose.json').read_text())['size'] # rigid fit to the front photographs, PANEL-PLACE.md
w=list(csv.DictReader(Path('evidence/known-damage/mh17-widths.csv').open()));cnt=[]
for lab,z in [('Frontal trial',norm(reg['front'][0,:3])),('Measured',place),('Screws',main),('Screws, high end',hi),('Larger trial',norm(reg['fixedScale'][0,:3]))]:
 f=z/norm(reg['front'][0,:3]);x=np.array([float(r['widest_reading_mm']) for r in w])*f
 cnt.append([lab,float(z),*[int((x<d).sum()) for d in (18.4,21.16,27.6)],float(np.median(x))]);print(cnt[-1])
table('narrow.csv',['size','metres_per_July_unit','below_18_4_mm','below_21_16_mm','below_27_6_mm','median_widest_mm'],cnt)
# Outline scores at the measured size. Same resampling as retrace-score.py stats.
runs=sorted((out/'fits').glob('*.csv'))
if len(runs)==6:
 R=['earlier','readerA','readerB'];V=['J007','J012','J015'];import prediction as Pr
 T={};ids=Pr.ids
 for r in (r for f in runs for r in csv.DictReader(f.open())):T.setdefault((r['family'],r['model']),np.full((3,2,17,3),np.nan))[R.index(r['reader']),int(r['seed']),ids.index(r['site']),V.index(r['held'])]=float(r['score'])
 assert all(np.isfinite(a).all() for a in T.values())
 g=[[ids.index(k) for k in z] for z in Pr.zones.values()];rng=np.random.default_rng(1);N=4000
 pk=[np.concatenate([g[i] for i in rng.integers(0,5,5)]) for _ in range(N)];rd=rng.integers(0,3,(N,3));sd=rng.integers(0,2,(N,3))
 boot=lambda a:np.percentile([a.mean(-1)[r[:,None],s[:,None],p].mean() for r,s,p in zip(rd,sd,pk)],[2.5,97.5])
 sc=[]
 for (f,m),a in T.items():
  d=a-T['9N314M',m];sc.append([f,m,*map(float,[a.mean(),*boot(a),d.mean(),*boot(d)])])
  if m=='point':print(f,np.round(np.array(sc[-1][2:])*100,1))
 table('scores.csv',['family','model','score','low','high','minus_9N314M','diff_low','diff_high'],sc)
