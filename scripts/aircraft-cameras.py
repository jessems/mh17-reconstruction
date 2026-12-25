"""Optional new solve for the hangar camera set. Leave the archived run intact."""
from PIL import Image
import pymupdf
from pathlib import Path
import os,sys,shutil
import pycolmap as c
c.logging.minloglevel=2
def run(b,imgs):
 b=Path(b); v=b/'photos';v.mkdir(exist_ok=True,parents=True);db=b/'features.db';out=b/'rec';out.mkdir(exist_ok=True)
 if not db.exists():
  for p in imgs:shutil.copyfile(p,v/p.name)
  im=c.ImageReaderOptions();im.camera_model="SIMPLE_PINHOLE";im.default_focal_length_factor=1.35
  ext=c.FeatureExtractionOptions();ext.num_threads=1;ext.sift.first_octave=-1;ext.sift.max_num_features=6200
  c.extract_features(db,v,camera_mode=c.CameraMode.PER_IMAGE,reader_options=im,extraction_options=ext,device=c.Device.cpu)
  m=c.FeatureMatchingOptions();m.num_threads=1;m.sift.max_ratio=.85;m.guided_matching=False;m.max_num_matches=4800
  c.match_exhaustive(db,matching_options=m,device=c.Device.cpu)
 op=c.IncrementalPipelineOptions();op.num_threads=1;op.random_seed=12;op.min_model_size=3;op.mapper.init_min_num_inliers=32;op.mapper.init_min_tri_angle=3;op.mapper.abs_pose_min_num_inliers=16;op.mapper.abs_pose_max_error=5;op.mapper.filter_max_reproj_error=2.5;op.triangulation.ignore_two_view_tracks=False
 models=c.incremental_mapping(db,v,out,options=op)
 for j,r in models.items():
  print(b,j,r.num_points3D(),r.compute_mean_reprojection_error(),[(i.name,round(i.camera.focal_length,1)) for i in r.images.values()],flush=True)

if __name__=='__main__':
 w=Path(sys.argv[1])
 work=Path(sys.argv[2])
 work.mkdir(parents=True,exist_ok=False)
 front=work/'front'
 front.mkdir()
 for key in '0_7 1_2 1_6 1_8 1_10 2_8'.split():
  img=w/'outside'/('i'+key+'.jpg')
  dst=front/('H'+key.replace('_','')+'.jpg')
  if key!='1_6':
   shutil.copyfile(img,dst)
  else:
   im=Image.open(img)
   im.thumbnail((1800,1600),Image.Resampling.LANCZOS)
   im.save(dst,quality=96)
 with pymupdf.open(w/'dsb.pdf') as doc:
  for ref in [590,616,609,309,621]:
   (front/f'D{ref}.jpg').write_bytes(doc.extract_image(ref)['image'])
 run(work/'nose',sorted(front.glob('*.jpg')))
