"""Doug's interventions tally (Dec 8): kept entries split into as built / edits / cancelled / own lineups."""
import unittest

import _setup  # noqa: F401

import interventions

L = lambda *ids: [f'p{i}' for i in ids]


class ClassifyTest(unittest.TestCase):
    def test_week13_shape(self):
        entry = [L(1, 2, 3, 4, 5, 6, 7, 8, 9), L(11, 12, 13, 14, 15, 16, 17, 18, 19), L(21, 22, 23, 24, 25, 26, 27, 28, 29),
                 L(31, 32, 33, 34, 35, 36, 37, 38, 39)]
        second = [L(41, 42, 43, 44, 45, 46, 47, 48, 49)]
        edited = L(11, 12, 13, 14, 15, 16, 17, 18, 99)      # one swap
        heavy = L(21, 22, 23, 24, 25, 96, 97, 98, 99)       # four swaps, still 5 shared
        own = L(1, 2, 3, 4, 90, 91, 92, 93, 94)              # 4 shared with a kept lineup: not an edit
        mine = [entry[0], edited, heavy, second[0], own]
        edits, cancelled, mine_own = interventions.classify(mine, entry, second)
        self.assertEqual(sorted(tuple(a) for a, _ in edits), sorted([tuple(entry[1]), tuple(entry[2])]))
        self.assertEqual(cancelled, [entry[3]])
        self.assertEqual(mine_own, [own])


if __name__ == '__main__':
    unittest.main()
