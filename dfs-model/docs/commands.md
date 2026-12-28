# NFL cheat sheet (the commands Doug runs himself, weeks 13-18)

Run everything from the model folder (PowerShell or Git Bash):

```
cd "D:\FanDuel-DFS\dfs-model-starter\FanDuel-DFS Model\dfs-model"
```

`<week>` = `2026-w13` to `2026-w18` (all set up in `config/<week>/week.toml`: trades carried, your calls empty). A new trade
entry must be added to every later week's `week.toml` too. **Entry = 20 lineups ($1): weeks 15-18 the 20
highest-projected lineups of `median70_injcap`** (folder `median70/`: median-70 with the 30% cap on injury-lifted players;
Doug, Dec 14: its top 20 was +$6.83 over weeks 10-14, up in 4 of 5). Weeks 13-14 entered `median70_v2_low2` (median-70 v2
with at most 2 players projected under 5% owned; Doug, Nov 30). Every set, `median70_v2_low2` included, is still built and
graded on paper. The commands and the entry file path are the same as in weeks 11-12.

## 1. Friday update (after FanDuel's Friday injury tags)

1. Download FanDuel's player list for the Sunday main slate. Save it as `data/<week>/fd_players_friday.csv`.
   Optional, record only: FanDuel Research projections as `data/<week>/fdr_projections_fri.csv`.
2. Run:

   ```
   python src/weekly.py --week <week> --stage friday
   ```

   It takes 5-8 minutes. It diffs the list against the previous one, refreshes the nflverse stats, sets statuses
   from FanDuel's tags, fetches the lines, runs the model and builds every set, checks them, and writes the
   **preview** entry to `weeks/<week>/entry_20/upload.csv`. Don't upload the preview.
3. Review sheet (news calls only):

   ```
   python src/review_sheet.py --week <week> build
   ```

   Open `data/<week>/review_sheet.xlsx`. Mark only news-based calls (a backup who becomes the starter, a player back from IR, a real role change):
   - **Color** = `red` (left out of every set).
   - **Cap** = a number (most lineups he can be in).
   - **Note** = why.

   Save it as `data/<week>/review_sheet_reviewed.xlsx`, then run:

   ```
   python src/review_sheet.py --week <week> apply
   python src/weekly.py --week <week> --stage friday --keep-list --no-fetch
   ```

   `apply` prints the reds, caps and notes it wrote into `week.toml`. Check them.

**Check in the Friday output:**
- The player-list changes (new O / Q tags, players added or removed).
- `statuses: N out ..., N questionable (held out): ...`: the Q list is everyone FanDuel tags Q. They stay out of
  lineups unless FanDuel clears them by Sunday.
- `stack weights: ...`. A team at 1-3 has a low implied total.
- The model warnings (after `--- model.py ---`), especially **a team with no starting QB** or the wrong starter.
  Fix it in `week.toml` under `[status.starting_qb]` (e.g. `SEA = "Drew Lock"`, exact FanDuel name) and rerun with
  `--keep-list --no-fetch`. A team with no starting QB gets 0 stacks.
- `starting QB calls: ...`: the teams you named in `[status.starting_qb]`. They get no starter checks (Dec 28).
- `--- rule check ---`: every set `0 problems`. "N under $59,500" is allowed (salary-floor fallback).
- `STOPPED SHORT: 149 of 150 lineups (no stack team left ...)`: the slate can't fill that set under the caps (small
  slates; week 16's no-draw). Nothing to do: it is kept and graded with the lineups it has. `NOT BUILT, paper set only`
  or `PROBLEM in <set> (paper set, not entered)`: also fine to upload; tell Claude on Monday. The entry build runs first
  and only its own problems stop the run (Dec 28).
- If the run stops with `INVALID` or `FAILED`, don't upload anything. The message says which step. Lines not yet
  posted for a game: rerun later, or add `--keep-lines` to keep the existing `lines.csv`.

## 2. Sunday final (after about 11:30 CT, when the early-game inactives are out)

1. Download FanDuel's player list again and save it as `data/<week>/fd_players_sunday.csv`. FanDuel marks official
   inactives `NA`. The script counts them as out.
2. Run:

   ```
   python src/weekly.py --week <week> --stage sunday
   ```

3. **Upload file: `weeks/<week>/entry_20/upload.csv`** (FanDuel: Upload lineups, 20 entries). The 20 lineups
   with names are in `entry_20/readable.csv`, and player counts are in `entry_20/exposure.csv`.

**Check in the Sunday output** (same as Friday, plus):
- `=== ENTRY (upload this): ... ===`, `20 lineups from median70` (= median70_injcap; weeks 13-14: `median70_v2_low2`), the stacks and the most-used players (one or two players in all 20 is normal for the median-70 builds; the projections shown are
  medians). If
  it says `PREVIEW`, you ran `--stage friday`.
- `named starting QB with no 2026 games, projected from his FanDuel average (not 0)`: from week 15 a QB you name
  in `[status.starting_qb]` who has no 2026 games gets the figure the "no 2026 usage data" warning prints, instead of
  0 (Doug, Dec 14). An `[overrides]` read still wins.
- `projected 0, check before upload (no 2026 games)`: active players the model zeroed whose warning figure is 7+
  (e.g. week 14 Pacheco 7.9, week 13 Slovis 7.7). Display only: if one really starts, name him (QB) or give an
  `[overrides]` read and rerun with `--keep-list --no-fetch`.
- 4pm-game players FanDuel still tags Q stay out (inactives for late games come out after you upload). That's the
  standing pull-questionables rule.

**Guards (Dec 8, after week 13's Mac Jones / stale-Q morning):**
- A name in `week.toml` that isn't on FanDuel's list **stops the run before model.py**, with the closest spelling
  (week 13: `"Sam Laporta"` = LaPorta; that cap was silently ignored). Fix the spelling and rerun. Names in
  `[shadow]` / `[pool]` only warn.
- `CHECK:` lines after model.py, repeated at the end under `=== N CHECK(S) BEFORE UPLOAD ===`:
  - (teams not named in `[status.starting_qb]`) a team whose starting QB isn't its highest-salaried QB still on the list, or isn't last week's starter (week 13:
    Mac Jones $6,700 over Purdy $8,300). If the other QB starts: `[status.starting_qb] TEAM = "Name"`.
  - a team with no starting QB (0 stacks).
  - Sunday only: the list saved before 10:30, no `NA` tags on it (inactives not posted yet), or 3+ players projected
    10+ still Q (stale tags: re-download, or clear the active ones with `[status] active`).
- The end of the output also shows the 20: QBs, stacks, **your caps (cap -> lineups in the 150 / in the 20)**, your
  `active` and starting-QB calls, and anyone in more than half of the 20. Read it before uploading.

### Late news (clear or cap a player)

Edit `config/<week>/week.toml`, in the DOUG'S CALLS part at the top or the `[prefs]` blocks:
- Clear a player FanDuel still shows Q / O / IR: add him to `active = ["Exact Name"]` under `[status]`.
- Cap a player: under `[prefs.player_cap]` add `"Exact Name" = 3` (at most 3 lineups per set).
- Rule a player out on news: add him to `out = [...]`, or to `red = [...]` in `[prefs]`.
- New starter: `[status.starting_qb]` `TEAM = "Name"`; a backup RB / WR taking the job: `[prefs.starter_override]`
  `TEAM = ["Name"]`.

Then rerun without re-reading the list:

```
python src/weekly.py --week <week> --stage sunday --keep-list --no-fetch
```

- **Not uploaded yet:** upload the new `entry_20/upload.csv`.
  **Then record it:** `python src/weekly.py --week <week> --uploaded latest` (see "Which run was uploaded" below).
- **Already uploaded, and you are leaving it:** do nothing. The first run is the one recorded.
- **Already uploaded, and you want to change it:** on the contest's edit-entries page,
  download the edit-entries file (header starts `entry_id,contest_id,...`), save it in `data/<week>/`, then run:

  ```
  python src/edit_entries.py --week <week> --template data/<week>/<that file>.csv
  ```

  Upload `weeks/<week>/entry_20/edit_entries.csv` on the edit-entries page. It prints how many entries changed. Any
  entry that wasn't one of the uploaded 20 (a free entry) is left as it was. After uploading it, record it with
  `--uploaded latest` as above.

**Which run was uploaded (Dec 28).** A Sunday rerun never overwrites the earlier run: before writing anything it moves
that run's entry and paper sets to `weeks/<week>/run_<HHMM>/` (its start time). `entry_20/` always holds the newest run.
`entry_20/stage.txt` has an `uploaded:` line: **the first Sunday run, unless you say otherwise**. Say so with
`python src/weekly.py --week <week> --uploaded latest` (the newest run) or `--uploaded 1127` (that start time); the end of
every Sunday run prints which one is recorded. Monday's `paper_results.py` grades the entry and every paper set from
that run, and warns if your entries in the export fit another run better.
If a rerun says it could not move the previous run, close its files in Excel and rerun; nothing was changed.

## 3. After the slate (Monday or Tuesday)

1. Download the contest's All Entries export into `data/<week>/raw/` (the file name doesn't matter). Save the Prizes
   tab as `data/<week>/prizes_pooch-punt.csv` (`rank_from,rank_to,prize`) if the prize table changed. Without
   it, the latest earlier table is used.
2. Run:

   ```
   python src/paper_results.py
   ```

   It updates `docs/paper_results.md` (net by week for every set, full and top 20, plus the entered row) and
   `docs/paper_results.csv`. The ENTERED row is your 20 as entered: won, net, cashed, best. It also **loads the week's
   export for projected ownership** (which drives median70_v2_low2's low-owned cap) and fills `field_size` in `week.toml`: look for
   `<week>: results loaded for projected ownership`. Run it before the next Friday update. If it says the export is in the
   wrong folder, move it and rerun. If you replace an export: `python src/paper_results.py --rebuild <week>`.
   It then writes **`docs/interventions.md`**: your caps and hand edits vs without them, every week from 13, with a
   running total. Caps: the entry build is rebuilt once without your `[prefs.player_cap]` (about a minute; kept as
   `weeks/<week>/paper/<entry build>_nocaps.csv`: `median70_nocaps.csv` from week 15, `median70_v2_low2_nocaps.csv` weeks 13-14). Hand edits: your kept entries vs the `entry_20` lineups they
   replaced (cancelled lineups count too: fee saved minus what they would have won). Your own free entry is left out.
3. Note the winnings and anything odd (inactives, late swaps) for the week-18 summary.

## What stays fixed (weeks 13-18)

No rule changes through week 18 (Doug, Nov 30; bug fixes only). Your weekly calls (news reds, caps, statuses, starting QBs,
starter overrides, extra stack receivers) are inputs, not rule changes. The pool set stays stopped. After week 18: v2 is compared
with the flex shadow on paper.

## Files

| What | Where |
|---|---|
| Your calls | `config/<week>/week.toml` (top part + `[prefs]`) |
| Automatic statuses + stack weights (rewritten each run) | `config/<week>/auto.toml` |
| Lines | `data/<week>/lines.csv` |
| Entry (upload) | `weeks/<week>/entry_20/upload.csv` |
| Every set | `weeks/<week>/` (model) and `model_cap45/`, `flex_shadow/`, `nodraw/`, `median70*/` (entry build: `median70/` from week 15, `median70_v2_low2/` weeks 13-14) |
| Run logs | `weeks/<week>/model_log.txt`, `build_log_*.txt` |
| Paper table | `docs/paper_results.md`, `docs/paper_results.csv` |
| Your interventions (caps, hand edits) | `docs/interventions.md`, `docs/interventions.csv` |
