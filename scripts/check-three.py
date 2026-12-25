"""Independent reprojection and optimal two-image correction checks."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image

def rows(tab):
    with open('three-'+tab+'.csv') as f:
        return list(csv.DictReader(f))

def data(name):
    return json.loads(Path('src',name+'.json').read_text())

def near(a,b,tol=1e-6):
    np.testing.assert_allclose(a,b,atol=tol,rtol=0)

def proj(P,X):
    z=P@X
    return z[:2]/z[2]

def correction(A,B):
    # Find the fundamental matrix directly from two fitted cameras.
    e=B@np.linalg.svd(A)[2][-1]
    S=np.array([[0,-e[2],e[1]],[e[2],0,-e[0]],[-e[1],e[0],0]])
    F=S@B@np.linalg.pinv(A)
    return F/np.linalg.norm(F)

def test(key,j,p,q):
    i,k=[v for v in ids if v!=j]
    A,B,C=[cams[key,v] for v in (i,k,j)]
    a,b=cv.correctMatches(pair[key,j],np.array([[p]],float),np.array([[q]],float))
    X=cv.triangulatePoints(A,B,a.reshape(2,1),b.reshape(2,1)).ravel()
    return proj(C,X),max(np.linalg.norm(a-p),np.linalg.norm(b-q))

ui=data('three')
ids=list(ui)
assert ids==['J012','J007','J008']
cams={(r['fit'],r['image']):np.array(list(r.values())[2:],float).reshape(3,4) for r in rows('cameras')}
pair={(key,j):correction(*[cams[key,i] for i in ids if i!=j]) for key,j in cams}
streak=data('streak')
accepted=defaultdict(list)
for r in rows('detections'):
    pts=np.array(list(r.values())[1:7],float).reshape(3,2)
    for k,p in zip(ids,pts):
        x,y,w,h=streak[k]['tile']
        assert not (x<=p[0]<=x+w and y<=p[1]<=y+h)
        assert np.linalg.norm(np.asarray(ui[k]['controls'])-p,axis=1).min()>12
    if int(r['kept']):
        accepted[tuple(pts[:2].ravel())].append(pts[2])
    assert (float(r['initial_miss_px'])<=20)==bool(int(r['kept']))
assert len(accepted)==92
for r in rows('training'):
    a=np.array(list(r.values())[1:],float)
    if r['fit']=='repeat':
        obs=accepted[tuple(a[:4])]
        assert len(obs)>=2
        near(a[4:6],np.median(obs,axis=0))
    for i,k in enumerate(ids):
        near(np.linalg.norm(proj(cams[r['fit'],k],a[6:10])-a[2*i:2*i+2]),a[10+i])

checks={(r['fit'],r['image'],r['feature']):np.array(list(r.values())[3:],float) for r in rows('checks')}
deltas=[]
for (key,j,name),entry in checks.items():
    given=[checks[key,i,name][:2] for i in ids if i!=j]
    pred,err=test(key,j,*given)
    deltas.append(np.linalg.norm(entry[2:4]-pred))
    near(entry[5],err,1e-4)
    near(np.linalg.norm(entry[:2]-entry[2:4]),entry[4])
    near(proj(cams[key,j],entry[6:]),entry[2:4])
assert max(deltas)<1e-4
for k in ids:
    for mode,name in [('first','main_first'),('last','main_last'),('weak','p15_last'),('extra','extra_114')]:
        near(ui[k][mode],checks['repeat',k,name][:6])
    near(ui[k]['maxCheck'],max(a[4] for (key,j,n),a in checks.items() if key=='repeat' and j==k and '_' not in n))

for r in rows('shifts'):
    a=np.array(list(r.values())[1:],float)
    p,q=[checks['repeat',i,'main_'+r['part']][:2] for i in [ids[0],ids[2]]]
    v,err=test('repeat','J007',p+a[:2],q+a[2:4])
    near([*v,err],a[4:7],1e-4)
    for offset,group in [(7,'main'),(8,'p15')]:
        near(np.linalg.norm(v-checks['repeat','J007',group+'_'+r['part']][:2]),a[offset],1e-4)

groups=defaultdict(int)
for r in rows('triples'):
    a=np.array(list(r.values())[2:],float)
    v,err=test(r['fit'],'J007',a[:2],a[4:6])
    dist=np.linalg.norm(v-a[2:4])
    near([*v,err,dist],a[6:10],1e-4)
    assert int(r['within_both'])==(err<=a[10] and dist<=a[11])
    groups[r['fit'],r['block']]+=int(r['within_both'])
assert groups['repeat','upper']==55 and groups['repeat','lower']==0
p15=defaultdict(list)
for r in csv.DictReader(open('streak-peaks.csv')):
    if r['trace']=='ridge' and r['setting']=='p15':
        p15[r['image']].append([int(r['x']),int(r['y'])])
for r in rows('lines'):
    key,j,s=r['fit'],r['image'],r['selection']
    coeff=np.array(list(r.values())[3:6],float)
    planes=[]
    for k in ids:
        kind='warm' if s=='warm' or (s=='mixed' and k=='J007') else 'ridge'
        pts=np.array(p15[k] if s=='p15' else streak[k][kind]['points'])
        if k!=j:
            x,y=pts.T
            slope=(x-x.mean())@(y-y.mean())/((y-y.mean())@(y-y.mean()))
            planes.append(np.array([1,-slope,slope*y.mean()-x.mean()])@cams[key,k])
        else:
            d=np.abs(pts@coeff[:2]+coeff[2])
            near([d.max(),np.sqrt((d*d).mean())],[float(r['max_px']),float(r['rms_px'])])
    # The held-out line must back-project into the same pencil of planes.
    planes.append(coeff@cams[key,j])
    sv=np.linalg.svd(planes,compute_uv=False)
    assert sv[-1]/sv[0]<1e-9
images={k:np.array(Image.open('evidence/paths/'+k+'.jpg'),int) for k in ids}
for r in rows('extension'):
    y,x=int(r['row']),int(r['sample_x'])
    near(images[r['image']][y,x-2:x+3,1],np.array(list(r.values())[5:10],int))
print(f'Validated cameras, controls, endpoint tests, 992 combinations and lines. Largest optimal point difference {max(deltas):.8f} px.')
