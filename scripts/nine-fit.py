"""Conditional shared-source and parallel-line tests on the local July planes."""
import json,csv
import numpy as np
from scipy.optimize import linprog
from pathlib import Path
out=Path('evidence/nine')
holes=json.loads((out/'model.json').read_text())['holes']
# In homogeneous coordinates [X,Y,Z,w], the vector to a common point
# from centre c is X - w*c. w>=1 allows any finite point by scaling,
# while w=0 tests parallel directions. For fixed angular tolerance a
# signed sector is linear in [X,Y,Z,w]. The signs are free by opening.
def solve(group,mode='point',pick='all',same_side=0):
    blocks=[]
    for h in group:
        N=np.array(h['n'])
        D=np.array(h['axes'] if pick=='all' else [h['d']] if pick=='mean' else [h['axes'][int(pick)]])
        C=np.array(h['c'] if pick in ['all','mean'] else h['centers'][int(pick)])
        M=np.c_[np.eye(3),-C]
        blocks.append((D@M,np.cross(N,D)@M,N@M))
    def trial(angle):
        slope=np.tan(np.radians(angle))
        bounds=[(None,None)]*3+([(1,None)] if mode=='point' else [(0,0)])
        def branch(i,A,b):
            if i==len(blocks):return None
            U,V,n=blocks[i]
            for sign in [1,-1]:
                # Strictly positive signed projection via homogeneous rescaling.
                a=np.vstack([A,V-slope*sign*U,-V-slope*sign*U,-sign*U[:1]])
                r=np.r_[b,np.zeros(2*len(U)),-1.]
                if same_side:
                    a=np.vstack([a,-same_side*n]);r=np.r_[r,-1.]
                fit=linprog(np.zeros(4),A_ub=a,b_ub=r,bounds=bounds,method='highs')
                if not fit.success:
                    if fit.status!=2:raise RuntimeError(fit.message)
                    continue
                if i==len(blocks)-1:
                    return fit.x
                after=branch(i+1,a,r)
                if after is not None:return after
            return None
        return branch(0,np.empty((0,4)),np.empty(0))
    lo,hi=0.,60.
    # The widest gap between readings is <20 degrees. Below 60 degrees,
    # rays within the allowed sectors cannot flip sign inside one group.
    witness=trial(hi)
    assert witness is not None
    while hi-lo>.015:
        mid=(lo+hi)/2
        z=trial(mid)
        if z is None:lo=mid
        else:hi,witness=mid,z
    q=witness/(witness[3] if mode=='point' else np.linalg.norm(witness))
    angles=np.array([max(np.degrees(np.arctan2(abs(v@q),abs(u@q)))) for u,v,n in blocks])
    assert angles.max()<=hi+.001
    return dict(low=lo,high=hi,example=q.tolist(),errors=angles.tolist())
rows=[]
order=[4,5,0,8,2,3,6,7,1]
groups={'nine':order,'sill':[0,1,2],'spread_under_6':[i for i in order if holes[i]['spread']<=6]}
for tag,index in groups.items():
    for mode in ['point','parallel']:
        for pick in ['all','mean','0','1','2'] if tag=='nine' else ['all']:
            for side in ([0,1,-1] if mode=='point' and pick=='all' else [0]):
                item=solve([holes[j] for j in index],mode,pick,side)
                item.update(group=tag,mode=mode,pick=pick,side=side,ids=[holes[j]['id'] for j in index])
                rows.append(item)
                print(tag,mode,pick,side,round(item['high'],3),np.round(item['example'],1),flush=True)
for i in order:
    index=[j for j in order if j!=i]
    item=solve([holes[j] for j in index])
    item.update(group='omit '+holes[i]['id'],mode='point',pick='all',side=0,ids=[holes[j]['id'] for j in index])
    rows.append(item)
    print(item['group'],round(item['high'],2),flush=True)
(out/'fits.json').write_text(json.dumps(rows,indent=1)+'\n')
