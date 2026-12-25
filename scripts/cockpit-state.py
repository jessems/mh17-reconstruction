"""Independent photo comparisons. Run from the project root with Python 3."""
import csv
import hashlib
import json
from pathlib import Path
import cv2 as cv
import numpy as np
from scipy.optimize import least_squares
from PIL import Image
import behind as field

root = Path('evidence/cockpit-state')
data = json.loads(Path('src/cockpit-state.json').read_text())
sources = {r['id']: r for r in csv.DictReader((root/'sources.csv').open())}
for row in sources.values():
    assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest() == row['sha256']
cams = json.loads(Path('evidence/aircraft/cameras.json').read_text())['nose']
cams['X16'] = dict(cams['H16'], size=[5184,3456], focal=2.88*cams['H16']['focal'])
for camera in cams.values():
    camera['M'] = np.array(camera['M'])
    camera['c'] = np.array(camera['size']) / 2
norm = field.norm


def table(file, headers, rows):
    with (root/(file+'.csv')).open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(headers.split())
        for row in rows:
            w.writerow([round(float(v),6) if isinstance(v,(float,np.floating)) else v for v in row])


def project(n,x):
    cam = cams[n]
    t = cam['M'][:,:3] @ x + cam['M'][:,3]
    assert t[2] > 0
    return t[:2]*cam['focal']/t[2] + cam['c']


def triangulate(group,obs):
    if group == 'panel':
        q = {n:np.array(y)/2 for n,y in obs.items() if n.startswith('J')}
        x,_ = field.triangulate(q)
        return x,{n:2*field.project(field.views[n],x,field.focal) for n in q}
    # Scale X16 errors into H16 working pixels for the joint camera fit.
    names = [n for n in obs if n in cams]
    def residual(x):
        return np.ravel([(project(n,x)-obs[n])/(2.88 if n=='X16' else 1) for n in names])
    A=[]
    for n in names:
        m = cams[n]['M']
        v = (obs[n]-cams[n]['c'])/cams[n]['focal']
        A.extend(m[:2]-v[:,None]*m[2])
    a = np.array(A)
    x0 = np.linalg.lstsq(a[:,:3],-a[:,3],rcond=None)[0]
    x = least_squares(residual,x0).x
    return x,{n:project(n,x) for n in names}


def affine(x,y,i):
    # Diagnostic only. A 3D-to-image affine map does not enforce camera rigidity.
    m = np.c_[x,np.ones(len(x))]
    j = np.arange(len(x)) != i
    assert np.linalg.matrix_rank(m[j])==m.shape[1]
    return m[i]@np.linalg.lstsq(m[j],y[j],rcond=None)[0]


def study():
    rows,readings,excluded,transfers,summary=[],[],[],[],[]
    model={}
    for part,cutoff,targets in [('panel',6,['H03','X16','H12']),('roof',3,['L08','D295'])]:
        group=data[part]
        points={}
        for tag,d in group.items():
            x,pred=triangulate(part,d)
            miss={n:norm(y-d[n]) for n,y in pred.items()}
            err=max(e/(2.88 if n=='X16' else 1) for n,e in miss.items())
            for n,y in pred.items():
                readings.append([part,tag,n,*d[n],*y,miss[n]])
                if len(pred)>=3:
                    q,_=triangulate(part,{i:p for i,p in d.items() if i!=n})
                    alt=2*field.project(field.views[n],q,field.focal) if part=='panel' else project(n,q)
                    excluded.append([part,tag,n,*alt,norm(alt-d[n])])
            rows.append([part,tag,len(pred),*x,err,int(err<=cutoff)])
            points[tag]=dict(x=x,error=err,keep=bool(err<=cutoff),obs=d)
        model[part]=points
        for t in targets:
            for limit in ([4,6,12,25,None] if part=='panel' else [2,3,5,None]):
                tags=[k for k,v in points.items() if t in v['obs'] and (limit is None or v['error']<=limit)]
                if len(tags)<6:continue
                x=np.array([points[k]['x'] for k in tags])
                y=np.array([group[k][t] for k in tags])
                ref='J012' if part=='panel' else 'D590'
                flat=np.array([group[k][ref] for k in tags])
                if limit==cutoff:
                    print(part,t,'kept',len(tags),tags)
                for method in ['3D affine','2D homography']:
                    errors=[]
                    for i,k in enumerate(tags):
                        if method=='3D affine':
                            pred=affine(x,y,i)
                        else:
                            use=np.arange(len(tags))!=i
                            h=cv.findHomography(flat[use],y[use],0)[0]
                            pred=field.warp(h,flat[[i]])[0]
                        e=norm(pred-y[i])
                        errors.append(e)
                        transfers.append([part,t,limit or 'all',method,k,*y[i],*pred,e])
                        if limit==cutoff and method=='3D affine':
                            points[k].setdefault('test',{})[t]=dict(xy=pred,miss=e)
                    summary.append([part,t,limit or 'all',method,len(tags),np.median(errors),max(errors)])
    table('positions','part mark views x y z max_working_px retained',rows)
    table('readings','part mark view x y predicted_x predicted_y error_px',readings)
    table('omissions','part mark excluded_view predicted_x predicted_y error_px',excluded)
    table('transfer','part target limit method excluded_mark x y predicted_x predicted_y error_px',transfers)
    table('sensitivity','part target limit method count median_px max_px',summary)
    return model


def colors():
    rows=[]
    for n in ['L08','D295']:
        im=np.array(Image.open(sources[n]['path']))
        for tag in ['open','tear','round']:
            x,y=np.rint(data['roof'][tag][n]).astype(int)
            for radius in [1,2,3]:
                for offset in [-38,-30,-22]:
                    def rgb(X):
                        return np.median(im[y-radius:y+radius+1,X-radius:X+radius+1],axis=(0,1))
                    p,a,b=rgb(x),rgb(40),rgb(x+offset)
                    rows.append([n,tag,x,y,2*radius+1,offset,*p,*a,*b,norm(p-a),norm(p-b)])
    table('color','view mark x y width sheet_dx r g b backdrop_r backdrop_g backdrop_b sheet_r sheet_g sheet_b distance_backdrop distance_sheet',rows)


def windows():
    # The two selected voids are photo features. There is no assumption that
    # either entire window or every remaining patch has been recovered.
    rows,match,check=[],[],[]
    guides={}
    for side in ['left','right']:
        guides[side]=[]
        for i in range(4):
            obs={n:pts[side+'Frame'][i] for n,pts in data['windows'].items()}
            x,y=triangulate('nose',obs)
            guides[side].append(x)
            check.append([side,i,*x,norm(y['X16']-obs['X16'])/2.88,norm(y['H12']-obs['H12'])])
        masks=[]
        for n,scale in [('X16',2.88),('H12',1)]:
            d=data['windows'][n]
            frame=np.float32(d[side+'Frame'])
            trace=np.float32(d[side+'Gap'])
            # Area ratios in the image plane. Rasterize at 4x for edge trials.
            def mask(a):
                z=np.zeros(tuple(np.int32((frame.max(0)-frame.min(0)+60)[::-1]*4)),np.uint8)
                return cv.fillPoly(z,[np.rint((a-frame.min(0)+30)*4).astype('int32')],1)
            rim=mask(frame)
            gap=mask(trace)
            unit=np.float32([[0,0],[600,0],[600,400],[0,400]])
            warp=cv.getPerspectiveTransform(frame,unit)
            poly=field.warp(warp,trace)
            masks.append(cv.fillPoly(np.zeros((400,600),np.uint8),[np.rint(poly).astype('int32')],1))
            for px in [-3,-2,-1,0,1,2,3]:
                k=round(abs(px)*scale*4)*2+1
                kernel=cv.getStructuringElement(cv.MORPH_ELLIPSE,(k,k))
                new=(cv.erode if px<0 else cv.dilate)(gap,kernel)
                rows.append([n,side,px,cv.contourArea(frame),cv.contourArea(trace),
                             cv.contourArea(trace)/cv.contourArea(frame),np.sum(new&rim)/np.sum(rim)])
        u,v=masks
        match.append([side,np.mean(u),np.mean(v),np.sum(u&v)/np.sum(u|v)])
    table('windows','view aircraft_side offset_work_px frame_px2 trace_px2 nominal_fraction test_fraction',rows)
    table('overlap','aircraft_side X16_normalized H12_normalized intersection_over_union',match)
    table('guides','aircraft_side corner X Y Z H16_work_px H12_px',check)
    return guides


def slot(archive):
    # Constrain a local plane with three independently triangulated rim points.
    # Map interior colours to J007 under the hypothesis that they lie on it.
    import zipfile, io
    group=data['slot']
    origin={n:np.array(list(map(int,sources[n+'-native']['native_crop'].split()))[:2]) for n in group}
    points=[]
    checks=[]
    for i in range(5):
        uv={n:(origin[n]+v['marks'][i]+.5)/field.scale for n,v in group.items()}
        x,e=field.triangulate(uv)
        points.append(x)
        for n,z in uv.items():
            delta=field.scale*(field.project(field.views[n],x,field.focal)-z)
            checks.append([i,n,*x,*delta,norm(delta)])
    table('rim','index view X Y Z dx dy error_px',checks)
    stats,tests,model=[],[],{}
    for n,v in group.items():
        im=np.array(Image.open(sources[n+'-native']['path']))
        if archive:
            with zipfile.ZipFile(archive) as z:
                raw=z.read(field.front[n]['source'])
            assert hashlib.sha256(raw).hexdigest()==sources[n+'-native']['source_sha256']
            crop=Image.open(io.BytesIO(raw)).crop(tuple(map(int,sources[n+'-native']['native_crop'].split())))
            np.testing.assert_array_equal(crop,im)
        mask=cv.fillPoly(np.zeros(im.shape[:2],np.uint8),[np.int32(v['outline'])],1)
        r,g,b=im.astype(int).transpose(2,0,1)
        model[n]={}
        for choice in [(0,1,3),(0,1,2),(0,1,4)]:
            a,b1,c=[points[i] for i in choice]
            normal=np.cross(b1-a,c-a)
            m=field.views[n]
            camera=-m[:,:3].T@m[:,3]
            def warp(xy):
                rays=field.rays((xy+origin[n]+.5)/field.scale,field.focal)
                vec=np.c_[rays,np.ones(len(xy))]@m[:,:3]
                world=camera+vec*(((a-camera)@normal)/(vec@normal))[:,None]
                return field.project(field.views['J007'],world,field.focal)*field.scale-origin['J007']-.5
            label=''.join(map(str,choice))
            for i,(u,w) in enumerate(zip(warp(np.array(v['marks'])),group['J007']['marks'])):
                tests.append([label,n,i,int(i in choice),*u,*w,norm(u-w)])
            for margin in [1,3,5]:
                inside=cv.erode(mask,np.ones((margin*2+1,)*2,np.uint8)).astype(bool)
                for threshold in [5,10,15,20]:
                    y,x=np.where(inside&(g-np.maximum(r,b)>=threshold))
                    if not len(x):continue
                    xx=warp(np.c_[x,y])[:,0]
                    q=np.percentile(xx,[10,50,90])
                    stats.append([label,n,margin,threshold,len(x),inside.sum(),np.median(x),*q])
                    if label=='013' and margin==3 and threshold==10:
                        model[n]=dict(raw=float(np.median(x)),aligned=q,count=len(x),area=int(inside.sum()))
    table('alignment','plane view index used J007_x J007_y read_x read_y miss_px',tests)
    table('slot','plane view margin_px threshold count region_px median_x J007_p10 J007_p50 J007_p90',stats)
    return model


def package():
    # Compact, deterministic display samples. The calculation uses full coordinates.
    import base64,io
    config={
        'H16':(0,0,1800,1200,414),
        'front':(1430,790,3400,1420,825),
        'H12':(320,80,860,275,540),
        'J012':(300,65,2048,1152,505),
        'H03':(388,177,955,487,467),
        'D590':(250,50,957,460,440),
        'L08':(110,0,770,568,410),
        'D295':(230,0,1150,788,405),
        'side':(3600,1350,4500,2220,325)
    }
    photos={}
    for name,(l,t,r,b,width) in config.items():
        k='X16-'+name if name in ['front','side'] else name
        im=Image.open(sources[k]['path'])
        if k==name:im=im.crop((l,t,r,b))
        assert im.size==(r-l,b-t)
        if im.width!=width:im=im.resize((width,round(width*im.height/im.width)),Image.Resampling.LANCZOS)
        buf=io.BytesIO()
        im.save(buf,format='WEBP',method=6,quality=55)
        photos[name]=dict(box=[l,t,r,b],uri=base64.b64encode(buf.getvalue()).decode())
    for name in data['slot']:
        im=Image.open(sources[name+'-native']['path'])
        buf=io.BytesIO()
        im.save(buf,format='WEBP',method=6,quality=78)
        photos[name+'-slot']=dict(box=[0,0,*im.size],uri=base64.b64encode(buf.getvalue()).decode())
    clouds={}
    for name,n,count in [('nose','H16',10500),('panel','J012',4850)]:
        src=json.loads(Path('evidence/aircraft/'+name+'-points.json').read_text())
        # Retain more samples around the windscreen region than the lower nose.
        rot=(cams[n]['M'] if name=='nose' else field.views[n])[:,:3]
        raw=np.array([v[1:7] for v in src])
        quality=np.array([len(v[-1]) for v in src],float)**.5
        if name=='nose':
            quality[(raw[:,:3]@rot[1])<np.median(raw[:,:3]@rot[1])]*=3
        sub=np.random.default_rng(1707).choice(len(raw),count,replace=False,p=quality/quality.sum())
        x=raw[sub,:3];r,g,b=raw[sub,3:].astype(np.int32).T
        col=((r>>3)<<11)+((g>>2)<<5)+(b>>3)
        lo=x.min(0);step=(x.max(0)-lo)/65535
        packed=np.c_[np.round((x-lo)/step),col].astype('<u2')
        clouds[name]=dict(base=lo,step=step,basis=rot,points=base64.b64encode(packed.tobytes()).decode())
    return dict(photos=photos,clouds=clouds)


if __name__=='__main__':
    import argparse
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--archive',type=Path,help='Verify four native crops against the July 23 ZIP')
    native=slot(cli.parse_args().archive)
    marks=study()
    colors()
    guides=windows()
    def encode(p):
        if isinstance(p,np.ndarray):return p.round(8).tolist()
        return p.item()
    (root/'model.json').write_text(json.dumps(dict(**marks,slot=native,guides=guides,windows=data['windows']),default=encode,allow_nan=False,separators=(',',':'))+'\n')
    (root/'preview.json').write_text(json.dumps(package(),default=lambda x:x.tolist(),separators=(',',':'))+'\n')
