"""Check whether direct native texture matches can locate P06 from 114 in 112."""
import csv
from hashlib import sha256
import os
from pathlib import Path
import sys
import zipfile

import cv2 as cv
import numpy as np
from PIL import Image

from native import table
import json

cv.setRNGSeed(15)
cv.setNumThreads(2)
folder = Path(sys.argv[1] if len(sys.argv)>1 else Path(os.environ.get('MH17_RESEARCH', 'research')) / 'flickr')
registry = {r['image']:r for r in csv.DictReader(open('native-sources.csv'))}
boxes = {'J008':(1840, 150, 1800, 1750), 'J015':(0, 740, 1150, 1150)}
images = {}
archive = next(r for r in csv.DictReader((folder/'archives.csv').open()) if r['album'] == '2014-07-23-site')
with zipfile.ZipFile(folder/archive['reserve_path']) as z:
    for k, (x,y,w,h) in boxes.items():
        src = registry[k]
        raw = z.read(src['member'])
        assert sha256(raw).hexdigest() == src['original_sha256']
        images[k] = cv.imdecode(np.frombuffer(raw, np.uint8), cv.IMREAD_GRAYSCALE)[y:y+h, x:x+w]

cache = {}
def features(k, s):
    if (k,s) not in cache:
        x,y,w,h = boxes[k]
        img = images[k]
        if s != 1:
            img = cv.resize(img, None, fx=s, fy=s, interpolation=cv.INTER_AREA)
        keys,desc = cv.SIFT_create(contrastThreshold=.025).detectAndCompute(img, None)
        # With fx/fy given explicitly the source sampling grid uses that scale.
        p = (np.array([a.pt for a in keys])+.5)/s-.5+[x,y]
        cache[k,s] = p, desc
    return cache[k,s]


def warp(H, points):
    q = np.c_[points, np.ones(len(points))]@H.T
    return q[:,:2]/q[:,2:]


def evaluate(u,v):
    p,d = features('J008',u)
    q,e = features('J015',v)
    pairs = cv.BFMatcher().knnMatch(d,e,k=2)
    unique = []
    # Suppress repeated keypoint orientations and almost identical pixels.
    for m,n in sorted(pairs, key=lambda t:t[0].distance/(t[1].distance+1e-8)):
        if m.distance >= .8*n.distance:
            continue
        s,t = p[m.queryIdx], q[m.trainIdx]
        if any(np.linalg.norm(s-a)<2 or np.linalg.norm(t-b)<2 for a,b,_ in unique):
            continue
        unique.append((s,t,m.distance/n.distance))
    for ratio in [.72,.8]:
        z = np.array([np.r_[a,b,r] for a,b,r in unique if r<ratio]).reshape(-1,5)
        H, mask = None, None
        if len(z) >= 4:
            H, mask = cv.findHomography(z[:,:2],z[:,2:4],cv.USAC_MAGSAC,5,maxIters=20000)
        keep = mask.ravel().astype(bool) if H is not None else np.zeros(len(z),bool)
        for a,flag in zip(z,keep):
            matches.append([u,v,ratio,*a,int(flag)])
        summary = [u,v,ratio,len(z),int(sum(keep))]
        if H is None or sum(keep)<4:
            results.append(summary+['']*16)
            continue
        a = z[keep,:2]
        hull = cv.convexHull(a.astype('float32'))
        dist = cv.pointPolygonTest(hull,tuple(mid),True)
        near = min(np.linalg.norm(a-mid,axis=1))
        proj = warp(H,[mid,mid-[0,6.75],mid+[0,6.75]])
        err = np.linalg.norm(warp(H,a)-z[keep,2:4],axis=1)
        x,y = proj[0]
        pixel = (int(red[round(y)-1151, round(x)-130]) if 130<=round(x)<392 and 1151<=round(y)<1377 else '')
        results.append([*summary,near,dist,max(err),x,y,np.linalg.norm(proj[2]-proj[1]),pixel,*H.ravel()])


red = np.array(Image.open('evidence/native/J015.png'))[:,:,1]
mid = np.array([574,192])*4.5+1.75
matches, results = [], []
for u,v in [(.33,1),(.5,1),(.25,1),(.33,.5),(.66,1)]:
    evaluate(u,v)
table('matches','scale114 scale112 cutoff x114 y114 x112 y112 ratio kept',matches)
table('fourth','scale114 scale112 cutoff pairs kept closest hull_signed max_error x112 y112 three_row_span green '+
      'h00 h01 h02 h10 h11 h12 h20 h21 h22',results)
# Serialize the fourth-view comparison independently from the three-camera fit.
tile = [190, 1230, 96, 50]
x,y,w,h = tile
Image.open('evidence/native/J015.png').crop((x-130,y-1151,x-130+w,y-1151+h)).save(
    'evidence/native/J015-detail.png', optimize=True)
points = [[round(float(r[j]),4) for j in (8,9,10,6)] for r in results if r[4] >= 4]
Path('src/fourth.json').write_text(json.dumps(dict(tile=tile,points=points),separators=(',',':'))+'\n')
print('Direct fits, inside hull',len(points),sum(r[3]>=0 for r in points))
