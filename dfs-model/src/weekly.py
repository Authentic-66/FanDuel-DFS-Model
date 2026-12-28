"""Doug's Friday update and Sunday final in one command (Nov 16; docs/commands.md).

    python src/weekly.py --week 2026-w13 --stage friday     # data/2026-w13/fd_players_friday.csv
    python src/weekly.py --week 2026-w13 --stage sunday     # data/2026-w13/fd_players_sunday.csv

Steps (stops on any problem):
 1. FanDuel list: data/<week>/fd_players_<stage>.csv is diffed against the current fd_players.csv (players added /
    removed, tag and salary changes), then copied over it.
 2. nflverse stats + snaps refreshed (fetch_stats.py); --no-fetch skips it.
 3. Statuses from FanDuel's tags -> config/<week>/auto.toml [status] (week.toml adds to / overrides it):
    O, D and NA (Sunday's official inactives) -> out; IR with 3+ targets + carries a game this season -> out (their
    volume is routed to teammates); Q -> questionable (held out of lineups). Players FanDuel clears drop off.
 4. Lines: nflverse games.csv spread / total for the slate's games -> data/<week>/lines.csv, and stack weights
    round(2 x (implied - 16)), min 1 -> auto.toml [stacks.weights]. --keep-lines keeps the existing lines.csv.
 5. model.py, then every set: model (main folder), model_cap45, flex_shadow, nodraw,
    median70 (30% injury cap), median70_plain, median70_v1 / v2 / v3, median70_v2_low2 (v2 + low-owned cap), and pool if [pool] lists exist.
 6. Rule check of every set (slots, salary, out / Q / red players, duplicates; repeats only in v3; low-owned cap).
 7. ENTRY = the 20 highest-projected lineups of the [entry] build (weeks 13-14: median70_v2_low2; weeks 15-18: median70 = injcap, week.toml) -> weeks/<week>/entry_20/upload.csv (+ readable.csv,
    exposure.csv). Friday's is a preview. 
Reruns (Doug, Dec 28; src/dfs/runs.py): before a Sunday rerun writes anything, the previous run (entry, sets,
projections, inputs) moves to weeks/<week>/run_<HHMM>/ (its start time). entry_20/stage.txt records which run was uploaded:
the first one, unless `python src/weekly.py --week <week> --uploaded <HHMM>|latest`. paper_results.py grades that run.
The entry build runs first. A paper set never stops the run (Doug, Dec 28): one the slate can't fill stops short, one that
fails is reported, its files are removed and the run carries on. Problems in the entry build still stop it.
Guards (Doug, Dec 8; src/dfs/guards.py): a name in week.toml that is not on the slate stops the run (before model.py);
starting-QB and (Sunday) stale-tag warnings print after model.py and again at the end with a summary of the entry.
Late news after uploading: edit week.toml (see docs/commands.md), rerun --stage sunday --keep-list, then
src/edit_entries.py writes FanDuel's edit-entries file."""
import argparse
import datetime as dt
import io
import os
import shutil
import subprocess
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor

import pandas as pd

from dfs import config, data, guards, optimize as opt, runs

HERE = os.path.dirname(os.path.abspath(__file__))
GAMES = 'https://github.com/nflverse/nfldata/raw/master/data/games.csv'
IR_MIN_VOL = 3.0
ENTRY_DIR = 'entry_20'   # build and size: [entry] in defaults.toml (weeks 11-12 pin flex_shadow)
LOW_OWN_SETS = {'median70_v2_low2'}
RB_PIECE_SETS = {'flex_shadow', 'median70_v1'}
# Full build names for printed output (folder names stay as they are: median70/ = the injury-capped build).
BUILD_LABELS = {'median70': 'median70_injcap (median-70, injury-promoted players capped at 45 of 150; folder median70/)',
                'median70_plain': 'median70_plain (median-70, no injury cap)'}


def build_label(build):
    return BUILD_LABELS.get(build, build)   # rb_stack_pieces builds: [optimizer] no_qb_own_rb = "rb_pieces" applies
SETS = [   # (folder, optimize.py args)
    ('model_cap45', ['--subdir', 'model_cap45', '--cap', '45']),
    ('flex_shadow', ['--flex-shadow']),
    ('nodraw', ['--no-draw']),
    ('median70', ['--median70', '--injury-cap', '45']),   # = median70_injcap: entry weeks 15-18 (Doug, Dec 14)
    ('median70_plain', ['--median70', '--subdir', 'median70_plain']),
    ('median70_v1', ['--median70', '--variant', 'flex']),
    ('median70_v2', ['--median70', '--variant', 'stack']),
    ('median70_v3', ['--median70', '--variant', 'repeats']),
    ('median70_v2_low2', ['--median70', '--variant', 'stack', '--low-own-cap']),   # entry weeks 13-14 (Doug, Nov 30); paper from week 15
]


def run(args, log=None):
    cmd = [sys.executable, os.path.join(HERE, args[0])] + args[1:]
    r = subprocess.run(cmd, cwd=HERE, capture_output=True, text=True)
    if log:
        with open(log, 'w', encoding='utf-8') as f:
            f.write(r.stdout + r.stderr)
    if r.returncode:
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit(f'FAILED: {" ".join(args)}')
    return r.stdout


def clear_set(week, folder):
    """Remove a failed set's files, so an earlier run's lineups are not graded as this run's."""
    for f in ('upload.csv', 'readable.csv', 'exposure.csv', 'stacks.csv', 'projections.csv'):
        p = os.path.join(week.out, folder, f)
        if os.path.exists(p):
            os.remove(p)


def build_sets(week, jobs, build, n_entry):
    """Run every set: the entry build first and alone (any failure, or fewer than n_entry lineups, stops the run), then
    the paper sets, which never stop it. -> (folders built, note lines for sets that stopped short or failed)."""
    log = lambda folder: os.path.join(week.out, f'build_log_{folder or "model"}.txt')
    built, notes = [], []

    def one(job):
        folder, args = job
        try:
            return folder, run(['optimize.py', '--week', week.name] + args, log(folder)), None
        except (Exception, SystemExit) as e:
            if folder == build:
                raise
            return folder, '', e

    def report(folder, txt, err):
        name = folder or 'model (main folder)'
        if err is not None:
            clear_set(week, folder)
            notes.append(f'{name}: NOT BUILT, paper set only, the run continues ({err}; log: {log(folder)})')
            print('  WARNING', notes[-1])
            return
        built.append(folder)
        print(f'  built {name}')
        for line in txt.splitlines():
            if line.startswith('STOPPED SHORT'):
                notes.append(f'{name}: {line}')
                print('    ' + line)

    first = [j for j in jobs if j[0] == build]
    if not first:
        raise SystemExit(f'[entry] build = "{build}" is not one of the sets')
    report(*one(first[0]))
    got = len(opt.read_upload(os.path.join(week.out, build, 'upload.csv'))[1])
    if got < n_entry:
        raise SystemExit(f'entry build {build_label(build)}: only {got} lineups, {n_entry} needed; nothing to upload')
    with ThreadPoolExecutor(3) as ex:
        for r in ex.map(one, [j for j in jobs if j[0] != build]):
            report(*r)
    return built, notes


def toml_list(name, items, notes):
    body = ''.join(f'  "{n}",{"  # " + notes[n] if notes.get(n) else ""}\n' for n in items)
    return f'{name} = [\n{body}]\n'


def ir_volume(week, cfg):
    """Targets + carries a game this season (nflverse), by FanDuel join key."""
    st = data.load_stats(week.stats(), cfg, before_week=week.number)
    st['vol'] = st.targets.fillna(0) + st.carries.fillna(0)
    return st.groupby('k').vol.mean()


def statuses(week, cfg, fd_path):
    raw = pd.read_csv(fd_path, dtype=str, keep_default_na=False)
    tag = raw['Injury Indicator']
    vol = ir_volume(week, cfg)
    raw['vol'] = raw.Nickname.map(data.norm_name).map(vol).fillna(0)
    notes, out, q = {}, [], []
    for r in raw.itertuples():
        t = tag[r.Index]
        if t in ('O', 'D', 'NA'):
            out.append(r.Nickname)
            notes[r.Nickname] = {'O': 'FanDuel O', 'D': 'FanDuel D', 'NA': 'FanDuel NA = inactive'}[t]
        elif t == 'IR' and r.vol >= IR_MIN_VOL:
            out.append(r.Nickname)
            notes[r.Nickname] = f'FanDuel IR, {r.vol:.1f} targets + carries a game'
        elif t == 'Q':
            q.append(r.Nickname)
    return out, q, notes


def lines(week, cfg, teams):
    games = pd.read_csv(io.BytesIO(urllib.request.urlopen(GAMES).read()), low_memory=False)
    fdmap = cfg['teams']['nflverse_to_fd']
    g = games[(games.season == week.season) & (games.week == week.number)].copy()
    g['away'] = g.away_team.replace(fdmap)
    g['home'] = g.home_team.replace(fdmap)
    g = g[g.away.isin(teams) & g.home.isin(teams)]
    missing = set(teams) - set(g.away) - set(g.home)
    if missing:
        raise SystemExit(f'lines: no nflverse game for {sorted(missing)}')
    if g.spread_line.isna().any() or g.total_line.isna().any():
        raise SystemExit('lines: nflverse has no spread / total yet for ' + ', '.join(g[g.total_line.isna()].away))
    stamp = dt.datetime.now().strftime('%Y-%m-%d %H:%M')
    rows = []
    for r in g.itertuples():   # nflverse spread_line > 0 = home favoured
        fav = r.home if r.spread_line >= 0 else r.away
        rows.append(dict(away=r.away, home=r.home, fav=fav, spread=abs(float(r.spread_line)), total=float(r.total_line),
                         note=f'nflverse games.csv spread_line/total_line, downloaded {stamp} (weekly.py)'))
    return pd.DataFrame(rows), g


def weights(ln):
    w = {}
    for r in ln.itertuples():
        for team, implied in [(r.fav, r.total / 2 + r.spread / 2),
                              (r.home if r.fav == r.away else r.away, r.total / 2 - r.spread / 2)]:
            w[team] = max(1, int(2 * (implied - 16) + 0.5))   # round half up (week 7: HOU 20.5 -> 21)
    return dict(sorted(w.items(), key=lambda kv: -kv[1]))


def check_sets(week, cfg, folders):
    sys.path.insert(0, HERE)
    from combine_entry import check
    fd = data.load_slate(week.fd_players, cfg['status'])
    probs = {}
    for f in folders:
        header, rows = opt.read_upload(os.path.join(week.out, f, 'upload.csv'))
        bad = check(rows, header, fd, cfg)
        if f == 'median70_v3':
            bad = [b for b in bad if 'duplicate lineup' not in b]
        info = fd.set_index('Id')
        floor = cfg['optimizer'].get('min_salary', 0)
        low = sum(info.Salary[list(r)].sum() < floor for r in rows)
        # QB + own RB ban (Doug, Nov 20): the builds with every RB as a stack piece
        mode = cfg['optimizer'].get('no_qb_own_rb', 'off')
        if mode == 'all' or (mode == 'rb_pieces' and f in RB_PIECE_SETS):
            for k, r in enumerate(rows, 1):
                q = [i for i in r if info.Position[i] == 'QB'][0]
                own = [info.Nickname[i] for i in r if info.Position[i] == 'RB' and info.Team[i] == info.Team[q]]
                if own:
                    bad.append(f'lineup {k}: QB {info.Nickname[q]} with his own RB {own}')
        if f in LOW_OWN_SETS:
            lo, own = cfg['optimizer']['low_own'], pd.read_csv(week.proj).set_index('Id').Own_proj
            for k, r in enumerate(rows, 1):
                n_low = int((own[list(r)] < lo['under']).sum())
                if n_low > lo['max']:
                    bad.append(f"lineup {k}: {n_low} players projected under {lo['under']:g}% owned (max {lo['max']})")
        print(f'  {f or "model"}: {len(rows)} lineups, {len(bad)} problems' + (f', {low} under ${floor:,}' if low else ''))
        if bad:
            probs[f] = bad[:5]
    return probs


def entry(week, stage, build, n):
    src = os.path.join(week.out, build)
    header, rows = opt.read_upload(os.path.join(src, 'upload.csv'))
    rd = pd.read_csv(os.path.join(src, 'readable.csv'))
    top = rd.Proj.sort_values(ascending=False, kind='stable').index[:n]
    dest = os.path.join(week.out, ENTRY_DIR)
    os.makedirs(dest, exist_ok=True)
    opt.write_upload(os.path.join(dest, 'upload.csv'), [rows[i] for i in top], header)
    sel = rd.loc[top].reset_index(drop=True)
    sel.insert(0, 'FromLineup', top + 1)
    sel.to_csv(os.path.join(dest, 'readable.csv'), index=False)
    cols = ['QB', 'RB1', 'RB2', 'WR1', 'WR2', 'WR3', 'TE', 'FLEX', 'DEF']
    names = pd.Series([c.split(' (')[0] for c in sel[cols].values.ravel()]).value_counts()
    names.rename_axis('Player').rename('Lineups').to_csv(os.path.join(dest, 'exposure.csv'))
    return sel, names, runs.finish(week, stage, build_label(build))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--week', required=True)
    ap.add_argument('--stage', choices=['friday', 'sunday'])
    ap.add_argument('--uploaded', default='', metavar='HHMM|latest',
                    help='only record which Sunday run you uploaded (default: the first), then stop')
    ap.add_argument('--keep-list', action='store_true', help='rerun on the current fd_players.csv (late news rerun)')
    ap.add_argument('--keep-lines', action='store_true', help='keep data/<week>/lines.csv as it is')
    ap.add_argument('--no-fetch', action='store_true', help='skip the nflverse stats refresh')
    a = ap.parse_args()
    week = config.current_week(a.week)
    if a.uploaded:
        print(f'{week.name}: run {runs.set_uploaded(week, a.uploaded)} recorded as uploaded (graded by paper_results.py)')
        return
    if not a.stage:
        ap.error('--stage friday|sunday is required')
    if not os.path.exists(os.path.join(week.config_dir, 'week.toml')):
        raise SystemExit(f'no config/{week.name}/week.toml: the week has not been set up')
    print(f'=== {week.name} {a.stage.upper()} ({dt.datetime.now():%a %b %d %H:%M}) ===')

    # 1. player list
    new = os.path.join(week.data, f'fd_players_{a.stage}.csv')
    if not a.keep_list:
        if not os.path.exists(new):
            raise SystemExit(f'save FanDuel\'s player list as {new} first')
        if os.path.exists(week.fd_players):
            print('\n--- player list changes vs the previous fd_players.csv ---')
            print(run(['diff_players.py', week.fd_players, new]))
    # guard 1: every name Doug typed in week.toml is on the slate (week 13: "Sam Laporta" cap silently ignored)
    raw = pd.read_csv(week.fd_players if a.keep_list else new, dtype=str, keep_default_na=False)
    errors, name_warn = guards.unknown_names(config._read_toml(os.path.join(week.config_dir, 'week.toml')), raw.Nickname)
    for line in name_warn:
        print('WARNING (record only):', line)
    if errors:
        print(*errors, sep='\n')
        raise SystemExit('week.toml has names that are not on the slate (above): fix the spelling and rerun')
    # nothing is written above this line: a finished Sunday run moves out of the way first
    this_run, kept = runs.begin(week, a.stage, [f for f, _ in SETS] + ['pool'])
    if kept:
        print(f'previous Sunday run moved to {kept}')
    if not a.keep_list:
        shutil.copyfile(new, week.fd_players)
        print(f'fd_players.csv <- {os.path.basename(new)}')
    # 2. stats
    if not a.no_fetch:
        run(['fetch_stats.py', '--week', week.name])
        print('nflverse stats + snaps refreshed')
    cfg = config.load_config(week)
    # 3. statuses + 4. lines -> auto.toml
    out, q, notes = statuses(week, cfg, week.fd_players)
    teams = sorted(pd.read_csv(week.fd_players).Team.unique())
    if a.keep_lines:
        ln = pd.read_csv(week.lines)
        print('lines: kept the existing lines.csv')
    else:
        ln, _ = lines(week, cfg, teams)
        ln.to_csv(week.lines, index=False)
        print(f'lines: {len(ln)} games written to {week.lines}')
    w = weights(ln)
    text = (f'# WRITTEN BY src/weekly.py --stage {a.stage} ({dt.datetime.now():%Y-%m-%d %H:%M}); do not edit: it is\n'
            f'# rewritten every run. Your own calls go in week.toml (they add to / override this file).\n'
            f'[status]\n' + toml_list('out', out, notes) + toml_list('questionable', q, {}) +
            '\n[stacks.weights]\n' + ''.join(f'{t} = {v}\n' for t, v in w.items()))
    with open(os.path.join(week.config_dir, 'auto.toml'), 'w', encoding='utf-8') as f:
        f.write(text)
    runs.save_inputs(week)
    cfg = config.load_config(week)
    print(f'statuses: {len(out)} out (O / D / NA / IR 3+), {len(q)} questionable (held out): {", ".join(q) or "none"}')
    print('stack weights: ' + ', '.join(f'{t} {v}' for t, v in w.items()))
    # 5. model + sets
    print('\n--- model.py ---')
    mlog = os.path.join(week.out, 'model_log.txt')
    os.makedirs(week.out, exist_ok=True)
    txt = run(['model.py', '--week', week.name], mlog)
    warn = [l for l in txt.splitlines() if any(k in l.lower() for k in ('warn', 'no starting qb', 'starter', 'mismatch'))]
    print('\n'.join(warn[:25]) or 'no warnings', f'\n(full log: {mlog})')
    # guards 2-3: starting QBs, stale Sunday tags
    proj = pd.read_csv(week.proj)
    prev = os.path.join(week.root, 'weeks', f'{week.name[:-2]}{week.number - 1:02d}', 'proj.csv')
    if guards.qb_calls(cfg['status']):
        print(guards.qb_calls(cfg['status']))
    alerts = guards.qb_warnings(proj, raw, pd.read_csv(prev) if os.path.exists(prev) else None,
                                cfg['status'].get('starting_qb', {}))
    if a.stage == 'sunday':
        alerts += guards.tag_warnings(week.fd_players if a.keep_list else new, raw, proj, cfg['status']['questionable'])
    for line in alerts:
        print('CHECK:', line)
    jobs = [('', [])] + SETS + ([('pool', ['--pool'])] if any(cfg.get('pool', {}).get(p) for p in
                                                             ('QB', 'RB', 'WR', 'TE', 'DST')) else [])
    print(f'\n--- building {len(jobs)} sets (a few minutes) ---')
    build = cfg['entry']['build']
    built, set_notes = build_sets(week, jobs, build, cfg['entry']['n'])
    # 6. checks
    print('\n--- rule check ---')
    probs = check_sets(week, cfg, built)
    for f, b in probs.items():
        print(f'PROBLEM in {f or "model"}{"" if f == build else " (paper set, not entered)"}:', *b, sep='\n  ')
        if f != build:
            set_notes.append(f'{f or "model"}: rule problems, see PROBLEM above')
    if build in probs:
        raise SystemExit('INVALID: do not upload; fix and rerun')
    # 7. entry
    sel, names, st = entry(week, a.stage, build, cfg['entry']['n'])
    print(f'\n=== ENTRY ({"PREVIEW, do not upload" if a.stage == "friday" else "upload this"}): '
          f'{os.path.join(week.out, ENTRY_DIR, "upload.csv")} ===')
    print(f'{len(sel)} lineups from {build_label(build)}, projection {sel.Proj.min()}-{sel.Proj.max()} (avg {sel.Proj.mean():.1f})')
    print('most used:', ', '.join(f'{n} {c}' for n, c in names.head(12).items()))
    # guard 4: what is about to be uploaded, and the checks again
    full = os.path.join(week.out, build, 'exposure.csv')
    for line in guards.entry_summary(sel, cfg, pd.read_csv(full) if os.path.exists(full) else None, proj):
        print(line)
    if set_notes:
        print('\nsets short / not built / with problems:', *set_notes, sep='\n  ')
    if alerts:
        print(f'\n=== {len(alerts)} CHECK(S) BEFORE UPLOAD ===', *alerts, sep='\n  ')
    else:
        print('\nno starting-QB or tag checks raised')
    if a.stage == 'sunday':
        print(f"\nthis is run {this_run}; recorded as uploaded: run {st['uploaded']}" + (
            '' if st['uploaded'] == this_run else f'. If you upload THIS run (or its edit-entries file), record it: '
            f'python src/weekly.py --week {week.name} --uploaded latest'))


if __name__ == '__main__':
    main()
