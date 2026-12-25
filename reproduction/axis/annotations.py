"""Optional comparison with archived traces after the image analysis."""

import csv
import json

import numpy as np

from .measure import CUTS, save


def read_rows(path):
    with path.open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def rotation(points):
    """Area moments using exact second-degree quadrature on signed triangles."""
    a = points - points.mean(0)
    b = np.roll(a, -1, axis=0)
    weights = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    # The three edge midpoints have equal quadrature weights for degree two.
    q = np.vstack((a, b, a + b)) / 2
    w = np.tile(weights, 3) / (3 * weights.sum())
    r = q - w @ q
    cov = r.T @ (w[:, None] * r)
    x, y = np.linalg.eigh(cov)[1][:, -1]
    return np.degrees(np.arccos(abs(y)))


def compare(root, out):
    inputs = root / 'reproduction/widths'
    entries = read_rows(inputs / 'blocks.csv')
    tests = {r['test']: r for r in read_rows(out / 'tests.csv')}
    tiles = json.loads((inputs / 'tiles.json').read_text(encoding='utf8'))
    observed = []
    for name in ('readerC', 'readerD'):
        points = json.loads((inputs / 'readings' / (name + '.json')).read_text(encoding='utf8'))
        for r in entries:
            key = r['tile']
            m = np.array(tiles[key]['M'])
            test = r['test']
            if tiles[key]['test'] != test or tests[test][r['side']] != r['object']:
                raise ValueError('Archived trace source mismatch for ' + test)
            photo = (np.array(points[key]['outline']) - m[:, 2]) @ np.linalg.inv(m[:, :2]).T
            observed.append(
                dict(test=test, reader=name, side=r['side'], from_vertical=round(rotation(photo), 6))
            )
    save(out / 'tracings.csv', observed)
    past = {r['test'] for r in entries}
    groups = {
        'prior': lambda t: t['test'] in past,
        'reported': lambda t: t['outcome'] not in ('no passage', 'lodged'),
        'numeric': lambda t: t['outcome'] == 'numeric exit',
    }
    result = []
    all_pairs = read_rows(out / 'paired.csv')
    for label, include in groups.items():
        keys = {r['test'] for r in tests.values() if include(r) and r['angled'] == 'True'}
        for cut in [*CUTS, 'traces']:
            if cut == 'traces':
                cases = {
                    k: [float(v['from_vertical']) for v in observed if v['test'] == k] for k in keys
                }
            else:
                cases = {
                    r['test']: [float(r['left_deg']), float(r['right_deg'])]
                    for r in all_pairs
                    if r['test'] in keys and int(r['cutoff']) == cut
                }
            small = sorted(k for k, v in cases.items() if max(v) < 22)
            large = sorted(k for k, v in cases.items() if min(v) > 50)
            result.append(
                dict(
                    group=label,
                    selection=cut,
                    n=len(keys),
                    both_under_22=len(small),
                    both_over_50=len(large),
                    large_ids=' '.join(large),
                )
            )
    save(out / 'selection.csv', result)
