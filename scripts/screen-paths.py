"""Find candidates for visual inspection. Scores are not evidence of physical contact."""
import os
from pathlib import Path
import sys, csv, hashlib
import numpy as np
import cv2 as cv
cv.setNumThreads(2)
cv.setRNGSeed(15)
project=Path(__file__).resolve().parents[1]
root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(os.environ.get('MH17_RESEARCH', 'research')) / 'flickr'
albums={'2014-11-cockpit':'N','2014-07-20-site':'A','2014-07-23-site':'J'}
photos={albums[r['album']]+r['position'].zfill(3):r for r in csv.DictReader((root/'photos.csv').open())}
assert len(photos)==311
ordered=sorted([x for x in photos if x.startswith('N')],key=lambda x: photos[x]['exif_local_time'])
anchors=['N068','N069','N072','N091']
sift=cv.SIFT_create(nfeatures=1000,contrastThreshold=.028)
def features(p):
    data=(root/photos[p]['analysis_path']).read_bytes()
    assert hashlib.sha256(data).hexdigest()==photos[p]['analysis_sha256']
    img=cv.imdecode(np.frombuffer(data,np.uint8),cv.IMREAD_GRAYSCALE)
    points,desc=sift.detectAndCompute(img,None)
    pts=np.float32([k.pt for k in points])
    return pts,np.sqrt(desc/(np.sum(desc,axis=1,keepdims=True)+1e-9))
def compare(a,b):
    (pts,desc),(q,d)=a,b
    knn=cv.BFMatcher().knnMatch(desc,d,k=2)
    seen=set()
    pairs=[]
    for m,n in sorted(knn,key=lambda x:x[0].distance/(x[1].distance+1e-9)):
        i,j=m.queryIdx,m.trainIdx
        keys=[(s,*np.round(x).astype(int)) for s,x in enumerate((pts[i],q[j]))]
        if m.distance<.76*n.distance and not seen.intersection(keys):
            seen.update(keys)
            pairs.append((i,j))
    if len(pairs)<6: return len(pairs),'','',''
    i,j=np.array(pairs).T
    h,mask=cv.findHomography(pts[i],q[j],cv.RANSAC,4,maxIters=1000)
    if h is None:return len(pairs),0,'',''
    kept=mask.ravel()>0
    def area(v):return round(cv.contourArea(cv.convexHull(v[kept])))
    return len(pairs),int(kept.sum()),area(pts[i]),area(q[j])
if __name__=='__main__':
    saved={a:features(a) for a in anchors}
    with (project/'path-screen.csv').open('w') as out:
        writer=csv.writer(out,lineterminator='\n')
        writer.writerow(['reference','candidate','distinct_matches','inliers_4px','reference_hull_px2','candidate_hull_px2'])
        for b in sorted(photos):
            bb=saved[b] if b in saved else features(b)
            if b.startswith('N'): saved[b]=bb
            for a in anchors:
                if a!=b: writer.writerow([a,b,*compare(saved[a],bb)])
            out.flush()
        for i,a in enumerate(ordered):
            for b in ordered[i+1:i+9]:
                if a not in anchors and b not in anchors:
                    writer.writerow([a,b,*compare(saved[a],saved[b])])
            out.flush()
