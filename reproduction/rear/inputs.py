"""Trace the rear-view measurement file back to earlier image readings.

Only 2D image marks and the crop offsets are read. No previous poses, 3D
points or fitted flight/damage model are involved. Coordinate origin is the
upper left corner of the 1024 x 576 frame. Original pixel centres have +0.5.
"""

import csv
import json
from hashlib import sha256
from io import BytesIO, StringIO
from pathlib import Path
from PIL import Image

import photos

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCES = (
    'src/census-panel.txt',
    'src/behind.json',
    'evidence/retrace/readings.json',
    'reproduction/layers/points.csv',
    'reproduction/layers/design.json',
)


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def polygon_location(points, method):
    if method == 'box':
        return tuple((min(values) + max(values)) / 2 for values in zip(*points))
    # Signed first moment divided by signed area. Works with either winding.
    pairs = list(zip(points, points[1:] + points[:1]))
    weights = [x * v - y * u for (x, y), (u, v) in pairs]
    if abs(sum(weights)) < 1e-5:
        raise ValueError('Outline has negligible signed area')
    return tuple(
        sum((p[i] + q[i]) * w for (p, q), w in zip(pairs, weights)) / (3 * sum(weights))
        for i in range(2)
    )


def baseline(spec):
    ref, links, traces, details, windows = (ROOT / name for name in SOURCES)

    def point(group, name, view, xy):
        return dict(group=group, name=name, photo=view, x=round(xy[0], 8), y=round(xy[1], 8))

    # Census points used an image twice as wide, corner origin.
    for line in ref.read_text(encoding='utf8').splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        name, _, _, v12, v07, v15, v14, _, v10, _ = line.split('|')[0].split()
        if name in spec['front_controls']:
            for view, pair in zip(['J012', 'J007', 'J015', 'J014', 'J010'], [v12, v07, v15, v14, v10]):
                x, y = map(float, pair.split(','))
                yield point('front', name, view, [x / 2, y / 2])
    # These numbers already used 1024-wide full photos, without crop offsets.
    hand = read(links)
    for name in hand['controls'] + [hand['holdout']]:
        for view, xy in hand['readings'][name].items():
            if view in spec['front'] + spec['rear']:
                yield point('link', name, view, xy)
    # Use both outline sets. S1–S3 were injected checks, never physical sites.
    for tag, sites in read(traces)['readers'].items():
        for name, views in sorted(sites.items()):
            if name in ('S1', 'S2', 'S3'):
                continue
            for view, site in sorted(views.items()):
                for method in ('area', 'box'):
                    xy = polygon_location(site['outline'], method)
                    yield point(tag[-1] + '-' + method, name, view, [(v + 0.5) / 4.5 for v in xy])
    # One identifiable tip in T01, two corners and one round detail in T02.
    frames = read(windows)['frames']
    with details.open(encoding='utf8') as f:
        for row in csv.DictReader(f):
            view, name = row['photo'], row['point']
            if name not in ['U', 'G', 'D', 'T'] or view not in spec['front']:
                continue
            a, b = frames[view]['crop_xywh'][:2]
            xy = [(float(row['x']) + a + 0.5) / 4.5, (float(row['y']) + b + 0.5) / 4.5]
            yield point('detail', name, view, xy)


def as_text(rows):
    stream = StringIO(newline='')
    writer = csv.DictWriter(stream, ['group', 'name', 'photo', 'x', 'y'], lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def audit(spec):
    expected = as_text(baseline(spec))
    if (HERE / 'points.csv').read_text(encoding='utf8') != expected:
        raise ValueError('The supplied rear-view measurements differ from the earlier image readings')
    print('Traced', len(expected.splitlines()) - 1, 'image positions to the supplied 2D readings.')


def photographs(spec, originals=None):
    records = photos.select(photos.catalogue(), spec['front'] + spec['rear'])
    if originals:
        pairs = ((r, photos.reduced(r, raw)) for r, raw in photos.originals(originals, records))
    else:
        pairs = ((r, (HERE / 'photos' / (r['id'] + '.jpg')).read_bytes()) for r in records.values())
    for r, data in pairs:
        if sha256(data).hexdigest() != r['analysis_sha256']:
            raise ValueError('Wrong working photo ' + r['id'])
        with Image.open(BytesIO(data)) as img:
            if list(img.size) != spec['size']:
                raise ValueError('Wrong photo dimensions')
        yield r['id'], data


def inputs(folder):
    spec = read(folder / 'design.json')
    data = {}
    with (folder / 'points.csv').open(encoding='utf8') as f:
        for r in csv.DictReader(f):
            v = r['photo']
            q = [float(r['x']), float(r['y'])]
            row = data.setdefault(r['group'], {}).setdefault(r['name'], {})
            if (
                v in row
                or v not in spec['front'] + spec['rear']
                or not all(0 <= x <= w for x, w in zip(q, spec['size']))
            ):
                raise ValueError('Duplicate or invalid reading ' + str(r))
            row[v] = q
    if (
        len(data['A-area']) != 17
        or len(data['detail']) != 4
        or set(data['front']) != set(spec['front_controls'])
    ):
        raise ValueError('Missing front or target measurements')
    for name, group in data.items():
        if name in ('front', 'link', 'detail'):
            continue
        if set(group) != set(data['A-area']):
            raise ValueError('The site labels differ by reader')
    for name in spec['rear_controls'] + [spec['holdout']]:
        points = data['link'][name]
        if not set(spec['rear']) <= points.keys() or len(points.keys() & set(spec['front'])) < 2:
            raise ValueError('Too few views of ' + name)
    return spec, data
