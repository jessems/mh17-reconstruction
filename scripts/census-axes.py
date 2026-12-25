"""Perspective test for new visually traced July openings."""
from census import *
data=read('evidence/census/data')
sites={r['id']:r for r in data['rows']}
views=['J007','J012','J015']
points=np.array([p[1:4] for p in read('evidence/aircraft/panel-points') if p[7]>=5 and p[8]<=1.25])
def unit(x):return x/np.linalg.norm(x)
def plane(x,r):
 # Unique samples per 0.005 field-unit cell to reduce point clustering.
 q=points[np.linalg.norm(points-x,axis=1)<r]
 q=q[np.unique(np.rint(q/.005),axis=0,return_index=True)[1]]
 for i in range(4):
  if len(q)<10:return
  o=q.mean(axis=0)
  _,s,b=np.linalg.svd(q-o,full_matrices=False)
  if i==3:break
  d=abs((q-o)@b[2]);q=q[d<max(.003,2.8*np.median(d))]
 return len(q),s[-1]/s[1],b[-1]
def angular(a,b):return round(float(np.degrees(np.arccos(np.clip(abs(np.dot(a,b)),0,1)))),2)
def inspect(id,ps,radius):
 r=sites[id];x=np.array(r['x'])
 a=plane(x,radius)
 if a is None:return dict(radius=radius)
 count,rough,n=a
 if n@(ray('J012',r['pts']['J012'])[0]-x)<0:n=-n
 u=unit(np.cross(n,[0,1,0]));b=np.stack([u,np.cross(n,u)])
 dirs=[];rings=[];ratios=[];angles=[];cens=[]
 for v,p in zip(views,ps):
  scale=.5 if id.startswith('E') else 1
  uv=(np.rint(np.array(r['pts'][v])*2.25)+(np.array(p)-[110,90])*scale+.5)/2.25
  eye,d=ray(v,uv)
  incidence=(x-eye)@n/(d@n)
  if min(incidence)<=0:return dict(radius=radius)
  q=eye+incidence[:,None]*d
  m=cv.moments(np.float32((q-x)@b.T))
  val,e=np.linalg.eigh([[m['mu20'],m['mu11']],[m['mu11'],m['mu02']]])
  ratios.append(round(float(np.sqrt(val[1]/val[0])),3))
  axis=e[:,1]@b
  if (axis@dirs[0] if dirs else axis@u)<0:axis=-axis
  dirs.append(axis);rings.append(q)
  cens.append(x+np.array([m['m10'],m['m01']])@b/m['m00'])
  angles.append(round(float(np.degrees(np.arccos(abs(unit(x-eye)@n)))),2))
 spread=max(angular(a,d) for a in dirs for d in dirs)
 errors=[round(float(np.linalg.norm(project(v,cens[0])-project(v,cens[i]))),2) for i,v in enumerate(views)]
 return dict(radius=radius,samples=count,rough=round(float(rough),4),n=n.tolist(),dirs=np.array(dirs).tolist(),mean=unit(np.sum(dirs,axis=0)).tolist(),spread=spread,ratio=ratios,incidence=angles,miss=errors,ring=rings[0].tolist(),center=x.tolist())
res={};table=[]
for id,ps in read('src/census-rims').items():
 a=[inspect(id,ps,r) for r in [.085,.13,.18]]
 m=a[1]
 stable=max([angular(m['mean'],r['mean']) if 'mean' in m and 'mean' in r else 90 for r in a])
 normal=max([angular(m['n'],r['n']) if 'n' in m and 'n' in r else 90 for r in a])
 res[id]=dict(runs=a,change=stable,normal=normal)
 for r in a:
  row=[id,r['radius'],r.get('samples'),r.get('rough'),min(r.get('ratio',[0])),max(r.get('incidence',[0])),max(r.get('miss',[0])),r.get('spread'),stable,normal]
  table.append(row);print(*row)
save('axes','id radius samples thickness_ratio min_aspect max_obliquity max_centroid_miss spread_deg direction_change normal_change',table)
(out/'axes.json').write_text(json.dumps(res,indent=1)+'\n')
