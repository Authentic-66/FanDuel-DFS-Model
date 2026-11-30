"""[optimizer.low_own] (Doug, Nov 30; docs/weeks11_12_summary.md 4a) and the [entry] build."""
import unittest

import _setup  # noqa: F401
import numpy as np

from dfs import config, optimize
from test_extra_receivers import OPT, ROSTER, slate


class LowOwnTest(unittest.TestCase):
    def solve(self, df, obj, opt):
        return optimize.solve_lineup(df, obj, 'CCC', optimize.stack_rule('CCC', {'rules': {}}, opt),
                                     {i: 25 for i in df.index}, {i: 0 for i in df.index}, [], [], ROSTER, opt)

    def test_at_most_max_players_under_the_line(self):
        df = slate()
        df['Own_proj'] = np.where(np.arange(len(df)) % 2, 4.99, 5.0)     # 5.0 is not under 5
        obj = np.where(df.Own_proj < 5, 100.0, 1.0)                      # the optimizer wants low-owned players
        low = lambda lp: int((df.Own_proj[lp] < 5).sum())
        on = {'enabled': True, 'under': 5.0, 'max': 2}
        self.assertGreater(low(self.solve(df, obj, OPT)), 2)                                        # key missing = off
        self.assertGreater(low(self.solve(df, obj, dict(OPT, low_own=dict(on, enabled=False)))), 2)
        self.assertEqual(low(self.solve(df, obj, dict(OPT, low_own=on))), 2)
        self.assertEqual(low(self.solve(df, obj, dict(OPT, low_own=dict(on, max=3)))), 3)
        with self.assertRaises(ValueError):
            self.solve(df.drop(columns='Own_proj'), obj, dict(OPT, low_own=on))

    def test_defaults_and_entry_pins(self):
        cfg = lambda w: config.load_config(config.current_week(w))
        c = cfg('2026-w13')
        self.assertEqual(c['optimizer']['low_own'], {'enabled': False, 'under': 5.0, 'max': 2})   # on by CLI flag only
        self.assertEqual(c['entry'], {'build': 'median70_v2_low2', 'n': 20})
        for w in ['2026-w11', '2026-w12']:
            self.assertEqual(cfg(w)['entry'], {'build': 'flex_shadow', 'n': 20}, w)


if __name__ == '__main__':
    unittest.main()
