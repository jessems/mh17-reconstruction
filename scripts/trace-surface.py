"""Measure the surrounding texture while masking the P11 stripe in every view."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import zipfile

import cv2 as cv
import numpy as np
from PIL import Image
from scipy.optimize import least_squares
from scipy.spatial import ConvexHull
import behind as cam

cv.setNumThreads(1)
out = Path('evidence/trace-surface')
out.mkdir(exist_ok=True)
cfg = json.loads(Path('src/trace-surface.json').read_text())
trace = json.loads(Path('evidence/trace/model.json').read_text())
names = list(cfg['crops'])
origin = {n:np.array(v[:2]) for n,v in cfg['crops'].items()}
C = np.array(trace['center'])
B = np.array(trace['basis'])
pitch = trace['unit']
# The stripe frame is used to mask the images and report offsets. The
# depths searched below are relative to the original round-centre plane.
a,b = np.array(trace['tests'][0]['seg'])
def unit(v):
    return v/np.linalg.norm(v)
u = unit(b-a)
v = unit(np.cross([0.,0.,1.],u))
w = np.cross(u,v)
basis = np.column_stack((u,v,w))
stations = np.array([.35,.65,.95,1.25])


def write(key,heading,rows):
    with (out/(key+'.csv')).open('w') as f:
        wri = csv.writer(f,lineterminator='\n')
        wri.writerow(heading.split())
        for r in rows:
            assert len(r)==len(heading.split())
            wri.writerow([round(float(x),8) if isinstance(x,(float,np.floating)) else x for x in r])


def project(n,xyz):
    p = cam.project(cam.views[n],C+pitch*(xyz@B.T),cam.focal)
    return p*cam.scale-.5-origin[n]


def read_images(archive):
    rows,images = [],{}
    for n,box in cfg['crops'].items():
        file = out/(n+'.png')
        c = cam.front[n]
        if archive:
            with zipfile.ZipFile(archive) as z:
                raw = z.read(c['source'])
            assert sha256(raw).hexdigest()==c['sourceHash']
            Image.open(io.BytesIO(raw)).crop(box).save(file)
        im = Image.open(file)
        assert im.size==(box[2]-box[0],box[3]-box[1])
        images[n] = np.array(im.convert('L'),np.float32)
        rows.append([n,c['source'],c['sourceHash'],*box,sha256(file.read_bytes()).hexdigest()])
    write('sources','view file source_sha256 x y right bottom crop_sha256',rows)
    return images


def landmarks():
    rows = []
    for label,px in cfg['picks'].items():
        obs = {n:(origin[n]+p+.5)/cam.scale for n,p in zip(names,px)}
        t = (cam.triangulate(obs)[0]-C)@B/pitch
        errors = [np.linalg.norm(project(n,t)-p) for n,p in zip(names,px)]
        rows.append([label,*t,*((t-a)@basis),*errors,int(max(errors)<2.5)])
    write('marks','key x y z along across height miss7 miss12 miss15 within_2_5',rows)
    return rows


def safe_area(n,im,width):
    p,q = project(n,np.array([a,b]))
    tangent = q-p
    length = np.linalg.norm(tangent)
    j,i = np.mgrid[:im.shape[0],:im.shape[1]]
    delta = np.stack([i,j],axis=2)-p
    t = delta@unit(tangent)
    g = delta@(unit(tangent)[::-1]*[1,-1])
    # Two extra pixels cover interpolation footprints on mask boundaries.
    return np.uint8((t<-.12*length-2)|(t>1.1*length+2)|(abs(g)>width*length+2))


def check_masks(images):
    # Check every previously measured ridge pixel plus its one-pixel
    # horizontal averaging neighbours against the narrower of the masks.
    spec = json.loads(Path('src/trace.json').read_text())['photos']
    with Path('evidence/trace/ridge.csv').open() as fp:
        all_rows = list(csv.DictReader(fp))
    checks = []
    for n in names:
        picks = np.array([[float(r['x']),float(r['y'])] for r in all_rows if r['view']==n])
        q = picks+spec[n]['box'][:2]-origin[n]
        pts = np.rint(q).astype(int)
        safe = safe_area(n,images[n],.086)
        assert not safe[pts[:,1,None],pts[:,0,None]+[-1,0,1]].any()
        a0,b0 = project(n,np.array([a,b]))
        perp = unit(b0-a0)[::-1]*[1,-1]
        checks.append([n,len(q),max(abs((q-a0)@perp)),.086*np.linalg.norm(b0-a0)+2])
    write('mask','view columns largest_peak_distance mask_half_width',checks)


def sweep(images,width,windows,groups):
    """Keep a fixed J007 image grid. Shift the other images with depth."""
    safe = {n:safe_area(n,images[n],width) for n in names}
    gy,gx = np.mgrid[220:470,255:560]
    q = np.stack((gx,gy),axis=2)
    M = cam.views['J007']
    E = (-M[:,:3].T@M[:,3]-C)@B/pitch
    rays = cam.rays((q+origin['J007']+.5)/cam.scale,cam.focal)
    rays = np.concatenate([rays,np.ones((*q.shape[:2],1))],axis=2)@M[:,:3]@B
    delta = rays/rays[:,:,2:]
    base = E-delta*E[2]
    layers = np.arange(-.45,.255,.005)
    x = images['J007'][220:470,255:560]
    valid = safe['J007'][220:470,255:560]
    ix = (gx%7==0)&(gy%7==0)&(gx>268)&(gx<546)&(gy>233)&(gy<456)
    def mean(z,k):
        return cv.boxFilter(z,cv.CV_32F,(k,k))[ix]
    ref = {l:(mean(x,l),mean(x*x,l)-mean(x,l)**2) for l in windows}
    scores = {(l,n):[] for l in windows for n in names[1:]}
    for layer in layers:
        pts = base+layer*delta
        for n in names[1:]:
            warp = np.float32(project(n,pts))
            target = cv.remap(images[n],warp,None,cv.INTER_LINEAR)
            mask = valid*cv.remap(safe[n],warp,None,cv.INTER_NEAREST)
            for l in windows:
                ok = cv.erode(mask,np.ones((l,l),np.uint8))[ix]>0
                mu,std2 = ref[l]
                mt = mean(target,l)
                denom = np.sqrt(np.maximum(1.,std2*(mean(target*target,l)-mt*mt)))
                cc = (mean(x*target,l)-mu*mt)/denom
                scores[l,n].append(np.where(ok,cc,-5))
    for l in windows:
        for group in groups:
            cc = np.stack([scores[l,n] for n in group],axis=1)
            avg = cc.mean(axis=1)
            best = layers[avg.argmax(axis=0)]
            hi = avg.max(axis=0)
            rival = np.where(abs(layers[:,None]-best)>.045,avg,-10).max(axis=0)
            weakest = np.take_along_axis(cc,avg.argmax(axis=0)[None,None,:],axis=0)[0].min(axis=0)
            keep = (ref[l][1]>25)&(hi>.62)&(weakest>.40)&(best>-.44)&(best<.24)&(hi-rival>.04)&(rival>-1.01)
            xyz = base[ix]+best[:,None]*delta[ix]
            result = np.c_[gx[ix],gy[ix],(xyz-a)@basis,xyz,hi,weakest,rival]
            yield l,'+'.join(group),result[keep]


def fit(table,width,win,group,reach,balanced,remove):
    t,g,h = table[:,2:5].T
    sel = (t>.1)&(t<1.5)&(abs(g)<reach)
    if remove>=0:
        sel &= np.floor((t-.1)/.35)!=remove
    n1,n2 = sum(g[sel]<0),sum(g[sel]>0)
    if min(n1,n2)<3:
        return None
    t,g,h = t[sel],g[sel],h[sel]
    coeff = np.column_stack([np.ones(len(t)),t-.8,g])
    weight = np.where(g<0,.5/n1,.5/n2)*len(t) if balanced else np.ones(len(t))
    def objective(x):
        e = (coeff@x-h)/.015
        return e*np.sqrt(2*weight/(1+np.sqrt(1+e*e)))
    opt = least_squares(objective,np.zeros(3))
    assert opt.success
    c,s,r = opt.x
    N = unit(w-s*u-r*v)
    ang = np.degrees(np.arcsin(abs(N@u)))
    gap = (c+s*(stations-.8))*(N@w)
    hull = ConvexHull(np.column_stack([t,g]))
    eq = hull.equations
    inside = (eq[:,0,None]*stations+eq[:,2,None]<=0).all(axis=0)
    return [width,win,group,reach,int(balanced),remove,n1,n2,*opt.x,ang,
            np.median(abs(coeff@opt.x-h))*(N@w),*gap,*inside.astype(int)]


def run(archive):
    ims = read_images(archive)
    check_masks(ims)
    marks = landmarks()
    rows,patches,failed = [],[],[]
    for width in [.086,.125]:
        for l,group,tab in sweep(ims,width,[15,19,23],[names[1:3],names[1:]]):
            if width==.086 and l==19 and group=='J012+J015':
                patches = tab
            for reach in [.5,.7,1]:
                for balanced in [False,True]:
                    for drop in [-1,0,1,2,3]:
                        result = fit(tab,width,l,group,reach,balanced,drop)
                        if result:
                            rows.append(result)
                        else:
                            failed.append([width,l,group,reach,int(balanced),drop])
    write('skipped','mask window targets halfwidth balanced omitted',failed)
    write('patches','u7 v7 along across height x y z score weakest rival',patches)
    write('fits','mask window targets halfwidth balanced omitted n_upper n_lower intercept slope_t slope_g angle median_abs gap35 gap65 gap95 gap125 inside35 inside65 inside95 inside125',rows)
    primary = next(r for r in rows if r[:6]==[.086,19,'J012+J015',.5,0,-1])
    c,s,r = primary[8:11]
    n = unit(np.array([-s,-r,1.]))
    def separation(q):
        return (np.array([.8,0,c])-q)@n
    def comparison(point):
        return [*point[:4],separation(point[4:7]),point[-1]]
    write('comparison','label x y z gap within_2_5',[comparison(pt) for pt in marks])
    check = []
    for t in trace['tests']:
        p,q = (np.array(t['seg'])-a)@basis
        ds = unit(q-p)
        line = p+ds*(stations-p[0])[:,None]/ds[0]
        check.append([t['omit'],np.degrees(np.arcsin(abs(n@ds))),*separation(line)])
    write('linecheck','stripe_fit angle gap35 gap65 gap95 gap125',check)
    print(len(rows),'plane fits,',len(failed),'skipped')
    print('Main fit',primary)


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive',type=Path)
    run(parser.parse_args().archive)
