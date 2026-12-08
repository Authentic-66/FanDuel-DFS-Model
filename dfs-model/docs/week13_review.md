# Week 13 (2026-w13) review — Pooch Punt, Sun Dec 6 (graded Dec 8)

Field 495,053 entries; field mean 115.7, median 115.3; cash line 119.4 (week-10 prize table); winner 206.52.
Export `data/2026-w13/raw/137393-281822874.csv` (has a Won column per entry). Scratch scripts for this review were in the
Dec 8 session scratchpad (match / grade); the uncapped rebuilds are saved as paper sets in `weeks/2026-w13/paper/`.

## 1. What was actually entered (41 entries, reconciled from the export)

| Group | Entries (export #) | Cost | Won | Net | Avg | Best |
|---|---|---|---|---|---|---|
| entry_20 as built (11:31 `entry_20/upload.csv`) | 16 (#2, 5-11, 13, 15-21) | $0.80 | $1.29 | +$0.49 | 127.6 | 156.0 |
| Doug's hand edits of entry_20 | 4 (#3, 4, 12, 14) | $0.20 | $0.34 | +$0.14 | 135.5 | 147.9 |
| **First set (entry_20 incl. edits)** | 20 | $1.00 | $1.63 | **+$0.63** | 129.2 | 156.0 |
| **Second set entry_20b** (flex shadow top 20) | 20 (#22-41, all 20 match) | $1.00 | $0.94 | **-$0.06** | 115.3 | 149.1 |
| Free entry (hand-built, #1) | 1 | $0.00 | $0.10 | +$0.10 | 127.9 | 127.9 |
| **Week** | 41 | $2.00 | $2.67 | **+$0.67** | | |

Model total (both sets, free entry excluded as usual): **+$0.57; running total -$11.37 -> -$10.80.**
The free entry goes in `docs/my_own_lineups.md` (+$0.10).

Hand edits (each replaced one `entry_20` lineup; the entry Ids are in the same upload run, so edited, not re-entered):

| Export # | Was entry_20 # | Out | In | Built -> kept |
|---|---|---|---|---|
| 3 | 2 | Cardinals DST 6.0 | Panthers DST 3.0 | 150.9 -> 147.9 |
| 4 | 3 | Allgeier 24.3 | Hockenson 8.8 | 158.9 -> 143.4 (lost the set's best lineup, a top-10%) |
| 12 | 11 | Penix 0.0, Swift 3.5, London 18.8, Cardinals 6.0 | Cousins 25.7, C. Rodriguez 2.7, Vele 10.5, Broncos 8.0 | 123.2 -> 141.8 |
| 14 | 13 | Penix 0.0, London 18.8, Cardinals 6.0 | Lawrence 13.6, Burden 6.0, Giants 4.0 | 110.2 -> 109.0 |

The four originals would have won $0.42 (3 cashed, 2 top-10%), the edits won $0.34 (3 cashed, 1 top-10%): **edits -$0.08.**
Paper_results' ENTERED row grades `entry_20/upload.csv` as built (+$0.71), not the edited 20 (+$0.63).

## 2. Paper grades

### Caps (Doug's `[prefs.player_cap]`: Singletary 2, Swift 3, Tate 3, Goff 5, Purdy 5, "Sam Laporta" 5, Kittle 5, Irving 8)
Rebuilt without the caps from the same Sunday 11:27 proj.csv / sims (capped rebuild reproduced the entered 150/150).

| Build | Scope | Avg | Cashed | Won | Net | Top 10% | Top 1% | Best |
|---|---|---|---|---|---|---|---|---|
| v2_low2 capped (entered) | top 20 | 129.2 | 15 | $1.71 | +$0.71 | 4 | 0 | 158.9 |
| v2_low2 uncapped | top 20 | 134.1 | 17 | $1.87 | +$0.87 | 4 | 0 | 156.1 |
| v2_low2 capped | full 150 | 116.0 | 66 | $7.33 | -$0.17 | 11 | 0 | 165.2 |
| v2_low2 uncapped | full 150 | 133.0 | 108 | $19.23 | +$11.73 | 42 | 8 | 191.6 |

Plain v2 behaves the same (top 20 identical; full 150 uncapped +$11.47). **On the 20 actually entered the caps cost
$0.16 (4.9 pts a lineup); on the full 150 they cost $11.90**: the uncapped build was heavy on Purdy (32.3) and Tate
(30.7), the two big scores the caps cut. Top-20 exposure: capped Allgeier 17, Jacobs 16, LaPorta 14, Purdy 5, Goff 5,
Tate 0; uncapped Irving 20, Tate 17, Goff 16, LaPorta 16, Singletary 14. One week; not a case for or against caps.

**Bug: the "Sam Laporta" cap did nothing.** FanDuel spells him LaPorta; `optimize.exposure_limits` matches names
exactly and ignores unknown ones silently. He was in 102 of 150 (14 of the entered 20) and scored 3.8.

### Sunday runs that were built but not entered (superseded)
Doug (Dec 8): no whole run was cancelled. The cancelled lineups are the 4 entry_20 lineups he replaced with his own
(section 1: the originals would have won $0.42 vs his $0.34). The earlier Sunday runs were never uploaded; graded for
the record only.

| Run | QBs | Avg | Cashed | Won | Net | Top 10% | Top 1% | Best |
|---|---|---|---|---|---|---|---|---|
| 10:36 (stale Q tags) | Goff 19, Cousins 1 | 106.2 | 4 | $0.40 | -$0.60 | 0 | 0 | 130.4 |
| 10:56 | Goff 18, Love 2 | 111.4 | 6 | $0.60 | -$0.40 | 0 | 0 | 137.2 |
| 11:02 (Mac Jones SF starter) | Mac Jones 13, Goff 7 | 125.6 | 11 | $1.16 | +$0.16 | 1 | 0 | 150.3 |
| 11:11 (Purdy fixed) | Goff 16, Purdy 4 | 134.8 | 16 | $1.85 | +$0.85 | 5 | 0 | 158.9 |
| 11:22 | Purdy 11, Goff 7, Burrow 2 | 149.5 | 18 | $4.03 | +$3.03 | 12 | 2 | 183.1 |
| 11:31 (entered) | Burrow 7, Purdy 5, Goff 5, Penix 3 | 129.2 | 15 | $1.71 | +$0.71 | 4 | 0 | 158.9 |

11:22 is the best run of the day (no Singletary in it, so some caps were already in; Golden not yet active).

## 3. Sunday process note (for the record)
The first Sunday run used a FanDuel list with stale Q tags, and the default starting-QB rule made **Mac Jones** SF's
starter (the default = most attempts in the team's latest game; FanDuel $6,700, FPPG 3.5, vs Purdy $8,300, 23.3). Doug fixed them with
`[status] active = [...]` (Golden left in week.toml) and `[status.starting_qb] SF = "Brock Purdy"`. Purdy scored 32.3.

Guards (Doug approved Dec 8; BUILT as bug fixes: `src/dfs/guards.py`, wired into `weekly.py`, tests/test_guards.py,
docs/commands.md). On week 13's data: the LaPorta cap stops the run with "did you mean Sam LaPorta"; Mac Jones as SF
starter is flagged over Purdy; the Friday list read on Sunday would have given "no NA tags" and "7 players projected
10+ still Q (Burrow, Jacobs, Watson, Penix, Golden, Nabers, Tate)". The week-13 final also flags LAC (Uiagalelei
started over Herbert, $6,800, no tag) and CLE / NO (no starter).
1. **Unknown names in week.toml are an error**: `[prefs.player_cap]`, `red`, `[status]` lists, `starting_qb`,
   `starter_override` checked against the slate (case-insensitive suggestion on a miss). Would have caught "Sam Laporta".
2. **Starting-QB sanity warning**: flag a team whose model starter is not its highest-salaried active QB on FanDuel, or
   whose starter differs from last week's (`weeks/<prev>/proj.csv`). Mac Jones: $1,600 under Purdy.
3. **Stale-tag warning at the Sunday stage**: print the FanDuel list's download time; warn if it predates 10:30 CT on
   game day, or if 3+ players projected 10+ are still Q (official inactives come out ~90 min before kickoff; FanDuel
   marks them NA).
4. **Print the 20 to be uploaded with QB counts and capped players' exposure** at the end of `weekly.py --stage sunday`,
   so a run like 11:02 (13 Mac Jones lineups) is visible before upload.

## 4. Interventions tally (from week 13)
Doug (Dec 8): every weekly review reports his caps and hand edits vs without them, as a running tally:
`src/interventions.py` (run by paper_results.py) -> `docs/interventions.md`. Week 13: caps -$0.16, hand edits -$0.08,
total -$0.24 (full-150 caps -$11.90 on paper, not in the total). One week; no conclusion.

## 5. Week 14
Doug (Dec 8): one set only (median70_v2_low2 top 20, $1). No second set.
