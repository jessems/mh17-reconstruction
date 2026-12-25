"""Check gap measurements without importing gap.py."""
from pathlib import Path
import csv
import json
import numpy as np
from PIL import Image
from scipy.optimize import linprog


def rows(tab):
    with open('gap-'+tab+'.csv') as src:
        return list(csv.DictReader(src))


def near(a,b,atol=1e-7):
    np.testing.assert_allclose(a,b,atol=atol,rtol=0)


views=json.loads(Path('src/streak.json').read_text())
ui=json.loads(Path('src/gap.json').read_text())
rgb={k:np.array(Image.open('evidence/paths/'+k+'.jpg'),int) for k in [*views,'J015']}
x,y,w,h=ui['tile']
assert np.array_equal(rgb['J015'][y:y+h,x:x+w],Image.open('evidence/paths/J015-gap.png'))
predictions={}
for r in rows('fits'):
    k,name=r['image'],r['fit']
    pts=np.array(views[k]['ridge']['points'])
    # Explicit groups from the first breaks in the previous measurements.
    top=pts[:,1] <= {'J008':190,'J007':391,'J012':358}[k]
    start,end=int(r['start']),int(r['end'])
    if start==pts[0,1]:top=~top
    train,check=pts[top],pts[~top]
    if name.startswith('without_'):
        train=train[train[:,1]!=int(name.split('_')[1])]
    assert len(train)==int(r['trained']) and len(check)==int(r['selected'])
    x,y=train.astype(float).T
    if name.startswith('quadratic'):
        for i,(u,v) in enumerate(train):
            a,b,c=np.linalg.solve([[1,-1,1],[0,0,1],[1,1,1]],rgb[k][v,u-1:u+2,1])
            assert a<0
            x[i]-=b/(2*a)
    slope=np.dot(y-y.mean(),x-x.mean())/np.sum((y-y.mean())**2)
    offset=x.mean()-slope*y.mean()
    predictions[k,name]=(slope,offset)
    distances=abs(check[:,0]-(slope*check[:,1]+offset))
    near([slope,offset,distances.mean(),distances.max()],
         [float(r[t]) for t in ['slope','intercept','mean_abs_px','max_abs_px']])
    assert int(r['within_one_px'])==sum(distances<1.00000001)
    if k=='J008' and name in ui:
        near(ui[name]['line'],[slope,offset])
        near(ui[name]['points'],np.column_stack([x,y]),.000006)
    peaks=[]
    for j in range(start,end+1):
        l,m,n=rgb[k][j,round(round(float(j*slope+offset),9))+np.arange(-1,2)]
        peaks.append((l<m)&(n<m))
    assert list(np.sum(peaks,axis=0))+[np.all(peaks,axis=1).sum()]==[int(v) for v in list(r.values())[-4:]], (k,name,peaks,r)

for r in rows('pixels'):
    k,name=r['image'],r['fit']
    a,b=predictions[k,name]
    y=int(r['row'])
    x=round(round(float(a*y+b),9))
    near(a*y+b,float(r['predicted_x']))
    assert x==int(r['column'])
    patch=rgb[k][y,x-1:x+2]
    assert patch.ravel().tolist()==list(map(int,list(r.values())[-9:]))
    if k=='J008':
        assert ui[name]['values'][y-184]==[x,*patch[:,1]]
        if name=='down' and 191<=y<=194:
            assert np.all(patch[1]<patch[[0,2]]) if y<194 else np.all(patch[1]>patch[[0,2]])

# Independent linear programmes for all half-pixel bounds.
for r in rows('bounds'):
    pts=np.array(views[r['image']]['ridge']['points'])
    A=np.c_[pts[:,1],np.ones(len(pts))]
    for sign,field in [(1,'min_x'),(-1,'max_x')]:
        sol=linprog(sign*np.array([int(r['row']),1]),np.vstack([A,-A]),
                    np.r_[pts[:,0]+.5,-pts[:,0]+.5],bounds=(None,None))
        assert sol.success
        near(sign*sol.fun,float(r[field]))

# Recount translations by intersecting masks for each required offset.
for r in rows('controls'):
    k,name=r['image'],r['fit']
    a,b=predictions[k,name]
    fit=next(t for t in rows('fits') if (t['image'],t['fit'])==(k,name))
    ys=range(int(fit['start']),int(fit['end'])+1)
    xs=[round(round(float(a*j+b),9)) for j in ys]
    step=int(r['distance'])
    g=rgb[k][:,:,'RGB'.index(r['channel'])]
    H,W=len(g)-len(ys)+1,g.shape[1]-2*step-(max(xs)-min(xs))
    successes=np.zeros((H,W),np.uint8)
    weakest=np.full((H,W),255,np.int16)
    for i,x in enumerate(xs):
        j=x-min(xs)
        part=g[i:i+H]
        z=part[:,j+step:j+step+W]
        l=part[:,j:j+W]
        right=part[:,j+2*step:j+2*step+W]
        successes+=(z>l)&(z>right)
        weakest=np.minimum(weakest,np.minimum(z-l,z-right))
    pos=(ys[0],min(xs)-step)
    n=successes[pos]
    low=weakest[pos]
    assert [len(ys),n,low,W,(successes[ys[0]]>=n).sum(),W*H,(successes>=n).sum(),(weakest>=low).sum()]==list(map(int,list(r.values())[4:]))

def project(H,p):
    v=H@np.r_[p,1]
    return v[:2]/v[2]


matches=rows('matches')
models={}
for r in rows('models'):
    key=tuple(list(r.values())[:3])
    pairs=[m for m in matches if tuple(list(m.values())[:3])==key]
    kept=[list(map(float,list(m.values())[3:7])) for m in pairs if m['kept']=='1']
    assert len(pairs)==int(r['pairs']) and len(kept)==int(r['kept'])
    if len(kept)<6:
        assert key[:2]==('J008','J015') and not r['h00']
        continue
    H=np.array(list(r.values())[-9:],float).reshape(3,3)
    models[key]=H
    diffs=[project(H,p[:2])-p[2:] for p in kept]
    near((np.sum(np.square(diffs))/len(kept))**.5,float(r['rms']),.0001)
for r in rows('locations'):
    k,method,pad=r['via'],r['model'],r['pad']
    p=[574,int(r['source_row'])]
    def route(z):
        if method=='panel':
            v=project(models['J008',k,pad],z)
        else:
            u=project(np.array(views['J008']['alignment']['h']),z)
            v=u+views[k]['middle'] if k=='J012' else project(np.linalg.inv(views[k]['alignment']['h']),u)
        return project(models[k,'J015',pad],v)
    point=route(p)
    near(point,[float(r['x']),float(r['y'])],.0001)
    near(np.linalg.norm(route([574,190.5])-route([574,194.5])),float(r['four_row_length']),.0001)
    x,y=np.rint(point).astype(int)
    assert [x,y]==[int(r['col']),int(r['row'])]
    assert list(map(int,list(r.values())[-9:]))==rgb['J015'][y,x-1:x+2].ravel().tolist()
    if p[1]==192:
        near(point,ui['locations'][pad][2*(k=='J007')+(method=='panel')],.00015)
print('Gap fits, colours, bounds, translated windows and fourth-view transfers verified.')
