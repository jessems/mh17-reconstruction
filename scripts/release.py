"""Build checked, offline ZIPs in releases/ using Python 3.11.

Run node scripts/hub.mjs first. The kit uses the same story, file register and
analysis programs as the full project. It omits the large standalone viewers.
"""

import argparse
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from urllib.parse import unquote
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'reproduction'))
import ring
from sources import RECORDS
from widths.inputs import PANEL_INPUTS

TOP = {'.md', '.csv', '.glb', '.png', '.html', '.json'}
FOLDERS = ('project', 'assets', 'evidence', 'scripts', 'src', 'reproduction')
IGNORE = {'__pycache__', 'node_modules', 'rerun', 'releases', 'research', 'venv'}
BUNDLES = {'kit': 'MH17-research-kit', 'full': 'MH17-project'}
LINK = re.compile(r'(!?)\[((?:[^\[\]]|\[[^\]]*\])*)\]\(((?:[^()\s]|\([^()]*\))+)\)')


def content(name):
    return (ROOT / name).read_text(encoding='utf8')


def files_under(folder):
    for base, sub, files in os.walk(ROOT / folder):
        sub[:] = [d for d in sub if d not in IGNORE and not d.startswith('.')]
        for d in sub:
            if (Path(base) / d).is_symlink():
                raise ValueError('Unexpected linked directory in ' + folder)
        for f in files:
            if f.startswith('.') or f.endswith(('~', '.pyc', '.pyo', '.bak', '.tmp')):
                continue
            yield (Path(base) / f).relative_to(ROOT).as_posix()


def project():
    files = {'.gitignore', '.nojekyll', 'LICENSE'}
    if (ROOT / 'overview.pdf').is_file():
        files.add('overview.pdf')
    files.update(
        p.name for p in ROOT.iterdir() if p.is_file() and not p.name.startswith('.') and p.suffix in TOP
    )
    for folder in FOLDERS:
        files.update(files_under(folder))
    return files


def kit():
    files = {
        'LICENSE',
        'project/fonts/GUST-FONT-LICENSE.txt',
        'project/fonts/OFL-Lato.txt',
        'scripts/release-checks.py',
        'index.html',
        'read-centres.html',
        'overview.html',
        'project/centres.json',
        'project/replications.json',
        'project/preview.png',
        'project/studies.json',
        'project/story.json',
        'evidence/axis-check/masks.json',
        'evidence/perspective-check/envelopes.json',
        'evidence/perspective-check/certificates.json',
    }
    if (ROOT / 'overview.pdf').is_file():
        files.add('overview.pdf')
    files.update(files_under('reproduction'))
    files.update(
        (
            'src/census-panel.txt',
            'src/cockpit-damage.json',
            'src/behind.json',
            'evidence/rear-check/cameras.json',
            'evidence/rear-slot/pixels.json',
            'evidence/rear-check/maps.json',
        )
    )
    files.update(files_under('evidence/later-check'))
    files.update(f for f in files_under('evidence/centre-check') if f.endswith('.json'))
    files.update(ring.INPUTS)
    files.update(p + '.json' for p in PANEL_INPUTS)
    files.update(RECORDS[k]['local'] for k in ('B', 'C', 'C-web', 'J'))
    for frame in json.loads(content('reproduction/rim/design.json'))['frames'].values():
        if frame.get('copy'):
            files.add(frame['copy'])
    # Include the tables and illustrated notes. External viewers remain optional.
    files.update(f for f in files_under('evidence') if f.endswith('.csv'))
    for path in ROOT.glob('*.md'):
        files.add(path.name)
        for image, _, href in LINK.findall(content(path)):
            if image and not href.startswith(('https:', 'http:')):
                files.add(unquote(href.split('#')[0]))
    files.update(t['table'] for t in json.loads(content('project/replications.json')))
    return files


def portable_note(name, files):
    text = content('scripts/KIT.md' if name == 'README.md' else name)

    def adapt(match):
        _, label, href = match.groups()
        if href.startswith(('https:', 'http:', 'mailto:', '#')) or unquote(href.split('#')[0]) in files:
            return match[0]
        return label

    return LINK.sub(adapt, text).encode('utf8')


def portable_index(files):
    text = content('index.html')
    marker = 'const localFiles = null'
    if text.count(marker) != 1:
        raise ValueError('Rebuild index.html with node scripts/hub.mjs first')
    data = json.dumps(sorted(files), ensure_ascii=True, separators=(',', ':')).replace('<', r'\u003c')
    return text.replace(marker, 'const localFiles = new Set(' + data + ')').encode('utf8')


def add(archive, name, stream):
    # Fixed dates and file modes keep host metadata out of the archive.
    info = ZipInfo(name)
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    info.compress_type = ZIP_DEFLATED
    sha = hashlib.sha256()
    with archive.open(info, 'w') as member:
        while chunk := stream.read(256 * 1024):
            member.write(chunk)
            sha.update(chunk)
    return sha.hexdigest()


def build(path, kind):
    files = kit() if kind == 'kit' else project()
    prefix = BUNDLES[kind] + '/'
    if len({f.casefold() for f in files}) != len(files):
        raise ValueError('Two bundle paths differ only by case')
    hashes = []
    with ZipFile(path, 'x') as archive:
        for name in sorted(files):
            source = ROOT / name
            if (
                not source.is_file()
                or not source.resolve().is_relative_to(ROOT)
                or source.resolve() != source
                or name != source.relative_to(ROOT).as_posix()
                or any(s in name for s in ('\\', '\r', '\n', ':'))
            ):
                raise ValueError('Invalid bundle member ' + name)
            if kind == 'kit' and name == 'index.html':
                stream = io.BytesIO(portable_index(files))
            elif kind == 'kit' and name.endswith('.md') and '/' not in name:
                stream = io.BytesIO(portable_note(name, files))
            else:
                stream = source.open('rb')
            with stream:
                digest = add(archive, prefix + name, stream)
            hashes.append(f'{digest}  {name}\n')
        add(archive, prefix + 'SHA256SUMS.txt', io.BytesIO(''.join(hashes).encode('utf8')))
    with ZipFile(path) as archive:
        if archive.testzip() is not None:
            raise ValueError('A ZIP member failed its CRC check')
    print(path.name, len(files), 'files,', f'{path.stat().st_size / 1e6:.1f} MB', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'releases')
    parser.add_argument('--only', choices=BUNDLES)
    args = parser.parse_args()
    dest = args.out
    if (
        dest.is_symlink()
        or dest.resolve() == ROOT
        or any(dest.resolve().is_relative_to(ROOT / p) for p in FOLDERS)
    ):
        parser.error('Use releases/ or a separate directory outside the project.')
    dest.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=dest) as scratch:
        made = []
        sums = []
        for key, stem in BUNDLES.items():
            name = stem + '.zip'
            path = dest / name
            if not args.only or args.only == key:
                path = Path(scratch) / name
                build(path, key)
                made.append(path)
            if path.is_file():
                with path.open('rb') as file:
                    sha = hashlib.file_digest(file, 'sha256').hexdigest()
                sums.append(f'{sha}  {name}\n')
        manifest = Path(scratch) / 'SHA256SUMS.txt'
        manifest.write_bytes(''.join(sums).encode('utf8'))
        for path in [*made, manifest]:
            os.replace(path, dest / path.name)


if __name__ == '__main__':
    main()
