"""A Sunday rerun never overwrites the uploaded run, and paper_results grades that run (Doug, Dec 28; dfs/runs.py)."""
import datetime as dt
import os
import tempfile
import unittest
from unittest import mock

import _setup  # noqa: F401
import pandas as pd

import paper_results as pr
from dfs import config, runs

T = lambda h, m: dt.datetime(2027, 1, 3, h, m)
FOLDERS = ['median70', 'nodraw', 'pool']


def put(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)


def get(path):
    with open(path, encoding='utf-8') as f:
        return f.read()


class RunsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.week = config.Week('2026-w17', self.tmp.name)
        self.out = lambda *p: os.path.join(self.week.out, *p)

    def go(self, stage, h, m, tag, finish=True):
        """One weekly.py run writing files that carry `tag`."""
        run, kept = runs.begin(self.week, stage, FOLDERS, T(h, m))
        put(os.path.join(self.week.config_dir, 'week.toml'), f'# {tag}\n')
        put(os.path.join(self.week.config_dir, 'auto.toml'), '')
        put(self.week.fd_players, tag)
        put(self.week.lines, tag)
        runs.save_inputs(self.week)
        put(self.out('proj.csv'), tag)
        put(self.out('build_log_nodraw.txt'), tag)
        for f in ['', 'median70', 'nodraw']:
            put(self.out(f, 'upload.csv'), 'QB\n' + ','.join(f'{tag}-{i}' for i in range(9)) + '\n')
            put(self.out(f, 'readable.csv'), 'Proj\n100\n')
        if finish:
            put(self.out('entry_20', 'upload.csv'), 'QB\n' + ','.join(f'{tag}-{i}' for i in range(9)) + '\n')
            runs.finish(self.week, stage, 'median70_injcap', T(h, m) + dt.timedelta(minutes=4))
        return run, kept

    def test_first_run_is_kept_whole_and_stays_the_uploaded_one(self):
        self.assertEqual(self.go('friday', 18, 0, '1'), ('1800', None))
        self.assertNotIn('uploaded', runs.read_stage(self.week))               # a preview is never the upload
        self.assertEqual(self.go('sunday', 7, 51, '2'), ('0751', None))        # Friday's preview is not archived
        self.assertEqual(runs.read_stage(self.week)['uploaded'], '0751')
        self.assertEqual(runs.uploaded_run(self.week), '')
        run, kept = self.go('sunday', 10, 57, '3')
        self.assertEqual((run, os.path.basename(kept)), ('1057', 'run_0751'))
        for f in ['proj.csv', 'upload.csv', 'median70/upload.csv', 'nodraw/upload.csv', 'entry_20/upload.csv',
                  'build_log_nodraw.txt', 'run_inputs/week.toml', 'run_inputs/fd_players.csv']:
            self.assertIn('2', get(self.out('run_0751', f)), f)
            self.assertIn('3', get(self.out(f)), f)
        self.go('sunday', 11, 20, '4')                                          # a second rerun keeps both
        st = runs.read_stage(self.week)
        self.assertEqual((st['run'], st['uploaded'], st['stage']), ('1120', '0751', 'sunday'))
        self.assertEqual(sorted(runs.archived(self.week)), ['0751', '1057'])
        self.assertEqual(runs.uploaded_run(self.week), 'run_0751')

    def test_doug_says_otherwise(self):
        self.go('sunday', 7, 51, '2')
        self.go('sunday', 10, 57, '3')
        self.assertEqual(runs.set_uploaded(self.week, 'latest'), '1057')
        self.assertEqual(runs.uploaded_run(self.week), '')
        self.go('sunday', 11, 20, '4')                                          # and it carries through a later rerun
        self.assertEqual(runs.uploaded_run(self.week), 'run_1057')
        runs.set_uploaded(self.week, '0751')
        self.assertEqual(runs.uploaded_run(self.week), 'run_0751')
        with self.assertRaises(SystemExit):
            runs.set_uploaded(self.week, '0900')

    def test_a_run_that_failed_is_not_the_upload(self):
        self.go('sunday', 7, 51, '2')
        self.go('sunday', 10, 57, '3', finish=False)
        self.assertEqual(runs.uploaded_run(self.week), 'run_0751')              # still gradable after a crash
        with self.assertRaises(SystemExit):
            runs.set_uploaded(self.week, 'latest')
        self.assertEqual(self.go('sunday', 11, 5, '4')[1], None)                # nothing finished to keep
        self.assertEqual(runs.uploaded_run(self.week), 'run_0751')

    def test_blocked_move_puts_everything_back(self):
        self.go('sunday', 7, 51, '2')
        real = os.rename

        def rename(a, b):
            if os.path.basename(a) == 'nodraw' and 'run_' in b:
                raise PermissionError('open in Excel')
            real(a, b)
        with mock.patch.object(runs.os, 'rename', rename), self.assertRaises(SystemExit):
            runs.begin(self.week, 'sunday', FOLDERS, T(10, 57))
        self.assertIn('2', get(self.out('median70', 'upload.csv')))
        self.assertIn('2', get(self.out('entry_20', 'upload.csv')))
        self.assertFalse(os.path.exists(self.out('run_0751')))
        self.assertEqual(runs.read_stage(self.week)['run'], '0751')

    def test_old_stage_file_without_run_lines(self):
        put(self.out('entry_20', 'stage.txt'), 'sunday 2026-12-27 08:04\nbuild: x\n')
        put(self.out('entry_20', 'upload.csv'), 'QB\n')
        self.assertEqual(runs.uploaded_run(self.week), '')                      # weeks to 16: the main folder
        _, kept = runs.begin(self.week, 'sunday', FOLDERS, T(10, 57))
        self.assertEqual(os.path.basename(kept), 'run_0804')
        self.assertEqual(runs.uploaded_run(self.week), 'run_0804')

    def test_paper_results_grades_the_uploaded_run(self):
        self.go('sunday', 7, 51, '2')
        self.go('sunday', 10, 57, '3')
        with mock.patch.object(pr, 'ROOT', self.tmp.name):
            tag = lambda: ({x[0][0][0] for x in pr.sets_for('2026-w17').values()}, pr.entered('2026-w17')[0][0][0])
            self.assertEqual(tag(), ({'2-0'}, '2-0'))                           # paper sets and entry: the first run
            put(self.week.results_entries, '')
            pd.DataFrame({'Lineup': [' '.join(f'X ({"3"}-{i})' for i in range(9))]}).to_csv(self.week.results_entries)
            self.assertIn('--uploaded 1057', pr.check_uploaded('2026-w17'))     # his entries are the later run's
            runs.set_uploaded(self.week, 'latest')
            self.assertEqual(tag(), ({'3-0'}, '3-0'))
            self.assertIsNone(pr.check_uploaded('2026-w17'))

    def test_archived_run_reads_its_own_inputs(self):
        self.go('sunday', 7, 51, '2')
        self.go('sunday', 10, 57, '3')
        old = config.Week('2026-w17', self.tmp.name, 'run_0751')
        self.assertEqual([get(p) for p in (old.proj, old.fd_players, old.lines)], ['2', '2', '2'])
        self.assertIn('# 2', get(os.path.join(old.config_dir, 'week.toml')))


if __name__ == '__main__':
    unittest.main()
