"""Compare dark features on the exposed front plate using 2D image coordinates.

Run from the project root with numpy and OpenCV. The main image transfers use no camera or 3D fit.
The X16 picks refer to the 5184 x 3456 original, recorded as H16's source.
"""
import csv
import hashlib
import json
from pathlib import Path

import cv2 as cv
import numpy as np

root = Path('evidence/abc04')
air = Path('evidence/aircraft')
picks = list(csv.DictReader((root/'damage-picks.csv').open()))
names = [p['id'] for p in picks]
controls = [i for i,p in enumerate(picks) if p['role']=='control']
targets = [i for i,p in enumerate(picks) if p['role']=='target']
assert len(controls)==13 and len(targets)==3
views = ('X16','H12','ABC04')
xy = {v: np.array([[float(p[v+'_x']),float(p[v+'_y'])] for p in picks]) for v in views}
sources = {r['id']:r for r in csv.DictReader((air/'images.csv').open())}
for v in ['ABC04','H12']:
    assert hashlib.sha256((air/(v+'.jpg')).read_bytes()).hexdigest()==sources[v]['working_sha256']
assert sources['H16']['source_sha256']=='2490b3115ed17afd6208f506cb46faa92329cdc4c6113dcacb71bb679f2adec0'
abc = cv.imread(str(air/'ABC04.jpg'),cv.IMREAD_GRAYSCALE)
assert abc.shape==(945,1417)

def write(tag, fields, rows):
    with (root/('damage-'+tag+'.csv')).open('w',newline='') as f:
        w = csv.writer(f,lineterminator='\n')
        w.writerow(fields.split())
        w.writerows([[round(float(x),5) if isinstance(x,(float,np.floating)) else x for x in row] for row in rows])

def transfer(src,dst,model,keep):
    q = np.column_stack((xy[src],np.ones(len(picks))))
    if model=='projective':
        H,_ = cv.findHomography(xy[src][keep],xy[dst][keep],method=0)
        assert H is not None
        p = q@H.T
        return p[:,:2]/p[:,2:]
    assert model=='affine'
    return q@np.linalg.lstsq(q[keep],xy[dst][keep],rcond=None)[0]

def errors(src,dst,model,omit):
    prediction = transfer(src,dst,model,[i for i in controls if i not in omit])
    return prediction,np.linalg.norm(prediction-xy[dst],axis=1)

# A proxy for how well the individual marks can be localized in the new photo.
# Use the 8-connected dark component containing the nearest sampled centre.
components = {}
regions = []
for i in targets:
    q = xy['ABC04'][i]
    # Break ties at half-pixel manual coordinates by choosing the darker pixel.
    x,y = min(((u,v) for u in range(int(np.floor(q[0])),int(np.ceil(q[0]))+1)
                       for v in range(int(np.floor(q[1])),int(np.ceil(q[1]))+1)),
              key=lambda uv: (np.linalg.norm(q-uv),abc[uv[1],uv[0]]))
    for threshold in (80,100,120,140):
        _,labels = cv.connectedComponents((abc<threshold).astype('uint8'),connectivity=8)
        label = labels[y,x]
        if not label:
            regions.append([names[i],threshold,0,'','','','',''])
            continue
        pixels = np.argwhere(labels==label)[:,::-1]
        components[i,threshold] = pixels
        center = pixels.mean(axis=0)
        regions.append([names[i],threshold,len(pixels),*(np.ptp(pixels,axis=0)+1),*center,np.linalg.norm(center-q)])
write('components','target gray_below pixels width height center_x center_y distance_to_pick_px',regions)

checks,tests = [],[]
rim = {'green-ring','top-tab','rim-upper','rim-middle','rim-lower','oval-plate'}
hardware = {'connector-base','bolt','latch','bar-base'}
groups = [('none',[])] + [(names[i],[i]) for i in controls] + [
    ('rim-group',[i for i in controls if names[i] in rim]),
    ('hardware-group',[i for i in controls if names[i] in hardware])]
for src,dst in [('X16','ABC04'),('H12','ABC04'),('X16','H12')]:
    for model in ('projective','affine'):
        baseline = []
        for case,omit in groups:
            p,e = errors(src,dst,model,omit)
            if len(omit)==1:
                i = omit[0]
                checks.append([src,dst,model,names[i],*p[i],*xy[dst][i],e[i]])
                baseline.append(e[i])
            for i in targets:
                pixels = components[i,120] if dst=='ABC04' else None
                nearest = np.linalg.norm(pixels-p[i],axis=1).min() if pixels is not None else ''
                tests.append([src,dst,model,case,names[i],*p[i],*xy[dst][i],*(p[i]-xy[dst][i]),e[i],nearest])
            if case=='none':
                print(src,dst,model,'target errors',e[targets].round(2))
        print('omitted controls, median / max',np.round([np.median(baseline),max(baseline)],2))
write('controls','from to model omitted predicted_x predicted_y observed_x observed_y error_px',checks)
write('tests','from to model omitted target predicted_x predicted_y observed_x observed_y dx dy error_px nearest_dark_pixel_px',tests)

# Independent post-fit comparison. Each vector uses that test's own picks,
# accounting for small reading differences between the two investigations.
def separations(method,observed,predicted):
    for i,j in [(0,1),(0,2),(1,2)]:
        obs = observed[j]-observed[i]
        pred = predicted[j]-predicted[i]
        yield [method,names[targets[i]],names[targets[j]],*obs,*pred,np.linalg.norm(pred-obs)]

vectors = []
for src in ['X16','H12']:
    for model in ('projective','affine'):
        p = transfer(src,'ABC04',model,controls)
        vectors.extend(separations(src+'-'+model,xy['ABC04'][targets],p[targets]))
test = json.loads(Path('evidence/nos-front/bulkhead.json').read_text())['points']
assert [p['name'] for p in test]==['upper','middle','lower']
vectors.extend(separations('omit-ABC04-3D',
               np.array([p['obs']['ABC04'] for p in test]),
               np.array([p['fits']['ABC04']['prediction'] for p in test])))
write('vectors','method start end observed_dx observed_dy predicted_dx predicted_dy error_px',vectors)
