"""Cross-check P06 samples, registration and line constraints without importing streak.py."""
from collections import Counter, defaultdict
import csv
from itertools import combinations_with_replacement, groupby
import json
from pathlib import Path

import numpy as np
from PIL import Image


def read(name):
    return json.loads(Path('src', name + '.json').read_text())


def records(table):
    with open('streak-' + table + '.csv') as f:
        return list(csv.DictReader(f))


def key(r):
    return r['image'], r['trace'], r['setting']


def close(actual, expected):
    np.testing.assert_allclose(actual, expected, atol=2e-7, rtol=0)


views = read('streak')
boxes = read('streak-readings')
images = {}
for k, d in views.items():
    rgb = images[k] = np.asarray(Image.open('evidence/paths/' + k + '.jpg'), dtype=int)
    x, y, w, h = d['tile']
    tile = Image.open('evidence/paths/' + k + '-streak.png')
    assert np.array_equal(rgb[y:y+h, x:x+w], tile)
    assert d['profile'] == rgb[d['row']-1:d['row']+2, x:x+w, 1].tolist()
samples = defaultdict(list)
for table in ['profiles', 'peaks']:
    for r in records(table):
        x, y = int(r['x']), int(r['y'])
        assert images[r['image']][y, x].tolist() == [int(r[c]) for c in ('red','green','blue')]
        if table == 'peaks':
            samples[key(r)].append([x, y])
for (k, trace, setting), p in samples.items():
    if setting == 'main':
        assert views[k][trace]['points'] == p
    x0, y0, x1, y1 = boxes[k][trace]
    assert all(x0 <= x < x1 and y0 <= y < y1 for x, y in p)
    assert len({y for x, y in p}) == len(p)

# Brute force the second-peak search across the whole central scanline.
for r in records('search'):
    k = r['image']
    threshold, colour, radius, contrast = [int(r[a]) for a in
        ('min_green','min_red_minus_blue','radius','min_prominence')]
    setting = 'main' if (threshold,colour)==(110,12) else f'g{threshold}_c{colour}'
    warm = dict((y,x) for x,y in samples[k,'warm',setting])
    assert len(warm) == int(r['warm_rows'])
    options = []
    for y, peak in warm.items():
        rows = range(y-1,y+2)
        if not all(j in warm for j in rows):
            continue
        for x in range(peak-radius, peak+radius+1):
            if not all(3 <= abs(warm[j]-x) <= radius for j in rows):
                continue
            strength = 0
            for j in rows:
                a,b,c,d,e = images[k][j, x-2:x+3, 1]
                drop = min(max(c-a,c-b),max(c-d,c-e))
                if b>c or d>=c or drop<contrast:
                    break
                strength += drop
            else:
                options.append((strength,y,x,peak,peak-x))
    assert len(options) == int(r['candidates'])
    result = [r[s] for s in ('strength','y','other_x','warm_x','difference_x')]
    assert result == (list(map(str,max(options))) if options else ['']*5)
    if (setting,radius,contrast)==('main',12,30) and options:
        assert views[k]['pair'] == list(max(options)[3:1:-1])
        assert views[k]['row'] == max(options)[1]


# Check all orientation scans with a finite set of geometric candidates.
# Extremes change when a line runs parallel to a pair of points. Clamping
# starts when the projection of an extreme pair's midpoint equals +/- r.
# Between these events a positive active error is a concave sinusoidal
# segment (possibly minus r), so its minimum is at one of the endpoints.
def exact_error(p, radius):
    angles = [0.0]
    for a,b in combinations_with_replacement(p,2):
        u,v = a-b
        if u or v:
            angles.append(np.arctan2(-u,v))
        if radius is not None:
            x,y = (a+b)/2
            length = np.hypot(x,y)
            if length and length>=radius:
                angle = np.arctan2(y,x)
                diff = np.arccos(radius/length)
                angles.extend((angle-diff,angle+diff))
    z = p @ np.array([np.cos(angles), np.sin(angles)])
    mid = (z.max(0)+z.min(0))/2
    offset = mid if radius is None else np.clip(mid,-radius,radius)
    return np.min(abs(z-offset).max(0))


for r in records('lines'):
    view = views[r['image']]
    x,y = np.array(samples[key(r)]).T
    line = np.poly1d(np.polyfit(y,x,1))
    miss = [line(v)-u for u,v in (view['middle'],view['right'])]
    close([line[1],*miss,max(abs(line(y)-x))],
          [float(r[a]) for a in ('slope','horizontal_miss_middle_px','horizontal_miss_right_px','max_horizontal_residual_px')])
deviations = []
for r in records('slack') + records('runs'):
    k = r['image']
    view = views[k]
    if 'target' in r:
        p = np.array(samples[key(r)]) - view[r['target']]
        radius = int(r['target_radius'])
        if radius == 0:
            deviations.append(float(r['without_target_px']) - exact_error(p,None))
    else:
        points = [p for p in view['ridge']['points'] if int(r['first_y'])<=p[1]<=int(r['last_y'])]
        p = np.array(points) - view['middle']
        radius = 2
        n = np.array([float(r['nx']),float(r['ny'])])
        close(n@n,1.)
        assert abs(float(r['offset_from_middle']))<=radius
        close(max(abs(p@n-float(r['offset_from_middle']))),float(r['required_px']))
    assert len(p) == int(r['samples'])
    deviations.append(float(r['required_px']) - exact_error(p,radius))
assert min(deviations)>-1e-7 and max(deviations)<.005

# Check all 405 height comparisons independently from the picked references.
grid = read('path-readings')['grids']
extra = read('row-readings')
grid['J008'] = extra['J008']
fits = read('paths')['fits']
wide = {'J007': np.asarray(fits['A-J012-masked']['H']) @ np.linalg.inv(fits['A-J007-masked']['H']),
        'J008': np.asarray(fits['J008-J012']['H'])}
def anchors(k):
    q = grid[k]
    return np.array([*q['marks'][1:],q.get('upper') or extra['upper'][k],q['rows'][0][1]])
ref = anchors('J012')
def mapped(k, model, delta, pts):
    a = anchors(k)
    centre = a[0]+delta
    if model == 'panel':
        xy = np.vstack([centre,pts])
        t = np.c_[xy, np.ones(len(xy))] @ wide[k].T
        t = t[:,:2]/t[:,2,None]
        return t[1:]-t[0]
    idx = {'local':[1,2,3], 'omit_lower':[1,2], 'omit_upper':[1,3], 'omit_right':[2,3]}[model]
    u = a[idx]-centre
    v = ref[idx]-ref[0]
    return (np.array(pts)-centre) @ np.linalg.solve(u.T@u,u.T@v)

for r in records('alignment'):
    d = views[r['image']]
    pts = [[x,d['row']] for x in d['pair']]
    a,b = mapped(r['image'],r['model'],[0,0],pts)
    close([*a,*b,*(a-b)], [float(r[x]) for x in list(r)[2:]])
states = Counter()
for r in records('height'):
    curves = []
    for k in ['J007','J008']:
        d = views[k]
        delta = [int(r['d'+axis+str(d['photo'])]) for axis in 'xy']
        for part in ['warm','ridge']:
            pts = d[part]['points']
            groups = groupby(enumerate(pts),key=lambda v:v[1][1]-v[0])
            runs = [[p for i,p in rows] for _,rows in groups]
            run = next(a for a in runs if a[0][1]<=d['row']<=a[-1][1])
            curves.append(mapped(k,r['model'],delta,run))
    lo = max(q[0,1] for q in curves)
    hi = min(q[-1,1] for q in curves)
    close([lo,hi], [float(r['top']),float(r['bottom'])])
    states[lo<=hi] += 1
    if lo>hi:
        assert not any(list(r.values())[7:])
        continue
    mid=(lo+hi)/2
    levels = [mid,lo,hi]+[y for q in curves for x,y in q if lo<y<hi]
    pos = np.array([np.interp(levels,q[:,1],q[:,0]) for q in curves])
    shift = pos[2:]-pos[:2]
    close([mid,*pos[:,0],*shift[:,0],*shift.min(1),*shift.max(1)], [float(v) for v in list(r.values())[7:]])
    assert shift[0,0]>abs(shift[1,0])
    if r['model']=='local' and list(r.values())[1:5]==['0']*4:
        for j,k in enumerate(['J007','J008']):
            a=views[k]['alignment']
            close(a['delta'],shift[:,0])
            close(a['x'],pos[2*j:2*j+2,0])
            close(a['y'],mid)
assert states == {True:345,False:60}
print(f'Pixel data, peak searches, line fits and height tests passed. Largest scan excess {max(deviations):.6f} px.')
