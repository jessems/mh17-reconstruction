"""Project two upper paint line estimates onto the display. Test the inclinations
on omitted details in the field pair. Run from the root after paint-corner.py
and red-strip.py. All internal distances in mm and crop pixels.
"""
import csv
from hashlib import sha256
from itertools import product
import json
from pathlib import Path

import cv2 as cv
import numpy as np
from numpy.linalg import norm
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
from corner_camera import project, rms
from strip_geometry import (Fit, boundary, cfg, direction, fold, lift, origin, pairs, pose_ids,
                            read, record, slope, target)

out = Path('evidence/strip-tilt')
out.mkdir(exist_ok=True)
cv.setNumThreads(1)


def save(name, rows):
    with (out/(name+'.csv')).open('w', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k: round(v, 6) if isinstance(v, (float, np.floating)) else v for k, v in row.items()})


def acute(x, y):
    return np.degrees(np.arccos(np.clip(abs(x@y)/(norm(x)*norm(y)), 0, 1)))


fit = Fit(record['main'])
with open('evidence/paint-corner/checks.csv') as file:
    checks = list(csv.DictReader(file))
assert fit.focal == int(checks[0]['focal_px'])
assert abs(norm(project(fit.d, lift(fit.a, origin[None], fit.upper))[0] -
                read('evidence/paint-corner/model')['points']['observed']) - float(checks[0]['nearby_miss_px'])) < .0001
with open('evidence/aircraft/images.csv') as file:
    hashes = {r['id']:r['working_sha256'] for r in csv.DictReader(file)}
hashes.update(cfg['hashes'])
sources, images = {}, {}
for k, box in {**cfg['field'], **{k:r['crop'] for k,r in cfg['mounted'].items()}}.items():
    src = Path('evidence/red-strip/'+k+'.png' if k in cfg['hashes'] else 'evidence/aircraft/'+k+'.jpg')
    assert sha256(src.read_bytes()).hexdigest() == hashes[k]
    x,y,w,h = box
    image = cv.imread(str(src))[y:y+h, x:x+w]
    assert image.shape[:2] == (h,w)
    images[k] = image
    assert cv.imwrite(str(out/(k+'.png')), image)
    sources[k] = dict(crop=box, source=str(src), credit=cfg['mounted'].get(k,{}).get('credit','Jeroen Akkermans'))


def measure(k, channel='red', trim=0, smooth=1., change=(0,0)):
    description = cfg['mounted'][k]
    x0,y0 = description['crop'][:2]
    a,b = description['ends']
    left,right = description['run']
    y,s,sigma = description['guide']
    blue, green, red = cv.split(images[k].astype(float))
    signal = dict(red=red-(green+blue)/2, rg=red-green, rb=red-blue)[channel]
    # Maximal vertical rise in excess red in the guided band.
    g = gaussian_filter1d(signal, sigma*smooth, axis=0, order=1)
    cols = np.arange(left+trim, right+1-trim)
    scan = np.rint(y+s*(cols-a)).astype(int)-y0
    j = cols-x0
    i = scan + g[scan[:,None]+np.arange(-4,5),j[:,None]].argmax(1)-4
    lo,peak,hi = [g[i+di,j] for di in [-1,0,1]]
    rows = i+y0+.5*(lo-hi)/(lo-2*peak+hi)
    line = np.polyfit(cols,rows,1)
    x = np.array([a,b])+change
    return np.c_[x,np.polyval(line,x)], np.c_[cols,rows]


def compare(test, k, label, obs, pred):
    dx, dy = pred-obs
    d = direction(pred)-direction(obs)
    return dict(test=test, view=k, plane=label, observed_px=norm(direction(obs)), predicted_px=norm(direction(pred)),
                lip_miss_px=norm(dx), tear_miss_px=norm(dy), both_rms_px=rms(pred-obs),
                dx_px=d[0], dy_px=d[1], vector_miss_px=norm(d), direction_gap_deg=acute(direction(pred), direction(obs)))


def placed(g, label):
    return lift(g.a, boundary, g.planes[label])


model = dict(photos=sources, mounted={}, field={}, points={}, centre={})
observations, comparisons, samples = {}, [], []
labels = ['middle','upper']
for k, desc in cfg['mounted'].items():
    obs, picks = measure(k)
    observations[k] = obs
    samples.extend(dict(view=k, x=x, y=y) for x,y in picks)
    predictions = {label:project(fit.mounted[k],placed(fit,label)) for label in labels}
    model['mounted'][k] = dict(observed=obs, **predictions)
    for label, pred in predictions.items():
        comparisons.append(compare('main',k,label,obs,pred))
        for name, options in [('rg',dict(channel='rg')), ('rb',dict(channel='rb')), ('trim',dict(trim=1)),
                              ('less blur',dict(smooth=.7)), ('more blur',dict(smooth=1.4))]:
            comparisons.append(compare(name,k,label,measure(k,**options)[0],pred))
        b = desc['bracket']
        for i,j in product([-b,0,b], repeat=2):
            if i or j:
                comparisons.append(compare(f'ends {i} {j}',k,label,measure(k,change=(i,j))[0],pred))
        for name, transform in record['omitted'].items():
            q = (placed(fit,label)+fit.offset)@np.array(transform)[:3,:3].T + 1000*np.array(transform)[:3,3]-fit.offset
            comparisons.append(compare('placement '+name,k,label,obs,project(fit.mounted[k],q)))
        for shift in [-10,10]:
            q = boundary.copy()
            q[1] += slope*shift
            pred2 = project(fit.mounted[k],lift(fit.a,q,fit.planes[label]))
            comparisons.append(compare(f'tear {shift}',k,label,obs,pred2))
save('samples', samples)
endpoints = []
for k, lines in model['mounted'].items():
    for label, line in lines.items():
        endpoints.append(dict(view=k,method=label,lip_x=line[0,0],lip_y=line[0,1],tear_x=line[1,0],tear_y=line[1,1]))
save('lines', endpoints)


# Reconstruct both ends using mounted observations alone. H03 and X16
# established display scale with different details. H12 tests this line.
def reconstruct(names):
    def error(q):
        return np.concatenate([((project(fit.mounted[k],q.reshape(2,3))-observations[k])/
                                (3 if k=='X16' else 1)).ravel() for k in names])
    start = (placed(fit,'middle')+placed(fit,'upper'))/2
    solution = least_squares(error,start.ravel())
    assert solution.success
    return solution.x.reshape(2,3)


mount = []
for key in ['X16','H12','D609','D616']:
    measured = reconstruct(['H03',key])
    for k in observations:
        miss = project(fit.mounted[k],measured)-observations[k]
        mount.append(dict(pair='H03+'+key,view=k,used=int(k in ['H03',key]),
                          lip_px=norm(miss[0]),tear_px=norm(miss[1]),length_mm=norm(direction(measured)),
                          **{label+'_gap_deg':acute(direction(measured),direction(placed(fit,label))) for label in labels}))
save('display',mount)

# Intersections of infinite planes are geometric diagnostics. They are not
# traces of a physical crease. Report proximity and direction separately.
centres, held, geometry = [], [], []
names = list(fit.planes)
def centre_test(test, g):
    x = lift(g.a,pairs[[target],:2],g.fold)[0]
    for label, patch in g.planes.items():
        est = g.centre(patch)
        theta = acute(patch[1],g.fold[1])
        dist = abs((x-patch[0])@patch[1])/np.sin(np.radians(theta)) if label!='fold' else ''
        centres.append(dict(test=test,plane=label,x88=est[0],y88=est[1],miss_px=norm(est-pairs[target,2:]),
                            tilt_from_fold_deg=theta,intersection_mm=dist))
        if test=='main':
            model['centre'][label] = est


centre_test('main',fit)
for q in np.r_[target,fold]:
    model['points'][f'R{q+1:02d}'] = pairs[q]
groups = []
for omitted in [*fold[:,None], *np.array_split(fold,3)]:
    key = ' '.join(f'R{n+1:02d}' for n in omitted)
    g = Fit(record['calibration'][key],omit=omitted)
    assert not np.isin(omitted,np.r_[g.other, pose_ids[g.controls]]).any()
    if len(omitted)==1:
        centre_test('omit '+key,g)
        model['field'][key] = {}
    for i in omitted:
        label = f'R{i+1:02d}'
        for name, patch in g.planes.items():
            est = g.at_fold(i,patch)
            row = dict(mark=label,plane=name,x88=est[0],y88=est[1],read_x=pairs[i,2],read_y=pairs[i,3],
                       miss_px=norm(est-pairs[i,2:]),distance_mm=norm(fit.x[i]-fit.x[target]),focal302=g.focal)
            if len(omitted)==1:
                held.append(row)
                model['field'][key][name] = est
            else:
                groups.append(dict(omitted=key,**row))
save('triples',groups)

save('neighbours',held)


def describe(test, g):
    if test!='main':
        centre_test(test,g)
    for name, patch in g.planes.items():
        # Supplement the leave-one-out predictions with calibration checks
        # using all nine centres and a common offset for all orientations.
        err = np.array([g.at_fold(i,patch)-pairs[i,2:] for i in fold])
        geometry.append(dict(test=test,plane=name,focal302=g.focal,neighbour_rms_px=rms(err),
                             median_px=np.median(norm(err,axis=1)),tilt_from_fold_deg=acute(patch[1],g.fold[1])))
        if test!='main' and name in labels:
            for k in observations:
                pred = project(g.mounted[k],placed(g,name))
                comparisons.append(compare(test,k,name,observations[k],pred))


describe('main',fit)
for key in ['3200','3400','3600','3800','background']:
    describe('field '+key,Fit(record['calibration'][key]))
for f, camera, error in fit.profile:
    if error <= 1:
        upper = fit.patch(camera)
        for k in observations:
            pred = project(fit.mounted[k],lift(fit.a,boundary,upper))
            comparisons.append(compare('indoor '+str(f),k,'upper',observations[k],pred))
save('mounted',comparisons)
save('centre',centres)
save('calibration',geometry)
(out/'model.json').write_text(json.dumps(model, default=lambda v:v.round(6).tolist(),
                                         allow_nan=False, separators=(',', ':'))+'\n')
for row in comparisons:
    if row['test']=='main':
        print(row['view'],row['plane'],*[round(row[k],2) for k in
          ['observed_px','predicted_px','lip_miss_px','tear_miss_px','vector_miss_px']])
for key in names:
    errors = np.array([q['miss_px'] for q in held if q['plane']==key])
    print(key, 'median',np.median(errors),'RMS',rms(errors))


# A fixed plate for the written note. Marks are at source pixel centres.
def panel(k, title, layers):
    x,y,w,h = sources[k]['crop']
    scale = 580/w
    height = round(h*scale)
    pic = cv.resize(images[k], (580,height), interpolation=cv.INTER_CUBIC)
    def point(q):
        return tuple(np.rint((q-[x,y]+.5)*[scale,height/h]-.5).astype(int))
    def draw(start,end,color,field=False):
        p,q = point(start),point(end)
        for weight,c in [(5,(23,28,33)),(2,color)]:
            cv.line(pic,p,q,c,weight,cv.LINE_AA)
            cv.circle(pic,p,8,(23,28,33) if weight==5 else (255,255,255),weight,cv.LINE_AA)
            if field:
                cv.drawMarker(pic,q,c,cv.MARKER_CROSS,14,weight,cv.LINE_AA)
            else:
                cv.circle(pic,q,6,c,weight,cv.LINE_AA)
    for start,end,col in layers:
        draw(start,end,col,k=='N088')
    if k=='N088':
        for weight,c in [(5,(25,28,33)), (2,(48,210,255))]:
            cv.circle(pic,point(pairs[target,2:]),19,c,weight,cv.LINE_AA)
    pic = cv.copyMakeBorder(pic, 46,0,0,0, cv.BORDER_CONSTANT, value=(33,28,22))
    cv.putText(pic,title,(18,30),0,.67,(245,243,238),1,cv.LINE_AA)
    return pic


gold,cyan,white = (40,205,255),(255,247,54),(255,255,255)
lines = model['mounted']['X16']
plate = []
for shift in [False,True]:
    layers = []
    for name,col in [('middle',gold),('upper',cyan),('observed',white)]:
        pts = lines[name]
        delta = lines['observed'][0]-pts[0] if shift else np.zeros(2)
        layers.append((pts[0]+delta,pts[1]+delta,col))
    plate.append(panel('X16','X16   /   '+('Aligned at lip' if shift else 'As projected'),layers))
assert cv.imwrite(str(out/'display.jpg'),np.hstack(plate),[cv.IMWRITE_JPEG_QUALITY,93])
plate = []
for name,title in [('upper','Corner tilt'),('fold','Local fold')]:
    layers = [(model['points'][k][2:],row[name],cyan) for k,row in model['field'].items()]
    plate.append(panel('N088','N088   /   '+title,layers))
assert cv.imwrite(str(out/'field.jpg'),np.hstack(plate),[cv.IMWRITE_JPEG_QUALITY,93])
