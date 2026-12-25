"""Test image consistency of possible matches. No source or 3D geometry inputs."""
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.spatial import ConvexHull

from photographs import CONTROLS, CHECKS, IMAGES, read, mapping, project

FILES = {
    'nlr-020-70':'efbf27226934d1e03e90f0277a284c7cb25f8bbdac7606364a4f931982f4737b',
    'tno-008-38':'ebb099fa87dc2ad684b285803d710633ee848cecc40d0d847c9791e26ec6e9a5',
    'tno-008-39':'92fe356798d79f64f7d309bd4e97f2e979a34509f922187d4c648ce1fc85ca91',
    'dsb-122-602':'d4b86198c48e5bf89ed7e007e556c442d6cc8ff19cea1dc00894e9889e1842e8',
    'nlr-017-50':'a75e3af9b0ae5a5ff93fd76f644c72c1313607fecdf86f894a0c7734e7b83838',
    'field':'1d33817c7c09bcee1e5bbe86b7db58303dd61e431923f6e3ebba40658ef3cccc',
}
BASE = Path('evidence/layers')
CASES = {'centre':[0,1,2], 'tear':[3,5,6], 'round':[4,5,6], 'span':[3,1,2]}
# Include all other combinations of one upper feature, one ledge mark and
# one colour patch. This is an ambiguity check, not a random sample.
for i,j,k in product([0,3,4],[1,5],[2,6]):
    if [i,j,k] not in CASES.values():
        CASES[f'swap{i}{j}{k}']=[i,j,k]


def save(name,header,rows):
    with open(name,'w',newline='') as stream:
        w=csv.writer(stream)
        w.writerow(header.split())
        for r in rows:
            assert len(r)==len(header.split())
            w.writerow([round(float(x),5) if isinstance(x,(float,np.floating)) else x for x in r])


def hull(points):
    p=np.asarray(points,float)
    return p[ConvexHull(p).vertices]


def centroid(shape):
    a=hull(shape)
    b=np.roll(a,-1,axis=0)
    area=a[:,0]*b[:,1]-a[:,1]*b[:,0]
    return ((a+b)*area[:,None]).sum(0)/(3*area.sum())


def box(shape):
    l,t=np.min(shape,axis=0)
    r,b=np.max(shape,axis=0)
    return [[l,t],[r,t],[r,b],[l,b]]


def transversal(groups):
    """Minimum padding for a line to meet all convex regions.

    Unoriented unit-L1 normals are n=(q, ±(1-q)). The projected gap is
    piecewise linear in q. Endpoints and all swaps in the order of projected
    vertices suffice, including cases with vertical or horizontal lines.
    """
    vertices=np.vstack(groups)
    dx,dy=(vertices[:,None,:]-vertices[None,:,:]).transpose(2,0,1)
    choices=[]
    for sign in (-1,1):
        delta=sign*dy
        mask=delta!=dx
        q=delta[mask]/(delta-dx)[mask]
        q=np.unique(np.r_[0.,q[(q>0)&(q<1)],1.])
        normals=np.array([q,sign*(1.-q)])
        projections=[np.asarray(g)@normals for g in groups]
        lo=np.max([a.min(0) for a in projections],axis=0)
        hi=np.min([a.max(0) for a in projections],axis=0)
        i=np.argmin(lo-hi)
        choices.append([(lo[i]-hi[i])/2,*normals[:,i],(lo[i]+hi[i])/2])
    gap,x,y,b=min(choices)
    return dict(pad=max(0.,gap),line=[x,y,b])


def register(a,b,n):
    H,aff=mapping(a[:n],b[:n])
    predicted=project(H,a)
    err=np.linalg.norm(predicted-b,axis=1)
    alt=np.linalg.norm(project(aff,a)-b,axis=1)
    omit=[]
    for i in range(n):
        h,_=mapping(np.delete(a[:n],i,axis=0),np.delete(b[:n],i,axis=0))
        omit.append(np.linalg.norm(project(h,a[i])-b[i]))
    stats=dict(controls=n,controlRms=np.sqrt((err[:n]**2).mean()),
               withheldMedian=np.median(err[n:]),withheldMax=max(err[n:]),
               affineMedian=np.median(alt[n:]),looMedian=np.median(omit),H=H.tolist())
    return stats,predicted,err,alt,omit


def run():
    r=json.loads(Path('src/layer-readings.json').read_text())
    photos={}
    for key,checksum in FILES.items():
        file=BASE/(key+'.jpg')
        assert sha256(file.read_bytes()).hexdigest()==checksum
        photos[key]=Image.open(file).convert('RGB')
    f,s,t,d,e,field=photos.values()
    assert s.size==t.size==(3073,276)
    # The source has two contiguous JPEG strips. Do not use the overlaid
    # annotation to the left of the frame or extract any scale or direction.
    g=Image.new('RGB',(1080,360))
    g.paste(s.crop((1560,76,2640,276)),(0,0))
    g.paste(t.crop((1560,0,2640,160)),(0,200))
    g.save(BASE/'frame-g.png')
    assert [im.size for im in [f,g,d,e,field]]==[(1836,1192),(1080,360),(557,520),(860,962),(2000,1345)]
    views={'F':r['F'],'G':r['G']}
    report=dict(views={},verifiedPaths=[],fieldURL='https://gcp-na-images.contentstack.com/v3/assets/bltea6093859af6183b/bltc423c74d90d6d144/69869d34cd804d5789ccc1b7/malaysia-airlines-ukraine-crash8.jpg')
    centres={}
    cases=[]
    for view,regions in views.items():
        im=f if view=='F' else g
        vertices=np.vstack(regions)
        assert (vertices>=0).all() and (vertices<im.size).all()
        pts=centres[view]=np.array([centroid(p) for p in regions])
        data=report['views'][view]={}
        data['hulls']=[hull(p).astype(int).tolist() for p in regions]
        for name,idx in CASES.items():
            shapes=[regions[i] for i in idx]
            test=transversal(shapes)
            test['ids']=idx
            test['box']=transversal([box(shape) for shape in shapes])['pad']
            test['point']=transversal([pts[[i]] for i in idx])['pad']
            test['inner']=transversal([pts[i]+.75*(regions[i]-pts[i]) for i in idx])['pad']
            assert test['box']<=test['pad']+1e-8<=test['inner']+2e-8<=test['point']+3e-8
            data[name]=test
            cases.append([view,name,*[r['features'][i] for i in idx],test['point'],test['pad'],
                          test['box'],int(test['pad']<=2),*test['line'],test['inner']])
            print(view,name,'centre, hull, box padding',np.round([test['point'],test['pad'],test['box']],3))
        row=np.array(r['roundRow'+view])
        data['rowError']=float(np.linalg.norm(row[1]-(row[0]+row[2])*.5))
        print(view,'round mark midpoint residual',data['rowError'])
    save('layer-tests.csv','view trial first second check centre_padding_px hull_padding_px box_padding_px hull_meets_with_2px normal_x normal_y offset inner_75pct_padding_px',cases)
    controls=np.array(r['frameControls'],float)
    a=np.vstack([controls[:,:2],centres['F']])
    b=np.vstack([controls[:,2:],centres['G']])
    n=len(controls)
    stats,pred,error,alt,omit=register(a,b,n)
    # Compare the two visually plausible end fasteners against a fit
    # excluding that entire correspondence.
    mask=np.arange(n)!=5
    h,_=mapping(a[:n][mask],b[:n][mask])
    stats['bolt']=[np.linalg.norm(project(h,p)-b[5]) for p in (a[5],r['frameAlternative'])]
    report['frame']=stats
    print('Frame',stats,'feature errors',error[n:].round(2))
    names=[f'K{i+1:02}' for i in range(n)]+r['features']
    rows=[[name,'align' if i<n else 'check',*a[i],*b[i],*pred[i],error[i],alt[i],
           omit[i] if i<n else ''] for i,name in enumerate(names)]
    save('layer-points.csv','id use F_x F_y G_x G_y predicted_G_x predicted_G_y residual_px affine_residual_px omitted_error_px',rows)
    # Third panel view. Use no new check location in the fit.
    pics=[read(*v) for v in IMAGES]+[field]
    targets=CONTROLS+CHECKS
    aa=np.array([p[2:4] for p in targets])
    bb=np.array([p[4:6] for p in targets])
    cc=np.array(r['field'])
    count=len(CONTROLS)
    records=[]
    for label,src in [('A',aa),('B',bb)]:
        stats,pred,error,alt,omit=register(src,cc,count)
        stats['p14Alt']=np.linalg.norm(pred[-1]-r['fieldAlternative'])
        report[label+'toC']=stats
        print(label,'to C',stats)
        for i,p in enumerate(targets):
            records.append([label,p[0],*src[i],*cc[i],*pred[i],error[i],alt[i],omit[i] if i<count else ''])
    save('layer-field.csv','from id x y field_x field_y prediction_x prediction_y error_px affine_error_px omitted_error_px',records)
    dark=[]
    for i in [6,10]:
        row=[]
        for im,(x,y) in zip(pics,[aa[count+i],bb[count+i],cc[count+i]]):
            sample=np.array(im.convert('L'))[y-12:y+13,x-12:x+13]
            row.append(int((sample<55).sum()))
        dark.append(row)
    print('P07, P11 dark pixels',dark)
    report['dark']=dark
    # These are image centres on a single detailed photograph only.
    report['recess']={k:centroid(r[k]).tolist() for k in ['recess','inner','notch','other']}
    print('Recess centres',report['recess'])
    Path('src/layers.json').write_text(json.dumps(report,separators=(',',':'))+'\n')


if __name__=='__main__':
    run()
