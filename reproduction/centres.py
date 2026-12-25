"""Build or check the unlabeled reading exercise, or decode a reader CSV.

The standalone page has no reference readings or image-to-landmark key. The
earlier readings guided *selection* of the windows. This is a repeat-reading
exercise on familiar photographs, not an independent sample of damage.
"""

from argparse import ArgumentParser
from base64 import b64encode, b64decode
from collections import Counter
import csv
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from io import BytesIO
import json
from math import hypot
import os
from pathlib import Path
from random import Random
import re
from shutil import copyfile
from statistics import median
from tempfile import TemporaryDirectory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
RIM = HERE / 'rim'
WINDOWS = RIM / 'windows.csv'
TILES = ROOT / 'project' / 'centres.json'
ORIGINAL = RIM / 'marks.csv'
DESIGN = RIM / 'design.json'
SCHEDULE_SEED = 17072014
REPEATED = ('r3', 's1', 'l1')
COLUMNS = ['tile', 'rgb_sha256', 'state', 'x', 'y']


def rows(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def csv_file(path, data):
    with path.open('w', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, list(data[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def design():
    return json.loads(DESIGN.read_text(encoding='utf8'))


def planned():
    spec = design()
    random = Random(SCHEDULE_SEED)
    originals = {(r['view'], r['id']): r for r in rows(ORIGINAL) if r['view'] in spec['main']}
    repeated = [k for k in originals if k[1] in REPEATED]
    order = list(originals) + repeated
    for _ in range(10000):
        random.shuffle(order)
        if all(len(order) - 1 - order[::-1].index(k) - order.index(k) >= 12 for k in repeated):
            break
    else:
        raise ValueError('Could not separate repeated crops')
    offsets = {}
    for i, (view, mark) in enumerate(order, 1):
        source = originals[view, mark]
        w = 80 if view == 'J007' else 64
        r = w // 8
        repeat = (view, mark) in offsets
        while True:
            dx, dy = random.randint(-r, r), random.randint(-r, r)
            if not repeat:
                break
            u, v = offsets[view, mark]
            if hypot(u - dx, v - dy) >= r:
                break
        offsets[view, mark] = (dx, dy)
        yield dict(
            tile=f'T{i:02d}',
            view=view,
            mark=mark,
            left=round(float(source['x'])) - w // 2 + dx,
            top=round(float(source['y'])) - w // 2 + dy,
            side=w,
            repeat=int(repeat),
        )


def crops():
    from PIL import Image

    spec = design()
    images = {}
    for v in spec['main']:
        frame = spec['frames'][v]
        with Image.open(ROOT / frame['copy']) as f:
            img = f.convert('RGB')
        if sha256(img.tobytes()).hexdigest() != frame['rgb_sha256']:
            raise ValueError('Different source pixels in ' + v)
        images[v] = img
    for row in planned():
        x, y, w = row['left'], row['top'], row['side']
        image = images[row['view']]
        if min(x, y) < 0 or x + w > image.width or y + w > image.height:
            raise ValueError('Window outside crop')
        region = image.crop((x, y, x + w, y + w))
        row['rgb_sha256'] = sha256(region.tobytes()).hexdigest()
        yield row, region


def build():
    key = []
    tiles = []
    for row, crop in crops():
        buf = BytesIO()
        crop.save(buf, format='PNG')
        key.append(row)
        tiles.append(
            dict(
                tile=row['tile'],
                side=row['side'],
                rgb_sha256=row['rgb_sha256'],
                png=b64encode(buf.getvalue()).decode('ascii'),
            )
        )
    csv_file(WINDOWS, key)
    TILES.write_text(json.dumps(tiles, separators=(',', ':')) + '\n', encoding='utf8')
    print(
        'Wrote the tile key and',
        len(tiles),
        'anonymous crops. Run node scripts/hub.mjs to rebuild the page.',
    )


def verify():
    from PIL import Image

    key = rows(WINDOWS)
    payload = json.loads(TILES.read_text(encoding='utf8'))
    html = (ROOT / 'read-centres.html').read_text(encoding='utf8')
    match = re.search(r'const tiles=(\[.*?\])\n', html)
    if not match or json.loads(match[1]) != payload:
        raise ValueError('Rebuild read-centres.html')
    if len(key) != 48 or len(set(t['rgb_sha256'] for t in payload)) != 48:
        raise ValueError('Unexpected tile count or repetition')
    for row, tile, (expected, image) in zip(key, payload, crops(), strict=True):
        if {k: str(v) for k, v in expected.items()} != row:
            raise ValueError('Changed key at ' + row['tile'])
        if set(tile) != {'tile', 'rgb_sha256', 'side', 'png'} or any(
            tile[k] != expected[k] for k in ('tile', 'rgb_sha256', 'side')
        ):
            raise ValueError('Changed tile metadata')
        with Image.open(BytesIO(b64decode(tile['png'], validate=True))) as supplied:
            if supplied.size != image.size or supplied.convert('RGB').tobytes() != image.tobytes():
                raise ValueError('Different tile pixels at ' + row['tile'])
    print('Verified all 48 displayed crops against native pixels and the recorded selection procedure.')


def coordinate(text, side):
    n = Decimal(text)
    if not n.is_finite() or not 0 <= n <= side - 1 or n * 4 != int(n * 4):
        raise ValueError('Coordinates must be inside the crop in quarter-pixel steps')
    return float(n)


def decode(data, windows):
    if len(data) != len(windows) or len(data) != 48:
        raise ValueError('Expected all 48 tile rows, including any skipped ones')
    results = []
    for rec, win in zip(data, windows, strict=True):
        if list(rec) != COLUMNS or any(rec[k] != win[k] for k in ('tile', 'rgb_sha256')):
            raise ValueError('Tile order or file identity changed at ' + win['tile'])
        state = rec['state']
        if state not in ('read', 'uncertain', 'skip', 'empty'):
            raise ValueError('Unknown reading state')
        x = y = None
        if state in ('read', 'uncertain'):
            x = coordinate(rec['x'], int(win['side'])) + int(win['left'])
            y = coordinate(rec['y'], int(win['side'])) + int(win['top'])
        elif rec['x'] or rec['y']:
            raise ValueError('Unmeasured site has coordinates')
        results.append(
            dict(
                tile=win['tile'],
                view=win['view'],
                mark=win['mark'],
                repeat=int(win['repeat']),
                state=state,
                x=x,
                y=y,
            )
        )
    return results


def readings(path, out, strict=False, *, verbose=True):
    if out.exists() or out.is_symlink():
        raise ValueError('Use a fresh output folder')
    data = decode(rows(path), rows(WINDOWS))
    first = {(r['view'], r['mark']): r for r in data if not r['repeat']}
    later = {(r['view'], r['mark']): r for r in data if r['repeat']}
    if len(first) != 39 or len(later) != 9 or not later.keys() <= first.keys():
        raise ValueError('Unexpected reading schedule')
    original = rows(ORIGINAL)
    changes = []
    repeats = []

    def distance(p, q):
        if p['x'] is None or q['x'] is None:
            return ''
        return round(hypot(p['x'] - float(q['x']), p['y'] - float(q['y'])), 6)

    for key, b in later.items():
        a = first[key]
        repeats.append(
            dict(
                view=b['view'],
                mark=b['mark'],
                first=a['tile'],
                second=b['tile'],
                first_state=a['state'],
                second_state=b['state'],
                difference_px=distance(a, b),
            )
        )
    for r in original:
        k = (r['view'], r['id'])
        if k not in first:
            continue
        obs = first[k]
        changes.append(dict(**obs, earlier_x=r['x'], earlier_y=r['y'], difference_px=distance(obs, r)))
        r['x'], r['y'] = obs['x'], obs['y']
    if len(changes) != 39:
        raise ValueError('Missing first readings')
    blocked = [r['tile'] for r in changes if r['x'] is None or (strict and r['state'] == 'uncertain')]
    out.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=out.parent) as temp:
        base = Path(temp) / 'results'
        base.mkdir()
        copyfile(path, base / 'session.csv')
        csv_file(base / 'readings.csv', data)
        csv_file(base / 'changes.csv', changes)
        csv_file(base / 'repeats.csv', repeats)
        if not blocked:
            copyfile(DESIGN, base / 'design.json')
            copyfile(WINDOWS, base / 'windows.csv')
            csv_file(base / 'marks.csv', original)
        meta = dict(
            schema=1,
            primary_states=Counter(x['state'] for x in first.values()),
            strict=strict,
            missing=blocked,
            selection_seed=SCHEDULE_SEED,
            source_sha256={f.name: digest(f) for f in (ORIGINAL, DESIGN, WINDOWS, Path(__file__))},
            files_sha256={f.name: digest(f) for f in base.iterdir()},
        )
        (base / 'reading.json').write_text(
            json.dumps(meta, indent=2, sort_keys=True) + '\n', encoding='utf8'
        )
        os.rename(base, out)
    if not verbose:
        return not blocked
    print('First readings', dict(meta['primary_states']))
    for label, table in [('Repeat differences', repeats), ('Changes from supplied readings', changes)]:
        d = [r['difference_px'] for r in table if r['difference_px'] != '']
        print(label, len(d), f'median {median(d):.2f} px' if d else '')
    if blocked:
        print('No fit prepared. Review the first readings at', ', '.join(blocked) + '.')
        print('Saved the incomplete observations. Repeat tiles never replace missing positions.')
    else:
        for study in ('perspective', 'spacing'):
            print('Run python reproduction/run.py', study, '--check --readings', out, '--work my-test')
    return not blocked


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        '--build', action='store_true', help='Regenerate the window key and anonymous tile data'
    )
    group.add_argument(
        '--verify', action='store_true', help='Check the HTML exercise against the source photos'
    )
    parser.add_argument('file', type=Path, nargs='?')
    parser.add_argument('--out', type=Path, default=Path('my-marks'))
    parser.add_argument(
        '--strict', action='store_true', help='Require a confident reading for every primary tile'
    )
    args = parser.parse_args()
    try:
        if args.file and (args.build or args.verify):
            parser.error('Read the file separately from --build and --verify')
        if args.build:
            build()
        elif args.verify:
            verify()
        elif args.file:
            if not readings(args.file, args.out, args.strict):
                raise SystemExit(1)
        else:
            parser.error('Supply a CSV, --verify or --build')
    except (ValueError, TypeError, KeyError, InvalidOperation, OSError) as exc:
        parser.exit(2, str(exc) + '\n')
