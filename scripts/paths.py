"""Image-only checks. Run from the project root. No input from a source or trajectory model."""
import csv
import hashlib
import json
from pathlib import Path
import cv2 as cv
import numpy as np
from scipy.optimize import least_squares
from layers import hull, centroid, transversal, save
from photographs import project, mapping, IMAGES

cv.setNumThreads(2)
cv.setRNGSeed(15)
base = Path('evidence/paths')
data = json.loads(Path('src/path-readings.json').read_text())
inventory = {r['id']: r for r in csv.DictReader((base/'inventory.csv').open())}
paths = {k: base/(k+'.jpg') for k in inventory}
for k, p in paths.items():
    assert hashlib.sha256(p.read_bytes()).hexdigest()==inventory[k]['sha256']
    assert max(cv.imread(str(p),0).shape)==1024
paths['A']=Path('evidence/010.jpg')
assert hashlib.sha256(paths['A'].read_bytes()).hexdigest()==IMAGES[0][1]
summary={'ids':{k:r['flickr_id'] for k,r in inventory.items()},'rows':{},'grids':{},'fits':{},'strip':{}}
norm=lambda a: np.linalg.norm(a,axis=-1)
rms=lambda v: float(np.mean(v*v)**.5)

# Under perspective, points on one equally spaced straight row project as
# (a + b*t)/(1 + c*t). Restrict the pole to outside the measured segment.
def pitch(row,missing=1):
    t=np.where(row[:,0]>0,row[:,0]+missing-1,row[:,0])[:,None]
    z=row[:,1:]
    linear=np.linalg.lstsq(np.c_[np.ones(len(t)),t],z,rcond=None)[0]
    def residual(p):
        return ((p[:2]+p[2:4]*t)/(1+p[4]*t)-z).ravel()
    lo,hi=-np.inf,np.inf
    if t.max()>0:lo=-.999/t.max()
    if t.min()<0:hi=-.999/t.min()
    res=least_squares(residual,np.r_[linear.ravel(),0.],x_scale='jac',
                      bounds=(np.r_[np.full(4,-np.inf),lo],np.r_[np.full(4,np.inf),hi]))
    assert res.success
    return res.x[:2],norm(res.fun.reshape(-1,2)),linear[0]

def gap_checks():
    rows=[]
    for k,r in data['pitch'].items():
        z=np.array(r['row'],float)
        p,err,aff=pitch(z)
        shifts=[]
        for m in (0,1,2):
            pred,errors,_=pitch(z,m)
            rows.append([k,m,'all',len(z),rms(errors),errors.max(),*(pred if m==1 else ['',''])])
            for i in range(len(z)):
                q,e,_=pitch(np.delete(z,i,0),m)
                rows.append([k,m,'omit '+str(int(z[i,0])),len(z)-1,rms(e),e.max(),*(q if m==1 else ['',''])])
                if m==1: shifts.append(norm(q-p))
        inside=cv.pointPolygonTest(np.float32(r['rim']),tuple(p),True)
        result=dict(xy=p.tolist(),offset=norm(p-r['lobe']),margin=inside,shift=max(shifts),
                    affine=aff.tolist(),rms=[rms(pitch(z,m)[1]) for m in (0,1,2)])
        print(k,result)
        summary['rows'][k]=result
    save('path-pitch.csv','image intervening_positions sample controls rms_px max_px predicted_x predicted_y',rows)

# The two columns and indexing are a hypothesis. Recheck on removing each
# individual control and using an affine map. The middle mark has no assigned column.
def grid_checks():
    rows=[]
    for k,r in data['grids'].items():
        z=np.array([[i,j,*p] for j,row in enumerate(r['rows'],1)
                    for i,p in enumerate(row) if p is not None],float)
        marks=np.array(r['marks'])
        def fit(v,aff=False):
            h=mapping(v[:,:2],v[:,2:])[int(aff)]
            test=project(h,np.array([[0,0],[1,0]]))
            return test,norm(project(h,v[:,:2])-v[:,2:])
        main,err=fit(z)
        shifts=[]
        for test in ['projective','affine',*range(len(z))]:
            reduced=isinstance(test,int)
            s=np.delete(z,test,0) if reduced else z
            pr,e=fit(s,test=='affine')
            if reduced:shifts.append(norm(pr-main))
            name='omit %d.%d'%tuple(z[test,:2]) if reduced else test
            for i,point in enumerate(pr):
                for label,d in zip(('left','middle','right'),norm(marks-point)):
                    rows.append([k,name,rms(e),i,*point,label,d])
        summary['grids'][k]=dict(xy=main.tolist(),error=norm(main-marks[[0,2]]).tolist(),
                middle=float(norm(main-marks[1]).min()),shift=np.max(shifts,0).tolist(),rms=rms(err))
        print(k,summary['grids'][k])
    save('path-grid.csv','image fit control_rms_px column x y candidate distance_px',rows)

# Compare texture without imposing a relationship between the two pieces.
def extract(k):
    pts,d=cv.SIFT_create(contrastThreshold=.018).detectAndCompute(cv.imread(str(paths[k]),0),None)
    return np.float32([p.pt for p in pts]),np.sqrt(d/(d.sum(1,keepdims=True)+1e-9))

def compare(a,b,exclude):
    p,d=a
    q,f=b
    matches=cv.BFMatcher().knnMatch(d,f,k=2)
    used=set()
    pairs=[]
    for x,y in sorted(matches,key=lambda pair:pair[0].distance/(pair[1].distance+1e-8)):
        i,j=x.queryIdx,x.trainIdx
        keys=[(s,*np.round(v).astype(int)) for s,v in enumerate((p[i],q[j]))]
        if x.distance<.78*y.distance and not used.intersection(keys):
            used.update(keys)
            pairs.append([*p[i],*q[j]])
    z=np.float32(pairs)
    if exclude:
        x,y,w,h=exclude
        z=z[~((z[:,0]>=x)&(z[:,0]<=x+w)&(z[:,1]>=y)&(z[:,1]<=y+h))]
    _,mask=cv.findHomography(z[:,:2],z[:,2:],cv.USAC_MAGSAC,3,maxIters=20000)
    keep=mask.ravel()>0
    if keep.sum()<6:return z,keep,None
    m=cv.findHomography(z[keep,:2],z[keep,2:],0)[0]
    return z,keep,m

def bridge():
    features={k:extract(k) for k in ['A','J006','J007','J008','J012','N025','N026']}
    rows=[]
    held=[]
    for a,b,box in [
        ('J006','J012',None),('J006','J008',None),('J008','J012',None),
        ('J006','J008',[486,165,90,90]),('A','J012',[300,245,125,300]),
        ('A','J007',[300,245,125,300]),('N026','N025',None),('N026','N025',[350,212,291,300])]:
        pts,mask,h=compare(features[a],features[b],box)
        tag=a+'-'+b+('-masked' if box else '')
        info=dict(pairs=len(pts),kept=int(mask.sum()))
        summary['fits'][tag]=info
        print(tag,len(pts),mask.sum())
        if h is None:
            for pair,ok in zip(pts,mask):rows.append([tag,*pair,int(ok),''])
            continue
        info['H']=h.tolist()
        error=norm(project(h,pts[:,:2])-pts[:,2:])
        for pair,ok,d in zip(pts,mask,error):rows.append([tag,*pair,int(ok),d])
        info['rms']=rms(error[mask])
        if a=='N026':
            tests=list(zip(data['fold']['labels'],data['fold'][a],data['fold'][b]))
        elif a=='A' and b=='J007':
            tests=list(zip(['left','middle','right'],data['grids'][a]['marks'],data['grids'][b]['marks']))
        else:
            tests=list(zip(['red','pale','edge','jagged','C09','light1','light2'],data['seam'][a],data['seam'][b]))
            if a=='A':
                tests+=list(zip(['left','middle','right'],data['grids'][a]['marks'],data['grids'][b]['marks']))
        if a=='N026':
            marks=np.array(data['fold'][a])
            info['pred']=project(h,marks).tolist()
            info['error']=norm(project(h,marks)-data['fold'][b]).tolist()
            # Rectify only for the viewer. All picks use the untouched inputs.
            if box:
                crop=np.array([[1,0,-542],[0,1,-147],[0,0,1]])
                warped=cv.warpPerspective(cv.imread(str(paths[a])),crop@h,(406,325))
                cv.imwrite(str(base/'registered.jpg'),warped,[cv.IMWRITE_JPEG_QUALITY,94])
        for label,u,v in tests:
            if v is None:continue
            pred=project(h,np.array(u))
            dist=norm(pred-v)
            held.append([tag,label,*u,*v,*pred,dist])
            if label=='red':print('  probe',label,pred,dist)
    save('path-matches.csv','fit x y target_x target_y retained residual_px',rows)
    save('path-probes.csv','fit feature x y target_x target_y predicted_x predicted_y residual_px',held)

def straight():
    rows=[]
    for k in ('fleck','tab','head'):
        shapes=[hull(data['strip'][s]) for s in ('lip','opening',k)]
        for factor in (0,.75,1,1.25):
            t=transversal([centroid(p)+factor*(p-centroid(p)) for p in shapes])
            if factor==1:summary['strip'][k]=t
            rows.append([k,factor,t['pad'],*t['line']])
        print(k,summary['strip'][k])
    save('path-strip.csv','third outline_scale min_padding_px normal_x normal_y intercept',rows)

gap_checks()
grid_checks()
bridge()
straight()
Path('src/paths.json').write_text(json.dumps(summary,separators=(',',':'),allow_nan=False)+'\n')
