"""Frozen predictions on surfaces separate from the July panel."""
import hashlib,base64
from assembly import read,norm,unit,xform,angle,ray,air,cam,state,guidepoints,surface,getcloud,data
import numpy as np,cv2 as cv,json,csv
import os
from pathlib import Path
from census import ray as fieldray
out=Path('evidence/roof-test');out.mkdir(exist_ok=True)
def table(name,rows):
 with (out/(name+'.csv')).open('w') as f:
  w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n');w.writeheader();w.writerows(rows)
def write(name,d): (out/(name+'.json')).write_text(json.dumps(d,default=lambda x:x.tolist(),allow_nan=False,separators=(',',':'))+'\n')
picks=read('src/roof-test')
F=read('evidence/assembly/features');P=read('evidence/prediction/model')
poses={k:np.array(m) for k,m in read('evidence/assembly/registration').items() if k in ['front','fixedScale','side']}
B=np.array(read('evidence/trace/model')['basis'])
n=np.array(P['normals']);n*=np.sign(n@B[:,2])[:,None]
u=unit(B[:,0]-n*(n@B[:,0])[:,None]);v=np.sign(np.linalg.det(B))*np.cross(n,u)
a=np.array([F[k]['axes'] for k in P['ids']])
theta=np.angle(np.exp(2j*np.arctan2(np.einsum('ijk,ik->ij',a,v),np.einsum('ijk,ik->ij',a,u))).mean())/2
print('typical',np.degrees(theta))
def flat(d,n):return unit(d-n*(d@n))
def predictions(x,n,M,p):
 A=M[:,:3];s=unit(A@B[:,2]);r=unit(A@B[:,0])
 d=xform(M,p)-x;parallel=unit(A@P['fits']['All']['parallel']['dir'])
 # Orient the local reference normal consistently with the outside of the road panel.
 eye=fieldray('J012',[0,0])[0]
 side=np.sign((eye-F['P10']['x'])@B[:,2])
 z=n*side
 def turn(e):return unit(e*np.cos(theta)+np.sign(np.linalg.det(B))*np.cross(z,e)*np.sin(theta))
 # Two extensions of a local reference row onto a different surface.
 c=side*s;w=np.cross(c,n)
 transported=r+np.cross(w,r)+np.cross(w,np.cross(w,r))/(1+c@n)
 return dict(point=flat(d,n),parallel=flat(parallel,n),typical=turn(flat(r,n)),transport=turn(unit(transported))),d
files={v:Path('evidence/aircraft/'+v+'.jpg') for v in ['D590','H12','H16','D609','ABC04']}
files.update({v:Path('evidence/cockpit-state/'+v+'.jpg') for v in ['D295','L08','D595','D611']})
files['X16']=Path('evidence/cockpit-state/X16-roof.png')
files['plate']=out/'plate.png'
origin=Path(os.environ.get('MH17_RESEARCH', 'research')) / 'outside/i1_6.jpg'
if origin.exists():
 assert hashlib.sha256(origin.read_bytes()).hexdigest()=='2490b3115ed17afd6208f506cb46faa92329cdc4c6113dcacb71bb679f2adec0'
 x,y,w,h=picks['plateCrop'];cv.imwrite(str(files['plate']),cv.imread(str(origin))[y:y+h,x:x+w])
imgs={k:cv.imread(str(path)) for k,path in files.items()}
# All cameras below act in nominal aircraft coordinates.
S=norm(air[0,:3]);A=air[:,:3]/S
cameras={}
for name in ['D590','H12','H16','D609','ABC04','X16','plate']:
 v='H16' if name in ['X16','plate'] else name
 R=cam[v]['M'][:,:3]@A.T;eye=xform(air,ray(v,[0,0])[0])
 off={'X16':[1100,300],'plate':picks['plateCrop'][:2]}.get(name,[0,0])
 scale=2.88 if name!=v else 1
 cameras[name]=(R,eye,cam[v]['pp']*scale-off,cam[v]['focal']*scale)
def uv(c,X):
 R,o,pp,f=c;v=(X-o)@R.T
 return pp+v[...,:2]/v[...,2:]*f
def cast(c,U,x,n):
 R,o,pp,f=c;d=np.c_[(np.array(U)-pp)/f,np.ones(len(U))]@R
 z=((x-o)@n)/(d@n);assert min(z)>0
 return o+d*z[:,None]
def axis(c,U,x,n):
 q=cast(c,U,x,n)
 if len(q)==2:return unit(q[1]-q[0]),None
 e=unit(q[1]-q[0]);b=np.array([e,np.cross(n,e)])
 m=cv.moments(np.float32((q-x)@b.T*1000))
 l,W=np.linalg.eigh(np.array([[m['mu20'],m['mu11']],[m['mu11'],m['mu02']]])/m['m00'])
 return W[:,1]@b,float(np.sqrt(l[1]/l[0]))
cal=[];cals={}
def detached(v,excluded):
 # Withhold the feature being scored. Test focal lengths across a wide range.
 tags=[k for k,r in state['roof'].items() if r['keep'] and k not in excluded]
 X=np.array([F[k]['x'] for k in tags]);Y=np.array([state['roof'][k]['obs'][v] for k in tags])
 h,w=imgs[v].shape[:2];pp=np.array([w/2,h/2]);cases=[]
 for ratio in [.75,1,1.5,2,3,5,8]:
  f=w*ratio;K=np.array([[f,0,w/2],[0,f,h/2],[0,0,1]])
  ok,r,t=cv.solvePnP(X,Y,K,None,flags=cv.SOLVEPNP_SQPNP);assert ok
  r,t=cv.solvePnPRefineLM(X,Y,K,None,r,t)
  R=cv.Rodrigues(r)[0];o=-R.T@t.ravel();c=(R,o,pp,f)
  assert np.all(((X-o)@R.T)[:,2]>0)
  rms=np.sqrt(np.mean(norm(uv(c,X)-Y)**2))
  miss=[norm(uv(c,np.array(F[k]['x']))-state['roof'][k]['obs'][v]) for k in excluded]
  cases.append((rms,c))
  cal.append(dict(view=v,excluded='+'.join(excluded),controls=len(tags),f_over_width=ratio,train_rms_px=rms,held_mean_px=np.mean(miss),held_max_px=max(miss)))
 return [c for rms,c in sorted(cases,key=lambda q:q[0])]
def camera(v,k):
 if v in cameras:return [cameras[v]]
 if (v,k) not in cals:cals[v,k]=detached(v,['start','end'] if k=='streak' else [k])
 return cals[v,k]
def geom(k):
 if k=='streak':
  x=np.mean([F[t]['x'] for t in ['start','end']],0)
  U=np.mean(picks[k]['D590'],0);part='Roof'
 else:
  x=np.array(F[k]['x']);part=F[k]['part'];U=F[k]['obs'][data['parts'][part][0]]
 v=data['parts'][part][0];back=surfs[part];ans={}
 for name,w in [('base',None),*back.trials.items()]:
  q=np.array(U)+[[0,0],[1,0],[0,1]]
  y,i,j=back(q) if w is None else back(q,w)
  n=unit(np.cross(i-y,j-y));n*=np.sign(n@(cameras[v][1]-x))
  ans[name]=(y if k.endswith('Gap') else x,n)
 return ans
def segmentation(scene):
 records=[]; stored={}
 for k in ['open','round','pit']:
  x,n=geom(k)['base']
  predicted,d=predictions(x,n,poses['front'],P['fits']['All']['point']['p'])
  for v in ['L08','D295','D590','X16']:
   c=camera(v,k)[0]
   xy=np.array(state['roof'][k]['obs'][v])-([1100,300] if v=='X16' else [0,0])
   u,t=np.rint(xy).astype(int)
   radius=65 if v=='X16' else 44 if k=='open' else 19
   im=imgs[v][t-radius:t+radius+1,u-radius:u+radius+1]
   gray=cv.cvtColor(im,cv.COLOR_BGR2GRAY).astype(float)
   method='gray'
   if k=='open' and v in ['L08','D295']:
    method='colour';signal=norm(im.astype(float)-im[radius,radius]);seed=[radius,radius]
    levels=[20,35,50,65]
   else:
    y,z=np.indices(gray.shape);dist=np.hypot(y-radius,z-radius)
    peak=np.unravel_index(np.argmin(np.where(dist<=4,gray,999)),gray.shape)
    low=gray[peak];bg=np.median(gray[(dist>.63*radius)&(dist<.94*radius)])
    seed=peak;signal=(gray-low)/max(1,bg-low);levels=[.35,.5,.65]
   if k!='open':
    if k not in scene:
     scene[k]=dict(x=x,n=n,views={},poses={})
     for name,M in poses.items():
      pred,vec=predictions(x,n,M,P['fits']['All']['point']['p'])
      scene[k]['poses'][name]=dict(pred=pred,elevation=np.degrees(np.arcsin(unit(vec)@n)),point=x+vec)
   for level in levels:
    _,labels,st,_=cv.connectedComponentsWithStats(np.uint8(signal<level))
    idx=labels[tuple(seed)]
    l,b,w,h,count=st[idx]
    why='edge' if min(l,b)<=0 or max(l+w,b+h)>=len(gray) else 'tiny' if count<12 else 'weak' if method=='gray' and bg-low<32 else 'ok'
    rec=dict(site=k,view=v,method=method,threshold=level,pixels=count,status=why,aspect=None,point=None,parallel=None,typical=None,transport=None)
    if why=='ok':
     poly=cv.findContours(np.uint8(labels==idx),cv.RETR_EXTERNAL,cv.CHAIN_APPROX_SIMPLE)[0][0][:,0,:]+[u-radius,t-radius]
     a,ratio=axis(c,poly,x,n)
     rec.update(aspect=ratio,**{m:angle(a,p) for m,p in predicted.items()})
     if k!='open' and level==.5:
      scene[k]['views'][v]=dict(axis=a,poly=poly,aspect=ratio,calChange=max(angle(a,axis(cf,poly,x,n)[0]) for cf in camera(v,k)))
     if k=='open' and v in ['L08','D295'] and level==35:stored[v]=dict(axis=a,poly=poly,aspect=ratio)
    records.append(rec)
 table('segmentation',records)
 for v,value in stored.items():scene['open']['views'][v]['colour']=value

def display(scene):
 # Reproject short axes at the feature and centre the strokes on each observed contour.
 for k,r in scene.items():
  for v,q in r['views'].items():
   c=camera(v,k)[0]
   x=r['x']
   def direction(a):return unit(uv(c,x+.001*a)-uv(c,x-.001*a))
   for name,t in r['poses'].items():
    q[name]={model:direction(a) for model,a in t['pred'].items()}
   q['measured']=direction(q['axis'])
   if 'colour' in q:q['colour']['measured']=direction(q['colour']['axis'])
   p=np.array(q['poly']);span=np.ptp(p,axis=0);cx,cy=(p.max(0)+p.min(0))/2
   width=int(max(63,max(span[0],span[1]*1.5)*2.45))
   h,w=imgs[v].shape[:2];width=min(w,width);height=min(h,int(width*.67))
   left=int(np.clip(cx-width/2,0,w-width));top=int(np.clip(cy-height/2,0,h-height))
   roi=imgs[v][top:top+height,left:left+width]
   q['box']=[left,top,width,height];q['photo']=base64.b64encode(cv.imencode('.webp',roi,[cv.IMWRITE_WEBP_QUALITY,95])[1]).decode()
   q['source']=str(files[v])
 def rounded(a):
  if isinstance(a,dict):return {k:rounded(v) for k,v in a.items()}
  if isinstance(a,np.ndarray):return a.round(7).tolist()
  if isinstance(a,float):return round(a,6)
  return a
 html=Path('src/roof-test.html').read_text().replace('/*DATA*/',json.dumps(rounded(scene),separators=(',',':')))
 Path('roof-test-preview.html').write_text(html)
 Path('roof-test.html').write_text(html.replace('<body>','<body class="full">'))
 print('viewer',len(html))
def main():
 global surfs
 cloud=getcloud();g=guidepoints()
 surfs={k:surface(k,cloud,g)[0] for k in ['Roof','Front plate','Right screen','Left screen']}
 contours={k:picks[k] for k in ['open','streak']}
 for k in ['upper','middle','lower','rightGap','leftGap']:
  contours[k]={v:r['rim'] for v,r in F[k].get('shapes',{}).items() if v!='H16' or k.endswith('Gap')}
  if k in picks:contours[k]['plate']=picks[k]
 rows=[];sides=[];variants=[];scene={}
 for k,polys in contours.items():
  gs=geom(k);x,n=gs['base'];scene[k]=dict(x=x,n=n,views={},poses={})
  for pose,M in poses.items():
   for trial,p in P['alternates'].items():
    for guide,(X,N) in gs.items():
     pred,d=predictions(X,N,M,p['point'])
     signed=d@N;el=np.degrees(np.arcsin(unit(d)@N))
     sides.append(dict(site=k,pose=pose,panel_planes=trial,guide=guide,clearance_m=signed,elevation_deg=el))
     if trial=='baseline' and guide=='base':scene[k]['poses'][pose]=dict(pred=pred,elevation=el,point=X+d)
     for v,poly in polys.items():
      c=camera(v,k)[0];a,ratio=axis(c,poly,X,N)
      miss={key:angle(t,a) for key,t in pred.items()}
      record=dict(site=k,view=v,pose=pose,panel_planes=trial,guide=guide,aspect=ratio,**miss)
      variants.append(record)
      if trial=='baseline' and guide=='base':
       rows.append(record)
       if pose=='front':
        angles=[axis(cf,poly,X,N)[0] for cf in camera(v,k)]
        scene[k]['views'][v]=dict(poly=poly,axis=a,aspect=ratio,calChange=max(angle(a,t) for t in angles))
  print(k, 'elevation',round(scene[k]['poses']['front']['elevation'],1))
  for r in rows:
   if r['site']==k and r['pose']=='front':print(r['view'],np.round([r.get('aspect') or 0,*[r[t] for t in ['point','parallel','typical','transport']],scene[k]['views'][r['view']]['calChange']],1))
 segmentation(scene)
 table('cameras',cal);table('angles',rows);table('side',sides);table('sensitivity',variants)
 write('model',scene)
 display(scene)
if __name__=='__main__':main()
