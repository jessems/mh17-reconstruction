"""Photographic surface tests at F. Run in the project root."""
import argparse
import csv
import hashlib
import io
import json
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.signal import correlate

import joins
from joins import cam, repeat, unit, norm

spec = json.loads(Path('src/texture.json').read_text())
out = Path('evidence/texture')
views = spec['views']
source = views[0]
pair = spec['pair']
others = views[1:] + spec['extra']
a = joins.Area('gap')
assert views == joins.primary
boxes = json.loads(Path('src/edge-depth.json').read_text())['boxes']
boxes['J008'] = joins.box('gap','J008').tolist()
images = {}
obs = {k:{n:(np.array(q)+boxes[n][:2]).tolist() for n,q in zip(views,p)}
       for k,p in spec['marks'].items()}
obs.update({k:joins.edge[k] for k in 'F S hole G D E U crest dull paint_top paint_low'.split()})


def save(name,head,rows):
    with (out/(name+'.csv')).open('w',newline='') as stream:
        writer = csv.writer(stream,lineterminator='\n')
        writer.writerow(head.split())
        for row in rows:
            assert len(row)==len(head.split()),row
            writer.writerow([round(float(p),8) if isinstance(p,(float,np.floating)) else p for p in row])


def dump(name,data):
    def encode(v):
        return v.tolist() if isinstance(v,np.ndarray) else v.item()
    (out/(name+'.json')).write_text(json.dumps(data,default=encode,allow_nan=False,separators=(',',':'))+'\n')


def verify(archive):
    rows = []
    def records(name):
        return csv.DictReader(Path('evidence/'+name+'/sources.csv').read_text().splitlines())
    hashes = {r['path']:r['sha256'] for group in ['edge-depth','joins'] for r in records(group)}
    for n in [source]+others:
        path = str(joins.filename('gap',n))
        meta = cam.front[n]
        photo = Image.open(path)
        digest = hashlib.sha256(Path(path).read_bytes()).hexdigest()
        assert hashes[path]==digest
        if archive:
            with zipfile.ZipFile(archive) as z:
                raw = z.read(meta['source'])
            assert hashlib.sha256(raw).hexdigest()==meta['sourceHash']
            orig = Image.open(io.BytesIO(raw))
            assert orig.size==(4608,2592)
            assert np.array_equal(orig.crop(boxes[n]),photo)
        images[n] = np.asarray(photo.convert('L'),float)
        rows.append([n,path,*boxes[n],digest,meta['source'],meta['sourceHash']])
    save('sources','view path left top right bottom sha256 source source_sha256',rows)


def fit(k,names):
    xyz,_ = cam.triangulate({n:(np.array(obs[k][n])+.5)/cam.scale for n in names})
    return (xyz-a.center)@a.basis/unit


def plane(points):
    u,v,w = np.array(points)
    vec = np.cross(v-u,w-u)
    vec /= vec[2]
    return vec,u@vec


def anchored(names):
    return plane([fit(k,names) for k in spec['anchors']])


def measurements():
    xyz = {}
    reads = []
    for k,marks in obs.items():
        xyz[k] = fit(k,views)
        twoview = fit(k,pair)
        for n in views:
            loc = np.array(marks[n])-boxes[n][:2]
            q = a.pixel(n,xyz[k])
            b = a.pixel(n,twoview)
            gone = fit(k,[j for j in views if j!=n])
            other = a.pixel(n,gone)
            reads.append([k,n,*loc,*marks[n],*xyz[k],*q,norm(q-loc),*b,norm(b-loc),*other,norm(other-loc)])
    save('marks','mark view u v original_u original_v x y z fitted_u fitted_v error pair_u pair_v pair_error omitted_u omitted_v omitted_error',reads)
    return xyz


def plane_limits(bodies):
    # Every feasible z+p*x+q*y=h arrangement is a union of closed sign
    # cells in (p,q,h). A vertical plane is excluded by a noncollinear
    # triangle over three entire regions. Each feasible cell is bounded.
    # Extremal p occurs at a vertex, i.e. three independent contacts.
    # Include multiple contacts on one body. Stream the triples in batches.
    import itertools
    for b,c,d in itertools.combinations(bodies,3):
        area = np.cross((c[None]-b[:,None])[:,:,None],(d[None]-b[:,None])[:,None])[...,2]
        if area.max() < -1e-7 or area.min() > 1e-7:
            break
    else:
        raise ValueError('No bound on tilt')
    v = np.vstack(bodies)
    lo = hi = None
    tr = np.column_stack(np.triu_indices(len(v),1))
    for i in range(len(v)-2):
        b,c = v[tr[tr[:,0]>i]].transpose(1,0,2)
        vec = np.cross(b-v[i],c-v[i])
        vec = vec[abs(vec[:,2])>1.e-12]
        vec /= vec[:,2:]
        for block in bodies:
            d = vec@(block-v[i]).T
            vec = vec[(d.max(1)>=-1.e-8)&(d.min(1)<=1.e-8)]
            if not len(vec):
                break
        if not len(vec):
            continue
        low,high = vec[vec[:,0].argmin()],vec[vec[:,0].argmax()]
        if lo is None or low[0]<lo[0][0]:
            lo = low,low@v[i]
        if hi is None or high[0]>hi[0][0]:
            hi = high,high@v[i]
    return [] if lo is None else [lo,hi]


def geometry():
    records,witness = [],[]
    body = joins.regions(a,obs)
    for w in spec['widths']:
        for tag,group in spec['groups'].items():
            b = {k:body(k,w,4) for k in group.split()}
            missing = [k for k,t in b.items() if not len(t)]
            ends = [] if missing else plane_limits(list(b.values()))
            state = 'missing' if missing else 'possible' if ends else 'excluded'
            angles = [np.degrees(np.arctan(axis[0])) for axis,_ in ends]
            records.append([tag,w,group,state,' '.join(missing),*(angles or ['',''])])
            for label,(axis,h) in zip(['min','max'],ends):
                for k,region in b.items():
                    q = joins.contact(region,axis,h)
                    error = max(np.max(abs(joins.project(n,a.world(q))-obs[k][n])) for n in views)
                    assert error < w+.005
                    witness.append([tag,w,label,k,*axis,h,*q,error])
            print(tag,w,state,missing,np.round(angles,2),flush=True)
    save('planes','group width marks state missing min_angle max_angle',records)
    save('witnesses','group width bound mark nx ny nz h x y z max_abs_px',witness)


# Coordinates shared by all comparisons, including the displaced controls.
x0,y0,x1,y1 = 210,340,425,665
uv0 = np.mgrid[y0:y1,x0:x1][::-1].reshape(2,-1).T
shape = (y1-y0,x1-x0)


def rays_on_plane(uv,pl):
    xy = cam.rays((uv+boxes[source][:2]+.5)/cam.scale,cam.focal)
    direction = np.c_[xy,np.ones(len(uv))]@cam.views[source][:,:3]@a.basis
    eye = (repeat.geo.eye(source)-a.center)@a.basis/unit
    normal,h = pl
    return eye+direction*((h-eye@normal)/(direction@normal))[:,None]


def maps(pl):
    p = a.world(rays_on_plane(uv0,pl))
    return {n:(joins.project(n,p)-boxes[n][:2]).reshape(*shape,2) for n in others}


def calibration(m):
    # The six refits use image tracks outside the study crops. Their world
    # systems differ. Triangulate fresh anchors and re-intersect J007 rays.
    fx,k = m['factor']*cam.focal,m['k']
    rt = dict(zip(views,np.array(m['poses'])))
    def world(keys,names):
        xy = (np.array([[obs[j][n] for n in names] for j in keys])+.5)/cam.scale
        dirs = repeat.edge_refits.rays(xy,fx,k)
        return repeat.edge_refits.stereo(np.array([rt[n] for n in names]),xy,dirs,fx,k)[0]
    keys = 'G D E S'.split()
    anchor = world(spec['anchors'],pair)
    v = world(keys,views)
    normal = np.linalg.svd(v-v.mean(0),full_matrices=False)[2][-1]
    rt0 = rt[source]
    eye = -rt0[:,:3].T@rt0[:,3]
    normal *= np.sign(normal@(eye-v.mean(0)))
    right = rt0[0,:3]-normal*(rt0[0,:3]@normal)
    right /= norm(right)
    basis = np.stack([right,np.cross(right,normal),normal],axis=1)
    pl = plane((anchor-v.mean(0))@basis)
    axis = basis@pl[0]
    def loc(points):
        ray = repeat.edge_refits.rays((points+boxes[source][:2]+.5)/cam.scale,fx,k)
        direction = np.c_[ray,np.ones(len(ray))]@rt0[:,:3]
        unit_ray = direction/(direction@axis)[:,None]
        return eye+unit_ray*((anchor[0]-eye)@axis),unit_ray*m['pitch']
    return loc,rt,fx,k,np.degrees(np.arctan(pl[0][0]))


def refitted(m):
    loc,rt,fx,k,angle = calibration(m)
    xyz,_ = loc(uv0)
    res = {}
    for n in views[1:]:
        p = xyz@rt[n][:,:3].T+rt[n][:,3]
        xy = p[:,:2]/p[:,2:]
        uv = cam.principal+fx*xy*(1+k*(xy*xy).sum(1,keepdims=True))
        res[n] = (cam.scale*uv-.5-boxes[n][:2]).reshape(*shape,2)
    return angle,res


def warp(n,grid):
    return map_coordinates(images[n],grid.transpose(2,0,1)[::-1],order=1,cval=-1,prefilter=False)


def cut(img,window,pad=0):
    x,y,w,h = window
    x -= x0
    y -= y0
    v = img[y-h-pad:y+h+1+pad,x-w-pad:x+w+1+pad]
    assert v.shape[:2]==(2*(h+pad)+1,2*(w+pad)+1)
    return v


def corr(u,v):
    assert v.min()>=0
    u,v = u-u.mean(),v-v.mean()
    return (u*v).sum()/np.sqrt((u*u).sum()*(v*v).sum())


def sweep(template,image):
    # Cross-correlation at each integer shift, with the exact local mean
    # and energy for each shifted target. No registration search at zero.
    h,w = template.shape
    def boxsum(z):
        p = np.pad(z,((1,0),(1,0))).cumsum(0).cumsum(1)
        return p[h:,w:]+p[:-h,:-w]-p[:-h,w:]-p[h:,:-w]
    numerator = correlate(image,template-template.mean(),mode='valid',method='fft')
    energy = boxsum(image*image)-boxsum(image)**2/(h*w)
    r = numerator/np.sqrt(np.maximum(energy,1.e-8)*template.var()*h*w)
    r[(boxsum(image<0)>0)|(energy<1.e-8)] = np.nan
    return r


def scores():
    pl = anchored(pair)
    base = images[source][y0:y1,x0:x1]
    grid = maps(pl)
    local = {n:warp(n,g) for n,g in grid.items()}
    broad = {n:warp(n,g) for n,g in maps(([0,0,1],0)).items()}
    lo,r = spec['shift']
    dy,dx = np.mgrid[-r:r+1,-r:r+1]
    rad = dx**2+dy**2
    controls = (rad>=lo*lo)&(rad<=r*r)
    def compare(results):
        keep = np.isfinite(results)
        assert keep[r,r]
        def best(mask):
            s = np.where(keep&mask,results,-np.inf)
            i,j = np.unravel_index(s.argmax(),s.shape)
            return [s[i,j],dx[i,j],dy[i,j]]
        return [results[r,r],*best(controls),np.sum(keep&controls),np.sum(controls&(results>=results[r,r])),*best(rad<=16)]
    rows,joint,scan = [],[],[]
    for name,(x,y,w,h) in spec['windows'].items():
        for scale in spec['scales']:
            window = [x,y,round(w*scale),round(h*scale)]
            u = cut(base,window)
            results = {}
            for n in others:
                v = cut(local[n],window)
                scores = sweep(u,cut(local[n],window,r))
                assert abs(corr(u,v)-scores[r,r])<1.e-7
                results[n] = scores
                p = cut(grid[n],window)
                wpx = norm(p[0,-1]-p[0,0])
                hpx = norm(p[-1,0]-p[0,0])
                far = cut(broad[n],window)
                rows.append([name,n,scale,*window,*compare(scores),corr(u,far) if far.min()>=0 else '',wpx,hpx])
            for label,names in [('other_pair',['J012','J014']),('three',views[1:])]:
                joint.append([name,label,scale,*compare(np.mean([results[n] for n in names],axis=0))])
    for y in range(spec['scan'][0][1],spec['scan'][-1][1]+1,2):
        x = int(np.rint(np.interp(y,*np.array(spec['scan']).T[::-1])))
        for hw in [10,14,18]:
            win = [x,y,hw,hw]
            u = cut(base,win)
            q = [sweep(u,cut(local[n],win,r)) for n in views[1:]]
            for label,z in zip(views[1:]+['three'],q+[np.mean(q,axis=0)]):
                scan.append([x,y,hw,label,*compare(z)])
    head = 'zncc best_other dx dy controls at_least_as_good best_within4 near_dx near_dy'
    save('scores','patch view scale x y half_w half_h '+head+' surround_zncc native_width native_height',rows)
    save('joint','patch views scale '+head,joint)
    save('scan','x y half view '+head,scan)
    checks = []
    four = anchored(views)
    other = [('four',1.,cam.radial,np.degrees(np.arctan(four[0][0])) ,maps(four))]
    for m in json.loads((repeat.out/'calibration.json').read_text())['models']:
        other.append(('refit',m['factor'],m['k'],*refitted(m)))
    for mode,f,k,angle,mapping in other:
        for n in views[1:]:
            v = warp(n,mapping[n])
            for label,w in spec['windows'].items():
                z = sweep(cut(base,w),cut(v,w,r))
                checks.append([mode,f,k,angle,label,n,*compare(z)])
    save('refits','fit focal_factor radial angle patch view '+head,checks)


def depth_study():
    # Compare the original projection with parallel translates. Give each
    # shifted control location access to exactly the same set of depths.
    pn,h = anchored(pair)
    base = images[source][y0:y1,x0:x1]
    zlist = np.arange(-spec['steps'],spec['steps']+1)*spec['dz']
    lo,r = spec['shift']
    dy,dx = np.mgrid[-r:r+1,-r:r+1]
    controls = (dx**2+dy**2>=lo*lo)&(dx**2+dy**2<=r*r)
    q = rays_on_plane(uv0,(pn,h))
    dq = rays_on_plane(uv0,(pn,h+1))-q
    windows = {k:spec['windows'][k] for k in spec['focus']}
    records,test,summary = [],[],[]
    names = views[1:]+['three']
    def go(z):
        p = a.world(q+dq*z)
        warped = []
        for n in views[1:]:
            g = (joins.project(n,p)-boxes[n][:2]).reshape(*shape,2)
            warped.append(warp(n,g))
        for k,window in windows.items():
            u = cut(base,window)
            rr = np.stack([sweep(u,cut(im,window,r)) for im in warped])
            result = np.concatenate([rr,rr.mean(0,keepdims=True)],axis=0)
            for n,s in zip(names,result):
                control = np.where(controls,s,-np.inf)
                assert np.isfinite(s).all()
                i,j = np.unravel_index(control.argmax(),s.shape)
                records.append([k,n,z,s[r,r],s[i,j],dx[i,j],dy[i,j],(control>=s[r,r]).sum()])
    for z in zlist:
        go(z)
    save('depth','patch view dz zncc best_other dx dy at_least_as_good',records)
    for k in windows:
        panel = []
        for n in names:
            group = [row for row in records if row[0]==k and row[1]==n]
            scores = np.array([row[3] for row in group])
            panel.append(scores)
            best = max(group,key=lambda row:row[4])
            summary.append([k,n,zlist[scores.argmax()],scores.max(),*best[2:3],*best[4:7]])
        for i,n in enumerate(names[:3]):
            train = np.delete(panel[:3],i,axis=0).mean(0)
            j = train.argmax()
            held = [row for row in records if row[0]==k and row[1]==n]
            rivals = max(r[4] for r in held)
            test.append([k,n,zlist[j],train[j],panel[i][j],held[j][4],rivals])
    save('best','patch view dz zncc rival_dz rival_zncc dx dy',summary)
    save('predict','patch test_view train_dz train_zncc test_zncc rival_there rival_any_depth',test)


def sensitivity():
    # For a different calibration use the exact same plane offset definition,
    # measured along that fit's own surrounding normal and in its own units.
    # Local xyz change affinely in plane intercept along each source ray.
    dz = np.arange(-spec['steps'],spec['steps']+1)*spec['dz']
    keys = ['band','cross','dot','space','spur','toe']
    variants = json.loads((repeat.out/'calibration.json').read_text())['models']
    uv = uv0.reshape(*shape,2)
    rows,tests = [],[]
    def default(names):
        axis,h = anchored(names)
        def loc(points):
            x = rays_on_plane(points,(axis,h))
            return a.world(x),a.world(rays_on_plane(points,(axis,h+1)))-a.world(x)
        return loc,{n:cam.views[n] for n in views},cam.focal,cam.radial
    for tag,setup in [('pair',default(pair)),('four',default(views))]+[('refit',calibration(v)[:4]) for v in variants]:
        loc,cams,f,k = setup
        for name in keys:
            x,y,w,h = spec['windows'][name]
            for scale in (spec['scales'] if tag=='pair' else [1]):
                window = [x,y,round(w*scale),round(h*scale)]
                points = cut(uv,window).reshape(-1,2)
                u = images[source][points[:,1],points[:,0]]
                u = u-u.mean()
                c,v = loc(points)
                scores = []
                for n in views[1:]:
                    # Project the whole stack in small batches.
                    r,t = cams[n][:,:3],cams[n][:,3]
                    p0,d = c@r.T+t,v@r.T
                    result = []
                    for levels in np.array_split(dz,8):
                        p = p0+d*levels[:,None,None]
                        xy = p[:,:,:2]/p[:,:,2:]
                        frame = cam.principal+f*xy*(1+k*(xy*xy).sum(-1,keepdims=True))
                        q = frame*cam.scale-.5-boxes[n][:2]
                        z = map_coordinates(images[n],q.transpose(2,0,1)[::-1],order=1,cval=-1,prefilter=False)
                        assert z.min()>=0
                        z -= z.mean(1,keepdims=True)
                        result.extend((z@u)/np.sqrt((u@u)*(z*z).sum(1)))
                    scores.append(result)
                mean = np.mean(scores,axis=0)
                j = mean.argmax()
                rows.append([tag,f/cam.focal,k,name,scale,dz[j],mean[j],mean[spec['steps']],*[dz[np.argmax(s)] for s in scores]])
    save('sensitivity','fit focal_factor radial patch scale best_dz peak zero J012_dz J015_dz J014_dz',rows)
    b = joins.regions(a,obs)
    pn,h = anchored(pair)
    for k in spec['marks']:
        xyz = fit(k,views)
        for w in spec['widths']:
            depth = b(k,w,4)@pn-h
            tests.append([k,w,xyz@pn-h,depth.min() if depth.size else '',depth.max() if depth.size else ''])
    save('offsets','mark width fitted_dz min_dz max_dz',tests)


def detail(xyz):
    import base64
    axis,h = anchored(pair)
    positions = {k:fit(k,pair) for k in spec['anchors']}
    rows = []
    for z in [0,.025,.0575]:
        gr = maps((axis,h+z))
        for n in [source]+others:
            im = images[source][y0:y1,x0:x1] if n==source else warp(n,gr[n])
            x,m,y = [cut(im,[*point,2,2]).mean() for point in spec['pale']]
            rows.append([n,z,x,m,y,m-max(x,y)])
    save('pale','view dz above interval below contrast',rows)
    # Small RGB tiles retain original pixels. The viewer computes a new
    # projection in the browser at the selected depth for each photograph.
    payload = {}
    for n in views:
        r,t = cam.views[n][:,:3],cam.views[n][:,3]
        transform = np.c_[r@a.basis,(r@a.center+t)/unit]
        left,top,right,bottom = spec['tiles'][n]
        photo = Image.open(joins.filename('gap',n)).crop((left,top,right,bottom))
        buf = io.BytesIO()
        photo.save(buf,'WEBP',lossless=True,method=6)
        assert np.array_equal(photo,Image.open(io.BytesIO(buf.getvalue())))
        payload[n] = dict(m=transform,box=boxes[n][:2],image=base64.b64encode(buf.getvalue()).decode('ascii'))
    dump('model',dict(cameras=payload,f=cam.focal*cam.scale,k=cam.radial,eye=(repeat.geo.eye(source)-a.center)@a.basis/unit,
                       plane=[*axis,h],anchors=positions,xyz=xyz,unit=unit,basis=a.basis,center=a.center))


def same_surface():
    # Does the apparent offset between two peaks require a change of
    # orientation? Intersect the ray segments with candidate planes that
    # also meet the four-photo constraints on the 10 local landmarks.
    pn,h = anchored(pair)
    body = joins.regions(a,obs)
    series = list(csv.DictReader((out/'depth.csv').open()))
    def spans(keys,loss):
        segments = {}
        for k in keys:
            values = np.array([[float(v[m]) for m in ['dz','zncc']]
                               for v in series if v['view']=='three' and v['patch']==k])
            z = values[values[:,1]>=values[:,1].max()-loss,0]
            assert np.diff(z).max(initial=0)<spec['dz']+1.e-7
            levels = np.unique([z.min(),z.max()])
            centre = np.array([spec['windows'][k][:2]])
            segments[k] = np.array([rays_on_plane(centre,(pn,h+j))[0] for j in levels])
        return segments
    rows,witness,comparison = [],[],[]
    selected = None
    for width in [2.5,4,6]:
        regions = {k:body(k,width,4) for k in spec['groups']['band'].split()}
        for count in [2,6]:
            for loss in [0,.01,.025,.05]:
                # Distinguish a geometric contact with a high-scoring
                # centre from the photometric score after tilting a box.
                segments = spans(spec['balance'][:count],loss)
                ends = plane_limits(list(regions.values())+list(segments.values()))
                angles = [np.degrees(np.arctan(axis[0])) for axis,_ in ends]
                rows.append([width,count,loss,'possible' if ends else 'excluded',*(angles or ['',''])])
                if not ends:
                    continue
                axis,off = ends[0]
                for k,v in regions.items():
                    x = joins.contact(v,axis,off)
                    error = max(abs(joins.project(n,a.world(x))-obs[k][n]).max() for n in views)
                    assert error < width+.005
                    witness.append([width,count,loss,'pick',k,*axis,off,*x,x@pn-h,error])
                for k,v in segments.items():
                    x = v[0] if len(v)==1 else joins.contact(v,axis,off)
                    assert abs(axis@x-off)<1.e-7
                    witness.append([width,count,loss,'centre',k,*axis,off,*x,x@pn-h,''])
                if (width,count,loss)==(4,6,.025):
                    selected = axis,off
    assert selected
    grid = maps(selected)
    base = images[source][y0:y1,x0:x1]
    lo,r = spec['shift']
    dy,dx = np.mgrid[-r:r+1,-r:r+1]
    control = (dx**2+dy**2>=lo*lo)&(dx**2+dy**2<=r*r)
    warped = [warp(n,grid[n]) for n in views[1:]]
    for k in spec['focus']:
        window = spec['windows'][k]
        u = cut(base,window)
        rr = [sweep(u,cut(v,window,r)) for v in warped]
        for n,s in zip(views[1:]+['three'],rr+[np.mean(rr,axis=0)]):
            assert np.isfinite(s).all()
            i,j = np.unravel_index(np.where(control,s,-np.inf).argmax(),s.shape)
            comparison.append([k,n,s[r,r],s[i,j],dx[i,j],dy[i,j],(control&(s>=s[r,r])).sum()])
    save('single','width patches loss state min_angle max_angle',rows)
    save('contacts','width patches loss kind mark nx ny nz h x y z dz max_abs_px',witness)
    save('reprojected','patch view zncc best_other dx dy at_least_as_good',comparison)


def diagonal():
    """A local minimum along the line is a stronger requirement than a
    correlation peak in the surrounding rectangle. Work in J007 pixels."""
    from itertools import product
    with (out/'contacts.csv').open() as stream:
        row = next(r for r in csv.DictReader(stream)
                   if r['width']=='4' and r['patches']=='6' and r['loss']=='0.025')
    shared = np.array([float(row[k]) for k in ['nx','ny','nz']]),float(row['h'])
    pn,h = anchored(pair)
    start,end = np.array([spec['marks'][k][0] for k in ['cross','tip']])
    levels = np.arange(-spec['steps'],spec['steps']+1)*spec['dz']
    profiles,shifts,limits = [],[],[]
    def values(left,right,trim,pads):
        along = np.linspace(left,right,21)[trim:21-trim]
        across = (right-left)[::-1]*[-1,1]/norm(right-left)
        uv = (along+np.array(pads)[:,None,None]*across).reshape(-1,2)
        p = rays_on_plane(uv,(pn,h))
        delta = rays_on_plane(uv,(pn,h+1))-p
        stack = np.vstack([(p+delta*levels[:,None,None]).reshape(-1,3),rays_on_plane(uv,shared)])
        stack = a.world(stack)
        vals = []
        for n in views:
            xy = joins.project(n,stack)-boxes[n][:2]
            z = map_coordinates(images[n],xy[:,::-1].T,order=1,cval=-1,prefilter=False)
            assert z.min()>=0
            vals.append(z.reshape(len(levels)+1,len(pads),len(along)).mean(-1))
        return np.stack(vals,axis=1)
    for trim in [0,3,5]:
        z = values(start,end,trim,range(-7,8))
        centre = z[:,:,6:9].mean(2)
        for width in [2,3,4,5,6]:
            side1 = z[:,:,6-width:8-width].mean(2)
            side2 = z[:,:,7+width:9+width].mean(2)
            strength = np.minimum(side1,side2)-centre
            good = strength[:-1].min(1)
            limits.append([trim,width,(good>0).sum(),good.max(),levels[good.argmax()],strength[-1].min()])
            if (trim,width)==(3,3):
                original = strength
                for i,level in enumerate([*levels,'shared']):
                    for j,n in enumerate(views):
                        profiles.append([level,n,side1[i,j],centre[i,j],side2[i,j],strength[i,j]])
    for shift in product([-2,0,2],repeat=4):
        z = values(start+shift[:2],end+shift[2:],3,[-4,-3,-1,0,1,3,4])
        strength = np.minimum(z[:,:,:2].mean(2),z[:,:,5:].mean(2))-z[:,:,2:5].mean(2)
        good = strength[:-1].min(1)
        i = good.argmax()
        if not any(shift):
            np.testing.assert_allclose(strength,original,atol=.00001)
        shifts.append([*shift,levels[i],good[i],*strength[i],strength[-1].min(),(good>0).sum()])
    save('diagonal','dz view flank1 centre flank2 darker_by',profiles)
    save('widths','trim flank levels_positive best_min best_dz shared_min',limits)
    save('perturb','start_dx start_dy end_dx end_dy best_dz best_min J007 J012 J015 J014 shared_min levels_positive',shifts)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--archive',type=Path,help='July 23 Flickr ZIP to check against source pixels')
    args = cli.parse_args()
    out.mkdir(exist_ok=True)
    verify(args.archive)
    xyz = measurements()
    geometry()
    scores()
    depth_study()
    sensitivity()
    detail(xyz)
    same_surface()
    diagonal()
