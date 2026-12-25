"""Do marks thin out where the creased metal turns away from the nearby point? Run after rear-crease.py: python scripts/crease-density.py WORK"""
import sys,csv,json
from pathlib import Path
import numpy as np
Z=np.load(Path(sys.argv[1])/'six.npz');rng=np.random.default_rng(6);unit=lambda x:x/np.linalg.norm(x,axis=-1,keepdims=True)
M=np.array(json.load(open('evidence/panel-place/pose.json'))['measured']);m=json.load(open('evidence/assembly/mesh.json'))['July panel'];V=np.array(m['vertices'])[:,:3]@M[:,:3].T+M[:,3];F=np.array(m['faces'])
g=rng.dirichlet([1,1,1],(len(F),60));S=np.einsum('fkc,fcd->fkd',g,V[F]).reshape(-1,3);A=np.repeat(np.linalg.norm(np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]),axis=1)/2/60,60) # sampled sheet area
def normal(P,a,u,r=.06):
 p=P[(abs(P[:,0]-a)<r)&(abs(P[:,2]-u)<.12)];n=np.linalg.svd(p-p.mean(0))[2][2];return n*-np.sign(n[1])
c=np.linalg.lstsq((f:=lambda p:np.c_[np.ones(len(p)),p[:,0]-2.7,p[:,2]-.4,(p[:,0]-2.7)**2,(p[:,0]-2.7)*(p[:,2]-.4),(p[:,2]-.4)**2])(V[(V[:,0]<2.94)|(V[:,0]>3.12)]),V[(V[:,0]<2.94)|(V[:,0]>3.12),1],rcond=None)[0]
def smooth(a,u):a,u=a-2.7,u-.4;return unit(np.array([c[1]+2*c[3]*a+c[4]*u,-1,c[2]+c[4]*a+2*c[5]*u]))
pts={'published':np.array([.87,-1.49,1.14]),'refit':np.array([.56,-1.53,1.32])};lo,hi=.36,.60;E=np.arange(2.82,3.27,.06);rows=[]
for v in['J015','J014','J009']:
 x=Z[v+'_x'];s=Z[v+'_L']*Z[v+'_B'];r=Z[v+'_L']/Z[v+'_B'];ok=(s>4)&(s<40)&(x[:,2]>lo)&(x[:,2]<hi)
 for a,b in zip(E[:-1],E[1:]):
  k=ok&(x[:,0]>=a)&(x[:,0]<b);q=(S[:,0]>=a)&(S[:,0]<b)&(S[:,2]>lo)&(S[:,2]<hi);area=A[q].sum()*100
  if k.sum()<4:continue
  o=S[q].mean(0);n,w=normal(V,o[0],o[2]),smooth(o[0],o[2]);d=dict(photo=v,aft=(a+b)/2,marks=int(k.sum()),area_dm2=area,per_dm2=k.sum()/area,length_over_width=np.median(r[k]),view_from_square=np.median(Z[v+'_inc'][k]))
  for name,p in pts.items():
   e=p-o;l=np.linalg.norm(e);d['creased_'+name]=max(e@n/l,0)/l**2;d['smooth_'+name]=max(e@w/l,0)/l**2;d['square_creased_'+name]=np.degrees(np.arccos(e@n/l));d['square_smooth_'+name]=np.degrees(np.arccos(e@w/l))
  rows.append(d)
 R=[d for d in rows if d['photo']==v];N=np.array([d['marks'] for d in R]);ar=np.array([d['area_dm2'] for d in R]);print(v)
 for d in R:print('  aft %.2f n%3d %.1f/dm2 L/W %.2f view %.0f | from square creased %.0f smooth %.0f | expected creased %.3f smooth %.3f'%(d['aft'],d['marks'],d['per_dm2'],d['length_over_width'],d['view_from_square'],d['square_creased_published'],d['square_smooth_published'],d['creased_published'],d['smooth_published']))
 for key in['creased_published','smooth_published','creased_refit','smooth_refit']:
  e=np.array([d[key] for d in R])*ar+1e-3;e=e/e.sum()*N.sum();g=2*(N*np.log(np.maximum(N,.5)/e)-(N-e)).sum();print('   misfit',key,round(g,1),'even spread',round(2*(N*np.log(N/(ar/ar.sum()*N.sum()))).sum(),1),'bins',len(N))
out=Path('evidence/rear-crease')
with open(out/'density.csv','w') as h:w=csv.DictWriter(h,rows[0],lineterminator='\n');w.writeheader();w.writerows([{k:round(float(b),3) if not isinstance(b,(str,int)) else b for k,b in r.items()} for r in rows])
