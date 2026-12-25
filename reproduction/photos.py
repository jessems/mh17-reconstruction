"""Identify Jeroen Akkermans photographs by content, irrespective of name/order.

Reads local files or ZIPs supplied by the reader. No requests to Flickr.
Handles at most one camera file in memory. Never unpacks source filenames.
"""

from __future__ import annotations

import argparse
from collections import Counter
from contextlib import ExitStack
import csv
from hashlib import sha256
import io
from pathlib import Path
from tempfile import TemporaryDirectory
import zipfile

HERE = Path(__file__).resolve().parent


def catalogue():
    with (HERE / 'photos.csv').open(encoding='utf8') as file:
        rows = list(csv.DictReader(file))
    for field in ('id', 'flickr_id', 'original_sha256', 'analysis_path'):
        if len(rows) != 311 or len({r[field] for r in rows}) != 311:
            raise ValueError(f'Expected 311 distinct {field} values')
    for row in rows:
        for field in ('member', 'analysis_path'):
            name = Path(row[field])
            if name.is_absolute() or '..' in name.parts:
                raise ValueError(f'Unsafe path in photos.csv, {field}')
    return {r['id']: r for r in rows}


def select(table, ids):
    if not ids:
        return table
    selected = set(ids)
    if unknown := selected - table.keys():
        raise ValueError('Unknown photographic IDs ' + ', '.join(sorted(unknown)))
    return {k: r for k, r in table.items() if k in selected}


def candidates(inputs, sizes):
    for arg in inputs:
        if not arg.exists():
            raise FileNotFoundError(arg)
        files = sorted(arg.rglob('*')) if arg.is_dir() else [arg]
        for path in files:
            if not path.is_file():
                continue
            if path.stat().st_size in sizes:
                with path.open('rb') as stream:
                    yield stream
            if path.suffix.lower() != '.zip' and not zipfile.is_zipfile(path):
                continue
            with zipfile.ZipFile(path) as archive:
                for info in archive.infolist():
                    if info.file_size in sizes and not info.is_dir():
                        with archive.open(info) as stream:
                            yield stream


def originals(inputs, selected):
    expected = {r['original_sha256']: r for r in selected.values()}
    sizes = {int(r['original_bytes']) for r in selected.values()}
    limit = max(sizes)
    for stream in candidates(inputs, sizes):
        data = stream.read(limit + 1)
        digest = sha256(data).hexdigest()
        if digest not in expected:
            continue
        row = expected.pop(digest)
        if len(data) != int(row['original_bytes']):
            raise ValueError('Wrong length for ' + row['id'])
        yield row, data
        del data
        if not expected:
            return
    if expected:
        ids = ' '.join(sorted(row['id'] for row in expected.values()))
        raise ValueError(
            f'Missing {len(expected)} exact original(s) for {ids}. See photos.csv for the public pages.'
        )


def reduced(row, data):
    from PIL import Image, ImageOps

    with Image.open(io.BytesIO(data)) as original:
        profile = original.info.get('icc_profile')
        if original.size != (int(row['width']), int(row['height'])):
            raise ValueError('Wrong original dimensions at ' + row['id'])
        ImageOps.exif_transpose(original, in_place=True)
        w, h = original.size
        factor = min(1.0, 1024 / max(w, h))
        size = round(w * factor), round(h * factor)
        if size != (int(row['analysis_width']), int(row['analysis_height'])):
            raise ValueError('Wrong orientation at ' + row['id'])
        out = io.BytesIO()
        work = original if original.mode == 'RGB' else original.convert('RGB')
        small = work.resize(size, Image.Resampling.LANCZOS)
        small.save(out, 'JPEG', quality=95, subsampling=0, icc_profile=profile)
    encoded = out.getvalue()
    if sha256(encoded).hexdigest() != row['analysis_sha256']:
        raise ValueError(
            f'Original verified for {row["id"]}, derived JPEG differs. Check Pillow and JPEG versions.'
        )
    return encoded


def write_csv(path, rows):
    with path.open('w', encoding='utf8', newline='') as file:
        writer = csv.DictWriter(file, list(rows[0]), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


def prepare(inputs, selected, target, shrink):
    """Use new, explicitly labelled working ZIPs. Preserve every matched JPEG byte."""
    if target.exists():
        raise ValueError(f'{target} exists. Select a fresh --out or use --verify-only.')
    # Avoid searching a partially built output below an input directory.
    if any(path.is_dir() and target.resolve().is_relative_to(path.resolve()) for path in inputs):
        raise ValueError('Place the working directory outside the input folder.')
    target.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=target.parent) as scratch:
        base = Path(scratch) / 'flickr'
        (base / 'reserve').mkdir(parents=True)
        archives = {}
        with ExitStack() as stack:
            for row, data in originals(inputs, selected):
                album = row['album']
                if album not in archives:
                    path = base / 'reserve' / (album + '-verified-members.zip')
                    archives[album] = stack.enter_context(
                        zipfile.ZipFile(path, 'x', compression=zipfile.ZIP_STORED)
                    )
                archives[album].writestr(row['member'], data)
                if shrink:
                    copy = base / row['analysis_path']
                    copy.parent.mkdir(parents=True, exist_ok=True)
                    copy.write_bytes(reduced(row, data))
                del data
        listing = []
        for album, archive in archives.items():
            path = Path(archive.filename)
            with path.open('rb') as inp:
                import hashlib

                digest = hashlib.file_digest(inp, 'sha256').hexdigest()
            listing.append(
                dict(
                    album=album,
                    reserve_path=path.relative_to(base).as_posix(),
                    bytes=path.stat().st_size,
                    sha256=digest,
                    images=len(archive.infolist()),
                )
            )
        write_csv(base / 'archives.csv', listing)
        write_csv(base / 'photos.csv', list(selected.values()))
        base.rename(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('inputs', type=Path, nargs='*', help='Local JPEG, ZIP or directory, any order')
    parser.add_argument(
        '--ids',
        type=lambda s: s.split(','),
        help='Comma separated, e.g. J007,J012,J015. Default all 311.',
    )
    parser.add_argument('--out', type=Path, default=Path('research/flickr'))
    parser.add_argument(
        '--reduced', action='store_true', help='Also recreate and verify the 1024 px working copies'
    )
    parser.add_argument(
        '--verify-only', action='store_true', help='Verify exact matches without writing anything'
    )
    parser.add_argument(
        '--list', action='store_true', help='Print the public pages and original checksums'
    )
    args = parser.parse_args()
    try:
        selected = select(catalogue(), args.ids)
        if args.list:
            for id_, r in selected.items():
                print(id_, r['url'], r['original_sha256'])
            return
        if not args.inputs:
            parser.error('Supply local files or use --list')
        if args.verify_only:
            for row, data in originals(args.inputs, selected):
                if args.reduced:
                    reduced(row, data)
                del data
        else:
            prepare(args.inputs, selected, args.out, args.reduced)
        print(
            'Verified',
            len(selected),
            'originals' + (' and their 1024 px copies' if args.reduced else ''),
        )
        print(dict(Counter(r['album'] for r in selected.values())))
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        parser.exit(1, f'{exc}\n')


if __name__ == '__main__':
    main()
