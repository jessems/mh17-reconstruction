"""Three-photo projective check. No aircraft geometry, external poses or trajectory inputs."""
from collections import defaultdict
from hashlib import sha256
from itertools import product
from pathlib import Path
import csv
import json

import cv2 as cv
import numpy as np
from PIL import Image
from scipy.optimize import least_squares

cv.setNumThreads(2)
cv.setRNGSeed(15)
ids=['J012','J007','J008']  # 110, 111, 114
base=Path('evidence/paths')
centre=np.array([512.,288.])
T=np.array([[1/400,0,-512/400],[0,1/400,-288/400],[0,0,1.]])
U=np.linalg.inv(T)
scales=[1,1.25,1.5,1.75,2]


def read(name):
    return json.loads(Path('src',name+'.json').read_text())


def save(name,columns,values):
    with open('three-'+name+'.csv','w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(columns.split())
        w.writerows(values)


views=read('streak')
grids=read('path-readings')['grids']
other=read('row-readings')
grids['J008']=other['J008']
inventory={r['id']:r for r in csv.DictReader((base/'inventory.csv').open())}
for k in ids:
    assert sha256((base/(k+'.jpg')).read_bytes()).hexdigest()==inventory[k]['sha256']


def landmarks(k):
    g=grids[k]
    return [*g['marks'][1:],g.get('upper') or other['upper'][k],g['rows'][0][1],
            *g['rows'][1],*g['rows'][2],g['rows'][3][0]]


controls=np.array([landmarks(k) for k in ids],float)
labels=['middle','right','above','R1','L2','R2','L3','R3','L4']


def features(i,scale):
    # Stretch the side view only while searching for feature correspondences.
    img=cv.imread(str(base/(ids[i]+'.jpg')),0)
    if scale!=1:
        img=cv.warpAffine(img,np.array([[scale,0.,0.],[0.,1.,0.]]),(int(scale*1024),576))
    kp,d=cv.SIFT_create(contrastThreshold=.018).detectAndCompute(img,None)
    p=np.array([a.pt for a in kp],np.float64)
    p[:,0]/=scale
    return p,np.sqrt(d/d.sum(1,keepdims=True))


def match(a,b,i,j):
    p,d=a
    q,e=b
    used=set()
    pairs=[]
    for m,n in sorted(cv.BFMatcher().knnMatch(d,e,k=2),key=lambda pair:pair[0].distance/(pair[1].distance+1e-8)):
        pair=p[m.queryIdx],q[m.trainIdx]
        keys=[(s,*u.round().astype(int)) for s,u in enumerate(pair)]
        if m.distance<.78*n.distance and not used.intersection(keys):
            used.update(keys)
            pairs.append(np.hstack(pair))
    z=np.array(pairs)
    keep=np.ones(len(z),bool)
    for points,k in [(z[:,:2],i),(z[:,2:],j)]:
        x,y,w,h=views[ids[k]]['tile']
        keep&=np.any((points<[x,y])|(points>[x+w,y+h]),axis=1)
        keep&=np.min(np.linalg.norm(points[:,None,:]-controls[k],axis=2),axis=1)>12
    z=z[keep]
    F,mask=cv.findFundamentalMat(z[:,:2],z[:,2:],cv.USAC_MAGSAC,1.,.999,20000)
    return z[mask.ravel()>0],F


def camera(F):
    f=U.T@F@U
    f/=np.linalg.norm(f)
    epipole=np.linalg.svd(f)[0][:,-1]
    return np.c_[np.cross(epipole,f.T).T,epipole]


def project(P,X):
    z=X@P.T
    return z[...,:2]/z[...,2:]


def initial_points(A,B,a,b):
    # Homogeneous least squares is only a starting guess.
    equations=[P[i]-z[:,i,None]*P[2] for P,z in [(A,a),(B,b)] for i in range(2)]
    X=np.linalg.svd(np.stack(equations,axis=1))[2][:,-1]
    return X/X[:,2,None]


def initialise(F01,F20,obs):
    A=np.eye(3,4)
    B=camera(F01)
    C=camera(F20.T)
    a,b,c=(obs.transpose(1,0,2)-centre)/400
    X=initial_points(A,B,a,b)
    # Fit the remaining four projective parameters linking the two pairs.
    e=C[:,3].copy()
    C[:,3]=0
    L=X@C.T
    w=e[:2]-c*e[2]
    target=c*L[:,2:]-L[:,:2]
    v=np.linalg.lstsq((X[:,None,:]*w[:,:,None]).reshape(-1,4),target.ravel(),rcond=None)[0]
    def residual(v):
        return ((project(C+np.outer(e,v),X)-c)*400).ravel()
    v=least_squares(residual,v,loss='soft_l1').x
    return np.array([A,B,C+np.outer(e,v)])


def bundle(seed,obs):
    # Camera 110 fixes the projective frame. Remove the remaining arbitrary
    # transformation and camera scales by fixing six coefficients.
    P=seed.copy()
    X=initial_points(P[0],P[1],(obs[:,0]-centre)/400,(obs[:,1]-centre)/400)
    free=np.ones(P.shape,bool)
    free[0]=False
    free[1,np.argmax(abs(P[1,:,3]))]=False
    for j in [1,2]:
        i,k=np.unravel_index(np.argmax(abs(P[j]*free[j])),(3,4))
        free[j,i,k]=False
    assert free.sum()==18
    def apply(x):
        X[:,[0,1,3]]=x[:-18].reshape(-1,3)
        P[free]=x[-18:]
        u=X@P.transpose(0,2,1)
        return u,u[:,:,:2]/u[:,:,2:]
    def residual(x):
        _,q=apply(x)
        return (q*400+centre-obs.transpose(1,0,2)).ravel()
    def jacobian(x):
        u,q=apply(x)
        n=len(X)
        r=np.arange(n)
        J=np.zeros((3,n,2,3*n+18))
        begin=3*n
        for j in range(3):
            a=(np.eye(3)[None,:2,:]-q[j,:,:,None]*np.eye(3)[2])*(400/u[j,:,2,None,None])
            for k,m in enumerate([0,1,3]):
                J[j,r,:,3*r+k]=a@P[j,:,m]
            end=begin+free[j].sum()
            J[j,:,:,begin:end]=(a[:,:,:,None]*X[:,None,None,:])[:,:,free[j]]
            begin=end
        return J.reshape(6*n,-1)
    x0=np.r_[X[:,[0,1,3]].ravel(),P[free]]
    fit=least_squares(residual,x0,jac=jacobian,x_scale='jac',loss='soft_l1',max_nfev=100)
    assert fit.success
    err=np.linalg.norm(residual(fit.x).reshape(3,-1,2),axis=2)
    return U@P,X,err


def predict(P,j,ps):
    # No target image reading enters the reconstruction from the other two.
    i,k=[n for n in range(3) if n!=j]
    a,b=ps[i],ps[k]
    seed=initial_points(T@P[i],T@P[k],(a-centre)/400,(b-centre)/400)
    def xyz(z):
        return np.array([z[0],z[1],1.,z[2]])
    out=[]
    for x,q,w in zip(seed,a,b):
        def residual(z):
            return np.r_[project(P[i],xyz(z))-q,project(P[k],xyz(z))-w]
        fit=least_squares(residual,x[[0,1,3]],xtol=1e-12,ftol=1e-12)
        assert fit.success
        pt=xyz(fit.x)
        out.append((project(P[j],pt),np.linalg.norm(fit.fun.reshape(2,2),axis=1).max(),pt))
    return out


def line(pts):
    s,b=np.polyfit(pts[:,1],pts[:,0],1)
    return np.array([1,-s,-b])/np.hypot(s,1)


def transfer(P,j,points):
    # A 2D line back-projects to a plane. Their intersection is a projective
    # line. Project any two basis vectors on it to obtain the third image line.
    planes=[line(p)@P[i] for i,p in enumerate(points) if i!=j]
    basis=np.linalg.svd(planes)[2][-2:]
    l=np.cross(*(basis@P[j].T))
    l/=np.linalg.norm(l[:2])
    residual=np.abs(np.c_[points[j],np.ones(len(points[j]))]@l)
    return l,residual


def tracks():
    a,b=features(0,1),features(1,1)
    matches,F01=match(a,b,0,1)
    lookup={tuple(row[:2]):row[2:] for row in matches}
    groups=defaultdict(list)
    rows=[]
    for s in scales:
        side=features(2,s)
        others,F20=match(side,a,2,0)
        for row in others:
            key=tuple(row[2:])
            if key in lookup:
                triplet=[*key,*lookup[key],*row[:2]]
                groups['width'+str(s)].append(triplet)
                rows.append([s,*triplet])
        if s==1:
            seed=initialise(F01,F20,np.array(groups['width1']).reshape(-1,3,2))
    # A pairwise match can fail badly in the third image. Keep the raw
    # candidates and screen the 114 prediction before pooling detections.
    z=np.array(rows)[:,1:].reshape(-1,3,2)
    X=initial_points(*seed[:2],(z[:,0]-centre)/400,(z[:,1]-centre)/400)
    error=np.linalg.norm(project(U@seed[2],X)-z[:,2],axis=1)
    save('detections','width x110 y110 x111 y111 x114 y114 initial_miss_px kept',
         [[*r,d,int(d<=20)] for r,d in zip(rows,error)])
    unique=defaultdict(list)
    groups.clear()
    for (s,*p),d in zip(rows,error):
        if d>20:continue
        groups['width'+str(s)].append(p)
        unique[tuple(p[:4])].append(p[4:])
    for name,count in [('repeat',2),('strict',3),('all',1)]:
        groups[name]=[[*key,*np.median(right,axis=0)] for key,right in unique.items() if len(right)>=count]
    return seed,{k:np.array(v).reshape(-1,3,2) for k,v in groups.items()}


def selections():
    # Test all previously recorded contrast thresholds, with the old boxes.
    points=defaultdict(lambda:defaultdict(list))
    for r in csv.DictReader(open('streak-peaks.csv')):
        if r['trace']=='ridge':
            points[r['setting']][r['image']].append([int(r['x']),int(r['y'])])
    obs={}
    for name,group in points.items():
        obs[name]=[np.array(group[k]) for k in ids]
    return obs


def all_samples(P,key,samples,predictions):
    # Original upper and lower blocks, without changing the gap or
    # treating any sample as a physical endpoint. Predict 111 throughout.
    worst_input=max(v[1] for v in predictions[:9])
    worst_target=max(np.linalg.norm(v[0]-p) for v,p in zip(predictions[:9],controls[1]))
    for side,limits in [('upper',[358,391,190]),('lower',[362,394,195])]:
        a,b,c=[v[v[:,1]<=y] if side=='upper' else v[v[:,1]>=y] for v,y in zip(samples,limits)]
        ac=np.array(list(product(a,c)))
        readings=predict(P,1,[ac[:,0],None,ac[:,1]])
        for (u,w),(q,e,_) in zip(ac,readings):
            for v in b:
                dist=np.linalg.norm(q-v)
                yield [key,side,*u,*v,*w,*q,e,dist,worst_input,worst_target,
                       int(e<=worst_input and dist<=worst_target)]


def beyond():
    # Follow the fitted image direction beyond the previous vertical window.
    # Check three neighbouring columns, even when the contrast changes sign.
    rows=[]
    boxes=read('streak-readings')
    for k in ids:
        rgb=np.asarray(Image.open(base/(k+'.jpg')),int)
        r=views[k]['ridge']
        x,y=views[k]['middle']
        stop=boxes[k]['ridge'][3]
        for j in range(r['points'][-1][1],stop+6):
            mid=round(x+r['dx']+r['slope']*(j-y))
            for u in range(mid-1,mid+2):
                l,a,g,b,h=rgb[j,u-2:u+3,1]
                prom=g-max(min(l,a),min(b,h)) if a<=g>b else 0
                rows.append([k,j,mid,u,int(j<stop),l,a,g,b,h,prom])
    save('extension','image row along_fit sample_x in_original_rows g_minus2 g_minus1 g g_plus1 g_plus2 prominence',rows)


def measure():
    seed,groups=tracks()
    observed=selections()
    samples=observed['main']
    picks={k:np.array([p[[0,-1]] for p in v]) for k,v in observed.items()}
    # Photo 114 has one more above-threshold peak in the next row.
    # Treat it as an alternative reading only. See three-extension.csv.
    extended=picks['main'][:,1:].copy()
    extended[2,0]=[576,207]
    tests=np.concatenate([controls,*picks.values(),extended],axis=1)
    names=labels+[s+'_'+name for s in picks for name in ['first','last']]
    names.append('extra_114')
    poses,training,checks,lines,changes,triples=[],[],[],[],[],[]
    ui={}
    for key,z in groups.items():
        P,X,errors=bundle(seed,z)
        print(key,len(z),np.percentile(errors,[50,95,100]).round(3),flush=True)
        for p,x,e in zip(z,X,errors.T):
            training.append([key,*p.ravel(),*x,*e])
        for j,k in enumerate(ids):
            poses.append([key,k,*P[j].ravel()])
            preds=predict(P,j,tests)
            missed=[]
            for name,measured,(pred,source_err,point) in zip(names,tests[j],preds):
                miss=np.linalg.norm(pred-measured)
                checks.append([key,k,name,*measured,*pred,miss,source_err,*point])
                missed.append(miss)
            for variant in ['main','p15','warm','mixed']:
                obs=observed.get(variant)
                if obs is None:
                    obs=[np.array(views[m]['warm' if variant=='warm' or i==1 else 'ridge']['points']) for i,m in enumerate(ids)]
                l,d=transfer(P,j,obs)
                lines.append([key,k,variant,*l,d.max(),np.mean(d*d)**.5])
            if j==1:triples.extend(all_samples(P,key,samples,preds))
            if key!='repeat':continue
            def item(name):
                i=names.index(name)
                return [*tests[j,i],*preds[i][0],missed[i],preds[i][1]]
            ui[k]=dict(first=item('main_first'),last=item('main_last'),weak=item('p15_last'),extra=item('extra_114'),
                       maxCheck=max(missed[:9]),controls=controls[j].tolist(),
                       line=transfer(P,j,samples)[0].tolist())
            if j==1:
                delta=np.array(list(product([-1,0,1],repeat=4))).reshape(-1,2,2)
                for part in ['first','last']:
                    i=names.index('main_'+part)
                    trials=np.tile(tests[:,i:i+1],(1,len(delta),1))
                    trials[[0,2]]+=delta.transpose(1,0,2)
                    for off,(pred,err,_) in zip(delta,predict(P,j,trials)):
                        changes.append([part,*off.ravel(),*pred,err,np.linalg.norm(pred-tests[j,i]),
                            np.linalg.norm(pred-tests[j,names.index('p15_'+part)])])
    beyond()
    save('triples','fit block x110 y110 x111 y111 x114 y114 predicted_x predicted_y input_max_px miss_px control_input control_miss within_both',triples)
    save('cameras','fit image '+' '.join('p'+str(i)+str(j) for i in range(3) for j in range(4)),poses)
    save('training','fit x110 y110 x111 y111 x114 y114 u v w t error110 error111 error114',training)
    save('checks','fit image feature x y predicted_x predicted_y miss_px input_max_px u v w t',checks)
    save('lines','fit image selection a b c max_px rms_px',lines)
    save('shifts','part dx110 dy110 dx114 dy114 predicted_x predicted_y input_max_px miss_px weak_miss_px',changes)
    Path('src/three.json').write_text(json.dumps(ui,separators=(',',':'),allow_nan=False)+'\n')


if __name__=='__main__':
    measure()
