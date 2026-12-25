"""Optional full-album search for other photographs near P10."""
import argparse
from pathlib import Path
import csv
import hashlib

import numpy as np
import cv2 as cv

from p10 import centre, rear, out

cli = argparse.ArgumentParser(description=__doc__)
cli.add_argument('root',type=Path,help='Flickr working directory with photos.csv and reduced/')
cli.add_argument('--save',action='store_true',help='Replace search.csv with fresh results')
args = cli.parse_args()
letters = {'2014-11-cockpit':'N','2014-07-20-site':'A','2014-07-23-site':'J'}
photos = {letters[r['album']]+r['position'].zfill(3):r
          for r in csv.DictReader((args.root/'photos.csv').read_text().splitlines())}
assert len(photos)==311
sift=cv.SIFT_create(contrastThreshold=.016,nfeatures=2600)


def features(n):
    row=photos[n]
    data=(args.root/row['analysis_path']).read_bytes()
    assert hashlib.sha256(data).hexdigest()==row['analysis_sha256']
    im=cv.imdecode(np.frombuffer(data,np.uint8),0)
    p,d=sift.detectAndCompute(im,None)
    if d is None:
        return np.zeros((0,2)),np.zeros((0,128),np.float32)
    return np.float32([i.pt for i in p]),np.sqrt(d/(1e-8+d.sum(1,keepdims=True)))


def reference(n):
    q,d=features(n)
    xy=rear.project(rear.views[n],centre,rear.focal)-.5
    s=rear.norm(q-xy)<125
    return q[s],d[s],xy


def compare(q,d,xy,t,u):
    if len(u)<2:
        return [0,0,0,0,0]
    matches=cv.BFMatcher().knnMatch(d,u,k=2)
    seen=set()
    pairs=[]
    for a,b in sorted(matches,key=lambda p:p[0].distance/(p[1].distance+.0001)):
        if a.distance<.8*b.distance:
            x,y=q[a.queryIdx],t[a.trainIdx]
            ids={(i,*np.int32(np.rint(p))) for i,p in enumerate([x,y])}
            if not (seen&ids):
                pairs.append([*x,*y])
                seen|=ids
    if len(pairs)<4:
        return [len(pairs),0,0,0,0]
    z=np.float64(pairs)
    h,inliers=cv.findHomography(z[:,:2],z[:,2:],cv.RANSAC,3)
    if h is None:
        return [len(z),0,0,0,0]
    local=(rear.norm(z[inliers[:,0]>0,:2]-xy)<42).sum()
    return [len(z),int(inliers.sum()),int(local),*np.round(cv.perspectiveTransform(xy[None,None],h)[0,0],2)]


refs={n:reference(n) for n in ['J007','J012','J015','J008','J014']}
rows=[['reference','target','pairs','inliers','local','x','y']]
for n in photos:
    pt,d=features(n)
    for i,refp in refs.items():
        if i!=n:
            rows.append([i,n,*compare(*refp,pt,d)])
path=out/'search.csv'
if args.save:
    with path.open('w',newline='') as w:
        csv.writer(w,lineterminator='\n').writerows(rows)
else:
    assert list(csv.reader(path.read_text().splitlines()))==[list(map(str,r)) for r in rows]
print(len(rows)-1,'comparisons')
