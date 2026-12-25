"""Audit the colour test independently.

The table checks need only standard Python. The optional source check also uses
Pillow and the separate, analytic alignment solver in field/verify.py. It
rebuilds the main mask with a flood fill and the bands with disks of offsets.
"""

import csv
import json
import sys
from collections import defaultdict
from fractions import Fraction
from math import dist, floor
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent


def expect(condition, msg):
    if not condition:
        raise ValueError(msg)


def same(row, key, value, tol=1e-6):
    expect(
        abs(float(row[key]) - value) <= tol, f"{key} mismatch at {row.get('component', 'reference')}"
    )


def read(folder, name):
    with (folder / (name + '.csv')).open(encoding='utf8') as stream:
        return list(csv.DictReader(stream))


def trial_key(row):
    return row['fit'], row['source'], int(row['level'])


def audit(folder, readings=HERE):
    settings = json.loads((readings / 'colour.json').read_text(encoding='utf8'))
    main = ('base', 'both', settings['threshold'])
    table = defaultdict(list)
    groups = read(folder, 'groups')
    for r in read(folder, 'all-groups'):
        table[trial_key(r)].append(r)
    expect(groups == table[main], 'Main group data differ from the full table')
    refs = set(settings['label_pixels'])
    tests = read(folder, 'sensitivity')
    ids = {trial_key(r) for r in tests}
    required = {
        (r['fit'], v, n)
        for r in read(folder, 'transfers')
        for n in settings['thresholds']
        for v in settings['combinations']
    }
    expect(
        ids == required and len(ids) == len(tests) and set(table) <= ids, 'Unexpected sensitivity runs'
    )
    for row in tests:
        entries = table[trial_key(row)]
        same(row, 'groups', len(entries))
        seen = {int(m['component']) for m in entries}
        expect(len(seen) == len(entries), 'Repeated component number')
        marked = [m for m in entries if m['site']]
        unique = len(marked) == len(refs) and {m['site'] for m in marked} == refs
        same(row, 'unique', int(unique))
        same(
            row,
            'closer_than_bands',
            int(unique and all(float(m['distance']) < float(m['band_distance']) for m in marked)),
        )
        for prefix in ('', 'centred_', 'fraction_', 'brightness_', 'share_'):

            def score(r):
                if prefix == 'share_':
                    return -Fraction(int(r['within']), int(r['n']))
                return float(r[prefix + 'distance'])

            ordered = sorted(entries, key=score)
            first = unique and len(ordered) > len(refs) and all(m['site'] for m in ordered[: len(refs)])
            if first:
                first = score(ordered[len(refs) - 1]) < score(ordered[len(refs)])
            target = {'': 'first_three', 'share_': 'more_within'}.get(prefix, prefix + 'first')
            same(row, target, int(first))
            if prefix != 'share_':
                scores = [score(m) for m in ordered]
                for m in ordered:
                    same(m, prefix + 'rank', 1 + scores.index(score(m)))
    spans = defaultdict(list)
    for r in read(folder, 'pixels'):
        spans[trial_key(r)].append(r)
    stored = {}
    expect(set(spans) == {k for k in table if k[0] == 'base' and table[k]}, 'Missing pixel set')
    for key, records in spans.items():
        masks = defaultdict(set)
        total = 0
        for r in records:
            first, last, y = map(int, (r['first'], r['last'], r['y']))
            expect(first <= last, 'Inverted row span')
            total += last - first + 1
            masks[int(r['component'])].update((x, y) for x in range(first, last + 1))
        expect(total == len(set().union(*masks.values())), 'Some rows overlap')
        expect(set(masks) == {int(r['component']) for r in table[key]}, 'Area identifiers')
        for r in table[key]:
            x, y = zip(*masks[int(r['component'])])
            same(r, 'n', len(x))
            same(r, 'x', sum(x) / len(x))
            same(r, 'y', sum(y) / len(y))
        stored[key] = masks
    print(
        'Checked', len(stored), 'sets of marked pixels and all rankings across', len(tests), 'settings.'
    )
    return stored


def cluster(pixels, count):
    remaining = set(pixels)
    groups = {}
    index = 0
    for x, y in sorted(pixels, key=lambda p: (p[1], p[0])):
        if (x, y) not in remaining:
            continue
        index += 1
        remaining.remove((x, y))
        group = {(x, y)}
        waiting = [(x, y)]
        while waiting:
            u, v = waiting.pop()
            for a in range(u - 1, u + 2):
                for b in range(v - 1, v + 2):
                    if (a, b) in remaining:
                        remaining.remove((a, b))
                        group.add((a, b))
                        waiting.append((a, b))
        if len(group) >= count:
            groups[index] = group
    return groups


def band(points, box, radii):
    low, high = radii
    excluded = set()
    keep = set()
    for dx in range(-high, high + 1):
        for dy in range(-high, high + 1):
            d = dx * dx + dy * dy
            if d > high * high:
                continue
            target = excluded if d < low * low else keep
            target.update(
                (x + dx, y + dy)
                for x, y in points
                if box[0] <= x + dx < box[2] and box[1] <= y + dy < box[3]
            )
    return keep - excluded


def reference(pixels, coverage):
    centre = tuple(map(median, zip(*pixels)))
    ordered = sorted(dist(q, centre) for q in pixels)
    pos = coverage * (len(pixels) - 1)
    lo = floor(pos)
    radius = ordered[lo] + (pos - lo) * (ordered[min(lo + 1, len(pixels) - 1)] - ordered[lo])
    return centre, radius


def confirm(row, pixels, ref, prefix=''):
    centre, radius = ref
    ds = [dist(p, centre) for p in pixels]
    same(row, prefix + 'distance', median(ds))
    same(row, prefix + 'n', len(ds))
    same(row, prefix + 'within', sum(d <= radius for d in ds))
    if prefix + 'centred_distance' not in row:
        return

    def neutral(p):
        return [v - sum(p) / 3 for v in p]

    def normal(p):
        return [v / sum(p) for v in p] if any(p) else [1 / 3] * 3

    same(row, prefix + 'brightness_distance', median(abs(sum(p) - sum(centre)) / 3 for p in pixels))
    same(row, prefix + 'centred_distance', median(dist(neutral(p), neutral(centre)) for p in pixels))
    same(row, prefix + 'fraction_distance', median(dist(normal(p), normal(centre)) for p in pixels))
    same(row, prefix + 'black', sum(not any(p) for p in pixels))


def verify(paths, out, readings=HERE):
    from PIL import Image

    from .verify import mapping, weighted_sum

    cfg = json.loads((readings / 'colour.json').read_text(encoding='utf8'))
    design = json.loads((readings / 'design.json').read_text(encoding='utf8'))
    anchors = read(readings, 'anchors')

    def rectangle(box):
        left, top, right, bottom = box
        return [(x, y) for y in range(top, bottom) for x in range(left, right)]

    coords = rectangle(cfg['box'])
    maps = {}
    stored = audit(out, readings)
    samples = read(out, 'samples')
    expect([(int(row['x']), int(row['y'])) for row in samples] == coords, 'Incomplete sample grid')
    field = {}
    for photo in ('C', 'J'):
        at = maps[photo] = mapping(photo, anchors)
        with Image.open(paths[photo]) as file:
            image = file.convert('RGB')
            lighting = {p: weighted_sum(image, *at(*p)) / 1000 for p in coords}
            difference = max(abs(lighting[p] - float(row[photo])) for p, row in zip(coords, samples))
            print(
                photo,
                'largest brightness difference with the second alignment',
                format(difference, '.6g'),
            )
            expect(difference < 0.005, 'Brightness readings in the second alignment')
            field[photo] = {
                level: {p for p, value in lighting.items() if value < level}
                for level in cfg['thresholds']
            }
    for key, masks in stored.items():
        _, v, level = key
        selected = field['C'][level] & field['J'][level] if v == 'both' else field[v][level]
        expect(
            cluster(selected, cfg['pixel_count_min']) == masks,
            'Different locations found by the second solver for ' + str(key),
        )
    groups = stored['base', 'both', cfg['threshold']]
    with Image.open(paths['B']) as file:
        b = file.convert('RGB')

    for p, row in zip(coords, samples):
        expect(
            tuple(int(row[k]) for k in ('red', 'green', 'blue')) == b.getpixel(p), 'B sample mismatch'
        )

    def colours(points):
        return [b.getpixel(p) for p in points]

    patches = {name: colours(rectangle(design['patches'][name])) for name in cfg['references']}
    patches['pooled'] = sum(patches.values(), [])
    refs = {k: reference(points, cfg['coverage']) for k, points in patches.items()}
    for r in read(out, 'background'):
        ref = r['reference']
        centre, radius = refs[ref]
        for k, x in zip(['red', 'green', 'blue'], centre):
            same(r, k, x)
        same(r, 'radius', radius)
        same(r, 'n', len(patches[ref]))
        same(r, 'within', sum(dist(p, centre) <= radius for p in patches[ref]))
    cached = {}
    for r in read(out, 'groups') + read(out, 'settings'):
        k = int(r['component'])
        positions = groups[k]
        pixels = colours(positions)
        ref = refs[r.get('reference', 'pooled')]
        radii = (int(r['inner']), int(r['outer'])) if 'inner' in r else tuple(cfg['band'])
        if (k, radii) not in cached:
            cached[k, radii] = colours(band(positions, cfg['box'], radii))
        confirm(r, pixels, ref)
        confirm(r, cached[k, radii], ref, 'band_')
        if 'red' in r:
            for key, values in zip(('red', 'green', 'blue'), zip(*pixels)):
                same(r, key, median(values))
            same(r, 'green_excess', sum(g - max(a, c) >= design['green'] for a, g, c in pixels))
            names = [
                name
                for name, seeds in cfg['label_pixels'].items()
                if all(
                    any(dist(f(*p), seeds[v]) <= cfg['max_label_px'] for p in positions)
                    for v, f in maps.items()
                )
            ]
            expect('|'.join(names) == r['site'], 'Location label changed')
    print(
        'Independent alignment, July selections, reference colours and all main neighbourhoods agree.'
    )


if __name__ == '__main__':
    audit(Path(sys.argv[1]) if len(sys.argv) > 1 else HERE.parents[1] / 'evidence/colour-check')
