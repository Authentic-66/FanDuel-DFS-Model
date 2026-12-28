"""Sunday guards (Doug, Dec 8; src/dfs/guards.py; docs/week13_review.md section 3)."""
import os
import tempfile
import time
import datetime as dt
import unittest

import _setup  # noqa: F401
import pandas as pd

from dfs import guards


def fd(rows):
    return pd.DataFrame(rows, columns=['Nickname', 'Position', 'Team', 'Salary', 'Injury Indicator'])


RAW = fd([['Brock Purdy', 'QB', 'SF', '8300', ''], ['Mac Jones', 'QB', 'SF', '6700', ''],
          ['Jared Goff', 'QB', 'DET', '7700', ''], ['Hendon Hooker', 'QB', 'DET', '6000', ''],
          ['Sam LaPorta', 'TE', 'DET', '6000', ''], ['George Kittle', 'TE', 'SF', '7000', 'NA']])


def proj(starters, q=()):
    rows = [[n, p, t, int(s), n in starters, 15.0 if n in q else 5.0] for n, p, t, s, _ in RAW.values]
    return pd.DataFrame(rows, columns=['Name', 'Pos', 'Team', 'Salary', 'StartingQB', 'Proj'])


class UnknownNamesTest(unittest.TestCase):
    def test_week13_laporta_cap_is_an_error_with_a_suggestion(self):
        wk = {'prefs': {'player_cap': {'Sam Laporta': 5, 'Jared Goff': 5}}}
        err, warn = guards.unknown_names(wk, RAW.Nickname)
        self.assertEqual(len(err), 1)
        self.assertIn('did you mean "Sam LaPorta"', err[0])
        self.assertEqual(warn, [])

    def test_every_lineup_changing_list_is_checked(self):
        wk = {'status': {'active': ['X1'], 'out': ['X2'], 'starting_qb': {'SF': 'X3'}},
              'prefs': {'red': ['X4'], 'starter_override': {'SF': ['X5']}, 'green_floor': {'X6': 12}},
              'overrides': {'X7': 10.0}, 'stacks': {'extra_receivers': ['X8'], 'rules': {'SF': {'require': ['X9']}}}}
        err, _ = guards.unknown_names(wk, RAW.Nickname)
        self.assertEqual(len(err), 9)

    def test_record_only_lists_warn(self):
        wk = {'shadow': {'green': {'Nobody': 3}}, 'pool': {'QB': ['Nobody Else'], 'ranked': False}}
        err, warn = guards.unknown_names(wk, RAW.Nickname)
        self.assertEqual((len(err), len(warn)), (0, 2))


class QbTest(unittest.TestCase):
    def test_backup_flagged_over_higher_salaried_qb(self):
        w = guards.qb_warnings(proj({'Mac Jones', 'Jared Goff'}), RAW)
        self.assertEqual(len(w), 1)
        self.assertTrue(w[0].startswith('SF: starter Mac Jones ($6,700) but Brock Purdy ($8,300'))

    def test_inactive_top_qb_is_not_flagged_and_last_week_change_is(self):
        raw = RAW.copy()
        raw.loc[raw.Nickname == 'Brock Purdy', 'Injury Indicator'] = 'O'
        prev = proj({'Brock Purdy', 'Jared Goff'})
        w = guards.qb_warnings(proj({'Mac Jones', 'Jared Goff'}), raw, prev)
        self.assertEqual(w, ['SF: starter Mac Jones, last week Brock Purdy - check'])

    def test_no_starter(self):
        w = guards.qb_warnings(proj({'Brock Purdy'}), RAW)
        self.assertEqual(len(w), 1)
        self.assertTrue(w[0].startswith('DET: no starting QB'))

    def test_named_starters_print_one_line_not_checks(self):   # Doug, Dec 28 (week 16: PIT, ATL, ARI, MIA named)
        p, prev = proj({'Mac Jones', 'Hendon Hooker'}), proj({'Brock Purdy', 'Jared Goff'})
        self.assertEqual(len(guards.qb_warnings(p, RAW, prev)), 4)            # both checks for both teams
        named = {'SF': 'Mac Jones'}
        w = guards.qb_warnings(p, RAW, prev, named)
        self.assertEqual(len(w), 2)                                          # DET, not named, keeps both
        self.assertTrue(all(x.startswith('DET: ') for x in w))
        self.assertEqual(guards.qb_calls({'starting_qb': named}), 'starting QB calls: SF Mac Jones')
        self.assertIsNone(guards.qb_calls({'starting_qb': {}}))

    def test_named_team_with_no_starter_is_still_said(self):
        w = guards.qb_warnings(proj({'Jared Goff'}), RAW, None, {'SF': 'Mac Jones'})
        self.assertEqual(len(w), 1)
        self.assertTrue(w[0].startswith('SF: no starting QB'))


class TagTest(unittest.TestCase):
    def setUp(self):
        fh, self.path = tempfile.mkstemp(suffix='.csv')
        os.close(fh)

    def tearDown(self):
        os.remove(self.path)

    def stamp(self, h, m):
        t = time.mktime(dt.datetime.combine(dt.date.today(), dt.time(h, m)).timetuple())
        os.utime(self.path, (t, t))

    def test_fresh_list_passes(self):
        self.stamp(11, 0)
        self.assertEqual(guards.tag_warnings(self.path, RAW, proj(set()), []), [])

    def test_early_list_no_na_and_many_q(self):
        self.stamp(9, 45)
        raw = RAW.assign(**{'Injury Indicator': ''})
        q = ['Brock Purdy', 'Jared Goff', 'Sam LaPorta']
        w = guards.tag_warnings(self.path, raw, proj(set(), q), q)
        self.assertEqual(len(w), 3)
        self.assertIn('3 players projected 10+ still Q', w[2])


class SummaryTest(unittest.TestCase):
    def test_caps_and_calls_listed(self):
        cell = lambda n: f'{n} (SF, $1, 1.0)'
        sel = pd.DataFrame({c: [cell('Brock Purdy'), cell('Jared Goff')] if c == 'QB' else [cell(c), cell(c)]
                            for c in ['QB', 'RB1', 'RB2', 'WR1', 'WR2', 'WR3', 'TE', 'FLEX', 'DEF']})
        sel['Stack'] = ['SF', 'DET']
        cfg = {'prefs': {'player_cap': {'Brock Purdy': 5}},
               'status': {'active': ['Matthew Golden'], 'starting_qb': {'SF': 'Brock Purdy'}}}
        lines = guards.entry_summary(sel, cfg, pd.DataFrame({'Player': ['Brock Purdy'], 'Lineups': [5]}))
        self.assertEqual(lines[0], 'QBs: Brock Purdy 1, Jared Goff 1')
        self.assertIn('Brock Purdy 5 -> 5 / 1', lines[2])
        self.assertIn('Matthew Golden', lines[3])

    def test_entry_summary_no_data(self):   # Doug, Dec 14: named no-data QB said; active no-data players 7+ listed
        sel = pd.DataFrame({c: ['Kedon Slovis (1)'] if c == 'QB' else ['X (2)'] for c in
                            ['QB', 'RB1', 'RB2', 'WR1', 'WR2', 'WR3', 'TE', 'FLEX', 'DEF']})
        sel['Stack'] = ['ARI']
        proj = pd.DataFrame(dict(Name=['Kedon Slovis', 'Isiah Pacheco', 'Jake Browning', 'Devin Neal', 'Q Guy', 'Real'],
                                 Team=['ARI', 'DET', 'LAC', 'WAS', 'NO', 'KC'], Pos=['QB', 'RB', 'QB', 'RB', 'RB', 'WR'],
                                 NoData=[True, True, True, True, True, False], Inj=[None, None, None, None, 'Q', None],
                                 Proj=[7.7, 0.0, 0.0, 0.0, 0.0, 12.0], NoDataProj=[7.7, 7.9, 12.1, 6.2, 9.0, None]))
        cfg = {'prefs': {}, 'status': {'starting_qb': {'ARI': 'Kedon Slovis'}}}
        lines = guards.entry_summary(sel, cfg, None, proj)
        named = [l for l in lines if l.startswith('named starting QB')]
        self.assertEqual(named, ['named starting QB with no 2026 games, projected from his FanDuel average (not 0): '
                                 'Kedon Slovis (ARI) 7.7'])
        chk = [l for l in lines if l.startswith('projected 0, check before upload')]
        self.assertEqual(chk, ['projected 0, check before upload (no 2026 games): Jake Browning (LAC QB, 12.1), '
                               'Isiah Pacheco (DET RB, 7.9)'])   # under 7, Q and projected players left out
        self.assertFalse(any('check before upload' in l for l in guards.entry_summary(sel, cfg, None, None)))


if __name__ == '__main__':
    unittest.main()
