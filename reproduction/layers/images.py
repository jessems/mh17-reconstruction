"""Verify all six crops and extract two corners directly from the pixels."""

import csv
from hashlib import sha256
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter1d

HERE = Path(__file__).resolve().parent


def observations(folder):
    design = json.loads((folder / 'design.json').read_text(encoding='utf8'))
    frames = design['frames']
    points = {key: {} for key in frames}
    roles = {}
    with (folder / 'points.csv').open(encoding='utf8') as stream:
        for row in csv.DictReader(stream):
            v, name = row['photo'], row['point']
            x, y = float(row['x']), float(row['y'])
            w, h = frames[v]['crop_xywh'][2:]
            if name in points[v] or not (0 <= x < w and 0 <= y < h):
                raise ValueError(f'Invalid or duplicate point {v}/{name}')
            points[v][name] = [x, y]
            if roles.setdefault(name, row['role']) != row['role']:
                raise ValueError(f'Conflicting roles for {name}')
    for v in design['training_photos']:
        if set(points[v]) != set(roles):
            raise ValueError(f'Incomplete point list for {v}')
    if [s for s in roles if roles[s] == 'test'] != ['U', 'G', 'D']:
        raise ValueError('Expected U, G and D in that order')
    return design, points, roles


def cut(image, frame):
    if list(image.size) != frame['full_size']:
        raise ValueError('Wrong source dimensions')
    x, y, w, h = frame['crop_xywh']
    return image.crop((x, y, x + w, y + h)).convert('RGB')


def checked(clip, frame, name):
    expected = frame['crop_xywh'][2:]
    if list(clip.size) != expected or sha256(clip.tobytes()).hexdigest() != frame['rgb_sha256']:
        raise ValueError(f'Unexpected {name} pixels. Check source, crop and JPEG decoder.')
    return clip


def press_image(path, frame):
    """The CLI has already required a specific file. Check the matching crop too."""
    digest = sha256(path.read_bytes()).hexdigest()
    if digest == frame.get('web_copy', {}).get('sha256'):
        frame = {**frame, **frame['web_copy']}
    if digest != frame['sha256']:
        raise ValueError('Wrong press image')
    with Image.open(path) as raw:
        return checked(cut(raw, frame), frame, 'C')


def images(design, public_c, originals=None):
    frames = design['frames']
    result = {}
    if originals:
        import photos

        sources = photos.select(photos.catalogue(), design['training_photos'])
        for record, data in photos.originals(originals, sources):
            key = record['id']
            frame = frames[key]
            if record['original_sha256'] != frame['sha256'] or record['url'] != frame['source']:
                raise ValueError(f'Inconsistent original for {key}')
            with Image.open(io.BytesIO(data)) as raw:
                exif = raw.getexif().get_ifd(34665)
                if exif[41989] != frame['equivalent_mm'] or float(exif[37386]) != frame['focal_mm']:
                    raise ValueError(f'Changed focal record for {key}')
                result[key] = checked(cut(raw, frame), frame, key)
            print('Verified original, metadata and cropped RGB pixels for', key)
    else:
        for key in design['training_photos']:
            with Image.open(HERE / 'crops' / (key + '.png')) as img:
                result[key] = checked(img.convert('RGB'), frames[key], key)
    key = design['separate_photo']
    result[key] = press_image(public_c, frames[key])
    return result


def corners(photo, box, cutoff):
    """Measure column-wise dark extents across the opening.

    Start at the same row in each column. For a dark sample, follow that
    continuous run up and down. Pick the lowest point of each boundary
    after smoothing along the columns. Report the original half-pixel edge.
    """
    x0, y0, x1, y1, row = box
    g = np.asarray(photo.convert('L'))[y0:y1, x0:x1]
    mask = g < cutoff
    valid = mask[row - y0]
    xs = np.arange(x0, x1)
    if not valid.any():
        return None, 0
    hits = np.flatnonzero(valid)
    ys = []
    for i in hits:
        a = b = row - y0
        while a > 0 and mask[a - 1, i]:
            a -= 1
        while b + 1 < len(g) and mask[b + 1, i]:
            b += 1
        ys.append([y0 + a - 0.5, y0 + b + 0.5])
    contours = np.array(ys)
    result = []
    for column in contours.T:
        y = np.interp(xs, xs[hits], column)
        smooth = gaussian_filter1d(y, max(0.65, 0.017 * len(xs)))
        # Ignore missing columns when selecting the maximum.
        index = hits[np.argmax(smooth[hits])]
        result.append([int(xs[index]), float(y[index])])
    return np.array(result), len(hits)
