"""Does the side photograph H03 agree with the corrected panel? Run from the project root after panel-place.py.

Solves H03 together with the front pair instead of extrapolating from the front pair alone.
"""
import sys;sys.argv=['x'];src=open('scripts/panel-place.py').read();exec(src.split('# Each opening left out')[0]);inv=np.linalg.inv(A.h(A.air))
out=Path('evidence/side-camera');out.mkdir(exist_ok=True)
t=src[src.index('marks=[k for'):src.index('# Solve the side camera')];exec(t)
ties=list(csv.DictReader(open('evidence/left-controls/controls.csv')))
g=lambda r,v:np.array([float(r[v+'_x']),float(r[v+'_y'])])
uv=np.array([old[k]['obs']['H03'] for k in marks],float)
regs=read('evidence/assembly/registration.json')
def cam_pr(p,Y,Y0):
 q=(Y-Y0)@Ro.from_rotvec(p[:3]).as_matrix().T+[p[3],p[4],np.exp(p[5])];return q[:,:2]/q[:,2:]*np.exp(p[6])+[600,389.5]
def joint(m,T,loss='soft_l1'):
 P=A.xform(m,np.array([old[k]['x'] for k in marks]));p0,_=camfit(P,uv);Y0=P.mean(0)
 Y=np.array([A.triang({'H12':g(r,'h12'),'H16':g(r,'h16')}) for r in T]);o3=np.array([g(r,'h03') for r in T]);o12=np.array([g(r,'h12') for r in T]);o16=np.array([g(r,'h16') for r in T]);n=len(T)
 def parts(z):
  p,Q=z[:7],z[7:].reshape(-1,3);return cam_pr(p,P,Y0)-uv,cam_pr(p,Q,Y0)-o3,A.project('H12',Q)-o12,A.project('H16',Q)-o16
 s=least_squares(lambda z:np.concatenate([x.ravel() for x in parts(z)]),np.r_[p0,Y.ravel()],loss=loss,f_scale=2,x_scale='jac',max_nfev=400)
 a,b,c_,d=parts(s.x);return s,norm(a),np.sqrt((norm(b)**2+norm(c_)**2+norm(d)**2)/3),Y
BAD={'aft upstand tip','upper yellow fastener','middle yellow fastener','lower yellow fastener','blue spur bottom of bend'}
good=[r for r in ties if r['feature'] not in BAD]
# free panel, three photos
L=np.array([old[k]['x'] for k in marks]);kk16=list(q16);kk12=list(q12);P16=np.array([X[k] for k in kk16]+list(J[3:12]));o16p=np.array([q16[k] for k in kk16]+list(scr));P12=np.array([X[k] for k in kk12]);o12p=np.array([q12[k] for k in kk12])
def three(T,use=None,front=True):
 use=list(range(len(marks))) if use is None else use
 p0,_=camfit(A.xform(M,L),uv);Y0=A.xform(M,L).mean(0);Y=np.array([A.triang({'H12':g(r,'h12'),'H16':g(r,'h16')}) for r in T]);o=[np.array([g(r,v) for r in T]) for v in('h03','h12','h16')]
 R0=M[:,:3];c0=L.mean(0);b0=A.xform(M,c0)
 def MM(q):
  R=Ro.from_rotvec(q[:3]).as_matrix()@R0*np.exp(q[6]);return np.c_[R,b0+q[3:6]-R@c0]
 def res(z):
  p,q,Q=z[:7],z[7:14],z[14:].reshape(-1,3);m=MM(q);e=[cam_pr(p,A.xform(m,L[use]),Y0)-uv[use],cam_pr(p,Q,Y0)-o[0],A.project('H12',Q)-o[1],A.project('H16',Q)-o[2]]
  if front:e+=[A.project('H16',A.xform(m,P16))-o16p,A.project('H12',A.xform(m,P12))-o12p]
  return e
 s=least_squares(lambda z:np.concatenate([e.ravel() for e in res(z)]),np.r_[p0,np.zeros(7),Y.ravel()],loss='soft_l1',f_scale=2,x_scale='jac',max_nfev=500)
 m=MM(s.x[7:14]);e=[norm(x) for x in res(s.x)];return m,s,e,Y0
P0=A.xform(M,L);p,f=camfit(P0,uv);am=[]
for r in ties:
 y=[f(A.triang({'H12':g(r,'h12')+[d,0],'H16':g(r,'h16')})[None])[0] for d in (0,1)];am.append(norm(y[1]-y[0]))
print('side pixels per front pixel',np.median(am),min(am),max(am));table('leverage.csv',['median','low','high'],[[np.median(am),min(am),max(am)]])
rows=[]
for n_,m in {'Corrected':M,**{n:(inv@A.h(np.array(regs[k])))[:3] for n,k in [('Frontal trial','front'),('Larger trial','fixedScale'),('Side trial','side')]}}.items():
 s,e,b,_=joint(m,good);rows.append([n_,s.cost,np.median(e),e.max(),np.median(b),b.max()]);print(np.round(rows[-1][1:],1),n_)
table('placements.csv',['placement','cost','panel_median_px','panel_max_px','other_median_px','other_max_px'],rows)
move=lambda m:float((norm(A.xform(m,L)-A.xform(M,L))*S).max());size_=lambda m:float(norm(m[0,:3])*S)
free=[]
for lab,T in [('16 usable parts',good),('All 21 parts',ties)]:
 m,s,e,_=three(T);free.append([lab,size_(m),move(m),np.median(e[0]),e[0].max(),np.median(e[1]),e[1].max()]);print(free[-1])
for r in good:
 m=three([t for t in good if t is not r])[0];free.append(['without '+r['feature'],size_(m),move(m),'','','',''])
table('free-panel.csv',['trial','size','largest_move_m','panel_side_median_px','panel_side_max_px','other_side_median_px','other_side_max_px'],free)
print('leave one part out: size',min(r[1] for r in free[2:]),max(r[1] for r in free[2:]),'move',max(r[2] for r in free[2:]))
# Place the panel from the side photograph alone. Its marks in the front pair are not used.
m,s,e,_=three(good,front=False);h=np.r_[norm(A.project('H16',A.xform(m,P16))-o16p),norm(A.project('H12',A.xform(m,P12))-o12p)]
print('side only: size',size_(m),'move',move(m),'front marks missed by',np.median(h),h.max())
table('side-only.csv',['size','largest_move_m','front_median_px','front_max_px'],[[size_(m),move(m),np.median(h),h.max()]])
