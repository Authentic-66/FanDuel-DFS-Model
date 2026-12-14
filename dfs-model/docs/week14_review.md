# Week 14 (2026-w14) review — Pooch Punt, Sun Dec 13 (written Dec 14, short)

Field 515,200 entries; field mean 135.8, median 136.8; cash line 143.2 (week-10 prize table); winner 239.34.
Export `data/2026-w14/raw/137707-281930577.csv`. One set (Doug, Dec 8): `median70_v2_low2` top 20 (Sunday 11:17
`entry_20/upload.csv`; the 11:09 run kept in `entry_20_1109/`), plus Doug's free entry.

## 1. Result

| Group | Entries | Cost | Won | Net | Avg | Best |
|---|---|---|---|---|---|---|
| entry_20 as built (v2_low2 top 20; no caps, no hand edits per docs/interventions.md) | 20 | $1.00 | $0.10 | **-$0.90** | 121.4 | 143.5 (rank 212,423) |
| Free entry (hand-built) | 1 | $0.00 | $0.00 | $0.00 | 138.7 | 138.7 |

1 of 20 cashed (by 0.3 points). **Running total -$10.80 -> -$11.70** (the free entry goes in docs/my_own_lineups.md,
not in the total; not yet added there). Doug's call this week: `[status.starting_qb] WAS = "Jayden Daniels"`.

## 2. Vaki as DET RB1 was the model's choice, not Doug's (record)

No Vaki or Pacheco entry in week 14's `week.toml`; **not an intervention, nothing in docs/interventions.md.**
- **Gibbs** was inactive (FanDuel NA -> out in `auto.toml`), so his volume was routed to DET's other backs:
  **Sione Vaki** RoutingBump +13.3 -> projected 17.3 (median 16.2), $5,800. **Scored 5.4.**
- **Isiah Pacheco** (veteran back from injury; FanDuel Q Friday, cleared Sunday; Pacheco got more carries than Vaki)
  **projected 0**: no 2026 games, so the role guard zeroes him unless he has an `[overrides]` read, and he had none.
  model.py's warning listed him: "role guard: no 2026 usage data ... Isiah Pacheco (DET RB, 7.9)". He got none of
  Gibbs' volume. **Scored 8.2.**
- Vaki counted as injury-promoted (bump 13.3 >= 1), so median70_injcap capped him at 45 of 150 (v2_low2: 105 of
  150). In **both builds' top 20 he was in 20 of 20**: injcap's cap works on the 150, not on the top 20.

## 3. Paper variant injcap_top20cap (Doug, Dec 14; paper only, entry unchanged)

median70_injcap's lineups taken by projection, skipping any lineup that would put an injury-promoted player
(`project.injury_lifted`, the `--injury-cap` test) in more than 6 of the 20. In `src/paper_results.py`; top 20 only.
Top-20 net $:

| Week | v2_low2 | median70_injcap | injcap_top20cap |
|---|---|---|---|
| 10 | | +0.90 | -0.13 |
| 11 | | +0.73 | -0.24 |
| 12 | | +4.85 | **+25.46** |
| 13 | +0.71 | +0.61 | +0.34 |
| 14 | -0.90 | -0.26 | -0.48 |
| **Total** | -0.19 (2 wks) | **+6.83** | **+24.95** |
| Cashed (of 100) | 16 of 40 | 62 | 41 |
| Top 10% / top 1% | 4 / 0 | 22 / 6 | 19 / 8 |

Week 12 carries it: one lineup scored 209.3 (rank 13); without week 12 the variant is -$0.51 vs injcap +$1.98. It
cashes less (41 vs 62 of 100) and lost to injcap in 4 of 5 weeks. In week 14 it still held Vaki in 6 (with Irving,
Tate, Monangai, Charbonnet 6 each). One big week, not evidence; recorded for the week-18 comparison.

## 4. Blind spot: active players projected 0 for "no 2026 games" (weeks 10-14)

From model.py's role-guard warning (the number = projection before the guard; only players at 3+ are listed).
Week 10 has no model_log: taken from proj.csv (RoleGuard "no 2026 data", no injury tag, FanDuel FPPG 3+; number =
FPPG). "Active" = not O / D / IR / NA on the final FanDuel list (not proof he played). Points from the week's export
(0 = scored 0 or did not play; blank = on nobody's roster).

| Week | Player | Team | Pos | Warning | Actual |
|---|---|---|---|---|---|
| 10 | Audric Estime | NO | RB | (FPPG 11.1) | 1.6 |
| 10 | Zay Jones | ARI | WR | (FPPG 4.0) | 0.0 |
| 10 | Cedric Tillman | NO | WR | (FPPG 4.1) | 0.0 |
| 10 | Shedrick Jackson | ARI | WR | (FPPG 4.6) | 0.0 |
| 10 | Devin Culp | MIN | TE | (FPPG 3.5) | 0.0 |
| 11 | Shane Buechele | BUF | QB | 5.2 | |
| 11 | Jake Browning | LAC | QB | 13.0 | 0.0 |
| 11 | **Josh Johnson** | ARI | QB | 7.4 | **10.7** |
| 11 | Isaiah Hodgins | PIT | WR | 4.0 | 0.0 |
| 11 | Michael Bandy | DEN | WR | 3.3 | 0.0 |
| 11 | Cedric Tillman | NO | WR | 4.1 | 0.0 |
| 11 | Shedrick Jackson | ARI | WR | 3.9 | 0.0 |
| 11 | Jaret Patterson | DEN | RB | 4.1 | 0.0 |
| 11 | Phil Mafah | NYG | RB | 10.4 | 0.0 |
| 12 | Jake Browning | LAC | QB | 11.0 | 0.0 |
| 12 | Devin Neal | WAS | RB | 6.7 | 0.0 |
| 12 | Ronnie Bell | ARI | WR | 4.7 | 0.0 |
| 12 | Cedric Tillman | NO | WR | 4.3 | 0.0 |
| 12 | Shedrick Jackson | ARI | WR | 4.6 | 0.0 |
| 12 | Devin Culp | MIN | TE | 4.1 | 0.0 |
| 12 | Phil Mafah | NYG | RB | 11.3 | 0.0 |
| 13 | **Kedon Slovis** | ARI | QB | 7.7 | **25.4** |
| 13 | Dillon Gabriel | CLE | QB | 6.9 | 0.0 |
| 13 | Devin Neal | WAS | RB | 6.5 | 0.0 |
| 13 | Michael Bandy | DEN | WR | 3.3 | 0.0 |
| 13 | Ronnie Bell | ARI | WR | 4.6 | 0.0 |
| 13 | Cedric Tillman | NO | WR | 4.2 | 0.0 |
| 13 | Shedrick Jackson | ARI | WR | 4.6 | 0.0 |
| 13 | Jaret Patterson | DEN | RB | 4.2 | 0.0 |
| 13 | Quentin Skinner | PHI | WR | 3.8 | 0.0 |
| 13 | Devin Culp | MIN | TE | 4.3 | 0.0 |
| 13 | Phil Mafah | NYG | RB | 10.5 | 2.1 |
| 14 | Dillon Gabriel | CLE | QB | 7.8 | 0.0 |
| 14 | Jake Browning | LAC | QB | 12.1 | 0.0 |
| 14 | **Isiah Pacheco** | DET | RB | 7.9 | **8.2** |
| 14 | Michael Bandy | DEN | WR | 3.2 | 0.0 |
| 14 | Devin Neal | WAS | RB | 6.2 | 0.0 |
| 14 | Cedric Tillman | NO | WR | 4.4 | 0.0 |
| 14 | Jaret Patterson | DEN | RB | 4.0 | 0.0 |
| 14 | Quentin Skinner | PHI | WR | 3.9 | 0.0 |

40 player-weeks, 3 that mattered: two ARI backup QBs (Johnson 10.7, Slovis 25.4; projected 0, so no ARI stack used
them) and Pacheco. The other 37 scored 0-2. The warning catches every case; the miss is
when a player on it really starts, which takes a Sunday read (`[overrides]` or `[status.starting_qb]`) to fix.
No change proposed (rules frozen through week 18).
