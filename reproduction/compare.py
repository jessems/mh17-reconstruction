"""Compare recorded CSV results with the project or another completed run.

Default comparisons are exact after CSV parsing. --atol is an explicit absolute
tolerance for numeric fields, in the units of each column. It never changes the
checksums. Positional comparisons assume the same row order.
"""

import argparse
import csv
from itertools import zip_longest
import json
import math
from pathlib import Path
import sys

from record import ROOT, verify

FOLDERS = {
    'spacing': 'spacing-check',
    'rear': 'rear-check',
    'later': 'later-check',
    'centres': 'centre-check',
    'perspective': 'perspective-check',
    'triangles': 'rim-check',
    'rim': 'rim-check',
    'field': 'field-check',
    'colour': 'colour-check',
    'layers': 'layer-check',
    'axis': 'axis-check',
    'widths': 'width-check',
    'controls': 'width-check',
    'panel': 'width-check',
    'ring': '',
}


def compare_csv(old, new, tolerance):
    """Report data row counts, unequal rows and unequal fields. Do not align rows by guesswork."""
    n = rows = cells = 0
    biggest = 0.0
    first = ''
    extra = missing = 0
    with old.open(encoding='utf8', newline='') as a, new.open(encoding='utf8', newline='') as b:
        left, right = csv.reader(a), csv.reader(b)
        keys = next(left, None)
        if not keys or next(right, None) != keys:
            raise ValueError(f'Missing or different headings for {old.name}')
        for n, (x, y) in enumerate(zip_longest(left, right), 1):
            if any(row is not None and len(row) != len(keys) for row in (x, y)):
                raise ValueError(f'Wrong row length in {old.name} at data row {n}')
            if x is None or y is None:
                # A valid shorter table is a result worth reporting. Keep
                # counting positional differences and examine the next files.
                extra += int(x is None)
                missing += int(y is None)
                rows += 1
                cells += len(keys)
                if not first:
                    first = str(n) + (', new row' if x is None else ', missing row')
                continue
            before = cells
            for k, s, t in zip(keys, x, y):
                if s == t:
                    continue
                try:
                    delta = abs(float(s) - float(t))
                    if math.isfinite(delta):
                        biggest = max(biggest, delta)
                        if tolerance is not None and delta <= tolerance:
                            continue
                except ValueError:
                    pass
                cells += 1
                if not first:
                    first = f'{n}, {k}, {s[:70]} to {t[:70]}'
            rows += int(before != cells)
    if extra or missing:
        first += f' (row counts {n - extra} to {n - missing})'
    return n, rows, cells, biggest, first


def compare(record, tolerance, against):
    verify(record)
    data = json.loads(record.read_text(encoding='utf8'))
    key = data['study']
    directory = ROOT / 'evidence' / FOLDERS[key]
    if against is not None:
        verify(against)
        other = json.loads(against.read_text(encoding='utf8'))
        if other['study'] != key:
            raise ValueError('Select records from the same study')
        directory = against.parent

        def tables(x):
            return {p for p in x['results_sha256'] if p.endswith('.csv')}

        if tables(data) != tables(other):
            raise ValueError('The runs have different sets of tables. Check --traces.')
    for name in sorted(data['results_sha256']):
        if name.endswith('.csv'):
            yield (key, name, *compare_csv(directory / name, record.parent / name, tolerance))


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('records', type=Path, nargs='+', help='run.json file(s)')
    p.add_argument(
        '--against', type=Path, help='Use this run.json as the reference instead of the project'
    )
    p.add_argument('--atol', type=float, help='Allow this much absolute numeric difference')
    args = p.parse_args()
    if args.atol is not None and (args.atol < 0 or not math.isfinite(args.atol)):
        p.error('Use a finite nonnegative tolerance')
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(
        [
            'study',
            'table',
            'rows',
            'different_rows',
            'different_fields',
            'max_numeric_delta',
            'first_difference',
        ]
    )
    checked = differ = 0
    try:
        for path in args.records:
            for row in compare(path, args.atol, args.against):
                writer.writerow(row)
                checked += 1
                differ += int(row[3] > 0)
    except (KeyError, ValueError, OSError, csv.Error) as err:
        p.exit(2, str(err) + '\n')
    if not checked:
        p.exit(2, 'No measurement tables found\n')
    print(f'{checked} tables checked, {differ} with differences.', file=sys.stderr)
    sys.exit(int(differ > 0))
