"""Estimate centres from anonymized crop pixels. No positions or labels enter."""

from base64 import b64decode
import csv
from hashlib import sha256
from io import BytesIO
import json

import numpy as np
from PIL import Image
from scipy import ndimage


def candidates(side):
    for radius in (0.14, 0.17, 0.20, 0.23):
        for ratio in (1.0, 0.8, 0.65):
            for degrees in [0] if ratio == 1 else [0, 45, 90, 135]:
                yield side * radius, side * radius * ratio, degrees


def best(gray, grid, settings):
    theta = np.arange(24) * np.pi / 12
    ray = np.array([np.cos(theta), np.sin(theta)])
    winner = None
    for major, minor, degrees in settings:
        c = np.cos(np.radians(degrees))
        s = np.sin(np.radians(degrees))
        rotation = np.array([[c, -s], [s, c]])
        radii = np.array([[major], [minor]])
        rim = rotation @ (ray * radii)
        normal = rotation @ (ray / radii)
        offset = normal * 1.5 / np.linalg.norm(normal, axis=0)

        def sample(points):
            coords = (grid[:, :, None] + points[None, :, :]).transpose(1, 0, 2)
            return ndimage.map_coordinates(gray, coords[::-1], order=1, mode='reflect')

        delta = np.abs(sample(rim + offset) - sample(rim - offset))
        pairs = np.minimum(delta[:, :12], delta[:, 12:])
        scores = np.minimum(pairs, 20).mean(axis=1)
        k = int(np.argmax(scores))
        if winner is None or scores[k] > winner[0]:
            winner = (scores[k], grid[k], major, minor, degrees)
    return winner


def estimate(image):
    side = image.width
    blurred = ndimage.gaussian_filter(np.asarray(image.convert('L'), dtype=float), 1.0)
    coord = np.arange(side)
    valid = coord[np.abs(coord - (side - 1) / 2) <= side * 0.2]
    grid = np.array(np.meshgrid(valid, valid)).reshape(2, -1).T
    _, q, a, b, angle = best(blurred, grid, candidates(side))
    delta = np.arange(-4, 5) * 0.25
    fine = q + np.array(np.meshgrid(delta, delta)).reshape(2, -1).T
    fine = fine[np.max(np.abs(fine - (side - 1) / 2), axis=1) <= side * 0.2]
    tests = ((a + x, b + y, angle) for x in [-1, 0, 1] for y in [-1, 0, 1])
    return best(blurred, fine, tests)


def write(path, data):
    with path.open('w', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, list(data[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)


def measure(payload, out):
    data = json.loads(payload.read_text(encoding='utf8'))
    ellipses = []
    midpoints = []
    diagnostics = []
    for tile in data:
        with Image.open(BytesIO(b64decode(tile['png'], validate=True))) as source:
            image = source.convert('RGB')
        if (
            image.size != (tile['side'], tile['side'])
            or sha256(image.tobytes()).hexdigest() != tile['rgb_sha256']
        ):
            raise ValueError('Changed input tile ' + tile['tile'])
        score, point, a, b, angle = estimate(image)
        x, y = point.tolist()
        mid = (image.width - 1) / 2
        row = dict(tile=tile['tile'], rgb_sha256=tile['rgb_sha256'], state='read')
        ellipses.append(dict(**row, x=x, y=y))
        midpoints.append(dict(**row, x=mid, y=mid))
        diagnostics.append(
            dict(
                tile=row['tile'],
                x=x,
                y=y,
                radius_a=round(a, 4),
                radius_b=round(b, 4),
                angle=angle,
                score=round(float(score), 7),
            )
        )
    write(out / 'oval.csv', ellipses)
    write(out / 'midpoint.csv', midpoints)
    write(out / 'ellipses.csv', diagnostics)


def summarize(name, base):
    from centres import rows
    from statistics import median

    analysis = base / name
    reread = analysis / 'readings'
    plane = analysis / 'perspective'
    camera = analysis / 'rim'
    triples = rows(camera / 'two-images.csv')
    main = rows(camera / 'trials.csv')[0]
    d = [float(r['difference_px']) for r in rows(reread / 'changes.csv')]
    differences = [float(r['difference_px']) for r in rows(reread / 'repeats.csv')]
    compare = [float(r['extra_px']) for r in rows(plane / 'swaps.csv')]
    return dict(
        method=name,
        first=len(d),
        median_change_px=median(d),
        max_change_px=max(d),
        repeat_exact=differences.count(0.0),
        median_repeat_px=median(differences),
        max_repeat_px=max(differences),
        triangle_larger=sum(float(r['arc_px']) > float(r['max_control_px']) for r in triples),
        extra_allowance=sum(float(r['extra_px']) > 0 for r in rows(plane / 'pairs.csv')),
        one_larger=sum(x > 0 for x in compare),
        one_equal=compare.count(0.0),
        one_smaller=sum(x < 0 for x in compare),
        centres_rms_px=main['rms_px'],
        edge_improves=main['beats_highest'],
        limit=main['at_limit'],
    )


def study(args):
    import centres
    from sources import obtain
    from . import perspective
    from . import measure as rim

    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    if args.check:
        centres.verify()
    # Freeze every placement before decoding any of the anonymous tile IDs.
    measure(centres.TILES, out)
    if args.check:
        from .verify_oval import check_scores

        check_scores(out)
    other = obtain('C', args.work / 'inputs', fetch=args.fetch, project=args.project)
    result = []
    for name in ('oval', 'midpoint'):
        print('Checking', name, flush=True)
        work = out / name
        folder = work / 'readings'
        centres.readings(out / (name + '.csv'), folder, verbose=False)
        perspective.measure(folder, args.originals, work / 'perspective')
        rim.measure(other, work / 'rim', folder, args.originals)
        if args.check:
            from . import check_perspective, verify

            check_perspective.verify(work / 'perspective', folder, images=True)
            verify.verify(work / 'rim', folder)
        result.append(summarize(name, out))
    write(out / 'comparisons.csv', result)
    for r in result:
        print(
            r['method'],
            'one-for-one increases',
            r['one_larger'],
            'of 78,',
            '3D improvements over highest',
            r['edge_improves'],
            'of 6',
        )
