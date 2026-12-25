"""Offline tests of acquisition, file integrity and output isolation.

Run with python -m unittest discover -s reproduction/tests from the project root.
The fixtures are synthetic. There are no downloads or large image decodes.
"""

import contextlib
from hashlib import sha256
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))

import photos
import record
import sources
import verify_bundle


def digest(data):
    return sha256(data).hexdigest()


class Fixture(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.cache = self.root / 'inputs'


class Albums(Fixture):
    def test_duplicate_renamed_and_repacked_files(self):
        data = {'a': b'heard', 'b': b'river'}
        table = {
            k: dict(id=k, original_bytes=len(v), original_sha256=digest(v)) for k, v in data.items()
        }
        loose = self.root / 'strange.name'
        loose.write_bytes(b'heard')
        with ZipFile(self.root / 'random.zip', 'x') as z:
            z.writestr('a.jpg', b'wrong')
            z.writestr('again.jpg', b'heard')
            z.writestr('../b.jpg', b'river')
        found = [(row['id'], raw) for row, raw in photos.originals([loose, self.root], table)]
        self.assertCountEqual(found, list(data.items()))
        self.assertFalse((self.root.parent / 'b.jpg').exists())
        with self.assertRaisesRegex(ValueError, 'Missing 1 exact original'):
            list(photos.originals([loose], table))

    def test_catalogue_and_selection(self):
        rows = photos.catalogue()
        self.assertEqual(len(rows), 311)
        self.assertEqual(set(photos.select(rows, ['J007', 'J012', 'J015'])), {'J007', 'J012', 'J015'})
        with self.assertRaisesRegex(ValueError, 'Unknown photographic'):
            photos.select(rows, ['unknown'])


class Sources(Fixture):
    def test_cache_mismatch_never_redownloads(self):
        self.cache.mkdir()
        fake = self.cache / 'C.jpg'
        fake.write_bytes(b'changed')
        with patch.object(sources, 'download', side_effect=AssertionError('unexpected network')):
            with self.assertRaises(sources.SourceError):
                sources.obtain('C', self.cache, fetch=True)
            with self.assertRaisesRegex(sources.SourceError, '--fetch'):
                sources.obtain('NASA', self.cache)
        self.assertEqual(fake.read_bytes(), b'changed')

    def test_same_size_rejected_before_install(self):
        source = dict(bytes=6, sha256=digest(b'target'), urls=['https://example.invalid/one'])
        with patch.dict(sources.RECORDS, {'TEST': source}), contextlib.redirect_stdout(io.StringIO()):
            with patch.object(
                sources, 'download', side_effect=lambda url, tmp, size: tmp.write_bytes(b'missed')
            ):
                with self.assertRaisesRegex(sources.SourceError, 'No matching download'):
                    sources.obtain('TEST', self.cache, fetch=True)
            self.assertFalse(any(self.cache.iterdir()))
            with patch.object(
                sources, 'download', side_effect=lambda url, tmp, size: tmp.write_bytes(b'target')
            ):
                result = sources.obtain('TEST', self.cache, fetch=True)
            self.assertEqual(result.read_bytes(), b'target')

    def test_https_required(self):
        with self.assertRaisesRegex(sources.SourceError, 'HTTPS'):
            sources.download('http://example.invalid/test', self.root / 'test', 100)
        with self.assertRaisesRegex(sources.SourceError, 'HTTPS'):
            sources.SecureRedirect().redirect_request(
                None, None, 302, 'Found', {}, 'http://example.invalid'
            )


class Integrity(Fixture):
    def setUp(self):
        super().setUp()
        self.result = self.root / 'table.csv'
        self.result.write_bytes(b'table')
        self.readings = self.root / 'notes'
        self.readings.mkdir()
        (self.readings / 'marks.csv').write_bytes(b'marks')
        self.data = {
            'schema': 1,
            'study': 'triangles',
            'results_sha256': {'table.csv': digest(b'table')},
            'program_set_sha256': {},
            'source_sha256': {},
            'files_sha256': {},
            'custom_readings': True,
            'readings_sha256': {'marks.csv': digest(b'marks')},
        }
        self.path = self.root / 'run.json'
        self.save()

    def save(self):
        self.path.write_text(json.dumps(self.data), encoding='utf8')

    def test_records(self):
        self.assertEqual(record.verify(self.path), 1)
        with self.assertRaisesRegex(ValueError, '--readings'):
            record.verify(self.path, project=True)
        self.assertEqual(record.verify(self.path, project=True, readings=self.readings), 2)
        (self.readings / 'marks.csv').write_bytes(b'other')
        with self.assertRaisesRegex(ValueError, 'marks.csv'):
            record.verify(self.path, project=True, readings=self.readings)
        self.result.write_bytes(b'wrong')
        with self.assertRaisesRegex(ValueError, 'table.csv'):
            record.verify(self.path)

    def test_sources(self):
        self.data['source_sha256'] = {
            'J012': photos.catalogue()['J012']['original_sha256'],
            'B': digest(b'wrong'),
        }
        self.save()
        with self.assertRaisesRegex(ValueError, 'Inconsistent source reference B'):
            record.verify(self.path, project=True, readings=self.readings)
        self.data['source_sha256']['B'] = sources.RECORDS['B']['sha256']
        self.save()
        with self.assertRaisesRegex(ValueError, 'Missing or changed source B'):
            record.verify(self.path, cache=self.cache)

    def test_work_folder(self):
        for dest in [HERE.parent, HERE.parent / 'evidence', HERE / 'field', HERE.parent / 'src']:
            run = subprocess.run(
                [sys.executable, '-B', str(HERE / 'run.py'), 'triangles', '--work', str(dest)],
                capture_output=True,
                text=True,
            )
            self.assertNotEqual(run.returncode, 0)
            self.assertIn('separate work directory', run.stderr)
        try:
            (self.root / 'triangles').symlink_to(HERE, target_is_directory=True)
        except OSError:
            self.skipTest('Cannot make a temporary symlink on this system')
        with self.assertRaisesRegex(ValueError, 'separate'):
            record.ensure_folder(self.root / 'triangles', [HERE])

    def test_bundle(self):
        manifest = self.root / 'SHA256SUMS.txt'
        line = digest(b'table') + '  table.csv\n'
        manifest.write_text(line, encoding='utf8')
        self.assertEqual(verify_bundle.verify(self.root), 1)
        self.result.write_bytes(b'other')
        with self.assertRaisesRegex(ValueError, 'differs'):
            verify_bundle.verify(self.root)
        self.result.write_bytes(b'table')
        manifest.write_text(line * 2, encoding='utf8')
        with self.assertRaisesRegex(ValueError, 'repeated'):
            verify_bundle.verify(self.root)
        manifest.write_text(line.replace('table.csv', '../table.csv'), encoding='utf8')
        with self.assertRaisesRegex(ValueError, 'Invalid'):
            verify_bundle.verify(self.root)
        self.data['results_sha256'] = {'../table.csv': digest(b'table')}
        self.save()
        with self.assertRaisesRegex(ValueError, 'Invalid path'):
            record.verify(self.path)


if __name__ == '__main__':
    unittest.main()
