"""Re-score both models from exported vectors and perturb each window independently."""
from joint import *
from assembly import guidepoints,surface,shape,data
d=read('evidence/joint/model');info=d['info']
g=guidepoints();rows=[]
for mode,res in d['results'].items():
 M=poses[mode]
 for name,models in res.items():
  for method,fit in models.items():
   train=[];test=[]
   for k,e in fit['errors'].items():
    a=info[k];n=np.array(a['n']);x=np.array(a['x']);axes=np.array(a['axes'])
    if a['region']=='Panel':
     x=xform(M,x);n=unit(M[:,:3]@n);axes=axes@M[:,:3].T
    v=fit['p']-x if method=='point' else np.array(fit['dir'])
    b=np.mean([angle(v-n*(n@v),aa) for aa in axes])
    assert abs(b-e)<1e-5
    (train if k in d['scenarios'][name] else test).append(b)
   assert abs(np.mean(train)-fit['mae'])<1e-5
   if test:assert abs(np.mean(test)-fit['test'])<1e-5
 for k in ['leftGap','rightGap']:
  part=F[k]['part'];v=data['parts'][part][0]
  back,_=surface(part,{v:np.array(g[part])},g)
  uv=np.array(F[k]['obs'][v])+np.array([[0,0],[1,0],[0,1]])
  for trial,w in {'base':None,**back.trials}.items():
   x,i,j=back(uv) if w is None else back(uv,w)
   n=unit(np.cross(i-x,j-x))
   for method,fit in res['Hide Windows'].items():
    u=fit['p']-x if method=='point' else np.array(fit['dir'])
    errors=[angle(u-n*(n@u),shape(m['rim'],view,n,x)[0]) for view,m in F[k]['shapes'].items()]
    if trial=='base':assert abs(np.mean(errors)-fit['errors'][k])<1e-4
    rows.append(dict(placement=mode,site=k,model=method,frame_fit=trial,normal_change_deg=angle(n,info[k]['n']),position_change_m=norm(x-info[k]['x']),mean_deg=np.mean(errors),worst_deg=max(errors)))
  for method in ['point','parallel']:
   s=[r['mean_deg'] for r in rows if r['placement']==mode and r['site']==k and r['model']==method]
   print(mode,k,method,np.round([s[0],min(s),max(s)],2))
table('windows',rows)
