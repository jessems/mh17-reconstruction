"""Separate J014 candidate edges and transfer both on the J007 rays."""
from five import arc, sweep, ims, base
from pathlib import Path
import csv,json
import numpy as np
import cv2 as cv

dest=Path("evidence/peak-test")
dest.mkdir(exist_ok=True)
P=np.array(json.load(open("evidence/lip-top/model.json"))["gradient"]["xyz"])[24:39]
assert np.allclose(P[:9],arc)
arc=P
z=np.arange(-100,801)*.001
i=np.arange(len(arc))
rows=[]
signs={'J014':-1, 'J012':1, 'J015':-1}
for sigma in [.8,1.3,2]:
    sweeps={n:sweep(n,arc,z,np.zeros(2),sigma,sgn) for n,sgn in signs.items()}
    C=sweeps['J014'][0]
    branches=[]
    for region in [(z>=.1)&(z<.33),(z>=.33)&(z<.60),(z>=.33)&(z<.80)]:
        branches.append(np.where(region,C,-np.inf).argmax(1))
    print(sigma,z[branches[1]], C[i,branches[0]]>C[i,branches[1]])
    for n,(strength,uv) in sweeps.items():
        coords=[]
        for tag,k in zip(['right','left','wide'],branches):
            a=strength[i,k]
            b=uv[i,k]
            coords.append(b)
            print(n,tag,"median", np.median(a),"abs",np.median(abs(a)), "pos>40",sum(a>40),"median heights", np.median(z[k]))
            for j in i:
                rows.append([sigma,24+j,n,tag,z[k[j]],*b[j],a[j],strength[j].max(),z[strength[j].argmax()]])
        if sigma==1.3:
            print('separation',np.median(np.linalg.norm(coords[0]-coords[1],axis=1)))
            cx,cy=np.round(np.mean(coords,axis=(0,1))).astype(int)
            x,y=(60,97) if n=='J014' else (cx-35,cy-35)
            patch=cv.imread(str(base/(n+'.png')))[y:y+70,x:x+70]
            scale=8
            zoom=cv.resize(patch,None,fx=scale,fy=scale,interpolation=cv.INTER_NEAREST)
            overlay=zoom.copy()
            for path,colour in zip(coords,[(20,208,253),(245,211,32)]):
                pts=np.round((path-[x,y]+.5)*scale-.5).astype(np.int32)
                cv.polylines(overlay,[pts],False,colour,2,cv.LINE_AA)
                for point in pts:
                    cv.circle(overlay,point,3,colour,-1,cv.LINE_AA)
            cv.imwrite(str(dest/(n+'.png')),np.hstack([zoom,overlay]))
with (dest/'branches.csv').open('w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('sigma station view branch depth u v signed_contrast strongest best_depth'.split())
    w.writerows(rows)
