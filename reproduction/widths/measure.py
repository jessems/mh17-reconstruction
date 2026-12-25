"""Audit the units, scales and selection behind the width comparison.

Three separate paths. Printed centimetre marks on NASA photographs determine
a scale. AGARD scans return ratios to another hole. For the aircraft, manual
outlines and saved camera/plane estimates give widths at several trial scales.
"""

import csv
from itertools import combinations
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
import pymupdf
from scipy import ndimage
from scipy.spatial import ConvexHull

from .inputs import PANEL_INPUTS

HERE = Path(__file__).resolve().parent
VIEWS = ('J007', 'J012', 'J015')
SITE_IDS = (
    'U03',
    'U07',
    'P07',
    'P10',
    'Below P10',
    'P11',
    'H1',
    'H2',
    'T01',
    'T02',
    'V1',
    'V2',
    'R1',
    'R2',
    'E01',
    'E05',
    'E06',
)
BLOCK_MM = 20.83  # width given on PDF page 6 of NASA/TM-2015-218484


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def rows(path):
    with path.open(encoding='utf8') as file:
        return list(csv.DictReader(file))


def save(path, table):
    with path.open('w', newline='', encoding='utf8') as file:
        writer = csv.DictWriter(file, list(table[0]), lineterminator='\n')
        writer.writeheader()
        for row in table:
            writer.writerow(
                {
                    k: round(float(v), 7) if isinstance(v, (float, np.floating)) else v
                    for k, v in row.items()
                }
            )


def width(points):
    """Minimum distance between parallel support lines around a 2D point set."""
    hull = points[ConvexHull(points).vertices]
    edges = np.roll(hull, -1, axis=0) - hull
    normals = np.c_[edges[:, 1], -edges[:, 0]] / np.linalg.norm(edges, axis=1)[:, None]
    spans = np.ptp(hull @ normals.T, axis=0)
    return float(np.min(spans))


def ruler(photo, cutoff):
    gray = np.asarray(photo.convert('L'))[740:]
    labels, _ = ndimage.label(gray < cutoff, np.ones((3, 3)))
    centres = []
    for n, (r, c) in enumerate(ndimage.find_objects(labels), 1):
        h, w = r.stop - r.start, c.stop - c.start
        if 28 < h < 75 and 2 <= w < 16 and h > 3 * w:
            y, x = np.where(labels[r, c] == n)
            centres.append((c.start + x.mean(), 740 + r.start + y.mean()))
    # The card has six long marks labelled 0 through 5 cm. Search all
    # sextets to allow for stray dark components elsewhere on the sheet.
    choices = []
    line = np.c_[np.arange(6) * 10, np.ones(6)]
    for candidate in combinations(sorted(centres), 6):
        coef = np.linalg.lstsq(line, candidate, rcond=None)[0]
        error = np.max(np.linalg.norm(candidate - line @ coef, axis=1))
        if error < 5 and coef[0, 0] > 0:
            choices.append((float(np.linalg.norm(coef[0])), error, np.array(candidate)))
    if len(choices) != 1:
        raise ValueError(f'Expected one ruler row at {cutoff}, found {len(choices)}')
    return choices[0]


def blocks(pdf, out):
    key = read(HERE / 'tiles.json')
    readers = {f.stem: read(f) for f in sorted((HERE / 'readings').glob('*.json'))}
    measures, ticks = [], []
    samples = out / 'block-photos'
    samples.mkdir(exist_ok=True)
    with pymupdf.open(pdf) as doc:
        for r in rows(HERE / 'blocks.csv'):
            name, tile, obj = r['test'], r['tile'], int(r['object'])
            if key[tile]['test'] != name:
                raise ValueError('Tile identifier mismatch')
            page = doc[int(r['page']) - 1]
            if obj not in [im[0] for im in page.get_images()]:
                raise ValueError(f'Image missing for {name}')
            pix = pymupdf.Pixmap(doc, obj)
            if pix.n != 3:
                pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
            image = Image.frombytes('RGB', (pix.width, pix.height), pix.samples)
            scales = {}
            for cutoff in (105, 125, 145):
                scale, error, centres = ruler(image, cutoff)
                scales[cutoff] = scale
                for cm, (x, y) in enumerate(centres):
                    ticks.append(
                        dict(
                            test=name,
                            cutoff=cutoff,
                            cm=cm,
                            x=x,
                            y=y,
                            px_per_mm=scale,
                            max_residual_px=error,
                        )
                    )
                if cutoff == 125:
                    primary = centres
            draw = ImageDraw.Draw(image)
            for x, y in primary:
                draw.ellipse((x - 8, y - 8, x + 8, y + 8), outline='#ff7711', width=2)
            matrix = np.array(key[tile]['M'])
            for (reader, traces), colour in zip(readers.items(), ('#36e4ff', '#ffb036'), strict=True):
                # Undo the translation, rotation and enlargement of the anonymous tile.
                native = np.linalg.solve(
                    matrix[:, :2], (np.array(traces[tile]['outline']) - matrix[:, 2]).T
                ).T
                if (native < 0).any() or (native >= image.size).any():
                    raise ValueError('Trace outside its photograph')
                draw.polygon([tuple(p) for p in native], outline=colour, width=2)
                span = width(native)
                old = key[tile]['px_per_mm']
                measures.append(
                    dict(
                        test=name,
                        page=int(r['page']),
                        reader=reader,
                        width_px=span,
                        ticks_px_per_mm=scales[125],
                        card_px_per_mm=old,
                        width_mm=span / scales[125],
                        ratio=span / scales[125] / BLOCK_MM,
                        ratio105=span / scales[105] / BLOCK_MM,
                        ratio145=span / scales[145] / BLOCK_MM,
                        old_ratio=span / old / BLOCK_MM,
                    )
                )
            image.save(samples / (name + '.jpg'), quality=92)
    save(out / 'block-ticks.csv', ticks)
    save(out / 'block-widths.csv', measures)
    return measures


def printed_width(img, r, factor):
    x, y, w = [round(int(r[k]) * factor) for k in ('x', 'y', 'half_width')]
    labels, _ = ndimage.label(img[y - w : y + w, x - w : x + w] < 128, np.ones((3, 3)))
    largest = np.argmax(np.bincount(labels.ravel())[1:]) + 1
    coordinates = np.argwhere(labels == largest)
    if coordinates.min() < 1 or coordinates.max() >= 2 * w - 1:
        raise ValueError('Plate crop cuts the measured silhouette')
    return width(coordinates.astype(float))


def plates(pdf, out):
    # Read original one-bit scans as well as the historical 400 dpi display.
    # An enlargement interpolates pixels. It does not add physical resolution.
    results = []
    with pymupdf.open(pdf) as doc:
        for pg in (18, 19):
            page = doc[pg - 1]
            [(xref, _, w, h, bits, *other)] = page.get_images()
            if bits != 1 or abs(w / page.rect.width * 72 - 300) > 0.01:
                raise ValueError('Unexpected scan resolution')
            for native in (True, False):
                px = (
                    pymupdf.Pixmap(doc, xref)
                    if native
                    else page.get_pixmap(dpi=400, colorspace=pymupdf.csGRAY)
                )
                img = np.frombuffer(px.samples, np.uint8).reshape(px.height, px.stride)[:, : px.width]
                for r in rows(HERE / 'plates.csv'):
                    if int(r['page']) != pg:
                        continue
                    if native:
                        results.append(
                            dict(
                                id=r['id'], page=pg, part=r['part'], scan_px=printed_width(img, r, 0.75)
                            )
                        )
                    else:
                        entry = next(row for row in results if row['id'] == r['id'])
                        entry['render_px'] = printed_width(img, r, 1.0)
                del img, px
    ref = next(r for r in results if r['id'] == '18LR')
    for r in results:
        for source in ('scan', 'render'):
            r[source + '_over_reference_hole'] = r[source + '_px'] / ref[source + '_px']
    save(out / 'printed-holes.csv', results)
    return results


def original_trace(site, j, view, source):
    base, extra = source['cockpit-damage'], source['extra-rims']
    label = {'P10': 'top', 'Below P10': 'below', 'P11': 'narrow'}
    if site in label:
        return np.array(base['outlines'][view][label[site]]) + base['views'][view][:2]
    if site in extra:
        offset = source['repeat']['areas'][extra[site]['region']]['boxes'][view][:2]
        return np.array(extra[site][view]) + offset
    centre = np.rint(np.array(source['features'][site]['obs'][view]) * 2.25)
    offsets = np.array(source['census-rims'][site][j]) - [110, 90]
    return centre + offsets * (0.5 if site.startswith('E') else 1.0)


def transfer(outline, camera, centre, normal):
    """Intersect each sightline with the saved local plane. Units stay arbitrary."""
    matrix = np.array(camera['M'])
    rotation, t = matrix[:, :3], matrix[:, 3]
    xy = ((outline + 0.5) / 2.25 - [1024, 576]) / camera['focal']
    u = xy.copy()
    for _ in range(10):
        u = xy / (1 + camera['k'] * np.sum(u**2, axis=1, keepdims=True))
    directions = np.c_[u, np.ones(len(u))] @ rotation
    eye = -rotation.T @ t
    depth = np.dot(centre - eye, normal) / (directions @ normal)
    if not np.isfinite(depth).all() or min(depth) <= 0:
        raise ValueError('Invalid projection')
    world = eye - centre + depth[:, None] * directions
    # Choose an orthonormal frame from the plane alone. No fitted direction
    # or shape family is used. Width is invariant to rotation in this plane.
    u = np.eye(3)[np.argmin(abs(normal))]
    a = np.cross(normal, u)
    a /= np.linalg.norm(a)
    return np.column_stack((world @ a, world @ np.cross(normal, a)))


def panel(root, out):
    source = {
        Path(k).name: read(root / (k + '.json'))
        for k in PANEL_INPUTS
        if not k.endswith(('/model', '/panel-points'))
    }
    basis = np.array(read(root / 'evidence/trace/model.json')['basis'])
    normals = {row['id']: basis @ row['n'] for row in read(root / 'evidence/nine/model.json')['holes']}
    normals.update({k: np.array(row['runs'][1]['n']) for k, row in source['axes'].items()})
    trials = source['registration']
    scales = dict(
        front=np.linalg.norm(trials['front'][0][:3]),
        fitted=source['pose']['size'],
        screws=source['result']['scale'],
        screw_low=source['result']['low'],
        screw_high=source['result']['high'],
        larger=np.linalg.norm(trials['fixedScale'][0][:3]),
    )
    readers = source['readings']['readers']
    records, sites = [], []
    for site in SITE_IDS:
        centre = np.array(source['features'][site]['x'])
        normal = normals[site] / np.linalg.norm(normals[site])
        values = []
        for reader in ('earlier', 'readerA', 'readerB'):
            for j, view in enumerate(VIEWS):
                outline = (
                    original_trace(site, j, view, source)
                    if reader == 'earlier'
                    else np.asarray(readers[reader][site][view]['outline'])
                )
                flat = transfer(outline, source['cameras']['panel'][view], centre, normal)
                span = width(flat)
                values.append(span)
                records.append(
                    dict(
                        site=site,
                        reader=reader,
                        view=view,
                        units=span,
                        front_mm=1000 * span * scales['front'],
                        fitted_mm=1000 * span * scales['fitted'],
                    )
                )
        sizes = np.array(values) * 1000 * scales['fitted']
        sites.append(
            dict(
                site=site,
                min_mm=sizes.min(),
                median_mm=np.median(sizes),
                max_mm=sizes.max(),
                max_units=max(values),
            )
        )
    save(out / 'panel-traces.csv', records)
    save(out / 'panel-sites.csv', sites)
    # Reproduce the legacy comparison as a numerical sensitivity check only.
    # These are user-adjustable thresholds, never calibrated exclusion limits.
    counts = []
    for name, scale in scales.items():
        sizes = np.array([s['max_units'] for s in sites]) * 1000 * scale
        for cutoff in (10.0, 12.0, 14.0, 15.0, 16.0, 17.0, 18.0, 18.4, 19.0, 20.0):
            counts.append(
                dict(
                    scale=name,
                    metres_per_unit=scale,
                    cutoff_mm=cutoff,
                    below=int((sizes < cutoff).sum()),
                    total=len(sizes),
                    nearest_mm=min(abs(sizes - cutoff)),
                )
            )
    save(out / 'thresholds.csv', counts)
    return records, sites, scales, counts


def neighbours(points, centre, radius):
    """Repeat the three neighbourhoods of the prior plane study on saved tie points."""
    loc = points[np.linalg.norm(points - centre, axis=1) < radius]
    loc = loc[np.unique(np.rint(loc / 0.005), axis=0, return_index=True)[1]]
    for attempt in range(4):
        if len(loc) < 10:
            raise ValueError('Too few surrounding points')
        shifted = loc - np.mean(loc, axis=0)
        normal = np.linalg.svd(shifted, full_matrices=False)[2][-1]
        if attempt < 3:
            d = np.abs(shifted @ normal)
            loc = loc[d < max(0.003, 2.8 * np.median(d))]
    return normal


def challenges(root, out, original, scales):
    points = np.array(
        [
            p[1:4]
            for p in read(root / 'evidence/aircraft/panel-points.json')
            if p[7] >= 5 and p[8] <= 1.25
        ]
    )
    paths = {
        Path(k).name: read(root / (k + '.json'))
        for k in PANEL_INPUTS
        if not k.endswith(('/model', '/panel-points'))
    }
    readers = paths['readings']['readers']
    records = [dict(plane='prior', **obs) for obs in original]
    for radius in (0.085, 0.13, 0.18):
        for site in SITE_IDS:
            centre = np.array(paths['features'][site]['x'])
            normal = neighbours(points, centre, radius)
            for reader in ('earlier', 'readerA', 'readerB'):
                for j, view in enumerate(VIEWS):
                    outline = (
                        original_trace(site, j, view, paths)
                        if reader == 'earlier'
                        else np.asarray(readers[reader][site][view]['outline'])
                    )
                    w = width(transfer(outline, paths['cameras']['panel'][view], centre, normal))
                    records.append(
                        dict(
                            plane=str(radius),
                            site=site,
                            reader=reader,
                            view=view,
                            units=w,
                            front_mm=1000 * w * scales['front'],
                            fitted_mm=1000 * w * scales['fitted'],
                        )
                    )
    # Inspect how a descriptive cut behaves when changing the nuisance
    # choices. Keep each assumption and the identities that change.
    cases = []
    for plane in ('prior', '0.085', '0.13', '0.18'):
        for scale, z in scales.items():
            for omit in ('none', 'readerA', 'readerB', 'earlier', *VIEWS):
                hits = {site: [] for site in SITE_IDS}
                for r in records:
                    if r['plane'] == plane and omit not in (r['reader'], r['view']):
                        hits[r['site']].append(1000 * z * r['units'])
                below = [k for k, values in hits.items() if max(values) < 18.4]
                cases.append(
                    dict(
                        plane=plane,
                        scale=scale,
                        excluded=omit,
                        below_18_4=len(below),
                        sites=' '.join(k.replace(' ', '_') for k in below),
                    )
                )
    save(out / 'alternative-planes.csv', records)
    save(out / 'omissions.csv', cases)
    return cases


def study(root, out, docs):
    out.mkdir(exist_ok=True, parents=True)
    if docs:
        b = blocks(docs['NASA'], out)
        p = plates(docs['AGARD'], out)
        print('NASA, minimum outline width / block width, by reader')
        for reader in ('readerC', 'readerD'):
            worst = min((r for r in b if r['reader'] == reader), key=lambda r: r['ratio'])
            print(reader, worst['test'], round(worst['ratio'], 4))
        print('AGARD, upper-left / lower-right printed hole on PDF page 18')
        print(
            'Native scan',
            round(p[0]['scan_over_reference_hole'], 4),
            '400 dpi',
            round(p[0]['render_over_reference_hole'], 4),
            'PyMuPDF',
            pymupdf.VersionBind,
        )
    if root:
        recs, sites, scales, counts = panel(root, out)
        cases = challenges(root, out, recs, scales)
        print(f'{len(recs)} readings, {len(sites)} sites, {scales["fitted"]:.4f} m per unit')
        print('Sites with all nine fitted widths below the given cut (mm)')
        print('  '.join(f'{r["cutoff_mm"]:g} → {r["below"]}' for r in counts if r['scale'] == 'fitted'))
        print(
            'Changing plane, scale and omissions at 18.4 mm',
            min(r['below_18_4'] for r in cases),
            'to',
            max(r['below_18_4'] for r in cases),
        )
