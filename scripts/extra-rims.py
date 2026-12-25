"""Check each July rim on a plane fitted to surrounding marks. No fitted trajectories."""
import csv, json, hashlib
from pathlib import Path
import numpy as np
import cv2 as cv
import behind as cam

read = lambda name: json.loads(Path(name + '.json').read_text())
rims = read('src/extra-rims')
areas = read('src/repeat')['areas']
geometry = read('evidence/repeat/geometry')
files = {(r['area'], r['view']): r for r in csv.DictReader(open('evidence/repeat/sources.csv'))}
output = Path('evidence/extra-rims')
output.mkdir(exist_ok=True)
views = ['J007','J012','J015']

def centroid(poly):
    m = cv.moments(poly.astype(np.float32))
    return np.array([m['m10'],m['m01']])/m['m00']

def overlap(a,b):
    lo=np.floor(np.minimum(a.min(0),b.min(0)))-1
    hi=np.ceil(np.maximum(a.max(0),b.max(0)))+2
    def mask(poly):
        buf=np.zeros(tuple(((hi-lo)*8).astype(int)[::-1]),np.uint8)
        return cv.fillPoly(buf,[np.rint((poly-lo)*8).astype(np.int32)],1)
    u,v=mask(a),mask(b)
    return int((u&v).sum())/int((u|v).sum())

def project(view,x):
    return cam.project(cam.views[view],x,cam.focal)*cam.scale-.5-offsets[view]

def back(view,poly):
    m=cam.views[view]
    u=cam.rays((poly+offsets[view]+.5)/cam.scale,cam.focal)
    ray=np.c_[u,np.ones(len(poly))]@m[:,:3]
    eye=-m[:,:3].T@m[:,3]
    xyz=eye+ray*((center-eye)@normal/(ray@normal))[:,None]
    assert np.max(np.abs(project(view,xyz)-poly))<.001
    return xyz

model={}
rows=[]
for key,rec in rims.items():
    if key=='description': continue
    region=rec['region']
    g=geometry[region]
    center=np.array(g['center'])
    normal=np.array(g['basis'])[:,2]
    offsets={v:np.array(areas[region]['boxes'][v][:2]) for v in views}
    photos={}
    for view in views:
        file=files[region,view]
        assert hashlib.sha256(Path(file['path']).read_bytes()).hexdigest()==file['sha256']
        assert np.array_equal(offsets[view],[int(file['x0']),int(file['y0'])])
        poly=np.array(rec[view],float)
        assert cv.contourArea(poly.astype(np.float32))>300
        lo=poly.min(0).astype(int)-15
        hi=poly.max(0).astype(int)+16
        assert (lo>=0).all() and (hi<=np.array(areas[region]['boxes'][view][2:])-offsets[view]).all()
        photos[view]=dict(path=file['path'],crop=[*lo,*(hi-lo)],ring=poly-lo)
    xyz=back('J007',np.array(rec['J007']))
    for view in views[1:]:
        q=project(view,xyz)
        ref=np.array(rec[view],float)
        err=np.linalg.norm(centroid(q)-centroid(ref))
        iou=overlap(q,ref)
        photos[view].update(predicted=q-photos[view]['crop'][:2],iou=iou,error=err)
        rows.append([key,view,round(err,2),round(100*iou,1)])
    local=(xyz-center)@np.array(g['basis'])[:,:2]
    c=center+np.array(g['basis'])[:,:2]@centroid(local)
    model[key]=dict(region=region,photos=photos,xyz=xyz,center=c,refs=g['refs'])
with (output/'checks.csv').open('w') as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow(['id','view','centroid_miss_native_px','intersection_over_union_percent'])
    writer.writerows(rows)
(output/'model.json').write_text(json.dumps(model,default=lambda v:v.tolist(),indent=1)+'\n')
