"""Independent checks of the row projections, photos, shift search and rear comparison."""
import csv
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.optimize import least_squares


def read(name):
    return list(csv.DictReader(Path('row-'+name+'.csv').open()))


def source(name):
    return json.loads(Path('src',name+'.json').read_text())


def close(a,b,tol=.002):
    np.testing.assert_allclose(np.asarray(a,float),np.asarray(b,float),atol=tol,rtol=0)


def dist(a,b):
    return np.linalg.norm(np.asarray(a,float)-np.asarray(b,float),axis=-1)


def apply(h,p):
    p=np.asarray(p,float)
    z=np.einsum('ij,...j->...i',h,np.concatenate([p,np.ones_like(p[...,:1])],axis=-1))
    return z[...,:2]/z[...,2:]


def refit(x,y):
    # Independent centred parametrisation, analytic elimination of all six
    # numerator coefficients for each trial of the two denominator coefficients.
    o=x.mean(0)
    u=np.column_stack([x-o,np.ones(len(x))])
    def system(v):
        design=u/(1+u[:,:2]@v)[:,None]
        linear=np.linalg.lstsq(design,y,rcond=None)[0]
        return linear,(design@linear-y).ravel()
    sol=least_squares(lambda v:system(v)[1],np.zeros(2),ftol=1e-13)
    assert sol.success
    h=np.vstack([system(sol.x)[0].T,np.r_[sol.x,1.]])
    h[:,2]-=h[:,:2]@o
    return h


def coords(view):
    return {(i,j):p for j,row in enumerate(view['rows'],1) for i,p in enumerate(row) if p}


results=source('row-test')
picks=source('row-readings')
views=source('path-readings')['grids']
views['J008']=picks['J008']
start=coords(views['J012'])
points=np.array(views['J012']['marks']+[picks['upper']['J012']])
G=refit(np.array(list(start)),np.array(list(start.values())))
checks=read('checks')
omitted=read('omissions')
for key in ('J007','J008','A'):
    z=results['views'][key]
    dst=coords(views[key])
    a=np.array([start[k] for k in dst])
    b=np.array(list(dst.values()))
    rows=np.array([j for i,j in dst])
    h=refit(a,b)
    close(apply(h,points),z['rows']['xy'])
    close(np.sqrt(np.mean(dist(apply(h,a),b)**2)),z['rows']['rms'])
    for r in omitted:
        if r['image']!=key:continue
        pos=(int(r['column']),int(r['row']))
        keep=rows!=pos[1]
        test=refit(a[keep],b[keep])
        close(apply(test,start[pos]),[r['x'],r['y']])
        close(apply(test,points[1]),[r['middle_x'],r['middle_y']])
    for method in ('base','rows','shift'):
        close(dist(z[method]['xy'][1],z['pick']),z[method]['errors'][1])
for r in checks:
    if r['observed_x']:
        close(dist([r['x'],r['y']],[r['observed_x'],r['observed_y']]),r['miss_px'],1e-6)
    else:
        assert r['image']=='J008' and r['mark']=='left' and not r['miss_px']

# Resample contrast directly from integer pixels by bilinear interpolation.
# Derive ranks by sorting. The production search uses SciPy for both operations.
def bilinear(im,p):
    x,y=p[...,0],p[...,1]
    i,j=x.astype(int),y.astype(int)
    dx,dy=x-i,y-j
    return ((1-dx)*im[j,i]+dx*im[j,i+1])*(1-dy)+((1-dx)*im[j+1,i]+dx*im[j+1,i+1])*dy


photos=source('paths')['fits']
rear=source('reverse')
R=np.array(rear['repeat']['fit'])
A=np.linalg.inv(photos['A-J012-masked']['H'])
maps={'J012':np.eye(3),'A':A,'J007':photos['A-J007-masked']['H']@A,
      'J008':np.linalg.inv(photos['J008-J012']['H']),'J058':np.array(rear['J058']['fit']),
      'J075':np.array(rear['J075']['fit'])}
maps.update(via120=R@maps['J058'],via121=np.linalg.inv(R)@maps['J075'])
sites=read('sites')
offsets=np.array([(i/10,j/10) for i in range(-5,6) for j in range(-5,6)])
theta=np.linspace(0,2*np.pi,16,endpoint=False)
rays=np.stack([np.cos(theta),np.sin(theta)],axis=-1)
table=read('search')
folds=read('withheld')
sweeps=read('offsets')
for route,h in maps.items():
    runs=[x for x in table if x['route']==route]
    site=[x for x in sites if x['route']==route]
    target=runs[0]['image']
    img=Path('evidence/010.jpg') if target=='A' else Path('evidence/paths',target+'.jpg')
    raw=np.asarray(Image.open(img).convert('L'),float)
    loc=np.array([[int(s['column']),int(s['row'])] for s in site])
    close(apply(h@G,loc),[[s['x'],s['y']] for s in site])
    for size in [.15,.2,.25]:
        xy=loc[:,None,None,None]+offsets[:,None,None]+rays[:,None]*np.linspace(0,size,6)[:,None]
        vals=bilinear(raw,apply(h@G,xy))
        contrast=np.median(vals.max(-1)-vals.min(-1),axis=-1)
        rings=np.ptp(vals.mean(-2),axis=-1)
        samples={'contrast':contrast,'rings':rings,'spread':vals.std(axis=(-1,-2)),
                 'step':np.median(abs(np.diff(vals,axis=-1)).max(-1),axis=-1)}
        for v in (v for v in runs if float(v['radius'])==size):
            metric=v['method']
            rawscore=samples[metric]
            # Half weight for ties. Rows of the matrix describe all offsets of a site.
            rank=np.array([(np.searchsorted(np.sort(s),s,'left')+np.searchsorted(np.sort(s),s,'right')-1)/240 for s in rawscore])
            avg=rank.mean(0)
            if metric=='contrast':
                stored=[s['contrast_rank_mean'] for s in sweeps if s['route']==route and float(s['radius'])==size]
                close(avg,stored,.002)
            best=avg.argmax()
            close(offsets[best],[v['dx'],v['dy']])
            shifted=apply(h@G,apply(np.linalg.inv(G),points[1])+offsets[best])
            close(shifted,[v['middle_x'],v['middle_y']])
            close(avg[best],v['best_score'])
            scores=[]
            for j in np.unique(loc[:,1]):
                held=loc[:,1]==j
                k=rank[~held].mean(0).argmax()
                scores.extend(rank[held,k])
                saved,=[s for s in folds if s['route']==route and float(s['radius'])==size and s['method']==metric and int(s['row'])==j]
                close(offsets[k],[saved['dx'],saved['dy']])
            close(np.mean(scores),v['withheld_score'])
    if route=='J008':
        visible=results['views']['J008']['rows']['targets']
        before=dist([[r['x'],r['y']] for r in site],visible)
        after=dist([[r['shifted_x'],r['shifted_y']] for r in site],visible)
        assert np.all(after>before)
        close([np.median(before),np.median(after)],[8.78405,37.71055])

for r in read('rear'):
    v=apply(R,[r['in120_x'],r['in120_y']])
    close(v,[r['via120_x'],r['via120_y']])
    close(dist(v,[r['in121_x'],r['in121_y']]),r['difference_px'])
close([results[k] for k in ('baseMiss','ringMiss','shiftMiss')],[7.2622,3.5368,10.766])
print('Verified manual row fits, all 96 grid searches, 456 held-out tests and 12 rear comparisons.')
