"""Week 15 TNF single-game (SF@LAC, Thu Dec 17): one-off projections for Doug's hand-built single-game entry.

Runs the normal projection model (defaults.toml + config/2026-w15/week.toml, NOT changed) on this game only, in
process: player list data/2026-w15/fd_players_tnf.csv, statuses from the list's own tags (weekly.py rule: O / D / NA
out, IR with 3+ targets + carries a game out, Q questionable), nflverse line for the game. Kickers are not modelled:
their projection is FanDuel FPPG (no median / ceiling). Writes weeks/2026-w15/tnf/ (proj.csv, proj_full.csv,
lines.csv, lineup.csv). Nothing under config/, entry_20/ or the Sunday files is touched.

    python weeks/2026-w15/tnf/tnf_proj.py
"""
import io
import os
import sys
import urllib.request

import pandas as pd
import pulp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
sys.path.insert(0, os.path.join(ROOT, 'src'))
from dfs import config, data, project   # noqa: E402

SRC = os.path.join(ROOT, 'data', '2026-w15', 'fd_players_tnf.csv')
GAME_ID = '2026_15_SF_LAC'
SLOTS_FLEX, CAP = 5, 60000      # contest rules (Doug, Dec 17): MVP + 5 AnyFLEX, $60,000; MVP 1.5x points and salary
MVP_PTS = 1.5


class TnfWeek(config.Week):
    """Week 2026-w15 (stats, season, week number) with this game's player list, line and output folder."""
    @property
    def fd_players(self): return os.path.join(HERE, 'fd_players_noK.csv')
    @property
    def lines(self): return os.path.join(HERE, 'lines.csv')
    @property
    def out(self): return HERE


def game_line():
    g = pd.read_csv(io.BytesIO(urllib.request.urlopen('https://github.com/nflverse/nfldata/raw/master/data/games.csv').read()),
                    low_memory=False)
    r = g[g.game_id == GAME_ID].iloc[0]
    fav = r.home_team if r.spread_line >= 0 else r.away_team     # nflverse spread_line > 0 = home favoured
    return pd.DataFrame([dict(away='SF', home='LAC', fav=fav, spread=abs(float(r.spread_line)), total=float(r.total_line),
                              note=f'nflverse games.csv {GAME_ID}, downloaded {pd.Timestamp.now():%Y-%m-%d %H:%M}')])


def tag_statuses(week, cfg, raw):
    st = data.load_stats(week.stats(), cfg, before_week=week.number)
    st['vol'] = st.targets.fillna(0) + st.carries.fillna(0)
    vol = raw.Nickname.map(data.norm_name).map(st.groupby('k').vol.mean()).fillna(0)
    tag = raw['Injury Indicator']
    out = raw.Nickname[tag.isin(['O', 'D', 'NA']) | ((tag == 'IR') & (vol >= 3.0))].tolist()
    q = raw.Nickname[tag == 'Q'].tolist()
    return out, q


def build_lineup(p, mvp=None):
    """MVP (1.5x points, 1.5x salary) + 5 FLEX under the cap; both teams; QB + 1 of his WR / TE; no Q / out / 0."""
    pool = p[(p.Proj > 0) & (p.Inj == '')].reset_index(drop=True)
    prob = pulp.LpProblem('tnf', pulp.LpMaximize)
    m = [pulp.LpVariable(f'm{i}', cat='Binary') for i in pool.index]
    f = [pulp.LpVariable(f'f{i}', cat='Binary') for i in pool.index]
    prob += pulp.lpSum(MVP_PTS * pool.Proj[i] * m[i] + pool.Proj[i] * f[i] for i in pool.index)
    prob += pulp.lpSum(m) == 1
    if mvp:                                                                     # force this MVP (comparison lineups)
        prob += pulp.lpSum(m[i] for i in pool.index if pool.Name[i] == mvp) == 1
    prob += pulp.lpSum(f) == SLOTS_FLEX
    for i in pool.index:
        prob += m[i] + f[i] <= 1
    prob += pulp.lpSum(pool.MVP_Salary[i] * m[i] + pool.Salary[i] * f[i] for i in pool.index) <= CAP
    for team in pool.Team.unique():
        prob += pulp.lpSum(m[i] + f[i] for i in pool.index if pool.Team[i] == team) >= 1
    qbs = [i for i in pool.index if pool.Pos[i] == 'QB']
    prob += pulp.lpSum(m[i] + f[i] for i in qbs) >= 1                           # one QB ...
    for q in qbs:                                                               # ... with a pass catcher of his team
        catchers = [i for i in pool.index if pool.Team[i] == pool.Team[q] and pool.Pos[i] in ('WR', 'TE')]
        prob += pulp.lpSum(m[i] + f[i] for i in catchers) >= m[q] + f[q]
    prob.solve(pulp.PULP_CBC_CMD(msg=0))
    if pulp.LpStatus[prob.status] != 'Optimal':
        raise SystemExit(f'lineup: {pulp.LpStatus[prob.status]}')
    rows = []
    for i in pool.index:
        if m[i].value() > 0.5 or f[i].value() > 0.5:
            mvp = m[i].value() > 0.5
            rows.append(dict(Slot='MVP' if mvp else 'FLEX', Name=pool.Name[i], Pos=pool.Pos[i], Team=pool.Team[i],
                             Salary=pool.MVP_Salary[i] if mvp else pool.Salary[i],
                             Points=round(pool.Proj[i] * (MVP_PTS if mvp else 1), 1), Id=pool.Id[i]))
    return pd.DataFrame(rows).sort_values('Slot', ascending=False, kind='stable')


def main():
    week = TnfWeek('2026-w15')
    raw = pd.read_csv(SRC)
    raw[raw.Position != 'K'].to_csv(week.fd_players, index=False)
    game_line().to_csv(week.lines, index=False)
    cfg = config.load_config(week)
    out, q = tag_statuses(week, cfg, pd.read_csv(SRC, dtype=str, keep_default_na=False))
    cfg['status']['out'], cfg['status']['questionable'] = out, q
    print('out:', out, '\nquestionable:', q)
    proj, sims = project.build(week, cfg)
    project.save(week, proj, sims)
    proj.to_csv(os.path.join(HERE, 'proj_full.csv'), index=False)
    os.remove(os.path.join(HERE, 'proj.csv'))
    keep = proj[['Name', 'Pos', 'Team', 'Salary', 'Proj', 'Median', 'Ceiling_p90', 'Inj', 'NoData', 'StartingQB',
                 'RoleGuard'] + (['NoDataProj'] if 'NoDataProj' in proj else [])].copy()
    kick = raw[raw.Position == 'K']
    keep = pd.concat([keep, pd.DataFrame(dict(Name=kick.Nickname, Pos='K', Team=kick.Team, Salary=kick.Salary,
                                              Proj=kick.FPPG.round(1), Inj='', NoData=False,
                                              RoleGuard='kicker: FanDuel FPPG, not modelled'))], ignore_index=True)
    keep = keep.merge(raw[['Nickname', 'Id', 'MVP 1.5x Salary']].rename(columns={'Nickname': 'Name',
                                                                                 'MVP 1.5x Salary': 'MVP_Salary'}),
                      on='Name', how='left')
    keep = keep.sort_values('Proj', ascending=False, kind='stable')
    keep.rename(columns={'Pos': 'Position', 'Proj': 'Projection', 'Ceiling_p90': 'Ceiling'}).drop(columns='Id').to_csv(
        os.path.join(HERE, 'proj.csv'), index=False)
    lu = build_lineup(keep.rename(columns={'Pos': 'Pos'}))
    lu.to_csv(os.path.join(HERE, 'lineup.csv'), index=False)
    alts = [build_lineup(keep, mvp).assign(Alt_MVP=mvp) for mvp in ('Christian McCaffrey', 'George Kittle')]
    pd.concat(alts).to_csv(os.path.join(HERE, 'lineup_alt.csv'), index=False)
    for a in alts:
        print(a.to_string(index=False), f'\nsalary {a.Salary.sum()}, projected {a.Points.sum():.1f}')
    print(keep.head(25).to_string(index=False))
    print(lu.to_string(index=False), f'\nsalary {lu.Salary.sum()}, projected {lu.Points.sum():.1f}')


if __name__ == '__main__':
    main()
