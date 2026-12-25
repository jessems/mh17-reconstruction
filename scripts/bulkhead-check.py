"""Compare two transfers at the very same three ABC04 pixels. No target sets the offset."""
from pathlib import Path
import csv
import numpy as np
A=Path('evidence/abc04')
def read(p):
    with p.open() as f:return list(csv.DictReader(f))
records=read(Path('evidence/nos-front/predictions.csv'))
flat={r['target']:r for r in read(A/'damage-tests.csv') if r['from']=='X16' and r['to']=='ABC04' and r['omitted']=='none' and r['model']=='projective'}
def xy(r,a,b):
    return np.array([float(r[a]),float(r[b])])
rows=[]
for view in ('ABC04','D609','H12','H16'):
    R=[r for r in records if r['omitted']==view]
    errors=np.array([xy(r,'dx','dy') for r in R if r['role']=='controls'])
    assert errors.shape==(13,2)
    shift=np.median(errors,axis=0)
    test=np.array([np.median(np.delete(errors,i,axis=0),axis=0) for i in range(13)])
    print(view,'offset',shift,'median control after omission',np.median(np.linalg.norm(errors-test,axis=1)))
    for r in R:
        if r['role']!='points': continue
        k=r['mark']
        p=xy(r,'x','y')
        o=xy(r,'u','v')
        e=p-o
        assert np.allclose(e,xy(r,'dx','dy'))
        trials=np.linalg.norm(e-test,axis=1)
        extra=['']*3
        if view=='ABC04':
            g=flat['small' if k=='lower' else k]
            direct=xy(g,'predicted_x','predicted_y')
            extra=[*direct,np.linalg.norm(direct-o)]
        rows.append([view,k,*o,*p,np.linalg.norm(e),*shift,*(p-shift),np.linalg.norm(e-shift),min(trials),max(trials),*extra])
with (A/'bulkhead-check.csv').open('w',newline='') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('photo mark u v predicted_x predicted_y miss bias_x bias_y shifted_x shifted_y shifted_miss omit_min omit_max flat_x flat_y flat_miss'.split())
    w.writerows(rows)
