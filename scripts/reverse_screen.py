"""Retrieve photos showing the outside or the back of the P06 panel. No trajectory inputs."""
import os
from pathlib import Path
import cv2 as cv
import hashlib, csv, sys
import numpy as np
cv.setNumThreads(2)
cv.setRNGSeed(17)
albums={'2014-11-cockpit':'N','2014-07-20-site':'A','2014-07-23-site':'J'}
masks={'J012':[[171,302],[369,316],[384,219],[409,209],[418,319],[482,322],[679,227],[665,360],[624,365],[586,338],[533,391],[585,493],[566,555],[431,553],[396,514],[359,483],[309,401],[259,369],[190,358]],
       'J058':[[415,36],[548,145],[605,190],[627,156],[642,92],[659,100],[691,180],[721,235],[797,267],[904,301],[963,322],[936,381],[887,366],[822,340],[788,397],[692,400],[596,358],[557,280],[574,254],[432,99]]}
def load(k):
    r=rows[k]
    assert r['analysis_path'].startswith('reduced/1024/')
    data=(root/r['analysis_path']).read_bytes()
    assert hashlib.sha256(data).hexdigest()==r['analysis_sha256']
    im=cv.imdecode(np.frombuffer(data,np.uint8),cv.IMREAD_GRAYSCALE)
    assert max(im.shape)==1024
    return im
def features(im,anchor=None):
    mask=None
    if anchor:
        mask=cv.fillPoly(np.zeros_like(im),[np.int32(masks[anchor])],255)
    # Locally boost contrast on the shaded rear sheet and on every candidate.
    im=cv.createCLAHE(2.,(8,8)).apply(im)
    kp,d=cv.SIFT_create(nfeatures=0 if anchor else 1300,contrastThreshold=.022).detectAndCompute(im,mask)
    return np.float32([k.pt for k in kp]),np.sqrt(d/(d.sum(1,keepdims=True)+1e-9))
def compare(anchor,target):
    x,d=anchor
    y,e=target
    matches=cv.BFMatcher().knnMatch(d,e,k=2)
    pairs=[]
    used=set()
    for p,q in sorted(matches,key=lambda pq:pq[0].distance/(pq[1].distance+1e-9)):
        i,j=p.queryIdx,p.trainIdx
        keys=[(side,*v.round().astype(int)) for side,v in enumerate([x[i],y[j]])]
        if p.distance<.77*q.distance and not used.intersection(keys):
            used.update(keys)
            pairs.append([i,j])
    if len(pairs)<6:return (len(pairs),'','','')
    i,j=np.array(pairs).T
    h,mask=cv.findHomography(x[i],y[j],cv.RANSAC,4,maxIters=1600)
    if h is None:return (len(pairs),0,'','')
    valid=mask.ravel()>0
    area=lambda pts:round(cv.contourArea(cv.convexHull(pts[valid])))
    return len(pairs),int(valid.sum()),area(x[i]),area(y[j])
if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(os.environ.get('MH17_RESEARCH', 'research')) / 'flickr'
    rows={albums[r['album']]+r['position'].zfill(3):r for r in csv.DictReader((root/'photos.csv').open())}
    assert len(rows)==311
    refs={k:features(load(k),k) for k in masks}
    print({k:len(a[0]) for k,a in refs.items()},flush=True)
    with open('reverse-screen.csv','w') as out:
        w=csv.writer(out,lineterminator='\n')
        w.writerow(['reference','candidate','distinct','inliers_4px','ref_area_px2','target_area_px2'])
        for k in sorted(rows,key=lambda r:(r[0]!='J',r)):
            v=features(load(k))
            for a in refs:
                if a!=k:w.writerow([a,k,*compare(refs[a],v)])
            out.flush()
