# Week 15 (2026-w15) review: Pooch Punt, Sun Dec 20 (written Dec 21, short)

Field 465,138 entries; field mean 122.1, median 122.6; cash line 124.64 (last paid rank 215,089); winner 210.8.
Export `data/2026-w15/raw/138000-282027603.csv`. One set: **median70_injcap top 20** (first week of the switch, Doug
Dec 14), Sunday 10:56 `entry_20/upload.csv`. The 10:27 and 10:38 runs are kept in `entry_20_1027/` and `entry_20_1038/`.
Doug's calls in week.toml: `[status] out = ["Trevor Lawrence"]` and `[status.starting_qb] JAC = "Quinn Ewers"`.

## 1. Result (from the export's Won column)

| Group | Entries | Cost | Won | Net | Avg | Best |
|---|---|---|---|---|---|---|
| entry_20 as built (median70_injcap top 20; no caps, no hand edits, nothing cancelled) | 20 | $1.00 | $0.99 | **-$0.01** | 124.6 | 159.7 (rank 21,162) |
| Own entry 22/22, free/paid unconfirmed (Love, Jacobs, K. Williams, Golden, Watson, Mumpfield, Fannin (TE), Bowers (FLEX TE), Bucs DST) | 1 | ? | $0.10 | | 133.0 | rank 149,986 |
| Own entry 1/22, free/paid unconfirmed (Burrow, Pollard, K. Williams, Golden, Higgins, Waddle, Likely (TE), O. Cooper (FLEX WR), Bucs DST) | 1 | ? | $0.00 | | 93.2 | rank 413,878 |

9 of 20 cashed, 1 in the top 10%, 0 in the top 1%. **Running total -$11.70 -> -$11.71.** Own lineups are not in the
total (docs/my_own_lineups.md). **Doug reported $1.08 on the 20. The export says $0.99 on the 20 and $1.09 on all 22
entries.** **Doug (Dec 21): the export is the official record** (he can't see per-lineup winnings on FanDuel), as in week 9. Interventions tally (docs/interventions.md): no caps, no hand
edits, gain $0.00; running tally still -$0.24.
Doug's two own lineups: which one was the free entry is not confirmed yet (he will check his FanDuel account history
CSV). Both are recorded as "own entries, free/paid unconfirmed".
Doug (Dec 21): the entry build stays median70_injcap for weeks 16-18.

## 2. Build naming (confirmed)

`weekly.py` builds the entry folder `median70/` with `--median70 --injury-cap 45`. That is **median70_injcap**: build
log line "injury cap 45: Chase Brown, Sean Tucker, Woody Marks, ...". **`median70_plain/`** has no cap (Tucker 105 of
150 there vs 45 in injcap). The Sunday output only said "20 lineups from median70". It now prints the full name
(`weekly.py` BUILD_LABELS: "median70_injcap (median-70, injury-promoted players capped at 45 of 150; folder
median70/)"), and `entry_20/stage.txt` gets a `build:` line. Folder names are unchanged. 166 tests OK.

## 3. Top 20 by build, week 15 and weeks 10-15 (net $; $1.00 a week)

| Build | Wk 15 net | Wk 15 cashed | Wk 15 best | Wks 10-15 net | Cashed (of 120) | Top 10% / top 1% |
|---|---|---|---|---|---|---|
| injcap_top20cap (paper) | -0.40 | 6 | 139.6 | **+24.55** | 47 | 19 / 8 |
| median70_v3 | -0.20 | 8 | 135.5 | +10.60 | 63 | 28 / 11 |
| **median70_injcap (entered)** | **-0.01** | 9 | 159.7 | **+6.82** | 71 | 23 / 6 |
| median70_plain | -0.10 | 9 | 139.6 | +6.21 | 64 | 22 / 6 |
| median70_v1 | -0.00 | 10 | 139.6 | +5.27 | 64 | 20 / 4 |
| nodraw | **+1.03** | 14 | 177.7 | +2.54 | 65 | 18 / 3 |
| median70_v2 | -0.20 | 8 | 140.3 | +2.41 | 62 | 15 / 4 |
| model_cap45 | +0.34 | 11 | 170.5 | +2.06 | 60 | 21 / 1 |
| flex_shadow | +0.01 | 8 | 164.3 | +1.61 | 58 | 18 / 1 |
| model | +0.24 | 10 | 170.5 | +1.35 | 64 | 20 / 0 |
| median70_v2_low2 (wks 13-15) | -0.20 | 8 | 140.3 | -0.39 | 24 of 60 | 4 / 0 |

Week 15 was flat for every build: the field mean (122.1) and our averages (121-140) were close. injcap_top20cap held
Tucker to 6 of 20 and was the worst build this week. Its weeks 10-15 lead is still all week 12 (+$25.46; -$0.91 for
the other five weeks vs injcap +$1.97). Full tables: docs/paper_results.md.

## 4. Sean Tucker and CeeDee Lamb

- **Sean Tucker (TB RB, $4,700): 21.3 pts, in 15 of the 20** (not 17; `entry_20/exposure.csv` and the export agree).
  Projected 15.2 (median 13.4), all from Irving's volume (Irving O; RoutingBump +12.5; FanDuel FPPG 2.6). That made him
  injury-promoted, so injcap held him to 45 of 150 (plain 105). As with Vaki in week 14, the cap applies to the 150,
  and 15 of the top 20 still had him. **He paid off: 21.3 at 49.8% owned**, the field's most-owned player. The routing
  call was right, and the field made the same call.
- **CeeDee Lamb (DAL WR, $8,700): 3.1 pts, in 18 of the 20.** Projected 18.5 (median 16.9), 16.8% owned. This was the
  week's damage: our most-used player scored 13.8 under his median (15.4 under projection). Across the 20 that is about
  -12 pts a lineup (18/20 x 13.8).

## 5. Ewers and the named-starter fallback (suggestion only, nothing built)

**Quinn Ewers scored 2.9** (0.35% owned; not in any of our lineups). He was projected 0.2 from his FanDuel average:
FPPG 0.16 over 2 games, which were mop-up snaps (week 8: 1 of 3 passing). `named_qb_fallback` kept that figure, and
JAC could not be stacked.

The 0.2 was not a starter number, even though 2.9 turned out close to it. The no-data named starters so far went
Slovis wk13 7.7 -> 25.4, Josh Johnson wk11 7.4 -> 10.7, Ewers wk15 0.2 -> 2.9. Two of the three beat the fallback
by a lot, but n = 3.

**Suggested default** for a named starter whose FanDuel average comes from **fewer than 3 games**: ignore the FPPG.
Project him as a starter with no sample of his own: the team's QB volume (attempts and carries per game of its recent
starters, from usage.py) times the league-prior QB efficiency already in `[model.prior_blend]`, shrunk by a fixed
factor for an unproven QB (for example 0.85, to be fitted). For JAC that would put him around the low-teens. **With
that default, JAC would have been stackable this week, and those stacks would have lost** (Ewers 2.9, JAC 18 implied).
So this changes how often thin-sample QBs get stacked, not this week's money. Before anything is built: a history
check of 2021-2025 first and second starts (backup or rookie, fewer than 3 games of FanDuel average) under the
current fallback vs the suggested default (bias, MAE), and a lineup test. This is a rule change, so Doug decides.
Possibly after week 18, given the freeze.

## 6. Thursday TNF single game (SF@LAC, Dec 17): hand-built, two entries

$4.5K Thu NFL Pooch Punt ($0.05, 107,784 seats), export `data/2026-w15/raw/137993-282025774.csv`. Field mean 99.2, cash
line 109.97 (last paid rank 32,227), winner 133.37 (McCaffrey MVP, Purdy, Herbert, Evans, Chargers DST, Kolar).

| Entry | Lineup | Score | Rank | Won |
|---|---|---|---|---|
| 1/2 | **Suggested Purdy-MVP build, as built**: Purdy (MVP), McCaffrey, Kittle, Herbert, Dicker (K), Njoku (projected 114.4) | 111.61 | 26,722 | $0.10 |
| 2/2 | Doug's own: 49ers DST (MVP), McCaffrey, Purdy, Kittle, K. Allen, McConkey | 84.68 | 88,841 | $0.00 |

Cost $0.10, won $0.10, net $0.00. Doug's second entry was not in the model's suggestions. Logged in
docs/my_own_lineups.md, outside the running total. (The TNF export sits beside the main one in raw/. paper_results.py
reads the largest CSV there, so it still grades the main slate.)

## 7. Ewers default: decision

Doug (Dec 21): agreed in principle; **hold until after week 18** (history check and lineup test first, then decide).
