"""Running paper table (Doug, Nov 16): every set built each week, graded as if entered on its own, full set and its
20 highest-projected lineups, weeks 5 onward. Money is exact (each lineup ranked against every entry in the All
Entries export, ties split) with data/<week>/prizes_pooch-punt.csv (weeks without one use the latest earlier table:
weeks 5-8 use week 9's, as in docs/week9_review.md s7).

    python src/paper_results.py                 # every week with an export in data/<week>/raw/
    python src/paper_results.py --rebuild 2026-w11   # re-read that week's export (after replacing it)

Sets: weeks/<week>/<folder>/upload.csv + readable.csv (Proj ranks the top 20; median builds rank by median), plus
weeks/<week>/paper/<set>.csv (sets rebuilt on paper later: 9 Ids + Proj). The entered set is graded as it was
entered (149 to week 10, entry_20 from week 11). After a Sunday rerun, entry and sets are read from the UPLOADED run
(entry_20/stage.txt, dfs/runs.py; run_<HHMM>/ if it was archived), and your entries in the export are checked against it.
Writes docs/paper_results.csv (one row per week x set x full/top20) and docs/paper_results.md (summary tables).
Also loads each new week for the ownership model (Doug, Nov 30): a week with an export but no results_players.csv is
converted (src/convert_results.py; user = [contest] user in defaults.toml) and its field_size filled in week.toml.
The next model run trains projected ownership on it. --rebuild <week> loads that week again.
The export is read once per week and cached in data/<week>/raw/ (field_points.npy, player_points.csv).
Then src/interventions.py: Doug's caps and hand edits vs without them, weeks 13 on (docs/interventions.md)."""
import argparse
import csv
import glob
import os
import re

import numpy as np
import pandas as pd

from convert_results import convert
from dfs import config, runs

ROOT = config.ROOT
SETS = [('model', ''), ('model_cap45', 'model_cap45'), ('flex_shadow', 'flex_shadow'), ('nodraw', 'nodraw'),
        ('median70_injcap', 'median70'), ('median70_plain', 'median70_plain'), ('median70_v1', 'median70_v1'),
        ('median70_v2', 'median70_v2'), ('median70_v3', 'median70_v3'),
        ('median70_v2_low2', 'median70_v2_low2'), ('pool', 'pool')]
TOP = 20
FEE = 0.05
TOP_INJ_CAP = 6   # injcap_top20cap (Doug, Dec 14; paper only): each injury-promoted player in at most 6 of the top 20


def top20_injcap(w, lps, proj):
    """injcap_top20cap: median70_injcap's lineups taken by Proj (highest first), skipping a lineup that would put any
    injury-promoted player (project.injury_lifted on the week's proj.csv, the test --injury-cap uses) in more than
    TOP_INJ_CAP of the 20. Returns (lineups, lifted names in them) or None if the week has no proj.csv."""
    from dfs import project
    path = os.path.join(base(w), 'proj.csv')
    if not os.path.exists(path):
        return None
    pj = pd.read_csv(path)
    lifted = set(pj.Id[project.injury_lifted(pj).values])
    count, out = {}, []
    for k in np.argsort(-np.asarray(proj, dtype=float), kind='stable'):
        hit = [i for i in lps[k] if i in lifted]
        if any(count.get(i, 0) >= TOP_INJ_CAP for i in hit):
            continue
        for i in hit:
            count[i] = count.get(i, 0) + 1
        out.append(lps[k])
        if len(out) == TOP:
            break
    names = dict(zip(pj.Id, pj.Name))
    return out, {names[i]: c for i, c in sorted(count.items(), key=lambda x: -x[1])}


def base(w):
    """weeks/<w>/, or the uploaded run's folder in it (dfs/runs.py)."""
    return config.Week(w, ROOT, run=runs.uploaded_run(config.Week(w, ROOT))).out


def check_uploaded(w):
    """Warning line if the export's entries fit another run of the week better than the one recorded, else None."""
    week = config.Week(w, ROOT)
    if not runs.archived(week) or not os.path.exists(week.results_entries):
        return None
    kept = [re.findall(r'\((\d+-\d+)\)', s) for s in pd.read_csv(week.results_entries).Lineup.dropna()]
    fit, rec = runs.best_match(week, kept), runs.uploaded_run(week)
    top = max(fit, key=fit.get)
    if fit[top] <= fit.get(rec, 0):
        return None
    label = lambda f: f[4:] if f else runs.read_stage(week).get('run', 'latest')
    return (f'WARNING {w}: run {label(rec)} is recorded as uploaded ({fit.get(rec, 0)} of its lineups are in the export) but '
            f'run {label(top)} fits better ({fit[top]}): python src/weekly.py --week {w} --uploaded {label(top)}, then '
            'run this again')


def md_table(df):
    """Markdown table without the tabulate package."""
    fmt = lambda v: f'{v:.2f}' if isinstance(v, float) else ('' if v is None else str(v))
    cols = list(df.columns)
    out = ['| ' + ' | '.join(map(str, cols)) + ' |', '|' + '---|' * len(cols)]
    for r in df.itertuples(index=False):
        out.append('| ' + ' | '.join('' if (isinstance(v, float) and np.isnan(v)) else fmt(v) for v in r) + ' |')
    return '\n'.join(out)


def weeks():
    out = []
    for d in sorted(glob.glob(os.path.join(ROOT, 'data', '2026-w*'))):
        w = os.path.basename(d)
        if int(w[-2:]) >= 5 and export(w):
            out.append(w)
    return out


def export(w):
    files = [f for f in glob.glob(os.path.join(ROOT, 'data', w, 'raw', '*.csv'))
             if 'hail_mary' not in os.path.basename(f).lower() and os.path.basename(f) != 'player_points.csv']
    return max(files, key=os.path.getsize) if files else None


def field(w, rebuild=False):
    raw = os.path.join(ROOT, 'data', w, 'raw')
    fp, pp = os.path.join(raw, 'field_points.npy'), os.path.join(raw, 'player_points.csv')
    if rebuild or not (os.path.exists(fp) and os.path.exists(pp)):
        e = pd.read_csv(export(w), encoding='utf-8-sig', usecols=['EntryId', 'Points', 'Player', 'FPTS'], low_memory=False)
        pts = np.sort(e.dropna(subset=['EntryId']).Points.fillna(0).values)[::-1]
        np.save(fp, pts)
        pl = e.dropna(subset=['Player'])
        pd.DataFrame({'Id': pl.Player.str.extract(r'\((\d+-\d+)\)$')[0], 'FPTS': pl.FPTS.astype(float)}).to_csv(pp, index=False)
    pl = pd.read_csv(pp)
    return np.load(fp), dict(zip(pl.Id, pl.FPTS))


def check_slate(w, player_col, fd_path):
    """Stop if the export's players are not this week's FanDuel list (export saved in the wrong week's folder)."""
    ids = pd.Series(player_col).dropna().str.extract(r'\((\d+-\d+)\)$')[0]
    share = ids.isin(set(pd.read_csv(fd_path, dtype=str).Id)).mean() if len(ids) else 0.0
    if share < 0.5:
        raise SystemExit(f'{w}: only {share:.0%} of the export\'s players are on data/{w}/fd_players.csv. Is the export in '
                         'the right week\'s raw/ folder? Nothing was loaded.')


def set_field_size(path, n):
    """Fill `field_size = 0` in week.toml (a number already there is left alone). Returns True if it was filled."""
    with open(path, encoding='utf-8', newline='') as f:
        s = f.read()
    out, k = re.subn(r'(?m)^field_size = 0\b[^\r\n]*', f'field_size = {n}             # All Entries export', s)
    if k:
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(out)
    return bool(k)


def load_results(w, reload=False):
    """Load a week's export for the ownership model if it is not loaded yet (or reload)."""
    week = config.current_week(w)
    if os.path.exists(week.results_players) and not reload:
        return False
    path = export(w)
    check_slate(w, pd.read_csv(path, encoding='utf-8-sig', usecols=['Player'], low_memory=False).Player, week.fd_players)
    ent, players, mine, _ = convert(week, path, config.load_config(week)['contest']['user'])
    train = os.path.join(week.out, 'ownership_train.csv')
    if os.path.exists(train):   # built from the earlier results; the next model run rebuilds it
        os.remove(train)
    set_field_size(os.path.join(week.config_dir, 'week.toml'), len(ent))
    print(f'{w}: results loaded for projected ownership ({len(ent):,} entries, {len(players)} players, '
          f'{len(mine)} of yours)')
    return True


def prizes(w):
    tables = sorted(glob.glob(os.path.join(ROOT, 'data', '2026-w*', 'prizes_pooch-punt.csv')))
    own = os.path.join(ROOT, 'data', w, 'prizes_pooch-punt.csv')
    earlier = [t for t in tables if os.path.basename(os.path.dirname(t)) <= w]
    path = own if os.path.exists(own) else (max(earlier) if earlier else min(tables))   # weeks 5-8: week 9's
    t = pd.read_csv(path).sort_values('rank_from')
    out = np.zeros(int(t.rank_to.max()))
    for r in t.itertuples():
        out[int(r.rank_from) - 1:int(r.rank_to)] = r.prize
    return out, os.path.basename(os.path.dirname(path))


def grade(lineups, fld, act, pr):
    pts = np.array([sum(act.get(i, 0.0) for i in lp) for lp in lineups])
    neg, n = -fld, len(fld)
    won, rk = 0.0, []
    for s in pts:
        above = int(np.searchsorted(neg, -s - 1e-6, side='left'))
        tied = int(np.searchsorted(neg, -s + 1e-6, side='right')) - above + 1
        places = np.arange(above, above + tied)
        paid = places[places < len(pr)]
        won += float(pr[paid].sum() / tied) if len(paid) else 0.0
        rk.append(above + 1)
    rk = np.array(rk)
    return dict(lineups=len(pts), avg=round(pts.mean(), 1), cashed=int((rk <= len(pr)).sum()),
                cash_rate=round((rk <= len(pr)).mean() * 100, 1), won=round(won, 2),
                net=round(won - FEE * len(pts), 2), top10=int((rk <= 0.1 * n).sum()), top1=int((rk <= 0.01 * n).sum()),
                best=round(pts.max(), 1), best_rank=int(rk.min()))


def read_set(w, folder):
    d = os.path.join(base(w), folder)
    up, rd = os.path.join(d, 'upload.csv'), os.path.join(d, 'readable.csv')
    if not (os.path.exists(up) and os.path.exists(rd)):
        return None
    rows = [r[:9] for r in list(csv.reader(open(up)))[1:] if r]
    return rows, pd.read_csv(rd).Proj.values


def sets_for(w):
    out = {}
    for name, folder in SETS:
        if w == '2026-w09' and name == 'median70_injcap':
            continue   # week 9's median70/ had no injury cap: it is the plain build
        if w == '2026-w09' and name == 'median70_plain':
            folder = 'median70'
        x = read_set(w, folder)
        if x:
            out[name] = x
    for p in sorted(glob.glob(os.path.join(base(w), 'paper', '*.csv'))):
        name = os.path.splitext(os.path.basename(p))[0]
        if name not in out:
            d = pd.read_csv(p, dtype=str)
            out[name] = (d.iloc[:, :9].values.tolist(), d.Proj.astype(float).values)
    return out


def entered(w):
    for f in ['entry_20/upload.csv', 'entered_upload_149.csv']:
        p = os.path.join(base(w), f)
        if os.path.exists(p):
            return [r[:9] for r in list(csv.reader(open(p)))[1:] if r], f
    return None, None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--rebuild', default='', help='re-read this week\'s export')
    a = ap.parse_args()
    rows = []
    for w in weeks():
        load_results(w, reload=(w == a.rebuild))
        fld, act = field(w, rebuild=(w == a.rebuild))
        pr, table = prizes(w)
        if check_uploaded(w):
            print(check_uploaded(w))
        ent, ent_file = entered(w)
        if ent:
            rows.append(dict(week=w, set='ENTERED', scope=ent_file, **grade(ent, fld, act, pr)))
        for name, (lps, proj) in sets_for(w).items():
            order = np.argsort(-np.asarray(proj, dtype=float), kind='stable')[:TOP]
            rows.append(dict(week=w, set=name, scope='full', **grade(lps, fld, act, pr)))
            rows.append(dict(week=w, set=name, scope='top20', **grade([lps[k] for k in order], fld, act, pr)))
            if name == 'median70_injcap':   # paper-only variant (Doug, Dec 14): the injury cap also on the top 20
                x = top20_injcap(w, lps, proj)
                if x:
                    rows.append(dict(week=w, set='injcap_top20cap', scope='top20', **grade(x[0], fld, act, pr)))
                    print(f'{w}: injcap_top20cap lifted players in the 20: ' + ', '.join(f'{n} {c}' for n, c in x[1].items()))
        print(f'{w}: field {len(fld):,}, prize table {table}, {len(sets_for(w))} sets'
              + (f', entered = {ent_file}' if ent else '')
              + (f' (uploaded run: {os.path.basename(base(w))})' if base(w) != config.Week(w, ROOT).out else ''))
    d = pd.DataFrame(rows)
    d.to_csv(os.path.join(ROOT, 'docs', 'paper_results.csv'), index=False)
    md = ['# Paper results (running table, weeks 5 onward)', '',
          'Written by `python src/paper_results.py`; one row per week x set in `docs/paper_results.csv`. Every set '
          'graded as if entered on its own (exact money). top20 = each build\'s 20 highest-projected lineups ($1.00 a '
          'week). Entered: flex shadow top 20 in weeks 11-12; median70_v2_low2 top 20 weeks 13-14 (Doug, Nov 30); median70_injcap top 20 from week 15 (Doug, Dec 14). '
          'injcap_top20cap (paper only, top 20 only) = median70_injcap\'s top 20 with each injury-promoted player in at '
          'most 6 of the 20.', '']
    for scope, title in [('top20', 'Top 20 per build: net $ by week'), ('full', 'Full 150 per build: net $ by week')]:
        x = d[d.scope == scope]
        piv = x.pivot(index='set', columns='week', values='net')
        piv.columns = [c[-2:] for c in piv.columns]
        tot = x.groupby('set').agg(weeks=('net', 'size'), net=('net', 'sum'), cashed=('cashed', 'sum'),
                                   lineups=('lineups', 'sum'), avg=('avg', 'mean'), top10=('top10', 'sum'),
                                   top1=('top1', 'sum'), profit_weeks=('net', lambda s: int((s > 0).sum())))
        tot['cash_%'] = (tot.cashed / tot.lineups * 100).round(1)
        t = piv.join(tot[['weeks', 'net', 'cash_%', 'avg', 'top10', 'top1', 'profit_weeks']].round(2)) \
            .sort_values('net', ascending=False)
        md += [f'## {title}', '', md_table(t.reset_index()), '']
    e = d[d.set == 'ENTERED'][['week', 'scope', 'lineups', 'avg', 'cash_rate', 'won', 'net', 'top10', 'top1', 'best']]
    md += ['## Entered (as entered)', '', md_table(e), '',
           f'Entered total: won ${e.won.sum():.2f}, net ${e.net.sum():.2f} (weeks 5 on; the running total since week 4 '
           'is in CLAUDE.md).', '']
    with open(os.path.join(ROOT, 'docs', 'paper_results.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(md))
    print('written docs/paper_results.csv and docs/paper_results.md')
    import interventions   # Doug's caps / hand edits vs without them (Dec 8): docs/interventions.md
    interventions.main()


if __name__ == '__main__':
    main()
