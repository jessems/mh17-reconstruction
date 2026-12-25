"""Independent verification from stored crops, point tables and camera matrices."""
from pathlib import Path
import csv
import json
from hashlib import sha256
from itertools import product

import cv2 as cv
import numpy as np
from PIL import Image
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
from scipy.spatial.distance import pdist


def read(stem):
    with open(stem+'.csv') as f:
        return list(csv.DictReader(f))


def near(x,y,tol=1e-5):
    np.testing.assert_allclose(x,y,atol=tol,rtol=0)


ui=json.loads(Path('src/native.json').read_text())
four=json.loads(Path('src/fourth.json').read_text())
ids=['J012','J007','J008']
img={}
for r in read('native-sources'):
    k=r['image']
    file=Path('evidence/native/'+k+'.png')
    assert sha256(file.read_bytes()).hexdigest()==r['crop_sha256']
    assert sha256(Path('evidence/paths/'+k+'.jpg').read_bytes()).hexdigest()==r['reduced_sha256']
    img[k]=np.array(Image.open(file),int)
    x,y,w,h=ui['context'][k]
    assert [x,y,w,h]==[int(r[m]) for m in ['x','y','width','height']]
    assert img[k].shape==(h,w,3)
    for tile in ([k,'gap'] if k=='J008' else [k]):
        a,b,c,d=four['tile'] if k=='J015' else ui['tiles'][tile]
        im=np.asarray(Image.open('evidence/native/'+tile+'-detail.png'))
        assert np.array_equal(im,img[k][b-y:b-y+d,a-x:a-x+c])

for r in read('native-profiles'):
    row=int(r['row'])
    band='RGB'.index(r['band'])
    # Original crop starts at 2398,688. Recount every value from its row.
    line=img['J008'][row-688,177:198,band]
    assert list(line)==[int(r['x'+str(x)]) for x in range(2575,2596)]
    a,b=[int(r[m])-2575 for m in ['left','right']]
    assert 2<=a<9 and 10<=b<20 and a<10<b
    assert line[a]==max(line[2:9]) and line[b]==max(line[10:20])
    assert all(line[i]==max(line[i-1:i+2]) for i in [a,b])
    low=min(line[a:b+1])
    assert int(r['depth'])==min(line[a],line[b])-low >= [35,37,38][band]
    assert line[int(r['trough'])-2575]==low
    j=int((row+.5)/4.5)
    assert j==int(r['reduced_row']) and 191<=j<=193
    if band==1:
        assert ui['profiles'][row-859]==[j,a,b,line.tolist()]
        # Also recover both peaks without splitting the scan at the old column.
        p=[t for t in range(1,20) if line[t-1]<line[t]>=line[t+1]]
        assert sorted(sorted(p,key=lambda t:-line[t])[:2])==[a,b]
small=np.array(Image.open('evidence/paths/J008.jpg'))
for r in read('native-resize'):
    y=int(r['row'])
    a,b,c=[int(r['pre'+str(i)]) for i in range(573,576)]
    assert (b<min(a,c))==(191<=y<=193)
    assert [int(r['jpeg'+str(i)]) for i in range(573,576)]==small[y,573:576,1].tolist()

# Recompute every local peak with explicit kernels and a pixel-by-pixel test.
spots=[]
for k,box in zip(ids,[(1983,1627,28,24),(427,1787,34,35),(2609,893,28,36)]):
    x,y,w,h=box
    u,v=ui['context'][k][:2]
    for ch,s in [('G',t) for t in [0,.5,.85,1,1.25,1.5,2]]+[('R',.85),('B',.85)]:
        src=img[k][:,:,'RGB'.index(ch)].astype(float)
        if s:
            radius=int(4*s+.5)
            weight=np.exp(-np.arange(-radius,radius+1)**2/(2*s*s))
            weight/=np.sum(weight)
            src=cv.sepFilter2D(src,-1,weight,weight)
        found=[]
        for j in range(y-v,y-v+h):
            for i in range(x-u,x-u+w):
                a=src[j,i]
                if a>=40 and a==np.max(src[j-2:j+3,i-2:i+3]) and a-np.min(src[j-4:j+5,i-4:i+5])>10:
                    found.append((i+u,j+v))
        reported=[(int(r['x']),int(r['y'])) for r in read('native-peaks')
                  if r['image']==k and r['channel']==ch and float(r['sigma'])==s]
        assert found==reported,(k,ch,s,found,reported)
        if ch=='G' and s==.85:
            spots.append(found)

cams={}
for row in read('three-cameras'):
    cams.setdefault(row['fit'],{})[row['image']]=np.array(list(row.values())[2:],float).reshape(3,4)
planes={r['fit']:np.array([float(r[k]) for k in 'abc']) for r in read('relief-planes')
        if r['group']=='near' and r['omitted']=='none'}
def errors(fit,coords):
    P=np.stack([cams[fit][i] for i in ids])
    Q=P[:,:,:3]+P[:,:,3:]*planes[fit]
    pts=(np.array(coords)+.5)/4.5-.5
    out=[]
    for A in [Q,P]:
        M=(A[:,:2]-A[:,2:]*pts[:,:,None]).reshape(6,-1)
        x=np.linalg.svd(M)[2][-1]
        def loss(z):
            q=A@np.r_[z,1.]
            return (q[:,:2]/q[:,2:]-pts).ravel()
        sol=least_squares(loss,x[:-1]/x[-1],method='lm')
        out.append(np.linalg.norm(sol.fun.reshape(3,2),axis=1))
    return np.array(out)

limit=max(float(r['worst']) for r in read('relief-checks') if r['fit']=='repeat' and r['group']=='near')
good=[]
for r,idx in zip(read('native-triples'),product(*[range(len(p)) for p in spots]),strict=True):
    assert idx==tuple(int(r[x]) for x in ['i110','i111','i114'])
    coords=[s[i] for s,i in zip(spots,idx)]
    e=errors('repeat',coords)
    near(e,np.array([[float(r[t+j]) for j in ['110','111','114']] for t in ['plane','free']]))
    near(e.max(axis=1),[float(r[t+'_max']) for t in ['plane','free']])
    if e[0].max()<=limit:
        good.append(idx)
    if r['tag']:
        j='ABC'.index(r['tag'])
        near(ui['choices'][j],coords)
        near(ui['errors'][j],e[0].max(),.000051)
assert len(good)==ui['passed']==12
pairs=[i+j for i,j in product(good,repeat=2) if all(a[l][1]<a[m][1] for a,l,m in zip(spots,i,j))]
assert pairs==[tuple(map(int,r.values())) for r in read('native-pairs')]
assert len(pairs)==ui['pairs']==10
for r in read('native-fits'):
    e=errors(r['fit'],ui['choices']['ABC'.index(r['tag'])])
    near(e.max(axis=1),[float(r[t+'_max']) for t in ['plane','free']])

points=[]
for r in read('native-fourth'):
    ms=[m for m in read('native-matches') if all(m[k]==r[k] for k in ['scale114','scale112','cutoff'])]
    kept=[m for m in ms if int(m['kept'])]
    assert len(ms)==int(r['pairs']) and len(kept)==int(r['kept'])
    if not kept:
        assert len(ms)==3 and not r['x112']
        continue
    a,b=np.split(np.array([[float(m[k]) for k in ['x114','y114','x112','y112']] for m in kept]),2,axis=1)
    H=np.array(list(r.values())[-9:],float).reshape(3,3)
    def project(p):
        q=H@np.r_[p,1]
        return q[:2]/q[2]
    near(max(np.linalg.norm(project(s)-t) for s,t in zip(a,b)),float(r['max_error']))
    mid=np.array([2584.75,865.75])
    near(min(np.linalg.norm(a-mid,axis=1)),float(r['closest']))
    within=np.max(ConvexHull(a).equations@np.r_[mid,1])<=0
    assert within==(float(r['hull_signed'])>=0)
    q=project(mid)
    span=np.linalg.norm(project(mid+[0,6.75])-project(mid-[0,6.75]))
    near([*q,span],[float(r[k]) for k in ['x112','y112','three_row_span']])
    assert img['J015'][round(q[1])-1151,round(q[0])-130,1]==int(r['green'])
    points.append([*q,span,float(r['hull_signed'])])
near(points,four['points'],.000051)
p=np.array(points)
near(max(pdist(p[:,:2])),68.24,.005)
near(max(pdist(p[p[:,3]>=0,:2])),4.45,.005)
print('Verified crops, all native profiles and peaks, 300 triples, 10 pairs and nine direct photo 112 fits')
