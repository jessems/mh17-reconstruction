"""Compare only the 1024px working images with previous source copies."""
import os
from pathlib import Path
import numpy as np
import cv2 as cv
import sys
cv.setNumThreads(1)
base=Path(__file__).resolve().parents[1]/'evidence/outside'
root=Path(sys.argv[1] if len(sys.argv)>1 else Path(os.environ.get('MH17_RESEARCH', 'research')) / 'flickr/reduced/1024')
assert len(list(root.rglob('*.jpg')))==311
def read(file):
    return cv.imread(str(file),cv.IMREAD_GRAYSCALE|cv.IMREAD_IGNORE_ORIENTATION)
def feature_match(photo,source):
    small=read(photo)
    patch=read(source)
    # Recover only 2D translation, rotation and uniform scaling for a reposted crop.
    sift=cv.SIFT_create(nfeatures=2900,contrastThreshold=.035)
    a,x=sift.detectAndCompute(patch,None)
    b,y=sift.detectAndCompute(small,None)
    ms=[u for u,v in cv.BFMatcher().knnMatch(x,y,k=2) if u.distance<.72*v.distance]
    p=np.float32([a[u.queryIdx].pt for u in ms]);q=np.float32([b[u.trainIdx].pt for u in ms])
    M,ok=cv.estimateAffinePartial2D(p,q,method=cv.RANSAC,ransacReprojThreshold=2.0)
    med=np.median(np.linalg.norm((p @ M[:,:2].T+M[:,2])-q,axis=1)[ok.ravel()>0])
    approx=cv.warpAffine(small,M,patch.shape[::-1],flags=cv.INTER_LINEAR|cv.WARP_INVERSE_MAP)
    region=(slice(8,-8),slice(8,-8))
    r=np.corrcoef(cv.GaussianBlur(approx,(7,7),1.5)[region].ravel(),cv.GaussianBlur(patch,(7,7),1.5)[region].ravel())[0,1]
    assert r>.99 and ok.sum()>300
    print(photo.name,source.name,'matches',ok.sum(),'/',len(ms),'median px',round(med,3),'r',round(r,6),'affine',np.round(M,5).tolist())
for i,name in [('14542021030','donetsk-110-copy.jpg'),('14542045368','donetsk-115-copy.jpg')]:
    for p in root.rglob('*_'+i+'_1024.jpg'):feature_match(p,base/name)
if list(root.glob('*cockpit*')):
    ref=cv.resize(cv.imread(str(base/'frame-15904.jpg'),cv.IMREAD_REDUCED_GRAYSCALE_4|cv.IMREAD_IGNORE_ORIENTATION),(256,144),interpolation=cv.INTER_AREA)
    errors=[]
    for p in root.rglob('*.jpg'):
        im=read(p)
        for rotation in range(4):
            if im.shape[1]/im.shape[0]>1.72:
                scaled=cv.resize(im,(256,144),interpolation=cv.INTER_AREA)
                diff=cv.norm(scaled,ref,cv.NORM_L1)/ref.size
                errors.append((round(diff,3),p.name,rotation))
            im=cv.rotate(im,cv.ROTATE_90_CLOCKWISE)
    print('Closest candidates for H by average grey difference in 256 by 144 preview and clockwise quarter turns')
    for candidate in sorted(errors)[:3]:print(*candidate)

    assert '16865084411' in min(errors)[1]
    frame=read(next(root.rglob('*_16865084411_1024.jpg')))
    repost=cv.resize(cv.imread(str(base/'frame-15904.jpg'),cv.IMREAD_REDUCED_GRAYSCALE_4|cv.IMREAD_IGNORE_ORIENTATION),(1024,576),interpolation=cv.INTER_AREA)
    correlation=np.corrcoef(frame.ravel(),repost.ravel())[0,1]
    print('Frame H correlation',correlation)
    assert correlation>.99
