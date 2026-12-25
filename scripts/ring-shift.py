"""Compare the rim and paint in the field and on display. See RING-SHIFT.md.
Optional argument: folder of N087.jpg and X16.jpg to refresh the input crops.
"""
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import sys

import cv2 as cv
import numpy as np
from numpy.linalg import norm
from scipy.optimize import least_squares
from scipy.spatial.transform import Rotation

from corner_camera import project, rays
from strip_geometry import Fit, boundary, lift, pairs, read, record, spec

cv.setNumThreads(1)
out = Path('evidence/ring-shift')
config = read('src/ring-shift')
photos = config['photos']
tilt = read('evidence/strip-tilt/model')['mounted']


def save(name, data):
    with (out/(name+'.csv')).open('w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=data[0].keys(), lineterminator='\n')
        writer.writeheader()
        for row in data:
            writer.writerow({k: round(v, 6) if isinstance(v, (float, np.floating)) else v for k,v in row.items()})


def load_image(key):
    meta = photos[key]
    dst = out/(key+'.png')
    x,y,w,h = meta['crop']
    if len(sys.argv)>1:
        src = Path('evidence/aircraft' if key=='H12' else sys.argv[1])/(key+'.jpg')
        table, ident, column = {'H12':('aircraft/images','H12','working_sha256'),
                                'N087':('census/sources','N087','sha256'),
                                'X16':('cockpit-state/sources','H16','source_sha256')}[key]
        with open('evidence/'+table+'.csv') as file:
            digest = next(r[column] for r in csv.DictReader(file) if r['id']==ident)
        assert sha256(src.read_bytes()).hexdigest()==digest, src
        x,y = np.array([x,y])+spec['boxes'].get(key,[0,0])[:2]
        assert cv.imwrite(str(dst),cv.imread(str(src))[y:y+h,x:x+w])
    assert sha256(dst.read_bytes()).hexdigest()==meta['sha256'], dst
    image = cv.imread(str(dst))
    assert image.shape[:2]==(h,w)
    return image


images = {k:load_image(k) for k in photos}
paint = {key:dict(name=name, N087=boundary[i],
                  **{k:tilt[k]['observed'][i] for k in ('X16','H12')})
         for i,(key,name) in enumerate([('lip','Paint at lip'), ('tear','Paint at tear')])}
marks = {**config['breaks'], **paint, **config['ring'], **config['fold']}
model = dict(photos=photos, points=marks, lines={}, positions={}, mounted={})


def picks(keys, photo):
    return np.array([marks[k][photo] for k in keys],float)


# A fixed pixel in the first photo maps to a straight line in the second
# as depth varies. Orient the unit normal down the destination image.
def nearest(first, second, uv, observed):
    c,r = rays(first,uv)
    line = np.cross(second@np.r_[c,1], r@second[:,:3].T)
    line /= norm(line[:,:2],axis=1)[:,None]
    line[line[:,1]<0] *= -1
    miss = np.sum(line[:,:2]*observed,axis=1)+line[:,2]
    return observed-miss[:,None]*line[:,:2],miss,line


def locate(first, second, uv, observed):
    # Keep N087 fixed. Triangulate only after putting the other pick
    # on its line, so arbitrary projection-matrix scales cannot weight it.
    foot,miss,_ = nearest(first,second,uv,observed)
    q = cv.triangulatePoints(first,second,uv.T.copy(),foot.T.copy())
    xyz = (q[:3]/q[3]).T
    assert np.max(abs(project(first,xyz)-uv))<1e-5
    assert np.max(abs(project(second,xyz)-foot))<1e-5
    return xyz,miss


def grid(key):
    d = config['brackets'][key]
    return list(product([-d,0,d],repeat=2))


fit = Fit(record['main'])
first = np.array(record['main']['N087'])
origins = {'X16':np.array(spec['boxes']['X16'][:2]), 'H12':np.zeros(2)}
cameras = {}
for k in origins:
    m = np.array(record['mounted'][k])
    m[:2] -= np.outer(origins[k],m[2])
    cameras[k] = m
fields = {'main':first, **{'field '+k:np.array(v['N087']) for k,v in record['calibration'].items()},
          **{'omit '+k:first@np.linalg.inv(delta) for k,delta in record['omitted'].items()}}
tests, brackets, controls = [], [], []
for view,cam in cameras.items():
    keys = [k for k in [*config['breaks'],*paint] if view in marks[k]]
    u,v = picks(keys,'N087'), picks(keys,view)
    for trial,source in fields.items():
        foot,miss,line = nearest(source,cam,u,v)
        # Move every line by the shortest 2D translation that puts the
        # break on its own line. There is no constraint along that line.
        shift = v[0]-foot[0]
        after = miss-line[:,:2]@shift
        assert keys[0]=='outer' and abs(after[0])<1e-7
        if trial=='main':
            model['lines'][view] = {k:dict(foot=foot[i], normal=line[i,:2]) for i,k in enumerate(keys)}
        for i,k in enumerate(keys):
            tests.append(dict(trial=trial,view=view,mark=k,x87=u[i,0],y87=u[i,1],x=v[i,0],y=v[i,1],
                              closest_x=foot[i,0],closest_y=foot[i,1],signed_px=miss[i],aligned_px=after[i]))
    if view=='X16':
        for a,b in product(grid('N087'),grid(view)):
            _,miss,_ = nearest(first,cam,u+a,v+b)
            for i,k in enumerate(keys):
                brackets.append(dict(mark=k,dx87=a[0],dy87=a[1],dx16=b[0],dy16=b[1],signed_px=miss[i]))
        for label,xy in spec[view].items():
            pixel = pairs[[int(label[1:])-1],:2]
            for trial in ('main','omit '+label):
                _,error,_ = nearest(fields[trial],cam,pixel,np.array([xy])-origins[view])
                controls.append(dict(mark=label,trial=trial,signed_px=error[0]))
save('lines',tests)
save('picks',brackets)
save('lower',controls)

# Use the recovered close-up for a depth estimate. No rim point enters
# the recovered camera solution or the twelve-detail paint plane.
fixed = ['outer','inner']
pos = fixed+list(paint)
uv,xy = picks(fixed,'N087'),picks(fixed,'D302')
depths, anchor_tests = [], []
for focal,cam,err in fit.profile:
    if err>1:
        continue
    rim,delta = locate(fit.a,cam,uv,xy)
    edge = lift(fit.a,boundary,fit.patch(cam))
    for view,m in fit.mounted.items():
        if view not in cameras:
            continue
        pred = project(m,np.vstack([rim,edge]))
        shift = marks['outer'][view]-pred[0]
        if focal==fit.focal:
            assert np.max(abs(pred[2:]-tilt[view]['upper']))<1e-5
            model['positions'][view] = {k:p for k,p in zip(pos,pred) if view in marks[k]}
        for i,key in enumerate(pos):
            if view not in marks[key]:
                continue
            diff = pred[i]-marks[key][view]
            depths.append(dict(focal_px=focal,pose_rms_px=err,view=view,mark=key,
                               closest_miss302_px=abs(delta[i]) if i<2 else '',
                               x=pred[i,0],y=pred[i,1],dx=diff[0],dy=diff[1],miss_px=norm(diff),
                               aligned_dx=(diff+shift)[0],aligned_dy=(diff+shift)[1],aligned_px=norm(diff+shift)))
    if focal==fit.focal:
        for a,b,c in product(grid('N087'),grid('D302'),grid('X16')):
            q,_ = locate(fit.a,cam,uv[:1]+a,xy[:1]+b)
            m = fit.mounted['X16']
            adjustment = marks['outer']['X16']+np.array(c)-project(m,q)[0]
            residual = norm(project(m,edge)+adjustment-picks(paint,'X16'),axis=1)
            anchor_tests.append(dict(x87=a[0],y87=a[1],x302=b[0],y302=b[1],x16=c[0],y16=c[1],
                                     lip_px=residual[0],tear_px=residual[1]))
save('depth',depths)
save('anchor',anchor_tests)
model['focal'] = fit.focal



# Can a change to the single 3D placement account for the discrepancy?
# Express the same seven parameters as red-strip.py relative to its solution.
# Include a scalar constraint from the break, without using any paint endpoints.
def refit(weight):
    def transform(z):
        t = np.eye(4)
        t[:3,:3] = Rotation.from_rotvec(z[:3]).as_matrix()*np.exp(z[6])
        t[:3,3] = z[3:6]
        return t

    def errors(z):
        t = transform(z)
        q = fit.x@t[:3,:3].T+t[:3,3]
        terms = []
        for view,w in [('H03',3),('X16',1)]:
            ids = [int(k[1:])-1 for k in spec[view]]
            obs = np.array(list(spec[view].values()))-origins.get(view,0)
            terms.extend((w*(project(fit.mounted[view],q[ids])-obs)).ravel())
        _,gap,_ = nearest(fit.a,fit.mounted['X16']@t,picks(['outer'],'N087'),picks(['outer'],'X16'))
        return np.r_[terms, weight*gap]

    result = least_squares(errors,np.zeros(7),loss='soft_l1',f_scale=3,x_scale='jac')
    assert result.success
    z = result.x
    return transform(z),dict(weight=weight,rotation_deg=np.degrees(norm(z[:3])),
                             centre_mm=norm(z[3:6]),scale=np.exp(z[6]))


trials, landmarks = [], []
for weight in [0,.5,1,2,10]:
    t,change = refit(weight)
    if not weight:
        assert np.max(abs(t-np.eye(4)))<.001
    for view in ('H03','X16','H12'):
        m = fit.mounted[view]@t
        if view!='H12':
            for key,obs in spec[view].items():
                pred = project(m,fit.x[[int(key[1:])-1]])[0]
                landmarks.append(dict(weight=weight,view=view,mark=key,miss_px=norm(pred+origins.get(view,0)-obs)))
        keys = [k for k in config['breaks'] if view in marks[k]]
        u = np.vstack([picks(keys,'N087').reshape(-1,2),boundary])
        v = np.vstack([picks(keys,view).reshape(-1,2),tilt[view]['observed']])
        _,gap,_ = nearest(fit.a,m,u,v)
        for patch in ['middle','upper']:
            pred = project(m,lift(fit.a,boundary,fit.planes[patch]))
            assert np.allclose(pred,tilt[view][patch],atol=.001) or weight
            for i,key in enumerate(keys+list(paint)):
                miss = norm(pred[i-len(keys)]-v[i]) if key in paint else ''
                trials.append(dict(**change,view=view,plane=patch,mark=key,signed_px=gap[i],miss_px=miss))
save('refit',trials)
save('landmarks',landmarks)


# Separate 2D check between mounted views. No 3D cameras enter this fit.
def transfer(x,y,points,method):
    if method=='affine':
        coef,_,rank,_ = np.linalg.lstsq(np.c_[x,np.ones(len(x))],y,rcond=None)
        assert rank==3
        return np.c_[points,np.ones(len(points))]@coef
    # Complex multiplication gives uniform scale and rotation without reflection.
    z,w,t = [a[:,0]+1j*a[:,1] for a in (x,y,points)]
    r = z-z.mean()
    t = (t-z.mean())*np.vdot(r,w-w.mean())/np.vdot(r,r)+w.mean()
    return np.c_[t.real,t.imag]


keys = [*config['ring'],'outer',*paint,*config['fold']]
x,y = [picks(keys,k) for k in ('X16','H12')]
aligned = []
for method in ['similarity','affine']:
    model['mounted'][method] = {}
    for omit in ['none',*config['ring']]:
        used = [k for k in config['ring'] if k!=omit]
        assert not set(used).intersection([*paint,*config['fold'],'outer'])
        pred = transfer(picks(used,'X16'),picks(used,'H12'),x,method)
        for i,k in enumerate(keys):
            group = 'rim' if k in config['ring'] or k=='outer' else 'paint' if k in paint else 'fold'
            shown = (k==omit if k in config['ring'] else omit=='none')
            if shown:
                assert k not in used
                model['mounted'][method][k] = pred[i]
            diff = pred[i]-y[i]
            aligned.append(dict(method=method,omitted=omit,mark=k,group=group,used=int(k in used),shown=int(shown),
                                x16=x[i,0],y16=x[i,1],x12=y[i,0],y12=y[i,1],pred_x=pred[i,0],pred_y=pred[i,1],
                                dx=diff[0],dy=diff[1],miss_px=norm(diff)))
save('mounted',aligned)
(out/'model.json').write_text(json.dumps(model,default=lambda v:v.round(7).tolist(),allow_nan=False,
                                          separators=(',',':'))+'\n')
for r in tests:
    if r['trial']=='main':
        print(r['view'],r['mark'],round(r['signed_px'],2),round(r['aligned_px'],2))

# Plates in source-pixel coordinates, with no warp between photographs.
white, gold, cyan, ink = (255,255,255), (54,207,255), (249,246,66), (35,27,19)


class Panel:
    def __init__(self, view, title, box, width):
        self.view = view
        x,y,w,h = box
        self.start = np.array([x,y])
        i,j = self.start-photos[view]['crop'][:2]
        height = round(h*width/w)
        self.scale = np.array([width/w,height/h])
        self.pic = cv.resize(images[view][j:j+h,i:i+w], (width,height), interpolation=cv.INTER_CUBIC)
        self.title = title

    def loc(self, uv):
        return tuple(np.rint((uv-self.start+.5)*self.scale-.5).astype(int))

    def point(self, key):
        return np.array(marks[key][self.view])

    def mark(self, uv, col, radius=9, cross=False):
        for weight,c in [(5,ink),(2,col)]:
            if cross:
                cv.drawMarker(self.pic,self.loc(uv),c,cv.MARKER_CROSS,radius*2,weight,cv.LINE_AA)
            else:
                cv.circle(self.pic,self.loc(uv),radius,c,weight,cv.LINE_AA)

    def line(self, a,b,col):
        for weight,c in [(4,ink),(2,col)]:
            cv.line(self.pic,self.loc(a),self.loc(b),c,weight,cv.LINE_AA)

    def finish(self):
        im = cv.copyMakeBorder(self.pic,46,0,0,0,cv.BORDER_CONSTANT,value=ink)
        cv.putText(im,self.title,(15,30),0,.65,white,1,cv.LINE_AA)
        return im


def plate(name,parts):
    assert cv.imwrite(str(out/(name+'.jpg')),np.hstack([p.finish() for p in parts]),
                      [cv.IMWRITE_JPEG_QUALITY,94])


parts = []
for k,title,box in [('N087','N087   /   In the field',[-135,319,438,511]),
                    ('X16','X16   /   On display',[-41,-40,150,175])]:
    pane = Panel(k,title,box,528)
    pane.line(pane.point('lip'),pane.point('tear'),white)
    for name in paint:
        pane.mark(pane.point(name),white)
    for name in config['breaks']:
        pane.mark(pane.point(name),gold,10)
    parts.append(pane)
plate('pair',parts)

parts = []
for aligned in [False,True]:
    pane = Panel('X16','X16   /   '+('Aligned on the break' if aligned else 'Original placement'),
                 [-14,-6,120,90],580)
    pts = model['positions']['X16']
    shift = pane.point('outer')-pts['outer'] if aligned else np.zeros(2)
    pane.line(pane.point('lip'),pane.point('tear'),white)
    pane.line(pts['lip']+shift,pts['tear']+shift,cyan)
    for name,uv in pts.items():
        pane.mark(pane.point(name),white if name in paint else gold,12)
        pane.mark(uv+shift,cyan,8,True)
    parts.append(pane)
plate('shift',parts)

parts = []
for k,title in [('X16','X16   /   Reference'),('H12','H12   /   Held-out predictions')]:
    pane = Panel(k,title,photos[k]['crop'],520 if k=='X16' else 558)
    for name in keys:
        pane.mark(pane.point(name),gold if name in config['ring'] else white,10)
        if k=='H12':
            pane.mark(model['mounted']['similarity'][name],cyan,7,True)
    parts.append(pane)
plate('pair-mounted',parts)
