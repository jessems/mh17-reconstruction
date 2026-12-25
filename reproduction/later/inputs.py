"""Native crops and hand readings for the later-view test."""

import csv
from datetime import datetime
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path

import numpy as np
from PIL import Image, JpegImagePlugin

import photos

HERE = Path(__file__).resolve().parent


def clock(stamp):
    return datetime.strptime(stamp, '%Y:%m:%d %H:%M:%S')


def load(folder):
    spec = json.loads((folder / 'design.json').read_text(encoding='utf8'))
    frames = spec['frames']
    late = spec['late']
    expected = {
        (v, 'mark', label) for v in frames if v != spec['companion'] for label in spec['labels']
    }
    expected.update(
        (v, 'sill', label) for v in spec['screw_photos'] + [late] for label in spec['screws']
    )
    expected.update((late, 'control', label) for label in spec['control_names'])
    marks = {v: {} for v in frames}
    with (folder / 'readings.csv').open(encoding='utf8') as stream:
        for row in csv.DictReader(stream):
            v, role, n = row['photo'], row['role'], row['label']
            if (v, role, n) not in expected or n in marks[v]:
                raise ValueError('Unexpected or repeated position ' + str(row))
            expected.remove((v, role, n))
            x, y = map(float, (row['x'], row['y']))
            left, t, r, b = frames[v]['ltrb']
            if not (0 <= x < r - left and 0 <= y < b - t):
                raise ValueError('Position outside crop ' + str(row))
            marks[v][n] = np.array([x, y])
    if expected:
        raise ValueError('Missing readings ' + str(sorted(expected)[0]))
    return spec, marks


def camera_info(im, frame):
    ex = im.getexif()
    sub = ex.get_ifd(34665)
    found = dict(
        clock=sub[36867],
        model=ex[272],
        equivalent_mm=sub[41989],
        lens_mm=float(sub[37386]),
        shutter_s=float(sub[33434]),
        f_number=float(sub[33437]),
        sampling=JpegImagePlugin.get_sampling(im),
    )
    if im.size != (4608, 2592) or ex.get(274, 1) != 1 or any(frame[k] != v for k, v in found.items()):
        raise ValueError('Original size, orientation or EXIF metadata differ.')


def images(spec, originals):
    """Traverse one crop at a time. No need for a full album in memory."""
    frames = spec['frames']
    catalog = photos.select(photos.catalogue(), frames)
    full = photos.originals(originals, catalog) if originals else ((r, None) for r in catalog.values())
    for r, raw in full:
        v = r['id']
        frame = frames[v]
        left, t, right, b = frame['ltrb']
        if frame['clock'] != r['exif_local_time']:
            raise ValueError('Clock differs from register for ' + v)
        if raw is not None:
            with Image.open(BytesIO(raw)) as src:
                camera_info(src, frame)
                tile = src.crop(frame['ltrb'])
        else:
            with Image.open(HERE / 'photos' / (v + '.png')) as src:
                tile = src.copy()
        if (
            tile.mode != 'RGB'
            or tile.size != (right - left, b - t)
            or sha256(tile.tobytes()).hexdigest() != frame['rgb_sha256']
        ):
            raise ValueError('Crop differs for ' + v)
        yield v, np.asarray(tile)
        del raw, tile


def manifest(spec):
    frames = spec['frames']
    catalog = photos.catalogue()
    start = clock(frames['J012']['clock'])
    for v, f in sorted(frames.items(), key=lambda pair: pair[1]['clock']):
        left, top, right, bottom = f['ltrb']
        yield dict(
            photo=v,
            seconds_after_J012=int((clock(f['clock']) - start).total_seconds()),
            left=left,
            top=top,
            right=right,
            bottom=bottom,
            **{k: a for k, a in f.items() if k != 'ltrb'},
            public_page=catalog[v]['url'],
            original_sha256=catalog[v]['original_sha256'],
        )
