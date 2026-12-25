"""Photographic tests of candidate routes beside three apparent openings."""
import argparse
import csv
import itertools
import hashlib
import io
import json
import zipfile
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import maximum_filter, minimum_filter, gaussian_filter1d, map_coordinates

import repeat
from repeat import cam, unit, project, triangulate, norm

study = json.loads(Path('src/joins.json').read_text())
out = Path('evidence/joins')
primary = study['views']
geometry = json.loads((repeat.out/'geometry.json').read_text())
edge = json.loads(Path('src/edge-depth.json').read_text())['front']
out.mkdir(exist_ok=True)


def save_csv(name,header,rows):
    with (out/(name+'.csv')).open('w',newline='') as stream:
        w = csv.writer(stream,lineterminator='\n')
        w.writerow(header.split())
        w.writerows([[round(float(x),7) if isinstance(x,(float,np.floating)) else x for x in r] for r in rows])


def filename(g,n):
    if n=='J008':
        return out/'J008.png'
    if g=='gap':
        return Path('evidence/edge-depth')/(n+'.png')
    return repeat.out/(g+'-'+n+'.png')


def box(g,n):
    return np.array(repeat.areas[g]['boxes'][n] if n in primary else study['extraBoxes'][n])


@lru_cache(None)
def gray(g,n):
    return np.array(Image.open(filename(g,n)).convert('L'),dtype=np.float32)


def verify(archive):
    rows = []
    previous = {r['path']:r['sha256'] for r in csv.DictReader((repeat.out/'sources.csv').read_text().splitlines())}
    if not archive:
        previous.update({r['path']:r['sha256'] for r in csv.DictReader((out/'sources.csv').read_text().splitlines())})
    for n in primary+list(study['extraBoxes']):
        meta = cam.front[n]
        if archive:
            with zipfile.ZipFile(archive) as z:
                raw = z.read(meta['source'])
            assert hashlib.sha256(raw).hexdigest()==meta['sourceHash']
            original = Image.open(io.BytesIO(raw))
        for g,d in study['areas'].items():
            if n not in primary and n!=d['extra']:
                continue
            path = filename(g,n)
            b = box(g,n).tolist()
            if archive:
                crop = original.crop(b)
                if not path.exists() and n=='J008':
                    crop.save(path)
                assert np.array_equal(crop,Image.open(path))
            digest = repeat.digest_of(path)
            if str(path) in previous:
                assert digest==previous[str(path)]
            else:
                assert archive and n=='J008'
            rows.append([g,n,path,*b,digest,meta['source'],meta['sourceHash']])
    save_csv('sources','area view path left top right bottom sha256 source source_sha256',rows)


class Area:
    def __init__(self,g,margin=0):
        self.g = g
        settings = study['areas'][g]
        self.other = settings['extra']
        self.photos = {n:minimum_filter(gray(g,n),2*margin+1,mode='constant',cval=-1)
                       if margin else gray(g,n) for n in primary+[self.other]}
        self.routes = {k:v[1].split() for k,v in settings['routes'].items()}
        self.basis = np.array(geometry[g]['basis'])
        self.center = np.array(geometry[g]['center'])
        data = repeat.areas[g]
        raw = {**(edge if g=='gap' else {}),**data['controls'],**data['targets']}
        self.obs = {k:raw[k] for k in dict.fromkeys(sum(self.routes.values(),[]))}
        self.local = {}
        for k,marks in self.obs.items():
            assert list(marks)==primary
            x,_ = triangulate(marks,4)
            self.local[k] = (x-self.center)@self.basis/unit

    def world(self,pts):
        return self.center + unit*(pts@self.basis.T)

    def pixel(self,n,pts):
        return project(n,self.world(pts))-box(self.g,n)[:2]

    def sample(self,n,pts):
        q = self.pixel(n,pts)
        return map_coordinates(self.photos[n],q[...,::-1].T,order=1,cval=-1,prefilter=False)


def stations(a,route,step):
    # Exact vertices on the guide, equal increments within each leg.
    nodes = np.array([a.local[k] for k in route])
    legs = np.diff(nodes,axis=0)
    steps = np.ceil(norm(legs)/step).astype(int)
    knots = np.r_[0,steps.cumsum()]
    center = np.stack([np.interp(np.arange(knots[-1]+1),knots,col) for col in nodes.T],axis=1)
    distance = np.r_[0,norm(np.diff(center,axis=0)).cumsum()]
    tangent = gaussian_filter1d(np.gradient(center[:,:2],axis=0),.10/step,axis=0,mode='nearest')
    across = tangent[:,::-1]*[-1,1]/norm(tangent)[:,None]
    return center,across,distance,knots


def field(a,route,radius,step):
    center,across,dist,knots = stations(a,route,step)
    r = int(round(radius/step))
    idx = np.arange(-r,r+1)
    dx,dz = np.meshgrid(idx*step,idx*step,indexing='ij')
    inside = dx**2+dz**2 <= radius**2+1e-12
    du,dh = dx[inside],dz[inside]
    levels = np.full((len(dist),*inside.shape),-1,dtype=np.int16)
    extra = np.full_like(levels,-1)
    residual = np.full(levels.shape,1e3,dtype=np.float32)
    for start in range(0,len(dist),max(1,80000//len(du))):
        rows = slice(start,start+max(1,80000//len(du)))
        pts = np.repeat(center[rows,None,:],len(du),axis=1)
        pts[:,:,:2] += across[rows,None,:]*du[None,:,None]
        pts[:,:,2] += dh
        flat = pts.reshape(-1,3)
        lum = np.minimum.reduce([a.sample(n,flat) for n in primary])
        levels[rows,inside] = np.floor(lum.reshape(len(pts),-1))
        extra[rows,inside] = np.floor(a.sample(a.other,flat).reshape(len(pts),-1))
        for j,key in [(0,route[0]),(len(dist)-1,route[-1])]:
            if j in range(*rows.indices(len(dist))):
                q = pts[j-start]
                errs = [abs(a.pixel(n,q)+box(a.g,n)[:2]-a.obs[key][n]).max(1) for n in primary]
                residual[j,inside] = np.maximum.reduce(errs)
    return dict(center=center,across=across,dist=dist,knots=knots,levels=levels,
                residual=residual,extra=extra,step=step,drift=dx**2+dz**2)


def route_path(grid,allowance,trim,include_extra=False):
    levels,dist = grid['levels'],grid['dist']
    first = np.searchsorted(dist,trim)
    last = np.searchsorted(dist,dist[-1]-trim,side="right")
    band = levels[first:last].copy()
    if include_extra:
        band = np.minimum(band,grid['extra'][first:last])
    if trim==0:
        for j in (0,-1):
            band[j][grid['residual'][j]>allowance] = -1
    # A node is reached through one of the nine neighbouring offsets in
    # the preceding section. Maximise the minimum grey value on the path.
    v = band[0]
    for row in band[1:]:
        v = np.minimum(row,maximum_filter(v,size=3,mode='constant',cval=-1))
    bound = v.max()
    if bound < 0:
        return None
    # Among ties prefer the smallest summed squared offset from the guide.
    cost = np.where(band>=bound,grid['drift'][None],np.inf)
    for i in range(1,len(cost)):
        cost[i] -= maximum_filter(-cost[i-1],size=3,mode='constant',cval=-np.inf)
    assert np.isfinite(cost[-1]).any()
    q = np.unravel_index(cost[-1].argmin(),cost[-1].shape)
    path = [q]
    for m in cost[-2::-1]:
        x,y = q
        x0,y0 = max(0,x-1),max(0,y-1)
        b = m[x0:x+2,y0:y+2]
        ix,iy = np.unravel_index(b.argmin(),b.shape)
        q = x0+ix,y0+iy
        path.append(q)
    off = (np.array(path[::-1])-band.shape[1]//2)*grid['step']
    points = grid['center'][first:last].copy()
    points[:,:2] += grid['across'][first:last]*off[:,0:1]
    points[:,2] += off[:,1]
    return dict(score=int(bound),points=points,first=int(first),last=int(last-1))


def inspect(a,path):
    pts = path['points']
    cameras = primary+[a.other]
    vertices = [a.pixel(n,pts) for n in cameras]
    lengths = np.maximum.reduce([norm(np.diff(p,axis=0)) for p in vertices])
    counts = np.maximum(1,np.ceil(lengths*4).astype(int))
    steps = np.r_[0,counts.cumsum()]
    walk = np.stack([np.interp(np.arange(steps[-1]+1),steps,col) for col in pts.T],axis=1)
    scores = np.array([a.sample(n,walk) for n in cameras])
    ds = np.r_[0,norm(np.diff(walk,axis=0)).cumsum()]
    return walk,scores,ds,steps


def dump(filename,obj):
    def pack(x):
        if isinstance(x,np.ndarray):
            return x.round(9).tolist()
        return x.item()
    (out/(filename+'.json')).write_text(json.dumps(obj,default=pack,separators=(',',':'),allow_nan=False)+'\n')


def trial(a,route,k,grid,radius,step,width,trim,joint):
    tag = [a.g,k,radius,step,width,trim,5 if joint else 4]
    path = route_path(grid,width,trim,joint)
    if path is None:
        return tag+['no_fit']+['']*15,None
    q,grayvals,ds,ix = inspect(a,path)
    assert grayvals.min()>=0,tag
    assert int(np.floor(grayvals[:tag[-1],ix].min()))==path['score']
    worst,iw = np.unravel_index(grayvals[:4].argmin(),grayvals[:4].shape)
    ie = grayvals[4].argmin()
    # The intervals between grid nodes are checked separately at a fine spacing.
    first = q[0]
    last = q[-1]
    misses = [max(abs(project(n,a.world(x))-a.obs[j][n]).max() for n in primary)
              for j,x in [(route[0],first),(route[-1],last)]]
    if trim==0:
        assert max(misses)<width+1.e-6
    p = a.pixel(primary[worst],q[iw])+box(a.g,primary[worst])[:2]
    e = a.pixel(a.other,q[ie])+box(a.g,a.other)[:2]
    row = tag+['ok',path['score'],grayvals[:4].min(),primary[worst],*p,ds[iw]/ds[-1],
               a.other,grayvals[4].min(),*e,ds[ie]/ds[-1],*misses,ds[-1],len(q)]
    return row,(path,q,grayvals,ds,ix)


def route_study(quick=False):
    rows,paths,profiles = [],{},[]
    main = study['main']
    r,s,w,t = [main[j] for j in ['radius','step','allowance','trim']]
    for g in study['areas']:
        a = Area(g)
        paths[g] = {}
        for k,route in a.routes.items():
            tests = [(r,s)] if quick else [(r,s),(.10,s),(.30,s),(r,s*2),(r,s/2)]
            paths[g][k] = {}
            for radius,step in tests:
                grid = field(a,route,radius,step)
                settings = [(w,0,False),(w,0,True)]
                if (radius,step)==(r,s):
                    settings += [(4,0,False),(8,0,False),(w,t,False)]
                for width,trim,joint in settings:
                    row,result = trial(a,route,k,grid,radius,step,width,trim,joint)
                    rows.append(row)
                    if (radius,step,width,trim)!=(r,s,w,0):
                        continue
                    assert result is not None
                    p,q,z,d,ix = result
                    count = 5 if joint else 4
                    trace = dict(points=p['points'],score=p['score'],knots=grid['knots'],
                                 low=z.min(1),worst=q[z.argmin(1)],distance=d[z.argmin(1)]/d[-1])
                    paths[g][k][count] = trace
                    for i,x in enumerate(p['points']):
                        seg = z[:,ix[i]:ix[min(i+1,len(ix)-1)]+1]
                        profiles.append([g,k,count,i,d[ix[i]]/d[-1],*x,*seg.min(1)])
                del grid
            print('path',g,k,[(n,v['score'],round(v['low'][:4].min()),round(v['low'][4])) for n,v in paths[g][k].items()],flush=True)
    save_csv('routes','area route radius step allowance omit_ends views state grid_min dense_min4 camera u v fraction extra dense_extra extra_u extra_v extra_fraction first_px last_px length samples',rows)
    save_csv('profiles','area route views node fraction x y z min_J007 min_J012 min_J015 min_J014 min_extra',profiles)
    dump('paths',paths)


def reference_planes(refs):
    # A vertical plane cannot hit each of three projected boxes whose
    # oriented triangle area has fixed nonzero sign throughout the product.
    for a,b,c in itertools.combinations(refs,3):
        cross_z = np.cross((b[None]-a[:,None])[:,:,None],(c[None]-a[:,None])[:,None])[...,2]
        if cross_z.min()>1e-7 or cross_z.max()<-1e-7:
            break
    else:
        raise ValueError('Vertical plane has not been ruled out')
    # For a plane z + px + qy = h, each convex body must have vertices on
    # both sides or touching. Each fixed choice of signs gives a bounded
    # polyhedron in (p,q,h). Exhaust its possible three-contact vertices.
    v = np.vstack(refs)
    tr = np.array(list(itertools.combinations(range(len(v)),3)))
    x,y,z = v[tr].transpose(1,0,2)
    n = np.cross(y-x,z-x)
    use = abs(n[:,2])>1.e-12
    n = n[use]/n[use,2:]
    h = (x[use]*n).sum(1)
    for r in refs:
        d = n@r.T-h[:,None]
        ok = (d.min(1)<=1e-8)&(d.max(1)>=-1e-8)
        n,h = n[ok],h[ok]
    assert len(n)
    return n,h


def contact(vertices,n,h):
    d = vertices@n-h
    i,j = d.argmin(),d.argmax()
    assert d[i]<1e-7 and d[j]>-1e-7
    x = vertices[i]+(vertices[j]-vertices[i])*np.clip(-d[i]/(d[j]-d[i]),0,1)
    assert abs(x@n-h)<1e-7
    return x


def compare(planes,first,last):
    # Difference in signed heights along +z. Optimise each endpoint over its
    # own polytope. The lower envelope is concave and the upper convex in
    # (p,q,h), so their outer extrema occur among the reference planes above.
    n,h = planes
    f,b = [n@v.T-h[:,None] for v in (first,last)]
    lower = f.min(1)-b.max(1)
    upper = f.max(1)-b.min(1)
    i,j = lower.argmin(),upper.argmax()
    overlap_lo,overlap_hi = np.maximum(f.min(1),b.min(1)),np.minimum(f.max(1),b.max(1))
    m = (overlap_hi-overlap_lo).argmax()
    same = 'possible' if overlap_hi[m]>=overlap_lo[m] else (
        'excluded' if lower[i]>0 or upper[j]<0 else 'undetermined')
    return dict(low=lower[i],high=upper[j],equal=same,extrema=[(i,f[i].min(),b[i].max()),
                (j,f[j].max(),b[j].min())],example=(m,(overlap_hi[m]+overlap_lo[m])*.5))


def regions(a,observations):
    v = repeat.clouds(observations)
    def body(k,w,count):
        return ((repeat.geo.origin-a.center)/unit+v(k,w,count))@a.basis
    return body


def plane_study():
    from p10 import transversal
    records,proof,changes,angles = [],[],[],[]
    display = {}
    for g,st in study['areas'].items():
        a = Area(g)
        refs = st['frame'].split()
        i,j = st['ends']
        use = refs+[i,j]
        body = regions(a,a.obs)
        planes_by_width = {}
        display[g] = {'points':a.local,'basis':a.basis,'center':a.center,'cases':{}}
        for count,w in itertools.product([3,4],repeat.widths):
            b = {k:body(k,w,count) for k in use}
            empty = [k for k in use if not len(b[k])]
            assert not set(empty).intersection(refs)
            n,h = reference_planes([b[k] for k in refs])
            if count==4:
                planes_by_width[w] = n,h
            flags = {}
            for tag,keys in [('first',[i]),('last',[j]),('both',[i,j])]:
                if any(k in empty for k in keys):
                    flags[tag] = 'no_fit'
                else:
                    _,passing,example = transversal([b[k] for k in refs+keys])
                    flags[tag] = 'possible' if passing else 'excluded'
                    if example is not None and tag=='both':
                        axis,offset = example
                        assert abs(axis[2])>1e-8
                        normal,zero = axis/axis[2],offset/axis[2]
            result = dict(flags=flags,missing=empty)
            cases = {}
            if not empty:
                diff = compare((n,h),b[i],b[j])
                result.update({k:diff[k] for k in ['low','high','equal']})
                for label,(row,u,v) in zip(['min','max'],diff['extrema']):
                    cases[label] = n[row],h[row],u,v
                if flags['both']=='possible':
                    assert diff['equal']!='excluded'
                    result['equal'] = 'possible'
                    cases['equal'] = normal,zero,0.,0.
                elif diff['equal']=='possible':
                    m,y = diff['example']
                    cases['equal'] = n[m],h[m],y,y
                for tag,(axis,offset,u,v) in cases.items():
                    q = {k:contact(b[k],axis,offset+(u if k==i else v if k==j else 0)) for k in use}
                    errors = []
                    for k,x in q.items():
                        err = max(abs(project(cam_id,a.world(x))-a.obs[k][cam_id]).max() for cam_id in primary[:count])
                        assert err < w+.003,(g,k,err)
                        errors.append(err)
                        proof.append([g,count,w,tag,k,*axis,offset,*x,x@axis-offset,err])
                    if tag=='equal':
                        result.update(example=dict(offset=u,axis=axis,zero=offset,points=q,miss=max(errors)))
            records.append([g,count,w,' '.join(refs),i,j,len(n),' '.join(empty),*flags.values(),
                            result.get('low'),result.get('high'),result.get('equal','no_fit')])
            if count==4:
                display[g]['cases'][w] = result
        # Keep the coordinates of this reference frame fixed while changing
        # the identity of the marks using all recorded extra-view assignments.
        if g!='gap':
            changes.extend(alternatives(a,planes_by_width))
        fitted = []
        # Six alternative camera models were fitted outside the local regions.
        for m in json.loads((repeat.out/'calibration.json').read_text())['models']:
            f = m['factor']*cam.focal
            uv = (np.array([[a.obs[k][n] for n in primary] for k in use])+.5)/cam.scale
            ray = repeat.edge_refits.rays(uv,f,m['k'])
            xyz,err = repeat.edge_refits.stereo(np.array(m['poses']),uv,ray,f,m['k'])
            axis = repeat.frame(dict(zip(use,xyz)),refs,True)
            dz = (xyz[-2]-xyz[-1])@axis/m['pitch']
            angles.append([g,m['factor'],m['k'],dz,norm(err).max()])
            fitted.append(dz)
        display[g]['refits'] = [min(fitted),max(fitted)]
    save_csv('planes','area views allowance frame first last candidate_planes missing first_flat last_flat both_flat min_delta max_delta equal_depth',records)
    save_csv('witnesses','area views allowance case mark nx ny nz zero x y z depth max_abs_px',proof)
    save_csv('choices','area allowance frame_views first last J007 J012 J015 J014 extra state min_delta max_delta equal_depth',changes)
    save_csv('refits','area focal_multiplier radial fitted_difference max_euclidean_px',angles)
    dump('geometry',dict(unit=unit,areas=display))


def alternatives(a,planes_by_width):
    st = study['areas'][a.g]
    first,last = st['ends']
    refs = st['frame'].split()
    source = repeat.src['extra'][a.other]['points']
    sets = repeat.src['candidates'][last]
    cameras = primary+[a.other]
    options = [sets.get(n,{'rim':a.obs[last].get(n)}) for n in cameras]
    readings = {k:{**a.obs[k],a.other:source[k]} for k in [first,*refs] if k in source}
    labels = {}
    for idx,t in enumerate(itertools.product(*options)):
        k = 'choice'+str(idx)
        readings[k] = {n:opt[val] for n,opt,val in zip(cameras,options,t)}
        labels[k] = t
    body = regions(a,readings)
    for w in repeat.widths:
        first_set = body(first,w,5)
        fixed = {4:planes_by_width[w]}
        if all(k in readings for k in refs):
            refsets = [body(k,w,5) for k in refs]
            fixed[5] = reference_planes(refsets) if all(map(len,refsets)) else None
        for k,t in labels.items():
            end = body(k,w,5)
            for count,planes in fixed.items():
                row = [a.g,w,count,first,last,*t]
                if planes is None or not len(first_set) or not len(end):
                    why = [j for j,m in [('frame',planes is None),(first,not len(first_set)),(last,not len(end))] if m]
                    yield row+['missing_'+'_'.join(why),None,None,None]
                else:
                    d = compare(planes,first_set,end)
                    yield row+['ok',d['low'],d['high'],d['equal']]


def omissions():
    from p10 import transversal
    from scipy.spatial import ConvexHull
    rows = []
    for g,st in study['areas'].items():
        a = Area(g)
        refs = st['frame'].split()
        i,j = st['ends']
        body = regions(a,a.obs)
        for w in repeat.widths:
            b = {k:body(k,w,4) for k in refs+[i,j]}
            for leave in refs:
                keep = [k for k in refs if k!=leave]
                hull = ConvexHull(np.array([a.local[k][:2] for k in keep])).equations
                inside = [int(max(hull@np.r_[a.local[k][:2],1])<0) for k in [i,j]]
                base = [g,w,leave,*inside]
                if not len(b[i]) or not len(b[j]):
                    rows.append(base+['no_fit',None,None,'no_fit'])
                    continue
                regions3 = [b[k] for k in keep]
                try:
                    planes = reference_planes(regions3)
                except ValueError:
                    rows.append(base+['vertical_untested',None,None,'undetermined'])
                    continue
                d = compare(planes,b[i],b[j])
                _,passing,_ = transversal(regions3+[b[i],b[j]])
                rows.append(base+['possible' if passing else 'excluded',d['low'],d['high'],
                                   'possible' if passing else d['equal']])
    save_csv('omissions','area allowance omitted encloses_first encloses_last both_flat low high equal_depth',rows)


def deflections():
    # Counterexamples to uniqueness. Fix the endpoints and bow one interior
    # interval along the camera-side normal. Search no new image correspondences.
    paths = json.loads((out/'paths.json').read_text())
    changes,examples,clearance = [],{},[]
    for g,opts in paths.items():
        a = Area(g)
        cameras = primary+[a.other]
        examples[g] = {}
        eroded = {(n,r):minimum_filter(gray(g,n),2*r+1,mode='constant',cval=-1)
                  for n in cameras for r in [1,2,3]}
        for k,record in opts.items():
            p = np.array(record['5']['points'])
            q,v,d,ix = inspect(a,dict(points=p))
            for col,n in enumerate(cameras):
                uv = a.pixel(n,q).T[::-1]
                for r in [0,1,2,3]:
                    levels = v[col] if not r else map_coordinates(eroded[n,r],uv,order=1,cval=-1,prefilter=False)
                    inner = (d>=.12)&(d<=d[-1]-.12)
                    j = levels.argmin()
                    clearance.append([g,k,n,r,levels.min(),levels[inner].min(),d[j]/d[-1],*(uv[::-1,j]+box(g,n)[:2])])
            lengths = d[ix]
            base = int(np.floor(v.min()))
            best = None
            for center in np.arange(.30,lengths[-1]-.30+.00001,.05):
                window = np.clip((lengths-center)/.30,-1,1)
                curve = (1+np.cos(np.pi*window))*.5
                # At the nearest grid node the full displacement is applied.
                curve /= curve.max()
                start,stop = np.flatnonzero(curve>0)[[0,-1]]
                span = slice(start-1,stop+2)
                assert start>0 and stop+1<len(p)
                for shift in [-.25,.25]:
                    altered = p[span].copy()
                    altered[:,2] += shift*curve[span]
                    _,levels,_,_ = inspect(a,dict(points=altered))
                    floor = int(np.floor(levels.min()))
                    ok = floor>=base
                    changes.append([g,k,center,shift,base,floor,int(ok)])
                    if ok and (best is None or floor>best[0]):
                        best = floor,center,shift,curve
            if best:
                floor,center,shift,curve = best
                alt = p.copy()
                alt[:,2] += shift*curve
                walk,scores,_,_ = inspect(a,dict(points=alt))
                assert int(np.floor(scores.min()))>=base
                examples[g][k] = dict(center=center,shift=shift,base=base,limit=scores.min(),idx=curve.argmax(),
                                      portion=np.flatnonzero(curve>0),offsets=shift*curve[curve>0])
    dump('alternates',examples)
    save_csv('deflections','area route center shift original_floor altered_section_floor passes',changes)
    save_csv('clearance','area route view erosion_px minimum interior_minimum fraction u v',clearance)


def margins():
    rows = []
    for g in study['areas']:
        for margin in (1,2):
            a = Area(g,margin)
            for k,route in a.routes.items():
                grid = field(a,route,.20,.0125)
                for trim in (0,.12):
                    p = route_path(grid,6,trim,True)
                    q,values,d,_ = inspect(a,p)
                    i,t = np.unravel_index(values.argmin(),values.shape)
                    n = (primary+[a.other])[i]
                    rows.append([g,k,margin,trim,p['score'],values.min(),n,d[t]/d[-1],*project(n,a.world(q[t]))])
                del grid
    save_csv('margins','area route erosion_px trim grid_min dense_min image fraction u v',rows)


def display_images():
    import base64
    payload = {}
    for g,st in study['areas'].items():
        for n in primary+[st['extra']]:
            path = filename(g,n)
            if path.stem in payload:
                continue
            image = Image.open(path)
            image.thumbnail((485,435),Image.Resampling.LANCZOS)
            stream = io.BytesIO()
            image.save(stream,format='WEBP',quality=73,method=6)
            payload[path.stem] = base64.b64encode(stream.getvalue()).decode()
    dump('images',payload)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path,help='Check every crop against its archive member')
    verify(parser.parse_args().archive)
    plane_study()
    omissions()
    route_study()
    deflections()
    margins()
    display_images()
