"""Input coordinates and pixel boundary extraction. All values in native crop pixels."""

import csv
import io
import json
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

from layers.images import cut, checked, press_image
import photos

HERE = Path(__file__).resolve().parent


def inputs(folder):
    spec = json.loads((folder / 'design.json').read_text(encoding='utf8'))
    marks = {k: {} for k in spec['frames']}
    with (folder / 'marks.csv').open(encoding='utf8') as f:
        for row in csv.DictReader(f):
            view, key = row['view'], row['id']
            point = [float(row['x']), float(row['y'])]
            if key in marks[view] or not all(
                0 <= x < w for x, w in zip(point, spec['frames'][view]['crop_xywh'][2:])
            ):
                raise ValueError('Invalid or duplicate measurement at ' + view + ' ' + key)
            marks[view][key] = point
    keys = list(marks[spec['main'][0]])
    if len(keys) != 13 or any(set(marks[v]) != set(keys) for v in spec['main']):
        raise ValueError('The same thirteen controls must occur in the three fitting views')
    if any(set(marks[v]) - set(keys) or len(marks[v]) < 6 for v in spec['extra']):
        raise ValueError('Check the extra camera controls')
    return spec, marks


def images(spec, public, originals=None):
    frames = spec['frames']
    keys = [k for k in frames if k != 'C']
    src = photos.select(photos.catalogue(), keys)
    result = {}
    if originals:
        for record, raw in photos.originals(originals, src):
            key = record['id']
            f = frames[key]
            if record['original_sha256'] != f['sha256'] or record['url'] != f['source']:
                raise ValueError('Public photograph mismatch at ' + key)
            with Image.open(io.BytesIO(raw)) as im:
                meta = im.getexif().get_ifd(34665)
                if meta[41989] != f['equivalent_mm'] or float(meta[37386]) != f['focal_mm']:
                    raise ValueError('Unexpected focal metadata at ' + key)
                result[key] = checked(cut(im, f), f, key)
            print('Verified camera file, metadata and native crop for', key)
    else:
        for key in keys:
            f = frames[key]
            with Image.open(HERE.parent.parent / f['copy']) as im:
                result[key] = checked(im.convert('RGB'), f, key)
    if public:
        result['C'] = press_image(public, frames['C'])
    return result


def boundary(image, frame, level, sigma):
    """Use darkness alone to find a patch. No 3D prediction enters this step."""
    left, t, r, b = frame['search_ltrb']
    field = nd.gaussian_filter(np.asarray(image.crop((left, t, r, b)).convert('L'), float), sigma)
    labels, count = nd.label(field < level, np.ones((3, 3)))
    if not count:
        raise ValueError('No dark region at ' + str(level))
    selected = labels == (1 + np.argmax(np.bincount(labels.ravel())[1:]))
    if 'upper_columns' in frame:
        lo, hi = frame['upper_columns']
        x = np.flatnonzero(selected.any(0))
        x = x[(x + left >= lo) & (x + left <= hi)]
        y = selected[:, x].argmax(0)
        if not len(x) or np.any(y == 0) or np.any(np.diff(x) != 1):
            raise ValueError('The upper edge runs outside its search window')
        a, b = field[y - 1, x], field[y, x]
        line = np.column_stack([x + left, y + t - 1 + (a - level) / (a - b)])
        low, high = frame['sample_columns']
        if low < line[0, 0] or high > line[-1, 0]:
            raise ValueError('The chosen sampling columns no longer contain an edge')
        return line
    # A steep side view need not have an upper contour expressible as y(x).
    # Keep all crossings, including competing edges. No artificial closing
    # segment along the boundary of the search box.
    contour = []
    for axis in (0, 1):
        y, x = np.nonzero(np.diff(selected, axis=axis))
        samples = np.column_stack([x, y]).astype(float)
        start = field[y, x]
        stop = field[y + (axis == 0), x + (axis == 1)]
        samples[:, 1 - axis] += (level - start) / (stop - start)
        contour.append(samples)
    return np.concatenate(contour) + [left, t]


def sample(edge, frame):
    x = np.linspace(*frame['sample_columns'], 9)
    return np.column_stack([x, np.interp(x, edge[:, 0], edge[:, 1])])


def distance(pts, curve):
    """Euclidean distance from each point to a piecewise linear curve."""
    a = curve[:-1]
    d = np.diff(curve, axis=0)
    x = pts[..., 0, None] - a[:, 0]
    y = pts[..., 1, None] - a[:, 1]
    along = np.clip((x * d[:, 0] + y * d[:, 1]) / (d[:, 0] ** 2 + d[:, 1] ** 2), 0, 1)
    return np.sqrt(((x - along * d[:, 0]) ** 2 + (y - along * d[:, 1]) ** 2).min(-1))


def contrast(gray, line, distance=2):
    """Signed contrast across a prediction, without searching either side."""
    tangent = np.gradient(line, axis=0)
    normal = tangent[:, ::-1] * [1, -1]
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)

    # Lines run from left to right. The expected bright side is above.
    def read(shift):
        return nd.map_coordinates(gray, (line + shift * normal).T[::-1], order=1, mode='nearest')

    return float(np.median(read(distance) - read(-distance)))
