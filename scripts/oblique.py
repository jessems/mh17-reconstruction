"""Test the original right windscreen guides at a new oblique angle.
Run at project root after abc04-pose.py with NumPy, OpenCV and SciPy.
"""
from pathlib import Path
import csv, json, itertools, hashlib
import numpy as np
import cv2 as cv
from scipy.optimize import least_squares

def load(file):
    return json.loads(Path(file).read_text())

out=Path('evidence/abc04')
pose=load(out/'pose.json')
A=Path('evidence/aircraft')
model=load('evidence/cockpit-state/model.json')
C=load(A/'cameras.json')['nose']
C['ABC04']=pose['camera']
assert hashlib.sha256((A/'ABC04.jpg').read_bytes()).hexdigest()=='467cc297f8b88351c82e7b78f50496e14052cd0bbb0e4132d39245abad1f8787'
picks={**model['windows'],**load('src/oblique.json')}
picks['H16']={k:(np.array(v)/2.88).tolist() for k,v in picks.pop('X16').items()}
views=['H12','H16','ABC04']
old=np.array(model['guides']['right'])
def project(cam,X):
    c=C[cam]
    assert c['k']==0
    p=np.array(c['M'])@np.r_[X,1.]
    assert p[2]>0
    return c['focal']*p[:2]/p[2]+np.array(c['size'])/2

def measure(view,i):
    return picks[view]['rightFrame'][i]

def fit(i,photos,shift=None):
    def residual(x):
        return np.concatenate([project(k,x)-measure(k,i)-(shift if k=='ABC04' and shift is not None else 0.) for k in photos])
    return least_squares(residual,old[i]).x
def errors(target,points):
    return [np.linalg.norm(project(target,points[i])-xy) if xy else None for i,xy in enumerate(picks[target]['rightFrame'])]
def table(file,head,rows):
    with (out/file).open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(head.split())
        w.writerows(rows)

new=np.array([fit(i,views) for i in range(4)])
items=[]
for label,points in [('prior',old),('three',new)]:
    for target in views+['D590']:
        for i,err in enumerate(errors(target,points)):
            if err is None:continue
            items.append([label,target,i,int(target in views and (label=='three' or target!='ABC04')),*points[i],*project(target,points[i]),*measure(target,i),err])
table('window-guides.csv','fit camera corner used_in_fit X Y Z predicted_x predicted_y pick_x pick_y miss_px',items)

# Four corners transfer the earlier outlines. No gap vertices enter the map.
def warp(p,q,xy):
    H=cv.getPerspectiveTransform(np.float32(p),np.float32(q))
    return cv.perspectiveTransform(np.float32([xy]),H)[0]
def rect(name,frame=None):
    v=picks[name]
    p=warp(v['rightFrame'] if frame is None else frame,[[0,0],[600,0],[600,400],[0,400]],v['rightGap'])
    return cv.fillPoly(np.zeros((400,600),np.uint8),[np.rint(p).astype('int32')],1)
def iou(u,v):
    return (u&v).sum()/(u|v).sum()
masks={n:rect(n) for n in views}
assert abs(iou(masks['H12'],masks['H16'])-.738896)<1e-5
b=picks['ABC04']
def area(p):
    return cv.contourArea(np.float32(p))
nominal=area(b['rightGap'])/area(b['rightFrame'])
trans={n:warp(picks[n]['rightFrame'],b['rightFrame'],picks[n]['rightGap']).tolist() for n in views[:2]}
base=errors('D590',old)
trial=errors('D590',new)
use=[i for i,x in enumerate(base) if x is not None]
sensitivity=[]
for i in range(4):
    for dx,dy in itertools.product([-3,0,3],repeat=2):
        frame=np.array(b['rightFrame'])
        frame[i]+=[dx,dy]
        mask=rect('ABC04',frame)
        x=new.copy()
        x[i]=fit(i,views,[dx,dy])
        e=errors('D590',x)
        sensitivity.append([i,dx,dy,iou(mask,masks['H12']),iou(mask,masks['H16']),*[e[j] for j in use],np.median([e[j] for j in use])])
table('window-perturb.csv','corner dx dy iou_H12 iou_H16 D590_0 D590_1 D590_3 D590_median',sensitivity)
rows=[]
for k in views:
    u=picks[k]
    rows.append([k,area(u['rightGap'])/area(u['rightFrame']),masks[k].mean(),*[iou(masks[k],masks[n]) for n in views]])
table('window-overlap.csv','photo projected_fraction normalized_fraction iou_H12 iou_H16 iou_ABC04',rows)
result=dict(before=base,after=trial,check=errors('ABC04',old),right=new.tolist(),photo=b,transferred=trans,
            frameD590=picks['D590']['rightFrame'],projections={k:[[project(k,x).tolist() for x in points] for points in [old,new]] for k in ['D590','ABC04']},
            overlap={k:iou(masks['ABC04'],masks[k]) for k in views[:2]},fraction=nominal)
(out/'window.json').write_text(json.dumps(result,indent=2)+'\n')
print(rows)
print('ABC04 old errors',result['check'],'D590',base,trial)
print('envelope',np.min(sensitivity,axis=0),np.max(sensitivity,axis=0))

# Check the influence of the inspection camera and of the initial window region.
import runpy
solver=runpy.run_path('scripts/abc04-pose.py')
rows=list(csv.DictReader((out/'pose-matches.csv').open()))
tracks=[solver['points'][int(r['sample'])-1] for r in rows]
X=np.array([r[1:4] for r in tracks])
uv=np.array([[float(r['x']),float(r['y'])] for r in rows])
keep=np.array([all(o[0]!='D590' for o in r[-1]) for r in tracks])
keep &= ~((uv[:,0]>=760)&(uv[:,0]<=1040)&(uv[:,1]>=110)&(uv[:,1]<=242))
q=solver['fit'](X[keep],uv[keep])
variants={'main':pose['camera'],'exclude_D590_and_window':solver['camera'](q),
          'exclude_H18':pose['noH18']['camera'],**{'fold_'+str(r['fold']):r['camera'] for r in pose['folds']}}
robust=[]
for tag,cam in variants.items():
    C['ABC04']=cam
    refit=[fit(i,views) for i in range(4)]
    err=errors('D590',refit)
    robust.append([tag,cam['focal'],*[err[i] for i in use],np.median([err[i] for i in use])])
C['ABC04']=pose['camera']
table('window-cameras.csv','setting focal_px D590_0 D590_1 D590_3 D590_median',robust)
print('excluded D590 and window, candidates left',keep.sum())
print(robust[1])
def ray(cam,x):
    m=np.array(C[cam]['M'])
    v=x+m[:,:3].T@m[:,3]
    return v/np.linalg.norm(v)
def angle(a,b):
    return np.degrees(np.arccos(np.clip(a@b,-1,1)))
table('window-parallax.csv','corner H12_H16_deg H12_ABC04_deg H16_ABC04_deg',
      [[i,*[angle(ray(a,x),ray(b,x)) for a,b in itertools.combinations(views,2)]] for i,x in enumerate(new)])

# Display crops only. Coordinates in the model always refer to the source rasters.
import base64
photos={}
for k,photo,box,scale in [('inside','NOS01',[762,145,999,285],.82),('abcFrame','ABC04',[762,132,1030,232],1),
                          ('d590Frame','D590',[618,325,1224,632],.60),
                          ('abcPlate','ABC04',[1095,271,1233,419],1),
                          ('d609Plate','D609',[731,110,990,398],.62)]:
    l,t,r,b=box
    src=cv.imread(str(Path('evidence/nos-front/NOS01.webp') if photo=='NOS01' else A/(photo+'.jpg')))[t:b,l:r]
    assert src.shape[:2]==(b-t,r-l)
    if scale!=1:src=cv.resize(src,None,fx=scale,fy=scale,interpolation=cv.INTER_AREA)
    ok,buf=cv.imencode('.webp',src,[cv.IMWRITE_WEBP_QUALITY,56 if scale==1 else 35])
    assert ok
    photos[k]=dict(box=box,uri=base64.b64encode(buf).decode())
(out/'window-preview.json').write_text(json.dumps(photos,separators=(',',':'))+'\n')
