"""Resect ABC04 against the frozen nose. Run from the project root with
opencv-python-headless 5.0+, scipy and numpy. No other camera is updated."""
import csv
import hashlib
import json
from pathlib import Path
from collections import Counter

import cv2 as cv
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

cv.setNumThreads(1)
A = Path('evidence/aircraft')
OUT = Path('evidence/abc04')
OUT.mkdir(exist_ok=True)
cams = json.loads((A/'cameras.json').read_text())['nose']
points = json.loads((A/'nose-points.json').read_text())
record = next(r for r in csv.DictReader((A/'images.csv').open()) if r['id']=='ABC04')
size = [int(record[k]) for k in ('width','height')]
centre = np.array(size)/2


def features(name):
    im = cv.imread(str(A/(name+'.jpg')),cv.IMREAD_GRAYSCALE)
    kp, desc = cv.SIFT_create(contrastThreshold=.018).detectAndCompute(im,None)
    # OpenCV indexes pixel centres from 0. COLMAP indexes them from 0.5.
    xy = np.array([[*k.pt,k.angle,k.size] for k in kp])+[.5,.5,0,0]
    return xy, np.sqrt(desc/np.maximum(desc.sum(axis=1,keepdims=True),1e-9))


def matches():
    q, d = features('ABC04')
    matcher = cv.BFMatcher()
    pool = []
    for name in cams:
        v, g = features(name)
        obs = np.array([[i,x,y] for i,p in enumerate(points)
                        for key,x,y,_ in p[-1] if key==name])
        dist,j = cKDTree(obs[:,1:]).query(v[:,:2])
        idx = np.where(dist<1.8)[0]
        for i,(a,b) in zip(idx, matcher.knnMatch(g[idx],d,k=2)):
            if a.distance>=.78*b.distance:
                continue
            t = a.trainIdx
            num, x, y = obs[j[i]]
            delta = np.array([x,y])-v[i,:2]
            angle = np.radians(q[t,2]-v[i,2])
            scale = q[t,3]/v[i,3]
            if not .2<scale<4:
                continue
            # Transfer the sub-feature offset with SIFT scale and orientation.
            rotation = np.array([[np.cos(angle),-np.sin(angle)],
                                 [np.sin(angle),np.cos(angle)]])
            uv = q[t,:2]+scale*(rotation@delta)
            pool.append((a.distance/b.distance,int(num),t,name,*uv,*q[t,:2],*v[i,:2],dist[i]))
    # Deduplicate across donor cameras before looking at any pose residual.
    used,xy,ret = set(),[],[]
    for item in sorted(pool):
        _, num, _, _, _, _, u, w, *_ = item
        if num in used or any((u-i)**2+(w-j)**2<6**2 for i,j in xy):
            continue
        used.add(num)
        xy.append((u,w))
        ret.append(item)
    return ret


def projection(p,x):
    a = x@cv.Rodrigues(p[:3])[0].T+p[3:6]
    y = a[:,:2]/a[:,2:]
    k = p[7] if len(p)>7 else 0
    return centre+p[6]*y*(1+k*np.sum(y*y,axis=1,keepdims=True))


def fit(X,u,radial=False):
    # Fit from scratch in each split, including the RANSAC search.
    best = None
    cv.setRNGSeed(42)
    for f in (600,850,1100,1450,1800,2400,3200):
        K = np.array([[f,0,centre[0]],[0,f,centre[1]],[0,0,1.]])
        ok,r,t,ins = cv.solvePnPRansac(X,u,K,None,iterationsCount=2500,
            reprojectionError=7.,confidence=.999,flags=cv.SOLVEPNP_AP3P)
        if not ok:
            continue
        p = np.r_[r.ravel(),t.ravel(),f]
        ix = ins[:,0]
        p = least_squares(lambda p:(projection(p,X[ix])-u[ix]).ravel(),p,
                          x_scale='jac',loss='soft_l1',f_scale=2.).x
        if radial:
            p = np.r_[p,0.]
        for delta in (7.,5.,4.):
            sel = np.flatnonzero(np.linalg.norm(projection(p,X)-u,axis=1)<delta)
            if len(sel)<8:
                break
            p = least_squares(lambda p:(projection(p,X[sel])-u[sel]).ravel(),p,
                              x_scale='jac',loss='soft_l1',f_scale=1.).x
        if not 300<p[6]<5000 or np.any(X@cv.Rodrigues(p[:3])[0][2]+p[5]<=0):
            continue
        error = np.linalg.norm(projection(p,X)-u,axis=1)
        cost = np.sum(np.minimum(error,4)**2)
        if best is None or cost<best[0]:
            best = cost,p
    if best is None:
        raise ValueError('No forward pose recovered')
    return best[1]


def camera(p):
    return dict(size=size, focal=p[6], k=p[7] if len(p)>7 else 0,
                M=np.c_[cv.Rodrigues(p[:3])[0],p[3:6]].tolist())


def summary(e):
    return dict(n=len(e),within4=int(sum(e<=4)),medianPx=float(np.median(e)),
                p90Px=float(np.percentile(e,90)))


def run(rows):
    X = np.array([points[r[1]][1:4] for r in rows])
    u = np.array([r[4:6] for r in rows])
    p = fit(X,u)
    pred = projection(p,X)
    err = np.linalg.norm(pred-u,axis=1)
    good = err<=4
    print('Fit',summary(err),p,flush=True)
    assert good.sum()>=20
    # Group by new-image location alone, no consensus-based cleaning of test rows.
    boundaries = [650,750,850,950]
    folds = np.searchsorted(boundaries,u[:,0],side='right')
    held = np.zeros_like(pred)
    splits = []
    for i in range(len(boundaries)+1):
        test = folds==i
        pp = fit(X[~test],u[~test])
        held[test] = projection(pp,X[test])
        e = np.linalg.norm(held[test]-u[test],axis=1)
        splits.append(dict(fold=i,camera=camera(pp),**summary(e)))
        print('Held column',i,summary(e),pp[6],flush=True)
    errHeld = np.linalg.norm(held-u,axis=1)
    # Exclude every point with any H18 observation, including alternate donors.
    test = np.array([any(obs[0]=='H18' for obs in points[r[1]][-1]) for r in rows])
    q = fit(X[~test],u[~test])
    errH18 = np.linalg.norm(projection(q,X)-u,axis=1)
    radial = fit(X,u,radial=True)
    radialErr = np.linalg.norm(projection(radial,X)-u,axis=1)
    print('Held all',summary(errHeld),'H18 excluded',summary(errH18[test]),flush=True)
    with (OUT/'pose-matches.csv').open('w',newline='') as fh:
        writer = csv.writer(fh,lineterminator='\n')
        writer.writerow('sample source source_x source_y x y predicted_x predicted_y error_px inlier fold held_x held_y held_error_px ratio source_offset_px abc_key_x abc_key_y source_key_x source_key_y has_H18 no_H18_error_px'.split())
        for i,(ratio,num,_,name,x,y,qx,qy,vx,vy,dist) in enumerate(rows):
            uv = next(o[1:3] for o in points[num][-1] if o[0]==name)
            row = [num+1,name,*uv,x,y,*pred[i],err[i],int(good[i]),int(folds[i]),
                   *held[i],errHeld[i],ratio,dist,qx,qy,vx,vy,int(test[i]),errH18[i]]
            writer.writerow([round(z,6) if isinstance(z,float) else z for z in row])
    inputs = {name:hashlib.sha256((A/name).read_bytes()).hexdigest()
              for name in ['nose-points.json','cameras.json','ABC04.jpg',*[k+'.jpg' for k in cams]]}
    assert inputs['ABC04.jpg']==record['working_sha256']
    assert all(inputs[k+'.jpg']==c['sha256'] for k,c in cams.items())
    result = dict(status='registered to frozen mounted nose', camera=dict(**camera(p),
                  image='ABC04.jpg',sha256=inputs['ABC04.jpg'],credit=record['credit'],url=record['link']),
                  fit=summary(err), inliers=summary(err[good]),
                  inliersByDonor=dict(Counter(r[3] for i,r in enumerate(rows) if good[i])),
                  inlierBoundsPx=[u[good].min(axis=0).tolist(),u[good].max(axis=0).tolist()],
                  holdout=summary(errHeld),holdoutCutX=boundaries,folds=splits,
                  noH18=dict(camera=camera(q),training=summary(errH18[~test]),held=summary(errH18[test])),
                  radialSensitivity=dict(camera=camera(radial),fit=summary(radialErr)),
                  inputSHA256=inputs,opencv=cv.__version__)
    (OUT/'pose.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':
    run(matches())
