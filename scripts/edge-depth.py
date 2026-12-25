"""Local cockpit relief and rear correspondence tests. Run from project root."""
import argparse
import base64
import csv
import hashlib
import io
import json
import zipfile
from functools import lru_cache
from pathlib import Path

import cv2 as cv
import numpy as np
from PIL import Image
from scipy.optimize import linprog, least_squares
from scipy.spatial import HalfspaceIntersection

import edge_refits
import p11 as geo
from p11 import rear as cam, norm, unit

out = Path('evidence/edge-depth')
src = json.loads(Path('src/edge-depth.json').read_text())
views = src['fit']
marks = src['front']
controls = list('GDES')
target_ids = list('AKBUF')
widths = [2.5, 4, 6, 8, 10, 12]
scale = cam.scale


def table(stem, header, rows):
    with (out/(stem+'.csv')).open('w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(header.split())
        w.writerows([[round(float(x), 7) if isinstance(x, (float,np.floating)) else x for x in row] for row in rows])


def photos(archive):
    images = {}
    for row in csv.DictReader((out/'sources.csv').read_text().splitlines()):
        n, file = row['view'], Path(row['path'])
        assert file == out/(n+'.png')
        assert hashlib.sha256(file.read_bytes()).hexdigest() == row['sha256']
        photo = Image.open(file)
        box = src['boxes'][n]
        actual = list(map(int,row['crop'].split()))
        assert photo.size == (box[2]-box[0],box[3]-box[1])
        if n in cam.rear:
            np.testing.assert_array_equal(np.array(box)+np.tile(cam.offset[cam.rear.index(n)],2),actual)
            assert np.array_equal(photo,Image.open(cam.E/(n+'.png')).crop(box))
        else:
            assert box == actual and row['source_sha256'] == cam.front[n]['sourceHash']
        if archive:
            with zipfile.ZipFile(archive) as z:
                raw = z.read(row['file'])
            assert hashlib.sha256(raw).hexdigest() == row['source_sha256']
            assert np.array_equal(photo,Image.open(io.BytesIO(raw)).crop(actual))
        buf = io.BytesIO()
        photo.save(buf,format='WEBP',quality=86,method=6)
        images[n] = base64.b64encode(buf.getvalue()).decode()
    assert images.keys() == src['boxes'].keys()
    return images


def project(n,x):
    return cam.project(cam.views[n],x,cam.focal)*scale-.5


def point(obs,omit=None):
    x,e = cam.triangulate({n:(np.array(q)+.5)/scale for n,q in obs.items() if n!=omit})
    return x,e*scale


def reconstructed():
    points,rows,extra,omits = {},[],[],{}
    for source,readings in [('first',src['first']),('used_or_screened',marks)]:
        for k,obs in readings.items():
            x,e = point(obs)
            active = source!='first' and k in src['label']
            misses = []
            if active:
                assert list(obs)==views
                for n,q in obs.items():
                    u,err = point(obs,n)
                    v = project(n,u)
                    misses.append(norm(v-q))
                    omits.setdefault(n,{})[k] = u
                    extra.append([k,n,*q,*project(n,x),norm(project(n,x)-q),*v,misses[-1],err])
                points[k] = x
            rows.append([source,k,int(active),len(obs),*x,e,max(misses,default=None)])
    table('fits','pass mark displayed views x y z largest_miss_px largest_omitted_px',rows)
    table('omissions','mark omitted u v fitted_u fitted_v miss_px prediction_u prediction_v prediction_miss_px other_max_px',extra)
    return points,omits


# +z always points towards the exterior camera side. XY follows the J007 picture locally.
def coordinate_system(points):
    q = np.array([points[k] for k in controls])
    center = q.mean(0)
    normal = np.linalg.svd(q-center,full_matrices=False)[2][-1]
    normal *= np.sign(normal@(geo.eye(views[0])-center))
    assert all(normal@(geo.eye(n)-center)>0 for n in views)
    right = cam.views[views[0]][0,:3]
    right = right-(right@normal)*normal
    right /= norm(right)
    down = np.cross(right,normal)
    assert down@cam.views[views[0]][1,:3]>0
    return center,np.stack([right,down,normal],axis=1)


def height(points,refs,k,axis):
    a,b,c = [points[j] for j in refs]
    n = np.cross(b-a,c-a)
    delta = ((points[k]-a)@n)/(axis@n)/unit
    base = points[k]-delta*unit*axis
    u,v = np.linalg.lstsq(np.stack([b-a,c-a],axis=1),base-a,rcond=None)[0]
    return delta,[1-u-v,u,v]


@lru_cache(maxsize=None)
def vertices(k,w):
    # Native pixel centres to the coordinate system expected by the existing camera cones.
    regions = {n:[np.array(p)-geo.boxes[n][:2]] for n,p in marks[k].items()}
    h = geo.constraints(regions,w)
    a,b = h[:,:3],h[:,3]
    fit = linprog([0,0,0,-1],np.c_[a,norm(a)],-b,bounds=(None,None),method='highs')
    if not fit.success or fit.x[3]<1e-9:
        return np.empty((0,3))
    return HalfspaceIntersection(h,fit.x[:3]).intersections


def limits(refs,k,w,axis):
    # Compute signed height parallel to a FIXED direction while the triangle can tilt.
    # Ratio of separately affine functions. With a denominator of fixed sign, the
    # extrema over the product of four polytopes occur among vertex combinations.
    labels = [*refs,k]
    a,b,c,p = cloud = [vertices(j,w) for j in labels]
    if min(map(len,cloud))==0:
        return None
    normal = np.cross((b[None,:,:]-a[:,None,:])[:,:,None,:],(c[None,:,:]-a[:,None,:])[:,None,:,:])
    denominator = normal@axis
    assert denominator.min()*denominator.max()>0
    v = np.einsum('ijkl,iml->ijkm',normal,p[None,:,:]-a[:,None,:])/denominator[:,:,:,None]
    records = []
    for select in [np.argmin,np.argmax]:
        ix = np.unravel_index(select(v),v.shape)
        xyz = {j:geo.origin+unit*q[i] for j,q,i in zip(labels,cloud,ix)}
        assert abs(height(xyz,refs,k,axis)[0]-v[ix])<1e-8
        error = max(abs(project(n,x)-marks[j][n]).max() for j,x in xyz.items() for n in views)
        records.append((v[ix],error,xyz))
    return v.size,records


def depths(points,omits,axis):
    summary,rows,extremes,cases = {},[],[],[]
    for k,triangles in src['tests'].items():
        summary[k] = []
        for trial,tag in enumerate(triangles):
            refs = tag.split()
            h,bary = height(points,refs,k,axis)
            omitted = [height(omits[n],refs,k,axis)[0] for n in views]
            cases.append([k,trial,''.join(refs),h,*bary,*omitted])
            bounds = []
            for w in widths:
                result = limits(refs,k,w,axis)
                if result is None:
                    rows.append([k,trial,''.join(refs),w,0,None,None,None,None])
                    bounds.append(None)
                    continue
                count,(lo,hi) = result
                rows.append([k,trial,''.join(refs),w,count,lo[0],hi[0],lo[1],hi[1]])
                for label,(depth,error,xyz) in [('min',lo),('max',hi)]:
                    for j,x in xyz.items():
                        extremes.append([k,trial,w,label,depth,j,*x])
                bounds.append([lo[0],hi[0]])
            summary[k].append(dict(refs=refs,h=h,bounds=bounds,weights=bary,omitted=omitted))
            print(k,tag,round(h,3),np.round(bary,2),np.round(omitted,2),np.round(bounds[1:4],3).ravel())
    table('depths','mark trial triangle height weight_1 weight_2 weight_3 omit_J007 omit_J012 omit_J015 omit_J014',cases)
    table('bounds','mark trial triangle allowance combinations lo hi lo_max_px hi_max_px',rows)
    table('witnesses','mark trial allowance extreme height point x y z',extremes)
    return summary


def earlier_picks(points):
    rows = []
    for selected in ['none','D','E','DE']:
        alternate = dict(points)
        for k in 'DE':
            if k in selected:
                alternate[k] = point(src['first'][k])[0]
        _,frame = coordinate_system(alternate)
        rows.append([selected,*[height(alternate,src['tests'][k][0].split(),k,frame[:,2])[0] for k in 'FUK']])
    table('revisions','earlier_readings F U K',rows)


def check_images(points):
    rows,flat,previews = [],[],{}
    for n in views[1:]:
        for first in ['G','C','N','A']:
            refs = [first,'D','E','S']
            a,b = (np.float32([marks[k][m] for k in refs]) for m in [views[0],n])
            h = cv.getPerspectiveTransform(a,b)
            for k in ['F','U','K','B','A']:
                pred = cam.warp(h,[marks[k][views[0]]])[0]
                target = marks[k][n]
                flat.append([n,''.join(refs),k,*target,*pred,*(target-pred),norm(target-pred)])
                if first=='G':
                    previews.setdefault(n,{})[k] = pred
    for n in [*src['checks'],'J008']:
        for k in ['F','U','K']:
            pred = project(n,points[k])
            q = src['checks'].get(n,{}).get(k)
            previews.setdefault(n,{})[k] = pred
            rows.append([n,k,*pred,*(q or [None,None]),norm(pred-q) if q else None])
    table('flat','to reference mark u v if_flat_u if_flat_v dx dy miss_px',flat)
    table('extra','photo mark predicted_x predicted_y reading_x reading_y miss_px',rows)
    return previews


def camera_cases(land):
    for name,used in [('All',cam.controls),('Nine',[k for k in cam.controls if land[k][1]<4]),('Ten',cam.controls[:10])]:
        for mul in [1,.9,.95,1.05,1.1]:
            yield f'{name} {round(mul*100)}%',used,mul,'soft_l1',1
    for k in cam.controls:
        yield 'Omit '+k,[j for j in cam.controls if j!=k],1,'soft_l1',1
    yield 'Linear',cam.controls,1,'linear',1
    yield 'With fold',cam.controls+[cam.check],1,'soft_l1',1
    yield 'Raw strip',cam.controls,1,'soft_l1',0


def back_pair(pair,cams,f):
    uv = (np.asarray(pair)+cam.offset+.5)/scale
    rays = cam.rays(uv,f)
    init = cv.triangulatePoints(*cams,*[r[:,None] for r in rays]).ravel()
    def errors(q):
        return np.ravel([(cam.project(m,q,f)-t)*scale for m,t in zip(cams,uv)])
    res = least_squares(errors,init[:3]/init[3])
    return res.x,norm(res.fun.reshape(-1,2)).max()


def rear_test(points):
    land = {k:cam.triangulate(cam.picks[k]) for k in cam.controls+[cam.check]}
    probes = np.array([points[k] for k in target_ids])
    rows,pairs,poses,models = [],[],[],[]
    for m,(tag,used,mul,loss,contrast) in enumerate(camera_cases(land)):
        fit = cam.solve(land,probes,used,mul,loss,contrast)
        pred = fit['centres']
        cameras = fit['cameras']
        poses.append(dict(name=tag,used=used,focal=cam.focal*mul,cameras=cameras))
        # Distances to the traced lower boundary are vertical offsets. Never extend past the trace.
        for side,n in enumerate(cam.rear):
            x,y = np.array(src['boundary'][n]).T
            for k,(u,v) in zip(target_ids,pred[side]):
                signed = v-np.interp(u,x,y) if x[0]<=u<=x[-1] else None
                rows.append([m,tag,n,k,u,v,signed,fit['stereoMedian'],fit['errors'][-1][2+side]])
        # Test a whole diagonal instead of requiring the centre of a spot to be an endpoint.
        d = np.concatenate([np.linspace(a,b,101) for a,b in zip(probes[:2],probes[1:3])])
        guide = np.array([cam.project(c,d,cam.focal*mul)*scale-.5-off for c,off in zip(cameras,cam.offset)])
        for name,pair in src['candidates'].items():
            q,e = back_pair(pair,cameras,cam.focal*mul)
            delta = norm(guide-np.array(pair)[:,None,:]).max(0)
            j = np.argmin(delta)
            misses = norm(pred-np.array(pair)[:,None,:]).max(0)
            pairs.append([m,tag,name,e,*q,delta[j],j,*misses])
        models.append(dict(name=tag,pred=pred,stereo=fit['stereoMedian']))
    table('rear','case settings photo mark u v below_boundary_px strip_median_px fold_miss_px',rows)
    table('pairs','case settings candidate stereo_max_px x y z closest_diagonal_px index max_A max_K max_B max_U max_F',pairs)
    return models,poses


def serial(v):
    return v.round(10).tolist() if isinstance(v,np.ndarray) else v.item()


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive',type=Path,help='Verify the 23 July originals and crops')
    images = photos(parser.parse_args().archive)
    points,omits = reconstructed()
    center,basis = coordinate_system(points)
    result = depths(points,omits,basis[:,2])
    earlier_picks(points)
    previews = check_images(points)
    rear,poses = rear_test(points)
    def write(stem,payload):
        (out/(stem+'.json')).write_text(json.dumps(payload,default=serial,separators=(',',':'),allow_nan=False)+'\n')
    ids,rows,refits = edge_refits.run(src)
    write('calibration',dict(tracks=ids,panel_rows_1based=rows,models=refits))
    table('calibration','multiplier radial tracks median_px rms_px max_primary_px F U K',
          [[v['factor'],v['k'],len(ids),v['median'],v['rms'],max(v['residuals'][j] for j in 'FUKGDESAB'),
            *[v['depths'][j] for j in 'FUK']] for v in refits])
    write('geometry',dict(world=points,basis=basis,center=center,unit=unit,poses=poses))
    write('model',dict(points={k:(v-center)@basis/unit for k,v in points.items()},depths=result,
                       widths=widths,images=images,extra=previews,refits=[v["depths"] for v in refits],rear=rear,target_ids=target_ids))
    print('WebP base64 length',sum(map(len,images.values())))
