"""Could the nearby point reach the marked metal, and are marks where it would hit hardest?
Run after steep-view.py: python scripts/point-reach.py WORK N088.jpg"""
import sys,importlib.util,csv,json
sys.path.insert(0,'scripts');q=importlib.util.spec_from_file_location('v','scripts/steep-view.py');v=importlib.util.module_from_spec(q);q.loader.exec_module(v);s,np=v.s,v.np
from scipy.spatial import cKDTree
from scipy.stats import spearmanr
mesh=json.load(open('evidence/assembly/mesh.json'))['July panel'];V=np.array(mesh['vertices'])[:,:3];F=np.array(mesh['faces']);M=np.array(json.load(open('evidence/panel-place/pose.json'))['measured']);V=V@M[:,:3].T+M[:,3]
c=V[F].mean(1);area=np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)/2
w,inc=v.load(v.vs,35,1.,True)
pts={'published':s.loc(v.frozen['point']),'refitted from well-seen marks':s.loc(s.fit('point',v.A(),'direction'))}
P=v.P;f=s.blocks();areas=[]
for k in range(8):
 i,j=np.flatnonzero(f==k),np.flatnonzero(f!=k);q=s.fit('point',j,P);d=s.unit(s.path('point',q,i));cs=(d*s.N[i]).sum(1);pn=(-200*np.minimum(cs-.05,0)**2).sum();x=s.X[i].mean(0)
 r=dict(area=k+1,marks=len(i),aft=x[0],up=x[2],point_angles_only=v.ll('point',q,i).sum()-pn,penalty_for_facing_away=pn,facing_away=int((cs<0).sum()));[r.__setitem__(m,v.ll(m,s.fit(m,j,P),i).sum()) for m in('fixed','parallel','trend')];areas.append(r)
v.tab('hidden-areas.csv',areas);print({k:round(float(sum(r[k] for r in areas)),1) for k in('point_angles_only','penalty_for_facing_away','parallel','trend','fixed')})
# Density: marks of 4-40 mm2 so that every photograph can resolve them, per area of sheet on a 12 cm grid.
keep=[]
for u in v.vs[:3]:
 a=v.Z[u+'_L']*v.Z[u+'_B'];k=(v.Z[u+'_inc']<35)&(a>4)&(a<40);keep.append((u,v.Z[u+'_x'][k],v.Z[u+'_n'][k]))
rows=[]
for u,x,n in keep:
 g=lambda p:np.floor(p[:,[0,2]]/.12).astype(int);G=g(x);cg=g(c)
 for cell in np.unique(G,axis=0):
  i=(G==cell).all(1);A=area[(cg==cell).all(1)].sum()
  if i.sum()<8 or A<.006:continue
  m=x[i].mean(0);nn=s.unit(n[i].mean(0));nn=nn*-np.sign(nn[1]);r=dict(photo=u,aft=m[0],up=m[2],marks=int(i.sum()),per_dm2=i.sum()/A/100)
  for name,p in pts.items():
   d=p-m;l=np.linalg.norm(d);r['square_off_'+name.split()[0]]=np.degrees(np.arccos(np.clip(d@nn/l,-1,1)));r['expected_'+name.split()[0]]=max(d@nn/l,0)/l**2
  rows.append(r)
v.tab('density.csv',rows)
for u in v.vs[:3]:
 R=[r for r in rows if r['photo']==u];print(u,len(R),{n:tuple(np.round(spearmanr([r['per_dm2'] for r in R],[r['expected_'+n] for r in R]),3)) for n in('published','refitted')})
for n,p in pts.items():
 d=p-s.X;l=np.linalg.norm(d,axis=1);e=np.degrees(np.arccos(((d/l[:,None])*s.N).sum(1)));print(n,p.round(2),'angle from square pct 5/50/95',np.percentile(e,[5,50,95]).round(),'over 85: %d of %d'%((e>85).sum(),len(e)),'distance',np.percentile(l,[5,95]).round(2))
 asp=np.exp(s.R);print('   length/width by angle from square',[(a,int(((e>=a)&(e<a+10)).sum()),round(float(np.median(asp[(e>=a)&(e<a+10)])),2)) for a in range(20,90,10) if ((e>=a)&(e<a+10)).sum()>30])
