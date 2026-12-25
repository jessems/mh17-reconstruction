"""P06 search using unmarked 1,024-pixel working images. Run in the project directory."""
import csv
import hashlib
import json
from pathlib import Path

import cv2 as cv
import numpy as np

from photographs import project, mapping
from reverse_screen import masks
from layers import save

cv.setNumThreads(2)
cv.setRNGSeed(17)
root = Path('evidence/paths')
inventory = {r['id']:r for r in csv.DictReader((root/'inventory.csv').open())}
readings = json.loads(Path('src/reverse-readings.json').read_text())
front, *rears = readings['views']
marks = np.array(json.loads(Path('src/path-readings.json').read_text())['grids'][front]['marks'], float)
records = readings['landmarks'] + readings['checks']
points = np.array([r[2:] for r in records],float).reshape(-1,3,2)
count = len(readings['landmarks'])
assert count == 10
images = {}
for k in readings['views']:
    raw = (root/(k+'.jpg')).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==inventory[k]['sha256']
    images[k] = cv.imdecode(np.frombuffer(raw,np.uint8),cv.IMREAD_COLOR)
    assert images[k].shape == (576,1024,3)
out = {}
fits, probes, contrast = [],[],[]

def region(name,p):
    for key in ('flange','plate'):
        if cv.pointPolygonTest(np.float32(readings[key][name]),tuple(p),False)>=0:
            return key
    return 'outside'

def bright_components(name, threshold):
    # No display adjustments here. Require all channels to exceed the threshold.
    mask = (images[name].min(axis=2)>threshold).astype(np.uint8)
    _,labels,stats,_ = cv.connectedComponentsWithStats(mask,connectivity=8)
    good = stats[:,cv.CC_STAT_AREA]>=3
    good[0]=False
    return np.argwhere(good[labels])[:,::-1]

def analyse(name,j):
    u,v = points[:,0], points[:,j].copy()
    use=np.arange(count)
    tests=[('projective',use), ('affine',use), ('omit_arm_tips',np.delete(use,[3,4])),
           ('rim_only',np.array([0,1,2,3,4,9])), ('include_checks',np.arange(len(records)))]
    if j==1:
        tests.append(('other_C03',use))
    tests.extend(('omit_'+r[0],np.delete(use,i)) for i,r in enumerate(records[:count]))
    variants={}
    for key,subset in tests:
        target=v.copy()
        if key=='other_C03':target[8]=readings['secondC03']
        h=mapping(u[subset],target[subset])[int(key=='affine')]
        prediction=project(h,marks)
        q=prediction[1]
        dy=project(h,u)-target
        error=np.linalg.norm(dy,axis=1)
        d=np.linalg.det(h)/(h[2]@np.r_[marks[1],1])**3
        assert d<0  # reversed local orientation
        fit_rms=np.sqrt(np.mean(error[subset]**2))
        # Preserve the denominator terms at full precision for the projection check.
        fits.append([name,key,len(subset),fit_rms,d,*prediction.ravel(),region(name,q),
                     *(format(t,'.17g') for t in h.ravel())])
        for i,(r,err) in enumerate(zip(records,error)):
            probes.append([name,key,r[0],int(i in subset),*u[i],*target[i],*(target[i]+dy[i]),err])
        variants[key]=q
        if key=='projective':
            base=prediction
            withheld=project(h,u[count:])
            residuals=error[count:]
            out[name]=dict(fit=h.tolist(),xy=base.tolist(),rms=fit_rms,checks=withheld.tolist(),
                           checkErrors=residuals.tolist(),zone=region(name,q))
    omit = np.array([p for key,p in variants.items() if key.startswith('omit_') and key!='omit_arm_tips'])
    half_pitch = np.linalg.norm(base[2]-base[0])/2
    out[name].update(omit=omit.tolist(),maxShift=np.linalg.norm(omit-base[1],axis=1).max(),
                     alt=variants['affine'].tolist(),halfPitch=half_pitch)
    # Compare to all sufficiently bright clusters in the photograph, without
    # choosing one from the visual readings. This cannot identify penetrations.
    for threshold in [160,180,200,220]:
        lit=bright_components(name,threshold)
        for label,point in zip(['left','middle','right',*[r[0] for r in records[count:]]],
                               np.vstack([base,withheld])):
            distances=np.linalg.norm(lit-point,axis=1)
            nearest=distances.argmin()
            contrast.append([name,threshold,label,*point,*lit[nearest],distances[nearest],
                             distances[nearest]/half_pitch])
            if threshold==180 and label=='middle':
                out[name].update(nearest=lit[nearest].tolist(),distance=distances[nearest])
    print(name,'RMS',out[name]['rms'],'P06',base.round(2),'check errors',residuals.round(2),
          'omit max',out[name]['maxShift'],'other fits',[(k,p.round(1).tolist(),region(name,p)) for k,p in list(variants.items())[:6]])

def rear_features(name):
    # Match the same face across the two rear exposures. The front is never
    # matched to its own reflection. Exclude most background in the reference.
    gray=cv.imread(str(root/(name+'.jpg')),0)
    a=cv.createCLAHE(2,(8,8)).apply(gray)
    mask=cv.fillPoly(np.zeros_like(a),[np.int32(masks[name])],255) if name in masks else None
    pts,d=cv.SIFT_create(contrastThreshold=.01).detectAndCompute(a,mask)
    return np.float32([p.pt for p in pts]),np.sqrt(d/(d.sum(1,keepdims=True)+1e-9))

def rear_check():
    x,a=rear_features(rears[0])
    y,b=rear_features(rears[1])
    pairs=[]
    used=set()
    for m,n in sorted(cv.BFMatcher().knnMatch(a,b,k=2),key=lambda t:t[0].distance/(t[1].distance+1e-8)):
        i,j=m.queryIdx,m.trainIdx
        keys=[(s,*p.round().astype(int)) for s,p in enumerate([x[i],y[j]])]
        if m.distance<.78*n.distance and not used.intersection(keys):
            used.update(keys)
            pairs.append([i,j])
    i,j=np.array(pairs).T
    z=np.c_[x[i],y[j]]
    _,mask=cv.findHomography(z[:,:2],z[:,2:],cv.USAC_MAGSAC,3,maxIters=20000)
    good=mask.ravel()>0
    h=cv.findHomography(z[good,:2],z[good,2:],0)[0]
    error=np.linalg.norm(project(h,z[:,:2])-z[:,2:],axis=1)
    expected=project(h,np.array(out[rears[0]]['xy']))
    delta=np.linalg.norm(expected-out[rears[1]]['xy'],axis=1)
    out['repeat']=dict(pairs=len(z),inliers=int(good.sum()),rms=np.sqrt(np.mean(error[good]**2)),
                       fit=h.tolist(),xy=expected.tolist(),errors=delta.tolist())
    print('rear',out['repeat'])
    save('reverse-matches.csv','x y target_x target_y inlier error_px',
         [[*p,int(ok),e] for p,ok,e in zip(z,good,error)])

if __name__=='__main__':
    for j,k in enumerate(rears,1):
        analyse(k,j)
    rear_check()
    save('reverse-fits.csv','image fit num_points rms_px local_determinant left_x left_y middle_x middle_y right_x right_y middle_region h00 h01 h02 h10 h11 h12 h20 h21 h22',fits)
    save('reverse-controls.csv','image fit id used x y target_x target_y prediction_x prediction_y error_px',probes)
    save('reverse-light.csv','image threshold id prediction_x prediction_y nearest_x nearest_y distance_px distance_in_half_spacings',contrast)
    Path('src/reverse.json').write_text(json.dumps(out,separators=(',',':'),allow_nan=False)+'\n')
