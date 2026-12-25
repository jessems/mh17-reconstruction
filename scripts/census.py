"""Landmarks and independent image contrast measurements. Run from the project root."""
import json, csv, hashlib, zipfile, sys
import os
from pathlib import Path
import numpy as np
import cv2 as cv
from scipy.optimize import least_squares
cv.setNumThreads(1)
read=lambda p:json.loads(Path(p+'.json').read_text())
out=Path('evidence/census')
out.mkdir(exist_ok=True)
def save(name,fields,rows):
 with open(out/(name+'.csv'),'w') as f:
  w=csv.writer(f,lineterminator='\n')
  w.writerow(fields.split())
  w.writerows(rows)
cams=read('evidence/aircraft/cameras')['panel']
def ray(v,p):
 cam=cams[v]; m=np.array(cam['M']); a=(np.array(p)-[1024,576])/cam['focal']
 u=a.copy()
 for j in range(10):u=a/(1+cam['k']*(u*u).sum(axis=-1,keepdims=True))
 return -m[:,:3].T@m[:,3],np.concatenate([u,np.ones(u.shape[:-1]+(1,))],axis=-1)@m[:,:3]
def project(v,X):
 cam=cams[v]; m=np.array(cam['M'])
 a=X@m[:,:3].T+m[:,3]
 assert (a[...,2]>0).all()
 u=a[...,:2]/a[...,2:]
 return [1024,576]+cam['focal']*u*(1+cam['k']*(u*u).sum(axis=-1,keepdims=True))
def fit(pts):
 A=np.zeros((3,3)); b=np.zeros(3)
 for v,p in pts.items():
  o,d=ray(v,p); h=np.eye(3)-np.outer(d,d)/(d@d)
  A+=h;b+=h@o
 return least_squares(lambda x:np.ravel([project(v,x)-p for v,p in pts.items()]),np.linalg.solve(A,b)).x
def panel():
 rows=[]
 reg=read('src/repeat')['areas']; base=read('src/cockpit-damage'); extra=read('src/extra-rims')
 for i,id in enumerate(['P10','Below P10','P11','H1','H2','V1','V2','R1','R2']):
  pts={}
  for v in ['J012','J007','J015']:
   if i<3:p=np.array(base['outlines'][v][['top','below','narrow'][i]])+base['views'][v][:2]
   else:p=np.array(extra[id][v])+reg[extra[id]['region']]['boxes'][v][:2]
   m=cv.moments(p.astype(np.float32))
   pts[v]=((np.array([m['m10'],m['m01']])/m['m00']+.5)/2.25).round(3).tolist()
  rows.append(dict(id=id,kind='O',area='model',pts=pts,note='Three manual outlines in the original test. The long axis of a rim has no arrow.'))
 for line in Path('src/census-panel.txt').read_text().splitlines():
  if not line or line[0]=='#':continue
  s,note=line.split(' | ');id,kind,area,*coords=s.split()
  assert len(coords)==7,id
  pts={v:list(map(int,c.split(','))) for v,c in zip('J012 J007 J015 J014 J008 J010 J009'.split(),coords) if c!='-'}
  rows.append(dict(id=id,kind=kind,area=area,pts=pts,note=note))
 for r in rows:
  pts=r['pts'];r['group']='Panel'
  if len(pts)<2:continue
  x=fit(pts)
  err={v:round(float(np.linalg.norm(project(v,x)-p)),2) for v,p in pts.items()}
  leave={v:round(float(np.linalg.norm(project(v,fit({k:p for k,p in pts.items() if k!=v}))-pts[v])),2) for v in pts} if len(pts)>2 else {}
  r.update(x=x.round(7).tolist(),err=err,leave=leave,max=max(err.values()),hold=max(leave.values(),default=None))
 return rows
if __name__=='__main__' and 'check' in sys.argv:
 for r in panel():
  if r.get('max',0)>5:print(r['id'],r['err'],r['leave'])
 sys.exit()

def other():
 notes={
 'O':'A distinct rim or opening is visible. Its cause and depth remain unknown.',
 'D':'A recess, streak or contrast change is visible. A through-opening is uncertain.',
 'T':'An irregular edge, fold or split complicates the apparent opening. Lobes can be connected.',
 'F':'Regular shape, spacing or nearby hardware makes a pre-existing aperture plausible.'}
 specific={'025a':'The rounded lobe fits a missing position in the fastener row in both views. The tear extends across a bend.',
 '025c':'Lower extension of the same joint tear as N025a. The bend puts it on another surface.',
 '069a':'The rounded part lies near an extrapolated fastener position. The row fit is sensitive to which heads are included.',
 '046a':'A crack connects this side to N046b. The background changes across views.',
 '046b':'The pointed right lobe shares a crack with the left lobe. Counting these as separate events is unwarranted.',
 '057a':'The opening shows a narrow strip across it. The two hand-held views have different backgrounds.',
 '068a':'Broad jagged edge above a separate round aperture. An adjoining face and a deep shadow obscure the back.',
 '053a':'The white patch, hardware and strip recur with reversed orientation. The bright centre alone gives no depth.',
 '003b':'The split opens into petal-like flaps in N099. The adjacent circular opening provides a comparison.',
 '027b':'A thin connection between adjacent lobes is visible in both views. A count depends on grouping.',
 '060a':'Bright central material within a dark oval. The surrounding paint loss is larger than the bright feature.'}
 rows=[]
 for line in Path('src/census-other.txt').read_text().splitlines():
  if not line or line.startswith('#'):continue
  key,*marks=line.split()
  for i,mark in enumerate(marks):
   k=mark[0];xy,*more=mark[1:].split('+')
   id=key+chr(97+i)
   obs={'N'+key:list(map(int,xy.split(',')))}
   for z in more:
    j,x,y=z.split(',');obs['N'+j]=[int(x),int(y)]
   rows.append(dict(id='N'+id,kind=k,area='-',pts=obs,group='November',note=specific.get(id,notes[k])))
 for j in csv.DictReader(open('evidence/abc04/damage-picks.csv')):
  if j['role']!='target':continue
  rows.append(dict(id='Front-'+j['id'],kind='D',area='-',group='Front',pts={v:[float(j[v+'_x']),float(j[v+'_y'])] for v in ['H12','ABC04']},note={'upper':'Two camera tests miss on opposite sides. The identity remains tentative.','middle':'The larger dark patch repeats beside a fitting. No view through it is established.','small':'Four pixels at grey below 120 in ABC04. Too small to resolve a rim.'}[j['id']]))
 roof=read('src/cockpit-state')['roof']
 for k,t in zip('round open scuff pit tear branch flap spot recess'.split(),'FODDTTTDD'):
  r=roof[k]
  rows.append(dict(id='Roof-'+k,kind=t,group='Roof',area='-',pts={'X16-roof':[round(r['X16'][0]-1100,2),round(r['X16'][1]-300,2)],'D295':r['D295'],'L08':r['L08'],'D590':r['D590']},note=notes[t]+' These are earlier roof landmarks in different assemblies.'))
 return rows

def contrast(a,p):
 # Detect a bright or dark component near the pick. Reject boundary contacts.
 g=cv.cvtColor(a,cv.COLOR_BGR2GRAY); y,x=np.indices(g.shape)
 rr=np.hypot(x-p[0],y-p[1]);bg=float(np.median(g[(rr>=.34*len(a))&(rr<=.47*len(a))]))
 grey=cv.GaussianBlur(g,(5,5),1)
 bias=grey.astype(float)-bg
 i=np.argmax(np.abs(bias)*(rr<=.085*len(a)))
 peak=bias.flat[i]
 result={'contrast':round(peak),'bg':round(bg),'status':'weak contrast'}
 if abs(peak)<32:return result
 angles=[];areas=[];ratios=[]
 for fraction in [.35,.5,.65]:
  _,labels,s,_=cv.connectedComponentsWithStats(np.uint8(bias/peak>=fraction))
  ix=labels.flat[i];left,top,w,h,size=s[ix]
  if min(left,top,len(a)-left-w,len(a)-top-h)<=0 or size<20:
   result['status']='clipped or small';return result
  v=(labels==ix)
  val,e=np.linalg.eigh(np.cov(x[v],y[v]))
  ratios.append(float(np.sqrt(val[1]/max(val[0],1e-6))))
  angles.append(float(np.degrees(np.arctan2(*e[::-1,1]))%180))
  areas.append(int(size))
 spread=max(abs((a-b+90)%180-90) for a in angles for b in angles)
 ok=min(ratios)>=1.5 and max(areas)<=2*min(areas) and spread<=10
 result.update(status='repeatable contrast axis' if ok else 'shape sensitive',angle=round(angles[1],1),ratio=round(ratios[1],2),spread=round(spread,1),areas=areas)
 return result
def run():
 rows=panel()+other()
 assert len(set(r['id'] for r in rows))==len(rows)
 files={}
 for r in rows:
  r['measure']={}
  for v in r['pts']:files.setdefault(v,[]).append(r)
 root=Path(os.environ.get('MH17_RESEARCH', 'research')) / 'flickr'
 photos={('N' if j['album'].startswith('2014-11') else 'J')+j['position'].zfill(3):j for j in csv.DictReader(open(root/'photos.csv')) if '07-20' not in j['album']}
 meta={j['id']:j for j in csv.DictReader(open('evidence/cockpit-state/sources.csv'))}
 for j in csv.DictReader(open('evidence/aircraft/images.csv')):
  meta[j['id']]=dict(path='evidence/aircraft/'+j['working_image'],sha256=j['working_sha256'],credit=j['credit'],url=j['link'])
 sources={};observations=[];tiles=[]
 for v,rr in files.items():
  if v in photos:
   j=photos[v]
   with zipfile.ZipFile(next((root/'reserve').glob(j['album']+'*.zip'))) as z: raw=z.read(j['member'])
   name=j['member'];sha=j['original_sha256'];url='https://www.flickr.com/photos/jeroenakkermans/'+j['flickr_id']+'/';credit='Jeroen Akkermans'
  else:
   j=meta[v];name=j['path'];sha=j['sha256'];url=j['url'];credit=j['credit'];raw=Path(name).read_bytes()
  assert hashlib.sha256(raw).hexdigest()==sha
  im=cv.imdecode(np.frombuffer(raw,np.uint8),cv.IMREAD_COLOR)
  rot=im.shape[0]>im.shape[1] and v.startswith('N')
  if rot:im=cv.rotate(im,cv.ROTATE_90_CLOCKWISE)
  h,w=im.shape[:2]
  width=512 if v.startswith('N') else 2048 if v.startswith('J') else w
  scale=w/width
  sources[v]=dict(file=name,sha256=sha,credit=credit,url=url,width=w,height=h,grid=width,clockwise=bool(rot))
  thumb=cv.resize(im,None,fx=min(1,1280/w if v.startswith('J') else 720/w),fy=min(1,1280/w if v.startswith('J') else 720/w),interpolation=cv.INTER_AREA)
  cv.imwrite(str(out/(v+'.webp')),thumb,[cv.IMWRITE_WEBP_QUALITY,82])
  for r in rr:
   p=np.array(r['pts'][v])*scale
   assert (p>=0).all() and (p<[w,h]).all(),(r['id'],v,p)
   side=288 if v.startswith('J') else 540 if v.startswith('N') else 132
   origin=np.clip(np.rint(p-side/2).astype(int),0,[w-side,h-side]);x,y=map(int,origin)
   crop=im[y:y+side,x:x+side]
   stats=contrast(crop,p-origin)
   stats.update(box=[x,y,side],tile=len(tiles))
   tiles.append(cv.resize(crop,(184,184),interpolation=cv.INTER_AREA))
   r['measure'][v]=stats
   observations.append([r['id'],v,*r['pts'][v],*np.round(p,2),x,y,side,r.get('err',{}).get(v,''),r.get('leave',{}).get(v,''),*[stats.get(k,'') for k in ['bg','contrast','status','angle','ratio','spread','areas']]])
  del im
 for i in range(0,len(tiles),100):
  section=tiles[i:i+100]
  section.extend([np.zeros_like(tiles[0])]*(-len(section)%10))
  cv.imwrite(str(out/('tile%d.webp'%(i//100))),np.vstack([np.hstack(section[k:k+10]) for k in range(0,len(section),10)]),[cv.IMWRITE_WEBP_QUALITY,89])
 save('observations','id view grid_x grid_y oriented_x oriented_y crop_left crop_top crop_size fit_px withheld_px ring_median contrast test angle_deg ratio spread_deg areas_px',observations)
 save('sources','id file sha256 credit url width height grid_width extra_clockwise',[[k,*v.values()] for k,v in sources.items()])
 save('sites','id group appearance earlier_area views max_error_px max_omitted_px x y z note',[[r['id'],r['group'],r['kind'],r['area'],' '.join(r['pts']),r.get('max',''),r.get('hold',''),*r.get('x',['','','']),r['note']] for r in rows])
 (out/'data.json').write_text(json.dumps(dict(rows=rows,sources=sources),indent=1)+'\n')
 print(len(rows),len(sources),len(observations))
if __name__=='__main__':run()
