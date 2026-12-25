"""Use July darkness alone to choose regions. Examine the colour in B afterwards.

The previous field test started from B's green pixels. This check reuses its
input photographs and landmark choices, but no selected pixels or output fits.
The wider box and the three labels were chosen after seeing the pictures.
"""

import json
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage as nd

from .measure import (
    CROSS,
    VIEWS,
    brightness,
    configs,
    excess,
    mappings,
    project,
    read_anchors,
    region,
    rounded,
    surface,
    write_csv,
)

HERE = Path(__file__).resolve().parent


def components(values, level, minimum, origin):
    """Return global x,y pixels in scan order. Never connect through a discarded speck."""
    labels, n = nd.label(values < level, CROSS)
    sizes = np.bincount(labels.ravel(), minlength=n + 1)
    parts = []
    for k, (rows, cols) in enumerate(nd.find_objects(labels), 1):
        if sizes[k] < minimum:
            continue
        coords = np.argwhere(labels[rows, cols] == k)[:, ::-1]
        parts.append((k, coords + [cols.start, rows.start] + origin))
    return parts, n - len(parts)


def identify(points, source, matrices, settings):
    """Tag *after* selection. Preserve ambiguous labels, never use B's colour to decide."""
    photos = VIEWS if source == 'both' else [source]
    marked = {v: project(matrices[v], points) for v in photos}
    near = []
    for name, seeds in settings['label_pixels'].items():
        err = max(np.linalg.norm(xy - seeds[v], axis=1).min() for v, xy in marked.items())
        if err <= settings['max_label_px']:
            near.append(name)
    return '|'.join(near)


def july(paths, anchors, design, settings, out):
    # The file B is never opened here. The grid is in its coordinate system.
    left, top, right, bottom = settings['box']
    origin = np.array([left, top])
    grid = np.indices((bottom - top, right - left))[::-1].transpose(1, 2, 0) + origin
    fields = {}
    for v in VIEWS:
        with Image.open(paths[v]) as img:
            fields[v] = brightness(np.array(img.convert('RGB')))
    cases, transfers, measured = [], [], {}
    for name, keys, affine in configs(anchors, design):
        mats, _ = mappings(anchors, keys, name, affine, design)
        sampled = {}
        for v, h in mats.items():
            sampled[v] = surface(fields[v], h, grid)
            corners = project(h, np.array([[left, top], [right, top], [right, bottom], [left, bottom]]))
            start = np.maximum(0, np.floor(corners.min(axis=0)).astype(int) - 35)
            end = np.minimum(fields[v].shape[::-1], np.ceil(corners.max(axis=0)).astype(int) + 35)
            if name == 'base':
                measured[v] = sampled[v]
                with Image.open(paths[v]) as img:
                    img.convert('RGB').crop((*start, *end)).save(out / f'{v}.png')
            transfers.append(
                dict(
                    fit=name,
                    photo=v,
                    left=start[0],
                    top=start[1],
                    right=end[0],
                    bottom=end[1],
                    **{f'h{i}': format(x, '.16g') for i, x in enumerate(h.ravel())},
                )
            )
        sampled['both'] = np.maximum(sampled['C'], sampled['J'])
        for source in settings['combinations']:
            for level in settings['thresholds']:
                dark, discarded = components(
                    sampled[source], level, settings['pixel_count_min'], origin
                )
                entries = []
                for number, points in dark:
                    x, y = (points - origin).T
                    tags = identify(points, source, mats, settings)
                    entries.append(
                        (
                            number,
                            tags,
                            points,
                            {f'{v}_brightness': np.median(sampled[v][y, x]) for v in VIEWS},
                        )
                    )
                cases.append((dict(fit=name, source=source, level=level), entries, discarded))
    return cases, transfers, measured


def band_pixels(points, box, radii):
    """Local comparison band, cropped to the same box. It may include other dark marks."""
    lo, hi = radii
    start = np.maximum(points.min(axis=0) - hi, box[:2])
    end = np.minimum(points.max(axis=0) + hi + 1, box[2:])
    mat = np.ones((end - start)[::-1], dtype=bool)
    x, y = (points - start).T
    mat[y, x] = False
    distance = nd.distance_transform_edt(mat)
    return np.argwhere((distance >= lo) & (distance <= hi))[:, ::-1] + start


def references(photo, design, settings):
    patches = {
        name: region(photo, design['patches'][name]).reshape(-1, 3) for name in settings['references']
    }
    for name, samples in {'pooled': np.vstack(list(patches.values())), **patches}.items():
        centre = np.median(samples, axis=0)
        radius = np.quantile(np.linalg.norm(samples - centre, axis=1), settings['coverage'])
        yield name, centre, radius, samples


def diagnostics(photo, centres, points):
    x, y = points.T
    values = photo[y, x]
    ref, radius = centres
    distances = np.linalg.norm(values - ref, axis=1)
    return dict(n=len(values), distance=np.median(distances), within=int((distances <= radius).sum()))


def ranges(number, points):
    """Lossless row runs of global pixel centres, both x endpoints inclusive."""
    split = np.where((np.diff(points[:, 1]) != 0) | (np.diff(points[:, 0]) != 1))[0] + 1
    for line in np.split(points, split):
        yield dict(component=number, y=line[0, 1], first=line[0, 0], last=line[-1, 0])


def channels(photo, centre, points):
    """Follow-up after looking at the raw RGB scores. No camera colour calibration."""
    x, y = points.T
    rgb = photo[y, x].astype(float)
    difference = rgb - centre
    mean = difference.mean(axis=1, keepdims=True)
    # Removing the mean cancels an equal additive offset in each channel.
    # Dividing by the sum cancels a common positive factor for non-black pixels.
    total = rgb.sum(axis=1, keepdims=True)
    fractions = np.divide(rgb, total, out=np.full_like(rgb, 1 / 3), where=total > 0)
    return dict(
        brightness_distance=np.median(np.abs(mean)),
        centred_distance=np.median(np.linalg.norm(difference - mean, axis=1)),
        fraction_distance=np.median(np.linalg.norm(fractions - centre / centre.sum(), axis=1)),
        black=int((total == 0).sum()),
    )


def rank_result(rows, labels):
    # A pass requires a one-to-one identification, and a strict gap to every other group.
    # A missing label, a tie across the cut or a split/merger cannot count as a pass.
    seen = Counter(row['site'] for row in rows if row['site'])
    unique = seen == Counter(list(labels))
    chosen = [r for r in rows if r['site']]
    rest = [r for r in rows if not r['site']]

    def beats(metric):
        return int(
            unique and bool(rest) and max(metric(r) for r in chosen) < min(metric(r) for r in rest)
        )

    for row in rows:
        for k, metric in [
            ('rank', 'distance'),
            ('brightness_rank', 'brightness_distance'),
            ('centred_rank', 'centred_distance'),
            ('fraction_rank', 'fraction_distance'),
        ]:
            row[k] = 1 + sum(r[metric] < row[metric] for r in rows)
    return dict(
        groups=len(rows),
        unique=int(unique),
        first_three=beats(lambda r: r['distance']),
        closer_than_bands=int(unique and all(r['distance'] < r['band_distance'] for r in chosen)),
        more_within=beats(lambda r: -r['within'] / r['n']),
        brightness_first=beats(lambda r: r['brightness_distance']),
        centred_first=beats(lambda r: r['centred_distance']),
        fraction_first=beats(lambda r: r['fraction_distance']),
    )


def measure(paths, out, readings=HERE):
    out.mkdir(parents=True, exist_ok=True)
    settings = json.loads((readings / 'colour.json').read_text(encoding='utf8'))
    design = json.loads((readings / 'design.json').read_text(encoding='utf8'))
    anchors = read_anchors(readings / 'anchors.csv')
    cases, matrices, measured = july(paths, anchors, design, settings, out)
    # Only now consult B's pixels.
    with Image.open(paths['B']) as img:
        rgb = np.array(img.convert('RGB'))
    left, top, right, bottom = settings['box']
    # Keep the complete grid, including rejected cells, for an audit without
    # decoding a JPEG in the browser. Row order is y, then x.
    with (out / 'samples.csv').open('w', encoding='utf8', newline='') as stream:
        stream.write('x,y,C,J,red,green,blue\n')
        c, j = measured['C'], measured['J']
        for y in range(top, bottom):
            for x in range(left, right):
                ix, iy = x - left, y - top
                r, g, b = rgb[y, x]
                stream.write(f'{x},{y},{c[iy, ix]:.6f},{j[iy, ix]:.6f},{r},{g},{b}\n')
    controls = {}
    refs, all_rows, main, alternatives, summaries, runs = [], [], [], [], [], []
    for name, centre, radius, samples in references(rgb, design, settings):
        controls[name] = centre, radius
        refs.append(
            dict(
                reference=name,
                n=len(samples),
                red=centre[0],
                green=centre[1],
                blue=centre[2],
                radius=radius,
                within=int((np.linalg.norm(samples - centre, axis=1) <= radius).sum()),
            )
        )
    for trial, entries, tiny in cases:
        primary = trial == dict(fit='base', source='both', level=settings['threshold'])
        results = []
        for k, label, pixels, lum in entries:
            x, y = pixels.T
            band = band_pixels(pixels, settings['box'], settings['band'])
            score = diagnostics(rgb, controls['pooled'], pixels)
            adjacent = diagnostics(rgb, controls['pooled'], band)
            med = np.median(rgb[y, x], axis=0)
            row = dict(
                **trial,
                component=k,
                site=label,
                x=x.mean(),
                y=y.mean(),
                **lum,
                **score,
                band_distance=adjacent['distance'],
                band_n=adjacent['n'],
                band_within=adjacent['within'],
                red=med[0],
                green=med[1],
                blue=med[2],
                green_excess=int((excess(rgb[y, x]) >= design['green']).sum()),
            )
            row.update(channels(rgb, controls['pooled'][0], pixels))
            extra = channels(rgb, controls['pooled'][0], band)
            row.update({f'band_{n}': v for n, v in extra.items()})
            # Evaluate ranks at the precision of the public table so near ties stay ties.
            results.append(rounded(row))
            if trial['fit'] == 'base':
                runs.extend(dict(**trial, **run) for run in ranges(k, pixels))
            if primary:
                for low, high in settings['context_radii']:
                    around = band_pixels(pixels, settings['box'], [low, high])
                    for name, reference in controls.items():
                        other = diagnostics(rgb, reference, around)
                        alternatives.append(
                            dict(
                                component=k,
                                site=label,
                                reference=name,
                                inner=low,
                                outer=high,
                                **diagnostics(rgb, reference, pixels),
                                band_distance=other['distance'],
                                band_n=other['n'],
                                band_within=other['within'],
                            )
                        )
        summaries.append(
            dict(**trial, discarded=tiny, **rank_result(results, settings['label_pixels']))
        )
        all_rows.extend(results)
        if primary:
            main.extend(results)
    if not main:
        raise ValueError('No areas pass the main rule. Check the box, the cutoff and the minimum area.')
    for key, rows in [
        ('groups', main),
        ('pixels', runs),
        ('transfers', matrices),
        ('background', refs),
        ('settings', alternatives),
        ('sensitivity', summaries),
        ('all-groups', all_rows),
    ]:
        write_csv(out / f'{key}.csv', rows)
    print('Dark in both photographs, minimum area', settings['pixel_count_min'])
    for r in sorted(main, key=lambda a: a['rank']):
        print(
            r['rank'],
            r['site'] or 'group ' + str(r['component']),
            r['within'],
            'of',
            r['n'],
            'median distance',
            round(r['distance'], 2),
            'nearby',
            round(r['band_distance'], 2),
        )
    for source in settings['combinations']:
        trials = [t for t in summaries if t['source'] == source]
        print(
            source,
            'three distinct labels',
            sum(t['unique'] for t in trials),
            'first three',
            sum(t['first_three'] for t in trials),
            'closer than bands',
            sum(t['closer_than_bands'] for t in trials),
            'of',
            len(trials),
        )
