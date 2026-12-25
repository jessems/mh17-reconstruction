"""Measure green and dark patches independently of the fitted positions.

Integer coordinates are pixel centres in the supplied native crops. All
calculations use the decoded, unenhanced RGB values unless stated explicitly.
"""

from hashlib import sha256
from PIL import Image
import cv2 as cv
import numpy as np
from scipy.ndimage import gaussian_filter

from layers.io_utils import table
from . import inputs, geometry

cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)


def excess(tile):
    return tile[..., 1] - np.maximum(tile[..., 0], tile[..., 2])


def biggest(mask):
    if not mask.any():
        return 0
    return int(cv.connectedComponentsWithStats(mask.astype(np.uint8), connectivity=8)[2][1:, -1].max())


def discs(spec, view, a, marks):
    labels = spec['labels']
    span = np.linalg.norm(marks[labels[0]] - marks[labels[-1]])
    if span < 5:
        raise ValueError('Reading centres coincide or are too near')
    for n in labels:
        h, v = marks[n]
        width = int(0.32 * span) + 3
        left, top = int(h) - width, int(v) - width
        if left < 0 or top < 0 or h + width >= a.shape[1] or v + width >= a.shape[0]:
            raise ValueError('Reading too close to crop edge at ' + view + ' ' + n)
        patch = a[top : top + 2 * width + 1, left : left + 2 * width + 1].astype(float)
        y, x = np.indices(patch.shape[:2])
        d = np.hypot(x + left - h, y + top - v) / span
        ring = (d > 0.24) & (d <= 0.30)
        u = excess(patch)
        mean = patch.mean(axis=2)
        median = np.median(patch[ring], axis=0)
        if median.min() <= 0:
            raise ValueError('Cannot adjust a zero local colour channel')
        balanced = excess(patch * median[1] / median)
        for radius in spec['radii']:
            disk = d <= radius
            for t in spec['thresholds']:
                green = u >= t
                both = disk & green
                yield dict(
                    photo=view,
                    label=n,
                    radius_fraction=radius,
                    cutoff=t,
                    x=h,
                    y=v,
                    radius_px=span * radius,
                    total=disk.sum(),
                    minimum_mean=mean[disk].min(),
                    median_mean=np.median(mean[disk]),
                    maximum_excess=int(u[disk].max()),
                    green_px=both.sum(),
                    largest=biggest(both),
                    below_100=(both & (mean < 100)).sum(),
                    below_140=(both & (mean < 140)).sum(),
                    largest_below_140=biggest(both & (mean < 140)),
                    ring_px=ring.sum(),
                    ring_green=(green & ring).sum(),
                    median_red=median[0],
                    median_green=median[1],
                    median_blue=median[2],
                    balanced_green=((balanced >= t) & disk).sum(),
                )


def detail(spec, v, img, marks, out):
    # Only cut the native array. Never interpolate the samples or change colour.
    if v == spec['companion']:
        box = (0, 370, 300, 580)
    else:
        sites = np.array([marks[n] for n in spec['labels']])
        a = sites.min(axis=0)
        b = sites.max(axis=0)
        span = np.linalg.norm(sites[0] - sites[2])
        height_needed = max(b[1] - a[1] + 0.84 * span, 2 * (b[1] - a[1]))
        half = int(np.ceil(max(span, height_needed / 1.12)))
        width = min(half * 2, img.shape[1])
        height = min(int(np.ceil(width * 0.56)), img.shape[0])
        left, top = np.clip(
            np.round((a + b - [width, height]) / 2).astype(int),
            0,
            [img.shape[1] - width, img.shape[0] - height],
        )
        box = left, top, left + width, top + height
    left, top, right, bottom = box
    tile = img[top:bottom, left:right]
    Image.fromarray(tile).save(out / (v + '.png'))
    return dict(
        photo=v,
        left=left,
        top=top,
        right=right,
        bottom=bottom,
        rgb_sha256=sha256(tile.tobytes()).hexdigest(),
    )


def scan_box(spec, img, out):
    left, t, r, b = spec['search_ltrb']
    main = spec['main_rule']
    overview, patches, pixels, runs = [], [], [], []
    for sigma in spec['smoothing']:
        # Support out to four sigmas, including the real pixels around the box.
        pad = 4 * sigma
        if not (0 <= left - pad < r + pad <= img.shape[1] and 0 <= t - pad < b + pad <= img.shape[0]):
            raise ValueError('Box lacks enough pixels for blur')
        tile = img[t - pad : b + pad, left - pad : r + pad].astype(float)
        if sigma:
            tile = gaussian_filter(tile, (sigma, sigma, 0), truncate=4.0)[pad:-pad, pad:-pad]
        # A display copy for the viewer only. Test the floating point samples.
        Image.fromarray(np.rint(tile).astype(np.uint8)).save(out / ('box-' + str(sigma) + '.png'))
        g = excess(tile)
        m = tile.mean(axis=2)
        for kind, levels in [('green', spec['thresholds']), ('dark', spec['dark_levels'])]:
            for level in levels:
                mask = g >= level if kind == 'green' else m < level
                _, label, boxes, cens = cv.connectedComponentsWithStats(
                    mask.astype(np.uint8), connectivity=8
                )
                keep = [j for j in range(1, len(boxes)) if boxes[j, 4] >= main['area']]
                keep.sort(key=lambda j: (cens[j][0], cens[j][1]))
                keys = dict(sigma_px=sigma, channel=kind, cutoff=level)
                overview.append(
                    dict(
                        **keys,
                        selected=mask.sum(),
                        all_groups=len(boxes) - 1,
                        kept=len(keep),
                        kept_px=sum(int(boxes[j, 4]) for j in keep),
                    )
                )
                for i, j in enumerate(keep, 1):
                    sel = label == j
                    x, y, w, h, count = boxes[j]
                    patches.append(
                        dict(
                            **keys,
                            order=i,
                            pixels=count,
                            left=left + x,
                            top=t + y,
                            right=left + x + w,
                            bottom=t + y + h,
                            x=left + cens[j, 0],
                            y=t + cens[j, 1],
                            max_excess=g[sel].max(),
                            min_mean=m[sel].min(),
                        )
                    )
                    for yy in np.where(sel.any(axis=1))[0]:
                        edges = np.diff(sel[yy].astype(int), prepend=0, append=0)
                        for start, end in zip(
                            np.where(edges == 1)[0], np.where(edges == -1)[0], strict=True
                        ):
                            runs.append(
                                dict(**keys, order=i, y=t + yy, first=left + start, last=left + end - 1)
                            )
                    if sigma == 0 and level == main[kind]:
                        for yy, xx in zip(*np.where(sel)):
                            red, green, blue = tile[yy, xx].astype(int)
                            pixels.append(
                                dict(
                                    channel=kind,
                                    order=i,
                                    x=xx + left,
                                    y=yy + t,
                                    red=red,
                                    green=green,
                                    blue=blue,
                                )
                            )
    return overview, patches, pixels, runs


def coincidences(spec, patches, predictions):
    # Retain ALL distances, including the cross-assignments.
    rows = []
    for p in patches:
        if p['sigma_px'] or p['cutoff'] != spec['main_rule'][p['channel']]:
            continue
        for q in predictions:
            a = np.array([p['x'], p['y']])

            def d(key):
                return np.linalg.norm(a - [q[key + 'x'], q[key + 'y']])

            rows.append(
                dict(
                    channel=p['channel'],
                    order=p['order'],
                    label=q['label'],
                    x=p['x'],
                    y=p['y'],
                    pixels=p['pixels'],
                    to_reading_px=d('read_'),
                    to_prediction_px=d(''),
                    to_shifted_prediction_px=d('corrected_'),
                )
            )
    return rows


def measure(folder, out, originals, check):
    spec, marks = inputs.load(folder)
    out.mkdir(parents=True, exist_ok=True)
    frames = list(inputs.manifest(spec))
    table(out / 'sources.csv', frames)
    samples, details = {}, {}
    for view, image in inputs.images(spec, originals):
        details[view] = detail(spec, view, image, marks[view], out)
        if view == spec['companion']:
            continue
        samples[view] = list(discs(spec, view, image, marks[view]))
        if view == 'J015':
            early = image
        if view == spec['late']:
            late = image
    table(out / 'discs.csv', [line for r in frames for line in samples.get(r['photo'], [])])
    table(out / 'windows.csv', [details[r['photo']] for r in frames])
    totals, patches, pixels, runs = scan_box(spec, late, out)
    table(out / 'runs.csv', runs)
    table(out / 'counts.csv', totals)
    table(out / 'patches.csv', patches)
    table(out / 'pixels.csv', pixels)
    from . import visibility

    projections, rear, models = geometry.geometry(spec, marks, late, out, check)
    visibility.measure(spec, early, runs, rear, models, out)
    table(out / 'distances.csv', coincidences(spec, patches, projections))
    print(
        len(samples),
        'views measured on the native pixel grid. Companion frame retained for inspection.',
    )
