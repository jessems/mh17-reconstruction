"""Batch boundaries and failure reporting, without downloads or optional packages."""

from contextlib import redirect_stderr, redirect_stdout
import csv
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
import check_all as batch  # noqa: E402


class Audit(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.directory = Path(folder.name)

    def test_arguments(self):
        a = batch.options([])
        self.assertEqual(tuple(a.jobs), batch.OFFLINE)
        for study in a.jobs:
            cmd, sources = batch.jobspec(a, study, self.directory)
            self.assertIsNone(sources)
            self.assertFalse({'--fetch', '--cache-only', '--originals'}.intersection(cmd))
        a = batch.options(['--fetch', '--july', 'j.zip', '--november', 'n.zip'])
        self.assertEqual(tuple(a.jobs), batch.OFFLINE + batch.REPORTS)
        for study in a.jobs:
            cmd, paths = batch.jobspec(a, study, self.directory)
            self.assertEqual('--fetch' in cmd, study in batch.REFRESH)
            self.assertEqual('--traces' in cmd, study in ('layers', 'axis'))
            expected = ['j.zip'] if study in batch.JULY else ['n.zip'] if study == 'ring' else []
            self.assertEqual([p.name for p in paths or []], expected)
        a = batch.options(['--cached', str(self.directory), '--only', 'colour', 'field', 'colour'])
        self.assertEqual(a.jobs, ['colour', 'field'])
        cmd, _ = batch.jobspec(a, 'colour', self.directory)
        self.assertIn('--cache-only', cmd)
        self.assertNotIn('--fetch', cmd)

    def test_invalid_options(self):
        for argv in [
            ['--only', 'axis'],
            ['--july', 'j', '--only', 'field'],
            ['--november', 'n'],
            ['--cached', str(self.directory), '--fetch'],
        ]:
            with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
                batch.options(argv)

    def test_fresh_folder(self):
        self.assertEqual(batch.destination(self.directory), self.directory.resolve())
        file = self.directory / 'keep'
        file.write_text('keep', encoding='utf8')
        for path in [self.directory, HERE / 'tests' / 'unsafe', HERE.parent / 'evidence' / 'unsafe']:
            with self.assertRaises(ValueError):
                batch.destination(path)
        self.assertEqual(file.read_text(encoding='utf8'), 'keep')

    def test_cache_copies_selected_inputs_only(self):
        cache = self.directory / 'new'
        for k in ['B', 'J']:
            batch.cache_file(k, self.directory).write_bytes(b'bad')
        (self.directory / 'extra').write_bytes(b'ignore')
        with (
            patch.dict(batch.RECORDS, {'B': {**batch.RECORDS['B'], 'bytes': 3}}),
            redirect_stdout(io.StringIO()),
        ):
            batch.copy_cache(self.directory, cache, ['field'], None)
        self.assertEqual(list(cache.iterdir()), [batch.cache_file('B', cache)])

    def test_table_sets(self):
        paths = []
        for study in batch.OFFLINE + batch.REPORTS:
            names = batch.expected_tables(study)
            self.assertTrue(names)
            paths.extend(Path(batch.FOLDERS[study]) / n for n in names)
            batch.check_tables(study, {'results_sha256': names})
            with self.assertRaisesRegex(ValueError, 'Missing'):
                batch.check_tables(study, {'results_sha256': sorted(names)[1:]})
            if study == 'ring':
                self.assertEqual((len(paths), len(set(paths))), (178, 174))
        self.assertEqual((len(paths), len(set(paths))), (194, 182))

    def test_continue_after_failure(self):
        def result(s, status='matched'):
            changed = int(status == 'changed')
            return (
                (s, status, 1, changed, 3, 'digest'),
                [],
                [(s, 'file.csv', 1, changed, changed, changed, '')],
            )

        for exitcode, first in [
            (2, ValueError('missing file')),
            (1, result('field', 'changed')),
            (0, result('field')),
        ]:
            out = self.directory / str(exitcode)
            args = batch.options(['--work', str(out), '--only', 'field', 'later'])
            with (
                patch.object(batch, 'run_study', side_effect=[first, result('later')]),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(batch.run(args), exitcode)
            with (out / 'summary.csv').open(encoding='utf8', newline='') as stream:
                rows = list(csv.DictReader(stream))
            self.assertEqual(
                [r['status'] for r in rows], [['matched', 'changed', 'failed'][exitcode], 'matched']
            )
            if exitcode == 2:
                self.assertIn('missing file', (out / rows[0]['log']).read_text(encoding='utf8'))


if __name__ == '__main__':
    unittest.main()
