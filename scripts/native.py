"""Inspect only four July originals. Keep full JPEGs inside the read-only archive."""
import csv
from hashlib import sha256
import io
from itertools import product
import json
import os
from pathlib import Path
import sys
import zipfile

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, maximum_filter, minimum_filter
import relief

base = Path('evidence/native')
names = relief.ids + ['J015']
# Full-image JPEG coordinates. Boxes were selected after visual inspection.
context = {'J012': (1835, 1498, 280, 235), 'J007': (206, 1637, 352, 289),
           'J008': (2398, 688, 442, 356), 'J015': (130, 1151, 262, 226)}
boxes = [(1983, 1627, 28, 24), (427, 1787, 34, 35), (2609, 893, 28, 36)]
tiles = {'J012': (1978, 1622, 38, 34), 'J007': (422, 1782, 44, 45),
         'J008': (2604, 888, 38, 46), 'gap': (2565, 843, 45, 45)}
# Three candidate assignments in native JPEG pixels. The first two were
# picked after inspecting all matches. The third tests an alternative in 114.
selected = [[(2004, 1637), (449, 1806), (2627, 914)],
            [(2006, 1641), (448, 1813), (2630, 919)],
            [(2006, 1641), (448, 1813), (2628, 928)]]


def table(name, keys, rows):
    with open('native-'+name+'.csv', 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n')
        w.writerow(keys.split())
        w.writerows(rows)


def extract(folder):
    base.mkdir(exist_ok=True)
    album = '2014-07-23-site'
    inventory = {r['id']: r for r in csv.DictReader(open('evidence/paths/inventory.csv'))}
    sources = {r['flickr_id']: r for r in csv.DictReader((folder/'photos.csv').open()) if r['album'] == album}
    archive = next(r for r in csv.DictReader((folder/'archives.csv').open()) if r['album'] == album)
    records, imgs = [], {}
    with zipfile.ZipFile(folder/archive['reserve_path']) as z:
        for key in names:
            item = inventory[key]
            original = sources[item['flickr_id']]
            raw = z.read(original['member'])
            assert len(raw) == int(original['original_bytes'])
            assert sha256(raw).hexdigest() == original['original_sha256']
            with Image.open(io.BytesIO(raw)) as src:
                assert src.size == (4608, 2592) and src.getexif().get(274, 1) == 1 and src.mode == 'RGB'
                small = src.resize((1024, 576), Image.Resampling.LANCZOS)
                buf = io.BytesIO()
                small.save(buf, 'JPEG', quality=95, subsampling=0, icc_profile=src.info.get('icc_profile'))
                assert sha256(buf.getvalue()).hexdigest() == item['sha256']
                if key == 'J008':
                    check_reduction(src, small, Image.open(io.BytesIO(buf.getvalue())))
                x, y, w, h = context[key]
                image = src.crop((x, y, x+w, y+h))
                out = base/(key+'.png')
                image.save(out, optimize=True)
                imgs[key] = np.array(image).astype(float)
                records.append([key, original['member'], original['original_sha256'], item['sha256'],
                                x, y, w, h, sha256(out.read_bytes()).hexdigest()])
                for tile in ([key] if key in tiles else []) + (['gap'] if key == 'J008' else []):
                    a, b, c, d = tiles[tile]
                    src.crop((a, b, a+c, b+d)).save(base/(tile+'-detail.png'), optimize=True)
    table('sources', 'image member original_sha256 reduced_sha256 x y width height crop_sha256', records)
    return imgs


def check_reduction(src, small, jpeg):
    rows = []
    for filt in ['LANCZOS', 'BICUBIC', 'BOX', 'BILINEAR']:
        im = small if filt == 'LANCZOS' else src.resize(small.size, getattr(Image.Resampling, filt))
        for y in range(190, 196):
            readings = [im.getpixel((i, y))[1] for i in (573, 574, 575)]
            served = [jpeg.getpixel((i, y))[1] for i in (573, 574, 575)]
            rows.append([filt, y, *readings, *served])
    table('resize', 'filter row pre573 pre574 pre575 jpeg573 jpeg574 jpeg575', rows)


def profile(im):
    # A reduced pixel centred at u maps to 4.5*(u+0.5)-0.5 in the original.
    # Test every original centre in the half-open footprints of rows 191 to 193.
    x, y = context['J008'][:2]
    result, info = [], []
    for row in range(859, 873):
        line = im[row-y, 2575-x:2596-x].astype(int)
        j = int(np.floor((row+.5)/4.5))
        for i, band in enumerate('RGB'):
            v = line[:, i]
            # Separate windows around the old column. Resolve ties to the left.
            a = int(np.argmax(v[2:9]))+2
            b = int(np.argmax(v[10:20]))+10
            valley = int(np.argmin(v[a:b+1]))+a
            low = min(v[a], v[b]) - v[valley]
            local = all(v[k] >= max(v[k-1], v[k+1]) for k in (a, b))
            result.append([row, j, band, a+2575, b+2575, valley+2575,
                           v[a], v[b], v[valley], v[10], low, int(local), *v])
            if band == 'G':
                info.append([j, a, b, v.tolist()])
    table('profiles', 'row reduced_row band left right trough v_left v_right v_trough v_2585 depth both_local '+
          ' '.join('x'+str(x) for x in range(2575, 2596)), result)
    return info


def peaks(im, i, s=.85, channel=1):
    x, y, w, h = boxes[i]
    x0, y0 = context[names[i]][:2]
    z = gaussian_filter(im[:, :, channel], s)
    strength = z-minimum_filter(z, 9)
    v, u = np.where((z == maximum_filter(z, 5)) & (z >= 40) & (strength > 10))
    return [(int(a+x0), int(b+y0), z[b, a], strength[b, a]) for a, b in zip(u, v)
            if x <= a+x0 < x+w and y <= b+y0 < y+h]


def matching(imgs, ui):
    records, candidates = [], []
    for i, key in enumerate(relief.ids):
        for channel, s in [(1, t) for t in (0, .5, .85, 1, 1.25, 1.5, 2)] + [(0, .85), (2, .85)]:
            points = peaks(imgs[key], i, s, channel)
            if s == .85 and channel == 1:
                candidates.append([(x, y) for x, y, *_ in points])
            for j, r in enumerate(points):
                records.append([key, 'RGB'[channel], s, j, *r])
    table('peaks', 'image channel sigma index x y level contrast', records)
    _, _, cams = relief.load()
    fits = {r['fit']: np.array([float(r[k]) for k in 'abc'])
            for r in csv.DictReader(open('relief-planes.csv'))
            if r['group'] == 'near' and r['omitted'] == 'none'}
    threshold = max(float(r['worst']) for r in csv.DictReader(open('relief-checks.csv'))
                    if r['fit'] == 'repeat' and r['group'] == 'near')
    tests, shifts = [], []
    for indices in product(*[range(len(a)) for a in candidates]):
        triple = [a[j] for a, j in zip(candidates, indices)]
        p = (np.array(triple)-1.75)/4.5
        tag = 'ABC'[selected.index(triple)] if triple in selected else ''
        for fit, P in cams.items():
            if fit != 'repeat' and not tag:
                continue
            H = relief.homographies(P, fits[fit])
            q = relief.constrained(H, p)
            e = np.linalg.norm(q-p, axis=1)
            f = np.linalg.norm(relief.project(P, relief.free_point(P, p))-p, axis=1)
            if fit == 'repeat':
                tests.append([tag, *indices, *e, max(e), *f, max(f)])
            if tag:
                shifts.append([fit, tag, max(e), max(f)])
    table('triples', 'tag i110 i111 i114 plane110 plane111 plane114 plane_max free110 free111 free114 free_max', tests)
    table('fits', 'fit tag plane_max free_max', shifts)
    valid = [r for r in tests if r[7] <= threshold]
    pairs = [a[1:4]+b[1:4] for a, b in product(valid, repeat=2)
             if all(c[j][1] < c[k][1] for j, k, c in zip(a[1:4], b[1:4], candidates))]
    table('pairs', 'upper110 upper111 upper114 lower110 lower111 lower114', pairs)
    print('candidates, all, plane, free, ordered pairs', list(map(len, candidates)), len(tests),
          len(valid), sum(r[11] <= threshold for r in tests), len(pairs))
    ui.update(choices=selected, errors=[round(next(r[7] for r in tests if r[0] == t), 4) for t in 'ABC'],
              total=len(tests), passed=len(valid), pairs=len(pairs), limit=round(threshold, 4))


def main():
    folder = Path(sys.argv[1] if len(sys.argv)>1 else Path(os.environ.get('MH17_RESEARCH', 'research')) / 'flickr')
    imgs = extract(folder)
    ui = dict(tiles=tiles, context=context, profiles=profile(imgs['J008']))
    matching(imgs, ui)
    Path('src/native.json').write_text(json.dumps(ui, separators=(',', ':'))+'\n')


if __name__ == '__main__':
    main()
