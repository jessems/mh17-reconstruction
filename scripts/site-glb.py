"""Export two true-scale patches in a shared, local east / up / south frame."""
import csv
from io import BytesIO
import json
from pathlib import Path
import struct
import numpy as np
from PIL import Image

src=Path('evidence/sites')
credit=('July 20, 2014 QuickBird image © DigitalGlobe via Aviation Week. Terrain produced using '
        'Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 '
        'provided under COPERNICUS by the European Union and ESA; all rights reserved. The licensor '
        'and entities responsible for the programme and data assume no liability.')
g=dict(asset=dict(version='2.0',copyright=credit,generator='scripts/site-glb.py'),
       scene=0,scenes=[dict(nodes=[0,1])],nodes=[],meshes=[],materials=[],
       accessors=[],bufferViews=[],extensionsUsed=['KHR_materials_unlit'])
payload=bytearray()


def view(b,target=None):
    d=dict(buffer=0,byteOffset=len(payload),byteLength=len(b))
    if target:
        d['target']=target
    g['bufferViews'].append(d)
    payload.extend(b)
    payload.extend(bytes(-len(payload)%4))
    return len(g['bufferViews'])-1


def accessor(a,kind):
    idx=kind=='SCALAR'
    array=np.asarray(a,dtype='<u2' if idx else '<f4')
    d=dict(type=kind,count=len(array),componentType=5123 if idx else 5126,
           bufferView=view(array.tobytes(),34963 if idx else 34962))
    if kind=='VEC3':
        d.update(min=array.min(axis=0).tolist(),max=array.max(axis=0).tolist())
    g['accessors'].append(d)
    return len(g['accessors'])-1


n=json.loads((src/'ground.json').read_text())['n']
k=np.arange((n+1)**2).reshape(n+1,n+1)[:-1,:-1].ravel()
indices=accessor((k[:,None]+[0,n+1,1,1,n+1,n+2]).ravel(),'SCALAR')
buf=BytesIO()
Image.open(src/'jul20-2200.webp').convert('RGB').save(buf,format='JPEG',quality=93,subsampling=0)
g['images']=[dict(bufferView=view(buf.getvalue()),mimeType='image/jpeg')]
g['textures']=[dict(source=0,sampler=0)]
g['samplers']=[dict(wrapS=33071,wrapT=33071)]
for i,(f,title) in enumerate([('surface','Hrabove · QuickBird 20 July 2014'),
                              ('november','November GPS area · elevation colours only')]):
    grid=np.loadtxt(src/(f+'.csv'),delimiter=',',skiprows=1)
    u,v,lat,lon,h=grid.T
    if i==0:
        origin=len(h)//2
        lat0,lon0=lat[origin],lon[origin]
        metres=np.pi*6378137/180
        g['extras']=dict(originLatitude=lat0,originLongitude=lon0,heightOriginMetres=250,
                         axes='X east, Y up, Z south. The gap between sites is unmodelled. No part locations.',
                         imageSource='https://aviationweek.com/defense-space/space/update-digitalglobes-after-images-mh17-crash-site')
    xyz=np.column_stack(((lon-lon0)*metres*np.cos(np.deg2rad(lat0)),h-250,(lat0-lat)*metres))
    attributes={'POSITION':accessor(xyz,'VEC3')}
    pbr=dict(metallicFactor=0,roughnessFactor=1)
    if i==0:
        attributes['TEXCOORD_0']=accessor(np.column_stack((u,v))/n,'VEC2')
        pbr['baseColorTexture']=dict(index=0)
    else:
        rgb=(np.clip((h[:,None]-275)/45,0,1)*[171,108,38]+[36,91,109])/255
        attributes['COLOR_0']=accessor(((rgb+.055)/1.055)**2.4,'VEC3')
    g['materials'].append(dict(pbrMetallicRoughness=pbr,extensions={'KHR_materials_unlit':{}},doubleSided=True))
    g['meshes'].append(dict(primitives=[dict(attributes=attributes,indices=indices,material=i)]))
    g['nodes'].append(dict(name=title,mesh=i))
g['buffers']=[dict(byteLength=len(payload))]
meta=json.dumps(g,separators=(',',':')).encode()
meta+=b' '*(-len(meta)%4)
raw=struct.pack('<4s4I',b'glTF',2,28+len(payload)+len(meta),len(meta),0x4e4f534a)
Path('Sites.glb').write_bytes(raw+meta+struct.pack('<II',len(payload),0x004e4942)+payload)
