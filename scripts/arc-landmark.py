"""Native image readings on the exterior of P10. Coordinates use p10 crops."""
import csv
import hashlib
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from scipy.optimize import least_squares
from five import m, project

out = Path('evidence/arc-landmark')
out.mkdir(exist_ok=True)
offset = {r['view']:np.array(m['bounds'][r['view']][:2]) - [int(r['x0']),int(r['y0'])]
          for r in csv.DictReader(open('evidence/p10/sources.csv')) if r['view'] in m['bounds']}
for row in csv.DictReader(open('evidence/p10/sources.csv')):
    if row['view'] in ['J007','J008','J012','J014','J015']:
        path=Path('evidence/p10')/(row['view']+'.png')
        assert hashlib.sha256(path.read_bytes()).hexdigest()==row['sha256']
arc = np.array(json.load(open('evidence/lip-top/model.json'))['gradient']['xyz'])
def uv(n, points):
    return project(n, points) + offset[n]

views = ['J007','J012','J015']
readings = {
    'dash': [[229,93],[154,58],[124,84]],
    'spot': [[246,112],[165,70],[134,103]],
    'streak_start': [[188,77],[132,48],[100,72]],
}
def fit(obs):
    def difference(X):
        return np.array([uv(n,X)-p for n,p in obs.items()]).ravel()
    result = least_squares(difference, arc[30])
    return result.x, result.fun.reshape(-1,2)

for tag, points in readings.items():
    obs = dict(zip(views, points))
    X, delta = fit(obs)
    print(tag,X,np.round(delta,1))
    for n in views:
        y,_ = fit({k:p for k,p in obs.items() if k != n})
        print(n,'omit',np.round(uv(n,y)-obs[n],2))
    for n in ['J008','J014']:
        print(n,uv(n,X))

def save(name, columns, rows):
    with (out/(name+'.csv')).open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(columns.split())
        w.writerows(rows)

rows = []
for tag, points in readings.items():
    obs=dict(zip(views, points))
    X,_=fit(obs)
    for n in views + ['J014','J008']:
        pred=uv(n,X)
        other,_=fit({k:p for k,p in obs.items() if k!=n})
        held=uv(n,other)
        err=np.linalg.norm(held-obs[n]) if n in views else ''
        rows.append([tag,n,*obs.get(n,['','']),*X,*pred,*held,err])
save('readings','tag view x y world_x world_y world_z u v held_u held_v held_miss',rows)

def image(n):
    return cv.imread('evidence/p10/'+n+'.png')

for n in views+['J014','J008']:
    scale=5
    a=cv.resize(image(n),None,fx=scale,fy=scale,interpolation=cv.INTER_NEAREST)
    b=a.copy()
    for tag,colour in zip(readings,[(10,180,255),(220,200,10),(140,240,90)]):
        row=next(r for r in rows if r[0]==tag and r[1]==n)
        p=row[2:4] if n in views else row[7:9]
        xy=np.round((np.array(p)+.5)*scale-.5).astype(int)
        cv.circle(b,xy,19,colour,2,cv.LINE_AA)
    cv.imwrite(str(out/(n+'.png')),np.hstack([a,b]))

# Contrast-weighted centre in a fixed circular aperture. Estimate the
# background by the aperture median. Report variation in aperture size.
def centroid(n, initial, sign, radius):
    gray=cv.cvtColor(image(n),cv.COLOR_BGR2GRAY).astype(float)
    xx,yy=np.meshgrid(np.arange(gray.shape[1]),np.arange(gray.shape[0]))
    mask=(xx-initial[0])**2+(yy-initial[1])**2<=radius**2
    L=gray[mask]
    w=np.maximum(sign*(L-np.median(L)),0)**2
    return np.average(np.c_[xx[mask],yy[mask]],weights=w,axis=0)

fine=[]
for tag, points in readings.items():
    for radius in [3,4,5,6]:
        obs={n:centroid(n,p,1 if tag=='streak_start' else -1,radius) for n,p in zip(views,points)}
        X,res=fit(obs)
        errors=[]
        for n in views:
            held,_=fit({k:p for k,p in obs.items() if k!=n})
            errors.append(np.linalg.norm(uv(n,held)-obs[n]))
        print(tag,radius,np.round(X,4),np.round(uv('J014',X),1),np.round(uv('J008',X),1),np.round(errors,1))
        fine.append([tag,radius,*np.ravel(list(obs.values())),*X,*uv('J014',X),*uv('J008',X),*errors])
save('refine','tag radius x7 y7 x12 y12 x15 y15 X Y Z x14 y14 x8 y8 miss7 miss12 miss15',fine)

from five import offsets, surface
viewer=json.load(open('evidence/five/viewer.json'))
ray=np.array(viewer['rays']['0'])[24:39]
Z=np.array(json.load(open('evidence/five/joint.json'))['0'][0])
E=ray[:,0]+(ray[:,1]-ray[:,0])*Z[:,None]
local=[]
checks=[]
for tag,radius,*values in fine:
    X=np.array(values[6:9])
    p=np.array(values[:2])
    j=np.argmin(np.linalg.norm(uv('J007',E)-p,axis=1))
    plane,margin=surface(X[None])[0]
    s=np.linalg.norm(uv('J007',E)[j]-p)
    local.append([tag,radius,j+24,s,X[2],Z[j],plane,margin,X[2]-plane,X[2]-Z[j]])
    if radius!=4:continue
    for n in ['J014','J008']:
        img=cv.cvtColor(image(n),cv.COLOR_BGR2GRAY).astype(float)
        sign=1 if tag=='streak_start' else -1
        for name,shift in (offsets() if n=='J008' else [('nominal',np.zeros(2))]):
            q=uv(n,X)+shift
            x0,y0=np.rint(q).astype(int)
            raw=img[y0,x0]
            near=img[y0-3:y0+4,x0-3:x0+4]
            y,x=np.unravel_index(np.argmax(sign*near),near.shape)
            # A dark dot needs darker pixels than its surroundings on all sides.
            def prominence(x,y):
                return min(sign*(img[y,x]-img[y+dy,x+dx]) for dx,dy in [(3,0),(-3,0),(0,3),(0,-3),(2,2),(-2,-2),(2,-2),(-2,2)])
            prom,px,py=max((prominence(x0+a,y0+b),x0+a,y0+b) for a in range(-2,3) for b in range(-2,3))
            trace=uv(n,E)+shift
            t=np.gradient(trace,axis=0)[:,::-1]*[1,-1]
            normal=t/np.linalg.norm(t,axis=1,keepdims=True)
            k=np.argmin(np.linalg.norm(trace-q,axis=1))
            clearance=(q-trace[k])@normal[k]
            checks.append([tag,n,name,*q,raw,np.median(near),near[y,x],x+x0-3,y+y0-3,prom,px,py,clearance])
save('geometry','tag radius station distance z rim_z local_z support_margin above_local above_rim',local)
save('checks','tag view shift u v value median extreme extreme_x extreme_y prominence px py rim_clearance',checks)

# Compare J014 isolation to nearby locations on the exterior side and
# other depths of the same sightline, with no adjustment to the dot.
from five import layers
nodes={r[0]:np.array(r[8:11]) for r in fine if r[1]==4}
def read(n,P):
    a=cv.cvtColor(image(n),cv.COLOR_BGR2GRAY).astype(np.float32)
    shape=P.shape[:-1]
    return cv.remap(a,P.reshape(-1,1,2).astype(np.float32),None,cv.INTER_LINEAR).reshape(shape)

def isolation(q):
    rings=np.array([(3,0),(-3,0),(0,3),(0,-3),(2,2),(-2,-2),(2,-2),(-2,2)])
    return read('J014',q[...,None,:]+rings).min(-1)-read('J014',q)
q0=uv('J014',nodes['spot'])
qbase=np.rint(q0)
a,b=np.mgrid[-20:21,-20:21]
test=np.stack([a,b],axis=-1)+qbase
# Nearest estimated rim sample, tangent and exterior normal
trace=uv('J014',E)
T=np.gradient(trace,axis=0)
N=T[:,::-1]*[1,-1]
N=N/np.linalg.norm(N,axis=1,keepdims=True)
which=np.linalg.norm(test[:,:,None]-trace,axis=-1).argmin(-1)
clear=((test-trace[which])*N[which]).sum(-1)
mask=(clear>3)&(np.hypot(a,b)>3)&(np.hypot(a,b)<=20)
v=isolation(test)
print('isolation controls',mask.sum(),(v[mask]>=isolation(qbase)).sum(),np.max(v[mask]),isolation(qbase))
save('controls','x y isolation',np.c_[test[mask],v[mask]])
z=np.arange(-100,501)*.001
depthpath=uv('J014',layers(nodes['spot'][None],z)[0])
v=isolation(depthpath)
print('ray',z[v.argmax()],v.max(),v[abs(z-nodes['spot'][2])>.05].max())
save('alternatives','z x y isolation',np.c_[z,depthpath,v])
# Sample halfway from the dash to the spot, with adjacent flanks.
def line_response(n,points,sign):
    p=uv(n,points)
    t=np.gradient(p,axis=0)[:,::-1]*[1,-1]
    t/=np.linalg.norm(t,axis=1,keepdims=True)
    flank=read(n,p[:,None]+np.array([-3,0,3])[None,:,None]*t[:,None])
    return np.min(sign*(flank[:,1:2]-flank[:,[0,2]]),axis=1)
rows=[]
u=np.arange(11)/10
for n in views+['J014']:
    points=nodes['dash']*(1-u[:,None])+nodes['spot']*u[:,None]
    response=line_response(n,points,-1)
    print(n,'dark',np.round(response,1))
    rows.extend([[n,f,*p,k] for f,p,k in zip(u,uv(n,points),response)])
save('bridge','view fraction u v darker_than_both',rows)

from five import eye, t
def ray7(points):
    v=(points+[1751,1435]-[2303.5,1295.5])/t['f']
    h=v.copy()
    for _ in range(8):
        h=v/(1+t['k']*(h*h).sum(-1,keepdims=True))
    a=np.array(t['camera']['J007'])[:,:3]@np.array(t['basis'])
    direction=np.c_[h,np.ones(len(h))]@np.linalg.inv(a).T
    return direction/direction[:,2:]
# Test the apparent J007 streak by projecting the same sequence of
# rays to adjacent heights. Check peak brightness across the streak.
x=np.arange(198,256,4)
y=np.rint(77+.15*(x-188))
Q=np.c_[x,y]
j=read('J007',Q[:,None]+np.c_[np.zeros(7),np.arange(-3,4)])
Q[:,1]+=j.argmax(1)-3
z=np.arange(0,321)*.001
P=eye+ray7(Q)[:,None,:]*(z[None,:,None]-eye[2])
assert np.allclose(uv('J007',P),Q[:,None])
scores=[]
for n in views+['J014']:
    # Use the smooth trend of the apparent streak for the across-line direction.
    p=uv(n,P)
    d=(p[-1]-p[0])[:,::-1]*[1,-1]
    d/=np.linalg.norm(d,axis=1,keepdims=True)
    score=read(n,p)-np.maximum(read(n,p-3*d),read(n,p+3*d))
    scores.append(score)
scores=np.array(scores)
k=scores[1:].min(0).argmax(1)
for j in range(len(x)):
    print(Q[j],np.round(z[k[j]],3),np.round(scores[:,j,k[j]],1),z[scores[1:,j].argmax(1)])
save('streak','x7 y7 height J007 J012 J015 J014 best12 best15 best14',
    [[*Q[j],z[k[j]],*scores[:,j,k[j]],*z[scores[1:,j].argmax(1)]] for j in range(len(x))])

# Finite perturbation tests. Each training view has its own translational
# registration offset. The corners are stress cases, not a probability law.
from itertools import product
stress=[]
summaries=[]
for tag in ['dash','spot','streak_start']:
    observed = np.array({'dash':[89,73],'spot':[92,86],'streak_start':[79,64]}[tag])
    u8=uv('J008',E)
    normal=np.gradient(u8,axis=0)[:,::-1]*[1,-1]
    normal=normal/np.linalg.norm(normal,axis=1,keepdims=True)
    for size in [0,1,2]:
        variants=[]
        for r in fine:
            if r[0]!=tag or (size!=0 and r[1]!=4):
                continue
            for delta in product([-size,size] if size else [0],repeat=6):
                obs=np.array(r[2:8])+delta
                X,_=fit(dict(zip(views,obs.reshape(-1,2))))
                q=uv('J014',X)
                p=uv('J008',X)
                k=np.linalg.norm(p-u8,axis=1).argmin()
                clearance=(p-u8[k])@normal[k]
                miss=np.linalg.norm(q-observed)
                stress.append([tag,r[1],size,*delta,*X,*q,*p,miss,clearance])
                variants.append([X[2],miss,clearance])
        values=np.array(variants)
        result=np.ravel(np.stack([values.min(0),values.max(0)],axis=1))
        summaries.append([tag,size,len(values),*result])
        print(tag,size,np.round(result,3))
save('perturb','tag radius size dx7 dy7 dx12 dy12 dx15 dy15 X Y Z x14 y14 x8 y8 miss14 clearance8',stress)
save('ranges','tag size count z_min z_max miss14_min miss14_max clearance8_min clearance8_max',summaries)
