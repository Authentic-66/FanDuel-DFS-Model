"""paper_results.py loads a new week's export for the ownership model (Doug, Nov 30)."""
import os
import tempfile
import unittest

import _setup  # noqa: F401
import pandas as pd

import paper_results as pr
from dfs import config


class LoadResultsTest(unittest.TestCase):
    def test_field_size_filled_once(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'week.toml')
            with open(p, 'w', encoding='utf-8', newline='') as f:
                f.write('[contest]\r\nfield_size = 0                  # after the slate\r\n')
            self.assertTrue(pr.set_field_size(p, 12345))
            text = open(p, encoding='utf-8', newline='').read()
            self.assertEqual(text, '[contest]\r\nfield_size = 12345             # All Entries export\r\n')
            self.assertFalse(pr.set_field_size(p, 99))          # a number already there is left alone

    def test_export_in_the_wrong_folder_stops(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'fd_players.csv')
            pd.DataFrame({'Id': ['1-1', '1-2']}).to_csv(p, index=False)
            pr.check_slate('2026-w13', ['A B (1-1)', 'C D (1-2)', None], p)
            with self.assertRaises(SystemExit):
                pr.check_slate('2026-w13', ['A B (2-1)', 'C D (2-2)'], p)

    def test_weeks_13_to_18_configs(self):
        for w in range(13, 19):
            c = config.load_config(config.current_week(f'2026-w{w}'))
            self.assertEqual(c['contest']['user'], 'gst1999')
            # entry: v2_low2 weeks 13-14 (Doug, Nov 30), median70 = injcap weeks 15-18 (Doug, Dec 14)
            self.assertEqual(c['entry']['build'], 'median70_v2_low2' if w <= 14 else 'median70')
            self.assertIn('median70_v2_low2', c['grading']['extra_sets'])   # still graded on paper
            self.assertLessEqual({'Keenan Allen', 'Josh Downs', 'Kirk Cousins'}, {t['player'] for t in c['status']['trade']})


if __name__ == '__main__':
    unittest.main()
