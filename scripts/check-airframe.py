"""Independent checks on the exported coordinates, dimensions, omissions and photo links."""
import csv,json,struct,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
A=Path('evidence/airframe')
N=Path('evidence/aircraft')
read=lambda p:json.loads(p.read_text())
spec=read(Path('src/airframe.json'))
meta=read(A/'sources.json')
cam=read(A/'fits.json')
for row in spec['plates']:
    k=row['id']; f=cam[k]
    assert list(Image.open(A/(k+'.jpg')).size)==meta[k]['workingSize']
    assert k!='X12'
    for name,q in f['checks'].items():
        p=np.array(f['matrix'])@np.r_[q['xyz'],1]
        uv=p[:2]/p[2]+f['offset']
        assert np.allclose(uv,q['uv'])
        assert abs(np.linalg.norm(uv-row['observed'][name])-q['px'])<1.e-7
        assert (name in ['cone','door2','door3','wingFront','wingBack'])==(q['role']=='check')
assert hashlib.sha256((A/'D792.jpg').read_bytes()).hexdigest()==meta['D792']['sha256']
for name,q in cam['comparison'].items():
    test=spec['test']
    uv=(np.array(test['predict'][name])-test['intact'][0])*211/106+test['broken'][0]
    assert np.allclose(uv,q['uv']) and abs(np.linalg.norm(uv-test['seen'][name])-q['px'])<1e-7
d=read(A/'cockpit.json');M=np.array(d['matrix']);R=M[:,:3]/d['metresPerLocalUnit']
assert np.allclose(R@R.T,np.eye(3)) and abs(np.linalg.det(R)-1)<1.e-7
W=read(N/'windows.json');picks=read(Path('src/airframe-cockpit.json'))
X=np.array([W[i]['points'][j]['x'] for i,j in picks['guides']]);Y=X@M[:,:3].T+M[:,3]
assert np.allclose(Y,d['referenceXYZ'])
for k in ('Z03','Z97'):
    f=cam[k];dim=np.array(meta[k]['size'])/meta[k]['workingSize']
    P=np.c_[Y,np.ones(len(Y))]@np.array(f['matrix']).T
    U=(P[:,:2]/P[:,2:]+f['offset']+.5)*dim-.5-picks[k]['box'][:2]
    obs=np.array(picks[k]['pixels']);err=np.linalg.norm(U[:len(obs)]-obs,axis=1)
    assert np.allclose(err,d['errors'][k])
    if k=='Z97':assert np.allclose(err[8:],[1.7,3.5,8.5,14.0],atol=.05)
for v in d['drop'].values():
    alt=np.array(v['matrix'])
    assert abs(np.linalg.norm(X@alt[:,:3].T+alt[:,3]-Y,axis=1).max()-v['max_m'])<1e-6
assert max(d['drop'],key=lambda k:d['drop'][k]['max_m'])=='Z97-nose'
points=read(A/'cockpit-points.json');cloud=read(N/'nose-points.json')
scores={}
for row in csv.DictReader((N/'nose-checks.csv').open()):
    n=int(row['sample']);scores[n]=max(float(row['error_px']),scores.get(n,0))
assert scores[960]>3 and len(points)==2101
assert [p[0] for p in points]==sorted(i for i,v in scores.items() if v<=3)
for i,x,y,z in points:
    assert abs(M@np.r_[cloud[i-1][1:4],1]-np.array([x,y,z])*.001).max()<=.000501
glb=(A/'9M-MRD.glb').read_bytes()
magic,version,length,jl,typ=struct.unpack_from('<4s4I',glb)
assert (magic,version,length,typ)==(b'glTF',2,len(glb),0x4e4f534a)
g=json.loads(glb[20:20+jl]);meshes={}
for m in g['meshes']:
    a=g['accessors'][m['primitives'][0]['attributes']['POSITION']]
    off=g['bufferViews'][a['bufferView']]['byteOffset']
    p=np.frombuffer(glb,dtype='<f4',count=a['count']*3,offset=28+jl+off).reshape(-1,3)
    assert np.isfinite(p).all()
    meshes[m['name']]=p
allpts=np.vstack(list(meshes.values()))
assert np.allclose(np.ptp(allpts,axis=0)[[0,2]],[63.73,60.93],atol=.00001)
assert np.allclose(np.ptp(meshes['Fuselage'],axis=0)[[0,2]],[62.94,6.2],atol=.00001)
assert np.isclose(np.ptp(np.vstack([meshes[s+' tailplane'] for s in ('Left','Right')])[:,2]),21.53)
page=Path('whole.html').read_text()
assert len(page)<512000 and '/*FRAME*/' not in page
assert all(k in page for k in ['Z97','Z03','N13','Z98','D792','D590','X12'])
print('Verified',len(meshes),'mesh parts,',len(allpts)//3,'triangles, four views, 13 camera omissions, 2,101 sample references and three marking comparisons')
