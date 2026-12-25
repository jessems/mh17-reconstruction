from assembly import *
import base64,gzip
def encode(a):return base64.b64encode(a).decode()
models=read('evidence/assembly/mesh');features=read('evidence/assembly/features');poses={k:m for k,m in read('evidence/assembly/registration').items() if k in ['front','fixedScale','side']}
fits=read('evidence/assembly/fits')
photos={r['id']:r for r in csv.DictReader(open('evidence/aircraft/images.csv'))}
def glb():
 doc=dict(asset=dict(version="2.0",generator="MH17 photographic patch study"),scene=0,scenes=[dict(nodes=[])],nodes=[],meshes=[],textures=[],images=[],materials=[],accessors=[],buffers=[],bufferViews=[],extensionsUsed=['KHR_materials_unlit'])
 buf=bytearray();tex={}
 def view(b):
  doc['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=len(b)));buf.extend(b);buf.extend(bytes(-len(buf)%4))
  return len(doc['bufferViews'])-1
 def attr(a,kind):
  dtype='<u2' if kind=='SCALAR' else '<f4'
  a=np.array(a,dtype=dtype);d=dict(bufferView=view(a.tobytes()),componentType=5123 if kind=='SCALAR' else 5126,count=len(a),type=kind)
  if kind=='VEC3':d.update(min=a.min(0).tolist(),max=a.max(0).tolist())
  doc['accessors'].append(d);return len(doc['accessors'])-1
 for name,r in models.items():
  v=r['view'];meta=photos[v]
  if v not in tex:
   i=tex[v]=len(tex);doc['images'].append(dict(name=v,bufferView=view(Path('evidence/aircraft/'+v+'.jpg').read_bytes()),mimeType='image/jpeg'))
   doc['textures'].append(dict(source=i));doc['materials'].append(dict(doubleSided=True,extensions={'KHR_materials_unlit':{}},pbrMetallicRoughness=dict(baseColorTexture=dict(index=i),metallicFactor=0)))
  u=np.array(r['vertices']);x=u[:,:3]
  if name=='July panel':x=xform(np.array(poses['front']),x)
  pos=x[:,[0,2,1]]*[1,1,-1];uv=u[:,3:]/[int(meta['width']),int(meta['height'])]
  a=dict(POSITION=attr(pos,'VEC3'),TEXCOORD_0=attr(uv,'VEC2'))
  doc['meshes'].append(dict(name=name,primitives=[dict(attributes=a,material=tex[v],indices=attr(np.ravel(r['faces']),'SCALAR'))]))
  j=len(doc['nodes']);doc['nodes'].append(dict(mesh=j,name=name,extras=dict(source=v,credit=meta['credit'],state='estimated displayed position')));doc['scenes'][0]['nodes'].append(j)
 doc['buffers'].append(dict(byteLength=len(buf)))
 b=json.dumps(doc,separators=(',',':')).encode();b+=b' '*(-len(b)%4)
 (out/'cockpit.glb').write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(b)+len(buf),len(b),0x4e4f534a)+b+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def webpage(compact):
 views={r['view'] for r in models.values()}
 if compact:views.update(['ABC04','H12'])
 else:views.update(v for r in features.values() for v in r['obs'])
 pics={}
 for v in sorted(views):
  path=Path('evidence/aircraft/'+v+'.jpg');meta=photos[v]
  w,h=int(meta['width']),int(meta['height']);z=[0,0,w,h]
  img=cv.imread(str(path));assert img.shape[:2]==(h,w)
  if compact:
   z={'J010':[450,65,690,485],'D590':[130,40,1094,811],'H16':[240,80,1330,1100],'D609':[250,0,820,735]}.get(v,z)
   x,y,w,h=z; img=img[y:y+h,x:x+w];scale=min(1,(540 if v=='ABC04' else 685)/w)
   img=cv.resize(img,None,fx=scale,fy=scale,interpolation=cv.INTER_AREA)
   uri='data:image/webp;base64,'+encode(cv.imencode('.webp',img,[cv.IMWRITE_WEBP_QUALITY,52])[1])
  else:
   uri='data:image/webp;base64,'+encode(cv.imencode('.webp',img,[cv.IMWRITE_WEBP_QUALITY,89])[1])
  pics[v]=dict(z=z,src=uri,credit=meta['credit'],link=meta['link'])
 def rnd(a):
  if isinstance(a,float):return round(a,5)
  if isinstance(a,dict):return {k:rnd(b) for k,b in a.items()}
  if isinstance(a,list):return [rnd(b) for b in a]
  return a
 F=rnd(features)
 if compact:
  for k,r in F.items():
   if r['part']=='July panel':
    r['obs']={'J010':np.round(project('J010',r['x']),2).tolist()};r['reproject']=True
 for r in F.values():
  for q in r.get('shapes',{}).values():q['diff']={k:q['diff'][k] for k in poses}
 payload=dict(features=F,poses=poses,fits={k:fits[k] for k in poses},profile=read('src/airframe')['profile'][:11],compact=compact,mesh={k:dict(view=r['view'],vertices=np.round(r['vertices'],3 if compact else 6).tolist(),faces=r['faces']) for k,r in models.items()})
 data=encode(gzip.compress(json.dumps(payload,separators=(',',':')).encode(),mtime=0))
 raster=Path('src/photo-mesh.js').read_text()
 html=Path('src/assembly.html').read_text().replace('/*APP*/',raster+Path('src/assembly.js').read_text()).replace('/*PHOTOS*/',json.dumps(pics,separators=(',',':'))).replace('_DATA_',data)
 if not compact:html=html.replace('<body>','<body class="full">')
 target=Path('assembly-preview.html' if compact else 'assembly.html')
 target.write_text(html); print(target,len(html),'packed vertices and measurements',len(data))
 if compact:
  model=read('evidence/prediction/model')
  model.update(poses=poses,mesh=payload['mesh'],sites={k:dict(x=features[k]['x'],axes=features[k]['axes']) for k in model['ids']})
  stream=encode(gzip.compress(json.dumps(model,separators=(',',':')).encode(),mtime=0))
  textures={k:pics[k] for k in sorted(set(r['view'] for r in models.values()))}
  demo=Path('src/prediction.html').read_text().replace('/*APP*/',raster+Path('src/prediction.js').read_text()).replace('/*PHOTOS*/',json.dumps(textures,separators=(',',':'))).replace('_DATA_',stream)
  Path('prediction-preview.html').write_text(demo)
  Path('prediction.html').write_text(demo.replace('<body>','<body class="full">'))
  print('Prediction',len(demo))
if __name__=='__main__':
 glb()
 for compact in [True,False]:webpage(compact)
