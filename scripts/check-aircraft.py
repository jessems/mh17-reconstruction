"""Verify the aircraft files, reproject the 3D points and test unused observations."""
from pathlib import Path
import hashlib,csv,json,struct
from collections import Counter
import numpy as np
from PIL import Image

A=Path('evidence/aircraft')
cams=json.loads((A/'cameras.json').read_text())
files=list(csv.DictReader((A/'images.csv').open()))
assert len(files)==25 and len({r['working_sha256'] for r in files})==25
assert {r['id'] for r in files if r['role']=='reference'}=={'ABC04'}
assert {r['id'] for r in files if r['role'] in cams}=={k for group in cams.values() for k in group}
for row in files:
 p=A/row['working_image']
 assert hashlib.sha256(p.read_bytes()).hexdigest()==row['working_sha256']
 assert list(Image.open(p).size)==[int(row[k]) for k in ['width','height']]
 assert row['link'].startswith('https://')
for k,frames in cams.items():
 pts=json.loads((A/(k+'-points.json')).read_text())
 X=np.array([p[1:4] for p in pts]);n=len(pts)
 assert np.isfinite(X).all()
 assert all(len(set(o[0] for o in p[-1]))==len(p[-1])>=2 for p in pts)
 count=Counter(len(p[-1]) for p in pts)
 assert (n,n-count[2])=={'nose':(37840,2480),'panel':(18333,3848),'yard':(885,6)}[k]
 errors=np.zeros(n);angles=np.zeros(n);rays=np.zeros((len(frames),n,3));centres=[];pixels=[]
 for j,(id,meta) in enumerate(frames.items()):
  m=np.array(meta['M']);f=meta['focal'];c=np.array(meta['size'])/2
  assert np.allclose(m[:,:3]@m[:,:3].T,np.eye(3))
  centre=-m[:,:3].T@m[:,3];centres.append(centre)
  measured=np.full((n,2),np.nan)
  for i,p in enumerate(pts):
   for key,x,y,score in p[-1]:
    if key==id:
     assert 0<x<c[0]*2 and 0<y<c[1]*2
     assert (score==-1 if p[0] else score>=.87)
     measured[i]=x,y
  present=np.isfinite(measured[:,0]);assert present.any()
  pixels.append(measured)
  # Undo lens distortion to recover the observed lines of sight.
  target=(measured[present]-c)/f
  ray=target.copy()
  for t in range(10):ray=target/(1+meta['k']*(ray**2).sum(axis=1,keepdims=True))
  world=np.c_[ray,np.ones(len(ray))]@m[:,:3]
  rays[j,present]=world/np.linalg.norm(world,axis=1,keepdims=True)
  q=X[present]@m[:,:3].T+m[:,3]
  assert np.all(q[:,2]>0)
  v=q[:,:2]/q[:,2:]
  uv=v*(1+meta['k']*(v*v).sum(axis=1,keepdims=True))*f+c
  errors[present]=np.maximum(errors[present],np.linalg.norm(measured[present]-uv,axis=1))
  for b in range(j):
   co=present&(np.linalg.norm(rays[b],axis=1)>.5)
   angles[co]=np.maximum(angles[co],np.degrees(np.arccos(np.clip(np.abs((rays[j,co]*rays[b,co]).sum(axis=1)),0,1))))
 assert np.max(abs(errors-np.array([p[8] for p in pts])))<.001
 # Feature angles were measured from the fitted point, patch angles from observed rays.
 fitted=np.array([bool(p[0]) for p in pts])
 reported=np.array([p[7] for p in pts]);assert np.min(reported)>=4
 assert np.max(abs(angles[~fitted]-reported[~fitted]))<.001
 for i in np.where(fitted)[0]:
  a=np.array([centres[j]-X[i] for j in range(len(frames)) if rays[j,i].any()])
  a/=np.linalg.norm(a,axis=1,keepdims=True)
  assert abs(np.degrees(np.arccos(np.min(abs(a@a.T))))-reported[i])<.001
 assert np.max(errors[fitted])<=2.001 and np.max(errors[~fitted])<=1.451
 # Leave each view out of a point solve. Use the remaining observations only
 # if at least two have a ray angle of 4 degrees or more. Camera poses stay fixed.
 checks=[];scores=np.full(n,-1.,dtype=float);records=[]
 for j,meta in enumerate(frames.values()):
  ix=np.flatnonzero(np.isfinite(pixels[j][:,0])&(np.isfinite(np.array(pixels)[:,:,0]).sum(axis=0)>=3))
  if not len(ix):continue
  r=rays[:,ix].copy();r[j]=0
  mask=np.linalg.norm(r,axis=2)>.5
  cosine=np.einsum('vnd,wnd->nvw',r,r)
  use=np.min(np.where(mask.T[:,:,None]&mask.T[:,None,:],abs(cosine),1),axis=(1,2))<=np.cos(np.deg2rad(4))
  if not use.any():continue
  r=r[:,use];ix=ix[use]
  P=mask[:,use,None,None]*(np.eye(3)-r[:,:,:,None]*r[:,:,None,:])
  xyz=np.linalg.solve(P.sum(axis=0),np.einsum('vnij,vj->ni',P,np.array(centres))[:,:,None])[:,:,0]
  m=np.array(meta['M']);v=xyz@m[:,:3].T+m[:,3]
  assert (v[:,2]>0).all()
  u=v[:,:2]/v[:,2:];pred=np.array(meta['size'])/2+meta['focal']*u*(1+meta['k']*(u*u).sum(axis=1,keepdims=True))
  deviations=np.linalg.norm(pixels[j][ix]-pred,axis=1)
  checks.extend(deviations)
  scores[ix]=np.maximum(scores[ix],deviations)
  records.extend([[i+1,list(frames)[j],*uv.round(5),float(d) if round(float(d),5)==3 else round(float(d),5)] for i,uv,d in zip(ix,pred,deviations)])
 with (A/(k+'-checks.csv')).open('w',newline='') as stream:
  w=csv.writer(stream,lineterminator='\n')
  w.writerow('sample omitted_photo predicted_x predicted_y error_px'.split());w.writerows(records)
 print(k,'tested samples',sum(scores>=0),'over 3px',sum(scores>3),'worst sample',scores.argmax()+1)
 print(k,'features',sum(fitted),'samples',n,'observations',sum(k*n for k,n in count.items()),'omissions',len(checks),'median p90 max',np.percentile(checks,[50,90,100]).round(3))
 buf=(A/(k+'.glb')).read_bytes();magic,ver,total,js,_=struct.unpack('<4s4I',buf[:20]);assert magic==b'glTF' and ver==2 and total==len(buf)
 g=json.loads(buf[20:20+js]);Xglb=np.frombuffer(buf,dtype='<f4',offset=28+js,count=n*3).reshape(n,3)
 assert np.allclose((X-np.array(g['extras']['centre']))@np.array(g['extras']['rotation']).T,Xglb,atol=1e-6)
 assert g['meshes'][0]['primitives'][0]['mode']==0
windows=json.loads((A/'windows.json').read_text());checks=[]
for group in windows:
 for t in group['points']:
  assert t['keep']==(max(o[3] for o in t['obs'] if not o[4])<=6)
  for k,x,y,e,check in t['obs']:
   cam=cams['nose'][k]
   p=np.array(cam['M'])@np.r_[t['x'],1]
   uv=cam['focal']*p[:2]/p[2]+np.array(cam['size'])/2
   assert abs(np.linalg.norm(uv-[x,y])-e)<1e-4
   if check:checks.append(e)
print('Window checks',len(checks),'median and largest',np.median(checks),max(checks))
