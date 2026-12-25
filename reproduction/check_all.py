"""Run the documented measurements one at a time and compare all their CSV files.

With no flags this stays offline. --fetch additionally checks the laboratory
studies and retrieves the registered field images or parent PDF. --cached DIR
does the same without network access, starting with a prior inputs/ directory.
The ring study keeps five supplied photo files in all modes. See REPRODUCE.md.
"""

import argparse
import csv
import json
import os
from pathlib import Path
from shutil import copyfile
import subprocess
import sys
from zipfile import BadZipFile

from compare import FOLDERS, compare
from record import ROOT, digest, ensure_folder, verify
from sources import HERE, RECORDS, cache_file, obtain

OFFLINE = (
    'triangles',
    'perspective',
    'centres',
    'spacing',
    'field',
    'colour',
    'rim',
    'layers',
    'rear',
    'later',
    'panel',
    'ring',
)
REPORTS = ('controls', 'widths', 'axis')
JULY = ('triangles', 'perspective', 'centres', 'spacing', 'rim', 'layers', 'rear', 'later')
REFRESH = ('field', 'colour', 'centres', 'spacing', 'rim', 'layers', *REPORTS)
TABLES = (
    'study',
    'table',
    'rows',
    'different_rows',
    'different_fields',
    'max_numeric_delta',
    'first_difference',
)
SOURCES = ('study', 'role', 'file_or_id', 'sha256')
SUMMARY = ('study', 'status', 'tables', 'different_tables', 'files_checked', 'run_sha256', 'log')


def options(argv):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        '--work', type=Path, help='Fresh folder. Default rerun/audit, then rerun/audit-2 and so on.'
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument(
        '--fetch',
        action='store_true',
        help='Download and verify the registered field and laboratory inputs.',
    )
    mode.add_argument(
        '--cached', type=Path, help='Read the same files from an existing inputs folder offline.'
    )
    parser.add_argument(
        '--july',
        type=Path,
        nargs='+',
        help='Use the 23 July original JPEGs from files, folders or ZIPs.',
    )
    parser.add_argument(
        '--november',
        type=Path,
        nargs='+',
        help='Use the November originals for the ring. Also needs X16.',
    )
    parser.add_argument('--only', nargs='+', choices=OFFLINE + REPORTS, help='Run just these studies.')
    args = parser.parse_args(argv)
    online = args.fetch or args.cached is not None
    args.jobs = list(dict.fromkeys(args.only or (OFFLINE + REPORTS if online else OFFLINE)))
    if not online and set(args.jobs).intersection(REPORTS):
        parser.error('The laboratory tests need --fetch or --cached DIR.')
    if args.november and (not online or 'ring' not in args.jobs):
        parser.error('--november needs ring and either --fetch or --cached DIR for X16.')
    if args.july and not set(JULY).intersection(args.jobs):
        parser.error('--july needs a study that uses the 23 July photographs.')
    if args.cached and not args.cached.is_dir():
        parser.error('--cached needs a directory of existing inputs.')
    return args


def destination(path):
    protected = [HERE, *(ROOT / p for p in ('evidence', 'src', 'project', 'scripts', 'assets'))]
    for n in range(1, 10001):
        out = path if path is not None else Path('rerun') / ('audit' if n == 1 else f'audit-{n}')
        ensure_folder(out, protected)
        try:
            out.mkdir(parents=True)
        except FileExistsError:
            if path is not None:
                if not any(out.iterdir()):
                    return out.resolve()
                raise ValueError(
                    f'{out} already contains files. Choose a fresh --work folder.'
                ) from None
            continue
        return out.resolve()
    raise ValueError('Select a fresh folder with --work.')


def jobspec(args, study, work):
    command = [sys.executable, '-B', str(HERE / 'run.py'), study, '--work', str(work), '--check']
    if study in ('axis', 'layers'):
        command.append('--traces')
    if study in REFRESH:
        if args.fetch:
            command.append('--fetch')
        if args.cached:
            command.append('--cache-only')
    originals = args.july if study in JULY else args.november if study == 'ring' else None
    if originals:
        command.extend(['--originals', *(str(p.resolve()) for p in originals)])
    return command, originals


def copy_cache(source, target, studies, november):
    # Seed only registered inputs. Each file is hashed by obtain() before use.
    keys = set()
    if set(studies).intersection(('field', 'colour')):
        keys.update(('B', 'DSB', 'J'))
    if set(studies).intersection(set(REFRESH) - set(REPORTS)):
        keys.add('C')
    if set(studies).intersection(REPORTS):
        keys.add('NASA')
    if set(studies).intersection(('widths', 'controls')):
        keys.add('AGARD')
    if november:
        keys.add('X16')
    target.mkdir(exist_ok=True)
    for key in sorted(keys):
        item = cache_file(key, source)
        if item.is_file():
            if item.stat().st_size != RECORDS[key]['bytes']:
                # A bad optional input must not prevent the other tests running.
                print('Skipping an input of the wrong size', item)
                continue
            copyfile(item, cache_file(key, target))


def inputs(record, cache):
    study = record['study']
    for name, kind in [
        ('files_sha256', 'project'),
        ('readings_sha256', 'readings'),
        ('source_sha256', 'camera file'),
    ]:
        for key, value in record[name].items():
            role = kind
            if name == 'source_sha256' and key in RECORDS:
                if record['allow_downloads'] or record['cache_only'] or not RECORDS[key].get('local'):
                    role = 'registered cache'
                    if not cache_file(key, cache).is_file() or digest(cache_file(key, cache)) != value:
                        raise ValueError('Source no longer matches ' + key)
                else:
                    role = 'registered project copy'
                    if digest(ROOT / RECORDS[key]['local']) != value:
                        raise ValueError('Project copy no longer matches ' + key)
            yield (study, role, key, value)


def expected_tables(study):
    """The batch always requests the complete run, including optional traces.

    Several commands share reference directories. The ring manifest separates
    calculated results from two CSV inputs kept beside them.
    """
    if study == 'ring':
        manifest = (HERE / 'ring-results.sha256').read_text(encoding='utf8').splitlines()
        return {row.split('  ', 1)[1] for row in manifest if row.endswith('.csv')}
    base = ROOT / 'evidence' / FOLDERS[study]
    all_csv = {p.relative_to(base).as_posix() for p in base.rglob('*.csv')}
    controls = {'block-ticks.csv', 'block-widths.csv', 'printed-holes.csv'}
    if study == 'controls':
        return controls
    if study == 'panel':
        return all_csv - controls
    if study == 'triangles':
        return {p for p in all_csv if p.startswith('triangle-')} | {'two-images.csv', 'upper-edges.csv'}
    if study == 'rim':
        return all_csv - {'upper-edges.csv'}
    return all_csv


def check_tables(study, meta):
    expected = expected_tables(study)
    actual = {k for k in meta['results_sha256'] if k.endswith('.csv')}
    if actual != expected:
        raise ValueError(
            f'Different table set. Missing {sorted(expected - actual)}, extra {sorted(actual - expected)}.'
        )


def run_study(args, work, study, log):
    command, originals = jobspec(args, study, work)
    if study == 'ring' and originals:
        # H12 changes encoding online. Keep all five exact ring photos local.
        obtain('X16', work / 'inputs', fetch=args.fetch)
    status = subprocess.run(
        command,
        stdout=log,
        stderr=subprocess.STDOUT,
        check=False,
        env={**os.environ, 'PYTHONUNBUFFERED': '1'},
    ).returncode
    if status:
        raise ValueError(f'Calculation returned {status}.')
    record = work / study / 'run.json'
    meta = json.loads(record.read_text(encoding='utf8'))
    if meta['study'] != study or not meta['checked']:
        raise ValueError('Unexpected run record')
    check_tables(study, meta)
    count = verify(record, project=True, originals=originals)
    sources = list(inputs(meta, work / 'inputs'))
    rows = list(compare(record, None, None))
    if not rows:
        raise ValueError('No CSV results')
    changed = sum(1 for row in rows if row[3])
    result = 'changed' if changed else 'matched'
    return (study, result, len(rows), changed, count, digest(record)), sources, rows


def write(path, fields, rows):
    with path.open('w', encoding='utf8', newline='') as file:
        writer = csv.writer(file, lineterminator='\n')
        writer.writerow(fields)
        writer.writerows(rows)


def run(args):
    work = destination(args.work)
    print('Writing to', work, flush=True)
    (work / 'logs').mkdir()
    if args.cached:
        copy_cache(args.cached, work / 'inputs', args.jobs, args.november)
    if 'ring' in args.jobs:
        print('Ring uses the supplied D302, D609, D616, H03 and H12.')
    if not args.only and not (args.fetch or args.cached):
        print(
            'Offline selection. Laboratory inputs for controls, widths and axis are separate downloads.'
        )
    summary, tables, used = [], [], []
    for i, study in enumerate(args.jobs, 1):
        label = f'[{i}/{len(args.jobs)}] {study}'
        print(label, flush=True)
        filename = 'logs/' + study + '.txt'
        with (work / filename).open('w', encoding='utf8') as log:
            try:
                result, files, rows = run_study(args, work, study, log)
            except (ValueError, OSError, KeyError, csv.Error, BadZipFile) as exc:
                print(exc, file=log)
                print('  Failed. See', work / filename, flush=True)
                result = (study, 'failed', '', '', '', '')
            else:
                tables.extend(rows)
                used.extend(files)
                print(' ', result[2], 'tables,', result[3], 'with differences.', flush=True)
        summary.append((*result, filename))
        write(work / 'tables.csv', TABLES, tables)
        write(work / 'inputs.csv', SOURCES, used)
        write(work / 'summary.csv', SUMMARY, summary)
    failed = sum(r[1] == 'failed' for r in summary)
    changed = sum(row[3] > 0 for row in tables)
    distinct = {Path(FOLDERS[r[0]]) / r[1] for r in tables}
    print(
        f'{len(summary)} studies, {failed} failed. {len(tables)} comparisons against '
        f'{len(distinct)} distinct tables, {changed} with differences.'
    )
    print('See', work / 'summary.csv')
    return 2 if failed else int(changed > 0)


if __name__ == '__main__':
    try:
        sys.exit(run(options(sys.argv[1:])))
    except (ValueError, OSError) as error:
        print(error, file=sys.stderr)
        sys.exit(2)
