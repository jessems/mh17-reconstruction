"""Cross-check the stored geometry by a different calculation. Run at the project root."""
import csv,json
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.optimize import minimize_scalar

def read(name):
    return list(csv.DictReader(Path('path-'+name+'.csv').open()))

d=json.loads(Path('src/path-readings.json').read_text())
s=json.loads(Path('src/paths.json').read_text())
a=read('screen')
assert len(a)==1936
for ref,n in zip(('N068','N069','N072','N091'),[5,4,5,5]):
    cases=[r for r in a if r['reference']==ref]
    assert len({r['candidate'] for r in cases})==310
    assert max(int(r['inliers_4px'] or 0) for r in cases)==n

# Eliminate the four numerator coefficients at each trial denominator.
for name,r in d['pitch'].items():
    row=np.array(r['row'])
    for m in (0,1,2):
        t=row[:,0]+(m-1)*(row[:,0]>0)
        def solve(c):
            X=np.stack([np.ones(len(t)),t],axis=1)/(1+c*t[:,None])
            p=np.linalg.lstsq(X,row[:,1:],rcond=None)[0]
            return np.linalg.norm(X@p-row[:,1:])/np.sqrt(len(t)),p[0]
        fit=minimize_scalar(lambda c:solve(c)[0],bounds=(-.999/max(t),-.999/min(t)),method='bounded',
                            options={'xatol':1e-12})
        rms,q=solve(fit.x)
        assert abs(rms-s['rows'][name]['rms'][m])<1e-5
        if m==1:
            np.testing.assert_allclose(q,s['rows'][name]['xy'],atol=.001)
            assert s['rows'][name]['margin']>0
    assert np.argmin(s['rows'][name]['rms'])==1

# Recheck the error and compare every proposed image feature against
# each alternative in the same local list, without allocating any physical hit.
probes=read('probes')
with open('path-alternatives.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow(['fit','source_label','candidate_label','distance_px','same_label'])
    for name,g in s['fits'].items():
        m=[r for r in read('matches') if r['fit']==name and r['retained']=='1']
        assert len(m)==g['kept']
        if 'H' not in g:continue
        dist=[]
        p=[r for r in probes if r['fit']==name]
        for r in m+p:
            a=np.array(g['H'])@np.array([float(r['x']),float(r['y']),1.])
            a=a[:2]/a[2]
            def delta(v):
                return np.linalg.norm(a-np.array([float(v['target_x']),float(v['target_y'])]))
            assert abs(delta(r)-float(r['residual_px']))<.001
            if 'feature' not in r:dist.append(delta(r))
            else:
                for v in sorted(p,key=delta):
                    w.writerow([name,r['feature'],v['feature'],round(delta(v),5),int(r is v)])
        assert abs(np.mean(np.square(dist))**.5-g['rms'])<.001
        for v in p:
            q=np.array([float(v['predicted_x']),float(v['predicted_y'])])
            def offset(r):
                return np.linalg.norm(q-[float(r['target_x']),float(r['target_y'])])
            if min(p,key=offset)!=v:print('Closer alternative',name,v['feature'],min(p,key=offset)['feature'])

grid=read('grid')
assert len(grid)==180
for name,r in d['grids'].items():
    g=s['grids'][name]
    z=np.linalg.norm(np.array(g['xy'])[:,None]-np.array(r['marks']),axis=2)
    assert z.argmin(axis=1).tolist()==[0,2]
    for col in (0,1):
        sub=[v for v in grid if v['image']==name and v['column']==str(col) and v['candidate']=='middle' and v['fit'].startswith('omit')]
        pts=np.array([[float(v['x']),float(v['y'])] for v in sub])
        assert abs(np.max(np.linalg.norm(pts-g['xy'][col],axis=1))-g['shift'][col])<.0001

# Sample line directions independently of the piecewise-linear optimiser.
t=np.linspace(0,np.pi,200001)
n=np.array([np.cos(t),np.sin(t)])
for name,v in s['strip'].items():
    projected=[np.array(d['strip'][k])@n for k in ('lip','opening',name)]
    gap=np.max([p.min(0) for p in projected],axis=0)-np.min([p.max(0) for p in projected],axis=0)
    required=max(0,np.min(gap/(2*np.abs(n).sum(0))))
    assert abs(required-v['pad'])<.005
print('Verified row fits, texture and probe residuals, grid sensitivity and 200001 line orientations.')
