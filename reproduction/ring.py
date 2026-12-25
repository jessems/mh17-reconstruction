"""Rebuild the five consecutive field-to-hangar studies in an empty directory.

An input list makes inherited data visible. Never copy previous geometry from any
of the five studies, or make the project tree the working directory of a fit.
"""

from collections import defaultdict
import csv
from hashlib import sha256
import math
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
from tempfile import TemporaryDirectory

from photos import catalogue, originals, select
from sources import HERE, RECORDS, obtain

STEPS = ('red-strip', 'nose-curve', 'paint-corner', 'strip-tilt', 'ring-shift')
PHOTOS = ('D302', 'D609', 'D616', 'H03', 'H12')
CROPS = (
    'red-strip/features.csv',
    'red-strip/N087.png',
    'red-strip/N088.png',
    'red-strip/X16.png',
    'ring-shift/N087.png',
    'ring-shift/X16.png',
    'ring-shift/H12.png',
)
FILES = (
    *('scripts/' + name + '.py' for name in (*STEPS, 'assembly', 'corner_camera', 'strip_geometry')),
    *(
        'src/' + name + '.json'
        for name in (*STEPS, 'assembly', 'cockpit-state', 'airframe-cockpit', 'roof-curvature')
    ),
    *(
        'evidence/' + name + '.json'
        for name in (
            'aircraft/cameras',
            'abc04/pose',
            'airframe/cockpit',
            'origin/sill-fit',
            'cockpit-state/model',
            'nos-front/bulkhead',
            'census/data',
            'panel-place/pose',
            'left-controls/diagnostic-camera',
            'ring-strip/mesh',
            'airframe/sources',
            'airframe/fits',
        )
    ),
    *(
        'evidence/' + name + '.csv'
        for name in (
            'aircraft/images',
            'left-controls/controls',
            'small-marks/models',
            'steep-view/refits',
            'census/sources',
            'cockpit-state/sources',
        )
    ),
    *('evidence/airframe/' + name + '-nose.png' for name in ('Z03', 'Z97')),
    *('evidence/roof-curvature/' + name + '-nose.png' for name in ('N13', 'HKG', 'Z98')),
)
INPUTS = (*FILES, *(RECORDS[key]['local'] for key in PHOTOS), *('evidence/' + r for r in CROPS))


def rows(path):
    with path.open(encoding='utf8') as f:
        return list(csv.DictReader(f))


def copy(source, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, dest)


def prepare(base, args):
    for path in FILES:
        copy(HERE.parent / path, base / path)
    for key in PHOTOS:
        source = obtain(key, args.work / 'inputs', project=args.project, fetch=args.fetch)
        copy(source, base / RECORDS[key]['local'])
    for step in STEPS:
        (base / 'evidence' / step).mkdir(parents=True, exist_ok=True)
    if not args.originals:
        for path in CROPS:
            copy(HERE.parent / 'evidence' / path, base / 'evidence' / path)
        return
    # Build fresh native crops and background matches from all three full files.
    target = base / 'original'
    target.mkdir()
    selected = select(catalogue(), ['N087', 'N088'])
    for rec, data in originals(args.originals, selected):
        (target / (rec['id'] + '.jpg')).write_bytes(data)
    copy(
        obtain('X16', args.work / 'inputs', project=args.project, fetch=args.fetch), target / 'X16.jpg'
    )


def verify(root):
    """Check the published medians, curve registration and in-plane control."""

    def near(x, y, what, eps=3e-5):
        if not math.isclose(x, y, rel_tol=0, abs_tol=eps):
            raise ValueError(f'Ring check failed for {what}. Got {x:g}, expected {y:g}.')

    errors = defaultdict(dict)
    for r in rows(root / 'strip-tilt/neighbours.csv'):
        miss = math.hypot(float(r['x88']) - float(r['read_x']), float(r['y88']) - float(r['read_y']))
        near(miss, float(r['miss_px']), r['mark'])
        errors[r['plane']][r['mark']] = miss
    for plane, expected in [('fold', 4.51528), ('middle', 23.695636), ('upper', 34.638637)]:
        near(len(errors[plane]), 9, plane)
        near(statistics.median(errors[plane].values()), expected, plane)
    field = rows(root / 'ring-shift/depth.csv')
    for r in field:
        ax, ay = float(r['aligned_dx']), float(r['aligned_dy'])
        dx, dy = float(r['dx']), float(r['dy'])
        near(math.hypot(dx, dy), float(r['miss_px']), 'before alignment')
        near(math.hypot(ax, ay), float(r['aligned_px']), 'after alignment')
        other = next(
            t
            for t in field
            if t['view'] == r['view'] and t['focal_px'] == r['focal_px'] and t['mark'] == 'outer'
        )
        near(dx - float(other['dx']), ax, 'horizontal shift')
        near(dy - float(other['dy']), ay, 'vertical shift')
    for mark, raw, aligned in [('lip', 29.957406, 3.056465), ('tear', 23.520852, 7.952302)]:
        r = next(
            t for t in field if t['view'] == 'X16' and t['focal_px'] == '925' and t['mark'] == mark
        )
        near(float(r['miss_px']), raw, 'raw ' + mark)
        near(float(r['aligned_px']), aligned, 'aligned ' + mark)
    # Re-solve the similarity using complex numbers. Fit seven control points
    # at once, then omit each one. The test points stay out of both solves.
    mounted = rows(root / 'ring-shift/mounted.csv')
    base = [r for r in mounted if r['method'] == 'similarity' and r['omitted'] == 'none']
    points = {
        r['mark']: (
            complex(float(r['x16']), float(r['y16'])),
            complex(float(r['x12']), float(r['y12'])),
        )
        for r in base
    }
    used = [r['mark'] for r in base if int(r['used'])]
    near(len(used), 7, 'mounted controls')
    for omission in ['none', *used]:
        train = [points[k] for k in used if k != omission]
        cx, cy = (sum(col) / len(col) for col in zip(*train))
        a = sum((x - cx).conjugate() * (y - cy) for x, y in train) / sum(
            abs(x - cx) ** 2 for x, y in train
        )
        compare = [r for r in mounted if r['method'] == 'similarity' and r['omitted'] == omission]
        near(len(compare), len(points), 'number of predictions')
        for r in compare:
            x, y = points[r['mark']]
            near(abs(a * (x - cx) + cy - y), float(r['miss_px']), 'mounted ' + r['mark'])
    print(
        'Checked 27 neighbouring predictions,',
        len(field),
        'shifted points and',
        8 * len(points),
        'mounted-view errors. Verified both ends of the paint line.',
    )


def run(args):
    try:
        import cv2  # noqa: F401
    except ImportError as exc:
        raise ValueError('Install reproduction/requirements-geometry.txt for the ring study.') from exc
    out = args.output
    args.work.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=args.work) as tmp:
        base = Path(tmp).resolve()
        prepare(base, args)
        evidence = base / 'evidence'
        for step in STEPS:
            print('Rebuilding', step, flush=True)
            cmd = [sys.executable, '-B', 'scripts/' + step + '.py']
            if args.originals and step in ('red-strip', 'ring-shift'):
                cmd.append('original')
            result = subprocess.run(cmd, cwd=base, capture_output=True, text=True)
            if result.returncode:
                raise ValueError(f'{step} failed.\n' + result.stderr[-1700:])
            if result.stderr:
                print(result.stderr, file=sys.stderr)
        if args.check:
            verify(evidence)
        # Keep the regenerated results, omitting copies of input files.
        records = []
        for step in STEPS:
            for path in sorted((evidence / step).iterdir()):
                rel = path.relative_to(evidence)
                if rel.as_posix() in CROPS or rel.as_posix() == 'paint-corner/D302.jpg':
                    if (
                        args.check
                        and args.originals
                        and path.read_bytes() != (HERE.parent / 'evidence' / rel).read_bytes()
                    ):
                        raise ValueError('Refreshed input differs from saved one at ' + str(rel))
                    continue
                records.append((path, rel))
        if args.check:
            # These hashes are an extra, environment-specific diagnostic.
            # Numerical tests above do not depend on identical image encoders.
            saved = HERE / 'ring-results.sha256'
            if saved.exists():
                expected = {
                    s.split('  ', 1)[1]: s.split('  ', 1)[0] for s in saved.read_text().splitlines()
                }
                if {r.as_posix() for _, r in records} != set(expected):
                    raise ValueError('Unexpected ring output inventory')
                differ = [
                    str(rel)
                    for path, rel in records
                    if sha256(path.read_bytes()).hexdigest() != expected[rel.as_posix()]
                ]
                if differ:
                    print('Numerical checks passed. File bytes differ for', ', '.join(differ))
                else:
                    print(len(records), 'generated files match the archived checksums.')
        for path, rel in records:
            copy(path, out / rel)
