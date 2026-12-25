"""Photograph audit and independent local reconstructions. No map or aircraft constraints."""
from collections import Counter,defaultdict
import csv
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import sys
from zipfile import ZipFile

import numpy as np
from PIL import Image
import pycolmap as C

out=Path('evidence/sites')
out.mkdir(parents=True,exist_ok=True)
F=Path(sys.argv[1] if len(sys.argv)>1 else Path(os.environ.get('MH17_RESEARCH', 'research')) / 'flickr')
work=F/'ground'
# Visual groups chosen on the 1024-pixel contact sheets, restricted to the same zoom.
groups={'post':[12,7,15,9,8,6,10,13,60,14,59],
        'yard':[1,49,48,47,46,45,44,3,43,42,41,40,5,35,32]}
views={'post':['J014','J013','J010','J012'],'yard':['J046','J001','J045']}


def audit():
    counts=Counter()
    with open(out/'locations.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('id flickr_id date_local gps_date gps_time_utc lat lon height_tag_m focal_equiv_mm'.split())
        for ar in csv.DictReader((F/'archives.csv').open()):
            key={'2014-07-20-site':'A','2014-07-23-site':'J','2014-11-cockpit':'N'}[ar['album']]
            with ZipFile(F/ar['reserve_path']) as z:
                for t in csv.DictReader((F/'photos.csv').open()):
                    if t['album']!=ar['album']:continue
                    name=key+t['position'].zfill(3)
                    with z.open(t['member']) as fp:
                        exif=Image.open(fp).getexif()
                        gps=exif.get_ifd(34853)
                        zoom=exif.get_ifd(34665).get(41989)
                        values=['']*5
                        if 2 in gps and 4 in gps:
                            assert gps[1]=='N' and gps[3]=='E'
                            lat,lon=[sum(float(v)/60**j for j,v in enumerate(gps[tag])) for tag in (2,4)]
                            values=[gps[29],':'.join('%02d'%int(x) for x in gps[7]),lat,lon,float(gps[6])]
                        counts[key,values[2],values[3]]+=1
                        w.writerow([name,t['flickr_id'],t['exif_local_time'],*values,zoom])
    assert sum(counts.values())==311
    print(counts)


def reconstruct(k):
    # Cache the COLMAP input and tracks on the secondary volume.
    folder=work/(k+'2048')
    frames=folder/'photos'
    frames.mkdir(exist_ok=True,parents=True)
    db=folder/'scene.db'
    results=folder/'rec'
    results.mkdir(exist_ok=True)
    with ZipFile(next((F/'reserve').glob('2014-07-23*.zip'))) as z:
        for r in csv.DictReader((F/'photos.csv').open()):
            if r['album']!='2014-07-23-site' or int(r['position']) not in groups[k]:continue
            blob=z.read(r['member'])
            assert sha256(blob).hexdigest()==r['original_sha256']
            src=Image.open(io.BytesIO(blob))
            assert src.size==(4608,2592) and src.getexif().get_ifd(34665)[41989]==23 and r['orientation']=='1'
            name='J'+r['position'].zfill(3)
            src.resize((2048,1152),Image.Resampling.LANCZOS).save(frames/(name+'.jpg'),quality=97,subsampling=0)
            if name in views[k]:
                for width,q in [(1024,90),(336,67)]:
                    src.resize((width,width*9//16),Image.Resampling.LANCZOS).save(out/f'{name}-{width}.webp',quality=q)
    if not (results/'0/points3D.bin').is_file():
        if db.exists():raise RuntimeError('Use a new ground directory or finish the interrupted database')
        im=C.ImageReaderOptions()
        im.camera_params=f'{2048*23/36},1024.0,576.0,0'
        ext=C.FeatureExtractionOptions()
        ext.num_threads=1
        ext.sift.first_octave=0
        ext.sift.max_num_features=6500
        C.extract_features(db,frames,camera_mode=C.CameraMode.SINGLE,reader_options=im,extraction_options=ext,device=C.Device.cpu)
        m=C.FeatureMatchingOptions()
        m.num_threads=1
        m.sift.max_ratio=.82
        C.match_exhaustive(db,matching_options=m,device=C.Device.cpu)
        op=C.IncrementalPipelineOptions()
        op.num_threads=2
        op.random_seed=12
        op.min_model_size=3
        op.mapper.init_min_num_inliers=38
        op.mapper.init_min_tri_angle=4
        op.mapper.abs_pose_min_num_inliers=20
        op.mapper.abs_pose_max_error=5
        op.mapper.filter_max_reproj_error=2.5
        op.triangulation.ignore_two_view_tracks=False
        C.incremental_mapping(db,frames,results,options=op)
    r=C.Reconstruction(results/'0')
    cam=list(r.cameras.values())[0]
    assert len(r.cameras)==1
    frameset={im.name[:4]:np.round(im.cam_from_world().matrix(),10).tolist() for im in r.images.values()}
    assert set(views[k]).issubset(frameset)
    return dict(camera=cam.params.tolist(),frames=frameset,views=views[k],
                inputs=sorted('J%03d'%i for i in groups[k])),r


def export():
    meta={}
    with open(out/'observations.csv','w',newline='') as f,open(out/'points.csv','w',newline='') as p:
        w=csv.writer(f,lineterminator='\n')
        q=csv.writer(p,lineterminator='\n')
        w.writerow('scene point photo x y'.split())
        q.writerow('scene point x y z red green blue views angle_deg worst_px'.split())
        for k in groups:
            meta[k],r=reconstruct(k)
            seen=Counter()
            for j,t in sorted(r.points3D.items()):
                photos=set()
                rays=[]
                checks=[]
                for el in t.track.elements:
                    im=r.images[el.image_id]
                    photos.add(im.name)
                    xy=im.points2D[el.point2D_idx].xy
                    checks.append(np.linalg.norm(im.project_point(t.xyz)-xy))
                    a=im.projection_center()-t.xyz
                    rays.append(a/np.linalg.norm(a))
                    w.writerow([k,j,im.name[:4],*xy.round(6)])
                theta=np.degrees(np.arccos(np.clip(np.abs(np.array(rays)@np.array(rays).T).min(),0,1)))
                q.writerow([k,j,*t.xyz.round(9),*t.color,len(photos),round(theta,5),round(max(checks),6)])
                seen['total']+=1
                if theta>=3 and max(checks)<=2:
                    seen['kept']+=1
                    if len(photos)>=3:seen['three']+=1
            meta[k]['counts']=dict(seen)
            print(k,seen,caminfo(r))
    (out/'cameras.json').write_text(json.dumps(meta,indent=2)+'\n')


def caminfo(r):
    return len(r.images),r.compute_mean_reprojection_error()


if __name__=='__main__':
    audit()
    export()
