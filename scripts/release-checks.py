"""Rebuild the public source and table receipts from three completed batches.

Uses the Python 3.11 standard library. This reads the recorded input and output
hashes, verifies the files and recomputes the CSV comparisons. It does not fit
the models or download anything. See releases/VERIFICATION.md for the commands.
"""

import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'reproduction'))
from check_all import OFFLINE, REPORTS, check_tables, inputs, write
from compare import FOLDERS, compare
from photos import catalogue, originals
from record import ROOT, digest, verify
from sources import RECORDS, cache_file

TABLE_FIELDS = (
    'run', 'command', 'reference', 'rows_compared', 'changed_rows', 'changed_cells',
    'byte_identical', 'reference_sha256', 'actual_sha256',
)
SOURCE_FIELDS = ('source', 'role', 'public_page', 'bytes', 'sha256', 'used_by')


def read_csv(path):
    with path.open(encoding='utf8', newline='') as f:
        return list(csv.DictReader(f))


def collect(mode, folder, tasks, uses):
    summary = read_csv(folder / 'summary.csv')
    if [row['study'] for row in summary] != list(tasks):
        raise ValueError(f'Unexpected or incomplete study list in {folder}')
    tables = []
    for row in summary:
        task = row['study']
        record = folder / task / 'run.json'
        if digest(record) != row['run_sha256'] or row['status'] != 'matched':
            raise ValueError(f'Unmatched or changed run for {mode}/{task}')
        data = json.loads(record.read_text(encoding='utf8'))
        if data['study'] != task or not data['checked']:
            raise ValueError(f'Unexpected run record for {mode}/{task}')
        verify(record, project=True)
        check_tables(task, data)
        # Recompute the source roles and check registered files on disk.
        for _, role, key, _ in inputs(data, folder / 'inputs'):
            if role not in ('project', 'readings'):
                uses[key, role].add(f'{mode}/{task}')
            if key == 'B' and mode == 'raw' and role == 'registered cache':
                parent = cache_file('DSB', folder / 'inputs')
                if digest(parent) != RECORDS['DSB']['sha256']:
                    raise ValueError('The PDF containing B has changed')
                uses['DSB', 'parent of B'].add(f'{mode}/{task}')
        for _, name, count, changed, cells, _, first in compare(record, None, None):
            ref = Path('evidence') / FOLDERS[task] / name
            if changed or cells:
                raise ValueError(f'{mode}/{task} differs from {ref} at {first}')
            expected, actual = digest(ROOT / ref), digest(record.parent / name)
            tables.append((mode, task, ref.as_posix(), count, changed, cells,
                           int(expected == actual), expected, actual))
    print(mode, len(tasks), 'commands,', len(tables), 'comparisons,',
          len({r[2] for r in tables}), 'distinct tables,', sum(r[6] for r in tables), 'byte matches')
    return tables


def source_rows(uses, albums):
    photos = catalogue()
    selected = {k: photos[k] for k, role in uses if role == 'camera file'}
    if not selected:
        raise ValueError('The original-file run must use camera originals')
    # Each used JPEG is checked against the public photo inventory.
    for _ in originals(albums, selected):
        pass
    rows = []
    for (key, role), tasks in sorted(uses.items()):
        if key in RECORDS:
            rec = RECORDS[key]
            page = rec.get('page') or rec['urls'][0]
            size, sha = rec['bytes'], rec['sha256']
        else:
            rec = photos[key]
            page, size, sha = rec['url'], rec['original_bytes'], rec['original_sha256']
        rows.append((key, role, page, size, sha, ' '.join(sorted(tasks))))
    print(len(rows), 'source records,', len(selected), 'camera originals checked')
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('included', 'raw', 'cached', 'out'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--originals', type=Path, nargs='+', required=True,
                        help='Original July and November album ZIPs or photo folders')
    args = parser.parse_args()
    if args.out.exists():
        parser.error('Choose a new output directory')
    uses = defaultdict(set)
    tables = []
    for mode, tasks in [('included', OFFLINE), ('raw', OFFLINE + REPORTS),
                        ('cached', ('field', 'colour'))]:
        tables.extend(collect(mode, getattr(args, mode), tasks, uses))
    sources = source_rows(uses, args.originals)
    args.out.mkdir(parents=True)
    write(args.out / 'table-checks.csv', TABLE_FIELDS, tables)
    write(args.out / 'source-checks.csv', SOURCE_FIELDS, sources)


if __name__ == '__main__':
    main()
