"""Place the panel and conditional projections in the existing reference frame."""
import csv
import json
from pathlib import Path
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

root = Path('evidence')
out = root / 'origin'
def data(name):
    return json.loads((root / (name + '.json')).read_text())

panel = data('cockpit-state/model')['panel']
cams = data('aircraft/cameras')['nose']
mount = data('airframe/cockpit')
trace = data('trace/model')
keys = [k for k,v in panel.items() if v['keep'] and {'H12','X16'} <= v['obs'].keys()]
assert len(keys) == 12
X = np.array([panel[k]['x'] for k in keys])
o = np.array(trace['center'])
step = np.array(trace['basis']) * trace['unit']
A = np.array(mount['matrix'])
views = []
for camera,photo,scale in [('H12','H12',1), ('H16','X16',2.88)]:
    c = cams[camera]
    assert c['k'] == 0
    pts = np.array([panel[k]['obs'][photo] for k in keys])/scale
    views.append((np.array(c['M']), c['focal'], np.array(c['size'])/2, pts))

def apply(M, x):
    return np.asarray(x) @ M[:,:3].T + M[:,3]

def mapping(p):
    R = Rotation.from_rotvec(p[:3]).as_matrix() * np.exp(p[3])
    return np.c_[R, p[4:] - R@o]

def errors(p):
    y = apply(mapping(p), X)
    values = []
    for M,f,centre,pts in views:
        q = apply(M,y)
        values.append(q[:,:2]/q[:,2:]*f + centre - pts)
    return np.stack(values,axis=1)

def solve(ids):
    # Starting pose near the left windows. Keep only front-facing camera solutions.
    initial = np.linalg.solve(A[:,:3],np.array([3,-1.7,.2])-A[:,3])
    fits = []
    for i in range(8):
        p = np.r_[Rotation.random(random_state=i).as_rotvec(),np.log(.5),initial]
        fit = least_squares(lambda q: errors(q)[ids].ravel(),p,max_nfev=300)
        if fit.success and all((apply(M,apply(mapping(fit.x),X))[:,2]>0).all() for M,*_ in views):
            fits.append(fit)
    return min(fits,key=lambda a:a.cost).x

rows = list(csv.DictReader((out/'fits.csv').open()))
assert rows[0]['views']=='J007+J012+J015'
projections = [[float(r['minimax_x']),float(r['minimax_y']),0] for r in rows if r['method']=='outline' or r['views']==rows[0]['views']]
def frame(p, aircraft):
    B = mapping(p)
    return np.c_[aircraft[:,:3]@B[:,:3]@step,apply(aircraft,apply(B,o))]
def points(F):
    normal=F[:,2]/np.linalg.norm(F[:,2])
    centre=apply(F,np.r_[np.mean(trace['axes'][0]['C'],axis=0),0])
    foot=apply(F,projections[0])
    return np.array([centre,foot,foot+normal])

ids=np.arange(len(keys))
p=solve(ids)
F=frame(p,A)
base=points(F)
scale=np.linalg.norm(F[:,2])
assert np.allclose(F[:,:3].T@F[:,:3],np.eye(3)*scale**2,atol=1e-10)
assert np.linalg.det(F[:,:3])<0 # right / down / toward the field cameras
fits=[]
def save(tag,q,aircraft):
    f=frame(q,aircraft)
    coords=points(f)
    fits.append([tag,np.linalg.norm(f[:,2]),*coords.ravel(),*np.linalg.norm(coords-base,axis=1)])
save('nominal',p,A)
readings=[]
for i,key in enumerate(keys):
    q=solve(ids[ids!=i])
    save('omit_panel_'+key,q,A)
    for j,photo in enumerate(['H12','H16']):
        readings.append([key,photo,*views[j][3][i],*errors(p)[i,j],np.linalg.norm(errors(p)[i,j]),np.linalg.norm(errors(q)[i,j])])
for name,item in mount['drop'].items():
    save('omit_cockpit_'+name,p,np.array(item['matrix']))
with (out/'placement.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['variant','metres_per_spacing',*[k+'_'+d for k in ['centre','projection','trial_1m'] for d in 'xyz'], 'centre_shift_m','projection_shift_m','trial_shift_m'])
    w.writerows(fits)
with (out/'registration.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('landmark camera x y dx dy miss_px withheld_miss_px'.split())
    w.writerows(readings)
(out/'panel-frame.json').write_text(json.dumps(dict(fieldToMounted=mapping(p).tolist(),panelToAircraft=F.tolist(),
    metresPerSpacing=scale,keys=keys,sourceXY=projections),indent=2)+'\n')
print('nominal',base,scale,'normal',base[2]-base[1])
for group in [fits[1:13],fits[13:]]:
    print(len(group),'scale range',np.min([r[1] for r in group]),np.max([r[1] for r in group]),'max shifts',np.max([r[-3:] for r in group],axis=0))
for photo in ['H12','H16']:
    dist=np.array([r[-2:] for r in readings if r[1]==photo])
    print(photo,'median and max errors in fit, held out',np.median(dist,axis=0),np.max(dist,axis=0))
