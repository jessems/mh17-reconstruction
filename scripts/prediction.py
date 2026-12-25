"""Held-out tests for unsigned rim bearings. No external origin or trajectory inputs."""
import csv,json
from pathlib import Path
import numpy as np
import cv2 as cv
from census import read,ray

out=Path('evidence/prediction')
out.mkdir(exist_ok=True)
def save(name,rows):
 with (out/(name+'.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
  w.writeheader();w.writerows(rows)
def norm(a):return np.linalg.norm(a,axis=-1)
def unit(a):return a/norm(a)[...,None]
def deg(a):return np.degrees(np.arccos(np.clip(abs(a),0,1)))
def dot(a,b):return np.sum(a*b,axis=-1)

# Grouped by location on J010. Neither member of a paired feature can train the other.
zones={'Forward':['U03','U07','P07'],'P10 group':['P10','Below P10','P11'],
       'Upper':['H1','H2','T01','T02'],'Lower':['V1','V2','R1','R2'],'Far edge':['E01','E05','E06']}
ids=sum(zones.values(),[])
features=read('evidence/assembly/features')
assert set(ids)=={k for k,t in features.items() if t.get('axes')}
x=np.array([features[k]['x'] for k in ids])
mat=np.array(read('evidence/assembly/registration')['front'])
def body(p):return p@mat[:,:3].T+mat[:,3]
views=['J007','J012','J015']
def original():
 B=np.array(read('evidence/trace/model')['basis'])
 n={r['id']:B@r['n'] for r in read('evidence/nine/model')['holes']}
 n.update({k:v['runs'][1]['n'] for k,v in read('evidence/census/axes').items()})
 return unit(np.array([n[k] for k in ids])),unit(np.array([features[k]['axes'] for k in ids]))
def polygons():
 base=read('src/cockpit-damage');extra=read('src/extra-rims');areas=read('src/repeat')['areas'];new=read('src/census-rims')
 labels={'P10':'top','Below P10':'below','P11':'narrow'}
 for k in ids:
  ps=[]
  for j,v in enumerate(views):
   if k in labels:p=np.array(base['outlines'][v][labels[k]])+base['views'][v][:2]
   elif k in extra:p=np.array(extra[k][v])+areas[extra[k]['region']]['boxes'][v][:2]
   else:
    r=features[k]['obs'][v]
    p=np.rint(np.array(r)*2.25)+(np.array(new[k][j])-[110,90])*(.5 if k.startswith('E') else 1.)
   ps.append(ray(v,(p+.5)/2.25))
  yield ps
def local(radius,points,polys):
 normals=[];axes=[];stats=[]
 for k,c,ps in zip(ids,x,polys):
  p=points[norm(points-c)<radius];p=p[np.unique(np.rint(p/.005),axis=0,return_index=True)[1]]
  for i in range(4):
   assert len(p)>=10,(k,radius,len(p))
   y=p-p.mean(0);_,s,V=np.linalg.svd(y,full_matrices=False)
   if i<3:
    d=abs(y@V[2]);p=p[d<max(.003,2.8*np.median(d))]
  n=V[2];normals.append(n);a=[];ratio=[]
  for o,d in ps:
   depth=((c-o)@n)/(d@n)
   assert depth.min()>0
   m=cv.moments(np.float32((o-c+depth[:,None]*d)@V[:2].T))
   l,e=np.linalg.eigh([[m['mu20'],m['mu11']],[m['mu11'],m['mu02']]])
   ratio.append(np.sqrt(l[1]/l[0]));a.append(e[:,1]@V[:2])
  axes.append(a)
  stats.append(dict(site=k,radius=radius,samples=len(p),roughness=s[2]/s[1],aspect_min=min(ratio),spread=deg(np.array(a)@np.array(a).T).max()))
 return np.array(normals),np.array(axes),stats

def measure(n,a,vec):
 b=np.cross(n[:,None,:],a)
 along=dot(a,vec[:,None,:]);across=dot(b,vec[:,None,:])
 projected=np.hypot(along,across)
 assert projected.min()>1e-11
 return np.degrees(np.arctan2(abs(across),abs(along))),projected[:,0]/norm(vec)

def distance(n,a,mask,tilt):
 b=np.cross(n[:,None,:],a)
 A=(b.transpose(0,2,1)@b if tilt else 3*np.eye(3)-a.transpose(0,2,1)@a)/3
 p=np.linalg.solve(A[mask].sum(0),np.einsum('ijk,ik->j',A[mask],x[mask]))
 residual=np.sqrt(np.maximum(0,dot(x-p,(A@(x-p)[...,None])[...,0])))
 return p,residual

# Use homogeneous coordinates to search without setting a physical range or hemisphere.
# Cost is mean sin^2 of the unsigned bearing error. w = 0 includes a parallel limit.
def search(n,a,mask,parallel,x=x,weights=None):
 center=x[mask].mean(0);scale=norm(x[mask]-center).max()
 I=np.broadcast_to(np.eye(3),(mask.sum(),3,3))
 M=I if parallel else np.concatenate((I,((center-x[mask])/scale)[:,:,None]),axis=2)
 D=(a[mask]@M).reshape(-1,M.shape[-1])
 B=(np.cross(n[mask,None,:],a[mask])@M).reshape(D.shape)
 weights=np.ones(len(D)) if weights is None else np.repeat(weights[mask],a.shape[1])
 weights=weights/weights.mean()
 # Site-centred cameras have no preferred bearing sign. Use several starting directions.
 dim=D.shape[1]
 vals,W=np.linalg.eigh(B.T@(weights[:,None]*B))
 rng=np.random.default_rng(170717)
 t=unit(np.vstack([W.T,rng.normal(size=(92,dim))]))
 def score(t):
  u=t@D.T;v=t@B.T
  return np.mean(weights*(v*v)/np.maximum(u*u+v*v,1e-30),axis=1)
 lam=np.full(len(t),.01)
 for step in range(100):
  u=t@D.T;v=t@B.T;r2=np.maximum(u*u+v*v,1e-24)
  residual=v/np.sqrt(r2)
  J=(u/(r2*np.sqrt(r2)))[:,:,None]*(u[:,:,None]*B-v[:,:,None]*D)
  JT=J.transpose(0,2,1)*weights
  G=JT@J
  damping=np.maximum(lam,1e-11*np.trace(G,axis1=1,axis2=2))
  h=np.linalg.solve(G+damping[:,None,None]*np.eye(dim),JT@residual[:,:,None])[:,:,0]
  q=unit(t-h)
  take=score(q)<score(t)
  t[take]=q[take]
  lam=np.clip(lam*np.where(take,.4,5),1e-9,1e10)
  if np.max(norm(h))<1e-9:break
 costs=score(t);best=t[costs.argmin()]
 if parallel or abs(best[3])<1e-9:
  vec=np.tile(best[:3],(len(x),1));p=None
 else:
  p=center+scale*best[:3]/best[3];vec=p-x
 return vec,p,int(sum(costs<costs.min()+1e-7))

def run(label,n,a):
 assert np.max(abs(dot(n[:,None,:],a)))<1e-6
 rows=[];fits={};summary=[]
 for zone,group in {'All':[],**zones}.items():
  mask=np.array([k not in group for k in ids])
  fits[zone]={}
  for model in ['surface','tilt','point','parallel']:
   starts=None
   if model in ['surface','tilt']:
    p,res=distance(n,a,mask,model=='tilt');vec=p-x
    gap=norm(mat[0,:3])*np.sqrt((res[mask]**2).mean())
   else:
    vec,p,starts=search(n,a,mask,model=='parallel');gap=None
   errors,fraction=measure(n,a,vec)
   if label=='baseline' and zone=='All' and model=='surface':assert np.allclose(body(p),read('evidence/assembly/fits')['front']['p'])
   b=body(p) if p is not None else [None]*3
   summary.append(dict(planes=label,excluded=('none' if zone=='All' else zone),model=model,train_mae=errors[mask].mean(),
    test_mae=errors[~mask].mean() if group else None,train_sine2=np.mean(np.sin(np.radians(errors[mask]))**2),
    train_gap_m=gap,aft_m=b[0],right_m=b[1],up_m=b[2],min_projected_fraction=fraction.min(),converged_starts=starts))
   fits[zone][model]=dict(p=p,dir=vec[0] if p is None else None,mae=errors[mask].mean(),test=errors[~mask].mean() if group else None,
    errors=errors.mean(1),gap=gap)
   for i,k in enumerate(ids):
    if group and mask[i]:continue
    rows.append(dict(planes=label,excluded=('none' if zone=='All' else zone),model=model,site=k,mae=errors[i].mean(),J007=errors[i,0],J012=errors[i,1],J015=errors[i,2],projected_fraction=fraction[i]))
 return fits,summary,rows

def outside(label,fits):
 rows=[]
 for pose,M in read('evidence/assembly/registration').items():
  if pose not in ['front','fixedScale','side']:continue
  M=np.array(M)
  for k,r in features.items():
   if not r.get('shapes'):continue
   n=np.array(r['n'])
   for model,fit in fits['All'].items():
    v=M[:,:3]@fit['dir'] if fit['p'] is None else M[:,:3]@fit['p']+M[:,3]-r['x']
    pr=v-n*(n@v)
    for view,q in r['shapes'].items():
     angle=deg(unit(pr)@q['axis'])
     if label=='baseline' and model=='surface':assert np.isclose(angle,q['diff'][pose],atol=1e-5)
     rows.append(dict(planes=label,placement=pose,model=model,site=k,view=view,angle_deg=angle,projected_fraction=norm(pr)/norm(v)))
 return rows

def replay(label,n,a,fits):
 # Keep every baseline prediction fixed while varying only the omitted site's local surface.
 rows=[]
 for zone,group in zones.items():
  for model,fit in fits[zone].items():
   vec=fit['p']-x if fit['p'] is not None else np.tile(fit['dir'],(len(ids),1))
   errs,frac=measure(n,a,vec)
   for k in group:
    i=ids.index(k)
    b=np.cross(n[i],a[i])
    turn=np.degrees(np.arctan2(abs(b@vec[i]),abs(n[i]@vec[i])))
    rows.append(dict(test_planes=label,excluded=zone,site=k,model=model,mean_error_deg=errs[i].mean(),from_normal_deg=np.degrees(np.arcsin(np.clip(frac[i],0,1))),mean_turn_deg=turn.mean()))
 return rows

def main():
 n,a=original()
 points=np.array([p[1:4] for p in read('evidence/aircraft/panel-points') if p[7]>=5 and p[8]<=1.25])
 polys=list(polygons());ss=[];rr=[];stats=[];chart=[];checks=[];sensitivity=[];alternates={}
 for radius in [None,.085,.13,.18]:
  label='baseline' if radius is None else str(radius)
  if radius:
   nn,aa,dd=local(radius,points,polys)
   for i,r in enumerate(dd):
    r.update(normal_delta_deg=deg(n[i]@nn[i]),max_axis_delta_deg=deg(dot(a[i],aa[i])).max());stats.append(r)
    if radius==.13 and (ids[i][0] in 'ETU' or ids[i]=='P07'):assert r['max_axis_delta_deg']<.001
  else:nn,aa=n,a
  fits,s,r=run(label,nn,aa);ss.extend(s);rr.extend(r)
  if not radius:payload=dict(ids=ids,zones=zones,normals=n,fits=fits)
  checks.extend(outside(label,fits))
  sensitivity.extend(replay(label,nn,aa,payload['fits']))
  alternates[label]={m:fits['All'][m]['p'] for m in ['point','surface','tilt']}
  for model in fits['All']:
   errors=[q['mae'] for q in r if q['excluded']!='none' and q['model']==model]
   assert len(errors)==17
   chart.append(dict(planes=label,model=model,train=fits['All'][model]['mae'],test=np.mean(errors),median=np.median(errors)))
   print(label,model,np.round(list(chart[-1].values())[2:],2))
 payload.update(scores=chart,alternates=alternates)
 save('replay',sensitivity);save('outside',checks)
 save('fits',ss);save('sites',rr);save('planes',stats);save('scores',chart)
 (out/'model.json').write_text(json.dumps(payload,default=lambda o:o.tolist(),allow_nan=False,separators=(',',':'))+'\n')
if __name__=='__main__':main()
