"""Doug's interventions tally (Doug, Dec 8): does he help the entry when he steps in? Weeks 13 on, every graded week.

    python src/interventions.py          # also run at the end of src/paper_results.py

Per week, against the as-built entry (weeks/<week>/entry_20/upload.csv = top 20 of the [entry] build, by Proj):
 - caps: week.toml [prefs.player_cap] vs the same build without them. The uncapped build is made once with
   `optimize.py <entry build args> --no-player-caps` from the week's final proj.csv / sims.npy and kept as
   weeks/<week>/paper/<build>_nocaps.csv (also graded in docs/paper_results.md). Both top 20s graded.
 - hand edits: his kept entries (All Entries export, user = [contest] user) vs entry_20. A kept lineup that is not in
   any entry folder but shares 5+ players with an entry_20 lineup he did not keep = an edit of it (pairs by most
   shared players); an entry_20 lineup with no edit and not kept = cancelled (saves the fee, loses what it would
   have won); anything else not in an entry folder = his own lineup (the free entry: docs/my_own_lineups.md).
Every lineup is graded exactly as in paper_results.py (ranked against the whole export, ties split, week's prize
table). After a Sunday rerun, entry, build and caps are the uploaded run's (dfs/runs.py). Gain = with his intervention minus without. Writes docs/interventions.csv and docs/interventions.md."""
import csv
import glob
import os
import re
import subprocess
import sys
import tempfile

import numpy as np
import pandas as pd

import paper_results as P
from dfs import config, runs

HERE = os.path.dirname(os.path.abspath(__file__))
FIRST = '2026-w13'
MIN_SHARED = 5


def rows(path):
    return [r[:9] for r in list(csv.reader(open(path)))[1:] if r]


def top(lineups, proj, n):
    return [lineups[k] for k in np.argsort(-np.asarray(proj, dtype=float), kind='stable')[:n]]


def nocaps(week, cfg):
    """The entry build without Doug's caps -> weeks/<week>/paper/<build>_nocaps.csv (built once). (lineups, proj)."""
    build = cfg['entry']['build']
    path = os.path.join(week.out, 'paper', f'{build}_nocaps.csv')
    if not os.path.exists(path):
        sys.path.insert(0, HERE)
        from weekly import SETS
        args = list(dict(SETS)[build])
        if '--subdir' in args:   # replaced by a scratch folder
            k = args.index('--subdir')
            del args[k:k + 2]
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run([sys.executable, os.path.join(HERE, 'optimize.py'), '--week', week.name] + args +
                               ['--no-player-caps', '--subdir', tmp] +
                               (['--run', week.run] if week.run else []), cwd=HERE, capture_output=True, text=True)
            if r.returncode:
                raise SystemExit(f'{week.name}: uncapped rebuild failed\n{r.stdout[-2000:]}{r.stderr[-2000:]}')
            up, proj = rows(os.path.join(tmp, 'upload.csv')), pd.read_csv(os.path.join(tmp, 'readable.csv')).Proj
        os.makedirs(os.path.dirname(path), exist_ok=True)
        d = pd.DataFrame(up, columns=['QB', 'RB', 'RB2', 'WR', 'WR2', 'WR3', 'TE', 'FLEX', 'DEF'])
        d['Proj'] = proj.values
        d.to_csv(path, index=False)
        print(f'{week.name}: uncapped {build} built -> {os.path.relpath(path, config.ROOT)}')
    d = pd.read_csv(path, dtype=str)
    return d.iloc[:, :9].values.tolist(), d.Proj.astype(float).values


def kept(week, user):
    e = pd.read_csv(P.export(week.name), encoding='utf-8-sig', usecols=['EntryId', 'EntryName', 'Lineup'],
                    low_memory=False).dropna(subset=['EntryId'])
    e = e[e.EntryName.str.split(' (', regex=False).str[0] == user]
    return [re.findall(r'\((\d+-\d+)\)', s) for s in e.Lineup]


def classify(mine, entry, others):
    """mine = kept lineups, entry = entry_20, others = every other entry folder's lineups ->
    (edits [(original, kept)], cancelled [original], own [kept])."""
    ks = [frozenset(x) for x in mine]
    known = {frozenset(x) for x in entry} | {frozenset(x) for x in others}
    loose = [x for x, k in zip(mine, ks) if k not in known]
    gone = [x for x in entry if frozenset(x) not in set(ks)]
    pairs = sorted(((len(set(a) & set(b)), i, j) for i, a in enumerate(gone) for j, b in enumerate(loose)), reverse=True)
    used_i, used_j, edits = set(), set(), []
    for shared, i, j in pairs:
        if shared >= MIN_SHARED and i not in used_i and j not in used_j:
            used_i.add(i)
            used_j.add(j)
            edits.append((gone[i], loose[j]))
    return (edits, [x for i, x in enumerate(gone) if i not in used_i],
            [x for j, x in enumerate(loose) if j not in used_j])


def week_rows(w):
    main_week = config.current_week(w)
    week = config.current_week(w, runs.uploaded_run(main_week))
    cfg = config.load_config(week)
    ep = os.path.join(week.out, 'entry_20', 'upload.csv')
    if not os.path.exists(ep):
        return []
    fld, act = P.field(w)
    pr, _ = P.prizes(w)
    g = lambda lps: P.grade(lps, fld, act, pr) if lps else dict(lineups=0, avg=np.nan, won=0.0, net=0.0, top10=0, top1=0)
    out = []

    def add(item, n, with_, without, note=''):
        out.append(dict(week=w, item=item, lineups=n, avg_with=with_['avg'], avg_without=without['avg'],
                        won_with=with_['won'], won_without=without['won'], net_with=with_['net'],
                        net_without=without['net'], gain=round(with_['net'] - without['net'], 2),
                        top10_with=with_['top10'], top10_without=without['top10'], top1_with=with_['top1'],
                        top1_without=without['top1'], note=note))

    entry = rows(ep)
    caps = cfg['prefs'].get('player_cap', {})
    if caps:
        lps, proj = nocaps(week, cfg)
        n = cfg['entry']['n']
        add('caps (top 20)', n, g(entry), g(top(lps, proj, n)), ', '.join(f'{k} {v}' for k, v in caps.items()))
        build = rows(os.path.join(week.out, cfg['entry']['build'], 'upload.csv'))
        add('caps (full 150, paper)', len(build), g(build), g(lps))
    else:
        out.append(dict(week=w, item='caps (top 20)', lineups=0, gain=0.0, note='no caps'))
    folders = [f for pat in (('entry_*',), ('run_*', 'entry_20'))
               for f in glob.glob(os.path.join(main_week.out, *pat, 'upload.csv'))]
    others = [x for f in folders if os.path.normpath(f) != os.path.normpath(ep) for x in rows(f)]
    edits, cancelled, own = classify(kept(week, cfg['contest']['user']), entry, others)
    if edits:
        add('hand edits', len(edits), g([b for _, b in edits]), g([a for a, _ in edits]))
    if cancelled:
        c = g(cancelled)   # not entered: fee saved, winnings forgone
        out.append(dict(week=w, item='cancelled', lineups=len(cancelled), avg_without=c['avg'], won_without=c['won'],
                        net_with=0.0, net_without=c['net'], gain=round(-c['net'], 2), top10_without=c['top10'],
                        top1_without=c['top1']))
    if not edits and not cancelled:
        out.append(dict(week=w, item='hand edits', lineups=0, gain=0.0, note='none'))
    if own:
        o = g(own)
        out.append(dict(week=w, item='own lineups (not in the tally)', lineups=len(own), avg_with=o['avg'],
                        won_with=o['won'], note='free / hand-built: docs/my_own_lineups.md'))
    return out


def main():
    rows_ = []
    for w in P.weeks():
        if w >= FIRST:
            rows_ += week_rows(w)
    if not rows_:
        return
    d = pd.DataFrame(rows_)
    d.to_csv(os.path.join(config.ROOT, 'docs', 'interventions.csv'), index=False)
    t = d[~d.item.str.startswith('own') & ~d.item.str.contains('full 150')]
    piv = t.pivot_table(index='week', columns='item', values='gain', aggfunc='sum').fillna(0.0)
    piv['total'] = piv.sum(axis=1)
    piv.loc['TOTAL'] = piv.sum()
    show = d.copy()
    md = ['# Doug\'s interventions tally (weeks 13 on)', '',
          'Written by `python src/interventions.py` (run by paper_results.py). Gain = net $ with his intervention minus '
          'without, lineups graded exactly as in docs/paper_results.md. Caps = week.toml [prefs.player_cap] vs the entry '
          'build rebuilt without them (top 20 = what is entered; the full 150 is paper only and not in the total). '
          'Hand edits = his edited lineups vs the entry_20 lineups they replaced; cancelled = entry_20 lineups he '
          'dropped (fee saved minus what they would have won). His own lineups are not counted here.', '',
          '## Gain by week ($)', '', P.md_table(piv.round(2).reset_index()), '',
          '## Detail', '', P.md_table(show.round(2)), '']
    with open(os.path.join(config.ROOT, 'docs', 'interventions.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))
    print('written docs/interventions.csv and docs/interventions.md')


if __name__ == '__main__':
    main()
