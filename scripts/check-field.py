"""Validate field-only geometry, photograph links and GLB payloads. Estimate interpolation sensitivity."""
import numpy as np
from pathlib import Path
import hashlib,json,csv,struct,runpy
from scipy.spatial import cKDTree
from PIL import Image
fn=runpy.run_path('scripts/field-mesh.py')
D=fn['D'];read=fn['read'];cam=read(D/'calibration.json')['cameras']
fn['cam'].update(cam)
meta=read(D/'sources.json')
for n,src in meta.items():
    assert n.startswith(('J','A'))
    f=D/(n+'.jpg')
    if not f.exists():f=fn['A']/f.name
    assert hashlib.sha256(f.read_bytes()).hexdigest()==src['working_sha256']
    assert Image.open(f).size==(2048,1152)
def parse(f):
    b=Path(f).read_bytes()
    magic,version,total,ln,typ=struct.unpack_from('<4s4I',b)
    assert magic==b'glTF' and version==2 and total==len(b) and typ==0x4e4f534a
    gl=json.loads(b[20:20+ln]);buf=b[28+ln:]
    assert len(buf)==gl['buffers'][0]['byteLength']
    def content(i):
        v=gl['bufferViews'][i];return buf[v['byteOffset']:v['byteOffset']+v['byteLength']]
    def attr(i):
        q=gl['accessors'][i];return np.frombuffer(content(q['bufferView']),dtype='<f4' if q['componentType']==5126 else '<u2')
    return gl,content,attr
def validate(g,mesh,slot,path):
    gl,content,attr=parse(path)
    prim=gl['meshes'][slot]['primitives'][0];extras=gl['nodes'][slot]['extras']
    verts=np.array(mesh['vertices']);faces=np.array(mesh['faces'])
    back=gl['meshes'][slot]['primitives'][1]
    assert 'baseColorTexture' not in gl['materials'][back['material']]['pbrMetallicRoughness']
    assert gl['materials'][prim['material']]['pbrMetallicRoughness']['baseColorTexture']['index']==slot
    assert np.array_equal(attr(back['indices']).reshape(-1,3),faces)
    assert np.array_equal(attr(prim['indices']).reshape(-1,3),faces[:,[0,2,1]])
    xyz=attr(prim['attributes']['POSITION']).reshape(-1,3)*[1,-1,-1]/extras['displayScale']+extras['cameraCentre']
    assert np.max(abs(xyz-verts[:,:3]))<1.e-5
    assert np.allclose(attr(prim['attributes']['TEXCOORD_0']).reshape(-1,2),verts[:,3:])
    assert content(gl['images'][slot]['bufferView'])==(D/(g['ref']+'-texture.jpg')).read_bytes()

# Spatially interleaved blocks within each region. Exclude a block from interpolation, not camera calibration.
def trials(key,s,anchors,parts):
    a=s['ref'];scale=s['width']/2048 if a!='J010' else 1.
    out=[];size=max(15,round(.047*s['width']))
    for j,(mask,xy,z,off) in enumerate(parts):
        blocks=((xy[:,0]//size)+2*(xy[:,1]//size))%5
        for split in range(5):
            train=blocks!=split;test=np.where(~train)[0]
            if not len(test) or train.sum()<4:continue
            subset=[(mask,xy[train],z[train],0)]
            m=fn['surface'](key,s,subset)
            v=np.array(m['vertices'])
            if not len(v):continue
            # Look up the actual retained triangles covering the excluded positions.
            uv=v[:,3:]*[s['width'],s['height']];faces=np.array(m['faces'])
            centres=uv[faces].mean(axis=1);tree=cKDTree(centres)
            neigh=tree.query_ball_point(xy[test],r=s['step']*2.1)
            for i,candidates in zip(test,neigh):
                row=[key,j,int(i+off+1),int(split)]
                for f in candidates:
                    tri=faces[f]
                    weights=np.linalg.solve(np.column_stack([uv[tri],np.ones(3)]).T,np.r_[xy[i],1])
                    if weights.min() < -1.e-4:continue
                    dz=1/(weights@(1/v[tri,2]))
                    ray=fn['norm'](cam[a],np.array([xy[i]/scale+s['origin']]))[0]
                    M=fn['getP'](cam[a])
                    X=(np.r_[ray,1]*dz-M[:,3])@M[:,:3]
                    errs=[np.linalg.norm(fn['project'](cam[n],X[None])[0]-[x,y]) for n,x,y in anchors[i+off]['obs'] if n!=a]
                    out.append(row+[round(float(abs(dz/z[i]-1)*100),5),round(float(max(errs)),4)])
                    break
                else:out.append(row+['',''])
    return out

checks=[]
for i,g in enumerate(('panel','marking','yard')):
    s=fn['regions'][g];a=s['ref']
    anchors=read(D/(g+'-anchors.json'))
    parts=[]
    for j,poly in enumerate(s['pieces']):
        mask=fn['region_mask'](s,poly)
        picks=[t for t in anchors if t['part']==j]
        pts=np.array([p['world'] for p in picks])
        xy,z=fn['project'](cam[a],pts,1);xy=fn['refxy'](s,xy)
        assert np.max(abs(xy-np.array([p['xy'] for p in picks])))<.0001
        parts.append((mask,xy,z,sum(len(t[1]) for t in parts)))
    for q in anchors:
        assert len({o[0] for o in q['obs']})>=2
        for n,x,y in q['obs']:
            assert n in meta and 0<=x<=2048 and 0<=y<=1152
            d=np.linalg.norm(fn['project'](cam[n],np.array([q['world']]))[0]-[x,y])
            assert d<=(5.501 if str(q['origin']).startswith('click') else 1.801),(g,q,d)
    for tag in ('','-small'):
        m=read(D/(g+tag+'.json'));V=np.array(m['vertices']);T=np.array(m['faces'])
        assert np.isfinite(V).all() and T.max()<len(V) and T.min()>=0
        assert np.all(np.ptp(np.array(m['part'])[T],axis=1)==0)
        assert np.all((V[:,3:]>=0)&(V[:,3:]<=1))
        assert len(m['anchor'])==len(V) and max(m['anchor'])<len(anchors)
        q=V[:,:3][T];assert np.min(np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1))>1.e-11
        if not tag:
            validate(s,m,i,'Wreckage.glb');validate(s,m,0,D/(g+'.glb'))
    tr=trials(g,s,anchors,parts);checks.extend(tr)
    scores=np.array([r[-2:] for r in tr if r[-1]!=''])
    print(g,len(anchors),len(scores),len(tr),np.percentile(scores,[50,90,100],axis=0).round(2),flush=True)
with (D/'surface-checks.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n');w.writerow('model,patch,point,omission_fold,absolute_depth_difference_percent,largest_other_photo_miss_px'.split(','));w.writerows(checks)
assert len(Path('wreckage-preview.html').read_text())<512000
