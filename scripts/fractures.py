"""Measure three candidate junctions on the MH17 cockpit. Run from the project root."""
import argparse
import base64
import csv
import hashlib
import io
import itertools
import json
import zipfile
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image

import behind as cameras

E = Path("evidence/fractures")
study = json.loads(Path("src/fractures.json").read_text())
fit_ids = study['fit']
scale = cameras.scale


def table(name, columns, rows):
    with (E / (name+'.csv')).open('w') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(columns.split())
        for row in rows:
            w.writerow([round(float(x), 5) if isinstance(x, (float, np.floating)) else x for x in row])


def validate(archive):
    photos = {}
    for row in csv.DictReader((E / 'sources.csv').read_text().splitlines()):
        name = row['name']
        box = study['boxes'][name]
        assert list(map(int, row['box'].split())) == box
        file = E / (name+'.png')
        assert file == Path(row['file']) and hashlib.sha256(file.read_bytes()).hexdigest() == row['sha256']
        image = Image.open(file)
        assert image.size == (box[2]-box[0], box[3]-box[1])
        photos[name] = image
        if name.startswith('J'):
            if not archive:
                continue
            with zipfile.ZipFile(archive) as z:
                raw = z.read(row['source'])
        else:
            raw = Path(row['source']).read_bytes()
        assert hashlib.sha256(raw).hexdigest() == row['source_sha256']
        original = Image.open(io.BytesIO(raw))
        if name.startswith('J'):
            assert original.size == (4608,2592)
        assert np.array_equal(original.crop(box), image)
    assert photos.keys() == study['boxes'].keys()
    return photos


def xy(n, point):
    return cameras.project(cameras.views[n], point, cameras.focal)*scale-.5


def geometry():
    points, tests, reproj = {}, [], []
    for name, picks in study['observations'].items():
        obs = {n:(np.array(p)+.5)/scale for n,p in zip(fit_ids,picks,strict=True)}
        x,err = cameras.triangulate(obs)
        predicted = xy('J008',x)
        target = study['external'].get(name)
        dev = np.linalg.norm(predicted-target) if target else None
        checks = []
        for n,p in zip(fit_ids,picks):
            used = {m:q for m,q in obs.items() if m!=n}
            trial,_ = cameras.triangulate(used)
            miss = np.linalg.norm(xy(n,trial)-p)
            checks.append(miss)
            reproj.append([name,n,*p,*xy(n,x),np.linalg.norm(xy(n,x)-p),*xy(n,trial),miss,*xy('J008',trial)])
        front,front_err = cameras.triangulate({n:obs[n] for n in fit_ids[:2]})
        tests.append([name,*x,err*scale,max(checks),*predicted,*(target or [None,None]),dev,*xy('J008',front),front_err*scale])
        points[name] = dict(x=x,err=err*scale,omitted=max(checks),pred=predicted,miss=dev,pair=xy('J008',front))
    table('points','feature x y z max_fit_px max_omitted_px J008_x J008_y test_x test_y miss_px pair_x pair_y pair_fit_px',tests)
    table('projection','feature omitted x y fit_x fit_y fit_px omitted_x omitted_y miss_px J008_leave_one_x J008_leave_one_y',reproj)
    return points


def bottleneck(gray, guide, radius, connectivity):
    """Least maximum brightness on any connected pixel path within radius of the polyline."""
    offset = guide.min(0)-radius-1
    end = guide.max(0)+radius+2
    assert (offset>=0).all() and (end<=gray.shape[::-1]).all()
    sub = gray[offset[1]:end[1],offset[0]:end[0]]
    grid = np.moveaxis(np.indices(sub.shape)[::-1],0,-1)
    pts = guide-offset
    mask = np.zeros_like(sub,bool)
    for a,b in zip(pts,pts[1:]):
        v = b-a
        pos = ((grid-a) @ v / (v@v)).clip(0,1)
        mask |= (((grid-a-pos[:,:,None]*v)**2).sum(2)<=radius**2+1e-8)
    start,finish = tuple(pts[0,::-1]),tuple(pts[-1,::-1])
    lo,hi = -1,255
    while hi-lo>1:
        mid = (lo+hi)//2
        _,labels = cv.connectedComponents(np.uint8(mask & (sub<=mid)),connectivity=connectivity)
        if labels[start] and labels[start]==labels[finish]:
            hi = mid
        else:
            lo = mid
    # At one level below connection, retain all pixels touching the component at each end.
    _,labels = cv.connectedComponents(np.uint8(mask & (sub<hi)),connectivity=connectivity)
    span = pts[-1]-pts[0]
    fractions = (grid-pts[0]) @ span / (span@span)
    parts = []
    for end in [start,finish]:
        part = mask & (labels==labels[end]) & (labels!=0)
        v = fractions[part]
        parts.extend([v.min(),v.max()] if v.size else [None,None])
    # Does admitting ONE pixel at the critical level suffice to join both ends?
    neighbors = np.ones((3,3),np.uint8) if connectivity==8 else cv.getStructuringElement(cv.MORPH_CROSS,(3,3))
    ok = mask & (sub==hi)
    for end in [start,finish]:
        group = np.uint8((labels==labels[end]) & (labels!=0))
        ok &= cv.dilate(group,neighbors)>0
    return hi,parts,np.argwhere(ok)[:,::-1]+offset


def continuity(photos):
    results, rows = {}, []
    for n,readings in study['bridges'].items():
        pix = np.asarray(photos[n].convert('L'))
        guide = np.array(readings)-study['boxes'][n][:2]
        p,q = guide[[0,-1]]
        length = np.linalg.norm(q-p)
        axis = (q-p)/length
        perp = np.array([-axis[1],axis[0]])
        # Compare the centre of the chord with two flanks one eighth of its length away.
        samples = np.linspace(.25,.75,51)[:,None]*(q-p)+p
        flanks = np.rint(samples[None,:,:]+np.array([-1,1])[:,None,None]*length/8*perp).astype(int)
        left,right = np.median(pix[flanks[:,:,1],flanks[:,:,0]],axis=1)
        ref = np.median(pix[flanks[:,:,1],flanks[:,:,0]])
        ends = [int(pix[y,x]) for x,y in [p,q]]
        dark = max(ends)
        assert ref>dark
        level = (dark+ref)/2
        scores, crossings = {}, {}
        low = guide.min(0)-12
        high = guide.max(0)+13
        patch = np.ascontiguousarray(pix[low[1]:high[1],low[0]:high[0]])
        gray = dict(origin=low+study['boxes'][n][:2],size=patch.shape[::-1],data=base64.b64encode(patch.tobytes()).decode())
        for shape,path in [('bent',guide),('straight',np.array([p,q]))]:
            for adj in [4,8]:
                key = shape+str(adj)
                scores[key],crossings[key] = [],[]
                for radius in [2,4,8,12]:
                    cut,reach,gates = bottleneck(pix,path,radius,adj)
                    scores[key].append(cut)
                    loc = gates+study['boxes'][n][:2]
                    crossings[key].append(loc)
                    rows.append([n,shape,adj,radius,length,*ends,left,right,ref,level,cut,(cut-dark)/(ref-dark),int(cut<=level),*reach,len(loc),' '.join(str(x)+'/'+str(y) for x,y in loc)])
        results[n] = dict(scores=scores,crossings=crossings,gray=gray,reference=ref,ends=ends,level=level,length=length)
        print(n,ends,ref,level,scores['bent8'],scores['straight8'])
    table('paths','photo route neighbours radius_px length_px start end flank1 flank2 flank_median midpoint first_connected relative connected_at_midpoint start_min start_max end_min end_max single_pixels coordinates',rows)
    return results


def crossing_fit(results):
    """Use identical thresholding rules in two photographs, re-fitting one shared point."""
    a,b = fit_ids[:2]
    log,models = [],{}
    for key,sets in results[a]['crossings'].items():
        models[key] = []
        for i,left in enumerate(sets):
            right = results[b]['crossings'][key][i]
            candidates = []
            for u,v in itertools.product(left,right):
                x,err = cameras.triangulate({a:(u+.5)/scale,b:(v+.5)/scale})
                misses = [np.linalg.norm(xy(n,x)-p) for n,p in [(a,u),(b,v)]]
                log.append([key[:-1],key[-1],[2,4,8,12][i],*u,*v,*x,*misses,err*scale])
                candidates.append(dict(points=[u,v],error=err*scale,x=x,projected=[xy(a,x),xy(b,x)]))
            models[key].append(min(candidates,key=lambda c:c['error']))
    table('common','guide neighbours radius_px J007_x J007_y J012_x J012_y x y z miss_7 miss_12 max_px',log)
    return models


def transfer(common):
    """Camera-free local check. No point on the connecting line sets this map."""
    support = ['edge','glint','speck','notch']
    obs = study['observations']
    rows = []
    for omitted in ['none',*support]:
        names = [n for n in support if n!=omitted]
        src = np.array([obs[n][0]+[1] for n in names])
        dst = np.array([obs[n][1] for n in names])
        mat = np.linalg.lstsq(src,dst,rcond=None)[0]

        def check(label,p,q):
            pred = np.r_[p,1]@mat
            miss = np.linalg.norm(pred-q)
            rows.append([omitted,label,*p,*q,*pred,miss])
            return dict(pred=pred,error=miss)

        for name,points in obs.items():
            if name not in names:
                check(name,*points[:2])
        for key,options in common.items():
            for radius,trial in zip([2,4,8,12],options):
                result = check(key+'_'+str(radius),*trial['points'])
                if omitted=='none':
                    trial['transfer'] = result
    table('alignment','omitted feature J007_x J007_y J012_x J012_y predicted_x predicted_y miss_px',rows)


def separation(points, photos):
    g = np.asarray(photos['J008'].convert('L'))
    origin = study['boxes']['J008'][:2]
    seed = study['external']['H']
    rows,summary = [],{}
    for level in [50,60,70,80,90]:
        _,labels = cv.connectedComponents(np.uint8(g<=level),connectivity=8)
        k = labels[seed[1]-origin[1],seed[0]-origin[0]]
        assert k>0
        region = np.argwhere(labels==k)[:,::-1]+origin
        center = region.mean(0)
        summary[level] = dict(center=center,count=len(region),dist={})
        for mark in ['H','K','pit']:
            for method in ['pred','pair']:
                value = points[mark][method]
                distance = np.linalg.norm(region-value,axis=1).min()
                summary[level]['dist'][mark+method] = distance
                rows.append([level,len(region),*center,mark,method,*value,distance,np.linalg.norm(center-value)])
    table('sliver','level count centroid_x centroid_y feature fit x y nearest_px centroid_miss_px',rows)
    return summary


def angle(u,v):
    return np.degrees(np.arccos(np.clip((u@v)/(np.linalg.norm(u)*np.linalg.norm(v)),-1,1)))


def direction(p):
    p = np.array(p)
    axis = np.linalg.svd(p-p.mean(0),full_matrices=False)[2][0]
    return axis*np.sign(axis@(p[-1]-p[0]))


def junctions():
    cap,roof = study['cap'],study['roof']
    circle = np.array(cap['rim'],float)
    def solve(p):
        a,b,c = np.linalg.lstsq(np.c_[2*p,np.ones(len(p))],(p*p).sum(1),rcond=None)[0]
        center = np.array([a,b])
        radius = np.sqrt(c+a*a+b*b)
        residual = np.linalg.norm(p-center,axis=1)-radius
        u,v = np.array([cap['top'][-1],cap['bottom'][0]])-center
        return [a,b,radius,np.sqrt(np.mean(residual**2)),angle(u,v),*(np.linalg.norm([u,v],axis=1)-radius)]
    results = solve(circle)
    table('rim','omitted center_x center_y radius rms angle_deg upper_offset lower_offset',
          [['none',*results]]+[[i,*solve(np.delete(circle,i,0))] for i in range(len(circle))])
    rows = []
    for name,paths in roof.items():
        for span in [3,4,5]:
            u,v,w = [direction(p[:span]) for p in paths]
            gaps = [180-angle(a,b) for a,b in [(u,v),(u,w),(v,w)]]
            rows.append([name,span,*gaps,min(gaps)])
    table('roof','photo samples left_stem_deviation left_right_deviation stem_right_deviation closest_to_straight_deg',rows)
    print('Cap',np.round(results,2),'\nRoof',[(n,k,*np.round(t,1)) for n,k,*t in rows])
    return dict(circle=results,angles=rows)


def preview(photos,points):
    # Use the actual panel cloud. No surfaces or missing lines are interpolated.
    raw = json.loads(Path('evidence/aircraft/panel-points.json').read_text())
    cloud = np.array([v[1:7] for v in raw])
    local = cloud[np.linalg.norm(cloud[:,:3]-points['K']['x'],axis=1)<.48]
    print('Panel points',len(local))
    images = {}
    for n,im in photos.items():
        stream = io.BytesIO()
        im.save(stream,format='WEBP',method=6,quality=89)
        images[n] = base64.b64encode(stream.getvalue()).decode()
    packed = np.empty((len(local),9),np.uint8)
    packed[:,:6] = np.rint(60000*(local[:,:3]-points['K']['x'])).astype('<i2').view(np.uint8)
    packed[:,6:] = local[:,3:6]
    return dict(photos=images,cloud=base64.b64encode(packed.tobytes()).decode(),basis=cameras.views['J007'][:,:3])


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path,help='Verify July 23 JPEGs and every native crop')
    photos = validate(parser.parse_args().archive)
    points = geometry()
    paths = continuity(photos)
    common = crossing_fit(paths)
    transfer(common)
    model = dict(points=points,paths=paths,common=common,sliver=separation(points,photos),**junctions(),**preview(photos,points))
    def encode(v):
        return v.round(8).tolist() if isinstance(v,np.ndarray) else v.item()
    (E/'model.json').write_text(json.dumps(model,default=encode,allow_nan=False,separators=(',',':'))+'\n')
