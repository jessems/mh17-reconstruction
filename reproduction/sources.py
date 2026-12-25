"""Read only named, hash-verified inputs. No network access unless requested."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import tempfile
import urllib.request
from urllib.parse import urlsplit

HERE = Path(__file__).resolve().parent
RECORDS = json.loads((HERE / 'sources.json').read_text(encoding='utf8'))


class SourceError(ValueError):
    """A public input is unavailable or differs from the registered file."""


def check(key: str, path: Path) -> Path:
    rec = RECORDS[key]
    with path.open('rb') as file:
        got = hashlib.file_digest(file, 'sha256').hexdigest()
    if got != rec['sha256'] or path.stat().st_size != rec['bytes']:
        raise SourceError(f'{key} differs at {path}. Received {got}, expected {rec["sha256"]}.')
    return path


class SecureRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if urlsplit(newurl).scheme != 'https':
            raise SourceError('Source redirected away from HTTPS')
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def download(url, dest, size):
    if urlsplit(url).scheme != 'https':
        raise SourceError('Expected an HTTPS source')
    opener = urllib.request.build_opener(SecureRedirect())
    req = urllib.request.Request(url, headers={'User-Agent': 'MH17-photo-reproduction/1.0'})
    with opener.open(req, timeout=60) as response, dest.open('wb') as file:
        while chunk := response.read(128 * 1024):
            file.write(chunk)
            if file.tell() > size:
                raise SourceError(f'File exceeds expected size of {size} bytes')


def extract(path, dest, rec):
    import pymupdf

    with pymupdf.open(path, filetype='pdf') as doc:
        page = doc[rec['pdfPage'] - 1]
        if rec['xref'] not in [row[0] for row in page.get_images()]:
            raise SourceError('Expected PDF image missing from the stated page')
        dest.write_bytes(doc.xref_stream_raw(rec['xref']))


def cache_file(key: str, cache: Path) -> Path:
    return cache / (key + ('.jpg' if 'dimensions' in RECORDS[key] else '.pdf'))


def obtain(key: str, cache: Path, *, fetch=False, project=None) -> Path:
    """Use a local file, a cached source or an explicit download, in that order."""
    rec = RECORDS[key]
    if project is not None and rec.get('local'):
        local = project / rec['local']
        if local.exists():
            return check(key, local)
    path = cache_file(key, cache)
    if path.exists():
        return check(key, path)
    if rec.get('parent'):
        parent = obtain(rec['parent'], cache, fetch=fetch, project=project)
    elif not fetch:
        raise SourceError(
            f'Need {path}. Supply the registered bytes or use --fetch. See sources.json for {key}.'
        )
    cache.mkdir(parents=True, exist_ok=True)
    errors = []
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        temp = Path(tmp) / path.name
        if rec.get('parent'):
            extract(parent, temp, rec)
            check(key, temp)
        else:
            for url in rec['urls']:
                try:
                    print(f'Fetching {key} from {urlsplit(url).hostname}', flush=True)
                    download(url, temp, rec['bytes'])
                    check(key, temp)
                    break
                except (OSError, SourceError) as exc:
                    errors.append(f'{url}\n{exc}')
            else:
                raise SourceError(f'No matching download for {key}. ' + '\n'.join(errors))
        os.replace(temp, path)
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('keys', nargs='+', choices=list(RECORDS))
    parser.add_argument('--cache', type=Path, default=Path('rerun/inputs'))
    parser.add_argument(
        '--fetch', action='store_true', help='Retrieve missing public sources over HTTPS'
    )
    parser.add_argument('--project', type=Path, help='Allow existing project copies as inputs')
    args = parser.parse_args()
    for key in args.keys:
        try:
            path = obtain(key, args.cache, fetch=args.fetch, project=args.project)
        except (SourceError, OSError) as exc:
            parser.exit(1, f'{key} failed. {exc}\n')
        print(f'{key}  {RECORDS[key]["sha256"]}  {path}')


if __name__ == '__main__':
    main()
