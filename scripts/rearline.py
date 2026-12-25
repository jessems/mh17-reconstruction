"""Visibility from the reverse face of the panel. Run at the project root."""
import argparse
import csv
import io
import itertools
import json
import zipfile
from pathlib import Path
import cv2 as cv
import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation

import texture as front
from texture import cam, a, norm, unit, joins

cv.setNumThreads(1)
out = Path('evidence/rearline')
cfg = json.loads(Path('src/rearline.json').read_text())
poses = json.loads(Path('evidence/edge-depth/geometry.json').read_text())['poses']
assert len(poses)==33 and poses[-1]['cameras']==poses[0]['cameras']
marks = cam.controls+[cam.check]
landmarks = np.array([cam.triangulate(cam.picks[k])[0] for k in marks])
reads = np.array([[cam.picks[k][n] for k in marks] for n in cam.rear])
rail = np.loadtxt(cam.E/'rail1.csv',delimiter=',',skiprows=1)[:,:4]
heads = np.array(cam.data['heads']).transpose(1,0,2)
back = cam.rear
boundary = cfg['edges']
endpoints = np.array([front.spec['marks'][k][0] for k in ['cross','tip']])
shared = next(q for q in csv.DictReader((front.out/'contacts.csv').read_text().splitlines())
              if [q[k] for k in ('width','patches','loss')]==['4','6','0.025'])
pl = np.array([float(shared[k]) for k in ['nx','ny','nz']]),float(shared['h'])
line = front.rays_on_plane(endpoints,pl)
mid = line.mean(0)
rgb = [np.asarray(Image.open(cam.E/(n+'.png')),float) for n in back]
gray = [np.asarray(Image.open(cam.E/(n+'.png')).convert('L'),float) for n in back]


def save(name,header,rows):
    with (out/(name+'.csv')).open('w',newline='') as stream:
        writer = csv.writer(stream,lineterminator='\n')
        writer.writerow(header.split())
        for row in rows:
            assert len(row)==len(header.split()),row
            writer.writerow([round(float(x),8) if isinstance(x,(float,np.floating)) else x for x in row])


def dump(model):
    def encode(v):
        return v.tolist() if isinstance(v,np.ndarray) else v.item()
    (out/'model.json').write_text(json.dumps(model,default=encode,allow_nan=False,separators=(',',':'))+'\n')


def features(image,scale,adjust):
    if scale!=1:
        image = cv.resize(image,None,fx=scale,fy=scale,interpolation=cv.INTER_AREA)
    if adjust:
        grid = tuple(np.ceil(np.array(image.shape[::-1])/48).astype(int))
        image = cv.createCLAHE(3,grid).apply(image)
    k,d = cv.SIFT_create(nfeatures=7000,contrastThreshold=.008).detectAndCompute(image,None)
    return (np.array([p.pt for p in k])+.5)/scale-.5,np.sqrt(d/(d.sum(1,keepdims=True)+1e-8))


def match(images,scale,adjust):
    a,b = [features(im,scale,adjust) for im in images]
    def best(a,b):
        return {p.queryIdx:(p.trainIdx,p.distance/q.distance) for p,q in cv.BFMatcher().knnMatch(a[1],b[1],k=2)
                if p.distance<.8*q.distance}
    left,right = best(a,b),best(b,a)
    rows = [[*a[0][i],*b[0][j],max(e,right[j][1])] for i,(j,e) in left.items() if j in right and right[j][0]==i]
    return np.unique(np.array(rows).round(3),axis=0)


def spaced(rows,dist):
    rows = rows[np.argsort(rows[:,-1])]
    near = [cKDTree(rows[:,i:i+2]).query_ball_tree(cKDTree(rows[:,i:i+2]),dist) for i in (0,2)]
    used,block = [],set()
    for i,t in enumerate(rows):
        if i in block:
            continue
        used.append(t)
        for bag in near:
            block.update(bag[i])
    return np.array(used)


def verify(archive,extract):
    if extract and not archive:
        raise ValueError('--verify-matches needs --archive')
    cam.validate(archive)
    front.verify(archive)
    rows = list(csv.DictReader((cam.E/'sources.csv').read_text().splitlines()))[:2]
    originals = []
    records = []
    for row,n in zip(rows,back):
        assert row['file']==n+'.png'
        records.append([n,str(cam.E/row['file']),*cam.data['rear'][n],row['sha256'],row['source_file'],row['source_sha256']])
        if extract:
            with zipfile.ZipFile(archive) as z:
                originals.append(np.array(Image.open(io.BytesIO(z.read(row['source_file']))).convert('L')))
    for row in list(csv.reader((front.out/'sources.csv').read_text().splitlines()))[1:5]:
        records.append(row)
    save('sources','view path left top right bottom sha256 source source_sha256',records)
    saved = np.loadtxt(out/'features.csv',delimiter=',',skiprows=1)
    if extract:
        groups = []
        for tag,boxes,scales in cfg['pair']:
            photos = [im[y:b,x:w] for im,(x,y,w,b) in zip(originals,boxes)]
            pool = []
            for scale,adjust in itertools.product(scales,[False,True]):
                pts = match(photos,scale,adjust)
                pts[:,:4] += (np.array(boxes)[:,:2]-cam.offset).ravel()
                pool.extend(pts)
            groups.append(spaced(np.array(pool),3))
        np.testing.assert_allclose(np.vstack(groups),saved,rtol=0,atol=.00001)
    points = spaced(saved,5)
    poly = np.array(cfg['border'],np.float32)
    keep = np.array([cv.pointPolygonTest(poly,tuple(z[:2]),False)>=0 for z in points])
    for j,(x,y) in enumerate(cfg['exclude']):
        keep &= (points[:,2*j]>x)|(points[:,2*j+1]<y)
        for check in [rail,heads.reshape(-1,4)]:
            assert ((check[:,2*j]<=x)&(check[:,2*j+1]>=y)).all()
    return points[keep]


def rays(pairs,f):
    q = (pairs.reshape(-1,2,2)+cam.offset+.5)/cam.scale
    return np.concatenate((cam.rays(q,f),np.ones(q.shape[:2]+(1,))),axis=2)


def ep(c,uv,f):
    # Signed Sampson residual in ideal, distortion-corrected native pixels.
    r1,r2 = c[:,:,:3]
    rr = r2@r1.T
    t = c[1,:,3]-rr@c[0,:,3]
    u,v = uv[:,0],uv[:,1]
    v2 = np.cross(t,u@rr.T)
    v1 = np.cross(v,t)@rr
    return (v2*v).sum(1)*cam.scale*f/np.sqrt(np.sum(v2[:,:2]**2+v1[:,:2]**2,axis=1))


def cameras(params):
    p = params.reshape(2,6)
    return np.concatenate([Rotation.from_rotvec(p[:,:3]).as_matrix(),p[:,3:,None]],axis=2)


def params(c):
    return np.c_[Rotation.from_matrix(c[:,:,:3]).as_rotvec(),c[:,:,3]].ravel()


def cproj(c,xyz,f):
    return np.array([cam.project(m,xyz,f) for m in c])


def errors(c,f):
    return (cproj(c,landmarks,f)-reads)*cam.scale


def project(c,f,pt):
    z = cproj(c,a.world(np.asarray(pt)),f)*cam.scale-.5
    return z-cam.offset.reshape((2,)+(1,)*(z.ndim-2)+(2,))


def fitcam(i,ties,sig=2):
    p = poses[i]
    f,c = p['focal'],np.array(p['cameras'])
    obs = rays(ties,f)
    all_obs = obs
    obs = all_obs[np.abs(ep(c,all_obs,f))<40]
    used = [marks.index(k) for k in p['used']]
    def err(x):
        mats = cameras(x)
        miss = errors(mats,f)[:,used].ravel()/13.5
        return np.r_[miss,ep(mats,obs,f)/sig]
    def mixed_loss(z):
        # Linear controls in the least-squares comparison. Ties retain
        # the same soft L1 loss as the other fits.
        rho = np.array([2*(np.sqrt(1+z)-1),1/np.sqrt(1+z),-.5*(1+z)**-1.5])
        stop = 4*len(used)
        rho[0,:stop],rho[1,:stop],rho[2,:stop] = z[:stop],1.,0.
        return rho
    def fit(z):
        loss = mixed_loss if p['name']=='Linear' else 'soft_l1'
        opt = least_squares(err,params(z),loss=loss,x_scale='jac',max_nfev=300)
        assert opt.success,(i,opt.message,opt.optimality)
        return cameras(opt.x)
    first = fit(c)
    keep = np.abs(ep(first,all_obs,f))<4
    obs = all_obs[keep]
    return fit(first),keep


def camera_frame(m):
    eyes = (np.array([-z[:,:3].T@z[:,3] for z in m])-a.center)@a.basis/unit
    return eyes,m[:,:,:3]@a.basis


def section(m,f,P,delta=np.zeros((2,2))):
    # The plane contains both cameras and P. Intersect its projection with
    # the two traced boundaries in each image, only inside their support.
    eyes,rot = camera_frame(m)
    plane = np.cross(eyes[1]-eyes[0],P-eyes[0])
    plane /= norm(plane)
    points = []
    for j in (0,1):
        poly = []
        for l in (0,1):
            uv = (np.array(boundary[j][l])+[delta[j,l],0]+cam.offset[j]+.5)/cam.scale
            v = np.c_[cam.rays(uv,f),np.ones(len(uv))]@rot[j]
            dist = v@plane
            ids = np.where(dist[:-1]*dist[1:]<0)[0]
            if len(ids)!=1:
                return None
            h = ids[0]
            poly.append(v[h]+(v[h+1]-v[h])*dist[h]/(dist[h]-dist[h+1]))
        points.append(poly)
    xyz = []
    for v in np.transpose(points,(1,0,2)):
        t = np.linalg.lstsq(np.c_[v[0],-v[1]],eyes[1]-eyes[0],rcond=None)[0]
        if min(t)<0:
            return None
        p = eyes[0]+t[0]*v[0]
        assert norm(p-eyes[1]-t[1]*v[1])<1.e-8
        xyz.append(p)
    l,r = xyz
    hits = []
    for E in eyes:
        s,t = np.linalg.lstsq(np.c_[P-E,l-r],l-E,rcond=None)[0]
        q = (P-E)*(1-s)
        assert norm(l+t*(r-l)-(P-q))<1.e-8
        hits.append([s,t,norm(q)*np.sign(1-s),*(P-q)])
    return np.array(xyz),np.array(hits)


def status(h):
    s,t = h[:2]
    if not 0<=t<=1:
        return 'outside'
    return 'before' if 0<s<1 else 'beyond'


def inspect(m,f,P):
    hit = section(m,f,P)
    if hit is None:
        return ['untraced']*2
    return list(map(status,hit[1]))


def pixel(im,q):
    return map_coordinates(im,q.reshape(-1,2).T[::-1],order=1,cval=-1,prefilter=False).reshape(q.shape[:-1])


def test_cut(m,f):
    xyz,hits = section(m,f,mid)
    edges = project(m,f,xyz)
    centre = project(m,f,mid)
    # Which part of the traced colour field does each projected line sample?
    band = project(m,f,xyz[0]+np.linspace(.1,.9,41)[:,None]*(xyz[1]-xyz[0]))
    results = []
    for j,(s,t,gap,x,y,z) in enumerate(hits):
        inside = 0<=t<=1
        point = np.array([x,y,z])
        left,right = edges[j]
        colour = rgb[j][...,0]-rgb[j][...,2]
        pos = centre[j]
        shift = np.sign(pos[0]-right[0])*norm(pos-right)
        u = pixel(colour,band[j])
        assert np.all((u>=-255)&(u<=255))
        other = project(m,f,point)[1-j] if inside else []
        results.append(dict(state=status(hits[j]),s=s,t=t,margin=shift,point=point if inside else None,
                            gap=gap if inside else None,other=other,red=pixel(colour,pos).item(),median=np.median(u)))
    return xyz,edges,results


def angle(x):
    return np.degrees(np.arctan2(x[...,1],x[...,0]))%180


def apart(t,u):
    return np.abs((t-u+90)%180-90)


def ideal(j,q,f):
    return cam.rays((q+cam.offset[j]+.5)/cam.scale,f)*f*cam.scale


def stroke(j,f):
    p = np.array(cfg['stroke'][j])
    # Independently fit each streak. Keep the initial reading and check
    # nearby troughs in the three native rows straddling each pick.
    trough = []
    for x,y in p:
        u = gray[j][y-1:y+2,x-10:x+11].mean(0)
        trough.append([x+u.argmin()-10,y])
    def tilt(points):
        uv = ideal(j,points,f)
        return angle(np.linalg.svd(uv-uv.mean(0),full_matrices=False)[2][0])
    theta = tilt(p)
    variants = [tilt(np.array(trough))]
    for d in itertools.product([-2,0,2],repeat=4):
        variants.append(tilt(p[[0,-1]]+np.array(d).reshape(2,2)))
    return theta,max(apart(theta,variants)),np.array(trough)


def trace_positions():
    start,end = endpoints
    across = (end-start)[::-1]*[-1,1]/norm(end-start)
    sample = np.linspace(start,end,21)[3:18]+np.array([-4,-3,-1,0,1,3,4])[:,None,None]*across
    return front.rays_on_plane(sample.reshape(-1,2),pl)


def profile(m,f,j,theta):
    seg = project(m,f,line)[j]
    px = project(m,f,trace_positions())[j].reshape(7,15,2)
    z = pixel(gray[j],px)
    assert z.min()>=0
    levels = [z[:2].mean(),z[2:5].mean(),z[5:].mean()]
    diff = min(levels[0],levels[2])-levels[1]
    v = seg[1]-seg[0]
    perpendicular = v[::-1]*[-1,1]/norm(v)
    shift = abs((px[0]-px[-1])@perpendicular).mean()/2
    uv = ideal(j,seg,f)
    phi = angle(uv[1]-uv[0])
    return dict(length=norm(v),flank=shift,levels=levels,dip=diff,bearing=phi,streak=theta,angle=apart(theta,phi))


def bearing_limits(m,f,j,theta,variation,bodies):
    # Ideal camera coordinates: perspective maps a convex polytope in
    # front of the camera onto the convex hull of its projected vertices.
    # All differences lie in the convex hull of vertex differences.
    # A line direction misses if all these vectors have one strict sign
    # along the normal. In that case angular extremes occur at vertices.
    points = [ideal(j,project(m,f,t)[j],f) for t in bodies]
    diff = (points[1][:,None]-points[0]).reshape(-1,2)
    radians = np.radians(theta)
    d = diff@[-np.sin(radians),np.cos(radians)]
    if d.min()<=0<=d.max():
        return 0.,0.,0.
    distance = np.min(abs(d))
    gap = np.min(apart(angle(diff),theta))
    return distance,gap,max(0.,gap-variation)


def line_cases():
    # Include independently triangulated front endpoints, translations
    # and alternative reasonable planes. These are sensitivity checks.
    yield 'shared',line
    yield 'pair',front.rays_on_plane(endpoints,front.anchored(front.pair))
    yield 'four',front.rays_on_plane(endpoints,front.anchored(front.views))
    yield 'free',np.array([front.fit(k,front.views) for k in ['cross','tip']])
    for t in [.025,.05,.1,.25]:
        yield 'back'+str(t),line-t*pl[0]/norm(pl[0])


def draw_section(m,f):
    # Sparse edge observations for the displayed strip near the ray.
    # No other rear surface is filled.
    records = []
    for offset in np.linspace(-1.75,1.75,71):
        res = section(m,f,mid+[0,offset,0])
        if res:
            records.append([offset,*res[0].reshape(-1)])
    return records


def lock_pair(m,f,tie,bodies):
    """Constrain the J075 target while preserving all rear epipolar lines.

    A shared change of frame can move both cameras, turn them together
    and scale their baseline. Relative rotation and translation direction
    stay fixed. For each trial the second eye lies on the imposed ray.
    """
    rot = m[:,:,:3]
    eyes = -np.einsum('jik,ji->jk',rot,m[:,:,3])
    target = a.world(mid)
    uv = project(m,f,mid)[1]
    depth = (rot[1]@(target-eyes[1]))[2]
    samples = rays(np.vstack((tie,rail,heads.reshape(-1,4))),f)
    reference = ep(m,samples,f)
    base = (np.sqrt(1+(errors(m,f)[:,:15]/13.5)**2)-1).sum()
    rows,locked = [],[]
    for shift in range(26):
        ray = cam.rays((uv+[shift,0]+cam.offset[1]+.5)/cam.scale,f)
        def pair(x):
            R = rot@Rotation.from_rotvec(x[:3]).as_matrix()
            e1 = target-depth*np.exp(x[3])*(R[1].T@np.r_[ray,1])
            e0 = e1+R[1].T@rot[1]@(eyes[0]-eyes[1])*np.exp(x[4])
            return np.concatenate([R,-(R@np.array([e0,e1])[:,:,None])],axis=2)
        def loss(x):
            return errors(pair(x),f)[:,:15].ravel()/13.5
        opt = least_squares(loss,np.zeros(5),loss='soft_l1',x_scale='jac')
        assert opt.success
        x = opt.x if shift else np.zeros(5)
        c = pair(x) if shift else m
        centres = project(c,f,mid)
        assert norm(centres[1]-uv-[shift,0])<1.e-6
        change = abs(ep(c,samples,f)-reference).max()
        assert change<1.e-7
        err = norm(errors(c,f))
        ctrl = np.median(err[:,:15],axis=1)
        fold = err[:,-1]
        cost = (np.sqrt(1+(errors(c,f)[:,:15]/13.5)**2)-1).sum()
        xyz,edges,result = test_cut(c,f)
        prof,bounds = [],[]
        for j in (0,1):
            theta,variation,_ = stroke(j,f)
            prof.append(profile(c,f,j,theta))
            bounds.append([bearing_limits(c,f,j,theta,variation,b)[2] for b in bodies.values()])
        # All three stations must be tested, even when the midpoint misses.
        states = [inspect(c,f,u) for u in [line[0],mid,line[1]]]
        hold = np.median(abs(ep(c,rays(rail,f),f)))
        locked.append(dict(name='J075 +'+str(shift)+' px',shift=shift,cameras=c,focal=f,eyes=camera_frame(c)[0],
                           projection=project(c,f,line),centres=centres,cut=xyz,edges=edges,sight=result,
                           profile=prof,bounds=bounds,contour=draw_section(c,f),control=ctrl,fold=fold,rail=hold,
                           cost=cost,change=100*(cost/base-1),states=states))
        rows.append([shift,*centres.ravel(),*[v['margin'] for v in result],*np.transpose(states).ravel(),cost,
                     100*(cost/base-1),*ctrl,*fold,hold,'%.4g'%change,np.degrees(norm(x[:3])),*np.exp(x[3:])])
    save('locked','shift u58 v58 u75 v75 margin58 margin75 start58 mid58 end58 start75 mid75 end75 '
         'control_loss pct_rise median58 median75 fold58 fold75 strip_median max_pair_change rotation_deg depth_ratio baseline_ratio',rows)
    return locked


def run(archive,extract):
    rows = verify(archive,extract)
    tie = rows[:,:4]
    s = joins.regions(a,front.obs)
    bodies = {w:[s(k,w,4) for k in ['cross','tip']] for w in cfg['widths']}
    model = dict(basis=a.basis,center=a.center,unit=unit,points={k:front.fit(k,front.views) for k in ['F','S','hole']},
                 line=line,mid=mid,poses=[],front=front.a.pixel('J007',line),radial=cam.radial)
    tests,flags,lighting,curves,limits,settings,stress,checking,perturb,anchors = [],[],[],[],[],[],[],[],[],[]
    line_cases_saved = list(line_cases())
    for i,p in enumerate(poses[:-1]):
        f = p['focal']
        original = np.array(p['cameras'])
        m,keep = fitcam(i,tie)
        if i==0:
            save('matches','x58 y58 x75 y75 ratio kept original_error refined_error',
                 [[*q,int(ok),v,w] for q,ok,v,w in zip(rows,keep,ep(original,rays(tie,f),f),ep(m,rays(tie,f),f))])
        for group,pts in [('strip',rail),('heads',heads)]:
            before,after = [ep(mat,rays(pts,f),f) for mat in [original,m]]
            for k,(u,v) in enumerate(zip(before,after)):
                checking.append([i,group,k,u,v])
        err = errors(m,f)
        for j,n in enumerate(back):
            for key,v in zip(marks,err[j]):
                anchors.append([i,n,key,int(key in p['used']),*v,norm(v)])
        old = project(original,f,mid)
        uv = project(m,f,line)
        eyes,_ = camera_frame(m)
        xyz,edges,result = test_cut(m,f)
        planes = draw_section(m,f)
        curves.extend([[i,*v] for v in planes])
        # Per-camera visibility predictions, not independent observations.
        prof = []
        for j,n in enumerate(back):
            v = result[j]
            pu = project(m,f,mid)[j]
            tests.append([i,n,*pu,*old[j],*edges[j].ravel(),v['margin'],v['state'],v['s'],v['t'],
                          v['gap'] if v['gap'] is not None else '',v['red'],v['median'],*np.median(abs(err[j,:15]),axis=0),
                          np.median(norm(err[j,:15])),norm(err[j,-1])])
            theta,variation,trough = stroke(j,f)
            z = profile(m,f,j,theta)
            prof.append(z)
            lighting.append([i,n,*uv[j].ravel(),z['length'],z['flank'],*z['levels'],z['dip'],z['bearing'],theta,variation,z['angle']])
            for w,b in bodies.items():
                limits.append([i,n,w,*bearing_limits(m,f,j,theta,variation,b)])
        for label,seg in line_cases_saved:
            uv1 = project(m,f,seg)
            states = [inspect(m,f,u) for u in [seg[0],seg.mean(0),seg[1]]]
            for j,n in enumerate(back):
                u = ideal(j,uv1[j],f)
                flags.append([i,n,label,*seg.mean(0),*project(m,f,seg.mean(0))[j],*[v[j] for v in states],
                              apart(angle(u[1]-u[0]),prof[j]['streak'])])
        hold = np.median(abs(ep(m,rays(rail,f),f)))
        settings.append([i,p['name'],len(p['used']),f/cam.focal,keep.sum(),np.median(abs(ep(m,rays(tie[keep],f),f))),
                         np.median(abs(ep(original,rays(rail,f),f))),hold,np.median(abs(ep(original,rays(heads,f),f))),
                         np.median(abs(ep(m,rays(heads,f),f))),*inspect(original,f,mid),*[v['state'] for v in result]])
        model['poses'].append(dict(name=p['name'],cameras=m,focal=f,eyes=eyes,projection=uv,old=old,
                                   cut=xyz,edges=edges,sight=result,profile=prof,contour=planes,
                                   fold=norm(err[:,-1]),control=np.median(norm(err[:,:15]),axis=1),rail=hold))
        if i==0:
            model["locked"] = lock_pair(m,f,tie,bodies)
            for amount in (3,6,10):
                for delta in itertools.product([-amount,0,amount],repeat=4):
                    res = section(m,f,mid,np.array(delta).reshape(2,2))
                    if not res:
                        perturb.append([amount,*delta,*(['untraced','','']*2)])
                    else:
                        perturb.append([amount,*delta,*[v for h in res[1] for v in (status(h),h[1],h[2] if 0<=h[1]<=1 else '')]])
            for sig in (1,2,4,8):
                for tag,sub in [('all',tie),('even',tie[::2]),('odd',tie[1::2])]:
                    mat,ok = fitcam(i,sub,sig)
                    stress.append([tag,sig,len(sub),ok.sum(),*project(mat,f,mid).ravel(),*inspect(mat,f,mid),
                                   np.median(abs(ep(mat,rays(rail,f),f))),*norm(errors(mat,f)[:,-1])])
    save('settings','id setting controls focal_ratio matches tie_median strip_before strip_after heads_before heads_after original58 original75 refined58 refined75',settings)
    save('sections','id view u v old_u old_v left_u left_v right_u right_v right_margin state ray_fraction strip_fraction before_distance red_blue strip_red_blue median_dx median_dy median_control fold',tests)
    save('contours','id offset left_x left_y left_z right_x right_y right_z',curves)
    save('profiles','id view x0 y0 x1 y1 length flank_distance low_side centre high_side darker_by direction streak change mismatch',lighting)
    save('orientation','id view padding min_transverse_px min_difference min_with_streak_changes',limits)
    save('variants','id view model x y z u v start centre end angle',flags)
    save('edge-shifts','amount left58 right58 left75 right75 state58 t58 distance58 state75 t75 distance75',perturb)
    save('weights','selection sigma supplied kept u58 v58 u75 v75 state58 state75 strip_median fold58 fold75',stress)
    save('holdout','id group index before after',checking)
    save('registration','id view key used dx dy miss',anchors)
    dump(model)


if __name__=='__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--archive',type=Path,help='July 23 Flickr archive')
    cli.add_argument('--verify-matches',action='store_true',help='repeat the SIFT search with OpenCV 5.1')
    args = cli.parse_args()
    run(args.archive,args.verify_matches)
