"""Identify repeated surfaces in published photographs. No 3D or trajectory input."""
from hashlib import sha256
from functools import lru_cache
from pathlib import Path
import csv
import json
import cv2 as cv
import numpy as np

ROOT=Path(__file__).resolve().parents[1]
FILES={
    'H':('outside/frame-15904.jpg','0098f0b8d19c1f400776ab90b8ffe78fd5d916324aab79a2b6950427c70ec15e'),
    'J':('outside/donetsk-110-copy.jpg','a362d5fd4bd075a7f56ac006ced3e20a4847cd2ee6d0d2979cd3cbf283e85628'),
    'K':('outside/donetsk-115-copy.jpg','cdf10020c58ed5baa0c69e03f8768aa3d9965e0b0d27f2d6356494edc7a9d65c'),
    'S':('outside/sky-3569611.jpg','fb3d746c220bd520fbdadf0be53b38a1114cd539c20c96f30a60cbd9638048b8'),
    'A':('010.jpg','fe4967750a8e75cb1cb2872746e7904ce38982ea6587e3661ed40f479bf4781e'),
    'C':('layers/field.jpg','1d33817c7c09bcee1e5bbe86b7db58303dd61e431923f6e3ebba40658ef3cccc'),
    'F':('layers/nlr-020-70.jpg','efbf27226934d1e03e90f0277a284c7cb25f8bbdac7606364a4f931982f4737b'),
    'G':('layers/frame-g.png','65dd11acefa8c33e6572043f7d9b8e3938d7e8f936dbe51a6771394505799a2d'),
}
cv.setNumThreads(2)
cv.setRNGSeed(1)

@lru_cache(None)
def descriptors(key):
    file,digest=FILES[key]
    path=ROOT/'evidence'/file
    assert sha256(path.read_bytes()).hexdigest()==digest,key
    im=cv.imread(str(path),cv.IMREAD_GRAYSCALE)
    h,w=im.shape
    if w>1570:
        im=cv.resize(im,None,fx=1570/w,fy=1570/w,interpolation=cv.INTER_AREA)
    pts,d=cv.SIFT_create(nfeatures=4300,contrastThreshold=.025).detectAndCompute(im,None)
    scale=np.array([w/im.shape[1],h/im.shape[0]])
    xy=(np.array([p.pt for p in pts])+.5)*scale-.5
    return xy,np.sqrt(d/(d.sum(axis=1)[:,None]+1.e-10))

def compare(source,target):
    a,u=descriptors(source)
    b,v=descriptors(target)
    matches=cv.BFMatcher().knnMatch(u,v,k=2)
    selected=[]
    seen=set()
    for i,j in sorted(matches,key=lambda m:m[0].distance/(m[1].distance+1.e-10)):
        if i.distance>=.78*j.distance:continue
        p=a[i.queryIdx]
        cell=tuple(np.round(p/4))
        if cell in seen:continue
        seen.add(cell)
        selected.append([*p,*b[i.trainIdx]])
    points=np.array(selected)
    H,mask=cv.findHomography(points[:,:2],points[:,2:],cv.USAC_MAGSAC,4,maxIters=8000,confidence=.999)
    # Use the same image-pixel bound for every pair. A four-point fit
    # can be trivial, so near-minimal fits are not accepted as evidence.
    projected=cv.perspectiveTransform(points[None,:,:2],H)[0]
    err=np.linalg.norm(projected-points[:,2:],axis=1)
    ok=(mask.ravel()!=0)&(err<=4)
    print(source,target,int(ok.sum()),'of',len(points),'within fit')
    return H,points,err,ok

def main():
    with (ROOT/'outside-matches.csv').open('w',newline='') as stream:
        w=csv.writer(stream)
        w.writerow('source target x y target_x target_y fit_residual_target_px in_fit'.split())
        for source,target in ['HF','HG','JA','JC','SA','SC','KA','KC','KJ']:
            H,points,err,ok=compare(source,target)
            for p,e,o in zip(points,err,ok):
                w.writerow([source,target,*np.round(p,3),round(e,3),int(o)])
            if source=='H':
                # Approximate landmarks read in H for identifying the
                # neighbourhood. These are not additional measured strikes.
                anchors=np.array([[1705.,2033.],[1543.,2232.],[1139.,2010.]])
                print('  R1 R2 R3 in',target,cv.perspectiveTransform(anchors[None],H)[0].round(1).tolist())
                # Refit after excluding keypoint centres near all three marks.
                # The earlier outlines are used for scoring only.
                distance=np.linalg.norm(points[:,None,:2]-anchors[None],axis=2)
                subset=points[distance.min(axis=1)>260]
                refit,mask=cv.findHomography(subset[:,:2],subset[:,2:],cv.USAC_MAGSAC,4,
                                            maxIters=8000,confidence=.999)
                projected=cv.perspectiveTransform(anchors[None],refit)[0]
                outlines=json.loads((ROOT/'src/layer-readings.json').read_text())[target][3:6]
                inside=[cv.pointPolygonTest(np.array(region,np.int32),tuple(pt),False)>=0
                        for region,pt in zip(outlines,projected)]
                print('  region exclusion',int(mask.sum()),'of',len(subset),projected.round(1).tolist(),inside)
                assert all(inside)
if __name__=='__main__':
    main()
