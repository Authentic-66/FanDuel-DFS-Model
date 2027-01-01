# CLAUDE.md — dfs-model

## What this is
Doug's FanDuel NFL DFS model for the **Sunday main-slate "Pooch Punt"** GPP ($0.05 entry, up to 150 entries, ~600k-entry field,
guaranteed overlay). Goal: maximize chance of top finishes, not average score. Built in a claude.ai chat Sept 30–Oct 4 2026
(Phase 1); this repo is where Phase 2 happens. Doug also runs a Benter-style horse racing model (separate repo, Authentic-66)
and thinks in those terms: fundamentals model + market/public overlay, calibration, backtesting.
**Current state (Dec 28): weeks 13-18 plan: section 'WEEKS 13-18'. ENTRY = median70_injcap top 20 ($1; `[entry] build =
"median70"` in weeks 15-18 week.toml = folder median70/). Week 16 graded (docs/week16_review.md): $2.05 won, +$1.05,
**running total -$10.66** (export is the record). Entry stays median70_injcap for weeks 17-18; Ewers-style named-starter
default (<3-game QBs) held until after week 18. Doug's own entries: docs/my_own_lineups.md, NFL total 28 entries, -$0.15
(match his name in EVERY export in raw/, also the previous week's raw/: Friday's Dec 25 export was in w15). Week 15's two own Pooch
Punt lineups stay one free / one paid, unconfirmed (Doug isn't sure; don't change totals). Doug runs Friday / Sunday himself (docs/commands.md); one set a week.
Dec 28 fixes: weekly.py builds the entry set first; a paper set that can't fill 150 stops short, one that fails is reported
(never stops the run); teams in `[status.starting_qb]` get one "starting QB calls" line, no starter checks.
**Sunday reruns (src/dfs/runs.py):** a rerun first moves the previous run to weeks/<week>/run_<HHMM>/ (start time);
entry_20/stage.txt `uploaded:` = the first Sunday run unless Doug says otherwise (`weekly.py --week <w> --uploaded
<HHMM>|latest`); paper_results.py + interventions.py grade that run and warn if the export fits another run better. Week 16's six overwritten sets were rebuilt for 8:04 (review section 2; the 10:57 sets are in
weeks/2026-w16/rerun_1057/).**

## Contest scoring (FanDuel, verified from contest rules screenshot)
- Pass yd 0.04, pass TD 4, INT -1; rush/rec yd 0.1; rush/rec/return TD 6; reception 0.5 (half PPR); fumble lost -2; 2-pt 2.
- **Bonuses: +3 for 100+ rush yds, +3 for 100+ rec yds, +3 for 300+ pass yds.**
- DST: sack 1, INT 2, fumble rec 2, return TD 6, safety 2, blocked kick 2; points-allowed tiers (0:+10, 1-6:+7, 7-13:+4,
  14-20:+1, 21-27:0, 28-34:-1, 35+:-4). Points allowed counts only offensive TDs/2-pt/XP/FG allowed by the defense.
- Roster: QB, RB, RB, WR, WR, WR, TE, FLEX (RB/WR/TE), DEF. Cap $60,000. Max 4 players from one NFL team.
- **Upload CSV header must be exactly `QB,RB,RB,WR,WR,WR,TE,FLEX,DEF`** with FanDuel player Ids. pandas mangles duplicate
  headers (RB.1, WR.1) when re-reading a CSV — write with the csv module or fix the header (this broke an upload in week 4).

## Config (all rules and tunables live here, not in code)
- `config/defaults.toml` — rules that hold week to week: `[scoring]`, `[roster]`, `[teams]`, `[model.*]` (sim count/seed,
  league priors, noise, correlation, DST, injury handling, `[model.prior_blend]`), `[optimizer]` (Doug's standing rules:
  exposure cap, objective weight, overlap, starters depth, yellow/green formulas, default stack shape).
- `[ownership]` (model settings) and `[optimizer.leverage]` (off by default: `own_weight` points per 1% owned,
  `max_lineup_own`, `stack_exponent`) also live in defaults.toml; turn leverage on per week in week.toml.
- `config/<week>/week.toml` — deep-merged over defaults (any default can be overridden for one week): `[status]` OUT/Q
  (+ `[status.starting_qb]` TEAM = "Name": Doug's starting-QB call, overrides the last-game-attempts default),
  `[overrides]` Doug's reads, `[prefs]` red/red_teams/yellow/green/player_cap/starters_only (+ `[prefs.green_floor]`
  per-player green floor instead of 12; `[prefs] green_mode` = "floor" (default: forced minimum) or "boost" (nothing
  forced; green players' objective value and green QBs' stack weights x (1 + `green_boost`, 0.15); `green_qb_weight`
  sets the QB stack-weight multiplier separately); `[optimizer] stack_allocation` = "random" (default) or
  "proportional" (stack counts fixed from the weights by largest remainder, tightest teams built first, a team that
  can no longer be stacked hands its lineups to the rest by weight); `optimize.py
  --subdir <name>` writes a run to `weeks/<week>/<name>/` for side-by-side comparisons; `[optimizer] reserve_required = true` holds a stack rule's required player
  back for a green QB's forced stacks, off by default, on in week 5 for Burrow/Chase Brown), `[stacks.weights]` QB-team
  draw weights, `[stacks.rules.<TEAM>]` per-team stack shape (e.g. BUF: `receivers = 1`, `require = ["James Cook III"]`).
  `[stacks] extra_receivers` = named RBs that count as stack receivers for their own QB (off unless listed; week 7:
  McCaffrey, so SF stacks as Purdy + Kittle + CMC); used by the optimizer, proportional allocation and pool mode.
  `[contest]` field_size (for grading); `[contest.guru]` = FanDuel Guru (paid) suggestions pre-lock: per slot (QB, RB1,
  RB2, WR1-3, TE, FLEX, DEF) the 3 players Guru offered + Doug's pick, plus fill_order and adapts. All ~27 suggestions
  are the signal (Guru shows them to every paying user), not just the picks. Doug may send screenshots: transcribe them.
  Parsed/validated by `ownership.guru_table`.
  `[shadow]` = Doug's colour review saved as a record only (never applied; week 5 ran model-only), to score his
  reads against the model after the games.
  New week: copy last week's `week.toml` and edit.
  `[pool]` QB/RB/WR/TE/DST lists (+ `ranked`; `ranked_top = {QB = 10, ...}` = only the first N per list are ranked and
  boosted, the rest are unranked members with no boost; new Oct 29) = Doug's player pool for pool mode (docs/pool_mode.md); settings
  (`max_filler`, `rank_boost`, `raise_cap_to`) in defaults.toml `[pool]`.
  Pool fillers use `[optimizer] exposure_cap` (a model cap change rebuilds the pool too).
  `[grading] extra_sets` = extra lineup folders under `weeks/<week>/` graded beside pool and model in `pool/grade.csv`
  (week 7: `model_cap45`, the shadow control).
  Salary-floor relief is `exposure_cap + floor_cap_overflow`: +2 from week 8 (Doug, Oct 26); week 7 used +3 (pinned in its
  week.toml), so at cap 27 players reached 30.

## Pipeline (`src/` scripts are thin CLIs over the `src/dfs/` package; all take `--week`, default `$DFS_WEEK`)
- `dfs/config.py` — `Week` paths (data/, weeks/, config/, stats cache by season) and config loading.
- `dfs/scoring.py` — contest scoring from config; `stats_points` turns nflverse rows into FanDuel points (matches FanDuel
  FPPG exactly; tested) so any historical week can be graded.
- `dfs/data.py` — slate (status applied, or FanDuel Q/D tags until [status] is filled; missing FPPG -> 0), Vegas lines -> implied totals, nflverse stats (FanDuel team
  codes, all positions kept: Travis Hunter is listed as CB). `before_week` stops future weeks leaking into re-runs.
- `dfs/usage.py` — per-player totals keyed by name (name collisions like DJ Turner WR/CB resolved by player_id, offensive
  volume wins), prior-season blend, 80% redistribution of newly-OUT players' targets/carries, starting QB = most attempts
  in each team's latest game.
- `dfs/sim.py` + `dfs/project.py` (`model.py`) — implied totals -> usage x volume elasticity -> 10k correlated sims (team
  factor + shared game factor), Q players zeroed in 25% of sims, DST from opponent total + own FanDuel avg. Deterministic
  for a given seed (game order sorted; the old code depended on Python's hash seed).
- `dfs/overrides.py` (`override.py`) — rescale a player's sims to Doug's mean; errors on unknown names; idempotent.
- `dfs/optimize.py` (`optimize.py`) — sequential MILP (PuLP/CBC), one lineup per sim draw; objective 0.6*mean + 0.4*draw
  (`[optimizer] mean_weight`; 0.4 / 0.6 through week 5).
  `--subdir <name>` writes to `weeks/<week>/<name>/`; `--cap N` overrides `exposure_cap` for that run only (Oct 22).
  Upload written with the csv module (exact duplicate header).
- `dfs/ownership.py` — projected field ownership (`Own_proj`, % of lineups): ridge on logit(%Drafted), refit every run
  from all earlier weeks' results (training rows cached in `weeks/<w>/ownership_train.csv`), shifted per position so
  QB/DST sum to 100%. Added in model.py, override.py (post-override) and optimize.py; also exposure.csv
  (`Own_proj_%`, `Exp_minus_Own`, plus 0-lineup players projected >= 5%) and stacks.csv. `fit_ownership.py` = CV report.
- `dfs/analyze.py` (`analyze_results.py`) — post-slate grading, including Doug's reads: red, yellow and green graded
  separately, applied (`[prefs]`) and shadow (`[shadow]`), per player and as lineups (optimizer re-run as entered, then
  once per colour and source with only that group removed/added; `reads_players.csv`, `reads_lineups.csv`;
  `--no-read-lineups` skips the re-runs). Weeks 4-5 pin `mean_weight = 0.4` so "as entered" still reproduces. `dfs/backtest.py` (`backtest.py`) — Phase 2 tuning;
  `backtest_leverage.py` — leverage settings on an archived slate.
- `dfs/pool.py` (`optimize.py --pool`) — Doug's pool mode: 150 lineups from `[pool]` only, at most 1 filler per lineup
  (role-guard test, never the QB), pool players' cap raised 25 -> 40 when 25 is infeasible; writes `weeks/<week>/pool/`
  (model files untouched); `analyze_results.py` grades it vs the model and the entries (`pool/grade.csv`).
- `dfs/guards.py` — weekly.py Sunday guards (Dec 8): unknown week.toml names (error), starting-QB / stale-tag checks,
  entry summary. `dfs/runs.py` — Sunday reruns (Dec 28): previous run to `run_<HHMM>/`, uploaded run in stage.txt;
  `optimize.py --run run_<HHMM> --subdir <folder>` rebuilds from an archived run. `interventions.py` — Doug's caps / hand edits vs without them (docs/interventions.md).
- `fetch_stats.py` — nflverse stats for the week's season and the prior one.
- `diff_players.py <old> <new>` — two FanDuel player lists for the same slate: players added / removed, injury-tag and
  salary changes (week-8 checklist: re-download Friday and Sunday morning and diff against the previous file).
- Tests: `python -m unittest discover -s tests` (stdlib unittest; scoring, usage/blend, ownership, week-4 regression checks).

## Doug's standing rules (current; confirm each week)
- **Starters only**: QB1 (week's starter), RB1, top-3 WR, TE1 per team by projection. Green-listed players always eligible.
- **Exposure cap 25 lineups** for every player and DST (Doug's choice to limit bust risk; raise to 40 only if infeasible).
  Week 7: 27 (Doug, Oct 22: his reds / yellows left too few stackable teams; 25 stalled at 147, 26 at 149 once Kyren /
  Jones became stack receivers). Raise only with Doug's OK, smallest cap that builds 150.
- Stack per lineup: QB + >=2 of his WR/TE + >=1 bring-back from opponent. No DST facing your own offensive players.
- Pull questionable players rather than rely on late swap (he enters via CSV and won't hand-edit 150 lineups):
  `[optimizer] exclude_questionable = true` (default; week 4 sets false, it predates the rule). Before Friday's report
  (`[status]` lists both empty) FanDuel's own tags apply: O/IR out, Q/D = Q (excluded). Once `[status]` has entries,
  FanDuel's Q/D tags are ignored. Excluded Q/OUT players don't hold starter depth: RB1/top-3 WR/TE1 are ranked among
  eligible players, so backups move up (green exempt).
- If he has a free entry, upload 149 (drop lowest projected) and use the free entry separately.
- From week 7: role guard on (WR/TE only), WR implied-total correction on, $59K salary floor with cap relief for
  capped players only: +3 in week 7, **+2 from week 8** (Doug, Oct 26). Test (weeks 4-7, avg / top-10% / top-1% / best,
  +3 vs +2 vs +1): **week 4 114.6 / 16 / 3 / 191.8 -> 113.1 / 12 / 1 / 164.0 -> 112.4 / 11 / 1 / 164.0** (the cost: the
  191.8 lineup and two top-1% lineups lost); week 5 level; week 6 103.9 / 103.8 / 103.2; week 7 at cap 27 100.9 /
  101.6 / stalls at 147. +2 builds 150 every week.
- **Questionable routing ON from week 8** (Doug, Oct 26): `[model.injury] questionable_routing = true`,
  `questionable_inactive_prob = 0.45` (weeks 4-7 pinned off / 0.25). Q players are still held out of lineups.
- Weekly review loop: he color-codes `exposure.csv` in Excel — **red = exclude, yellow = less (cap at ~half current),
  green = more (min = max(2x current, 12))**. Two shades of green both mean "more". Lists live in `config/<week>/week.toml`
  `[prefs]`.
- Weeks 6-7: red/yellow reads applied, green shadow-only, based on weeks 4-5 (+3.0, +2.5 per lineup).
  **From week 8 (Doug, Oct 26): red applied (`[prefs] red`); yellow AND green shadow-only (`[shadow.yellow]`,
  `[shadow.green]`; `[prefs.yellow]` / `[prefs.green]` stay empty).** Weeks 4-7 as lineups, points per lineup: red
  +1.4 / +1.4 / -1.6 (weeks 5-7; week 4 +3.0 with yellow), yellow +0.6 / -0.5 / -4.8, green +1.3 / -1.7 / none /
  +0.3 (week-7 shadow, boost mode). docs/week8_prep.md section 5.
- When he wants more of a player the model projects low, prefer a projection override (ask his read) over forced exposure;
  forcing low-projected players cost ~5 points of average lineup projection in week 4.

## Week 4 (2026-w04) result — see docs/week4_review.md
149 model lineups + 1 FanDuel "Guru" lineup. Model avg 111.3 vs field 107.3; best 178.7 (rank 1,054 / 596,809, top 0.18%);
4 lineups in top 1%; winner 217.0. Guru lineup 93.0 (rank ~427k). Net +$2.35.
Calibration: rank-order fine (r = 0.68) but **overconfident at the top** (proj 20+: 23.4 projected vs 17.1 actual) — 3-week
hot starts inflate. DST projections ~uninformative (r = 0.24). Jaguars "contrarian" stack was actually chalk
(P. Washington 30% owned) and was our worst stack — we had no ownership model.

## Week 5 (2026-w05) result — see docs/week5_review.md
Entered model-only (Doug's colours recorded under `[shadow]`, not applied). 149 model + 1 Guru in the Pooch Punt (571,483
entries), 6 entries in the $0.25 Hail Mary. Model avg 108.5 vs field 131.2; best 184.9 (rank 10,705); 0 in top 1%;
winner 247.6. Guru lineup 171.9 (top 6%), better than 147 of 149 model lineups. RB was 19 of the 22-point gap: chalk RBs
(Gibbs, Warren, A. Jones) hit, the 25 cap held us to 17% on each, and 45% of lineups had a TE in the flex (field 16%).
20+ tier still +4.9 (23.7 vs 18.8); DST r = 0.11; ownership fine overall (MAE 1.4) but missed the mid-priced chalk again
(M. Wilson 11% vs 51%). Players with a teammate out got ~no gained volume (B. Allen, Warren). Non-starting QBs carry
starter projections. Re-optimizing with Doug's reads: red+yellow +2.5/lineup, green -1.7, all three -1.0.
Net -$4.74 (Pooch Punt $3.11 won on $7.45; Hail Mary $1.10 on $1.50).
Results: `src/convert_results.py <export> --user gst1999 [--tag 025]` turns a FanDuel All Entries export (kept
untracked in `data/<week>/raw/`) into `results_*.csv`.

## Week 6 prep (Oct 12) — see docs/week6_prep.md
Four default changes, each with an off switch in defaults.toml: `[model.injury] absent_mode = "present_share"` (an OUT
player who already missed games is still handed out, for the share of each teammate's usage sample he played in),
`[model.qb] zero_backups` (non-starting QBs project 0; warns when a team has no starter flagged), `[model.calibration]`
(lose 28% of each point above 16, RBs also 12% above 8; refit with `src/fit_calibration.py`), `[model.dst.flatten]` (DST
mean from opponent implied total and salary only). All in `project.adjust`. Week 4/5 skill RMSE 7.99 -> 7.61 and
8.65 -> 7.94. Cap test (model-only, new code): week 5 avg 113.2 / 116.6 / 120.0 at 25 / 32 / 40, week 4 105.1 / 103.9 /
103.1: split, default stays 25 pending Doug's decision. TE-in-flex (45%) comes from the 22-RB pool, TEs counting as
stack receivers and the single-draw objective, not from the cap or inflated TE projections; unchanged.
Week 6 is model-only again with `[shadow]` recording Doug's reads (`config/2026-w06/week.toml`, to be filled).
Second pass (section 7): calibration `mode = "shift"` (mean only; uncalibrated 16+ ceilings were right at 10.9% beat-p90,
13.0% after); log(actual ownership) adds ~1.3 pts per log unit beyond the entered projection (0.84 on week-6 code);
second RB per team and no-cap runs earned nothing, draw weight 40% was +1.0 / +1.8 (not adopted).
`[[status.trade]]` (player, from, to, new_target_share, first_week_factor): old team = first-time OUT in full, new team =
his share of targets taken pro rata; missing share stops the run. Untraded team mismatches only print a warning.
`[optimizer.starters_min_proj]` exists (off).
Third pass (section 8), Doug's week-6 defaults: cap 25, draw weight 40% (`mean_weight = 0.6`), no second RB, mean-only
calibration, plus `[model.spread] RB = 1.376` (RB draws widened around an unchanged mean; RBs beat their p90 14.7% ->
9.8% on 2025 wks 4-18 leave-one-week-out; refit with `src/fit_spread.py`; week 5 -0.6, week 4 +0.6). TE (13.7%) and QB
(11.9%) are also short and not widened. Week-4 gap measured: model-only 104.9 -> Doug's stack teams/BUF rule/Q allowed
107.5 -> overrides 107.8 -> red+yellow 110.8 -> green 112.1 (reads +4.6; entered 111.3). Harrison trade set at
`new_target_share = 0.15`, `first_week_factor = 0.7`, copied under `[shadow.trade]`.
Fourth pass (section 9), from the history refit, all adopted under Doug's rule (no week worse by > 1 point of average):
`top_slope = 0.36`; `[model.injury] routing = "position"` + `[model.injury.position_share]` (OUT/traded player's volume
split by his position first: WR tgt 77% same / 16% other, RB car 94/1, RB tgt 70/0, TE tgt 46/4; `usage.routes`);
`[model.spread]` tapered `{low, top}` per position between `[model.spread_taper]` from 12 to 20 (QB 1.50/1.00, RB 1.43/1.04,
WR 1.23/1.00, TE 1.22 flat; `src/fit_taper.py`). **Caveat flagged to Doug:** top-1% lineups went 1 and 4 (weeks 5, 4) to
0 and 0 with all three on (routing cost week 4's, taper week 5's), and the taper alone fails the rule on week 4 (-1.2).
Fifth pass (sections 9.1 and 10). **Rule from Doug (Oct 12): every lineup test reports average, top-10% count, top-1%
count and best score, and no change is adopted automatically; Doug and Claude decide.** Routing and tapered spread are on
by default but Doug has not yet confirmed them. The lost top finishes were reshuffles (week 4: same exposure to the big
scorers, but lineups holding 3+ of them fell 17 -> 6; week 5: one lineup lost Gibbs). Inside a position the split is NOT
pro rata: with a WR out, the top remaining WR gets ~20% of the gain (pro rata 57%), depth players 60% (14%); candidate fix,
not changed. `[model.opponent]` (dfs/opponent.py, `fit_opponent.py`): defence-vs-position tilt beyond the defence's overall
level, built and OFF: RMSE 7.251 -> 7.247 on 2021-2025, adjustments ~0.2 pts typical, 2.2 max. By-product, untested: WR/TE
projections over-react to the implied total (coefficient about -0.33).
Sixth pass (section 11) and **week-6 model freeze, tag `week6-model-freeze`**: after it only week-6 inputs change
(statuses, reads, lines, Guru, trade). Doug kept routing by position and the tapered spread; opponent adjustment off;
WR/TE implied-total sensitivity is a week-7 item. Depth-rank split inside a position built and OFF
(`[model.injury] within_position = "depth_rank"`, `depth_rank_positions`, `*_rank` shares in `position_share`;
`usage.rank_weights`; `src/fit_depth.py`): WR out 20/20/60 to largest/second/third-and-lower, RB carries 58/33/10.
History (2021-2025 absence games, players moved 1+): RMSE 6.90 pro rata -> 6.72 depth, all from lowering the
established teammate; depth players are over-raised (5.1 projected, 3.6 actual; Derius Davis reached 7-8 week-5
lineups and scored 0) and lead backs are under-projected (Allen, Warren go back down). Recommendation given to Doug:
WR only, via week.toml. Same test: routing by position is NOT more accurate than the old 80% rule for moved players
(6.74 vs 6.59; better with an RB out, worse with a WR or TE out).
Doug's call after section 11: week 6 runs the depth split for WRs only, set in `config/2026-w06/week.toml` (a config input;
defaults.toml stays pro rata). `exposure.csv` has a `Routing_bump` column (proj.csv `RoutingBump`): points each player's
projection gained from injury / trade redistribution, so depth players lifted into lineups can be spotted and red-listed.
It is report-only: added after the freeze tag, draws verified identical before and after.

## Week 6 preliminary run (Tue Oct 13) — inputs only, model frozen
Slate: 10 games, 20 teams (byes CIN, DET, MIA, MIN; off-slate SEA@DEN Thu, HOU@JAC London, DAL@GB SNF, WAS@SF MNF).
Houston is off the slate, so Harrison is not in the player list: only the Arizona side of the trade applies, and the
trade entry got `position = "WR"` so his targets route by position. `data/2026-w06/lines.csv` and `[stacks.weights]`
are PRELIMINARY (nflverse schedule spread_line / total_line); `[status]` mirrors FanDuel's Oct 13 tags (O -> out,
Q/D -> questionable; listed so the O players' volume is redistributed). All three are replaced before the final run.
Preliminary optimizer run in `weeks/2026-w06/prelim/` (no upload file kept); Doug's review sheet is
`data/2026-w06/review_sheet.xlsx` (untracked: *.xlsx is ignored).
Doug, Oct 13: IR players with real 2026 volume (3+ blended targets + carries a game, 16 of them) are listed out as
well, so their volume is handed out under present_share (Kamara +3.1 for Etienne, Hubbard +2.4, NE WRs ~+2).
Harrison off the slate was checked: `data.trades` returns him with share 0 and the configured position, and
`usage.trade_volume` hands 93% of his 4.19 blended ARI targets to his old teammates (WRs 3.23 by depth rank, TEs
0.48, RBs 0.19; ARI total 46.3 -> 46.0 a game). No code change was needed (freeze intact); test added in
tests/test_routing.py. The Houston side and `[shadow.trade]` stay in week.toml, inactive until Houston is on a slate.
`analyze_results.py` does not read `[shadow.trade]`: that read is scored by hand.
Open for the final run: starting-QB calls for BAL (Huntley flagged, Lamar Q projects 0), CHI (Bagent flagged,
Williams Q, Keenum split week 5) and ATL (Penix Q, so ATL cannot be stacked).

**Pick up Friday Oct 16 (state at end of Oct 13: head 4052ead on origin/main, working tree clean):**
1. `[status]` in `config/2026-w06/week.toml`: replace the FanDuel-tag lists with Friday's report (week-5 convention:
   Out and Doubtful -> out, Questionable -> questionable). Keep the 16 IR players listed out (Doug's call) unless he
   says otherwise; re-download `fd_players.csv` if FanDuel has updated it (salaries / tags).
2. `[status.starting_qb]`: Doug's calls for BAL (Lamar or Huntley), CHI (Williams, Bagent or Keenum), ATL (Penix),
   and confirm TB (Jalon Daniels, Mayfield out).
3. Saturday: replace `data/2026-w06/lines.csv` (currently nflverse schedule lines, marked PRELIMINARY) with current
   lines and redo `[stacks.weights]` with the same formula.
4. Doug's colours from `data/2026-w06/review_sheet.xlsx` (Color column): red and yellow -> `[prefs]` (applied),
   green -> `[shadow.green]` (record only). Candidates flagged to him: Kaden Wetjen (PIT, 5.2 all from routing),
   Reggie Virgil (ARI, 7.3 off one game). Guru screens -> `[contest.guru]` if he uses it.
5. Final run goes to `weeks/2026-w06/` (not `prelim/`), with the 149-lineup entry files if he has a free entry.
   The review-sheet builder was a scratch script (not in the repo): pool = `optimize.eligible_pool`, columns Player,
   Team, Opp, Pos, Salary, Proj, Value_per_1k, Implied_total, Routing_bump, Own_proj_%, Lineups, Color, sorted by
   position then projection, second tab `held_out_Q`.
6. Before the first slate Houston is on: ask Doug whether Harrison's `first_week_factor = 0.7` still applies (he
   will have played one Houston game), and score `[shadow.trade]` by hand (analyze_results.py does not read it).

## Week 6 final run (Sun Oct 18) — done 11:35 with Doug's reads (10 red, 9 yellow, no green); entered as below
Inputs done (uncommitted): Sunday `fd_players.csv` (Tuesday's kept as `fd_players_tue.csv`; salaries unchanged, 42 tag
changes), `lines.csv` from nflverse updated 08:15 CT Sunday (no longer PRELIMINARY: BAL -4.5 -> -3, PHI -1.5 -> +3,
CHI/ATL total 49.5 -> 52.5; PIT@TB flat, Mayfield was already out Tuesday), `[stacks.weights]` rebuilt, Doug's
Sunday `[status]` and `[status.starting_qb]` (BAL Huntley, CHI Williams, ATL Penix, TB Daniels, PHI McKee, CLE Watson).
QBs out (Lamar, Hurts, Mayfield) are left to FanDuel's tags, not listed: listing a QB out hands 80% of his carries to
his skill players. Brenen Thompson (LAC, FanDuel Q, not on Doug's list) excluded by Claude. Tanner McKee projects 0
(no passing sample, overrides cannot scale zero sims), so PHI cannot be stacked (2 lineups reallocated).
Review run in `weeks/2026-w06/review/` (upload.csv deleted on purpose); sheet `data/2026-w06/exposure_review.xlsx`
(149 = lowest-projected lineup dropped, Color column empty; builder script was scratch). Free entry confirmed by Doug.
**Next:** Doug's reds -> `[prefs] red`, yellows -> `[prefs.yellow]` with his sheet's Lineups numbers (record red under
`[shadow.red_lineups]`), greens -> `[shadow.green]`; then `model.py` is not needed again (status unchanged), run
`optimize.py --week 2026-w06` (main folder) and write the 149 files (`entered_upload_149.csv`, `entered_readable_149.csv`,
`entered_exposure.csv`). Lock noon CT; Doug wants lineups by 11:00.

## Week 6 (2026-w06) result — see docs/week6_review.md
149 model lineups (Doug changed 3 by hand to spend leftover salary, +60.9 pts) + 1 free entry (Doug's own lineup) in
the Pooch Punt (571,917 entries; no other contest). Model avg 104.5 vs field 110.7; best 158.4 (Maye stack, rank 3,975,
top 0.70%); 1 in top 1%, 8 in top 10%; winner 189.96. Won $5.96 on $7.45, net -$1.49; running total since week 4 -$3.88.
Reads as lineups: red +1.4/lineup, yellow -0.5 (Penix fade wrong; ATL best stack). RB again the gap (Walker). 20+ tier
+7.8 (n 5; third week of +5-8); WR r -0.02; DST r 0.11; ownership MAE 1.3, mid-priced chalk missed again (Likely 10% vs
38%). Q exclusion cost nothing (1 rostered slot behind an excluded Q). 14 lineups left $3,000+ (all late in the build,
22 players at the 25 cap): salary-floor test in the review section 8. Harrison (London): 4 of 32 targets (12.5%) vs
read 0.15 / applied 0.105, but on 12 snaps of ~59 (Doug, from a game page): keep a factor below 1 in week 7.

## Week 7 prep (Oct 18) — see docs/week7_prep.md
Adopted on Doug's instruction, both ON in defaults.toml:
- **Name matching fix** `[model] skip_defense_names = true` (`data.no_offense` in `load_stats`): defensive / specialist
  stat rows with no attempts, carries or targets are dropped before name matching (Michael Carter II, PHI CB, had
  matched Michael Carter, TEN RB). Two-way players with touches (Travis Hunter) kept. Weeks 4-6: only Carter (3.5 / 2.6
  -> 0) and Marcus Jones (0.8 -> 0) really change, never in a lineup; everything else moves <= 0.4 from the shared
  random stream (proven). `tests/test_names.py`. FanDuel has no gsis id, so matching stays name-based.
- **Salary floor** `[optimizer] min_salary = 59000`, `floor_cap_overflow = 3`. **Doug approved cap relief to 28 for
  salary-floor lineups only (week 7).** Relief only for players at the standing 25 cap (not yellow / player_cap), only
  when a lineup cannot otherwise reach the floor; else the lineup is built without it. Weeks 4-6 pin `min_salary = 0`.
  Week 6 with the repo version: 104.2 / 6 / 1 / 158.4 (scratch version that also relieved yellow caps: 10 / 2).
Recommended, not adopted (Doug and Claude decide): WR/TE implied-total term (WR b -0.34, TE -0.27, mean-only; slope
refit 0.357 = current, keep); history 20+ gap +0.17 -> -0.04, live weeks 4-6 +3.1 -> +2.8. Live level bias +1.5 vs
history +0.3 is mostly players scoring 0 (9.7% live vs 3.5%: history rows only hold players who played). Ownership:
Guru / cheap-new-role flags / sharpness do not fix the chalk miss (15%+ MAE 12.2 -> 12.1 at best); record full Guru
lists weekly. Fallback players with no stats (Phil Mafah, FPPG 9.9 from one game, projected ~10.6, scored 0 x3) are a
risk if their starter sits. Projection draws share one random stream: per-player seeds would cut test noise.
`config/2026-w07/week.toml` is a template: HOU is on the main slate (hosts NYG), Harrison trade active with Doug's read
`new_target_share = 0.15`, `first_week_factor = 0.5` (12 of ~59 snaps in London), copied to `[shadow.trade]`.
Doug's decisions (second pass, Oct 18): floor kept as built (no relief for yellow caps); slope stays 0.36; ownership
flags dropped (he records full Guru lists when he uses it). Built in the second pass (docs/week7_prep.md sections 6-7):
- `[model.implied_sensitivity]` (OFF, `project.implied_shift`): WR mean x (1 - 0.34 x (implied/22.5 - 1)) after the
  calibration; TE = 0. Lineup test (floor on): avg +4.2 / +0.9 / -1.3 on weeks 4/5/6, top-10% 11->22 in week 4.
  Doug turned it ON for week 7 (Oct 18); weeks 4-6 pin it off.
- **Role guard ON** `[model.role_guard]` (`project.role_guard`): skill players with no current-season stats project 0
  unless in `[overrides]` (warning lists them); WR/TE under 3 targets + carries a game in 2026 games (pre-routing) project
  0. RBs stay out of the floor (Doug, Oct 18; inherited RB jobs get real work: Bam Knight 17 touches). Weeks 4-6: 43 entered slots removed, scored 1.0 (proj 5.9); lineups +0.1 / +0.8 / -0.1;
  blocked Thornton (KC, 28.6, never rostered). Weeks 4-6 pin it off. proj gains RoleVol, NoData, RoleGuard.
- **`[names.aliases]` ON** (nflverse -> FanDuel name): Josh/Joshua Palmer, Marquise/Hollywood Brown, Matthew/Matt
  Hibner, Nicholas/Nick Singleton, Mitchell/Mitch Tinsley, Andrew/Drew Ogletree. The guard's no-data warning is the
  place new aliases show up: check it every run.

## Week 7 run checklist (ALL DONE: step 6 graded Oct 26, docs/week7_review.md; see "Week 7 (2026-w07) result")
Steps 1-2 and the preliminary parts of 3-6 are DONE (section "Week 7 preliminary run"). Remaining:
1. DONE Oct 22 for colours (`data/2026-w07/review_sheet_reviewed.xlsx`). Pool lists loaded (ranked). **Doug, Oct 22:** pool cap 45 for week 7
   (shadow test; `[pool] raise_cap_to = 45`), model cap 26, then 27 after the extra receivers (stays
   marked PRELIMINARY until the final run).
2. DONE Oct 23 (see "Week 7 Friday run"): statuses, `[status] active`, TB = Mayfield, Harrison starter override,
   Mumpfield red and Godwin yellow cleared, Kyren forced min 15, Jones left at 14.1, no Estime / SF reads. Sunday (DONE Oct 25: Lamar OUT, left Q so
   BAL kept as built with Huntley; Nacua Q, kept excluded): **Lamar** (Doug decides; if he plays, Huntley's 6 lineups are dead: move Lamar out of questionable,
   set `[status.starting_qb] BAL`), **Nacua** (if ruled OUT, move him from questionable to out and rerun model.py).
   Was: Friday's report (check Nacua, hurt in practice Oct 22; Adams already out) -> `[status]` (replace the preliminary FanDuel-tag lists; Out/Doubtful -> out, Questionable ->
   questionable, IR players with 3+ targets + carries a game out, QBs out left to FanDuel tags) and
   `[status.starting_qb]` (BAL: Lamar Q, Huntley flagged; TB: Mayfield Q). Re-download `fd_players.csv` if FanDuel
   updated it. Then Doug's Estime (CLE RB, no 2026 data) and SF override reads, if any.
3. DONE Oct 25. Saturday / Sunday: replace `data/2026-w07/lines.csv` (PRELIMINARY nflverse lines) and rebuild `[stacks.weights]`
   = round(2 x (implied - 16)), min 1. Keep `[stacks] extra_receivers = ["Christian McCaffrey", "Kyren Williams",
   "Aaron Jones Sr."]` (Doug's reads). Mumpfield is no longer red (Doug, Oct 23): LAR stacks use Kyren / Higbee / Mumpfield.
4. DONE Oct 25. `model.py`, read the role-guard warning (new names = no 2026 snaps or a missing alias) and team-mismatch warnings.
5. DONE Oct 25 (PRELIMINARY comments on `exposure_cap` still in week.toml; cap 27 is final). Final `optimize.py --week 2026-w07` (main folder; check the floor line), the control
   `optimize.py --week 2026-w07 --subdir model_cap45 --cap 45` and `optimize.py --week 2026-w07 --pool`
   (shadow, `weeks/2026-w07/pool/`; pool players auto-raise to 45, Doug's week-7 setting). Model cap is 27: if any set
   stalls after Friday's statuses, stop and ask Doug (don't raise caps on your own). Drop the PRELIMINARY marks on
   `exposure_cap`. **Doug has a free entry (confirmed Oct 23): write the 149 files for the model set.** Final model run goes to the
   main folder (Friday's preliminary model set is in `prelim/`). Enter the model's lineups only;
   keep upload.csv in all three folders (grading reads them).
6. After the slate: `convert_results.py`, `[contest] field_size`, `analyze_results.py` (`pool/grade.csv` grades model
   cap 27 (entered), model_cap45 (control) and pool cap 45: avg, top-10%, top-1%, best), `docs/week7_review.md`
   (week-6 format + the three sets, Harrison's trade read and the extra-receiver reads McCaffrey / Kyren / Jones by
   hand; 106 reds incl. TEN / MIA DSTs and the cap-0 yellows), ask Doug for winnings (running total -$3.88 after week 6).
Review sheet recipe (builder is a scratch script, not in the repo): rows = every active player with an empty
`RoleGuard`, sorted by position then Proj; columns Player, Team, Opp, Pos, Salary, Proj, Value_per_1k, Implied_total,
Routing_bump, Role_vol, Own_proj_%, Lineups (from the prelim/review exposure.csv), Status, In_model_pool (Y or the
reason: red, questionable, not the starting QB, depth, projects < 4), Color (reds pre-filled), Pool, Rank; tabs
held_out_Q and notes. Check: Lineups sums to 1,350. **From week 9 also:** `RB_trend` (RBs: team's last 3 games, snap % /
carry share / target share, UP / DOWN; from `data/cache/snap_counts_<season>.csv`) and `RoleDrop` (proj.csv column
from model.py: the switch-3 flag, e.g. "snaps 40% -> 0% last game"; docs/role_guard_tests.md).
Reading it back (Oct 22 lesson): count Pool = Y per position after stripping blanks (cleared Excel cells come back as
" "), compare to the sizes, and before loading list every mismatch (count, unmarked ranks, marked-but-unranked) for
Doug; he prefers to fix the sheet himself so the file matches what was used. Keep the sheet's notes and his run
template on the same Pool marker (the sheet said Y, his template said P).

## Doug's pool mode (Oct 19) — see docs/pool_mode.md
Built on Doug's spec, inside the model. **Deviation he must decide:** his sizes (QB 10, RB 10, WR 10, TE 8, DST 5)
can't fill 150 lineups at cap 25 (375 fillers needed, 150 allowed) and stalled at 138/138/145 at cap 40 on weeks 4-6
(stand-in pools); WR 14 at cap 40 built 150 valid lineups every week (also cap 45 or 2 fillers on week 4). Pool mode
raises pool players to 40 under the standing rule and stops with advice beyond that. Normal model proven unchanged
(week 6 identical, 150/150). **Doug's decisions (Oct 19):** pool sizes QB 10, RB 10, WR 14, TE 8, DST 5 at cap 40;
rank_boost 0.05 stays (ranking optional); auto-raise to 40 fine, beyond that stop and ask; Q pool players held out
unless he clears them Sunday (same as the model). **Week 7 is shadow:** build both sets, enter the model's, grade both.

## Week 7 preliminary run (Mon Oct 19) — inputs only
Slate confirmed: 10 games / 20 teams exactly as in week.toml (byes BUF, JAX, LAC, WAS; off-slate NE@CHI, PIT@NO,
KC@SEA, DAL@PHI). Stats cache now includes week 6. `lines.csv` = nflverse schedule lines downloaded Oct 19 23:23 UTC
(**PRELIMINARY**); `[stacks.weights]` rebuilt from them (DET 24 ... NYG 1). `[status]` = FanDuel's Oct 19 tags (O -> out,
Q/D -> questionable, Q QBs Lamar / Mayfield listed) + 14 IR players with 3+ targets + carries a game in 2026 (Achane
15.3, Jordan Mason 15.0, ...). Preliminary run in `weeks/2026-w07/prelim/` (upload.csv deleted): 150 lineups, all
>= $59,000, no cap relief, mean proj 118.3. Review sheet `data/2026-w07/review_sheet.xlsx` (untracked): every player
passing the role guard (201), columns incl. Role_vol, Status, In_model_pool, Color, Pool, Rank; tabs held_out_Q, notes.
Fixed: `ownership` feature `gained_vol` floored at 0 (Harrison's -1.34 made log1p NaN and every WR projected 0% owned;
training rows never negative, so weeks 4-6 fits unchanged). Found:
- Harrison (HOU): 4 of 32 targets in week 6; projects 4.3 at 0.15 x 0.5; RoleVol 3.4 (just over the floor). ARI side
  hands out his volume although ARI's weeks 5-6 already lacked him (backlog). **Doug, Oct 19: factor 0.7** (10.5% of
  HOU targets; also under [shadow.trade]). proj.csv, prelim and the review sheet (rebuilt Oct 19 evening) use 0.7.
- SF got 0 stacks: Kittle was the only usable SF receiver (Cooks, Watkins, Cowing, X. Smith under the role floor; Deebo
  O, Evans Q; Jennings is MIN, not SF). **Doug, Oct 19: `[stacks] extra_receivers = ["Christian McCaffrey"]`** (also
  under [shadow]). Prelim re-run (with Harrison 0.7): SF 13 stacks = its weight share 13.1, all Purdy + CMC + Kittle;
  mean proj 118.3 -> 118.4; Harrison 4.3 -> 6.0. Week 6 re-built with the new code: identical (150/150 vs entered).
- Kaytron Allen WAS -> MIA (real move) and Jared Wayne HOU -> MIA: **both red** (Doug, Oct 19; also under
  [shadow.red_lineups] with 0 lineups). No trade entry for Allen (Doug wants him in no lineup; WAS on bye, MIA
  teammates unaffected). Both projected under 4, so the eligible pool and the prelim lineups are unchanged.
- Estime and SF override reads: Doug decides after Friday's report.
- Role-guard no-data list (all real, no missing aliases): Josh Johnson (CIN QB), Audric Estime (CLE RB 8.4), Phil Mafah
  (NYG RB 9.6), Jaret Patterson (CLE RB), Michael Bandy, Shedrick Jackson, Devin Culp. CLE RB room thin (Judkins Q,
  Sanders IR): Estime may start.
Next: Doug's sheet (Color -> [prefs] / [shadow]; Pool / Rank -> [pool]), Friday status, Saturday / Sunday lines,
then final model run, `optimize.py` (main folder) and `optimize.py --pool` (shadow), 149 files if free entry.

## Week 7 review applied (Thu Oct 22) — inputs only
Doug's sheet `data/2026-w07/review_sheet_reviewed.xlsx` (untracked; `review_sheet.xlsx` left as built). All 201 names
match proj.csv. Colours: 106 red -> `[prefs] red` (+ `[shadow.red_lineups]`; 28 of them were in 161 prelim slots, incl.
TEN DST 25, MIA DST 24, Ja'Kobi Lane 10, Bartholomew 9, Skattebo 8, Tate 8), 36 yellow -> `[prefs.yellow]` with the
sheet's Lineups (8 of them had 0-1 lineups, so cap round(0.5 x) = 0: Winston, Dulcich, CIN / GB / ATL DST, and depth
RBs Harvey, B. Robinson, Tracy), 59 green -> `[shadow.green]`. Red QBs Lamar and Mayfield stay out even if cleared Friday.
Stats cache refreshed (the Oct 19 download predated SF@WAS MNF): only SF usage changed (McCaffrey 18.2 -> 19.0, Kittle
13.8 -> 14.4, Purdy 21.2 -> 21.0); everyone else <= 0.1 (random-stream noise). MNF: Purdy 100% of snaps, Kittle 89%,
CMC 85% (30.7 pts); none of the three on SF's week-7 practice report (nflverse injuries_2026.csv): no injury.
**Model set:** stalls at 147 at cap 25 (reads leave too few stackable teams: MIN 0 with Bartholomew red and
Addison / Hockenson Q, BAL capped by Huntley yellow 6, ARI / TEN / MIA QBs red, NYG Winston cap 0). Cap 26 is the
smallest that builds 150 (floor relief +3 -> up to 29); relief held at 28 fails at caps 26-28. **Doug, Oct 22: cap 26 used in week 7 because
his reds / yellows limited the stackable teams** (`[optimizer] exposure_cap = 26`, marked PRELIMINARY until the final run). Prelim in `weeks/2026-w07/prelim/` (upload
deleted): 150, mean proj 119.9 (Monday 118.4), salary all $59,000-60,000, 13 stack teams (HOU 28, CIN 19, DET 17, GB 17,
SF 16, LAR 14, ...), 84 players used. Bijan 25 -> 2, Jefferson 14 -> 1, Murray 9 -> 0.
**Pool:** in week.toml `[pool]` (ranked) since Oct 22 evening: Doug re-marked the sheet (Irving added, TE 6-8 added)
and confirmed in chat WR ranks 1-14, DST ranks 1-5 (the sheet still marks 20 WR / 13 DST). CLI run at cap 40 stalls
at 145. **Doug: cap 45 for week 7.** Pool set in `weeks/2026-w07/pool/` (upload deleted): 150, mean proj 122.5
(model 119.9), p90 ceiling 158.1 (154.9), 9 stack teams (HOU 25, SF 24, GB 22, DET 21, CIN 19, CAR 18, LV 13, LAR 6,
TB 2; MIN 0: Jefferson is Murray's only pool receiver), 148 lineups use a filler (Coker 18, Tucker 16, Gesicki 15),
72 players (model 84), 22 lineups identical to the model's. Pool heavier on Harrison, A. Jones, Hubbard, McMillan,
LaPorta, Likely, Egbuka, CLE DST (45 each, model 27-29); lighter on Jeanty, Flowers, DEN DST, Higbee, Dobbins. First marks (superseded) gave QB 17, RB 0, WR 26, TE 12, DST 0; his ranks run QB 1-17, RB 1-19,
WR 1-18, TE 1-17, DST 1-14 (no 13). Provisional reading (scratch only): top N by rank = QB 10, RB 10, WR 14, TE 8,
DST 5, all usable. It stalls at 145 at cap 40; builds 150 at cap 45 (mean proj 122.5, 148 lineups use a filler, 9
stack teams). WR 18 or 2 fillers stall earlier (118 / 133): the capacity check then passes at the standing cap, so pool
mode never raises pool players to 40 (gap: raise is triggered by the arithmetic check only, not by a stall).
**Shadow control set (Doug, Oct 22):** the normal model at cap 45 (same reds, yellows, floor; relief to 48), not
entered: `optimize.py --week 2026-w07 --subdir model_cap45 --cap 45` (`--cap` = this run only, new Oct 22; without it
the prelim reproduces byte-identical). `[grading] extra_sets = ["model_cap45"]` in week.toml: `analyze.pool_report`
grades it beside pool and model in `pool/grade.csv` (`tests/test_grading_sets.py`). Monday grades all three: model
cap 27 (entered), model cap 45 (control), pool cap 45.
Davante Adams (LAR): FanDuel O (hamstring), not IR; in `[status] out`, volume routed (Nacua +1.6, Higbee +1.5,
Mumpfield +1.9). **Nacua: Doug says hurt in practice Oct 22 -> check Friday's report.** Not on nflverse's LAR report
yet. If out (scratch what-if): Kyren 17.7 -> 18.2, Higbee 10.3 -> 11.2, Corum 9.1 -> 9.5, Mumpfield 6.1 -> 8.1 (red),
Stafford 20.8 -> 20.7; the rest of his targets go to WRs the role guard zeroes (Atwell, Whittington, Bachman), so LAR
would have no usable WR (Mumpfield red) and Stafford stacks = Higbee + an extra-receiver RB.
**Extra receivers (Doug, Oct 22):** Kyren Williams (LAR) and Aaron Jones Sr. (MIN) added to `[stacks] extra_receivers`
(also under `[shadow]`). Control and pool rebuilt: LAR 18 -> 17 / 6 -> 19 stacks, MIN 0 -> 10 / 0 -> 14 (all Murray +
Jones + Jefferson); control mean proj 123.2 -> 122.5, pool 122.5 -> 121.9. **Model at cap 26 now stalls at 149**
(reshuffle; no team left for the last lineup); cap 27 builds 150 (scratch preview: mean 119.7, LAR 18, MIN 9).
**Doug: cap 27** (`exposure_cap = 27`, still PRELIMINARY until the final run; relief to 30). Prelim rebuilt = the preview
(150, mean 119.7, HOU 29, LAR 18, CIN 17, DET 16, SF 14, GB 13, MIN 9, ...). Pool rebuilt (fillers now cap 27): 150,
mean 121.9, LAR 17, MIN 14. Control unchanged (own --cap 45).
Practice notes (Wed report, not applied): Irving, Hubbard, Egbuka, Schultz, K. Allen, Montgomery, Waller DNP.

## Week 7 Friday run (Fri Oct 23) — preliminary lines; all three sets built (see 'Doug's decisions' at the end)
Doug's Friday statuses in `[status]` (Out/Doubtful out; uncertain Q = questionable, no redistribution; IR-volume list
kept; 11 off-slate names not listed). New `[status] active` (data.load_slate; `tests/test_status.py`): clears
FanDuel's O/IR tag for players back from IR (Tank Dell, Jordan Mason, Beaux Collins; Dell and Collins have no 2026
data, so the role guard projects them 0). `[status.starting_qb] TB = "Baker Mayfield"` (active per Doug; default
would have started Jalon Daniels; Mayfield is red, so TB is not stacked). Mumpfield's red cleared (Doug); Kyren
Williams = Doug's forced read: `[prefs.green]` 0 + `[prefs.green_floor]` 15 (min 15; floor is max(2 x listed, floor)),
out of `[shadow.green]`, graded as green (applied). Pool WR: Godwin at Egbuka's rank 7, Mumpfield added at 15.
Projections: Nacua 20.8 -> 17.0 (Q), Bijan +4.0 (B. Robinson out), Allgeier +4.3 / Knight +3.3 (Love out), Marks +3.1
(Montgomery out), Godwin +1.9 (Egbuka out), A. Jones 16.2 -> 14.1 (Mason back, 9.5). Control (cap 45) and pool built:
150 each. **Model at cap 27 stalls at 137**: Harrison 6.1 -> 5.8 (Montgomery's routing + stream noise) fell under
Jaylin Noel 6.0 (red), and red players hold depth slots, so HOU's top-3 WR = Collins + two reds; HOU stacks 29 -> ~20.
Scratch: caps 28 / 29 / 30 stall at 142 / 145 / 148, cap 31 builds 150 (Harrison 0); cap 27 builds 150 if Harrison is
a starter (override 6.1, or red players not holding depth: same lineups, Harrison the only new player, 29). Kyren's
floor is not the cause (stalls without it) and never binds (30+ lineups). Godwin still yellow cap 1 (1 lineup in pool).
`weeks/2026-w07/prelim/` held Thursday's set until Doug decided.
**Doug's decisions (Oct 23, later):** new `[prefs.starter_override]` TEAM = [names] (`optimize.starters`; test in
`tests/test_status.py`): named players count as starters on top of the normal depth, red players keep their slots,
red / Q / min_proj still apply; week 7: `HOU = ["Marvin Harrison Jr."]`. Godwin's yellow cleared. Model cap stays 27.
Aaron Jones: Doug left him at 14.1 (no read). Doug has a free entry in week 7: write the 149 files on the final run. Built (no uploads),
all lineups checked against the rules: model `prelim/` 150, mean 119.8, HOU 30 / CIN 19 / SF 16 / DET 16 / LAR 14 /
MIN 9, Harrison 24, Godwin 28, Kyren 30, Mumpfield 23; control 150, mean 122.3, LAR 19, MIN 11, Kyren 45; pool 150,
mean 121.9, LAR 18 (Mumpfield + Kyren 15), MIN 15, Kyren / Mumpfield / Godwin 45. Every MIN stack = Murray + Jones + Jefferson.

## Week 7 final run (Sun Oct 25, done 11:31) — entered: entered_upload_149.csv (free entry confirmed)
Doug: Lamar OUT, BAL kept as built (Lamar left in `[status] questionable`, so no redistribution; Huntley starts by
default, 6 lineups). Nacua Q, expected to play: kept excluded, no redistribution. nflverse lines refreshed (all 10
games moved; CIN@BAL now CIN -3, 46.5: BAL 27.0 -> 21.8, weight 22 -> 12; DET 29.5, weight 27); `lines.csv` marked
FINAL, `[stacks.weights]` rebuilt (round half up). Model cap 27: 150, mean 120.4; 149 file drops lineup 145 (103.7),
checked: header, 149 unique, salary 59,000-60,000, no red / OUT / Q / FanDuel O-IR players. Max exposure 30 = cap 27
+ salary-floor relief 3. Control (cap 45) 150, mean 122.8; pool (cap 45) 150, mean 122.2. Next: checklist step 6.

## Week 7 (2026-w07) result — see docs/week7_review.md
149 model lineups (cap 27, as built) + 1 free entry (Doug's own) in the Pooch Punt (550,210 entries). Model avg 101.1
vs field 103.3; best 151.4 (Burrow stack, rank 9,356); 0 in top 1%, 11 in top 10%; winner 228.78; cash line ~102 (76
of 150 cashed). Won $8.18 on $7.45 (Pooch Punt +$0.73) plus two $0.25 Hail Mary entries ($0 won): net +$0.23,
running total since week 4 -$3.65 (Doug confirmed both, Oct 26).
Four sets (exact ranks): model 101.1 / 11 / 0 / 151.4; control cap 45 98.0 / 8 / 1 / 157.8; pool cap 45 96.1 / 4 / 0 /
148.9; free entry 110.1. Pool vs control -1.9, cap 45 vs 27 -2.9 (better best). Projected vs actual lineup r -0.23.
Reads as lineups (scratch re-runs; analyze_results.py crashed on the shadow-green floor run, 185 forced QB lineups):
red -1.6, yellow -4.8 (QB yellows Nix / Smith / Watson / Penix all 20+; Pollard 38.0 capped at 4), Kyren min -0.8 (never
bound), shadow greens (boost mode) +0.3, McCaffrey receiver -0.3, Mumpfield -0.8 / -0.6 (pool), Godwin -1.3 / -2.5 (pool).
Harrison: 4 of 28 targets (14.3%) on 13 snaps (21%); two HOU games 13.3%. RB -10.8 vs field; TE in flex 78%.
**Josh Jacobs missing**: `fd_players.csv` was the Oct 19 file, never refreshed; Strong (12 lineups) scored 0. Q held
out without redistribution: Hall / Spears sat, B. Allen 19.4 and Pollard 38.0. Floor: no $3k+ lineups, but 21 players
above cap 27 (12 at 30). Role guard: 179 of 216 zeroed players scored 0, no real miss. WR correction neutral. 20+ tier
+4.7; beat-p90 9.8%; DST r -0.09; ownership MAE 1.5, chalk missed again (Golden 12% vs 40%, Coker 10% vs 36%).
Week-8 list in the review, section 6.

## Week 8 prep (Oct 26) — see docs/week8_prep.md
Doug's eight items. Done and ON: floor relief +1 (`floor_cap_overflow = 1`; week 7 pinned at 3); traded player's
old team by present share (`[model.injury] trade_old_team = "present_share"`, ARI double count, weeks 6-7 pinned
"full"); reads mode (red applied, yellow + green shadow); Harrison 0.15 / 0.9 in `config/2026-w08/week.toml`;
`assign_forced` scales forced green QBs to fit (week-7 crash) and `reads_lineups` survives a failed run;
`src/diff_players.py`. Built and OFF: `[optimizer] flex_te_max_share` (TE-in-FLEX cap). Built and ON (Doug, Oct 26):
`[model.injury] questionable_routing` at `questionable_inactive_prob = 0.45` (a Q player's volume to teammates in the
draws he sits; Doug's Q lists sat 12 of 26, history Q + DNP 45%, all Q 24%). Tapered TE spread
tested (config only), not adopted. Lineup tests weeks 4-7 (`weeks/2026-w07/backtest_week8_prep.csv`): TE taper
-0.7 / +0.5 / -0.2 / +0.2, FLEX mix unchanged; TE cap 35% -1.1 / 0.0 / -0.4 / week 7 infeasible at cap 27 (builds at 29);
Q routing -0.1 / 0 / -0.2 / -0.2 with top-10% +3 / 0 / +1 / 0, top-1% +1 in week 4 (recommended at 0.45); relief +1
-2.2 / 0.0 / -0.7 and **week 7 at cap 27 stalls at 147** (builds with +2, cap 28, or yellows shadow at cap 25).
Week 7's 78% TE-in-FLEX was mostly the RB / WR yellows: with yellows off it is 56%.
**Week 8 schedule:** byes HOU, NO, NYG, SF; CAR@GB Thursday; likely main slate 11 games / 22 teams (BAL@BUF,
TEN@CIN, ARI@DAL, MIN@DET, IND@JAX, LV@NYJ, CLE@PIT, ATL@TB, LAC@LAR, KC@DEN, NE@MIA). Harrison (HOU) and Jacobs (GB)
are not on it. **Doug's decisions (Oct 26):** pool kept for weeks 8-9 (shadow), then reviewed; Q routing ON at 0.45;
no extra receivers carried over (he adds them per week); cap relief +2 (not +1). Harrison 0.15 / 0.9 and Jacobs' read
wait for week 9. **Week 9: McCaffrey left week 7 injured (SF bye in week 8): check his status before the week-9 run.**

## Week 8 preliminary run (Tue Oct 27) — inputs only; checklist steps 1-2 DONE
Slate confirmed: 11 games / 22 teams as planned (552 players, `fd_players.csv` downloaded Oct 27 18:50; keep it as the
base for Friday's diff). Stats cache through week 7 (all 28 teams incl. MNF). `lines.csv` = nflverse lines Oct 27 23:56
UTC (**PRELIMINARY**); `[stacks.weights]` DAL 29, BUF 26, CIN 25, JAC 24 ... TEN / CLE 4. `[status]` = FanDuel tags
(Kattus O; 25 Q incl. QBs Lamar and Carson Beck) + 13 IR players with 3+ targets + carries a game (Achane 15.3, Adams
8.2, ...). Prelim in `weeks/2026-w08/prelim/` (upload deleted): 150 at cap 25, no cap relief, mean proj 118.7, all
rules checked, FLEX RB 73 / WR 37 / TE 40, 22 stack teams (DAL 14 ... CLE 2). Review sheet `data/2026-w08/review_sheet.xlsx`
(220 rows, Lineups sum 1,350; builder is a scratch script). Largest routing bump: Ollie Gordon II +4.3 (Achane out).
Role-guard no-data list: Buechele, Gabriel, Browning, Josh Johnson (backup QBs), Estime, Hodgins, Shedrick Jackson,
Patterson: no missing aliases.
**Doug's decisions (Oct 27):** TB = Mayfield (`[status.starting_qb]`; 14.9, all 8 TB stacks). **Cameo rule fixed**
(`[model.qb] cameo_rule = "backup_only"`, `data.cameo`, `tests/test_cameo.py`): a QB row under `min_attempts` is
dropped only when a teammate QB threw more in that game (Mayfield was TB's only QB in week 7, 11 attempts, so the old
rule made Daniels the starter). Weeks 4-7: no 2026 row and no starter changes; 2025 prior rows change for ~7 QBs
(Lamar, Darnold, Love, Mariota, Dart, McCarthy, Huntley), so weeks 4-7 pin `cameo_rule = "any"` to re-run as entered.
**Ties (Doug, Oct 27, later): a tie for the team's most attempts (under 15) is a cameo for both QBs** (2025 wk 16
Lamar / Huntley 10 each; without it Huntley fell 18.0 -> 16.0). Week 8 vs the old rule: only Mayfield / Daniels
change (rest within 0.2, stream noise). Prelim and sheet rebuilt: 150, mean 118.6, FLEX RB 74 / WR 37 / TE 39. Allen / Wayne: Doug marks them on the sheet if he wants them out. BAL / Lamar: after Friday.

## Week 8 review applied (Thu Oct 29) — inputs only; pool loaded (all 97 P, Doug)
Doug's sheet `data/2026-w08/review_sheet_reviewed.xlsx` (untracked; `review_sheet.xlsx` left as built). All 220 names
match proj.csv. Colours typed as "red": **118 red, 0 yellow, 0 green** -> `[prefs] red` (applied) + `[shadow.red_lineups]`
(40 of them held 256 prelim slots: Mason 25, Warren 20, B. Allen 13, O. Cooper 12, DET DST 11, Johnston 11, ...; red QBs
Geno Smith, Penix, Rodgers, Nix, Willis, Ward and more; Allen / Wayne red). **Pool:** 97 rows marked P, but only 47 ranked
and the ranked ones are exactly the target sizes (QB 10, RB 10, WR 14, TE 8, DST 5; ranks 1-N, no gaps); the other 50 P
rows have no rank. Asked Doug which is the pool; with the ranked 47 only, Mayfield / Mahomes / D. Jones have 0 own
WR/TE in the pool, Allen / Lawrence 1, Goff 1 usable (St. Brown Q, ranked WR 4, held out). Not loaded until he answers.
Rebuilt with the reds (no model.py rerun: statuses unchanged): **model `prelim/` 150 at cap 25** (6 lineups used floor
relief, max 27), mean 119.2 (Oct 27: 118.6), 15 stack teams (DAL 21, BUF 20, CIN 18, JAC 15, LAR 11, BAL 10, NE 10, ...);
NYJ / PIT / ATL / DEN / MIA / TEN QBs red and LAC with no usable receiver, so 29 stack lineups reallocated. FLEX TE 84 /
RB 47 / WR 19 (was TE 39 / RB 74: 60 RBs red). **Control `model_cap45/` 150**, mean 120.5, same stack counts, 109
lineups identical to the model's, max exposure 40 (Nacua). Upload files deleted (Doug: no uploads yet).
**Doug, Oct 29 (later): pool = all 97 P players**; the 47 ranked get the rank boost, the 50 unranked are members with no
boost (new `[pool] ranked_top`, `tests/test_pool.py`; pool.py only, model and control untouched). Sizes QB 17, RB 19,
WR 31, TE 18, DST 12; held out Q: Lamar, St. Brown, Rice, Egbuka, DJ Moore, McConkey. Short of two pool receivers:
Daniel Jones (Downs only: 3 stacks, with a filler TE) and Herbert (none: LAC dropped, 0 lineups). **Pool `pool/` 150 at
cap 25** (no raise; 4 lineups floor relief to 27), mean 118.9, 15 stack teams (DAL 18, BUF 16, CIN 15, JAC 14, LAR 12,
NE 12, BAL 11, DET 11, ...), 10 lineups use a filler (Engram 6, Mallory 4), 838 slots ranked / 502 unranked players,
20 lineups identical to the model's. Unused: Herbert, Mason Taylor. Upload deleted. Rank 10 boost = 1.00 (linear to
the last ranked, as in week 7).

## Week 8 Friday run (Fri Oct 30) — statuses applied; preview sets built (not committed)
`fd_players.csv` = Friday's download (Oct 27 file kept as `fd_players_oct27.csv`). Diff: 0 salary changes, 0 added,
Demercado removed; tags cleared: Lamar, St. Brown, Rice, DJ Moore, Beck, A. Jones, Warren, J. Wright, Nwangwu; Egbuka /
B. Robinson Q -> O, Briscoe O; 22 new Q (Pickens, A.J. Brown, M. Wilson, Meyers, Tate, Allgeier, Kincaid, Kelce, ...).
FanDuel has no D tags. Rotowire report `data/2026-w08/injuries_rotowire_2026-10-30.docx` (Friday practice notes / coach
quotes) agrees with FanDuel except **DJ Moore**: Rotowire Q (shoulder), FanDuel untagged -> kept Q. `[status]` = FanDuel
O/Q + DJ Moore + the IR-volume list. **`[status.starting_qb] BAL = "Lamar Jackson"`** (default would start Huntley, BAL's
week-7 QB, and Lamar would project 0; week-7 checklist rule). Projections: Lamar 18.6, Huntley 0, St. Brown 17.9, Rice
13.2, A. Jones 12.4, Warren 9.8; new Q players ~-45% (routing), Stevenson +2.1, Bijan +1.6, Irving +1.5.
Preview sets (untracked, uploads deleted): model `friday/` 150 at cap 25 (10 lineups relief to 27), mean 120.3 (prelim
119.2); control `friday_cap45/` 150, mean 121.7; pool `pool/friday/` 150 at cap 25, mean 120.5. All 150 lineups differ
from the prelim in each set. ARI no longer stacked (M. Wilson Q). `prelim/`, `model_cap45/`, `pool/` untouched (Oct 29);
`proj.csv` / `sims.npy` are Friday's.

## Week 8 final run (Sun Nov 1, done ~10:55 CT) — entry file: weeks/2026-w08/entered_upload_149.csv (free entry)
`fd_players.csv` = Sunday 10:37 CT download (Friday's kept as `fd_players_fri.csv`). Diff vs Friday: 0 added / removed /
salary changes, 27 tag changes. Doug's sheet re-read: **5 reds cleared (Rodgers, Geno Smith, Penix, Nix, Keenan Allen),
none added -> 113 red**; pool unchanged (97). Sunday status rule: inactive / FanDuel O-NA-IR -> `out` (Breece Hall NA,
RJ Harvey IR, Henderson, A.J. Brown, Spears, Tate, Turpin, Gould, B. Thompson O; Skowronek still Q on FanDuel but
reported inactive); FanDuel-cleared Q players -> active (1pm: Love, Allgeier, Ray Davis, LeQuint Allen, Pickens,
M. Wilson, Meyers, Ridley, DJ Moore, Kincaid, Ian Thomas; **4pm games, inactives not out before the upload: McConkey,
Tre' Harris, M. Washington, Wayne, Kelce, Dulcich, Kacmarek taken as active on FanDuel's cleared tag**, 12 of 149 lineups
hold one, Kelce 8). Still Q on FanDuel, kept Q: Gainwell, Zaccheaus, Schoonmaker, Ogletree, Geers, DJ Rogers, Waddle,
Whittington, Parkinson. Jack Bech off `out` (IR tag cleared, reported playing). Lamar active (not on BAL's inactive
list): BAL starter stays Lamar (18.7, 10 stacks). Lines FINAL (nflverse 16:42 UTC: CIN -13.5, NE total 41.5, TB/ATL
43.5 ...); `[stacks.weights]` rebuilt (DAL 30, CIN 27, BUF 26, JAC 25 ... TEN 1). Projections: Pickens 8.0 -> 14.5,
M. Wilson 7.0 -> 12.3, Kelce 5.4 -> 9.9, Kincaid, Meyers, DJ Moore ~+4 (Q discount gone).
Sets (all rules checked: slots, $59-60K, no red/out/Q/FanDuel-tagged, no duplicates, stack + bring-back, DST): model
150 at cap 25 (4 lineups relief to 27), mean 120.0; **149 file drops lineup 126 (104.1), mean 120.1**; 18 stack teams
(DAL 18, CIN 15, BUF 15, JAC 13, LAR 10, BAL 10, ...); FLEX TE 95 / RB 32 / WR 22. Control `model_cap45/` 150, mean
121.1; pool `pool/` 150 at cap 25 (27 fillers), mean 120.1. First kickoff 12:00 CT (1:00 ET; DST ended Nov 1).

## Week 8 (2026-w08) result — see docs/week8_review.md
149 model lineups (cap 25, entered unchanged: all 149 matched `entered_upload_149.csv`) + 1 free entry (Doug's own,
111.7) in the Pooch Punt (566,416 entries). Model avg 106.4 vs field 120.2 (-13.8); best 190.4 (Burrow stack, rank
8,591); 0 top-1%, 10 top-10% (all CIN stacks); winner 258.38; cash line ~120 (39 of 149 cashed). **One-QB slate: Burrow
45.5, in 98.3% of the top 1,000; we had 15 CIN stacks (weight share, 10.1% vs 13.2% owned), avg 167.8; the other 134
averaged 100.1.** Won $4.57 on $7.45: **net -$2.88, running total -$6.53** (Doug, Nov 2: no other entries; the week-7
payout tiers give $4.52 on our ranks). Four sets (exact ranks): model 106.4 / 10 / 0 / 190.4; control cap 45 107.4 / 13 / 0 /
190.7; **pool 108.0 / 17 / 1 / 197.1 (rank 5,264), best set for the first time** (16 CIN stacks at 176.0); money
as-if (week-7 tiers) $4.52 / $4.91 / $5.32+. Two weeks: pool vs control -1.9, +0.6; cap 45 vs model -2.9, +1.2.
Reads as lineups (re-run as entered = 150/150): red +0.3; **clearing the 5 Sunday cost -2.6** (Rodgers 5.9, Penix 2.1
right as reds; Geno 19.0, Nix 19.3 wrong); Ward / Willis red no effect (identical lineups; Ward 29.3 at proj 10.2).
Reds as a group 4.93 projected / 4.96 scored; vs non-reds at same position / salary (proj 4+) +0.8 vs +0.9: no
signal. Big red misses Braelon Allen 25.3 (25% owned), Warren 23.8; hits Mason 2.0, Cooper 0 (15% owned).
Sunday calls right: 1pm cleared Q +1.8 a lineup over projection (M. Wilson 25.8 in 27, Pickens 5.8 in 21); 4pm cleared
all active; kept-Q and outs cost nothing. **Lamar 1 snap, 0.0** (Huntley 10 snaps, Fagnano 21 att.): BAL 10 stacks 67.3.
TB threw 3 passes (11 in week 7): Godwin / Otton 0. 75 of 149 lineups held a non-DST zero (Flowers 27, Tucker 25,
Ferguson 18 hurt, Godwin 12). RB -12.6 vs field (4th week), FLEX TE 64%. Calibration: 20+ tier +0.3 (first good week),
14-20 +2.5, beat-p90 7.7%, DST r 0.40, ownership MAE 1.2. Flags only: WR over-projection 2nd week (proj 8+ 11.5 vs
9.7; 24+ totals still +1.6 after the correction), routing bumps 10.1 -> 8.3, spread no pattern. Week-9 list: review
section 7.

## Week 8 run checklist (2026-w08)
**State Nov 2: ALL DONE (step 5 graded, docs/week8_review.md; see "Week 8 (2026-w08) result"). Next = week-9 prep.**
Earlier: **State Nov 1: FINAL RUN DONE (see "Week 8 final run"); next = step 5 after the slate.** Earlier: **State Oct 30: Friday DONE (see "Week 8 Friday run"). Next = Sunday: re-download `fd_players.csv` (keep Friday's as
`fd_players_fri.csv`) and diff; FINAL lines + `[stacks.weights]`; after inactives (~10:30 CT) apply the Sunday status rule
below, `model.py`, then the three final sets. **Doug has a free entry in week 8 (confirmed Oct 30): write the 149 files for the model set
(`entered_upload_149.csv` etc., drop the lowest-projected lineup).**
**Sunday status rule (Doug, Oct 30): after inactives, every player on `[status] questionable` who is ACTIVE comes off the
Q list before the final run (standard treatment, no hand adjustments); inactive ones move to `out`. Doug makes the calls
on the Friday non-practisers (A.J. Brown, Henderson, Spears, Tate, ...). Re-check BAL = Lamar.**
1. FanDuel player list: download when the slate opens (`data/2026-w08/fd_players.csv`); **re-download Friday and
   Sunday morning**, keep the earlier file, run `python src/diff_players.py <earlier> <new>` and report added /
   removed players and new tags to Doug before re-running `model.py`. Confirm the slate against week.toml's list.
2. Preliminary run (week-7 recipe): stats cache refresh (`fetch_stats.py`, week 7 in), PRELIMINARY nflverse lines ->
   `data/2026-w08/lines.csv` and `[stacks.weights]` = round(2 x (implied - 16)), min 1; `[status]` from FanDuel tags +
   IR players with 3+ targets + carries a game; `model.py`, read the role-guard and team-mismatch warnings; prelim
   optimizer run in `weeks/2026-w08/prelim/`; review sheet (recipe in the week-7 checklist). Check the FLEX mix.
3. Doug's sheet: red -> `[prefs] red` (+ `[shadow.red_lineups]`), **yellow -> `[shadow.yellow]`**, green ->
   `[shadow.green]`, Pool / Rank -> `[pool]` (pool kept weeks 8-9). Extra receivers only if Doug names them.
4. Friday statuses (DONE Oct 30), Sunday lines (FINAL), **Sunday inactives: active Q players off the Q list, inactive
   -> out, rerun `model.py`**, final `optimize.py --week 2026-w08`, control `--subdir model_cap45 --cap 45`,
   `optimize.py --week 2026-w08 --pool`; 149 files if Doug has a free entry. Cap 25 (standing); if a set stalls, stop and ask Doug.
5. After the slate: `convert_results.py`, `[contest] field_size`, `analyze_results.py`, `docs/week8_review.md`,
   ask Doug for winnings (running total -$3.65 after week 7). Check his entries match `entered_upload_149.csv`. In
   the review, grade the Sunday status calls: 4pm-game Q players taken as active on FanDuel's cleared tag (McConkey,
   Tre' Harris, Kelce, Dulcich, M. Washington, Wayne, Kacmarek; 12 lineups) and early-game players kept Q though
   possibly active (Gainwell, Zaccheaus, Schoonmaker, Ogletree, Geers, DJ Rogers). Lesson to weigh: the 10:37 CT
   list came 7 minutes after the 1pm inactives, so some early-game tags hadn't updated yet.

## Week 9 preliminary run (Tue Nov 3) — inputs only; checklist steps 0-2 DONE
Slate: 11 games / 22 teams, matches nflverse (568 players, `fd_players.csv` downloaded Nov 3 07:59; keep it as the base
for Friday's diff): DEN@CAR, DAL@IND, NYJ@KC, DET@MIA, CLE@NO, NYG@PHI, LAR@WAS, HOU@LAC, LV@SF, GB@NE, ARI@SEA. Off:
JAX@BAL (Thu), CIN@ATL (London), TB@CHI (SNF), BUF@MIN (MNF); byes PIT, TEN. **BAL (Lamar) and TB are not on the
slate**: no starting-QB call, no TB volume question this week. `config/2026-w09/week.toml` = week 8's with the pins
DELETED; **confirmed live** (in-process, nothing written): one-sided WR -0.57 moves 45 players (JSN -1.3, St. Brown /
Lamb -1.2, Nacua -0.9), bump_scale RB .8 / WR .45 / TE .3 moves 93 (Chism -1.4, Higbee / R. White -1.2). Stats through
week 8 (28 teams incl. MNF); `data/cache/snap_counts_2026.csv` fetched (nflverse snap_counts release, untracked).
Lines PRELIMINARY (nflverse Nov 3 14:02 UTC): SF 30, DAL / DET 26, KC / SEA 24, LAR 21, NE 18 ... ARI 1. `[status]` =
FanDuel tags (Bourne O, McNichols D -> out; 30 Q) + 26 IR players with 3+ targets + carries a game.
Carry-overs: Harrison 0.15 / 0.9 runs (HOU on the slate; HOU WR2, 7.0; no starter override needed; 3rd HOU game ->
remove the entry after week 9); Jacobs projects as GB's lead back without a read (16.2; 58% -> 81% of carries, 52 -> 71%
snaps); **McCaffrey Q (hamstring)** after the bye, held out (12.7 if cleared; 52% snaps week 7); **Stafford Q (arm), LAR's
starter: 0 LAR stacks** (weight 21 reallocated); Ferguson Q (ankle; 4 snaps week 8, DAL TE1 = next eligible); ARI QB:
week 8 Brissett 23 att / 47 snaps, Minshew 23 att / 34 snaps (tie, both 23); default starts Brissett (14.8), ARI weight 1.
Model warnings: FanDuel team differs from stats for Demercado (HOU, was DAL), Wayne (MIA, was HOU), Kaytron Allen (MIA,
was WAS); role guard 0: Mafah (NYG, no 2026 data), Kirk (SF), Browning, Gabriel, Estime and others.
Prelim sets (uploads deleted, all rules checked: slots, $59-60K, no out / Q / tagged, no duplicates, stack + bring-back,
DST): model `prelim/` 150 at cap 25 (relief to 26), mean 115.9, FLEX TE 57 / RB 52 / WR 41; control `model_cap45/` 150,
mean 117.4 (max JSN 43); flex shadow `flex_shadow/` 150, mean 117.1, FLEX RB 83 / TE 44 / WR 23 (every two-TE lineup has a
top-5-salary TE). Stacks (all three): SF 15, DAL / KC / DET 13, SEA 12, NE 10, NO / IND / DEN 8, HOU 7, ... ARI 1, LAR 0.
**SF stacks all use Jordan Watkins (4.8)**: Evans / Deebo Q, Kirk / Cooks role-guarded. Review sheet
`data/2026-w09/review_sheet.xlsx` (226 rows, Lineups 1,350) with a new **RB_trend** column (last 3 team games: snap %,
carry share, target share, UP / DOWN) for Doug's RB greens. RB notes: SEA's Emanuel Wilson (RB1 by projection, 11.0)
had 0% snaps in week 8 (Charbonnet 37%, Price 48%); Jeanty 6% of LV carries week 8.
**Rebuilt Nov 3 afternoon with promotion ON (6340035):** 11 promoted (Raridon 5.4 and K. Williams 5.0 enter the pool;
Gray 4.0, Allen 3.9, Franklin 3.8, Cooks 3.4, ...). Model `prelim/` mean 115.7, FLEX TE 60 / RB 56 / WR 34, 62 of 150
lineups unchanged, Raridon 6 / K. Williams 3, Chism 10 -> 1; control mean 117.2 (JSN 41); flex shadow mean 116.8. Stack
counts unchanged. Rules checked, uploads deleted. Review sheet rebuilt (237 rows, Lineups 1,350) with **RoleDrop**
(E. Wilson, Lambert-Smith; Cody White is still guarded so not listed) and **Promoted** columns.

## Week 9 review applied (Thu Nov 5) — sheet loaded, pool built
Doug's sheet `data/2026-w09/review_sheet_reviewed.xlsx` (typed colours, no fills; his notes in Rank / an unnamed column).
**7 red, 0 yellow, 0 green, 0 DST red:** QB Darnold ("Darnold is out"), Brissett (typed "red0": "No longer starter");
RB Jeanty, Ollie Gordon II, Braelon Allen, Hampton (run-defence notes), Emanuel Wilson ("third on the depth chart").
Notes applied as statuses: `[status] out` + Darnold, `[status.starting_qb]` SEA = Drew Lock, ARI = Gardner Minshew II
(Minshew 13.0, Lock 9.5; SEA receivers unchanged: only lines move them). **Lock is still FanDuel Q (elbow) -> SEA 0
stacks**, as LAR (Stafford Q): Friday decides both. Charbonnet ("now listed as the starter") is SEA RB1 only because he
projects 11.0 vs Wilson 10.9 (reds don't free depth). **Doug, Nov 5: `[prefs.starter_override] SEA = Charbonnet`**
added (prelim rebuilt byte-identical: he was already RB1). Doug confirmed: no greens (intentional), Darnold / Lock /
Minshew status calls kept, all 5 RB reds kept.
**Pool: 94 Y = QB 21, RB 18, WR 27, TE 18, DST 10; no ranks (Doug: membership only) -> `[pool] ranked = false`.**
Held out Q: Stafford, Lock, McCaffrey, Watson, M. Wilson. Short of two pool receivers: Purdy, Cousins, Willis,
Herbert, Minshew (1 each), Geno Smith (0: NYJ dropped). Pool 150 at cap 25, mean 116.3, 136 lineups use a filler
(Watkins 17, M. Washington 12, Flournoy 10, ...; week 8: 10), 4 identical to the model.
Rebuilt after model.py: model `prelim/` 150 (mean 115.5, FLEX TE 75 / WR 43 / RB 32; relief to 27), control 150 (117.2),
flex shadow 150 (116.3); rules checked, uploads deleted. Reds' own effect (statuses-only build vs with reds): stacks
unchanged; Jeanty 25 / Gordon 24 / Allen 14 / Hampton 8 -> 0, to R. White +10, Barkley +8, Judkins +7, Marks +6, Black +5,
Singletary +5; 69 of 150 lineups unchanged. LV / MIA / NYJ / LAC have no model-set RB (red holds the RB1 slot).

## Week 9 Friday run (Fri Nov 6) — statuses applied; preview sets built (not committed)
`fd_players.csv` = Friday's download (Doug saved it as `fd_players_fri.csv`, kept; Nov 3 file kept as
`fd_players_nov03.csv`). Diff: 0 added, 0 salary changes; removed Brissett (ARI QB) and Slovis; 44 tag changes.
**Cleared (no designation on FanDuel or Rotowire): Stafford, Lock, McCaffrey, M. Wilson, Breece Hall, C. Watson,
Theo Johnson, Gould.** New O: Evans, Deebo, **Christian Kirk** (knee, meniscus), DeVonta Smith, Garrett Wilson,
A.J. Brown, Montgomery, Henderson, Shaheed, Wicks, Burks, Dyami Brown, Bam Knight, Donaldson, Turpin, Covey, Whyle,
Yeboah; D: Skattebo, Brenen Thompson; Love Q -> IR. New Q: St. Brown (ribs), Pickens, Deshaun Watson, McKee, Lloyd,
Vaki, J. Wright, Kaytron Allen, Whittington, Charlie Jones. Rotowire (`injuries_rotowire_2026-11-06.txt`, now a tab
text file, not .docx) agrees with every FanDuel tag on the slate except Yeboah (FanDuel O, kept out).
`[status]` = Darnold + FanDuel O / D (21) + IR with 3+ targets + carries a game (29) out; FanDuel Q (16) questionable.
**`[status.starting_qb] CLE = "Shedeur Sanders"`** (Rotowire Nov 6: he starts even if Watson is active). He projects
**0** (no 2026 data, 3 attempts) -> CLE 0 stacks either way (weight 9); needs a Doug [overrides] read to be used.
Projections: Stafford 12.0 -> 20.0, Lock 9.5 -> 16.8, McCaffrey 12.7 -> 19.5, C. Watson 8.8 -> 15.7, Allgeier 10.0 ->
15.7, Singletary 10.7 -> 16.1, Breece Hall 7.0 -> 12.3, M. Wilson 6.7 -> 12.0; St. Brown 16.0 -> 9.4, Pickens 12.7 ->
7.1 (Q discount; held out). SF WRs: Watkins 5.2, Cooks 3.8 (promoted), Cowing 3.1 (promoted).
Practice (nflverse injuries_2026.csv week 9, undated = latest report): **Nabers DNP (knee), no designation anywhere**;
Diggs DNP (rest). Both active.
Lines NOT refreshed (Tuesday's file; Sunday pulls FINAL). nflverse Nov 6 vs Tuesday: **ARI@SEA total 44.5 -> 39.5,
SEA -11.5 -> -8.5 (SEA implied 28.0 -> 24.0, weight 24 -> 16)**; NYJ@KC 46.5 -> 48.5; GB@NE 46.5 -> 44.5; NYG@PHI
40.5 -> 38.5 (NYG -3.5 -> PHI -3); HOU -4.5 -> -6; CLE@NO 43.5 -> 42.5 (NO -3.5); DEN@CAR 44.5; DET@MIA 49.5.
Preview sets (untracked, uploads deleted; all rules checked: slots, $59-60K, no out / Q / red / tagged, no duplicates,
stack + bring-back, DST): model `friday/` 150 at cap 25 (5 relief to 27), mean 120.0, FLEX RB 63 / TE 59 / WR 28;
`friday_cap45/` 122.5; `pool/friday/` 120.3 (131 fillers; NYJ no pool receivers); `friday_flex/` 120.9;
`friday_nodraw/` 122.5; `friday_median70/` 117.9 (FLEX RB 133). Stacks (model): SF 16, DET 14, DAL 13, KC 13, **SEA 11,
LAR 10**, NE 9, ... CLE 0. SF stacks all Purdy + Kittle + Watkins (McCaffrey not an extra receiver). LAR = Stafford +
Nacua + Higbee; SEA = Lock + JSN / Horton / Kupp.
**Dry run 75 median70 + 74 model** (`combine_entry.py --a friday_median70:75 --b friday:74`, files moved to
`friday_entry_dryrun/`, upload deleted): 149, 0 duplicates, all checks passed; top: **Allgeier 45.6%, Singletary 43.0%**,
Gibbs 40.3, Nacua 32.2, JSN 29.5, C. Watson 27.5, Jacobs 27.5, Kittle 24.2, NO DST 18.1, Stevenson 18.1, LaPorta
17.4, Kelce 15.4, Bowers 14.1, Lamb 14.1, Kyren 13.4. **None over 50%** (Kyren / Jacobs down from 44 / 45 on Tuesday).
Non-practisers with exposure in the dry run: Nabers 18 (12.1%), Diggs 11 (7.4%). Doug decides Sunday after inactives.
FDR Friday file (476 rows): 86 names not on FanDuel's list = 41 kickers / D/ST ("Seattle D/ST" vs "Seattle
Seahawks"), ~20 suffix / nickname forms (Deebo Samuel, Gardner Minshew, Zonovan Knight = Bam, Marquise Brown =
Hollywood, Tre Harris, Chigoziem Okonkwo, Andrew Ogletree = Drew, Velus Jones, ... Jr. / II), rest not on the list.
Record only.

## Week 9 final run (Sun Nov 8, done ~10:45 CT) — entry file: weeks/2026-w09/entered_upload_149.csv (free entry separate)
`fd_players.csv` = Sunday 10:30 CT download (`fd_players_sun.csv`, kept; Friday's `fd_players_fri.csv`). Doug saved the
list under the FDR name first and renamed it: **no `fdr_projections_sun.csv` this week** (FDR test: week 9 Friday only).
Diff vs Friday: 0 added / removed / salary; 10 tag changes (Hollins, Pat Bryant, Pierce IR -> Q; Tyson IR -> Q; Remigio
new Q; Demarcus Robinson, Rivers IR cleared; Velus Jones Q cleared; Kirk, Dyami Brown O -> IR).
**Statuses set BEFORE official inactives were posted (news only, ~10:35 CT):** St. Brown ACTIVE (Pelissero: "officially
good to go"; still Q on FanDuel's list, 17 lineups); **Pickens kept Q** (Dallas only "hopeful"; 0 lineups); Skattebo
out (D, no practice); Nabers active (no tag); Hunter Henry, Deshaun Watson, Jaylen Wright out (reported); Velus Jones
active; Robinson / Rivers off `out`; Hollins / Bryant / Pierce / Tyson / Remigio Q. PHI starts Joe Milton III (no 2026
data, projects 0 -> PHI 0 stacks).
Lines FINAL (nflverse games.csv, Sunday): SEA -8.5 / 39.5, NYG -3 / 38.5 at PHI, HOU -5.5, DAL -4.5 ... weights SF 29,
KC 25, DAL / DET 24, LAR 20, NE / SEA 16 ... ARI 1. `model.py` rerun, then all six sets 150 each (model, median70, nodraw,
model_cap45, pool, flex_shadow). combine_entry 100 median-70 + 49 model: 149, 0 duplicates, all checks passed; 25 elite
(St. Brown skipped: FanDuel Q tag -> Olave); top Allgeier 53.0%, JSN 52.3, Singletary 51.7; **none over 70%, no rebuild**.
Combined stacks SF 17, KC 15, DAL 13, DET 13, LAR 10, ... CLE / PHI / ARI 0. First kickoff 12:00 CT.
**Doug, ~10:45 CT: Pickens OUT (inactive), St. Brown IN (confirmed).** Comparison rebuild (NOT entered, see below): Pickens Q -> out, `model.py` + all six sets +
combine rerun: Mingo 0 -> 3.7, Flournoy +0.4, Lamb +0.3 (other moves +-0.1, sim noise). 149 = 100 median-70 + 49 model,
all checks passed, none over 70%, no rebuild; elite: Hubbard dropped (lifted +1.0 by teammates out), Kyren Williams in;
top JSN 55.0, Singletary 53.7, Allgeier 52.3; St. Brown 14, Pickens 0; stacks unchanged (SF 17, KC 15, DAL 13, DET 13 ...).
**ENTERED = the FIRST 149 (pre-Pickens rebuild; Doug had already uploaded it and kept it, Nov 8).** The rebuild
overwrote it; it was regenerated from the pre-Pickens week.toml (04c7574 settings): proj.csv byte-identical to the saved
copy, entered_exposure.csv identical, same build messages. Main folders (model, median70, nodraw, model_cap45, pool,
flex_shadow, entered_*_149) = AS ENTERED = graded. The Pickens-out rebuild (all six sets + its 149) is kept in
`weeks/2026-w09/rebuild_pickens_out/` as a comparison only: Monday, score its entered_upload_149.csv on the same results
(avg, top-10%, top-1%, best, cashed / won as if entered) beside the entered 149. Check Doug's entries = entered_upload_149.csv.
**Free entry = Doug's HAND-BUILT lineup (Nov 8):** Goff, Gibbs, Allgeier, DeMario Douglas (NE; Doug confirmed), Golden, Lamb, Likely, Kaelon Black
(FLEX), Saints DST, logged in `docs/my_own_lineups.md` (new NFL own-lineups tally; never in model grades / totals).
**Monday review: grade it separately** (score, rank, won, from his entry in the results export; split his winnings between the 149 and the free entry, update the tally.

## Week 9 (2026-w09) result — see docs/week9_review.md
149 entered (100 median-70 + 49 model; all 149 matched `entered_upload_149.csv`) + 1 free entry (Doug's own, 128.7,
rank 124,634, $0.10, docs/my_own_lineups.md) in the Pooch Punt (524,339 entries). Entered avg 103.6 vs field 113.5;
41 cashed (27.5%; cash line 112.6); best 183.3 (GB stack, rank 1,201); 1 top-1%, 7 top-10%; winner 215.58. **Won $5.03
on the 149 (export; Doug said $5.12 total vs export $5.13: ask), net -$2.42, running total -$8.95.** Halves: median-70
100.7 / -$2.41, model 109.4 / -$0.01. Full sets (avg / cash / net / top-1%): model 108.7 / 38.7% / -$0.10 / 3; no-draw
109.6 / 43.3% / +$0.07 / 2; pool 110.3 / 42% / -$0.22 / 2; cap 45 109.3 / -$0.86 / 0; flex shadow 107.7 / -$1.59 / 0;
median-70 101.1 / 24% / -$3.54 / 0; Pickens-out 149 101.7 / -$3.02 (keeping the first upload was right). Median-70's
70% cap went to Allgeier / JSN / Singletary (5.6 / 8.6 / 4.9; both RBs routing-bumped). Reds: E. Wilson (role) no effect
(Charbonnet override already kept him out); matchup RBs (12.3 proj / 5.5 actual) +1.1 a lineup, +$0.64. Promotion
4+: 5.0 proj / 2.8 actual (n 3; kill rule likely to fire after week 10). Jonah Coleman 0 lineups (Dobbins DEN RB1 by
0.2; Coleman 16.8, 25% owned, 42% of top 1%). FLEX RB 71% = top 10% (first time), but RB points -22. Max-entrants:
median-70 still most similar (0.37). **Week-10 build tests (section 7): no variant clearly beats the model over weeks
5-9; v2 (QB + 1, bring-back optional) best money (-$6.71 vs model -$8.59) but fewest top finishes; recommended week 10
= model-led (100 model + 49 v1 flex median-70, or model 149). Doug decides.** Tables: weeks/2026-w09/grade_all_sets.csv,
red_split.csv, week10_build_tests.csv.

## Week 10 preliminary run (Thu Nov 12) — inputs only; sheet out to Doug
**Doug, Nov 12: ENTRY = model 149 (model-led), free entry separate.** Shadows graded (not entered): median-70 with a
**30% cap (45) on injury-promoted players**, plain median-70 + v1 flex / v2 stack / v3 repeats (now CLI:
`optimize.py --median70 --variant flex|stack|repeats`, `--injury-cap 45`; week9_review s7 definitions), no-draw,
cap 45, pool, flex shadow. "Injury-promoted" read as RoutingBump 1+ OR GuardRescue set (the elite rule's not-normal-role
test): catches Bijan (+2.0, B. Robinson IR) and Javonte (+1.8) as well as depth players. **CONFIRMED by Doug Nov 12.**
**Doug, Nov 12 (later):** trades = Claude proposes share + first-week factor (Cousins / K. Allen / Downs), Doug approves
before anything goes in week.toml; QBs ARI / MIA / LV / SEA / MIN wait for Friday's reports (Claude proposes starters;
unclear teams stay at 0 stacks); 3 commits pushed; defence-vs-position idea = low priority, later if usage allows.
Week-9 winnings $5.13 confirmed by Doug (export); running total -$8.95 stands. Harrison trade entry removed.
Slate: 10 games / 20 teams, 503 players (`fd_players.csv` Nov 12 07:56; keep as Friday's diff base): KC@ATL, HOU@CLE,
MIN@GB, MIA@IND, CAR@NO, BUF@NYJ, JAC@TEN, LAR@ARI, SEA@LV, SF@DAL. Off: WAS@NYG Thu, NE@DET London, PIT@CIN SNF, LAC@BAL
MNF; byes CHI/DEN/PHI/TB (**DEN on bye: Coleman/Dobbins check moves to week 11**). Stats through week 9 (30 teams).
Lines PRELIMINARY (nflverse Nov 12 14:00 UTC): BUF / SF 29.5, JAC 28.5, DAL 26 ... ARI 15. `[status]` = FanDuel O/D (9)
+ IR with 3+ vol (17) out; 37 Q. Prize table `data/2026-w10/prizes_pooch-punt.csv` ($30K, pays 1-215,100, sums
$30,000; screenshot beside it).
**Open for Doug (model warnings):** trades not entered: **Kirk Cousins LV -> MIN, Keenan Allen IND -> SF, Josh Downs
IND -> KC** (each keeps old-team volume; IND then has only Warren eligible -> **IND 0 stacks**); no starting QB for
**ARI** (Minshew IR), **MIA** (Willis IR), **LV** (Cousins gone) -> 0 stacks; **SEA** Darnold O, Lock Q -> 0 stacks;
MIN: Murray D, Wentz Q, Cousins defaults to starter (16.9). Role drop: Holani (SEA). 
Prelim sets (all rules checked; 150 each): model `prelim/` mean 114.8 (4 relief to 27), FLEX TE 55 / RB 54 / WR 41,
stacks BUF 20, SF 18, JAC 16, DAL / NO 13, KC 12, LAR 11, HOU 9, GB / CAR 8, ATL 7, NYJ 6, MIN 4, CLE 3, TEN 2;
cap45 117.3; flex 115.3; nodraw 116.7; median70 (cap 45) 111.6; plain 112.3; v1 113.5; v2 115.5; v3 114.6 (105
distinct). Median sets: Cook / C. Watson / MIA DST / Javonte at 105 (cap moves Javonte 105 -> under 45).
Review sheet `data/2026-w10/review_sheet.xlsx` (212 rows, Lineups 1,350; Color, Pool, RoleDrop, Promoted, RB_trend;
builder = scratch sheet_w10.py, recipe in the week-7 checklist + week-9 notes).
**TRADES APPLIED (Doug approved, Nov 12):** Keenan Allen IND -> SF 0.18 / 0.8 (**0.15 if Evans or Deebo plays: set
from Friday's report**), Downs IND -> KC 0.12 / 0.8, Cousins LV -> MIN 0.0 / 1.0. Projections: IND Dulin 0 -> 5.6,
Burks 0 -> 4.6, Treadwell 3.4 -> 5.9, Warren 9.8 -> 10.8, Taylor +0.4; KC Downs 7.8 -> 4.1, Rice -1.3, Kelce -1.1;
SF Allen 8.9 -> 6.7, **Kittle 14.9 -> 12.6** (the share comes off every SF target-getter pro rata), CMC -0.7,
Watkins -0.9. Sets rebuilt (rules checked): model 113.9, **IND 0 -> 6 stacks** (Jones + Warren + Dulin / Burks; the
top six teams -1 each), Warren +16, McBride +9, Rice -9, Kraft -9; cap45 115.8; median sets: Kittle -40 to -81,
Warren +17 to +36 (he is now RoutingBump 1.1, so the 45 injury cap holds him in median70). Sheet rebuilt (unmarked).
**Doug, Nov 12 (later): (1) trade share comes from the incoming player's OWN POSITION only** (`[model.injury]
trade_take_from = "position"`, new default; weeks 6-9 pinned "all"; proven: weeks 6-9 proj + sims bit-identical to
the old code). Week 10 now: Kittle 12.6 -> 14.8, Kelce 9.6 -> 10.7, CMC 18.8, Walker 18.6 (back to pre-trade); the
WRs pay: Rice 12.6 -> 10.3, Worthy 7.3 -> 6.1, Watkins 6.0 -> 4.5, D. Robinson 4.8 -> 3.7, Allen 6.7. **(2) Trade
boosts are permanent: not injury-promoted.** New report-only proj.csv columns TradeBump (points from trades) and
TradeVol (volume from trades); `project.injury_lifted` = RoutingBump - TradeBump >= 1, or a GuardRescue that holds
without trade volume; used by `--injury-cap` and combine_entry's elite rule. Off the 45 cap now: Warren, Treadwell,
Dulin, Burks (Dulin / Burks were role-guard "inherits" on Downs' volume only). Sets rebuilt (rules checked): model
114.5 (stacks BUF 20, SF 17, JAC 15, NO 12, DAL / LAR / KC 11, HOU 9, GB / CAR 8, ATL 7, NYJ / IND 6, MIN 4, CLE 3,
TEN 2; Kittle 26, Kelce 21, Warren 22); median70 Kittle 62, Kelce 25. 142 tests OK. Sheet rebuilt (unmarked).
**Next:** Doug's calls above + sheet (red / Pool) -> pool build; Friday diff + statuses; Sunday final: all sets,
then model `entered_upload_149.csv` (drop lowest projected). Promotion kill rule in the week-10 review.

**State end of Thu Nov 12 (pushed): week-10 prelim DONE; Doug back FRIDAY Nov 13.** Friday order:
(1) re-download `fd_players.csv` (keep Nov 12's as `fd_players_nov12.csv`), `diff_players.py`, Rotowire report;
(2) **Evans + Deebo status -> Keenan Allen's trade share: 0.18 if BOTH out, 0.15 if either plays** (week.toml
`[[status.trade]]`); (3) **propose starting QBs for ARI (Minshew IR), MIA (Willis IR), LV (Cousins traded), SEA
(Darnold O, Lock Q), MIN (Murray D, Wentz Q, Cousins default)** from the reports: Doug approves; any team still
unclear stays at 0 stacks; (4) `[status]` from Friday tags (O/D out, Q questionable, IR 3+ vol out); save
`fdr_projections_fri.csv` if Doug drops it; (5) rerun model.py + all nine sets (commands in week.toml [grading]
comment), rule check, rebuild the review sheet only if Doug hasn't marked it (check mtime / ask); (6) Doug's sheet
(red / Pool) -> `[prefs] red`, `[pool]`, pool build. Sunday final: FINAL lines + weights, inactives (Sunday rule),
all sets, then **model `entered_upload_149.csv` (drop lowest projected; free entry separate)**. Week-10 review:
promotion kill rule (weeks 9-10 combined), all shadow sets with exact money ($30K table), learn-from-winners.

## Week 10 review applied (Fri Nov 13) — sheet loaded, prelim + pool built (statuses still Nov 12's)
Doug's sheet `data/2026-w10/review_sheet_reviewed.xlsx` (second save 10:55; first pass had 99 red and no notes).
**96 red (QB 5, RB 47, WR 33, TE 11), 0 yellow / green / DST red** -> `[prefs] red` with his notes as comments
(Rank / unnamed column; most reds have none) + `[shadow.red_lineups]`. Second pass: Penix (now Pool Y), Dulin,
Demercado cleared; **Flournoy kept red (Doug, chat; the sheet had cleared him)**; **Shedeur red** (typed "red" in the
Pool column, note "no interest"). Notes: matchup = Ward, Dotson, Ayomanor; role/news = Wentz ("Cousins will likely
start"), Strong ("running back by committee"); "no interest" = Shedeur, Watson, Strand, Z. White, Hutchinson, Tyson,
K. Coleman, Jeudy, Metchie, Virgil, Burks, Nailor, Mason Taylor. Treadwell (6) and Watkins (7) had lineups, no note.
**`[stacks] extra_receivers = ["Javonte Williams"]` (Doug, Nov 13): DAL stackable** (Lamb was Dak's only receiver:
Ferguson O, Pickens Q, Flournoy / Spann-Ford red). CLE, TEN (QB red) and NYJ (Mitchell only) 0 stacks. No usable RB:
GB, HOU (Marks / Montgomery Q), JAC, NO (Kamara Q).
**Pool: 90 Y = QB 14, RB 16, WR 22, TE 18, DST 20 (every DST); no ranks -> `ranked = false`.** Harrison note "only if
playing" (Q, held out). Held out Q: Pickens, Harrison, Kincaid, Fannin, Hockenson, Parkinson. Geno: 0 (NYJ unstackable).
Built (rules checked: slots, $59-60K, no red/out/Q/tagged, stack 2+1, DST, no dups): model `prelim/` 150, mean
114.5 -> 115.2, stacks BUF 24, JAC 19, SF 16, NO 14, KC / DAL 12, LAR 11, HOU 9, CAR / GB 8, ATL 7, IND 6, MIN 4
(CLE / NYJ / TEN 0); pool `pool/` 150 at cap 25 (10 relief to 27), mean 115.6, 86 fillers. Other shadow sets NOT
rebuilt: the Friday run (statuses) rebuilds all nine. **Doug: commit after Friday's run.**
**Sheet re-saved 11:05 (Shedeur red and notes now in the right columns): matches the config except Flournoy (red by
chat, blank on the sheet). ON HOLD until Friday afternoon's final injury report:** Doug decides the RB situations and
whether Flournoy goes in the pool; then the Friday run (player-list diff, Allen share, QB starters, statuses, all
nine sets) and the commit.

## Week 10 Friday run (Fri Nov 13, evening) — statuses applied; all nine sets + pool built as a Friday preview
Files (Doug): `fd_players_friday.csv` (20:16; copied to `fd_players.csv`; Nov 12 list kept as `fd_players_nov12.csv`),
`nfl-injury-report.csv` (Rotowire, CSV this week: Player, Team, Pos, Injury, Status, Est. Return; NO practice notes /
comments; the first save had 5 rows, re-saved full at 20:27), `fdr_projections_fri.csv` (431 rows; 85 names not on
FanDuel's list = kickers, D/ST, suffix / nickname forms as week 9; record only).
Diff vs Nov 12: 0 added / removed / salary; 42 tag changes. **Cleared:** Wentz, Lock, Pickens, Tuten, Deebo, Marks,
Meyers, Dell, Fannin, Kamara, Kincaid, Rodriguez, Knight, Parkinson, Savion Williams, Fant, Turpin, Melton, Kacmarek.
**New O:** Evans, Tate, Hockenson, Harrison, Jennings, Donaldson, Branch, Mingo, Wayne, Alie-Cox, Whyle, Burton,
B. Jordan, Murray (D -> O); Bell D; Nacua O -> IR (kept out: volume routed). **New Q: Kenneth Walker III (groin)**,
Addison, Mitchell, Thornton, Mallory, Ott, Collier (IR -> Q). Rotowire agrees with every FanDuel skill tag on the slate
(suffix names matched by hand).
`[status]` = FanDuel O (20) + D (1) + IR with 3+ vol (17, + Nacua) out; FanDuel Q (13) questionable.
**Keenan Allen 0.15** (Evans O, Deebo cleared: Doug's rule). **`[status.starting_qb] MIN = "Kirk Cousins"`** (Doug's
sheet note; without it Wentz, cleared, was also flagged starter at 11.7). Defaults: SEA = Lock (week-9 starter,
cleared), proposed to Doug with MIN; ARI (Beck / Aguilar), MIA (McCord / Cook) no 2026 passing data -> 0 even if named;
LV rookie (Mendoza) 0 stacks per Doug.
Sheet re-saved Fri 20:25 and re-applied: **94 red (QB 5, RB 46, WR 32, TE 11)**: Flournoy cleared (sheet: "relegated
to WR3 or 4 with Pickens starting"), MarShawn Lloyd cleared (note "matchup"); Shedeur red in the Color column. **Pool 93
Y = QB 14, RB 19, WR 22, TE 18, DST 20** (+ Tuten, Kamara, Marks: "Not listed on injury report"). Javonte stays a DAL
extra receiver.
Projections vs Nov 12: Lock 8.8 -> 15.8, Kamara +6.7, Pickens +6.0, Tuten / Kincaid / E. Johnson / Marks +4.7,
Fannin +4.2, Dell +4.4, Deebo +3.6, Meyers +3.6; Walker 18.6 -> 12.2 (Q), Mitchell -3.8, Addison -3.1, Allen 6.7 -> 4.6.
Sets (rules checked: slots, no red / out / Q / tagged, stack 2+1 (RB counts in flex / v1; v2 QB + 1), DST, dups (v3
105 distinct)): model `prelim/` 116.7 (11 relief to 27), FLEX TE 83 / RB 47 / WR 20, stacks BUF 20, JAC 19, SF 16,
DAL 13, NO 12, KC 11, LAR 10, HOU / CAR / GB / SEA 8, ATL 7, IND 6, MIN 4 (CLE / TEN / NYJ / ARI / MIA / LV 0);
cap45 118.8; flex 117.7; nodraw 118.0 (**7 lineups under $59K**: floor fallback); median70 112.2; plain 113.3; v1
114.9; v2 117.6; v3 115.7; pool 116.5 (83 fillers, **1 lineup $54,300**). Open for Doug: KC RB (Walker Q, Emmett
Johnson red -> no KC RB), GB RB (Lloyd un-red but Strong (red, 8.7) holds GB's RB1 slot: Lloyd 0 lineups unless a
starter override), SF stacks use Keenan Allen 4.6 (19 lineups; Deebo red, Evans O).
**Doug, Fri Nov 13 (later):** `[stacks] extra_receivers` + **Christian McCaffrey** (SF stacks = Purdy + CMC +
Kittle / a WR); **Deebo red CLEARED** (93 red; sheet still shows him red); **KC RB: wait for Sunday**; Lloyd: Doug's
reply left "[override / leave]" unfilled -> left as is (no override, 0 lineups); **Doug decides Lloyd Sunday morning** (override = `[prefs.starter_override] GB = ["MarShawn Lloyd"]`). Preview rebuilt (rules
checked; nodraw 3 / pool 1 lineups under $59K, floor fallback): model 116.5, stacks SF 20, BUF 18, JAC 17, DAL 13, NO
12, KC 11, LAR 10, HOU / CAR / GB / SEA 8, ATL 7, IND 6, MIN 4; SF mix Deebo + Kittle 8, Deebo + Allen 5, CMC + Kittle
4, CMC + Deebo 2, Kittle + Allen 1 (CMC / Kittle at 27 overall); pool SF 18 (CMC + Kittle 7, Deebo + Kittle 6,
Kittle + Allen 4, CMC + Deebo 1). Pushed.

## Week 10 final run (Sun Nov 15) — ENTERED = weeks/2026-w10/entered_upload_149.csv (EDITED via edit-entries ~11:30 CT)
Sunday list `fd_players_sunday.csv` (11:11 CT; copied to `fd_players.csv`, Friday's kept). **FanDuel marks official
inactives "NA" (diff_players.py reads it as blank: check the raw tag).** Early-game inactives -> `out` (Walker III,
Addison, Montgomery, Strong, Mallory, Ott, Patrick, Dillon, Singleton, CJ Williams, Ja'Tavion Sanders, Woods, Joly +
backup QBs); IR -> cleared = active (**Travis Etienne Jr.**, Legette, Chris Brooks: off `out`); Q cleared (G. Wilson,
Cooper, Boston, Mitchell, Spears); 4pm Q kept Q on FanDuel's tag (Davis Allen, Thornton, Collier, Hunter Long).
Doug: SEA = Lock (`starting_qb`), MIN = Cousins, Lloyd left as is (Strong inactive -> Lloyd GB RB1 on his own), KC RB
Walker inactive. FINAL lines (nflverse games.csv Sunday; prelim kept as `lines_prelim.csv`), weights SF 28, BUF 27,
JAC 24, KC / DAL 19, NO 18 ... MIA / ARI 1.
**Two entries:** (1) FIRST 149 (model, mean 115.7, drops lineup 149) UPLOADED by Doug -> saved in
`weeks/2026-w10/entered_as_uploaded/` (files + week.toml as built). (2) Doug, after upload: `[prefs.player_cap]`
Travis Etienne Jr. = 8 (first game back from IR, no projection change) and **Emmett Johnson red CLEARED** (KC starter);
model rebuilt (mean 116.7 for the 149, drops lineup 150; Etienne 8, E. Johnson 26, Lock 9, Cousins 5, Lloyd 6) and
written into FanDuel's edit-entries template (`data/2026-w10/FanDuel-NFL-2026-11-15-136490-entries-upload-template.csv`)
-> `weeks/2026-w10/edit_entries_149.csv` (script `weeks/2026-w10/edit_entries_build.py`, adapted from the NBA
edit_entries.py but matching EXACT uploaded lineups only: free entry 3767370153 (Lawrence / Cook / Taylor) untouched;
61 of 149 entries changed; validated). **Doug uploaded the edit file: ENTERED = the edited 149** (main
`entered_upload_149.csv` / `entered_readable_149.csv`, all in the main `upload.csv`).
Shadows built after the edit (same settings, checked: 150 each, no tagged / out / Q / red, salary): cap45 120.6, flex
117.7, nodraw 119.2 (4 under $59K, floor fallback), median70 (30% injury cap) 114.5, plain 117.6, v1 119.0, v2 121.7
(QB + 1), v3 120.4 (105 distinct), pool 117.9.
**Monday review:** grade the entered (edited) 149; score `entered_as_uploaded/entered_upload_149.csv` beside it as a
comparison (avg, top-10%, top-1%, best, cashed / won as if entered); free entry 3767370153 graded separately
(docs/my_own_lineups.md if hand-built: ask Doug); promotion kill rule (weeks 9-10); Etienne / E. Johnson / Lloyd results.

## WEEKS 13-18 (Doug, Nov 30) — START HERE
**ENTRY SWITCH (Doug, Dec 14): weeks 15-18 enter the top 20 of `median70_injcap` (folder `median70/`, 30% injury cap),
via `[entry] build = "median70"` in each week 15-18 week.toml (weeks 13-14 keep the v2_low2 default). Reason: its top 20
was +$6.83 over weeks 10-14, up in 4 of 5 (+$1.98 without week 12); v2 had the worst week 14 (1 cash in 20). Every build,
v2_low2 included, still graded on paper. No other changes.**
**Week 14 (Dec 14, docs/week14_review.md):** v2_low2 top 20 -$0.90 (1 cash), **running total -$11.70**. Vaki as DET
RB1 = the model's choice (Gibbs NA routed; Pacheco projected 0, no 2026 games, in the warning), not Doug's. Paper-only
`injcap_top20cap` (injury-promoted players in at most 6 of the top 20; paper_results.py): +$24.95 weeks 10-14, all
week 12 (-$0.51 without it). Free entry 138.7 $0 added to docs/my_own_lineups.md (Dec 14).
**Dec 14 (Doug): `[model.role_guard] named_qb_fallback`** (off in defaults so weeks 4-14 re-run as entered; ON in weeks
15-18 week.toml): a no-data QB named in `[status.starting_qb]` keeps his fallback projection (= the warning figure;
Slovis wk13 would be 7.7, Josh Johnson wk11 7.4) instead of 0. proj.csv `NoDataProj` = every no-data player's
pre-guard figure. Upload summary (guards.entry_summary) says when the fallback is used and lists active no-data
players at 7+ as "projected 0, check before upload" (display only). tests: test_role_guard, test_guards; 166 OK.
**Entry = 20 lineups ($1 a week): the 20 highest-projected lineups (by median) of `median70_v2_low2`** = median-70 v2 (QB + 1, bring-back
optional) + at most 2 players (DST included) projected under 5% owned. `[optimizer.low_own]` (off; on by `optimize.py
--low-own-cap`), `[entry]` build / n in defaults.toml (weeks 11-12 pin flex_shadow), `weekly.py` builds and checks it, entry path unchanged
(`weeks/<week>/entry_20/upload.csv`). Plain median70_v2 and every other set still built and graded on paper
(`paper_results.py`). No other rule changes through week 18 (bug fixes only). If a paper build stalls it stops short by itself (Dec 28).
Weeks 11-12 results loaded (`results_*.csv`, field_size), so projected ownership trains on weeks 4-12. **Automated (Nov 30):
`paper_results.py` loads each new week's export itself** (convert_results.convert, field_size filled, stops if the export is in the wrong
week's folder; `--rebuild <week>` reloads), so Doug needs no session. **Configs for weeks 13-18 all exist** (trades carried, calls
empty; a new trade must be added to every later week's file).
After week 18: v2 vs flex shadow on paper.
**Week 15 TNF one-off (Dec 17, SF@LAC single game, MVP 1.5x pts / 1.5x salary + 5 AnyFLEX, $60K, per contest rules; K and DST eligible):** Doug's
hand-built entry, not a model entry; projections `weeks/2026-w15/tnf/` (`tnf_proj.py`, in-process, week configs untouched).
After the game: add his entry to docs/my_own_lineups.md as a hand-built single-game entry (not in the running total).
**Week 16 pickup DONE Dec 28 (docs/week16_review.md). Next session = week-17 export, Mon Jan 4 or later, same steps:** (0) `entry_20/stage.txt`: check
which run is recorded as uploaded, and act on any `WARNING ... fits better` line (ask Doug, then `weekly.py --uploaded`); if
the uploaded run was archived, read `run_<HHMM>/` for `entry_20/` below; (1) `paper_results.py` loads it (check
results_*.csv, field_size) and writes docs/paper_results.md AND docs/interventions.md (rebuilds the entry build without his
caps once, ~1 min); (2) reconcile his kept entries from the export (Won column per entry) against `entry_20/upload.csv`:
as built / his hand edits / cancelled / his own free entry; report each group's cost, won, net and the week total; ONE set
a week; from week 15 the entry is injcap (interventions' no-caps file = `paper/median70_nocaps.csv`); (3) report the interventions tally (caps + hand edits vs without, running total) and injcap vs
injcap_top20cap vs v2_low2 (top-20 $ per week); (4) update the running total (-$10.66 after week 16) and `docs/my_own_lineups.md`; (5) commit
when he says so. Note any Sunday guard CHECK lines he hit (weekly.py output). Expect big weekly swings: do not propose
changes off one week. Match Doug's name in every export (Pooch Punt, Hail Mary, single-game, holiday slates) and log the
non-model ones in docs/my_own_lineups.md; ask only which were free if he hasn't said. NFL and NBA are never added together.
**After week 18 (Doug's queue):** season summary and whether to continue; v2 vs flex shadow on paper; the thin-sample
named-QB default (history check + lineup test first, docs/week15_review.md section 5).
**Watch, no change (freeze):** injury-lifted players capped at 45 of 150 still fill the top 20 (Vaki wk14, Tucker wk15 15/20,
Pollard wk16 20/20); injcap_top20cap grades that on paper. Mendoza + Bowers forced Tre Tucker into 18 of 20 (QB + 2 rule).
**Week 13 pickup (DONE Dec 8):** entries checked against entry_20 + entry_20b, second set graded separately; see the result below.
**Week 13 SECOND ENTRY SET (Doug, Sun Dec 6 11:36, $1 more):** `weeks/2026-w13/entry_20b/upload.csv` = flex shadow's top 20 by Proj, Goff <= 10 (not binding: 5), no duplicate of entry_20 (none skipped); checks 0 problems. Grade it on Monday SEPARATELY as "second entry set" (own line in the running total). Doug confirmed (11:45) the uploaded first 20 = the 11:31 `entry_20/upload.csv` (row 1 Purdy / Irving / Jacobs, 133.7 = best lineup of all sets). Note: entry_20/readable.csv + stage.txt are from 11:22 but upload.csv is the 11:31 run (= low2 top 20 now; readable write likely blocked by Excel).
**Week 13 result (Dec 8, docs/week13_review.md):** 41 entries = 16 entry_20 as built + 4 Doug hand edits (-$0.08 vs the
originals) + entry_20b (all 20) + hand-built free entry. Won $2.67 on $2.00: first 20 +$0.63, 20b -$0.06, free +$0.10;
model sets +$0.57, **running total -$10.80**. Caps (`[prefs.player_cap]`, 8 players): top 20 -$0.16 vs uncapped, full
150 -$11.90 (uncapped 133.0 avg, 8 top-1%: Purdy 32.3 / Tate 30.7); uncapped sets in `weeks/2026-w13/paper/*_nocaps.csv`.
**Bug found: "Sam Laporta" cap silently ignored (FanDuel: LaPorta; exposure_limits matches exactly).** Doug (Dec 8): the
"cancelled" lineups = the 4 entry_20 lineups he replaced (no whole run uploaded; earlier Sunday runs graded for the
record, 11:22 would have been +$3.03). **Built Dec 8 (Doug: bug fixes under the freeze):** `src/dfs/guards.py` in
weekly.py: (1) a week.toml name not on the slate stops the run before model.py (closest spelling shown; [shadow] /
[pool] warn only); (2) starting-QB check: starter not the team's highest-salaried QB still on the list (not O/D/IR/NA)
or not last week's starter, or no starter; (3) Sunday stale tags: list saved before 10:30, no NA tags, or 3+ players
projected 10+ still Q; (4) end-of-run entry summary (QBs, stacks, caps -> lineups in 150 / 20, his calls, >50%
players) + the checks repeated. **Interventions tally** `src/interventions.py` (run by paper_results.py; weeks 13 on):
caps = entry build rebuilt once with `optimize.py ... --no-player-caps` (new flag, needs --subdir) ->
`weeks/<w>/paper/<build>_nocaps.csv`, top 20 graded vs entry_20 (full 150 paper only); hand edits = kept entries
sharing 5+ players with an un-kept entry_20 lineup vs those originals; cancelled = fee saved minus forgone winnings;
own lineups excluded -> docs/interventions.md (week 13: caps -$0.16, edits -$0.08). Report it in every weekly review.
Tests tests/test_guards.py, test_interventions.py; 164 OK.
Week-13 Friday watch: Kendre Miller DAL / NO team mismatch warning (trade entry only if Doug says traded); teams with no starting QB.

## Weeks 11-12 result + after-week-12 tests (Mon Nov 30): docs/weeks11_12_summary.md
Week 11 $0.67 (-$0.33), week 12 $2.83 (+$1.83, all on the 20): **running total -$11.37**. All 8-week top 20s negative without week 12; v2
best cash (51.9% vs flex 45.6%), money within one week's swing. Tests: low-owned cap YES for v2 / v1 (adopted for v2); WR1-out fix NO (live 21
players raised to 8.1 scored 7.0); player floor NO (proxy for projected total). Field cash rate rises 30% -> 66-71% with our projected total (4.3M
lineups, 6 of 8 weeks). Free entries weeks 6-12 vs flex 20: a draw (120.8 vs 122.6). 'Freeze exceptions' items 4-5 are DONE.

## WEEKS 11-12: FROZEN, 20-LINEUP ENTRY, DOUG RUNS IT (Doug, Nov 16)
Decisions after the week-10 review (docs/week10_review.md):
1. **149-lineup entries stopped. Weeks 11 and 12: 20 lineups ($1 a week) = the flex shadow's 20 highest-projected
   lineups** -> `weeks/<week>/entry_20/upload.csv` (written by `src/weekly.py`). No 149 / free-entry file.
2. **Model and build rules FROZEN through week 12: no rule changes, no new tests, bug fixes only.**
3. Every set still built and graded on paper each week, plus each build's top 20, in one running table:
   `python src/paper_results.py` -> `docs/paper_results.md` / `.csv` (weeks 5 on; sets rebuilt later live in
   `weeks/<week>/paper/<set>.csv`; weeks 5-8 money uses week 9's prize table).
4. Review sheet = **news calls only** (backup becomes starter, back from IR, real role change; no "no interest"
   reds): `src/review_sheet.py build|apply` (Color red, Cap N, Note -> SHEET blocks in week.toml). Sunday late-news
   step kept: clear (`[status] active`) or cap (`[prefs.player_cap]`) in week.toml, rerun, `src/edit_entries.py`
   if already uploaded. No pool review -> no pool set from week 11.
5. **Doug runs Friday and Sunday himself: docs/commands.md.** `src/weekly.py --week <w> --stage friday|sunday`: list
   diff, fetch_stats, statuses from FanDuel tags (O / D / NA / IR 3+ vol -> out, Q -> questionable) and nflverse
   lines + stack weights -> `config/<week>/auto.toml` (merged UNDER week.toml by config.load_config: status lists
   joined, `active` removes), model.py, all sets (frozen list in weekly.py), rule check, entry. Tested end to end on
   a week-10 copy (3.5 min; auto statuses = the hand-set ones except 3 O->IR low-volume players; Q list identical;
   projections within 0.3).
6. **After week 12: one-page summary of the paper results; Doug decides whether to continue.**
Bug fix (Nov 16): FanDuel "NA" (official inactive) is now read as out (`[status] na_inactive`, default true; weeks
4 and 8 pinned false; load_slate proven identical for weeks 4-10). `config/2026-w11` and `2026-w12` week.toml made
(trades carried, no first-week factor; Doug's calls blocks empty).
Session work in weeks 11-12 = only what Doug asks (bug fixes, the week-12 summary).

## Week 11 Friday run (Thu Nov 19) — bug fix, then Friday stage DONE (Doug ran it, it crashed; Claude fixed + reran)
**Bug fix (7a4b8a7):** `weekly.py --stage friday` crashed in model.py (`usage.redistribute_out`: `'>' not supported
between 'str' and 'int'`). Cause: IND (old team of the Allen / Downs trades) is off the week-11 slate, so no old
teammates; pandas 3 maps the empty str Key Series to an empty str array whose sum is ''. Volumes now built as float
(`redistribute_out` wts, `trade_volume` new-team tgt). Test `tests/test_trade.py` test_old_team_off_the_slate (fails
on the old code); 147 tests OK. Weeks 9-10: proj + sims bit-identical old vs new code on the current cache.
**Reproducibility note:** weeks 9-10 no longer match their archived proj.csv, from DATA not code: the Friday run
refreshed the nflverse cache (2025 + 2026 stats and snaps, Nov 19 17:36) and nflverse added rows (Audric Estime now
has a week-6 CLE row: week 9 / 10 proj 0 -> 6.4 / 10.1; ~20-40 others move 0.1-0.2). Archived proj.csv / uploads
remain the as-entered record; prove code changes old-vs-new on the same cache, not against the archive.
**Friday stage rerun:** completed. 20 out / 31 Q (auto.toml), stack weights DAL 32, BUF 29, CHI 28, KC 25 ...; all nine
sets 150, 0 rule problems; entry PREVIEW `weeks/2026-w11/entry_20/upload.csv` (flex shadow top 20, proj 121.7-127.3,
avg 123.6; stacks DAL 11, CHI 5, JAC 3, BUF 1). Open warnings for Doug: **no starting QB for ARI, LV, MIA** (0 stacks
until `[status.starting_qb]`); **Kendre Miller on DAL per FanDuel, stats with NO** (trade entry if traded, else he
keeps NO volume); role drops Singletary, Lambert-Smith, Hurst, Legette, Ridley (Holani in the earlier pass).
Week-11 outputs (`config/2026-w11/auto.toml`, `data/2026-w11/`, `weeks/2026-w11/`, `weeks/2026-w10/ownership_train.csv`)
NOT committed. **Next: Doug's Sunday stage (docs/commands.md).**

## Freeze exceptions (Fri Nov 20) — see docs/top1_features.md
Top-1% features study (weeks 5-10, every field lineup; 2021-2025 RB1 / WR1-out history). Doug's decisions:
1. **`[optimizer] no_qb_own_rb = "rb_pieces"`** (defaults.toml; "off" | "rb_pieces" | "all"; `optimize.no_qb_own_rb`):
   no RB from the stacked QB's team in builds with `rb_stack_pieces` (flex shadow = the entry, median-70 v1). Evidence:
   QB + own RB top-1% lift 0.56, up in 0 of 6 weeks (also 0 of 6 at a fixed QB + 2 stack). Named `[stacks]
   extra_receivers` RBs in the normal model are not affected. weekly.py's rule check flags any QB + own RB there.
2. **`[optimizer] min_salary = 59500`** for all sets (was 59,000). Evidence: $600-1,000 left lift 0.77 (1 of 6 weeks
   up), $1,100-2,000 0.55 (0 of 6). Weeks 4-10 week.toml pin `no_qb_own_rb = "off"`, weeks 7-10 `min_salary = 59000`.
   Tests: tests/test_flex_shadow.py NoQbOwnRbTest; 149 OK.
3. Week-11 Friday stage rerun (Nov 20, `--keep-lines --no-fetch`: same inputs as Nov 19, proj.csv unchanged): all nine
   sets 150, 0 problems. **Entry 20: QB + own RB 14 -> 0, $600+ left 2 -> 0, projection 121.7-127.3 (avg 123.6) ->
   120.5-126.5 (122.9)**; FLEX RB 20 -> 15; NYJ / TB / ARI no longer stackable in the flex shadow (9 reallocated).
   Sunday's stage refreshes lines + stats as usual.
4. **Queued for after week 12 (with the paper summary):** cap of 2 players projected under 5% owned (lineup test);
   WR1-out bump fix (next WR gains 21% of WR1's targets, model hands 7%: depth rank 20% x bump_scale 0.45; history +
   lineup test). RB1 out is right on average (0.57 vs 0.51; 2025 0.65 vs 0.48, watch).
5. **Queued for after week 12 (Doug, Nov 20): player-floor idea, targeting CASH RATE (about half the Pooch Punt field
   cashes), analysis + lineup test, no change now.** (a) Weeks 5-12 field exports: cash rate of lineups whose
   lowest-projected non-DST player (our as-entered proj.csv; field players missing from it count as 0) is below vs
   at/above 5, 6, 7, 8 pts; and of lineups with 0 vs 1+ non-DST players whose sim 20th percentile (sims.npy) is under 3.
   Report per week as well as pooled (weeks up, as in docs/top1_features.md). (b) Rebuild the flex shadow 150 per week
   with a per-player floor (min projection) at the best threshold; report cash rate, money (week's prize table; weeks
   5-8 use week 9's), top 1%, top 10%, average, best vs the current flex-shadow build (as of week 11 rules). Needs the
   weeks 11-12 All Entries exports and prize tables.

## Week 10 (2026-w10) result — see docs/week10_review.md (Mon Nov 16)
150 entries = edited 149 + free entry (all matched by entry Id). Won $3.53 (all on the 149; free entry 141.3, $0).
**Net -$3.92, running total -$12.87.** Field mean 146.4 (cash line 154.2); entered 124.2, 31 cashed, 11 top-10%, 0
top-1%. Every shadow set lost (best v3 repeats -$0.26, median-70 plain -$2.60, cap 45 -$2.84). Sunday calls: E. Johnson
un-red +$1.53, Etienne cap ~$0. Low scores: nothing operational (no inactives, edit file exact); Bowers left early
(16 lineups). Projections: ours / FDR Friday / FanDuel FPPG equally accurate (MAE 5.52 / 5.35 / 5.34, rank corr
0.545 / 0.541 / 0.530); FDR-projection builds did worse (-$6.23 vs -$4.07, weeks 9-10). Model avg below the field
average all six weeks (5-10): construction, not projections. Reds net +$0.35. **Promotion kill rule: weeks 9-10 n 9,
0.74 under: does NOT fire, promotion stays ON.** Week 11: Doug enters 20 lineups; top-20 study (weeks 5-10): every
build lost; flex shadow -$0.28, cap 45 -$0.41, model -$0.54 (noise). Doug decided Nov 16: see 'WEEKS 11-12' above. Tables + scripts in weeks/2026-w10/ (review_scripts/). field_size set in week.toml.

## Week 9 run checklist (2026-w09), DONE
**State Mon Nov 9: step 6 (review) DONE, docs/week9_review.md; week-10 build tests DONE (review section 7). NEXT =
Doug's week-10 build call, then week-10 prep (copy week 9's week.toml; remove the Harrison trade entry; DEN RB check).**
**Doug, Nov 9: thinking it over; back Thursday afternoon Nov 12 (near weekly session limits). Open for him then:
(1) week-10 entered build (recommended: 100 model + 49 v1-flex median-70, or model 149; options in week9_review s8);
(2) winnings $5.12 (his) vs $5.13 (export; total -$8.95 uses the export); (3) push c671b38 + this note (not pushed).
Nothing for week 10 built yet: if FanDuel's week-10 list is out by Thursday, start the week-10 checklist steps 0-2
(copy week 9's week.toml, delete the pins, Harrison entry removed, `[grading] extra_sets` incl. the median-70 variants
as shadows once the build is picked).**
Earlier: **State Sun Nov 8 (pushed, 465946f): FINAL DONE and ENTERED (see "Week 9 final run"). NEXT = step 6, the week-9
review, once Doug drops the results export (Mon Nov 9 or later).** Week-9 review extras on top of step 6:
(a) Doug's entries = `entered_upload_149.csv` (the FIRST 149, regenerated and verified; report any mismatch);
(b) score `rebuild_pickens_out/entered_upload_149.csv` (and its six sets) beside the entered 149 as a comparison;
(c) Doug's hand-built free entry graded separately -> `docs/my_own_lineups.md` (DeMario Douglas), split his reported
winnings between the 149 and the free entry; only the 149 go in the running total (-$6.53 after week 8);
(d) Sunday status calls made BEFORE official inactives: St. Brown taken active on news while FanDuel still had Q (17
lineups), Pickens kept Q (was inactive: right), Skattebo out, Nabers active, H. Henry / D. Watson / J. Wright out on
news; report how those players scored; (e) PHI started Joe Milton III (projected 0, PHI 0 stacks): note;
(f) no FDR Sunday file this week (FDR test has week 9 Friday only). Then the "Week-10 build tests" (median-70
variants) and week-10 prep (step 0: week 9's week.toml copied, then DELETE the week-4-8-style pins and keep no
`promotion = false`).
**Lesson (Nov 8):** once Doug may have uploaded, copy the entered file aside BEFORE any rebuild (the Pickens rebuild
overwrote the uploaded 149; it had to be regenerated).
Earlier: **State Fri Nov 6: Friday DONE (see "Week 9 Friday run"). Next = Sunday: re-download fd_players.csv (diff vs
`fd_players_fri.csv`), save fdr_projections_sun.csv, FINAL lines + weights (SEA moved -4), inactives (Sunday rule;
Doug's calls on Nabers / Diggs), then the six builds + combine_entry (step 5): **100 median-70 + 49 model, flag over 70%** (Doug, Nov 6).**
**EXPOSURE RULE (Doug, Nov 6, built into combine_entry.py):** elite players have NO exposure cap = top 5 at their
position (QB/RB/WR/TE/DST) by FanDuel 2026 FPPG among players with 4+ games played, with no FanDuel injury tag and their
normal role (RoutingBump < 1.0, no RoleDrop, no GuardRescue, QB = starter); **BACKFILL (Doug, Nov 6, later): a
player who fails is skipped and the next eligible moves up, so each position has 5 elite when available.** Any non-elite player over 70% of the 149 (104 lineups): the model is rebuilt without him
into `weeks/2026-w09/model_excl/` (`optimize.py --exclude`, needs --subdir; main model folder untouched and still
graded) and recombined until all non-elite are <= 70%. **Report the elite table and any rebuild to Doug.** Friday
data: 25 elite (St. Brown Q skipped, Olave moves up); Allgeier 54% / Singletary 52% top non-elite, no rebuild needed (forced test at
50% rebuilt without both, 0 of 150 in model_excl, each 70 lineups = their median-70 share).
**Doug, Nov 6: (1) Shedeur gets NO projection: CLE stays at 0 stacks; CLE's other players (Judkins 14 Friday
lineups, Boston, Fannin) stay eligible as normal players. (2) Sunday, after inactives and BEFORE the final run,
confirm and report: Skattebo (D; drives Singletary's 43% exposure), St. Brown (Q), Pickens (Q), Nabers (knee DNP, no
designation).** Apply the Sunday status rule to each, then rebuild.
**State end of Nov 5 (pushed, d7f2ca1): step 4 DONE** (see "Week 9 review applied"): 7 reds, no greens, pool 94 Y
(ranked = false), SEA = Lock (Q), ARI = Minshew II, Charbonnet override; prelim / control / flex shadow / pool rebuilt.
**Friday (Nov 6) order:** Stafford status (LAR 0 stacks while Q), **Lock status (SEA 0 stacks while Q; if Lock is out
too, ask Doug who starts)**, re-download fd_players.csv + diff vs the Nov 3 file, statuses from the injury report,
save fdr_projections_fri.csv, rerun model.py and all sets (check Charbonnet stays eligible).
**State end of Nov 3 (all committed and pushed, head 7698fda):** Nov 3 additions: exact Pooch Punt money grading
(`data/2026-w09/prizes_pooch-punt.csv`), cash shadows `--no-draw` / `--median70`, and the **entered set = 75 median-70
+ 74 model via `src/combine_entry.py`** (step 5). Sunday order: final model build, median70, nodraw, cap 45, flex
shadow, pool, then combine_entry; report combined exposure (top 15, >50% flags) to Doug before upload.
**State Nov 3 evening: steps 0-2 DONE, prelim REBUILT with role-guard promotion ON (see "Week 9 preliminary run" and "Role guard and injury-driven role changes"); review sheet rebuilt with RoleDrop + Promoted columns, unmarked. Friday order: Stafford status FIRST (LAR stacks), ARI QB (Brissett unless Doug says Minshew), SF Kirk / Cooks (guarded unless Doug overrides), statuses + player-list diff, save fdr_projections_fri.csv. Next = Doug's sheet (step 4: colours, Pool / Rank,
RB greens shadow), then the pool build; Friday statuses.** Earlier: **State Nov 2: all week-9 tests done and decided (docs/week9_tests.md s1-10, docs/learn_from_winners.md). Nothing
built for week 9 yet: `config/2026-w09/` and `data/2026-w09/` do not exist.**
0. **New week.toml = copy week 8's, then DELETE the as-entered pins** (they keep weeks 4-8 reproducible and must not
   carry over): `[model.injury] bump_scale = {1.0...}` and `[model.implied_sensitivity] one_sided = false / WR = -0.34`. (From week 10: also delete `[model.role_guard] promotion = false`, the
   week 4-8 pin; week 9 has none.)
   Week 9 runs the new defaults (WR one-sided -0.57, bump_scale RB 0.8 / WR 0.45 / TE 0.3). Keep the WR depth split
   (`within_position = "depth_rank"`, `depth_rank_positions = ["WR"]`) and `stack_allocation = "proportional"` unless
   Doug says otherwise. Empty: `[status]`, `[overrides]`, `[prefs] red`, `[shadow.*]`, `[stacks.weights]`,
   `[stacks] extra_receivers` (Doug adds per week), `[contest]` field_size. Pool: kept for week 9 (Doug, Oct 26), the
   lists come from his week-9 sheet; pool review after week 9. `[grading] extra_sets = ["model_cap45", "flex_shadow", "nodraw", "median70"]`.
   Check the slate (byes / Thursday / SNF / MNF teams) against nflverse schedule_2026.csv.
1. FanDuel player list -> `data/2026-w09/fd_players.csv`; re-download Friday and Sunday, keep the earlier file and run
   `python src/diff_players.py <earlier> <new>`; report added / removed / tag changes before re-running model.py.
2. Prelim (week-8 recipe): `fetch_stats.py` (week 8 in), PRELIMINARY nflverse lines -> `lines.csv`, `[stacks.weights]`
   = round(2 x (implied - 16)), min 1; `[status]` from FanDuel tags + IR players with 3+ targets + carries a game;
   `model.py` (read role-guard / team-mismatch warnings); prelim optimizer run in `weeks/2026-w09/prelim/`; review sheet
   (recipe in the week-7 checklist). Check the FLEX mix.
3. Carry-overs to raise with Doug at the prelim: **McCaffrey** status (left week 7 hurt; SF bye week 8), **Jacobs** read
   (GB lead back: 11 car + 7 tgt, then 21 + 6), **Harrison** trade 0.15 / 0.9 applies if HOU is on the slate (remove the
   entry after ~3 HOU games), **Lamar** (1 snap week 8; BAL starter call via `[status.starting_qb]`), Jake Ferguson
   (4 snaps), ARI QB (Minshew 42% of snaps), TB pass volume (3 and 11 attempts).
4. Doug's sheet: red -> `[prefs] red` (+ `[shadow.red_lineups]`; DST reds as usual), yellow -> `[shadow.yellow]`,
   green -> `[shadow.green]` (**he will green RBs with clear role increases: shadow only**), Pool / Rank -> `[pool]`.
   Read-back rules in the week-7 checklist (counts per position, mismatches listed, Doug fixes the sheet).
4b. **FanDuel Research projections (Doug, Nov 3; weekly, record only):** Doug saves FDR's main-slate projections CSV
   Friday and Sunday morning as `data/2026-w09/fdr_projections_fri.csv` / `fdr_projections_sun.csv`. Check the
   names match `fd_players.csv` (list any that don't) and commit them with the week's files. Not used by the model.
   See "FanDuel Research projections test".
4c. **Doug's prelim notes (Nov 3), for Friday:** (1) **Stafford's Friday status FIRST THING** (LAR's starter; Q = 0
   LAR stacks, weight 21). (2) ARI QB: keep Brissett (default) unless Doug says ARI named Minshew; then
   `[status.starting_qb] ARI = "Gardner Minshew"` (check the FanDuel name). (3) SF: if Evans and Deebo are both out,
   the guard keeps Kirk / Cooks at 0 (unguarded they project 6.4 / 3.8; see "Role guard and injury-driven role
   changes"); no change unless Doug gives an [overrides] read.
5. Friday statuses; Sunday: FINAL lines + weights, inactives (active Q off the Q list, inactive -> out; Doug's Sunday
   rule in the week-8 checklist), rerun `model.py`, then the sets: final `optimize.py --week 2026-w09` (cap 25,
   entered), control `--subdir model_cap45 --cap 45`, `optimize.py --week 2026-w09 --pool`, and the flex shadow
   `optimize.py --week 2026-w09 --flex-shadow` (cap 25, not entered), and the **cash-style shadows (Doug, Nov 3;
   weeks 9-10, not entered)** `optimize.py --week 2026-w09 --no-draw` (projection-only objective, cap 25 -> nodraw/)
   and `--median70` (median objective, cap 105, overlap 7 -> median70/).
   **ENTERED SET CHANGED (Doug, Nov 3 evening): 75 median-70 + 74 current-model lineups; Doug, Nov 6: SUNDAY SPLIT
   100 median-70 + 49 model (his call; combine_entry defaults now 100 / 49), no duplicates, free entry as
   usual** -> `python src/combine_entry.py --week 2026-w09` (after the main and median70 builds) writes
   `entered_upload_149.csv` / `entered_readable_149.csv` / `entered_exposure.csv` / `entered_source.csv` (lineups
   evenly spaced through each build so each half keeps its stack mix; checks slots, cap, player list, out / Q / reds,
   duplicates; prints combined exposure top 15 and flags players over **70%** (Doug, Nov 6: over 50% is acceptable
   at 100 / 49, max-entrants run their top player ~66%): **report both to Doug**). All five full
   150 sets stay in their folders for grading (model = main folder, median70, nodraw, model_cap45, flex_shadow).
   Dry run on the prelim (Nov 3, scratch): 149 built, 0 duplicates, all checks passed, top Jacobs 45% / Kyren 44% /
   NO DST 37% (median70 alone has both RBs at 105 of 150), none over 50%. If a set stalls at cap 25, stop and ask
   Doug (no cap raise without him).
6. After the slate: `convert_results.py <export> --user gst1999`, `[contest] field_size`, `analyze_results.py` (grades
   model / control / pool / flex_shadow / nodraw / median70; with `data/2026-w09/prizes_pooch-punt.csv` (Doug's
   Prizes-tab screenshot, transcribed Nov 3: $35,000, pays ranks 1-265,100) and the All Entries export in raw/, every
   set gets exact cashed / won / net as if entered), `learn_from_winners.py --week 2026-w09` and `--compare
   2026-w05,...,2026-w09`, `docs/week9_review.md`. **Must include: Doug's RB greens vs projection and vs salary-matched
   non-green RBs** (plus the shadow-green lineup re-run), flex shadow vs entered, cap 45 vs 25, pool review, the
   carry-over calls (step 3), **Doug's RB reds split by reason, grouped by his sheet notes (Doug, Nov 5): role/news =
   E. Wilson (3rd on the depth chart); matchup = Jeanty (vs SF run D), Hampton (vs HOU), Ollie Gordon II (vs DET),
   Braelon Allen (vs KC): each group's actual vs projected, and what
   removing each group alone changed (lineup re-run with only that group red vs no reds)**, and winnings (ask; check the entry-history xlsx; running total -$6.53 after week 8).
   **Also the promotion kill-rule check** (Doug, Nov 3): every player in the final proj.csv with `GuardRescue` set and
   Proj 4+, projected vs actual FanDuel points (and the role-drop flags vs actual). Kill rule: if over weeks 9-10
   combined they under-score their projection by 1.5+ points on average, set `promotion = false` in defaults.toml and
   tell Doug (week 10 review decides; week 9 alone is reported, not acted on).

## FanDuel Research projections test (Doug, Nov 3) — collect weeks 9-12, test after week 12; NOTHING LIVE
- **Every week from week 9:** Doug downloads FanDuel Research's main-slate projections CSV Friday and again Sunday
  morning, saved as `data/<week>/fdr_projections_fri.csv` and `fdr_projections_sun.csv`. Archive them with the weekly
  files (commit; `data/<week>/*.csv` is tracked). On the first file, record its columns and match its names to
  `fd_players.csv` (aliases if needed). Projections and lineups never read them.
- **After week 12 (4 weeks, 9-12): does FDR's projection predict actual points beyond ours?** Same regression as the
  ownership test (`docs/week9_tests.md` section 8.1): rows = every slate player with a result and an as-entered
  projection of 4+; residual = actual FanDuel points minus our as-entered (Sunday final) projection; regress it on
  FDR's Sunday projection (also as FDR minus ours), controlling for position, log salary, week and our projection;
  standard errors clustered by game. Report the coefficient, se, p, each week's sign, and by position; repeat with
  the Friday file (does Sunday's news add anything?).
- **Only if it does: test a blend** (as section 8.3): nested leave-one-week-out blend weight (held-out week never
  used to fit), projection accuracy (MAE / bias) and lineups re-built as entered, reporting average, top-10%,
  top-1% and best per week. Doug decides; nothing adopted automatically.

## Role guard and injury-driven role changes (proposal Nov 3; BUILT + TESTED Nov 3; DECIDED Nov 3)
**Doug, Nov 3: promotion ON from week 9** (defaults.toml `promotion = true`; weeks 4-8 week.toml pin `promotion =
false`, checked: weeks 7-8 rebuild identical). **Snap projection NO. Role drop: flag only, no scaling.** **Kill rule:**
each weekly review reports the players promotion lifted to 4+ (projected vs actual); if they under-score by 1.5+ points
on average over weeks 9-10 combined, turn promotion off and tell Doug. New week.toml files must NOT copy the
`promotion = false` pin from weeks 4-8.
**Results: docs/role_guard_tests.md.** Switches in defaults.toml `[model.role_guard]` (promotion, snap_projection,
role_drop_action), code in src/dfs/snaps.py + project.py, history test `src/fit_role_guard.py`. Off = projections and
draws identical (weeks 5-9 checked). Recommendation: **1 promotion YES narrowly** (history bias -3.29 -> 0.00, RMSE
5.29 -> 3.99; weeks 5-8 avg -0.29, top-10% 34 vs 35, top-1% 1 vs 0, money +$0.75; live 4+ promoted 5.09 vs 3.01, n 31:
watch); **2 snap projection NO** (fires twice in 3 seasons); **3 role-drop scale NO, flag kept** (history better, n 44,
but live Skattebo / Hockenson wrong; the flag prints in model.py and fills proj.csv RoleDrop: reporting only, live).
If Doug turns promotion on: pin `promotion = false` in weeks 4-8 week.toml, re-run model.py + sets.
Why the guard misses promotions: it tests `RoleVol` = the player's own 2026 targets + carries per game over ALL his
2026 games, before routing; volume inherited from OUT teammates (`GainedVol`) never counts, and a player active with
no stat row (Kirk: SF week 7, 30% snaps, 0 targets) is "no 2026 data". SF scenario (Evans + Deebo OUT, in-process):
guard on Kirk 0 / Cooks 0; guard off **Kirk 6.4** (FanDuel FPPG fallback = his 2025 HOU role) / **Cooks 3.8** (still
below min_proj 4). Routing adds little (Cooks +0.7, Watkins +0.4) because both have been absent since weeks 6 / 5,
so SF's current usage already reflects it. Week 7, the one game without both: targets Kittle 10, McCaffrey 7, Watkins
6 (76% snaps), Cowing 5, Cooks 3 (68% snaps), Black 3, Kirk 0 (30%). So the model's Watkins-as-WR2 matches the evidence;
Cooks' snaps rose 12 -> 40 -> 52 -> 68% weeks 4-7 without the targets following.
Proposed (each a switch, OFF, history-tested weeks 4-8 + 2023-25 with nflverse snap counts before Doug decides):
1. **Promotion path:** the guard passes a player if RoleVol + GainedVol >= 3 (inherits a starter ruled out this week),
   OR his targets + carries per game over the team's last 2 games >= 3 (role already grown), OR he played 50%+ of
   snaps in the team's last game. Cooks would pass on snaps (68%), projecting 3.8.
2. **Active-but-no-stats players** (snap row, no stat row, like Kirk): project from recent snaps / role, not the
   FanDuel FPPG fallback; stay 0 below 50% snaps.
3. **Reverse case, role drop (Emanuel Wilson: SEA RB1 by projection 11.0, 0% snaps week 8 while Charbonnet 37% and
   Price 48% appeared):** flag, don't zero: a player active last game with under 10% snaps after averaging 30%+, and
   not on the injury list, goes in the prelim warnings and the review sheet (Doug reds or reads him). A
   recency-weighted volume option tested on history alongside.

## Week-8 backlog
- **Per-position redistribution mode**: RB out = routing by position; WR out = depth split; TE out = old 80% rule or none.
  Basis: the section 11.2 accuracy table (players moved 1+: RB out 6.65 routing vs 6.70 old; WR out 6.53 depth vs 6.77 pro
  rata; TE out 4.71 none / 4.75 old vs 5.15 routing).
- **Cap the boost to depth players**: the depth split projects the players it raises at 5.1 and they scored 3.6
  (partly covered now by the WR/TE role guard).
- **Per-player random streams** in the projection sims, so a change to one player stops reshuffling everyone else's
  draws (docs/week7_prep.md 1.1): cleaner lineup tests.
- **Zero-score risk**: 9.7% of live slate players score 0 vs 3.5% in the history rows (week7_prep 3); a play-probability
  term for players without a stat row in their team's recent games.
- **Ownership**: chalk under-predicted ~10 pts; needs a pre-lock signal the field sees (full Guru lists weekly, or a
  public ownership projection). Guru / cheap-new-role flags were tested and dropped.
- **Harrison trade**: Arizona side fixed Oct 26 (present share); remove the trade entry after ~3 Houston games.
- 149-lineup script (still an inline snippet each week).
- Pool mode: raise pool players to `raise_cap_to` on a stall too, not only when the capacity arithmetic fails (week 7).
- From the week-7 review (section 6): DONE Oct 26 (docs/week8_prep.md): player-file refresh check, Harrison factor,
  ARI side via present_share, Q routing (on), yellows to shadow, TE-in-FLEX test (cap off), relief +2, control and pool
  kept, `assign_forced` fix.
- **Week 9 carry-overs:** McCaffrey's status (left week 7 injured; SF bye in week 8); Jacobs' read (two games: 11 car
  + 7 tgt, then 21 car + 6 tgt: GB's lead back); Harrison 0.15 / 0.9 applies (HOU back on the slate, if it is); pool
  review after week 9. New from the week-8 review: Lamar (left after 1 snap; BAL starter call), Jake Ferguson (4 snaps),
  ARI QB (Minshew 42% of snaps), TB pass volume (3 and 11 attempts). Flags to test on history (no change yet): WR
  over-projection / stronger WR correction at 24+ totals, routing bump size, RB vs field + TE flex.
- **Week-9 tests DONE Nov 2 (docs/week9_tests.md; nothing changed, Doug decides before the week-9 prelim):**
  1 RB/flex NO (RBs calibrated; gap = flex choice; TE slope 0.53 above 10 better in history but -0.6 a lineup, flex TE
  only -9/week; TE-flex cap -0.2, stalls week 7). 2 WR YES, one-sided refit b -0.57 (no raise below 22.5; history bias
  +0.72 -> +0.35, RMSE 7.099 -> 7.073; lineups 0.0); Doug's 24+ term c 0.27 works but smaller. 3 routing YES, bump x k
  by out position RB 0.8 / WR 0.45 / TE 0.3 (history k 0.61-0.73 every season; moved bias +1.23 -> +0.06; live wks 6-8
  kept 20%; lineups -0.4). 4 bad-defence games NO (28 games 2020-25; Vegas totals already +4.4; (a)/(b) no edge,
  underdog side +1.2 = all underdogs; (c) corr 0.43 vs 0.24 p 0.28). Underdogs in general beat FD expectation ~2.5 vs
  favourites (p 0.003), mostly already in the projections. Yes items need code built OFF + week pinning.
  Scratch scripts were in the Nov 2 session scratchpad (w9/), not in the repo.
- **Doug, Nov 2: tests 2 and 3 ADOPTED, ON from week 9 (defaults.toml); tests 1 and 4 no change.** WR correction:
  [model.implied_sensitivity] one_sided = true, WR = -0.57 (project.implied_shift). Injury bump: [model.injury]
  bump_scale = {RB 0.8, WR 0.45, TE 0.3} (usage.redistribute_out; also Q routing; trades NOT scaled). Weeks 4-8 pin
  bump_scale 1.0, weeks 7-8 pin one_sided false / WR -0.34; weeks 4-8 rebuild bit-identical (proj + sims). tests/test_week9.py.
  Week 8 under the new defaults: 202 of 482 players' draws move; the largest drops are high-total WRs (Lamb -1.8,
  Douglas -1.9) and bumped teammates (bump 1+: 2.24 -> 1.32 avg). WATCH ITEM for next season: bad-defence games' FD
  scoring correlation 0.43 vs 0.24 (n=28, p 0.28): recheck with 2026 added.
  RB reds check (docs/week9_tests.md s5): reds NOT the main RB-gap driver (wk5, no reds, gap -19.4); gap mostly fewer
  RBs (2.2 vs 2.6/lineup) + non-red RBs; but RB reds cost +2.2 (wk7) / +1.0 (wk8) a lineup, 10.4 of wk8 12.6 gap.
- **RB/flex (week9_tests s6-7, Nov 2): NO live change (Doug agreed).** Stack rule not the cause (no lineup needs 2 TEs;
  RB bring-backs allowed); RB sims calibrated (p90 10.1% / p95 5.4%); flex TEs beat the passed-over RBs +0.4; history
  TE tiers <8 / 8-10 / 10-12 / 12+ bias -0.1 / +0.5 / -0.2 / +2.6: no mid/low fix.
  **SHADOW BUILD weeks 9-10:** after the real final build run `optimize.py --week 2026-w09 --flex-shadow`
  (-> weeks/<week>/flex_shadow/; RB stack pieces + TE flex top-5 by salary) and put "flex_shadow" in the week's
  `[grading] extra_sets` so Monday grades it. Not entered. Same for week 10.
- **Tests 8-10 (week9_tests s8-10, Nov 2; nothing changed, Doug decides):** 8 ownership signal REAL but NOT usable:
  actual ownership beats our projection +1.42 per log unit (~+1 pt per doubling, p < 0.001, every week; QB +3.5,
  RB +2.1), but projected ownership (LOWO, + news / position slopes, MAE 2.60) carries none of it (-0.39, p 0.74);
  blend lineups 103.8 vs 104.9 as entered (top-1% 1 -> 0); actual-ownership ceiling 108.0 / top-1% 4. Needs an
  outside pre-lock ownership source. 9 cheap DSTs NOT under-projected (live +1.1, se 1.1, only wks 6-7; history weak
  matchups -0.28); our weeks 7-8 shortfall = reds (3 of 8 / 7 of 8 cheap DSTs red; reds right on points). 10 cap swap:
  cap 45 - 25 avg +5.5 / +1.9 / -2.9 / +1.2, top-1% level, best worse 2 of 4, p10 -1.0, money +$0.18/week; nothing
  blocks it; if adopted: week.toml `exposure_cap = 45`, control `--subdir model_cap25 --cap 25`, extra_sets
  ["model_cap25", "flex_shadow"], pool and flex shadow at the entered cap (or `--cap 25`). Week 4 has no sims.npy.
- **Doug's decisions on tests 8-10 (Nov 2):** 8 no blend; ownership signal PARKED unless Doug finds a free pre-lock
  ownership source (then shadow-test it 2 weeks). 9 DST reds stay as is. 10 **no swap: cap 25 entered, cap 45
  control** (`--subdir model_cap45 --cap 45`, `[grading] extra_sets = ["model_cap45", "flex_shadow"]`), keep measuring both.
- **Week 9 reads:** Doug marks greens on RBs with clear role increases (shadow-only, `[shadow.green]`, as usual).
  **Monday's week-9 review must report the RB greens vs projection (actual - proj each and as a group) and vs
  non-green RBs at the same salary** (salary-matched, e.g. within $300 or the same $500 band, same slate; proj 4+),
  plus the usual shadow-green lineup re-run.

## Learn from winners (Nov 2) — see docs/learn_from_winners.md; WEEKLY REVIEW STEP from week 9
Doug: add to every weekly review. After `convert_results.py`: `python src/learn_from_winners.py --week <week>`
(reads the full export in `data/<week>/raw/`, `--export` if there are several csvs; writes `weeks/<week>/winners.csv`
and `winners_top_owned.csv`; model set + every `[grading] extra_sets` set in the most-owned exposure table), then
`--compare 2026-w05,...,<week>` (differences vs the field top 10% in all weeks / all but one / fewer) and report both,
plus below-median share and the cap check (model vs control on the 10 most-owned; hit = top 10% at 1.2x field).
Weeks 5-8 result (nothing changed): every week we had -0.5 RB a lineup, FLEX RB 27% vs top 10% 75% (field 64%), TE
salary +$2,300, DST +$500 (cheap DST 19% vs 55%), avg player ownership 11.2% vs 17.6% (field 16.8%). Winner traits =
RB in FLEX and cheap DST (top 10% beyond the field the same way); QB+2 / bring-back is our rule, not a winner trait
(top 10% = field; top 1% leans our way). Below the median 80 / 61 / 48 / 72% of our lineups (avg -23.4 / -6.3 / 0.0 /
-12.2). Cap: binds (28 of 40 most-owned at the cap), but cap 45 adds more to the chalk that missed (+4.0) than to the
hits (+2.2); lineups +1.4 avg, top-1% 1 vs 1; it changes ownership ~1/5 of the gap and none of the RB / TE / DST gap.
Weeks 5-6 controls were scratch builds at cap 45 (not in weeks/).

## Week-10 build tests (Doug, Nov 6) — AFTER Sunday's slate, not before; analysis only
Variants of median-70 on weeks 5-9 rebuilds (scratch, `optimize.py --median70 --subdir <absolute scratch path>`;
week 9 once graded), **one change at a time** vs plain median-70: (1) more RB in the FLEX (e.g. TE in the FLEX only
for top-5 TEs by salary, the flex-shadow rule); (2) relaxed stack rule (QB + 1 allowed, bring-back optional); (3)
repeats of the top lineups allowed (up to ~30% of 150, like max-entrants' 106 distinct per 150). Report per week:
cash rate, money as-if (Pooch Punt prize table), average, top 1% (plus top 10% and best, the standing rule). Doug
decides the week-10 build from it. Note no-draw / some caps can't build week 7: report any variant that stalls.
**DONE Nov 9 (docs/week9_review.md section 7; weeks/2026-w09/week10_build_tests.csv).** v3 = plain's top 105 by its
objective + top 45 repeated. All built 150 every week. Weeks 5-9 net / top-10% / top-1%: model -8.59 / 42 / 4; plain
-10.96 / 35 / 3; v1 -8.77 / 38 / 2; v2 -6.71 / 26 / 1; v3 -10.85 / 34 / 5; model 100 + v1 49 -8.38 / 36 / 4; week 9's
plain 100 + model 49 -10.53 / 36 / 4. Gaps under $4.30 over 5 weeks vs $5-7 single-week swings: noise-level.
Scratch scripts (gone next session): in-process build = eligible_pool + Proj = median of sims + build_lineups with
mean_weight 1, cap 105, overlap 7 (skip ownership.attach: it writes weeks/<w>/ownership_train.csv).

## Top finishers and max-entrants (Nov 6) — docs/top_finishers.md, docs/max_entrants.md; analysis only
**NFL and NBA are kept COMPLETELY SEPARATE (Doug, Nov 6): no pooled numbers across sports, ever.** The NBA repo has
its own copy of top_finishers.py (copy, don't link). Aggregated only: never write other users' names (anon user_001).
`python src/top_finishers.py` (weeks 5-8 exports; cash via the week-9 Pooch Punt prize table, which reproduces Doug's
weeks 5/7/8 winnings exactly): max-entry (150) users 49% of entries, 63% of top-1%, cash 51.8% vs 41.4% (one entry),
return 1.43 vs 1.05 (field 1.26, overlay every week); us 0.73; top-1% clusters are one lineup entered 150 times.
`python src/max_entrants.py --builds <scratch>` (model / no-draw / median-70 / cap 45 rebuilt for weeks 5-8 into a
scratch folder with `optimize.py --subdir <absolute scratch path>`; model matched archived uploads 150/150 each
week; no-draw can't build week 7): **median-70 looks most like the max-entrants every week, the model least.** Gaps
no build closes: RB in FLEX (theirs 72%, top-1% 84%; model 26%, median-70 46%), the QB + 2 + bring-back rule (theirs
43-55%), lineup repeats (106 distinct per 150). Nothing changed; each would be its own test (Doug decides).

## History refits (Oct 12) — see docs/phase2_history.md
`fetch_stats.py --seasons 2020-2025 --history` puts player stats, team stats and schedules with Vegas lines in
`data/cache` (untracked); `fit_history.py` refits DST, injury share, spread and calibration on 2021-2025, leave-one-season-out,
recent seasons weighted 0.75 per year back. **No defaults changed; Doug and Claude decide before week 7.** Findings: DST
-0.35 on opponent implied total holds (own DST average predicts nothing); injury volume goes to the missing player's own
position (WR 93% total / 77% to WRs, RB carries 95%, RB targets 70%, TE 49%) while the model spreads 80% pro rata across
positions; RB spread 1.376 holds (1.36), QB/WR/TE want 1.15/1.17/1.22 but a flat factor over-widens 16+ players;
calibration slope above 16 fits 0.36 with Vegas totals (0.28 then), RB slope 0.12 holds, moving the knees gains nothing.
The slope, the routing and a tapered spread were then adopted for week 6 (week6_prep.md section 9).

## Phase 2 roadmap (in priority order)
1. **Prior-season blend** — DONE Oct 5 (docs/phase2_prior_blend.md): usage 2 pseudo-games, efficiency 4 games of 2025.
   Week-4 RMSE 8.30 -> 8.08, 20+ tier gap +7.1 -> +4.2; also better on 2025 wks 4-18 (with 2024 prior). Residual
   structural bias (~+0.7 overall, ~+2 at 20+) remains — candidate: heavier TD-rate shrinkage, tuned with the same backtest.
2. **Ownership model** — DONE Oct 5 (docs/phase2_ownership.md). Week-4 CV MAE 3.2 pts (null 4.2), log-r 0.73. Misses
   mid-priced chalk (P. Washington 4.6% vs 30%, A. Jones 6% vs 40%) and QB ownership; would NOT have flagged the JAC
   stack. The FanDuel Guru lineup held 6 players owned 17-40% — candidate feature once 3+ weeks are recorded.
   Leverage OFF by default; week-4 backtest is noise-dominated (0.2 harmless, 1.0 costs ~10 pts of projection).
3. **Vegas-weighted stacks**: stack-team weights from implied totals instead of hand-set `[stacks.weights]` in week.toml.
4. Pass/rush defensive split adjustment (opponent yds allowed vs league avg, heavily shrunk). Doug supplied week-4 tables.
5. Better DST model; better starter detection (depth charts) instead of projection rank.
6. Backtest harness: re-run each archived week and score lineups vs actuals.

## Tech debt (honest)
Refactored Oct 5 into `src/dfs/` with config-driven rules. Verified: with the same hash seed the new projection code
reproduces the old model.py sims exactly (all 537 players x 10k draws), and the optimizer's pool, caps, green forcing and
stack-team draws match the old optimize.py exactly. Full optimizer run on 2026-w04 (Oct 5, blend off for comparability):
150 lineups, zero rule violations, 102 of 104 players shared with the archived run, exposure corr 0.97, stack counts
within a few lineups (exact match isn't possible: sims.npy wasn't archived). Known interaction (also in the old code): the
BUF rule requires Cook, so Cook's 25 cap is shared with non-BUF lineups and Josh Allen's green target of 25 lands at 21. Known gaps: starter detection misses teams whose last starter is
inactive (TB in week 4 had no starting QB flagged); the "raise exposure cap to 40 if infeasible" rule is manual
(`[optimizer] exposure_cap` in week.toml). Team codes: FanDuel JAC/LAR vs nflverse JAX/LA (`[teams]` in defaults.toml).
Vegas lines are entered by hand; three week-4 lines were estimates.
