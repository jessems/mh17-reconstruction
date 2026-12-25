"""Predict the ABC04 bulkhead without fitting to its controls or three marks.
Run after the ABC04 pose and NOS front analyses, from the project root.
"""
import csv, json, runpy, hashlib
from pathlib import Path
import cv2 as cv
import numpy as np
from scipy.optimize import least_squares

E = Path('evidence')
O = E/'plate-camera'
O.mkdir(exist_ok=True)
pose=json.loads((E/'abc04/pose.json').read_text())
held=json.loads((E/'nos-front/bulkhead.json').read_text())
assert held['camera']==pose['camera']
solver=runpy.run_path('scripts/abc04-pose.py')
for k,h in pose['inputSHA256'].items():
    assert hashlib.sha256((E/'aircraft'/k).read_bytes()).hexdigest()==h
with (E/'abc04/pose-matches.csv').open() as f: rows=list(csv.DictReader(f))
tracks=[solver['points'][int(r['sample'])-1] for r in rows]
X=np.array([r[1:4] for r in tracks])
uv=np.array([[float(r['x']),float(r['y'])] for r in rows])
key=np.array([[float(r['abc_key_x']),float(r['abc_key_y'])] for r in rows])
C=solver['centre']
def data(subset):
    return (np.array([r['fits']['ABC04']['xyz'] for r in held[subset]]),
            np.array([r['obs']['ABC04'] for r in held[subset]]))
cx,cu=data('controls')
tx,tu=data('points')
def predict(p,x):
    q=x@cv.Rodrigues(p[:3])[0].T+p[3:6]
    assert np.all(q[:,2]>0)
    y=q[:,:2]/q[:,2:]
    return C+p[8:10]+p[6]*y*(1+p[7]*np.sum(y*y,axis=1,keepdims=True))
def parameter(cam):
    m=np.array(cam['M'])
    return np.r_[cv.Rodrigues(m[:,:3])[0].ravel(),m[:,3],cam['focal'],cam['k'],0.,0.]

def refine(p,mask,extra):
    active=list(range(7))+extra
    bound=np.r_[[np.inf]*6,5000.,1.,150.,150.][active]
    def pack(b):
        out=p.copy()
        out[active]=b
        return out
    objective=lambda b:(predict(pack(b),X[mask])-uv[mask]).ravel()
    return pack(least_squares(objective,p[active],x_scale='jac',loss='soft_l1',f_scale=1.,
                              bounds=(-bound,bound)).x)

def write(name,rows):
    with (O/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)

summary=[];checks=[];cams=[];validation=[];seeds={}
def stats(name,d):
    norm=np.linalg.norm(d,axis=1)
    return {name+'_n':len(d),name+'_dx':np.median(d[:,0]),name+'_dy':np.median(d[:,1]),
            name+'_med':np.median(norm),name+'_within4':int(sum(norm<=4))}
def evaluate(setting,p,train,check):
    a=predict(p,X)-uv
    dc=predict(p,cx)-cu
    dt=predict(p,tx)-tu
    summary.append(dict(setting=setting,f=p[6],k=p[7],shift_x=p[8],shift_y=p[9],
                       **stats('train',a[train]),**stats('near',a[check]),**stats('control',dc),
                       left=int(sum(dc[:,0]<0)),**stats('mark',dt)))
    cams.append(dict(setting=setting,params=p.tolist(),mask=[int(rows[i]['sample']) for i in np.flatnonzero(train)]))
    for role,d,obs in [('controls',dc,cu),('points',dt,tu)]:
        for r,e,xy in zip(held[role],d,obs):
            checks.append(dict(setting=setting,role=role,landmark=r['name'],u=xy[0],v=xy[1],
                               dx=e[0],dy=e[1],error=np.linalg.norm(e)))
    for j in np.flatnonzero(check):
        validation.append(dict(setting=setting,sample=rows[j]['sample'],x=uv[j,0],y=uv[j,1],
                               dx=a[j,0],dy=a[j,1],error=np.linalg.norm(a[j])))

# Neither measured locations nor predicted coordinates from the targets enter these splits.
# Use both descriptor centre and scale-corrected feature location for each cutoff.
mx=np.maximum(key[:,0],uv[:,0])
near=(mx>=950)&(mx<1080)
evaluate('published_fit',parameter(pose['camera']),np.ones(len(X),bool),near)
assert np.allclose(predict(parameter(pose['camera']),cx),[d['fits']['ABC04']['prediction'] for d in held['controls']])
for threshold in [900,950,1000,1030]:
    train=mx<threshold
    check=near & ~train
    seed=np.r_[solver['fit'](X[train],uv[train]),0.,0.,0.]
    consensus=train & (np.linalg.norm(predict(seed,X)-uv,axis=1)<=4)
    seeds[threshold]=seed,consensus
    for tag,extra in [('centred',[]),('radial',[7]),('principal',[8,9]),('both',[7,8,9])]:
        p=refine(seed,consensus,extra)
        evaluate(str(threshold)+'_'+tag,p,consensus,check)
write('fits.csv',summary)
write('predictions.csv',checks)
write('validation.csv',validation)
(O/'cameras.json').write_text(json.dumps(cams,indent=2)+'\n')
for d in summary:
    print(d['setting'],*(round(float(d[k]),2) for k in ('f','k','shift_x','shift_y','train_n','train_med','near_n','near_med','control_dx','control_dy','control_med','left','mark_med')))

# Remove shared tracks from the ABC04 fit. These were not part of the
# initial 16 settings. The H18 removal tests the dominant descriptor donor.
summary.clear(); checks.clear(); cams.clear(); validation.clear()
for group,exclude in [('front',{'H16','H12','D609'}),('dominant',{'H18'})]:
    keep=np.array([not any(obs[0] in exclude for obs in t[-1]) for t in tracks])
    for threshold in [950,1030]:
        train=(mx<threshold)&keep
        seed=np.r_[solver['fit'](X[train],uv[train]),0.,0.,0.]
        consensus=train & (np.linalg.norm(predict(seed,X)-uv,axis=1)<=4)
        p=refine(seed,consensus,[])
        evaluate(f'no_{group}_{threshold}',p,consensus,near & (mx>=threshold))
write('donors.csv',summary)
write('donor-predictions.csv',checks)
(O/'donor-cameras.json').write_text(json.dumps(cams,indent=2)+'\n')
for d in summary:print(d['setting'],*(round(float(d[k]),2) for k in ('f','train_n','train_med','near_n','near_med','control_dx','control_dy','control_med','left','mark_med')))

# Conditional resampling: use the same initial centred consensus, and fit
# from that seed to either its H18-free subset or same-sized random subsets.
rng=np.random.default_rng(41987)
comparison=[]
no_h18=np.array([not any(obs[0]=='H18' for obs in t[-1]) for t in tracks])
for threshold in [950,1030]:
    seed,consensus=seeds[threshold]
    size=int((no_h18&consensus).sum())
    check=near & (mx>=threshold)
    for trial in range(-1,150):
        ix=np.flatnonzero(no_h18&consensus) if trial<0 else rng.choice(np.flatnonzero(consensus),size=size,replace=False)
        p=refine(seed,ix,[])
        comparison.append(dict(threshold=threshold,trial=trial,subset_n=size,with_H18=int(sum(~no_h18[ix])),
                               **stats('near',predict(p,X[check])-uv[check]),
                               **stats('control',predict(p,cx)-cu),**stats('mark',predict(p,tx)-tu)))
write('subsets.csv',comparison)
for threshold in (950,1030):
    rr=[r for r in comparison if r['threshold']==threshold]
    for k in ('near_med','control_dx','control_med','mark_med'):
        a=[r[k] for r in rr[1:]]
        print(threshold,rr[0]['subset_n'],k,rr[0][k],np.percentile(a,[0,5,50,95,100]),sum(s<rr[0][k] for s in a))

# Verify saved coordinates and separation using the sample IDs rather than
# the original masks. Confirm equal-size trials against independent restarts.
for prefix in ('','donor-'):
    saved=json.loads((O/(prefix+'cameras.json')).read_text())
    with (O/(prefix+'predictions.csv')).open() as f:
        results=list(csv.DictReader(f))
    for c in saved:
        label=c['setting']
        if label!='published_fit':
            threshold=int(label.split('_')[-1 if prefix else 0])
            ix=np.array([int(r['sample']) in c['mask'] for r in rows])
            assert ix.sum()==len(c['mask']) and np.max(mx[ix])<threshold<np.min(cu[:,0])
            if prefix:
                excluded={'H18'} if 'dominant' in label else {'H12','H16','D609'}
                assert not any(o[0] in excluded for j in np.flatnonzero(ix) for o in tracks[j][-1])
        block=[r for r in results if r['setting']==label]
        assert len(block)==16
        observed=np.array([[float(r['u']),float(r['v'])] for r in block])
        delta=predict(np.array(c['params']),np.vstack((cx,tx)))-observed
        assert np.allclose(np.linalg.norm(delta,axis=1),[float(r['error']) for r in block])
for threshold in (950,1030):
    omitted=next(r for r in comparison if r['threshold']==threshold and r['trial']==-1)
    donor=next(r for r in summary if r['setting']=='no_dominant_'+str(threshold))
    assert omitted['with_H18']==0 and abs(omitted['control_med']-donor['control_med'])<1e-4
print('Verified camera subsets, plate errors and donor comparisons')
