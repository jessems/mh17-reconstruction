"""Blind repeat tracing of the 17 scored openings. Run from the project root.

tiles   cut anonymous tiles from the original photographs, plus synthetic openings of known outline
sheets  draw one reader's outlines on their own tiles (never the earlier outlines)
collect convert every reader's outlines to original pixels, with checks, into evidence/retrace
"""
import sys,json,io,zipfile,hashlib,csv
from pathlib import Path
import numpy as np,cv2 as cv
from shapely.geometry import Polygon,Point
sys.path.insert(0,'scripts')
from prediction import ids,views,polygons
from census import project,ray
from tracing_grid import SIDE, PAD, frame
SEED=20261222
out=Path('evidence/retrace')
native=lambda v,rays:project(v,rays)*2.25-.5
def earlier():
 """The earlier outlines in original pixels, recovered from their viewing rays."""
 return {(k,v):native(v,o+d*4) for k,ps in zip(ids,polygons()) for v,(o,d) in zip(views,ps)}
def originals(archive):
 src={r['view']:r for r in csv.DictReader(open('evidence/repeat/sources.csv'))}
 with zipfile.ZipFile(archive) as z:
  for v in views:
   raw=z.read(src[v]['source']);assert hashlib.sha256(raw).hexdigest()==src[v]['source_sha256']
   im=cv.imdecode(np.frombuffer(raw,np.uint8),cv.IMREAD_COLOR);assert im.shape==(2592,4608,3)
   yield v,im
def inner(poly,rng):
 """A random point well inside, so the cross names the opening but not its middle."""
 p=Polygon(poly).buffer(0);core=p
 for f in (.5,.35,.2,.1):
  r=np.sqrt(p.area/np.pi)*f
  if not p.buffer(-r).is_empty:core=p.buffer(-r);break
 a,b,c,d=core.bounds
 for _ in range(9999):
  q=rng.uniform([a,b],[c,d])
  if core.contains(Point(q)):return q
 return np.array(core.representative_point().coords[0])
def cut(im,poly,rng):
 lo,hi=poly.min(0),poly.max(0);span=(hi-lo).max()
 side=max(70,span*rng.uniform(1.75,2.6));slack=(side-span)/2*.55
 origin=np.rint((lo+hi)/2+rng.uniform(-slack,slack,2)-side/2)
 s=SIDE/side
 A=np.array([[s,0,(-origin[0]+.5)*s-.5],[0,s,(-origin[1]+.5)*s-.5]])
 return cv.warpAffine(im,A,(SIDE,SIDE),flags=cv.INTER_CUBIC,borderMode=cv.BORDER_REPLICATE),origin,s
def blob(rng,span):
 t=np.arange(72)*2*np.pi/72;asp=rng.uniform(1.1,3)
 r=1+sum(rng.normal(0,.13/k)*np.cos(k*t+rng.uniform(0,6.3)) for k in range(2,6))
 p=np.stack([np.cos(t)*asp,np.sin(t)],1)*r[:,None];a=rng.uniform(0,np.pi)
 p=p@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]]);assert Polygon(p).is_valid
 return p*span/np.ptp(p,axis=0).max()
def synthetic(im,v,old,rng):
 """A dark opening with a known outline on an unmarked piece of the same sheet."""
 mine=[p for (k,w),p in old.items() if w==v];hull=Polygon(cv.convexHull(np.float32(np.vstack(mine)))[:,0])
 grey=cv.cvtColor(im,cv.COLOR_BGR2GRAY);best=None
 for _ in range(6000):
  span=rng.uniform(45,130);a,b,c,d=hull.bounds;q=rng.uniform([a,b],[c,d])
  if not hull.contains(Point(q)):continue
  h=int(span*.8);w=grey[int(q[1])-h:int(q[1])+h,int(q[0])-h:int(q[0])+h]
  if min(w.shape)<h:continue
  cost=np.percentile(w,99)-np.percentile(w,1)
  if best is None or cost<best[0]:best=(cost,q,span)
 _,q,span=best;p=blob(rng,span)+q
 big=np.zeros((*grey.shape,),np.float32);S=8
 cv.fillPoly(big,[np.rint((p)*2**S).astype(np.int32)],1,cv.LINE_AA,S)
 m=cv.GaussianBlur(big,(0,0),1.1)[...,None]
 noise=cv.GaussianBlur(rng.normal(0,1,im.shape).astype(np.float32),(0,0),3);noise*=9/noise.std()
 lip=cv.GaussianBlur(big,(0,0),2.2);sh=np.roll(lip,(2,2),(0,1))-lip
 im2=im+sh[...,None]*70*rng.uniform(.3,1)
 return np.clip(im2*(1-m)+(38+noise)*m,0,255).astype(np.uint8),p
def tiles(archive,work):
 rng=np.random.default_rng(SEED);old=earlier();items=[]
 (work/'tiles').mkdir(parents=True,exist_ok=True)
 for v,im in originals(archive):
  for k in ids:items.append((k,v,old[k,v],*cut(im,old[k,v],rng)))
  for j in range(3):
   im2,p=synthetic(im,v,old,rng);items.append((f'S{j+1}',v,p,*cut(im2,p,rng)))
 key={}
 for n,i in enumerate(rng.permutation(len(items)),1):
  k,v,p,tile,origin,s=items[i];c=inner(p,rng)
  cv.imwrite(str(work/'tiles'/f't{n:02}.png'),frame(tile,(c-origin+.5)*s-.5))
  key[f't{n:02}']=dict(site=k,view=v,origin=origin.tolist(),scale=s,truth=p.round(2).tolist() if k[0]=='S' else None)
 (work/'key.json').write_text(json.dumps(key))
 print(len(key),'tiles')
def sheets(work,reader):
 """Overlays of the reader's own outlines, six to a sheet, for one self-check."""
 t=json.loads((work/'readings'/f'{reader}.json').read_text());names=sorted(t)
 folder=work/'overlays'/reader;folder.mkdir(parents=True,exist_ok=True)
 for i in range(0,len(names),6):
  cells=[]
  for n in names[i:i+6]:
   f=cv.imread(str(work/'tiles'/(n+'.png')))
   cv.polylines(f,[np.rint(np.array(t[n]['outline'],float)+PAD).astype(np.int32)],True,(0,230,255),2,cv.LINE_AA)
   cv.putText(f,n,(PAD+8,PAD+34),0,1.1,(0,0,255),3);cells.append(cv.resize(f,(560,560),interpolation=cv.INTER_AREA))
  while len(cells)<6:cells.append(np.full((560,560,3),255,np.uint8))
  cv.imwrite(str(folder/f'sheet{i//6+1:02}.png'),np.vstack([np.hstack(cells[:3]),np.hstack(cells[3:])]))
def collect(work):
 out.mkdir(exist_ok=True);key=json.loads((work/'key.json').read_text());result={}
 for file in sorted((work/'readings').glob('*.json')):
  t=json.loads(file.read_text());assert set(t)==set(key),(file,set(key)^set(t))
  for n,r in t.items():
   p=np.array(r['outline'],float);assert len(p)>=6 and Polygon(p).is_valid,(file.name,n)
   assert p.min()>=-2 and p.max()<=SIDE+2,(file.name,n)
   q=(p+.5)/key[n]['scale']-.5+key[n]['origin']
   result.setdefault(file.stem,{}).setdefault(key[n]['site'],{})[key[n]['view']]=dict(outline=q.round(2).tolist(),sure=r.get('sure'),note=r.get('note',''))
 (out/'readings.json').write_text(json.dumps(dict(readers=result,truth={k['site']+'-'+k['view']:k['truth'] for k in key.values() if k['truth']}),separators=(',',':'))+'\n')
 print({k:len(v) for k,v in result.items()})
if __name__=='__main__':
 cmd=sys.argv[1]
 if cmd=='tiles':tiles(Path(sys.argv[2]),Path(sys.argv[3]))
 if cmd=='sheets':sheets(Path(sys.argv[2]),sys.argv[3])
 if cmd=='collect':collect(Path(sys.argv[2]))
