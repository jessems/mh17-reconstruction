"""Window readings, JPEG display copies, image inventory and local point exports."""
from pathlib import Path
import json,io,hashlib,csv,struct
from PIL import Image
import numpy as np
A=Path('evidence/aircraft')
C=json.loads((A/'cameras.json').read_text())
def outline():
 results=[]
 for d in json.loads(Path('src/aircraft-rims.json').read_text()):
  keys=[k for k in d if k in C['nose']]
  aa=[];bb=[]
  for k in keys:
   cam=C['nose'][k]
   m=np.array(cam['M'])
   p=(np.array(d[k])-np.array(cam['size'])/2)/cam['focal']
   s=m[:2]-p[:,:,None]*m[2]
   aa.append(s[:,:,:3]);bb.append(-s[:,:,3:])
  X=(np.linalg.pinv(np.concatenate(aa,axis=1))@np.concatenate(bb,axis=1))[:,:,0]
  traces=[]
  for j,x in enumerate(X):
   views=[]
   for k in keys+list(d.get('check',{})):
    test=k not in keys
    if test and str(j) not in d['check'][k]:continue
    xy=d['check'][k][str(j)] if test else d[k][j]
    cam=C['nose'][k];r=np.array(cam['M'])@np.r_[x,1]
    pred=np.array(cam['size'])/2+cam['focal']*r[:2]/r[2]
    views.append([k,*xy,round(float(np.linalg.norm(pred-xy)),4),int(test)])
   traces.append(dict(x=x.tolist(),obs=views,keep=max(o[3] for o in views[:3])<=6))
  results.append(dict(name=d['label'],points=traces))
 (A/'windows.json').write_text(json.dumps(results,indent=1)+'\n')
 print('Window picks',sum(len(g['points']) for g in results),'passed',sum(t['keep'] for g in results for t in g['points']))
def glb(k,cam):
 points=json.loads((A/(k+'-points.json')).read_text())
 p=np.array([r[1:7] for r in points]);X=p[:,:3]
 R=np.array(C[k][cam]['M'])[:,:3].copy();R[1:]*=-1
 o=np.median(X,axis=0)
 xyz=((X-o)@R.T).astype('<f4')
 rgb=p[:,3:]/255
 color=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4).astype('<f4')
 g=dict(asset=dict(version='2.0',generator='scripts/aircraft-export.py'),scene=0,scenes=[dict(nodes=[0])],
        nodes=[dict(name=k+' · unscaled photographic reconstruction',mesh=0)],
        meshes=[dict(primitives=[dict(attributes=dict(POSITION=0,COLOR_0=1),mode=0)])],
        extras=dict(table='evidence/aircraft/'+k+'-points.json',order='Zero-based vertex i is row i. Coordinates have arbitrary scale.',centre=o.tolist(),rotation=R.tolist()),
        bufferViews=[dict(buffer=0,byteOffset=i*xyz.nbytes,byteLength=xyz.nbytes,target=34962) for i in range(2)],
        accessors=[dict(bufferView=i,componentType=5126,count=len(points),type='VEC3',min=a.min(0).tolist(),max=a.max(0).tolist()) for i,a in enumerate([xyz,color])],
        buffers=[dict(byteLength=2*xyz.nbytes)])
 j=json.dumps(g,separators=(',',':')).encode();j+=b' '*(-len(j)%4)
 b=xyz.tobytes()+color.tobytes()
 (A/(k+'.glb')).write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(j)+len(b),len(j),0x4e4f534a)+j+struct.pack('<II',len(b),0x004e4942)+b)
def images():
 allphotos={i:p for d in C.values() for i,p in d.items()}
 for k,fn,credit,url in [
 ('H03','H03.jpg','Bloomberg · side view','https://assets.bwbx.io/images/users/iqjWHBFdfxIU/ij2uz76j2qzM/v1/1200x779.jpg'),
 ('D381','../dsb33.jpg','DSB photo · PDF p. 79','https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page=79'),
 ('N64','../010.jpg','NLR photo · PDF p. 19','https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/3ae49217f73breport_mh17_crash_appendix_nlr.pdf#page=19')]:
  allphotos[k]=dict(image=fn,credit=credit,url=url,size=Image.open(A/fn).size,sha256=hashlib.sha256((A/fn).read_bytes()).hexdigest())
 (A/'comparison.json').write_text(json.dumps({k:allphotos[k] for k in ('H03','D381','N64')},indent=2)+'\n')
 # Keep later camera checks separate from the frozen bundle and panel matches.
 allphotos['ABC04']=dict(image='ABC04.jpg',role='reference',size=[1417,945],
   source='source-abc/abc-original.jpg',
   sourceHash='467cc297f8b88351c82e7b78f50496e14052cd0bbb0e4132d39245abad1f8787',
   credit='Edo Tams / BLNDR · Dutch Safety Board via ABC News',
   url='https://live-production.wcms.abc-cdn.net.au/fb045eeaa4215562f87b323cc0244118')
 allphotos['ABC04']['sha256']=allphotos['ABC04']['sourceHash']
 with (A/'images.csv').open('w',newline='') as file:
  w=csv.writer(file,lineterminator='\n');w.writerow('id role working_image width height working_sha256 source source_sha256 credit link'.split())
  for k,p in allphotos.items():
   path=A/p['image']
   role=next((g for g,m in C.items() if k in m),p.get('role','comparison'))
   assert hashlib.sha256(path.read_bytes()).hexdigest()==p['sha256']
   w.writerow([k,role,p['image'],*p['size'],p['sha256'],p.get('source',''),p.get('sourceHash',''),p['credit'],p['url']])
   for kind,size,q in [('small',208,40),('medium',1050,80)]:
    d=A/kind;d.mkdir(exist_ok=True)
    im=Image.open(path);im.thumbnail((size,size),Image.Resampling.LANCZOS);im.save(d/(k+'.webp'),quality=q)
if __name__=='__main__':
 outline()
 for k,m in zip(C,['D590','J007','J046']):glb(k,m)
 images()
