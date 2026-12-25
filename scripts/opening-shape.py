"""Compare visible contours in the sheet plane. Run from the project root."""
from prediction import np,cv,read,Path,json,csv,ids,zones,x,norm,unit,views,original,polygons,local
out=Path('evidence/opening-shape')
out.mkdir(exist_ok=True)
normal,axes=original()
cloud=np.array([p[1:4] for p in read('evidence/aircraft/panel-points') if p[7]>=5 and p[8]<=1.25])
polys=list(polygons())
basis=np.array(read('evidence/trace/model')['basis'])
scale={k:1000*norm(np.array(v)[0,:3]) for k,v in read('evidence/assembly/registration').items() if k in ['front','fixedScale']}
rows=[];display={};tests=[]
joint=read('evidence/joint/model')
def calipers(p):
 # Minimum support width occurs normal to a convex hull edge.
 hull=p[cv.convexHull(np.float32(p),returnPoints=False).ravel()]
 edges=unit(hull-np.roll(hull,1,axis=0))
 w=np.ptp(p@np.stack([-edges[:,1],edges[:,0]]),axis=0).min()
 d=norm(p[:,None]-p).max()
 return d,w
def centre(p):
 m=cv.moments(np.float32(p))
 return p-np.array([m['m10'],m['m01']])/m['m00']
def halfturn(p):
 # Rasterize a centred contour and its 180-degree rotation on the same grid.
 q=np.rint(p*490/np.abs(p).max()).astype(np.int32)
 im=cv.fillPoly(np.zeros((1001,1001),np.uint8),[500+q],1)
 flipped=im[::-1,::-1]
 return (im&flipped).sum()/(im|flipped).sum()
for radius in [None,.085,.13,.18]:
 ns=normal if radius is None else local(radius,cloud,polys)[0]
 for k,c,n,ps in zip(ids,x,ns,polys):
  e=unit(basis[:,0]-n*(n@basis[:,0]))
  f=unit(np.cross(n,e))
  if f@basis[:,1]<0:f=-f
  for placement,m in joint['poses'].items():
   M=np.array(m)[:,:3];pos=M@c+np.array(m)[:,3]
   assert np.allclose(M.T@M,np.eye(3)*norm(M[0])**2)
   for group in ['All','Original','Hide Panel']:
    p=joint['results'][placement][group]['point']['p']
    # A circular cylinder intersecting a plane gives a major/minor ratio 1/|n.d|.
    direction=unit(M.T@(p-pos))
    ratio=1/abs(direction@n)
    azimuth=np.degrees(np.arctan2(f@direction,e@direction))%180
    tests.append(dict(site=k,plane=radius or 'base',placement=placement,fit=group,ideal_ratio=ratio,axis_deg=azimuth))
  for v,(o,rays) in zip(views,ps):
   t=((c-o)@n)/(rays@n)
   assert t.min()>0
   q=centre((o-c+rays*t[:,None])@np.stack([e,f],axis=1)*scale['front'])
   d,w=calipers(q)
   assert 0<w<=d
   if radius is None and k in zones['P10 group']:
    display.setdefault(k,{})[v]=np.round(q,3).tolist()
   rows.append(dict(site=k,view=v,plane=radius or 'base',span_over_width=d/w,turn_overlap=halfturn(q),
    span_front_mm=d,width_front_mm=w,span_fixed_mm=d*scale['fixedScale']/scale['front'],width_fixed_mm=w*scale['fixedScale']/scale['front']))
with (out/'round-test.csv').open('w') as fp:
 w=csv.DictWriter(fp,fieldnames=tests[0],lineterminator='\n');w.writeheader();w.writerows(tests)
with (out/'measurements.csv').open('w') as fp:
 w=csv.DictWriter(fp,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
(out/'outlines.json').write_text(json.dumps(display,separators=(',',':')))
for k in zones['P10 group']:
 print(k)
 for group in ['base','all']:
  r=[s for s in rows if s['site']==k and (group=='all' or s['plane']==group)]
  print(group,[(key,np.round([min(a[key] for a in r),max(a[key] for a in r)],2).tolist()) for key in list(rows[0])[3:]])

# Compare span/width with the predictions without tuning diameter.
summaries=[]
for k in ids:
 ratios=[r['span_over_width'] for r in rows if r['site']==k]
 ideal=[r for r in tests if r['site']==k]
 default=next(r for r in ideal if r['placement']=='front' and r['fit']=='All' and r['plane']=='base')
 maxmain=max(r['ideal_ratio'] for r in ideal if r['placement']=='front' and r['fit']=='All')
 maxalt=max(r['ideal_ratio'] for r in ideal)
 summaries.append(dict(site=k,observed_min=min(ratios),observed_max=max(ratios),front=default['ideal_ratio'],max_front_all_planes=maxmain,max_across_trials=maxalt,above_front=int(min(ratios)>maxmain),above_trials=int(min(ratios)>maxalt)))
with (out/'summary.csv').open('w') as fp:
 w=csv.DictWriter(fp,fieldnames=summaries[0],lineterminator='\n');w.writeheader();w.writerows(summaries)
print('strictly above ideal',sum(r['above_front'] for r in summaries),sum(r['above_trials'] for r in summaries))

# Reuse the embedded photo crops and trace vertices in the joint viewer.
tiles=json.loads(Path('joint.html').read_text().split('thumbs=')[1].split(';\n')[0])
payload={}
for v in views:
 payload[v]=[]
 for k in zones['P10 group']:
  photo=next(q for q in tiles[k] if q[0]==v)
  m=next(r for r in rows if r['site']==k and r['view']==v and r['plane']=='base')
  model=next(r for r in tests if r['site']==k and r['plane']=='base' and r['placement']=='front' and r['fit']=='All')
  payload[v].append(dict(site=k,crop=photo[1],rim=photo[2],points=display[k][v],**{a:b for a,b in {**m,**model}.items() if isinstance(b,float)}))
Path('opening-shape.html').write_text(Path('src/opening-shape.html').read_text().replace('/*DATA*/',json.dumps(payload,separators=(',',':'))))
