"""Snapshot the specified camera solution, tie observations and working JPEGs."""
import numpy as np,pycolmap as c, json,os,hashlib,csv,shutil
from pathlib import Path
import sys
F=Path(sys.argv[1])/'flickr'
D=F/'ground'
W=F.parent
R=Path.cwd()
A=R/'evidence/aircraft'
A.mkdir(exist_ok=True)
shutil.copyfile(W/'outside/i0_3.jpg',A/'H03.jpg')
data={}
url=json.loads((W/'outside/murl').read_text())
inv={int(r['position']):r for r in csv.DictReader((F/'photos.csv').open()) if r['album']=='2014-07-23-site'}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for section,folder,idx in [('nose',Path(sys.argv[2])/'nose',int(sys.argv[3])),('panel',D/'post2048',0),('yard',D/'yard2048',0)]:
 r=c.Reconstruction(folder/'rec'/str(idx))
 frames={}
 for i,im in r.images.items():
  id=im.name[:-4];p=folder/'photos'/im.name
  if id.startswith('J'):
   row=inv[int(id[1:])];orig=row['original_sha256'];file=row['member']
   src='https://www.flickr.com/photos/jeroenakkermans/'+row['flickr_id']+'/'
   locator='Akkermans · '+file.split('_')[0].replace('-',' ').title()
  if id.startswith('H'):
   file='i'+id[1]+'_'+id[2:]+'.jpg';src=url[file];orig=digest(W/'outside'/file)
   locator={'H07':'The Independent','H16':'Peter Dejong · AP','H12':'AD','H18':'AD','H28':'Life','H110':'AD'}[id]
  if id.startswith('D'):
   file='dsb.pdf';orig=digest(W/file);page={'D590':120,'D616':124,'D609':123}[id]
   src='https://www.onderzoeksraad.nl/wp-content/uploads/2023/11/debcd724fe7breport_mh17_crash.pdf#page='+str(page)
   locator='DSB photo · PDF p. '+str(page)
  shutil.copyfile(p,A/im.name)
  frames[id]=dict(size=[im.camera.width,im.camera.height],focal=im.camera.params[0],k=im.camera.params[3] if len(im.camera.params)>3 else 0,M=im.cam_from_world().matrix().tolist(),image=im.name,sha256=digest(p),source=file,sourceHash=orig,url=src,credit=locator)
 tracks=[]
 for key,t in sorted(r.points3D.items()):
  obs=[]
  for el in t.track.elements:
   im=r.images[el.image_id];u=im.points2D[el.point2D_idx].xy
   obs.append([im.name[:-4],*u])
  tracks.append([key,*t.xyz,obs])
 (A/(section+'-ties.json')).write_text(json.dumps(tracks,separators=(',',':'))+'\n')
 data[section]=frames
(A/'cameras.json').write_text(json.dumps(data,indent=2)+'\n')
