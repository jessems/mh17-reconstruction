"""Measure the parallax of P10's raised edge in the same coordinates as the outline test."""
import numpy as np,csv,json
from pathlib import Path
from prediction import x,ids,views,polygons,original,read,norm,unit
from shapely.geometry import LineString
out=Path('evidence/deform')
t=read('evidence/trace/model');s=read('evidence/skin-map/model')
base=read('src/cockpit-damage')
B=np.array(t['basis']);O=np.array(t['center']);u=t['unit']
M=np.array(read('evidence/assembly/registration')['front']);mm=norm(M[0,:3])*u*1000
arc=np.array(s['regions']['P10']['points'])
rims=[r for r in csv.DictReader(open('evidence/skin-map/rims.csv')) if r['name']=='P10']
assert np.allclose(arc,[[float(r[k]) for k in 'xyz'] for r in rims])
resid=np.array([float(r['residual']) for r in rims])
i=ids.index('P10');z0=((x[i]-O)@B)[2]/u
assert np.allclose(B[:,2],original()[0][i])
tan=unit(np.gradient(arc[:,:2],axis=0))
nor=tan[:,::-1]*[1,-1]
def intersect(p,dir,curve):
 q=LineString([p-dir*2,p+dir*2]).intersection(LineString(curve))
 assert not q.is_empty
 if q.geom_type=='MultiPoint':q=min(q.geoms,key=lambda e:norm(np.array(e.coords)[0]-p))
 return (np.array(q.coords)[0]-p)@dir
def table(name,rows):
 with (out/(name+'.csv')).open('w') as fp:
  w=csv.DictWriter(fp,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
def at_height(cam,q,h):
 return q[:,:2]+(q[:,2]-h)[:,None]*(q[:,:2]-cam[:2])/(cam[2]-q[:,2:3])
rows=[];records={}
for v,(eye,d),end in zip(views,list(polygons())[i],[9,8,7]):
 cam=(eye-O)@B/u
 assert np.allclose(eye,-np.array(t['camera'][v])[:,:3].T@np.array(t['camera'][v])[:,3])
 directions=d@B
 line=cam+directions*((z0-cam[2])/directions[:,2,None])
 plane=at_height(cam,arc,z0)
 local=at_height(cam,arc,arc[:,2]-resid)
 expected=((plane-arc[:,:2])*nor).sum(1)*mm
 measured=np.array([intersect(p[:2],direction,line[:end,:2]) for p,direction in zip(arc,nor)])*mm
 relief=((local-arc[:,:2])*nor).sum(1)*mm
 for j in range(len(arc)):
  rows.append(dict(view=v,index=j,above_skin_mm=resid[j]*mm,measured_mm=measured[j],predicted_mm=expected[j],after_subtracting_parallax_mm=measured[j]-expected[j],local_relief_component_mm=relief[j]))
 records[v]=dict(outline=line[:,:2]*mm,predicted=plane*mm)
 print(v,'observed / predicted / residual / relief',np.median([measured,expected,measured-expected,relief],axis=1).round(3))
table('parallax',rows)
A=np.array([[r['measured_mm'],r['predicted_mm'],r['after_subtracting_parallax_mm'],r['local_relief_component_mm']] for r in rows]).reshape(3,-1,4)
print('mm per spacing',mm,'plane z',z0,'rise range',mm*np.percentile(resid,[0,50,100]))
print('median spans before, predicted, residual, local',np.median(np.ptp(A,axis=0),axis=0))
print('before and after local alone',np.median(np.ptp(A[:,:,0]-A[:,:,3],axis=0)))
(out/'arc.json').write_text(json.dumps(dict(arc=arc*mm,records=records),default=lambda x:x.round(5).tolist()))
# A second test. Fix transverse stations and directions, re-estimate height from two manual traces only.
depths=np.arange(-.35,.6001,.0005)
U=[];cams=[]
for v,(eye,d),end in zip(views,list(polygons())[i],[9,8,7]):
 cam=(eye-O)@B/u;cams.append(cam)
 dirs=d[:end]@B
 curve=cam+dirs[None,:,:]*((depths[:,None,None]-cam[2])/dirs[None,:,2:3])
 estimates=[]
 for origin,axis in zip(arc[:,:2],nor):
  side=(curve[:,:,:2]-origin)@np.array([-axis[1],axis[0]])
  mask=(side[:,:-1]*side[:,1:])<=0
  j=mask.argmax(1);a=np.arange(len(depths))
  left,right=side[a,j],side[a,j+1]
  xy=curve[a,j,:2]+(left/(left-right))[:,None]*(curve[a,j+1,:2]-curve[a,j,:2])
  estimates.append(np.where(mask.sum(1)==1,(xy-origin)@axis,np.nan))
 U.append(estimates)
U=np.array(U)
tests=[]
for omit,v in enumerate(views):
 left,right=np.delete(U,omit,axis=0)
 for j in range(len(arc)):
  z=depths[np.nanargmin(abs(left[j]-right[j]))]
  def prediction(Z):
   h=np.abs(depths-Z).argmin()
   off=(left[j,h]+right[j,h])*.5
   assert np.isfinite(off)
   xy=arc[j,:2]+nor[j]*off
   return (at_height(cams[omit],np.array([[*xy,depths[h]]]),z0)[0]-arc[j,:2])@nor[j]*mm
  r=rows[omit*len(arc)+j]
  obs=r['measured_mm']
  tests.append(dict(omitted=v,index=j,fit_height_mm=z*mm,above_local_mm=(z-arc[j,2]+resid[j])*mm,observed_mm=obs,
   baseline_error_mm=abs(prediction(z0)-obs),local_sheet_error_mm=abs(prediction(arc[j,2]-resid[j])-obs),free_error_mm=abs(prediction(z)-obs)))
table('edge-transfer',tests)
for name in views+['All']:
 rr=[r for r in tests if name=='All' or r['omitted']==name]
 print(name,[(k, np.round(np.median([r[k] for r in rr]),3).item()) for k in ['above_local_mm','baseline_error_mm','local_sheet_error_mm','free_error_mm']])
# Cross-check without setting the probe locations or their directions from the fitted 3D arc.
from census import project,ray
def proj(v,X):
 return project(v,X@B.T*u+O)*2.25-.5-base['views'][v][:2]
poly={v:np.array(base['outlines'][v]['top'][:j],float) for v,j in zip(views,[9,8,7])}
def dist(points,v):
 a=poly[v][:-1];b=np.diff(poly[v],axis=0)
 delta=points[...,None,:]-a
 lam=np.clip(np.sum(delta*b,axis=-1)/np.sum(b*b,axis=-1),0,1)
 return norm(delta-lam[...,None]*b).min(-1)
cases=[];disp=[]
for held in views:
 for anchor in views:
  if held==anchor:continue
  other=next(v for v in views if v not in [held,anchor])
  path=poly[anchor];ds=np.r_[0,np.cumsum(norm(np.diff(path,axis=0)))]
  pos=np.stack([np.interp(np.arange(24,33)/40*ds[-1],ds,k) for k in path.T],axis=1)
  eye,d=ray(anchor,(pos+base['views'][anchor][:2]+.5)/2.25)
  origin=(eye-O)@B/u;d=d@B
  def xyz(h):
   return origin+d[:,None,:]*(np.atleast_1d(h)[None,:,None]-origin[2])/d[:,None,2:3]
  assert abs(proj(anchor,xyz(z0)[:,0])-pos).max()<1e-4
  error=dist(proj(other,xyz(depths)),other)
  free=depths[error.mean(0).argmin()]
  assert depths[0]<free<depths[-1]
  record=dict(held=held,anchor=anchor,other=other,height_mm=(free-s['regions']['P10']['surface'])*mm)
  overlay=dict(**record,trace=poly[held].tolist())
  for label,h in [('raised',free),('flat',z0),('skin',s['regions']['P10']['surface'])]:
   pixel=proj(held,xyz(h)[:,0]);err=dist(pixel,held)
   record[label]=float(np.median(err))
   overlay[label]=pixel.round(3).tolist()
  cases.append(record);disp.append(dict(**overlay,scores=record))
  print(held,anchor,'height, raised, baseline, sheet',np.round(list(record.values())[3:],2))
table('pair-test',cases)
(out/'pair-test.json').write_text(json.dumps(disp))
# Read the original image at each predicted curve, without following the observed trace or sliding the curve.
import hashlib,cv2 as cv
photoIndex={r['view']:r for r in csv.DictReader(open('evidence/p10/sources.csv'))}
contrast=[]
for record in disp:
 v=record['held'];row=photoIndex[v]
 file=Path('evidence/p10')/(v+'.png')
 assert hashlib.sha256(file.read_bytes()).hexdigest()==row['sha256']
 img=cv.imread(str(file),0).astype(np.float32)
 offset=np.array([int(row['x0']),int(row['y0'])])-base['views'][v][:2]
 for label in ['skin','flat','raised']:
  pos=np.array(record[label])-offset
  normal=unit(np.gradient(pos,axis=0))[:,::-1]*[1,-1]
  for sigma in (.8,1.3,2.):
   blurred=cv.GaussianBlur(img,(0,0),sigma)
   for radius in [2,4,6]:
    grid=pos[:,None,:]+np.array([radius,-radius])[None,:,None]*normal[:,None,:]
    assert (grid>0).all() and (grid<img.shape[::-1]).all()
    tones=cv.remap(blurred,grid.astype('f'),None,cv.INTER_LINEAR)
    diff=tones[:,0]-tones[:,1]
    contrast.append(dict(omitted=v,anchor=record['anchor'],model=label,sigma=sigma,radius=radius,median_contrast=np.median(diff)))
table('contrast',contrast)
for r in disp:
 z=[a for a in contrast if a['omitted']==r['held'] and a['anchor']==r['anchor']]
 scores=np.array([a['median_contrast'] for a in z]).reshape(3,9)
 print(r['held'],r['anchor'],'contrast: skin, flat, raised',scores[:,4].round(1),'wins',sum(scores[2]>scores[:2].max(0)))
