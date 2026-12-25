"""Check image measurements with an independent run-length component finder."""

from collections import defaultdict
import csv
import base64
import json
import io
from math import atan2, degrees

import numpy as np
from PIL import Image
import pymupdf


def read(path):
    with path.open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def ensure(ok, label):
    if not ok:
        raise ValueError('Axis check failed at ' + label)


def alternate(gray, cut):
    """Label horizontal runs joined in neighbouring rows, allowing diagonals."""
    binary = gray < cut
    y, x = np.nonzero(np.diff(np.pad(binary, ((0, 0), (1, 1))), axis=1))
    runs, links, last, now = [], [], [], []

    def root(j):
        while links[j] != j:
            links[j] = links[links[j]]
            j = links[j]
        return j

    prior = -100
    for yr, left, right in zip(y[::2].tolist(), x[::2].tolist(), x[1::2].tolist()):
        if yr != prior:
            last, now = (now if yr == prior + 1 else []), []
            prior = yr
        idx = len(runs)
        links.append(idx)
        now.append(idx)
        runs.append((yr, left, right))
        for prev in last:
            _, lo, hi = runs[prev]
            if lo > right:
                break
            if hi >= left:
                a, b = root(prev), root(idx)
                if a != b:
                    links[max(a, b)] = min(a, b)
    # Add exact sums over integer pixel centres, in constant space per run.
    stats = defaultdict(lambda: [0] * 6)

    def sumsq(n):
        return n * (n + 1) * (2 * n + 1) // 6

    for j, (yr, left, right) in enumerate(runs):
        size = right - left
        xsum = size * (left + right - 1) // 2
        row = stats[root(j)]
        row[0] += size
        row[1] += xsum
        row[2] += size * yr
        row[3] += sumsq(right - 1) - sumsq(left - 1)
        row[4] += yr * xsum
        row[5] += yr * yr * size
    size, x, y, xx, xy, yy = max(stats.values(), key=lambda z: z[0])
    deg = 0.5 * degrees(atan2(2 * (size * xy - x * y), size * (xx - yy) - x * x + y * y))
    return size, 90 - abs(deg)


def verify(pdf, out):
    tests = {r['test']: r for r in read(out / 'tests.csv')}
    observed = {(r['test'], r['side'], int(r['cutoff'])): r for r in read(out / 'components.csv')}
    masks = json.loads((out / 'masks.json').read_text(encoding='utf8'))
    ensure(len(masks) == len(observed), 'mask count')
    masks = dict(zip(observed, masks))
    pairs = read(out / 'paired.csv')
    ensure(len(tests) == 34 and len(observed) == 408 and len(pairs) == 204, 'inventory')
    checked = 0
    with pymupdf.open(pdf) as doc:
        for key, spec in tests.items():
            p = doc[int(spec['page']) - 1]
            ensure(key in p.get_text(), key)
            for side in ('left', 'right'):
                obj = int(spec[side])
                ensure(obj in [r[0] for r in p.get_images()], str(obj))
                pix = pymupdf.Pixmap(doc, obj)
                gray = np.asarray(
                    Image.frombytes('RGB', (pix.width, pix.height), pix.samples).convert('L')
                )
                for cut in (45, 60, 75, 90, 105, 120):
                    size, angle = alternate(gray, cut)
                    rec = observed[key, side, cut]
                    data = base64.b64decode(masks[key, side, cut])
                    with Image.open(io.BytesIO(data)) as png:
                        y, x = np.nonzero(np.asarray(png.convert('RGBA'))[:, :, 3])
                    x += int(rec['left'])
                    y += int(rec['top'])
                    ensure(
                        len(x) == size
                        and (gray[y, x] < cut).all()
                        and abs(x.mean() - float(rec['x'])) < 0.000006
                        and abs(y.mean() - float(rec['y'])) < 0.000006,
                        f'{key} {side} overlay at {cut}',
                    )
                    ensure(
                        size == int(rec['n']) and abs(angle - float(rec['from_vertical'])) < 1e-5,
                        f'{key} {side} at {cut}',
                    )
                    checked += 1
    large = {
        r['test']
        for r in pairs
        if r['cutoff'] == '75'
        and r['angled'] == 'True'
        and r['outcome'] not in ('no passage', 'lodged')
        and r['both_over_50'] == 'True'
    }
    ensure(large == {'DB223', 'DB224'}, 'reported passage')
    numeric = {k for k, t in tests.items() if t['outcome'] == 'numeric exit' and t['angled'] == 'True'}
    ensure(len(numeric) == 12 and large & numeric == {'DB223'}, 'recorded exit speeds')
    ensure(
        tests['DB209']['outcome'] == 'no passage' and tests['DB200']['outcome'] == 'lodged', 'controls'
    )
    ensure(tests['DB214']['roll'] == tests['DB227']['roll'] == '', 'missing rolls')
    print(f'Checked {checked} components by integer row sums and verified the corresponding masks.')


def archive(root, out):
    old = {(r['test'], r['reader']): r for r in read(root / 'evidence/known-damage/holes.csv')}
    traces = read(out / 'tracings.csv')
    tests = {r['test']: r for r in read(out / 'tests.csv')}
    ensure(len(traces) == 36, 'tracing inventory')
    for r in traces:
        name = r['test']
        ref = old[name, r['reader']]
        if float(ref['tilt']) > 1:
            ensure(abs(float(r['from_vertical']) - float(ref['axis_from_flight_deg'])) < 0.00006, name)
            if tests[name]['ideal']:
                ensure(
                    abs(float(tests[name]['ideal']) - float(ref['clean_cut_axis_plus'])) < 0.00006, name
                )
    print('All 30 oblique readings agree with the older table at its stated precision.')
