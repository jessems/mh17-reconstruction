"""Verify the unpacked research kit or project against its file list.

Uses only standard Python 3.11. Extra local notes, outputs and caches are ignored.
For an independent check compare the ZIP hash with the separate SHA256SUMS.txt.
"""

from argparse import ArgumentParser
from hashlib import file_digest
from pathlib import Path
import re


def verify(root):
    root = root.resolve()
    files = set()
    manifest = root / 'SHA256SUMS.txt'
    if not manifest.is_file() or manifest.is_symlink():
        raise ValueError('No regular SHA256SUMS.txt in this folder. Use the root of an extracted ZIP.')
    for line in manifest.read_text(encoding='utf-8').splitlines():
        match = re.fullmatch(r'([a-f0-9]{64})  (.+)', line)
        if not match:
            raise ValueError('Malformed checksum line')
        expected, name = match.groups()
        path = root / name
        if (
            name in files
            or Path(name).is_absolute()
            or '..' in Path(name).parts
            or name != Path(name).as_posix()
            or '\\' in name
            or ':' in name
            or not path.resolve().is_relative_to(root)
            or path.resolve() != path
        ):
            raise ValueError(f'Invalid or repeated path {name}')
        files.add(name)
        if not path.is_file():
            raise ValueError(f'Missing file {name}')
        with path.open('rb') as stream:
            if file_digest(stream, 'sha256').hexdigest() != expected:
                raise ValueError(f'File differs at {name}')
    if not files:
        raise ValueError('The checksum list is empty')
    return len(files)


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('folder', type=Path, nargs='?', default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    try:
        print('Verified', verify(args.folder), 'files in', args.folder.resolve())
    except (OSError, ValueError) as err:
        parser.exit(1, f'{err}\n')
