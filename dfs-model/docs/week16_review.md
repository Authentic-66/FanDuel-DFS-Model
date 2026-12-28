# Week 16 (2026-w16) review: Pooch Punt, Sun Dec 27 (written Dec 28)

Eight-game slate. Field 425,833 entries (of 515,200 seats); field mean 110.4, median 111.1; cash line 110.74 (last paid
rank 214,896); winner 183.52 (Rattler). Export `data/2026-w16/raw/138337-282148227.csv`. Prize table unchanged ($30K, pays
1-215,100; checked against the export).

## 1. Result (from the export's Won column)

| Group | Entries | Cost | Won | Net | Avg | Cashed | Best |
|---|---|---|---|---|---|---|---|
| **entry_20 as built (median70_injcap top 20)** | 20 | $1.00 | **$2.05** | **+$1.05** | 124.0 | 18 | 149.64 (rank 6,534, $0.25) |
| Doug's own Pooch Punt lineups (section 4) | 7 | $0.30 | $0.45 | +$0.15 | 111.1 | 4 | 148.54 (rank 7,460, $0.25) |

**Running total -$11.71 -> -$10.66.** All 20 uploaded lineups match `entry_20/upload.csv` (written 8:04). 5 in the top 10%,
0 in the top 1%. No caps, hand edits or cancelled lineups: interventions tally unchanged at -$0.24.

## 2. Every build, top 20 ($1.00 a week)

| Build | Wk 16 net | Cashed | Avg | Top 10% / 1% | Wks 10-16 net | Without wk 12 | Cashed (of 140) |
|---|---|---|---|---|---|---|---|
| median70_v2 | **+2.24** | 18 | 132.7 | 10 / 3 | +4.65 | +1.80 | 80 |
| median70_v2_low2 (wks 13-16) | **+2.24** | 18 | 132.7 | 10 / 3 | +1.85 | +1.85 | 42 of 80 |
| **median70_injcap (entered)** | **+1.05** | 18 | 124.0 | 5 / 0 | **+7.87** | **+3.02** | **89** |
| median70_plain | +1.05 | 18 | 124.0 | 5 / 0 | +7.26 | +1.66 | 82 |
| median70_v3 | +0.99 | 19 | 123.9 | 6 / 0 | +11.59 | +2.01 | 82 |
| injcap_top20cap (paper) | +0.75 | 16 | 121.8 | 5 / 0 | +25.30 | -0.16 | 63 |
| model | +0.32 | 13 | 114.6 | 1 / 0 | +1.67 | +0.72 | 77 |
| median70_v1 | +0.30 | 12 | 113.9 | 2 / 0 | +5.57 | +0.82 | 76 |
| nodraw | +0.24 | 10 | 113.4 | 3 / 1 | +2.78 | +1.87 | 75 |
| model_cap45 | +0.02 | 10 | 109.6 | 1 / 0 | +2.08 | +0.15 | 70 |
| flex_shadow | -0.18 | 8 | 105.3 | 0 / 0 | +1.43 | -0.40 | 66 |

The entered build has the most cashes and the best total without week 12. The v2 pair won the week (full 150: +$33.69, 12
in the top 1%), two weeks after it had the worst week 14: that size of swing is normal, no change proposed.

**How the paper sets were graded.** The 10:57 rerun overwrote six sets (model, model_cap45, flex_shadow, median70,
median70_plain, median70_v1) with builds from the later list; nodraw, v2, v3 and v2_low2 still had their 8:04 builds.
To grade every set on the same inputs as the entry, the six were **rebuilt for 8:04**. The 7:51 list was overwritten,
so its tags and lines were inferred from the 8:04 projections that survived:

- The rebuilt median70's top 20 is **exactly the 20 uploaded lineups**.
- Rebuilt v2 and v2_low2 match their surviving originals on 142 of 150 lineups, and all of the top 20.
- Rebuilds that use tiny projection gaps or sim draws are less exact: rebuilt nodraw matches 96 of 150 (top 20 -$0.04
  against the original's +$0.24). Treat **model, model_cap45 and flex_shadow as good to about +-$0.30**.
- The 10:57 versions are kept in `weeks/2026-w16/rerun_1057/`. Their top 20s: model -0.18, cap45 -0.08, flex -0.05,
  injcap +0.90, plain +0.90, v1 +0.39. Keeping the 8:05 upload was worth +$0.15 over the 10:57 injcap.

## 3. The Raiders concentration

| Player | In the 20 | Median | Actual | Owned | Avg with / without him |
|---|---|---|---|---|---|
| Fernando Mendoza (QB) | 18 | 16.5 | **11.2** | 32.3% | 123.4 / 129.4 |
| Brock Bowers (TE) | 20 | 16.3 | 14.5 | 47.4% | |
| Ashton Jeanty (RB) | 13 | 13.9 | **25.7** | 38.4% | 128.1 / 116.4 |
| Tre Tucker (WR) | 18 | 7.6 | **1.3** | 12.0% | 123.4 / 129.4 |
| Tony Pollard (RB, **Titans**: the bring-back) | 20 | 15.1 | 18.0 | 55.7% | |
| Brian Robinson Jr. (RB, Falcons) | 6 | 12.2 | **4.2** | 8.0% | 114.2 / 128.2 |

- **It cashed (16 of 18) but the stack itself was below par.** Against their medians the four Raiders cost about 4.5 points
  a lineup: Mendoza -4.7 and Tucker -5.7, with Jeanty giving back +7.7. Pollard added +2.9.
- **Jeanty was the difference:** 12 of the 13 lineups with him cashed. He was in 81% of the field's top 1%.
- **Tucker was the drag.** Field lineups with Mendoza + Bowers + Pollard averaged 122.6 and cashed 78%. Mendoza + Bowers +
  Tucker averaged 107.0 and cashed 42%. He was in 1% of the top 1%. He was in 18 because QB + 2 receivers with Mendoza
  usually means Bowers + Tucker. v2 (QB + 1) doesn't need him: its
  top 20 had Tucker in 6 and Jeanty in 18, and averaged 132.7.
- The two non-Raiders stacks were Rattler (24.5): 141.6 and 117.1, both cashed. He was in 34% of the top 1%.
- Pollard was injury-lifted (RoutingBump 1.0), so capped at 45 of 150, and still in all 20: again the cap works on
  the 150, not on the 20 (weeks 14, 15).

**Brian Robinson Jr. / Bijan: the build already had Bijan out.** The 8:04 projections give Robinson 10.7 extra
opportunities a game and 13.8 points (+7.0 from routing), the same as at 10:57. So he was in 6 lineups *because* Bijan was
expected out, and the later ruling changed nothing. The routing was wrong this time: Robinson 4.2, Tyler Allgeier 14.5.
Those 6 lineups averaged 114.2, 5 cashed, $0.47. What did change after 8:04: Stevenson, Coker, Njoku and Vidal were
cleared (they had been held out), and DeVito became the Patriots' starter.

## 4. Doug's own entries (docs/my_own_lineups.md; not in the running total)

| Contest | Entries | Cost | Won | Net |
|---|---|---|---|---|
| Sun Pooch Punt (one free, six at $0.05) | 7 | $0.30 | $0.45 | +$0.15 |
| Sun $35K Hail Mary ($0.25) | 5 | $1.25 | $0.50 | -$0.75 |
| Sun night JAC@DAL $9K Hail Mary ($0.25, single game) | 2 | $0.50 | $0.50 | $0.00 |
| Fri Dec 25 Pooch Punt In A Pear Tree (free) | 1 | $0.00 | $0.00 | $0.00 |
| **Week 16** | **15** | **$2.05** | **$1.45** | **-$0.60** |

- Five of the seven Pooch Punt lineups were also in the Hail Mary. The other two (148.54 and 78.84) were not. The 148.54
  was the best of the seven and would have won $1.00 there (about rank 2,600; cash line 120.64).
- The exports also hold three entries outside the two Sunday contests: Sunday night's two and Friday's one. Friday's
  export is in `data/2026-w15/raw/` (138331); it is logged under week 16. Doug (Dec 28): Friday's was free.
- **NFL own-entries total, weeks 6-16: 28 entries, cost $2.20, won $2.05, net -$0.15** (weeks 9-16: 25 entries, net
  -$0.35). One of week 15's two is counted as free and one as paid (unconfirmed: Doug isn't sure which).

## 5. Code fixes (Doug's requests; bug fixes under the freeze)

1. **Starting-QB guard** (`src/dfs/guards.py`): teams named in `[status.starting_qb]` no longer print the "last week" or
   "higher-paid QB on the list" checks. One line, `starting QB calls: PIT Will Howard, ...`, prints there and again in
   the end summary. Other teams keep both checks. A named team that still ends up with no starter is still reported.
2. **Short sets** (`src/dfs/optimize.py`, `src/weekly.py`): a set the slate can't fill stops with
   `STOPPED SHORT: 149 of 150 lineups (no stack team left for slot 150; ...)` and keeps its lineups. Caps are not raised.
   The entry build now runs **first**. A paper set that fails or breaks a rule is reported and the run goes on to write
   the entry. A failed set's old files are removed, so an earlier run's lineups aren't graded as the new ones. Only a
   problem in the entry build itself (including fewer than 20 lineups) stops the run.
3. Tests: `tests/test_guards.py` (+2), `tests/test_stop_short.py` (6). All 174 pass. The 10:57 run was repeated in a scratch copy on
   the same inputs: no-draw stops at 149 of 150, the run finishes and writes the entry, the four named teams get the one
   line, and the model, flex shadow and injcap builds are identical to the 10:57 ones.

**Added later on Dec 28 (Doug's yes):** a Sunday rerun no longer overwrites the uploaded run. It first moves the previous
run (entry, paper sets, projections, inputs) to `weeks/<week>/run_<HHMM>/`; `entry_20/stage.txt` records which run was
uploaded (the first, unless `weekly.py --uploaded <HHMM>|latest`), and `paper_results.py` grades that run. `src/dfs/runs.py`,
`tests/test_runs.py`, docs/commands.md section 2.
