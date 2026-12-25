"""Keep a portable list of inputs, code and generated files for a completed run.

No absolute paths, login names or wall-clock dates are needed for comparison.
"""

import argparse
import hashlib
from importlib import metadata
import json
import os
from pathlib import Path
import platform

from sources import HERE, RECORDS, cache_file

ROOT = HERE.parent


def reading_folder(study):
    directory = 'rim' if study in ('triangles', 'spacing', 'perspective') else study
    if study == 'colour':
        directory = 'field'
    if directory not in (
        'field',
        'layers',
        'rim',
        'ring',
        'axis',
        'controls',
        'widths',
        'panel',
        'centres',
        'rear',
        'later',
    ):
        raise ValueError('Unrecognised study')
    return HERE / directory


def digest(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def packages():
    versions = dict(python=platform.python_version())
    for name in ('numpy', 'scipy', 'Pillow', 'PyMuPDF', 'opencv-python-headless'):
        try:
            versions[name] = metadata.version(name)
        except metadata.PackageNotFoundError:
            pass
    return versions


def contents(args):
    """List data dependencies by role. Programs are listed separately."""
    key = args.study
    readings, project, official, album = [], [], [], []
    if key in ('field', 'colour'):
        readings = ['anchors.csv', 'design.json']
        official = ['B', args.press, 'J']
        if key == 'colour':
            readings.append('colour.json')
        elif args.check:
            project.append('reproduction/field/expected.json')
    elif key in ('rim', 'triangles', 'spacing', 'perspective', 'layers'):
        readings = ['design.json', 'points.csv' if key == 'layers' else 'marks.csv']
        if key == 'spacing':
            readings.append('windows.csv')
            project += ['src/cockpit-damage.json', 'evidence/retrace/readings.json']
        if key not in ('triangles', 'perspective'):
            official = [args.press]
        spec = json.loads((args.readings / 'design.json').read_text(encoding='utf8'))
        cameras = (
            spec['training_photos']
            if key == 'layers'
            else spec['main']
            if key in ('triangles', 'spacing', 'perspective')
            else [k for k in spec['frames'] if k != 'C']
        )
        if args.originals:
            album = cameras
            if key == 'perspective' and args.check:
                project += [spec['frames'][k]['copy'] for k in cameras]
        elif key == 'layers':
            project += ['reproduction/layers/crops/' + k + '.png' for k in cameras]
        else:
            project += [spec['frames'][k]['copy'] for k in cameras]
        if args.traces:
            project += [
                'evidence/retrace/readings.json',
                'src/census-rims.json',
                'evidence/assembly/features.json',
            ]
    elif key == 'later':
        from rear.inputs import SOURCES

        readings = ['readings.csv', 'design.json']
        project += [
            'reproduction/photos.csv',
            'reproduction/rear/design.json',
            'reproduction/rear/points.csv',
            'src/cockpit-damage.json',
        ]
        files = list(json.loads((args.readings / 'design.json').read_text(encoding='utf8'))['frames'])
        if args.originals:
            album = files
        if not args.originals or args.check:
            project += ['reproduction/later/photos/' + v + '.png' for v in files]
        if args.check:
            project += list(SOURCES)
    elif key == 'rear':
        from rear.inputs import SOURCES

        readings = ['points.csv', 'design.json']
        spec = json.loads((args.readings / 'design.json').read_text(encoding='utf8'))
        files = spec['front'] + spec['rear']
        if args.originals:
            album = files
        else:
            project += ['reproduction/rear/photos/' + v + '.jpg' for v in files]
            project += ['reproduction/rear/photos/post-' + v + '.png' for v in spec['rear']]
            project.append('reproduction/photos.csv')
        if args.check:
            project += list(SOURCES)
            if args.readings.resolve() != reading_folder(key).resolve():
                project += ['reproduction/rear/points.csv', 'reproduction/rear/design.json']
    elif key == 'centres':
        official = ['C']
        project += [
            'project/centres.json',
            'reproduction/rim/centres-protocol.md',
            'reproduction/rim/design.json',
            'reproduction/rim/marks.csv',
            'reproduction/rim/windows.csv',
        ]
        spec = json.loads((HERE / 'rim' / 'design.json').read_text(encoding='utf8'))
        if args.check:
            project.append('read-centres.html')
        for k, f in spec['frames'].items():
            if k == 'C':
                continue
            if not args.originals or (args.check and k in spec['main']):
                project.append(f['copy'])
            if args.originals:
                album.append(k)
    elif key == 'ring':
        import ring

        official = list(ring.PHOTOS)
        project += [p for p in ring.FILES if p.endswith(('.csv', '.json', '.png'))]
        if args.check:
            project += ['reproduction/ring-results.sha256']
        if args.originals:
            official.append('X16')
            album = ['N087', 'N088']
        if not args.originals or args.check:
            project += ['evidence/' + s for s in ring.CROPS]
    elif key in ('panel', 'controls', 'widths', 'axis'):
        if key in ('widths', 'panel'):
            from widths.inputs import PANEL_INPUTS

            project += [name + '.json' for name in PANEL_INPUTS]
            if args.check:
                project += ['evidence/retrace/shapes.csv', 'evidence/known-damage/mh17-widths.csv']
        if key in ('widths', 'controls'):
            official = ['NASA', 'AGARD']
            project += ['reproduction/widths/plates.csv']
        elif key == 'axis':
            official = ['NASA']
            if args.traces and args.check:
                project.append('evidence/known-damage/holes.csv')
        if key in ('widths', 'controls') or args.traces:
            project += [
                'reproduction/widths/' + f
                for f in ('blocks.csv', 'tiles.json', 'readings/readerC.json', 'readings/readerD.json')
            ]
    source_hashes = {k: RECORDS[k]['sha256'] for k in official}
    if official:
        project.append('reproduction/sources.json')
    if album:
        from photos import catalogue

        photos = catalogue()
        source_hashes.update({k: photos[k]['original_sha256'] for k in album})
        project.append('reproduction/photos.csv')
    for name in project:
        if Path(name).is_absolute() or '..' in Path(name).parts:
            raise ValueError('Invalid relative input path')
    return dict(
        source_sha256=source_hashes,
        readings_sha256={p: digest(args.readings / p) for p in readings},
        files_sha256={p: digest(ROOT / p) for p in sorted(project)},
    )


def ensure_folder(path, protected):
    if path.is_symlink() or any(path.resolve().is_relative_to(p.resolve()) for p in protected):
        raise ValueError('Use a separate work directory without links to the source tree.')
    if path.exists() and not path.is_dir():
        raise ValueError(f'{path} must be a directory.')


def save(args):
    """Commit complete, checked results. Leave unrelated files in place."""
    base = args.output
    dest = args.work / args.study
    generated = {
        p.relative_to(base).as_posix(): digest(p) for p in sorted(base.rglob('*')) if p.is_file()
    }
    if not generated:
        raise ValueError('No result files')
    programs = list(HERE.rglob('*.py'))
    if args.study == 'ring':
        import ring

        programs.extend(ROOT / path for path in ring.FILES if path.endswith('.py'))
    result = dict(
        schema=1,
        study=args.study,
        checked=args.check,
        compare_traces=args.traces,
        camera_files=bool(args.originals),
        allow_downloads=args.fetch,
        cache_only=args.cache_only,
        custom_readings=args.readings.resolve() != reading_folder(args.study).resolve(),
        versions=packages(),
        **contents(args),
        program_set_sha256={p.relative_to(ROOT).as_posix(): digest(p) for p in sorted(programs)},
        results_sha256=generated,
    )
    (base / 'run.json').write_text(json.dumps(result, indent=2, sort_keys=True) + '\n', encoding='utf8')
    names = [*generated, 'run.json']
    dest.mkdir(parents=True, exist_ok=True)
    for name in names:
        to = dest / name
        if (
            not to.resolve().is_relative_to(dest.resolve())
            or to.is_symlink()
            or any(p.is_symlink() for p in to.parents if p.is_relative_to(dest))
        ):
            raise ValueError(f'Output path leaves the run folder at {name}')
        if to.exists() and not to.is_file():
            raise ValueError(f'Output file blocked by a directory at {name}')
    for name in names:
        to = dest / name
        to.parent.mkdir(exist_ok=True, parents=True)
        os.replace(base / name, to)
    print('Wrote', len(generated), 'results and run.json to', dest.resolve())


def verify(path, project=False, readings=None, cache=None, originals=None):
    data = json.loads(path.read_text(encoding='utf8'))
    if data.get('schema') != 1 or not data.get('results_sha256'):
        raise ValueError('Unrecognised or empty run record')
    tasks = [(path.parent, 'results_sha256')]
    if project:
        tasks.extend([(ROOT, 'program_set_sha256'), (ROOT, 'files_sha256')])
    if project or readings is not None:
        default = reading_folder(data['study'])
        if data.get('custom_readings') and readings is None:
            raise ValueError('Supply the custom reading folder with --readings')
        tasks.append((readings or default, 'readings_sha256'))
    n = 0
    for base, group in tasks:
        for name, wanted in data[group].items():
            candidate = base / name
            if (
                Path(name).is_absolute()
                or '..' in Path(name).parts
                or not candidate.resolve().is_relative_to(base.resolve())
            ):
                raise ValueError('Invalid path in run record')
            if not candidate.is_file() or digest(candidate) != wanted:
                raise ValueError('Missing or changed file ' + name)
            n += 1
    # The catalogue checks the identity of a cited source. The optional cache
    # and album checks below examine the source bytes themselves.
    if project or cache is not None or originals:
        from photos import catalogue, originals as read_originals

        album = {}
        for key, wanted in data['source_sha256'].items():
            if key in RECORDS:
                rec = RECORDS[key]
                if wanted != rec['sha256']:
                    raise ValueError('Inconsistent source reference ' + key)
                if cache is not None:
                    source = cache_file(key, cache)
                elif (
                    project and not (data['allow_downloads'] or data['cache_only']) and rec.get('local')
                ):
                    source = ROOT / rec['local']
                    if not source.exists():
                        continue
                else:
                    continue
                if not source.is_file() or digest(source) != wanted:
                    raise ValueError('Missing or changed source ' + key)
                n += 1
            else:
                if not album:
                    available = catalogue()
                if key not in available or available[key]['original_sha256'] != wanted:
                    raise ValueError('Inconsistent camera file reference ' + key)
                album[key] = available[key]
        if originals and album:
            for _ in read_originals(originals, album):
                n += 1
    return n


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Check a saved run against its list of SHA-256 hashes')
    parser.add_argument('records', type=Path, nargs='+')
    parser.add_argument(
        '--project',
        action='store_true',
        help='Also check programs, supplied readings, named project inputs and source references',
    )
    parser.add_argument('--readings', type=Path, help='Verify the readings in a specific folder')
    parser.add_argument(
        '--cache', type=Path, help='Require the registered images and documents in this input cache'
    )
    parser.add_argument(
        '--originals',
        type=Path,
        nargs='+',
        help='Verify original album images used in a camera-file run',
    )
    args = parser.parse_args()
    try:
        for record in args.records:
            print(
                'Verified',
                verify(record, args.project, args.readings, args.cache, args.originals),
                'files for',
                record,
            )
    except (OSError, KeyError, ValueError) as exc:
        parser.exit(1, str(exc) + '\n')
