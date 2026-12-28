"""A set the slate can't fill stops short, and a paper set never stops weekly.py before the entry (Doug, Dec 28;
week 16's 10:57 rerun: no-draw had "no stack team left for slot 150")."""
import contextlib
import io
import os
import tempfile
import types
import unittest
from unittest import mock

import _setup  # noqa: F401
import numpy as np

import weekly
from dfs import optimize
from test_extra_receivers import OPT, ROSTER, slate


def build(cap, n=40, pool_mode=None):
    df = slate().assign(row=lambda d: range(len(d)), Proj=10.0, Inj='', StartingQB=lambda d: d.Pos == 'QB')
    sims = np.full((len(df), 50), 10.0) + np.random.default_rng(0).normal(0, 1, (len(df), 50))
    cfg = dict(roster=ROSTER, prefs=dict(yellow={}, green={}, player_cap={}),
               stacks=dict(weights={'CCC': 1, 'DDD': 1}, rules={}), ownership={},
               optimizer=dict(OPT, n_lineups=n, seed=1, mean_weight=1.0, yellow_factor=0.5, green_multiplier=2,
                              green_floor=12, questionable_cap_pct=0.12, relax_force_after=3, drop_force_after=12,
                              stack_allocation='proportional', max_overlap=8, exposure_cap=cap))
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        lineups, use = optimize.build_lineups(df, sims, cfg, pool_mode)
    return df, sims, cfg, lineups, use, out.getvalue()


class StopShortTest(unittest.TestCase):
    def test_stops_short_with_a_message(self):
        df, sims, cfg, lineups, use, out = build(cap=3)     # 2 stackable QBs x cap 3: at most 6 of 40
        self.assertTrue(0 < len(lineups) <= 6)
        self.assertLessEqual(max(use.values()), 3)          # the cap is not raised
        self.assertEqual((optimize.SHORT['built'], optimize.SHORT['wanted']), (len(lineups), 40))
        self.assertIn('no stack team left', optimize.SHORT['reason'])
        self.assertIn(f'STOPPED SHORT: {len(lineups)} of 40', out)
        upload, readable, ex = optimize.outputs(df.assign(Id=df.Name), sims, lineups, use, cfg)
        self.assertEqual((len(upload), len(readable)), (len(lineups), len(lineups)))
        self.assertLessEqual(ex['Exposure_%'].max(), 100)

    def test_full_set_is_not_marked_short(self):
        *_, lineups, _, out = build(cap=25, n=6)
        self.assertEqual((len(lineups), optimize.SHORT), (6, {}))
        self.assertNotIn('STOPPED SHORT', out)

    def test_no_lineup_at_all_and_pool_mode_still_raise(self):
        with self.assertRaises(RuntimeError):
            build(cap=0)
        with self.assertRaises(RuntimeError):
            build(cap=3, pool_mode=dict(members=set(), max_filler=9, cap=3, mult=np.ones(len(slate()))))


class PaperSetsTest(unittest.TestCase):
    JOBS = [('', []), ('nodraw', ['--no-draw']), ('median70', ['--median70'])]

    def go(self, fail=(), rows=20, short=()):
        """weekly.build_sets with optimize.py faked: `fail` folders crash, the others write `rows` lineups."""
        calls = []
        with tempfile.TemporaryDirectory() as tmp:
            week = types.SimpleNamespace(name='2026-w16', out=tmp)
            for f, _ in self.JOBS:                          # an earlier run's files
                os.makedirs(os.path.join(tmp, f), exist_ok=True)
                optimize.write_upload(os.path.join(tmp, f, 'upload.csv'), [['old']], ['QB'])

            def run(args, log=None):
                folder = os.path.basename(log)[len('build_log_'):-4].replace('model', '')
                calls.append(folder)
                if folder in fail:
                    raise SystemExit('FAILED: optimize.py')
                optimize.write_upload(os.path.join(tmp, folder, 'upload.csv'), [['x']] * rows, ['QB'])
                return 'STOPPED SHORT: 149 of 150 lineups (no stack team left for slot 150)\n' if folder in short else ''
            out = io.StringIO()
            with mock.patch.object(weekly, 'run', run), contextlib.redirect_stdout(out):
                built, notes = weekly.build_sets(week, self.JOBS, 'median70', 20)
            left = [f for f, _ in self.JOBS if os.path.exists(os.path.join(tmp, f, 'upload.csv'))]
        return calls, built, notes, left

    def test_failed_paper_set_does_not_stop_the_run(self):
        calls, built, notes, left = self.go(fail=['nodraw'])
        self.assertEqual(calls[0], 'median70')              # the entry build runs first
        self.assertEqual(sorted(built), ['', 'median70'])
        self.assertEqual(sorted(left), ['', 'median70'])    # no stale no-draw lineups left to grade
        self.assertEqual(len(notes), 1)
        self.assertIn('nodraw: NOT BUILT', notes[0])

    def test_short_paper_set_is_kept_and_reported(self):
        _, built, notes, _ = self.go(short=['nodraw'])
        self.assertIn('nodraw', built)
        self.assertEqual(notes, ['nodraw: STOPPED SHORT: 149 of 150 lineups (no stack team left for slot 150)'])

    def test_entry_build_problems_still_stop(self):
        with self.assertRaises(SystemExit):
            self.go(fail=['median70'])
        with self.assertRaises(SystemExit):
            self.go(rows=19)


if __name__ == '__main__':
    unittest.main()
