"""Run a study from checked inputs. The default run stays offline."""

import argparse
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import BadZipFile

from record import ensure_folder, reading_folder, save

from sources import HERE, SourceError, obtain

for var in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ[var] = '1'


def field(args):
    from field.measure import measure

    photos = {
        k: obtain(
            args.press if k == 'C' else k, args.work / 'inputs', fetch=args.fetch, project=args.project
        )
        for k in ('B', 'C', 'J')
    }
    output = args.output
    if args.study == 'colour':
        from field.colour import measure as colour_study

        colour_study(photos, output, args.readings)
        if args.check:
            from field.check_colour import verify

            verify(photos, output, args.readings)
        return
    result = measure(photos, output, readings=args.readings)
    print('Three patches, in the order upper, lower, slot')
    for v in ('C', 'J'):
        print(v, '  '.join(f'{r["views"][v]["hits"]}/{r["area"]}' for r in result['islands']))
    for t in result['alignments']:
        if t['fit'] in ('base', 'drop-t4', 'sill-and-nearby', 'affine'):
            print(
                f'{t["fit"]:<18} weakest share {100 * t["score"]:5.1f}%   '
                f'{t["atLeast"]}/{t["placements"]} placements equal or better'
            )
    if args.check:
        from field.verify import verify

        verify(photos, output, args.readings)


def widths(args):
    from widths.measure import study

    output = args.output
    raw = args.study in ('controls', 'widths')
    root = HERE.parent if args.study in ('panel', 'widths') else None
    docs = (
        {k: obtain(k, args.work / 'inputs', fetch=args.fetch) for k in ('NASA', 'AGARD')} if raw else {}
    )
    study(root, output, docs)
    if args.check:
        from widths.verify import verify

        verify(root, output, raw)


def layers(args):
    from layers.measure import measure

    public = obtain(args.press, args.work / 'inputs', fetch=args.fetch, project=args.project)
    output = args.output
    measure(public, output, args.readings, args.originals)
    if args.traces:
        from layers.traces import trace_comparison
        from layers.images import observations

        design, points, _ = observations(args.readings)
        trace_comparison(HERE.parent, design, points, output)
    if args.check:
        from layers.verify import verify

        verify(output, args.readings)


def axis(args):
    from axis.measure import study

    pdf = obtain('NASA', args.work / 'inputs', fetch=args.fetch)
    output = args.output
    study(pdf, output)
    if args.traces:
        from axis.annotations import compare

        compare(HERE.parent, output)
    if args.check:
        from axis.verify import verify

        verify(pdf, output)
        if args.traces:
            from axis.verify import archive

            archive(HERE.parent, output)


def centres(args):
    from rim.oval import study

    study(args)


def perspective(args):
    from rim.perspective import measure

    measure(args.readings, args.originals, args.output)
    if args.check:
        from rim.check_perspective import verify

        verify(args.output, args.readings, images=True)


def triangles(args):
    from rim.triangles import standalone, verify

    output = args.output
    edges = standalone(args.readings, args.originals, output)
    if args.check:
        verify(args.readings, edges, output)


def spacing(args):
    from spacing.measure import measure

    other = obtain(args.press, args.work / 'inputs', project=args.project, fetch=args.fetch)
    images = measure(args.readings, args.output, other, args.originals)
    if args.check:
        from spacing.verify import verify

        verify(args.output, args.readings, images)


def later(args):
    from later.measure import measure

    measure(args.readings, args.output, args.originals, args.check)
    if args.check:
        from later.verify import verify
        from later.check_visibility import check

        verify(args.output, args.readings, images=True)
        check(args.output, full=True)


def rear(args):
    from rear.measure import measure

    measure(args.readings, args.output, args.originals, args.check)
    if args.check:
        from rear.verify import verify

        verify(args.output, args.readings)


def rim(args):
    from rim.measure import measure

    other = obtain(args.press, args.work / 'inputs', project=args.project, fetch=args.fetch)
    output = args.output
    measure(other, output, args.readings, args.originals)
    if args.check:
        from rim.verify import verify

        verify(output, args.readings)


def ring(args):
    from ring import run

    run(args)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        'study',
        choices=[
            'field',
            'colour',
            'panel',
            'controls',
            'widths',
            'layers',
            'axis',
            'ring',
            'rim',
            'triangles',
            'perspective',
            'centres',
            'spacing',
            'rear',
            'later',
        ],
    )
    parser.add_argument(
        '--work',
        type=Path,
        default=Path('rerun'),
        help='New outputs and input cache. Defaults to ./rerun',
    )
    parser.add_argument(
        '--fetch',
        action='store_true',
        help='Fetch missing registered sources, bypassing their project copies',
    )
    parser.add_argument(
        '--cache-only',
        action='store_true',
        help='Use the cache for registered sources, bypassing their project copies',
    )
    parser.add_argument('--check', action='store_true', help='Check results after measuring')
    parser.add_argument(
        '--press',
        choices=['C', 'C-web'],
        default='C',
        help='Use C-web to test the second JPEG encoding of C in field, colour, rim, spacing and layers',
    )
    parser.add_argument(
        '--readings',
        type=Path,
        help='Alternative field, colour, rim, triangles, perspective, spacing, later, rear or layers readings folder',
    )
    parser.add_argument(
        '--traces',
        action='store_true',
        help='Compare layers or axis with archived outline readings afterwards',
    )
    parser.add_argument(
        '--originals',
        type=Path,
        nargs='+',
        help='For layers, rim, triangles, perspective, centres, spacing, later, rear or ring, check and crop original JPEGs from files, folders or ZIPs',
    )
    args = parser.parse_args()
    if args.cache_only and args.fetch:
        parser.error('Choose either --cache-only or --fetch')
    if args.traces and args.study not in ('layers', 'axis'):
        parser.error('--traces applies to layers and axis')
    if args.originals and args.study not in (
        'layers',
        'ring',
        'rim',
        'triangles',
        'perspective',
        'centres',
        'spacing',
        'rear',
        'later',
    ):
        parser.error(
            '--originals is for the layers, rim, triangles, perspective, centres, spacing, later, rear and ring fits'
        )
    if args.readings and args.study not in (
        'field',
        'colour',
        'layers',
        'rim',
        'triangles',
        'perspective',
        'spacing',
        'rear',
        'later',
    ):
        parser.error(
            '--readings is for field, colour, rim, triangles, perspective, spacing, later, rear or layers'
        )
    if args.press != 'C' and args.study not in ('field', 'colour', 'layers', 'rim', 'spacing'):
        parser.error('--press applies only to field, colour, rim, spacing and layers')
    if args.press != 'C':
        print('Using C-web for the C column. This is a different encoding of the same exposure.')
    args.readings = args.readings or reading_folder(args.study)
    args.project = None if args.fetch or args.cache_only else HERE.parent
    protected = [
        HERE,
        *(HERE.parent / name for name in ('evidence', 'src', 'project', 'scripts', 'assets')),
    ]
    if args.work.resolve() == HERE.parent:
        parser.error('Keep reruns in a separate work directory')
    tasks = {
        'field': field,
        'colour': field,
        'layers': layers,
        'axis': axis,
        'ring': ring,
        'rim': rim,
        'triangles': triangles,
        'perspective': perspective,
        'centres': centres,
        'spacing': spacing,
        'rear': rear,
        'later': later,
    }
    try:
        for folder in (args.work, args.work / args.study, args.work / 'inputs'):
            ensure_folder(folder, protected)
        args.work.mkdir(exist_ok=True, parents=True)
        with TemporaryDirectory(dir=args.work) as tmp:
            args.output = Path(tmp) / args.study
            tasks.get(args.study, widths)(args)
            save(args)
    except ModuleNotFoundError as exc:
        parser.exit(1, f'Package {exc.name} missing. See the requirements files in reproduction/.\n')
    except (SourceError, OSError, ValueError, BadZipFile) as exc:
        parser.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
