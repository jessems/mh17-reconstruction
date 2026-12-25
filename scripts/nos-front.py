"""Screen NOS carousel reproductions and compare features in front views.
Run from repository root with the archive root as the first argument.
"""
import os
from pathlib import Path
import csv, hashlib, json, sys
import numpy as np
import cv2 as cv

cv.setNumThreads(1)
E = Path('evidence')
A = E/'nos-front'
R = Path(sys.argv[1]) if len(sys.argv)>1 else Path(os.environ.get('MH17_RESEARCH', 'research'))
W = R/'outside'/'nos-front'


def write_table(name, rows):
    with (A/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def verify_sources(archive):
    with (A/'sources.csv').open() as f:
        for r in csv.DictReader(f):
            paths=[Path(r['local'])] if r['local'] else []
            if archive: paths.append(R/r['archive'])
            for path in paths:
                assert hashlib.sha256(path.read_bytes()).hexdigest()==r['sha256'], path
                assert cv.imread(str(path),0).shape==(int(r['height']),int(r['width'])), path


def photos():
    for p in sorted(E.rglob('*.jpg')):
        if p.parent != A:
            yield str(p), cv.imread(str(p),0)
    for p in sorted((R/'outside').glob('i?_*.jpg')):
        yield f'outside/{p.name}', cv.imread(str(p),0)
    import pymupdf as fitz
    for pdf in ['dsb','nlr']:
        doc=fitz.open(str(R/(pdf+'.pdf')))
        seen=set()
        for page in doc:
            for xref,_,w,h,*_ in page.get_images():
                if xref in seen or min(w,h)<250 or max(w,h)<500: continue
                seen.add(xref)
                img=doc.extract_image(xref)['image']
                yield f'{pdf}.pdf p{page.number+1} xref{xref}', cv.imdecode(np.frombuffer(img,np.uint8),0)


def features(im):
    s = min(1, 760/max(im.shape))
    a = cv.resize(im,None,fx=s,fy=s,interpolation=cv.INTER_AREA)
    k, desc = cv.SIFT_create(nfeatures=1300).detectAndCompute(a,None)
    if len(k)<5:return None
    return a,np.array([p.pt for p in k],np.float32),desc


def compare(f,g):
    im,x,d=f
    target,y,e=g
    m=cv.BFMatcher().knnMatch(d,e,k=2)
    matches=[a for a,b in m if a.distance<.74*b.distance]
    if len(matches)<8:return None
    u=np.array([x[a.queryIdx] for a in matches])
    v=np.array([y[a.trainIdx] for a in matches])
    M,keep=cv.estimateAffinePartial2D(u,v,ransacReprojThreshold=2)
    if M is None or keep.sum()<6 or not .25 < np.linalg.norm(M[0,:2]) < 4:return None
    projected=cv.warpAffine(im,M,target.shape[::-1],borderValue=0)
    mask=cv.warpAffine(np.ones_like(im),M,target.shape[::-1],borderValue=0).astype(bool)
    if mask.mean()<.05 or projected[mask].std()<1 or target[mask].std()<1:return None
    return dict(candidates=len(matches),similarity_inliers=int(keep.sum()),
      overlap_fraction_of_reference=round(mask.mean(),5),
      correlation=round(float(np.corrcoef(projected[mask],target[mask])[0,1]),5))


def screen():
    tests={p.stem:features(cv.imread(str(p),0)) for p in sorted(W.glob('NOS*.webp'))}
    records=[];checked=[]
    for name,im in photos():
        if im is None: continue
        f=features(im)
        if not f: continue
        checked.append(name)
        for key,g in tests.items():
            row=compare(g,f)
            if row:
                row=dict(image=key,reference=name,**row)
                records.append(row)
                if row['similarity_inliers']>=20: print(row,flush=True)
    write_table('screen.csv', records)
    (A/'screen-references.txt').write_text('\n'.join(checked)+'\n')



def map_crop(points):
    # The crop comes from the same exposure as D609. Recover its scale and offset
    # from image features outside 45-pixel disks around the test marks.
    a=cv.imread(str(A/'NOS08.webp'),0)
    b=cv.imread(str(E/'aircraft/D609.jpg'),0)
    mask=np.full(a.shape,255,np.uint8)
    for x,y in points:
        cv.circle(mask,(x,y),45,0,-1)
    sift=cv.SIFT_create(nfeatures=6000)
    u,d=sift.detectAndCompute(a,mask)
    v,e=sift.detectAndCompute(b,None)
    pairs=[i for i,j in cv.BFMatcher().knnMatch(d,e,k=2) if i.distance<.72*j.distance]
    x=np.array([u[i.queryIdx].pt for i in pairs])+0.5
    y=np.array([v[i.trainIdx].pt for i in pairs])+0.5
    M,keep=cv.estimateAffine2D(x,y,ransacReprojThreshold=1.5)
    keep=keep.ravel().astype(bool)
    residual=np.linalg.norm(x@M[:,:2].T+M[:,2]-y,axis=1)
    stats=dict(affine=M.tolist(),nCandidates=len(pairs),retained=int(keep.sum()),
               median=float(np.median(residual[keep])),p90=float(np.percentile(residual[keep],90)))
    return points@M[:,:2].T+M[:,2],stats


def bulkhead():
    from scipy.optimize import least_squares
    abc=json.loads((E/'abc04/pose.json').read_text())['camera']
    views=['H12','H16','D609','ABC04']
    cams=json.loads((E/'aircraft/cameras.json').read_text())['nose']
    cams['ABC04']=abc
    def project(key,p):
        cam=cams[key]
        q=np.asarray(cam['M'])@np.r_[p,1]
        assert q[2]>0
        a=q[:2]/q[2]
        return np.asarray(cam['size'])/2+cam['focal']*a*(1+cam['k']*(a@a))

    # Approximate centres of visible dark regions, in pixels from top left.
    nos=np.array([[1327,209],[1308,382],[1285,469]])
    d,stats=map_crop(nos)
    full=np.array([[3076,1810],[3038,2124],[2997,2284]])
    xy={'NOS08':nos,'D609':d,'H16':full/2.88,'H16native':full,
        'ABC04':np.array([[1158,304],[1164,358],[1162,388]]),
        'H12':np.array([[767,370],[756,455],[743,499]])}
    result=dict(crop=stats,camera=abc,points=[],controls=[])
    def locate(name, obs, role):

        fits={}
        for omit in views:
            keys=[k for k in views if k!=omit]
            def residual(x):
                return np.concatenate([project(k,x)-obs[k] for k in keys])
            H=[];centers=[]
            for k in keys:
                cam=cams[k];M=np.asarray(cam['M'])
                centers.append(-M[:,:3].T@M[:,3])
                u=(obs[k]-np.asarray(cam['size'])/2)/cam['focal']
                H.extend(M[:2]-u[:,None]*M[2])
            H=np.array(H)
            seed=np.linalg.lstsq(H[:,:3],-H[:,3],rcond=None)[0]
            p=least_squares(residual,seed).x
            rays=p-centers;rays/=np.linalg.norm(rays,axis=1)[:,None]
            angle=np.degrees(np.arccos(np.min(abs(rays@rays.T))))
            predict=project(omit,p)
            fits[omit]=dict(xyz=p.tolist(),prediction=predict.tolist(),error=float(np.linalg.norm(predict-obs[omit])),
                 maxTrainError=float(np.max(np.linalg.norm(residual(p).reshape(-1,2),axis=1))),angle=float(angle))
        result[role].append(dict(name=name,obs=obs,fits=fits))

    for i,name in enumerate(('upper','middle','lower')):
        locate(name,{k:arr[i].tolist() for k,arr in xy.items()},'points')

    # Corresponding image picks for the 13 comparison features. The suggested
    # neighbourhoods in NOS08 were checked against H12/H16 projections.
    picks={'green-ring':[1284,105], 'connector-base':[1220,165], 'top-tab':[1350,142],
           'rim-upper':[1427,231], 'rim-middle':[1455,281], 'rim-lower':[1487,397],
           'oval-plate':[1491,503], 'red-disc':[1286,557], 'row-left':[1236,405],
           'row-right':[1331,402], 'bolt':[1325,345], 'latch':[1434,337], 'bar-base':[1179,365]}
    with (E/'abc04/damage-picks.csv').open() as f:
        for row in csv.DictReader(f):
            if row['role']!='control':continue
            name=row['id']
            obs={k:[float(row[k+'_'+c]) for c in 'xy'] for k in ('H12','X16','ABC04')}
            obs['H16native']=obs.pop('X16')
            obs['H16']=(np.array(obs['H16native'])/2.88).tolist()
            obs['NOS08']=picks[name]
            obs['D609']=(np.array(stats['affine'])@np.r_[picks[name],1]).tolist()
            locate(name,obs,'controls')
    rows=[]
    for role in ('controls','points'):
        for mark in result[role]:
            for omitted,fit in mark['fits'].items():
                u,v=mark['obs'][omitted];x,y=fit['prediction']
                rows.append(dict(role=role,mark=mark['name'],omitted=omitted,u=u,v=v,x=x,y=y,
                                 dx=x-u,dy=y-v,error=fit['error'],maxTrain=fit['maxTrainError'],angle=fit['angle']))
    write_table('predictions.csv',rows)
    comparison=[]
    for key in views:
        rr=[r for r in rows if r['omitted']==key]
        controls=[r for r in rr if r['role']=='controls']
        err=np.array([[r['dx'],r['dy']] for r in controls])
        for r in rr:
            # Exclude the control being assessed from its own baseline.
            shift=np.median([[v['dx'],v['dy']] for v in controls if v['mark']!=r['mark']],axis=0)
            rem=np.array([r['dx'],r['dy']])-shift
            comparison.append(dict(omitted=key,role=r['role'],mark=r['mark'],baseline_dx=shift[0],
                                   baseline_dy=shift[1],remaining_error=float(np.linalg.norm(rem))))
        print(key,'controls, median offset and error',np.median(err,axis=0),np.median(np.linalg.norm(err,axis=1)))
        print('targets',[(round(r['dx'],2),round(r['dy'],2),round(r['error'],2)) for r in rr if r['role']=='points'])

    write_table('baseline.csv',comparison)
    (A/'bulkhead.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    verify_sources('--screen' in sys.argv)
    bulkhead()
    if '--screen' in sys.argv: screen()
