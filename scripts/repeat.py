"""Compare picked landmarks on one panel. Run from the project root."""
import argparse
import base64
import csv
import hashlib
import io
import itertools
import json
import zipfile
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.optimize import linprog
from scipy.spatial import ConvexHull, HalfspaceIntersection

import edge_refits
import p11 as geo
from p11 import rear as cam, unit, norm

src = json.loads(Path('src/repeat.json').read_text())
areas, views = src['areas'], src['views']
out = Path('evidence/repeat')
widths = [2.5, 4, 6, 8]
cap = 4  # largest three-view reprojection miss for a reference, in native pixels
nlocal = 3


def dump(filename, data):
    def convert(x):
        return x.tolist() if isinstance(x, np.ndarray) else x.item()
    (out / (filename+'.json')).write_text(json.dumps(data, default=convert, allow_nan=False,
                                                   separators=(',', ':'))+'\n')


def table(filename, header, rows):
    with (out / (filename+'.csv')).open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header.split())
        w.writerows([[round(float(x), 8) if isinstance(x, (float, np.floating)) else x for x in r] for r in rows])


def photographs(archive):
    register = list(csv.DictReader(Path('evidence/edge-depth/sources.csv').read_text().splitlines()))
    hashes = {}
    if not archive:
        hashes = {r['path']:r['sha256'] for r in csv.DictReader((out/'sources.csv').read_text().splitlines())}
    rows, images = [], {}
    catalogue = list(csv.DictReader(Path('evidence/aircraft/images.csv').read_text().splitlines()))
    for n in views + list(src['extra']):
        original = next(row for row in catalogue if row['id'] == n)
        meta = cam.front[n]
        assert original['source'] == meta['source'] and original['source_sha256'] == meta['sourceHash']
        if archive:
            with zipfile.ZipFile(archive) as z:
                raw = z.read(meta['source'])
            assert hashlib.sha256(raw).hexdigest() == meta['sourceHash']
            photo = Image.open(io.BytesIO(raw))
            assert photo.size == (4608, 2592)
        for group, area in areas.items():
            if n in views:
                box = area['boxes'][n]
                observations = [obs[n] for obs in {**area['controls'], **area['targets']}.values() if n in obs]
            elif group == src['extra'][n]['group']:
                box = src['extra'][n]['box']
                observations = src['extra'][n]['points'].values()
            else:
                continue
            path = Path('evidence/edge-depth') / (n+'.png') if group == 'gap' else out / (group+'-'+n+'.png')
            if group == 'gap':
                assert digest_of(path) == next(row['sha256'] for row in register if row['view']==n)
            if archive:
                crop = photo.crop(box)
                if not path.exists():
                    crop.save(path)
                assert np.array_equal(crop, Image.open(path))
            digest = digest_of(path)
            assert archive or hashes[str(path)] == digest
            for p in observations:
                assert np.all(np.array(p)>=box[:2]) and np.all(np.array(p)<box[2:]), (group,n,p)
            rows.append([group,n,path,*box,digest,meta['source'],meta['sourceHash'],original['link']])
            with Image.open(path) as im:
                assert im.size == (box[2]-box[0],box[3]-box[1])
                im.thumbnail((505,435), Image.Resampling.LANCZOS)
                buf = io.BytesIO()
                im.save(buf,format='WEBP',quality=73,method=6)
                images.setdefault(group,{})[n] = base64.b64encode(buf.getvalue()).decode()
    table('sources','area view path x0 y0 x1 y1 sha256 source source_sha256 url',rows)
    return images


def digest_of(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def details():
    # The two identity checks need the original samples even in the compact viewer.
    tiles = {}
    for n,k in [('J009','H2b'),('J008','V2c')]:
        d = src['extra'][n]
        samples = np.array(list(src['candidates'][k][n].values()))
        center = (samples.min(0)+samples.max(0))//2
        box = np.tile(center,2)+[-54,-45,54,45]
        path = out/(d['group']+'-'+n+'.png')
        tile = Image.open(path).crop(tuple(box-np.tile(d['box'][:2],2)))
        buf = io.BytesIO()
        tile.save(buf,format='WEBP',lossless=True,method=6)
        assert np.array_equal(tile,Image.open(buf))
        tiles[k] = dict(view=n,box=box,image=base64.b64encode(buf.getvalue()).decode())
    return tiles


def calibration():
    # Use a single enclosing rectangle per view so even the intervening strips
    # cannot contribute tracks. The previous helper uses the gap as a diagnostic.
    setting = json.loads(Path('src/edge-depth.json').read_text())
    assert setting['fit'] == views
    boxes = {}
    for n in views:
        q = np.array([a['boxes'][n] for a in areas.values()])
        boxes[n] = np.r_[q.min(0)[:2],q.max(0)[2:]].tolist()
    setting['boxes'] = boxes
    ids, rows, tests = edge_refits.run(setting)
    models = [{k:m[k] for k in ('factor','k','poses','iterations','median','rms','pitch')} for m in tests]
    dump('calibration',dict(excluded=boxes,tracks=ids,panel_rows_1based=rows,models=models))
    return models


def triangulate(obs,count):
    return cam.triangulate({n:(np.array(obs[n])+.5)/cam.scale for n in views[:count]})


def project(n,x):
    return cam.project(cam.views[n],x,cam.focal)*cam.scale-.5


def refitted(models,marks):
    obs = (np.array([[v[n] for n in views[:3]] for v in marks.values()])+.5)/cam.scale
    for m in models:
        f = m['factor']*cam.focal
        xyz,err = edge_refits.stereo(m['poses'][:3],obs,edge_refits.rays(obs,f,m['k']),f,m['k'])
        yield dict(zip(marks,xyz)),m['pitch'],dict(zip(marks,norm(err).max(1)))


def frame(world,refs,refit=False):
    xyz = np.array([world[k] for k in refs])
    center = xyz.mean(0)
    axis = np.linalg.svd(xyz-center,full_matrices=False)[2][-1]
    axis *= np.sign(axis@(-center if refit else geo.eye(views[0])-center))
    if refit:
        return axis
    assert all(axis@(geo.eye(n)-center)>0 for n in views)
    right = cam.views[views[0]][0,:3]
    right = right - axis*(axis@right)
    right /= norm(right)
    down = np.cross(right,axis)
    assert down@cam.views[views[0]][1,:3]>0
    return center,np.stack([right,down,axis],axis=1)


def height(world,t,k,axis,pitch=unit):
    a,b,c = (world[j] for j in t)
    n = np.cross(b-a,c-a)
    return ((world[k]-a)@n)/(axis@n)/pitch


def supports(world,refs,k,basis):
    # Membership, shape and ranking are determined only in tangential coordinates.
    coords = {j:(world[j]-world[k])@basis[:,:2]/unit for j in refs}
    choices = []
    for t in itertools.combinations(refs,3):
        u = np.array([coords[j] for j in t])
        mat = np.c_[u,np.ones(3)]
        shape = abs(np.linalg.det(mat))/max(norm(u-np.roll(u,1,axis=0)))**2
        if shape < .1:
            continue
        weights = np.linalg.solve(mat.T,[0,0,1])
        if min(weights) >= .02:
            d = norm(u)
            choices.append((max(d),sum(d),t,weights,shape))
    return sorted(choices)


def halfspaces(n,p,w):
    # Full-frame native coordinates, including the fifth camera which has no P11 crop.
    square = np.array(p)+w*np.array([[-1,-1],[-1,1],[1,-1],[1,1]])
    rays = cam.rays((square+.5)/cam.scale,cam.focal)
    matrix = cam.views[n]
    planes = np.vstack([ConvexHull(rays).equations@matrix,-matrix[2]])
    h = np.c_[planes[:,:3],(planes[:,:3]@geo.origin + planes[:,3])/unit]
    if n in geo.boxes:
        test = geo.cone(n,[np.array(p)-geo.boxes[n][:2]],w)
        np.testing.assert_allclose(h,test,atol=2e-10)
    return h


def clouds(marks):
    @lru_cache(maxsize=None)
    def vertices(k,w,count):
        # Same corrected corner rays and halfspace convention as P11.
        h = np.vstack([halfspaces(n,p,w) for n,p in list(marks[k].items())[:count]])
        a,b = h[:,:3],h[:,3]
        fit = linprog([0,0,0,-1],np.c_[a,norm(a)],-b,bounds=(None,None),method='highs')
        if not fit.success:
            assert fit.status == 2,fit.message
            return np.empty((0,3))
        if fit.x[3] < 1e-9:
            return np.empty((0,3))
        return HalfspaceIntersection(h,fit.x[:3]).intersections
    return vertices


def bounds(vertices,keys,w,count,axis):
    # With a fixed denominator sign the quotient is fractional linear in
    # each point separately. Exhaust the four independent sets of vertices.
    a,b,c,p = blocks = [vertices(j,w,count) for j in keys]
    if min(map(len,blocks)) == 0:
        return 'empty',None,None
    n = np.cross((b[None]-a[:,None])[:,:,None],(c[None]-a[:,None])[:,None])
    den = n@axis
    if den.min() <= 0 <= den.max():
        return 'tilt',None,None
    z = np.einsum('ijkl,iml->ijkm',n,p[None]-a[:,None])/den[:,:,:,None]
    picks = [np.unravel_index(f(z),z.shape) for f in (np.argmin,np.argmax)]
    limits = np.array([z[ix] for ix in picks])
    witnesses = [[geo.origin+unit*v[i] for i,v in zip(ix,blocks)] for ix in picks]
    return 'ok', limits, witnesses


def classify(limits):
    if len(limits)<2:
        return 'coverage',None
    if any(r is None for r in limits):
        return 'unresolved',None
    a,b = min(r[0] for r in limits),max(r[1] for r in limits)
    return ('behind' if b<0 else 'ahead' if a>0 else 'overlap'),[a,b]


def sensitivity(name,world,refs,targets,vertices):
    """Change the size of the neighbourhood, then omit the suspect sill mark."""
    rows = []
    for kind in (['all','without_arc'] if name=='sill' else ['all']):
        eligible = [j for j in refs if not (kind=='without_arc' and j=='arc')]
        basis = frame(world,eligible)[1]
        axis = basis[:,2]
        for k in targets:
            triangles = supports(world,eligible,k,basis)
            if kind == 'without_arc':
                triangles = triangles[:nlocal]
            for i,(_,_,t,_,_) in enumerate(triangles):
                for w in (4,6):
                    state,span,_ = bounds(vertices,(*t,k),w,3,axis)
                    rows.append([name,k,kind,i+1,*t,w,height(world,t,k,axis),state,
                                 *(span if span is not None else [None,None])])
    return rows


def compare_extra(geometry,model):
    transfers,sweeps = [],[]
    for n,photo in src['extra'].items():
        group = photo['group']
        area = areas[group]
        marks = {**area['controls'],**area['targets']}
        g = geometry[group]
        display = model[group]['points']
        for k,point in photo['points'].items():
            j = k if k in marks else k[:3]
            pred = project(n,g['world'][j])
            error = norm(pred-point)
            transfers.append([group,n,k,j,*point,*pred,error,display[j]['role']])
            if k==j:
                display[j]['pred5'] = pred
                display[j]['miss5'] = error
        # The extra view tests target identity. Keep the original four-camera
        # reference triangles unchanged for every assignment of the target.
        k = 'H2b' if group == 'high' else 'V2c'
        tri = model[group]['tests'][k]['tri']
        candidate_sets = src['candidates'][k]
        options = [candidate_sets.get(v,{'rim':marks[k].get(v)}) for v in views+[n]]
        assert all(next(iter(d.values())) == marks[k][v] for v,d in zip(views,options))
        samples = dict(marks)
        cases = []
        for i,labels in enumerate(itertools.product(*options)):
            obs = {v:opt[key] for v,key,opt in zip(views+[n],labels,options)}
            name = k+'_'+str(i)
            samples[name] = obs
            cases.append((name,labels,obs))
        vertices = clouds(samples)
        for label,labels,obs in cases:
            x,e = cam.triangulate({v:(np.array(p)+.5)/cam.scale for v,p in obs.items()})
            for w in widths:
                hits = [bounds(vertices,(*t,label),w,5,g['basis'][:,2])[1] for t in tri]
                sign,span = classify(hits)
                sweeps.append([k,*labels,e*cam.scale,w,sign,*(span or [None,None])])
    table('extra','area view pick mark x y predicted_u predicted_v miss_px role',transfers)
    table('alternatives','mark J007 J012 J015 J014 fifth max_miss_px width sign low high',sweeps)


def run(archive):
    out.mkdir(exist_ok=True)
    images,models = photographs(archive),calibration()
    fits,readings,triangles,ranges,results,variants = [],[],[],[],[],[]
    model,geometry,wide = {},{},[]
    for name,area in areas.items():
        targets = area['targets']
        marks = {**area['controls'],**targets}
        vertices = clouds(marks)
        world,extra,dots = {},{},{}
        refs = []
        for k,obs in marks.items():
            x,e = triangulate(obs,3)
            err = e*cam.scale
            world[k] = x
            if k in area['controls'] and err <= cap:
                refs.append(k)
            role = ('reference' if k in refs else 'rejected') if k not in targets else (
                'other' if k in src['other'] else 'edge')
            pred = project(views[-1],x)
            miss = err4 = None
            if len(obs)==4:
                miss = norm(pred-obs[views[-1]])
                extra[k],err4 = triangulate(obs,4)
                err4 *= cam.scale
            dots[k] = dict(role=role,err=err,pred=pred,miss=miss)
            fits.append([name,k,role,*x,err,*pred,miss,err4])
            for n,p in obs.items():
                uv = project(n,x)
                readings.append([name,k,n,*p,*uv,norm(uv-p),'prediction' if n==views[3] else 'fit'])
        center,basis = frame(world,refs)
        for k,x in world.items():
            dots[k]['xyz'] = (x-center)@basis/unit
        wide.extend(sensitivity(name,world,refs,targets,vertices))
        alternatives = list(refitted(models,marks))
        geometry[name] = dict(world=world,four=extra,refs=refs,basis=basis,center=center,unit=unit,witness={})
        model[name] = dict(points=dots,tests={})
        for k in [*targets,*refs]:
            # Also test interior reference marks, leaving them out of the axis
            # estimate, the tangent plane, and every candidate triangle.
            other = [j for j in refs if j!=k]
            if len(other)<3:
                continue
            base = frame(world,other)[1]
            axis = base[:,2]
            choices = supports(world,other,k,base)
            local = choices[:nlocal]
            primary = [t for d,s,t,weights,shape in local]
            all_h = [height(world,t,k,axis) for _,_,t,_,_ in choices]
            for i,(d,s,t,weights,shape) in enumerate(choices):
                triangles.append([name,k,i+1,*t,d,s,shape,*weights,all_h[i]])
            summary = dict(n=len(choices),full=[min(all_h),max(all_h)] if all_h else None,
                           tri=primary,h=all_h[:nlocal],bounds=[],sign=[],check=[],h4=[],alt=[])
            model[name]['tests'][k] = summary
            for i,t in enumerate(primary):
                subset = [*t,k]
                h4 = height(extra,t,k,axis) if all(j in extra for j in subset) else None
                summary['h4'].append(h4)
                alt = []
                for idx,(ww,pitch,residuals) in enumerate(alternatives):
                    z = height(ww,t,k,frame(ww,other,True),pitch)
                    variants.append([name,k,i+1,idx+1,z,max(residuals[j] for j in subset)])
                    alt.append(z)
                summary['alt'].append([min(alt),max(alt)])
            for w in widths:
                local_ranges,checks = [],[]
                for i,t in enumerate(primary):
                    keys = (*t,k)
                    for count,series in [(3,local_ranges),(4,checks)]:
                        if count==4 and any(j not in extra for j in keys):
                            state,bound,steps = 'unread',None,None
                        else:
                            state,bound,steps = bounds(vertices,keys,w,count,axis)
                        series.append(bound)
                        ranges.append([name,k,i+1,*t,w,count,state,*(bound if bound is not None else [None,None])])
                        if steps is not None and k in targets:
                            for z,ww in zip(bound,steps):
                                assert abs(height(dict(zip(keys,ww)),t,k,axis)-z)<1e-7
                                assert max(abs(project(n,x)-marks[j][n]).max() for j,x in zip(keys,ww)
                                           for n in views[:count]) <= w+.003
                            key = f'{k}/{i+1}/{w}/{count}'
                            geometry[name]['witness'][key] = steps
                sign,span = classify(local_ranges)
                sign4,span4 = classify(checks)
                results.append([name,k,dots[k]['role'],w,len(choices),len(primary),sign,*(span or [None,None]),
                                sign4,*(span4 or [None,None]),*(summary['full'] or [None,None])])
                summary['bounds'].append(local_ranges)
                summary['check'].append(checks)
                summary['sign'].append(sign)
            if k in targets:
                print(k,' '.join(summary['sign']), 'z',np.round(summary['h'],3),
                      'wide',np.round(summary['full'],3) if choices else '-')
    compare_extra(geometry,model)
    table('wide','area mark set rank a b c width height state low high',wide)
    table('fits','area mark role x y z max_px predicted_u predicted_v miss_j014_px four_max_px',fits)
    table('readings','area mark view u v fitted_u fitted_v miss_px use',readings)
    table('triangles','area mark rank a b c radius sum_radius shape wa wb wc height',triangles)
    table('bounds','area mark rank a b c width views state low high',ranges)
    table('results','area mark role width options used sign low high sign4 low4 high4 all_nominal_min all_nominal_max',results)
    table('refits','area mark rank model height largest_miss_px',variants)
    dump('geometry',geometry)
    def tidy(v):
        if isinstance(v,dict):
            return {k:tidy(x) for k,x in v.items()}
        if isinstance(v,(list,tuple,np.ndarray)):
            return [tidy(x) for x in v]
        if isinstance(v,(float,np.floating)):
            return round(float(v),6)
        return v
    dump('model',dict(areas=tidy(model),widths=widths,images=images,details=details()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive',type=Path,help='July 23 reserve ZIP to verify the native crops')
    run(parser.parse_args().archive)
