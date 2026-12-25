"""Two-face check on the long-axis proxy, directly from NASA/TM-2015-218484.

Read Table 1 and all 68 paired photos. No MH17 image, camera, annotation or
previously traced outline is required for this calculation.
"""

import base64
import csv
import io
import json
import re

import numpy as np
from PIL import Image
import pymupdf
from scipy import ndimage

CUTS = (45, 60, 75, 90, 105, 120)


def save(path, rows):
    with path.open('w', encoding='utf8', newline='') as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def read_table(page):
    """The table runs sideways on PDF p. 8. Group words across each test."""
    words = page.get_text('words')
    tab = {}
    for r in words:
        key = r[4]
        if not re.fullmatch('DB[0-9]{3}', key):
            continue
        cells = sorted((w for w in words if abs(w[0] - r[0]) < 3 and w[3] < 725), key=lambda w: -w[3])
        a = [item[4].replace('‐', '-') for item in cells]
        if a[1] != key or key in tab:
            raise ValueError('Unexpected Table 1 row ' + key)
        # A numeric value for the speed after impact is a stricter filter
        # than the last column alone. Four measurements are missing at DB214.
        if 'lodged' in a:
            outcome = 'lodged'
        elif a[8] == 'N/A' and 'No' in a:
            outcome = 'no passage'
        elif a[8] == 'Not' and 'Penetration' in a:
            outcome = 'passage without speed'
        elif 'Exited' in a:
            outcome = 'exit described'
        elif float(a[8]) > 0 and any(tag.startswith('Penetration') for tag in a):
            outcome = 'numeric exit'
        else:
            raise ValueError('Unrecognized outcome ' + key)
        tab[key] = dict(
            tilt=float(a[6]),
            roll=None if a[9] in ('Not', 'Measured') else float(a[9]),
            outcome=outcome,
            angled=float(a[6]) > 1,
        )
    if set(tab) != {f'DB{i}' for i in range(196, 230)}:
        raise ValueError('Unexpected Table 1 layout')
    return tab


def photos(doc):
    """Find each pair by stored pixel size and use the page's own test ID."""
    pairs = {}
    for i in range(14, len(doc)):
        p = doc[i]
        images = [r[0] for r in p.get_images() if r[2] in (913, 914) and r[3] == 1190]
        if not images:
            continue
        matches = re.findall(r'DB\d{3}', p.get_text())
        if len(images) != 2 or not matches or matches[0] in pairs:
            raise ValueError(f'Check image pair on PDF page {i + 1}')
        # Page is turned. Larger PDF y appears on the left after rotation.
        ids = sorted(images, key=lambda x: -p.get_image_rects(x)[0].y0)
        pairs[matches[0]] = dict(page=i + 1, left=ids[0], right=ids[1])
    return pairs


def extract(doc, xref):
    pix = pymupdf.Pixmap(doc, xref)
    if pix.n != 3:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    return Image.frombytes('RGB', (pix.width, pix.height), pix.samples)


def axis(matrix):
    """Major axis in clockwise image coordinates. Reversing it changes nothing."""
    w, basis = np.linalg.eigh(matrix)
    x, y = basis[:, -1]
    bearing = np.degrees(np.arctan2(y, x)) % 180
    return float(bearing), float(np.sqrt(w[1] / w[0]))


def clean(tilt, roll):
    """Ideal zero-pitch, zero-yaw rectangle meeting a plane. A shape check only."""
    if roll is None:
        return None
    c, s = np.cos(np.radians(roll)), np.sin(np.radians(roll))
    rot = np.array([[c, -s], [s, c]])
    cast = np.diag([1, 1 / np.cos(np.radians(tilt))]) @ rot
    cov = cast @ np.diag([20.83**2, 31.75**2]) @ cast.T / 12
    angle, _ = axis(cov)
    return round(abs(90 - angle), 6)


def dark_patch(gray, cutoff, display=None):
    labels, _ = ndimage.label(gray < cutoff, np.ones((3, 3)))
    sizes = np.bincount(labels.ravel())[1:]
    if not len(sizes):
        raise ValueError('Empty threshold mask')
    j = sizes.argmax()
    y, x = np.nonzero(labels == j + 1)
    points = np.column_stack((x, y))
    mid = points.mean(0)
    dev = points - mid
    angle, ratio = axis(dev.T @ dev / len(x))
    box = [int(x.min()), int(y.min()), int(x.max()), int(y.max())]
    if display is not None:
        # A lossless crop of the exact pixels selected in the full-resolution
        # photograph. Keep alpha binary. The viewer supplies opacity.
        left, top, right, bottom = box
        mask = Image.fromarray((labels[top : bottom + 1, left : right + 1] == j + 1).astype("uint8"))
        mask.putpalette([0, 0, 0, 57, 247, 241])
        buf = io.BytesIO()
        mask.save(buf, format="PNG", bits=1, transparency=0)
        display.append(base64.b64encode(buf.getvalue()).decode('ascii'))
    touches = box[0] == 0 or box[1] == 0 or box[2] == gray.shape[1] - 1 or box[3] == gray.shape[0] - 1
    return dict(
        n=int(len(x)),
        x=round(mid[0], 5),
        y=round(mid[1], 5),
        left=box[0],
        top=box[1],
        right=box[2],
        bottom=box[3],
        touches=touches,
        bearing=round(angle, 6),
        from_vertical=round(abs(angle - 90), 6),
        elongation=round(ratio, 6),
    )


def study(pdf, out):
    out.mkdir(exist_ok=True, parents=True)
    (out / 'pairs').mkdir(exist_ok=True)
    records, observed, summary, masks = [], [], [], []
    with pymupdf.open(pdf) as doc:
        tab = read_table(doc[7])
        ids = photos(doc)
        if set(ids) != set(tab):
            raise ValueError('Some tests missing photographs')
        for k in sorted(tab):
            spec = tab[k]
            ideal = clean(spec['tilt'], spec['roll']) if spec['angled'] else None
            records.append(dict(test=k, **ids[k], **spec, ideal=ideal))
            info = {}
            pair = Image.new('RGB', (768, 500))
            for i, side in enumerate(('left', 'right')):
                photo = extract(doc, ids[k][side])
                # The measurements use the original PDF image object. Only
                # the separate display thumbnails are downsampled.
                pair.paste(photo.resize((384, 500), Image.Resampling.LANCZOS), (384 * i, 0))
                gray = np.asarray(photo.convert('L'))
                for cut in CUTS:
                    row = dark_patch(gray, cut, masks)
                    info[side, cut] = row
                    observed.append(
                        dict(
                            test=k, side=side, cutoff=cut, width=photo.width, height=photo.height, **row
                        )
                    )
            pair.save(out / 'pairs' / (k + '.jpg'), 'JPEG', quality=85)
            for cut in CUTS:
                a, b = info['left', cut], info['right', cut]
                outside = a['touches'] or b['touches']
                summary.append(
                    dict(
                        test=k,
                        cutoff=cut,
                        angled=spec['angled'],
                        outcome=spec['outcome'],
                        left_n=a['n'],
                        right_n=b['n'],
                        smaller=min(a['n'], b['n']),
                        left_deg=a['from_vertical'],
                        right_deg=b['from_vertical'],
                        both_over_50=min(a['from_vertical'], b['from_vertical']) > 50,
                        both_under_22=max(a['from_vertical'], b['from_vertical']) < 22,
                        touches=outside,
                    )
                )
    (out / 'masks.json').write_text(json.dumps(masks, separators=(',', ':')) + '\n', encoding='utf8')
    save(out / 'tests.csv', records)
    save(out / 'components.csv', observed)
    save(out / 'paired.csv', summary)
    for group, ok in [
        ('reported passage', lambda r: r['outcome'] not in ('lodged', 'no passage')),
        ('numeric exit speed', lambda r: r['outcome'] == 'numeric exit'),
    ]:
        selected = [r for r in summary if ok(r) and r['angled'] and r['cutoff'] == 75]
        large = [r['test'] for r in selected if r['both_over_50']]
        print(group, 'angled panels', len(selected), 'both faces over 50 degrees', ', '.join(large))
