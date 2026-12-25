"""Cross-check the new measurements against the independent archived tables."""

import csv
from pathlib import Path

import numpy as np


def load(p):
    with p.open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def require(condition, message):
    if not condition:
        raise ValueError(message)


def verify(root: Path, out: Path, docs: bool):
    if docs:
        rows = load(out / 'block-widths.csv')
        ticks = load(out / 'block-ticks.csv')
        require(len(ticks) == 18 * 3 * 6 and len(rows) == 36, 'NASA rows missing')
        ids = {r['test'] for r in rows}
        require(len(ids) == 18, 'Expected 18 different NASA test IDs')
        for name in ids:
            values = [r for r in rows if r['test'] == name]
            require({r['reader'] for r in values} == {'readerC', 'readerD'}, name)
            for level, field in [(105, 'ratio105'), (125, 'ratio'), (145, 'ratio145')]:
                chosen = [r for r in ticks if r['test'] == name and int(r['cutoff']) == level]
                require([r['cm'] for r in chosen] == list('012345'), name)
                xy = np.array([[float(r['x']), float(r['y'])] for r in chosen])
                # Endpoint check uses only two of the six observed bars.
                scale = np.linalg.norm(xy[-1] - xy[0]) / 50
                for r in values:
                    estimate = float(r['width_px']) / scale / 20.83
                    require(
                        abs(estimate / float(r[field]) - 1) < 0.01, f'{name} ruler endpoints disagree'
                    )
        for k, target in [('readerC', 0.985005), ('readerD', 1.006876)]:
            value, name = min((float(r['ratio']), r['test']) for r in rows if r['reader'] == k)
            require(name == 'DB218' and abs(value - target) < 0.0001, 'New minimum in block outlines')
        printed = {r['id']: r for r in load(out / 'printed-holes.csv')}
        require(
            len(printed) == 7 and printed['19UL']['part'].endswith('repeated)'), 'AGARD plate count'
        )
        scan = float(printed['18UL']['scan_over_reference_hole'])
        require(abs(scan - 0.9102794) < 1e-6, 'Native print ratio changed')
        print('Checked both readers against 18 ruler endpoints and the native print ratio.')
    if not root:
        return
    traces = load(out / 'panel-traces.csv')
    old = {
        (r['site'], r['reader'], r['view']): float(r['width'])
        for r in load(root / 'evidence/retrace/shapes.csv')
    }
    new = {(r['site'], r['reader'], r['view']): float(r['front_mm']) for r in traces}
    require(len(traces) == 153 and len(new) == 153 and old.keys() == new.keys(), 'Trace keys differ')
    residual = max(abs(old[k] - new[k]) for k in old)
    require(residual < 0.000006, 'Old nominal widths differ from recalculation')
    rounded = load(root / 'evidence/known-damage/mh17-widths.csv')
    require(len(rounded) == 17, 'Original table changed')
    for row in rounded:
        values = [w for (k, _, _), w in new.items() if k == row['site']]
        require(
            len(values) == 9
            and abs(max(values) - float(row['widest_reading_mm'])) <= 0.00501
            and abs(np.median(values) - float(row['median_mm'])) <= 0.00501,
            row['site'],
        )
    cases = load(out / 'omissions.csv')
    require(len(cases) == 4 * 6 * 7, 'Incomplete grid')
    for case in cases:
        if case['scale'] == 'fitted':
            require(
                int(case['below_18_4']) == 13 + (case['excluded'] == 'readerA'),
                'Unexpected change with plane or omission',
            )
    print(
        f'Checked {len(new)} projected widths, all 17 summary rows and {len(cases)} sensitivity cases.'
    )
