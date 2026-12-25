"""Check saved site geometry without fitting any new cameras or using COLMAP."""
from collections import defaultdict, Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys
import numpy as np
from PIL import Image

root=Path('evidence/sites')
cache=Path(sys.argv[1]) if len(sys.argv)>1 else None
def data(name):
    return list(csv.DictReader((root/(name+'.csv')).open()))

def nums(name):
    return np.loadtxt(root/(name+'.csv'),delimiter=',',skiprows=1)

tags=data('locations')
assert len(tags)==len({r['flickr_id'] for r in tags})==311
geo=json.loads((root/'ground.json').read_text())
gps=Counter((float(r['lat']),float(r['lon'])) for r in tags if r['lat'])
assert all(r['id'].startswith('N') for r in tags if r['lat'])
assert [k for p,k in gps.most_common()]==[70,24,3]
assert sum(r['id'][0]!='N' for r in tags)==212
assert len({(r['gps_date'],r['gps_time_utc']) for r in tags if r['lat']})==4
cams=json.loads((root/'cameras.json').read_text())
observed=defaultdict(list)
for r in data('observations'):
    d=observed[r['scene'],r['point']]
    d.append((r['photo'],np.array([float(r['x']),float(r['y'])])))
for name,model in cams.items():
    f,cx,cy,k=model['camera']
    frames={i:np.array(M) for i,M in model['frames'].items()}
    assert len(frames)=={'post':9,'yard':3}[name]
    ok=Counter()
    repeats=0
    for p in data('points'):
        if p['scene']!=name:continue
        xyz=np.array([float(p[c]) for c in 'xyz'])
        track=observed.pop((name,p['point']))
        views=len({im for im,uv in track})
        repeats+=views<len(track)
        assert views==int(p['views'])
        rays=[]
        err=[]
        for im,uv in track:
            R=frames[im][:,:3]
            t=frames[im][:,3]
            ray=R@xyz+t
            assert ray[2]>0
            r=ray[:2]/ray[2]
            predicted=[cx,cy]+f*r*(1+k*(r@r))
            err.append(np.linalg.norm(uv-predicted))
            rays.append(R.T@ray/np.linalg.norm(ray))
        dots=np.array(rays)@np.array(rays).T
        theta=np.degrees(np.arccos(abs(dots).min()))
        assert abs(max(err)-float(p['worst_px']))<.0001
        assert abs(theta-float(p['angle_deg']))<.0001
        ok['total']+=1
        if theta>=3 and max(err)<=2:
            ok['kept']+=1
            ok['three']+=views>=3
    assert repeats=={'post':5,'yard':0}[name]
    assert ok==model['counts']
    print(name,dict(ok))
assert not observed
for label,key,retained in [('oct12','pre',20),('wv1','twin',90),('jul21','later',127)]:
    xy=nums(label+'-matches')
    hit=xy[:,4]==1
    assert sum(hit)==retained
    pred=np.c_[xy[:,:2],np.ones(len(xy))]@np.array(geo[key]).T
    assert np.allclose(np.linalg.norm(pred-xy[:,2:4],axis=1),xy[:,5])
    print(label,len(xy),retained,'median pixels',np.median(xy[hit,5]),'west half',sum(xy[hit,0]<300))
# Repeat the planar fit using complex numbers. Coordinates are image pixel centres.
ctrl=data('controls')
checks=data('checks')
src=np.array([complex(float(r['x_qb']),float(r['y_qb'])) for r in ctrl])
dst=np.array([complex(float(r['x_ref']),float(r['y_ref'])) for r in ctrl])
x,y,dx=39799*256+180.5,22742*256+190.5,2**24
unit=np.pi*6378137/180
for key in ['first_m','retained_m']:
    take=np.array([c['use']=='fit' and (key=='first_m' or r['use']!='excluded') for c,r in zip(ctrl,checks)])
    center=src[take].mean()
    a=src[take]-center
    slope=np.vdot(a,dst[take]-dst[take].mean())/np.vdot(a,a)
    offset=dst[take].mean()-center*slope
    errs=abs(src*slope+offset-dst)
    surface=nums('surface')
    lat0,lon0=surface[len(surface)//2,2:4]
    step=unit*np.cos(np.radians(lat0))*360/dx
    assert all(abs(float(v[key])-e*step)<.00051 for v,e in zip(checks,errs))
n=geo['n']
z=(surface[:,0]+1j*surface[:,1])*1000/n-(.5+.5j)
mapped=z*slope+offset
assert np.max(abs((mapped.real+x)*360/dx-180-surface[:,3]))<1e-8
assert np.max(abs(np.degrees(np.arctan(np.sinh(np.pi*(1-2*(mapped.imag+y)/dx))))-surface[:,2]))<1e-8
nov=nums('november')
(lat,lon),_=gps.most_common(1)[0]
for ((la,lo),count),(u,v,total) in zip(gps.most_common(),geo['gps']):
    assert count==total
    assert abs((lo-lon)*unit*np.cos(np.deg2rad(lat))-(u-.5)*geo['side'])<.001
    assert abs((lat-la)*unit-(v-.5)*geo['side'])<.001
assert np.max(abs((nov[:,2]-lat)*unit+(nov[:,1]/n-.5)*geo['side']))<.002
assert np.max(abs((nov[:,3]-lon)*unit*np.cos(np.deg2rad(lat))-(nov[:,0]/n-.5)*geo['side']))<.002
print('Window centres, horizontal distance in metres',np.hypot(lat-lat0,(lon-lon0)*np.cos(np.radians(lat0)))*unit)
if cache:
    for s in data('source-hashes'):
        if s['file']=='2012 image 1':continue
        assert sha256((cache/s['file']).read_bytes()).hexdigest()==s['sha256']
    tile=np.array(Image.open(cache/'dem.tif'),dtype=float)
    for grid in [surface,nov]:
        assert len(grid)==(n+1)**2
        x,y=(grid[:,3]-38)*3600,(49-grid[:,2])*3600
        i,j=x.astype(int),y.astype(int)
        u,v=x-i,y-j
        ht=((1-u)*tile[j,i]+u*tile[j,i+1])*(1-v)+((1-u)*tile[j+1,i]+u*tile[j+1,i+1])*v
        assert np.max(abs(ht-grid[:,4]))<.002
    print('Cached source hashes and all 8,450 elevations verified')
