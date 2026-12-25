"""Do two readers without labels or earlier results place the panel in the same spot? Run after panel-place.py."""
import sys;sys.argv=['x'];src=open('scripts/panel-place.py').read();exec(src.split('# Each opening left out')[0])
out=Path('evidence/blind-match');V=np.array(read('evidence/assembly/mesh.json')['July panel']['vertices'])[:,:3];F=np.array(read('evidence/assembly/mesh.json')['July panel']['faces'])
def lift(p):
 """July-frame point where the J012 sight line meets the panel mesh."""
 o,d=C.ray('J012',p);a,b,c_=V[F[:,0]],V[F[:,1]],V[F[:,2]];e1,e2=b-a,c_-a;h=np.cross(d,e2);det=(e1*h).sum(1);det[abs(det)<1e-12]=1e-12
 s=o-a;u=(s*h).sum(1)/det;q=np.cross(s,e1);v=(q@d)/det;t=(e2*q).sum(1)/det;ok=(u>=-.02)&(v>=-.02)&(u+v<=1.02)&(t>0)
 if ok.any():return o+t[ok].min()*d
 # Hole in the mesh: use the plane of the 12 nearest vertices in the picture.
 uv=C.project('J012',V);n=np.argsort(norm(uv-p))[:12];P=V[n];m=P.mean(0);w=np.linalg.svd(P-m)[2][2];return o+d*(((m-o)@w)/(d@w)) if norm(uv[n[0]]-p)<40 else None
def refit(P,Y,size=None):
 P,Y=np.array(P),np.array(Y);full=lambda q:np.r_[q[:6],q[6] if size is None else np.log(size)];best=None
 for t in [(0,0,0),(.3,0,0),(-.3,0,0),(0,.3,0),(0,-.3,0),(0,0,.3),(0,0,-.3)]:
  s=least_squares(lambda q:(A.project('H16',A.xform(mat(full(q)),P))-Y).ravel(),np.r_[t,0,0,0,[np.log(.54)] if size is None else []],x_scale=[.1]*3+[.05]*3+([.1] if size is None else []),loss='soft_l1',f_scale=1.5,max_nfev=300)
  if best is None or s.cost<best.cost:best=s
 return mat(full(best.x)),float(np.exp(full(best.x)[6]))
rows=[];summ=[];pts=np.array(list(X.values()));old_rows={}
for r in 'AB':
 P=[];Y=[];N=[]
 for q in read(out/f'reader{r}.json'):
  p=lift(((np.array(q['one'])+[1300,250])+.5)/2.25)
  if p is None:print('off panel',r,q['name']);continue
  y=((np.array(q['two'])+.5)/3-.5+[3560,1380]+.5)/2.88-.5
  P.append(p);Y.append(y);N.append(q)
 e=norm(A.project('H16',A.xform(M,np.array(P)))-Y);m,z=refit(P,Y,.5423);m2,z2=refit(P,Y);f=norm(A.project('H16',A.xform(m,np.array(P)))-Y);good=e<6
 mv=norm(A.xform(m,pts)-A.xform(M,pts))*S
 # Movement seen by the camera, and along its line of sight.
 cam=-A.cam['H16']['M'][:,:3].T@A.cam['H16']['M'][:,3];c0=A.xform(M,pts.mean(0));u=(c0-cam)/norm(c0-cam);d=A.xform(m,pts.mean(0))-c0
 ctl=[np.median(norm(A.project('H16',A.xform(M,np.array(P)[np.random.default_rng(i).permutation(len(P))]))-Y)) for i in range(200)]
 summ.append([r,len(P),np.median(e),int((e<3).sum()),int((e<6).sum()),np.median(f),mv.max(),abs(d@u)*S,norm(d-(d@u)*u)*S,z2,np.median(ctl)]);print(summ[-1])
 for q,a,b in zip(N,e,f):rows.append([r,q['name'],q['confidence'],a,b]);print('  ',q['confidence'],round(a,1),q['name'][:70])
table('pairs.csv',['reader','name','confidence','miss_from_our_fit_px','miss_from_own_fit_px'],rows)
table('summary.csv',['reader','pairs','median_px','within_3px','within_6px','own_fit_median_px','largest_move_m','move_along_view_m','move_across_view_m','free_size','shuffled_median_px'],summ)
