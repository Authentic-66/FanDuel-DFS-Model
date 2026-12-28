"""Sunday guards (Doug, Dec 8; bug fixes under the freeze; docs/week13_review.md section 3). Used by src/weekly.py.

1. unknown_names: every name Doug types in week.toml must be on the slate (FanDuel Nickname, exact). "Sam Laporta"
   (FanDuel: LaPorta) was silently ignored as a player_cap in week 13. Calls that change lineups -> error; record-only
   lists ([shadow], [pool]) -> warning.
2. qb_warnings: a team's model starter that is not its highest-salaried QB still on the list (not O / D / IR / NA),
   or not last week's starter (week 13: Mac Jones $6,700 flagged over Purdy $8,300). Teams Doug named in
   [status.starting_qb] skip both (Doug, Dec 28): one line, "starting QB calls: ..." (qb_calls), instead.
3. tag_warnings (Sunday): the FanDuel list downloaded before 10:30 (local time), no NA tags yet (official inactives
   not posted), or 3+ players projected 10+ still Q.
4. entry_summary: what is about to be uploaded (QBs, stacks, capped players, Doug's calls), printed last.
"""
import difflib
import os
import datetime as dt

import pandas as pd

GONE = {'O', 'D', 'IR', 'NA'}
LATE = dt.time(10, 30)


def _suggest(name, slate):
    low = {s.lower(): s for s in slate}
    if name.lower() in low:
        return low[name.lower()]
    m = difflib.get_close_matches(name, list(slate), n=1, cutoff=0.8)
    return m[0] if m else None


def _week_names(wk):
    """(where, name, blocking) for every player name in a week.toml dict."""
    out = []
    st, pf, sk = wk.get('status', {}), wk.get('prefs', {}), wk.get('stacks', {})
    for k in ('out', 'questionable', 'active'):
        out += [(f'[status] {k}', n, True) for n in st.get(k, [])]
    out += [(f'[status.starting_qb] {t}', n, True) for t, n in st.get('starting_qb', {}).items()]
    out += [('[prefs] red', n, True) for n in pf.get('red', [])]
    for k in ('yellow', 'green', 'green_floor', 'player_cap'):
        out += [(f'[prefs.{k}]', n, True) for n in pf.get(k, {})]
    for t, names in pf.get('starter_override', {}).items():
        out += [(f'[prefs.starter_override] {t}', n, True) for n in names]
    out += [('[overrides]', n, True) for n in wk.get('overrides', {})]
    out += [('[stacks] extra_receivers', n, True) for n in sk.get('extra_receivers', [])]
    for t, rule in sk.get('rules', {}).items():
        out += [(f'[stacks.rules.{t}] require', n, True) for n in rule.get('require', [])]
    for k, v in wk.get('shadow', {}).items():
        if isinstance(v, dict):
            out += [(f'[shadow.{k}]', n, False) for n in v if isinstance(n, str) and not n.isupper()]
        elif isinstance(v, list):
            out += [(f'[shadow] {k}', n, False) for n in v if isinstance(n, str)]
    for k, v in wk.get('pool', {}).items():
        if k in ('QB', 'RB', 'WR', 'TE', 'DST') and isinstance(v, list):
            out += [(f'[pool] {k}', n, False) for n in v]
    return out


def unknown_names(wk, slate):
    """week.toml dict + slate Nicknames -> (errors, warnings), each a list of text lines."""
    slate = set(slate)
    errors, warnings = [], []
    for where, name, blocking in _week_names(wk):
        if name in slate:
            continue
        s = _suggest(name, slate)
        line = f'{where}: "{name}" is not on the slate' + (f' (did you mean "{s}"?)' if s else '')
        (errors if blocking else warnings).append(line)
    return errors, warnings


def qb_calls(status):
    """One line with Doug's [status.starting_qb] calls, or None if he named nobody."""
    named = status.get('starting_qb') or {}
    return 'starting QB calls: ' + ', '.join(f'{t} {n}' for t, n in named.items()) if named else None


def qb_warnings(proj, raw, prev_proj=None, named=()):
    """proj.csv (StartingQB), FanDuel list (raw, str), last week's proj.csv or None -> warning lines. named = teams in
    [status.starting_qb]: Doug made the call, so no higher-paid-QB / last-week check (no starter at all is still said)."""
    out = []
    qbs = raw[raw.Position == 'QB'].copy()
    qbs['Salary'] = qbs.Salary.astype(int)
    on = qbs[~qbs['Injury Indicator'].isin(GONE)]
    starters = proj[(proj.Pos == 'QB') & proj.StartingQB.astype(bool)]
    prev = {}
    if prev_proj is not None and 'StartingQB' in prev_proj:
        p = prev_proj[(prev_proj.Pos == 'QB') & prev_proj.StartingQB.astype(bool)]
        prev = dict(zip(p.Team, p.Name))
    for team in sorted(qbs.Team.unique()):
        s = starters[starters.Team == team]
        top = on[on.Team == team].sort_values('Salary', ascending=False)
        if s.empty:
            out.append(f'{team}: no starting QB flagged (0 stacks) - set [status.starting_qb] if someone starts')
            continue
        if team in named:
            continue
        name, sal = s.Name.iloc[0], int(s.Salary.iloc[0])
        if len(top) and int(top.Salary.iloc[0]) > sal:
            t = top.iloc[0]
            tag = t['Injury Indicator'] or 'no tag'
            out.append(f'{team}: starter {name} (${sal:,}) but {t.Nickname} (${int(t.Salary):,}, {tag}) is on the list'
                       f' - if {t.Nickname} starts: [status.starting_qb] {team} = "{t.Nickname}"')
        if team in prev and prev[team] != name:
            out.append(f'{team}: starter {name}, last week {prev[team]} - check')
    return out


def tag_warnings(fd_path, raw, proj, questionable, now=None, min_proj=10.0, max_q=3):
    """Sunday: is the FanDuel list fresh? -> warning lines."""
    out = []
    when = dt.datetime.fromtimestamp(os.path.getmtime(fd_path))
    if when.time() < LATE:
        out.append(f'FanDuel list saved {when:%a %H:%M}: before 10:30, inactives are probably not in it - re-download')
    if not (raw['Injury Indicator'] == 'NA').any():
        out.append('no NA (inactive) tags on the FanDuel list: official inactives not posted yet - re-download later')
    q = proj[proj.Name.isin(questionable) & (proj.Proj >= min_proj)].sort_values('Proj', ascending=False)
    if len(q) >= max_q:
        out.append(f'{len(q)} players projected {min_proj:g}+ still Q (held out): '
                   + ', '.join(f'{r.Name} {r.Proj:.1f}' for r in q.itertuples())
                   + ' - stale tags? clear the active ones with [status] active')
    return out


NO_DATA_CHECK = 7.0   # Doug, Dec 14: list active no-data players whose warning figure is this or more (display only)


def entry_summary(sel, cfg, full_exposure=None, proj=None):
    """Lines describing the entry about to be uploaded. sel = entry readable rows; full_exposure = the 150 build's
    exposure.csv (Player, Lineups) for the capped players; proj = the week's proj.csv (no-data players)."""
    cols = ['QB', 'RB1', 'RB2', 'WR1', 'WR2', 'WR3', 'TE', 'FLEX', 'DEF']
    name = lambda c: c.split(' (')[0]
    names = pd.Series([name(c) for c in sel[cols].values.ravel()]).value_counts()
    qb = pd.Series([name(c) for c in sel.QB]).value_counts()
    lines = [f'QBs: ' + ', '.join(f'{n} {k}' for n, k in qb.items()),
             f'stacks: ' + ', '.join(f'{t} {k}' for t, k in sel.Stack.value_counts().items())]
    caps = cfg['prefs'].get('player_cap', {})
    if caps:
        full = dict(zip(full_exposure.Player, full_exposure.Lineups)) if full_exposure is not None else {}
        lines.append('your caps (cap of 150 -> in the 150 / in the 20): ' + ', '.join(
            f'{n} {c} -> {full.get(n, 0)} / {names.get(n, 0)}' for n, c in caps.items()))
    st = cfg['status']
    if st.get('active'):
        lines.append('cleared ([status] active): ' + ', '.join(st['active']))
    if qb_calls(st):
        lines.append(qb_calls(st))
    if proj is not None and 'NoDataProj' in proj:
        nd = proj[proj.NoData.fillna(False).astype(bool)]
        named = nd[(nd.Pos == 'QB') & nd.Name.isin(set(st.get('starting_qb', {}).values())) & (nd.Proj > 0)]
        if len(named):
            lines.append('named starting QB with no 2026 games, projected from his FanDuel average (not 0): '
                         + ', '.join(f'{r.Name} ({r.Team}) {r.Proj:.1f}' for r in named.itertuples()))
        chk = nd[(nd.Proj == 0) & (nd.NoDataProj >= NO_DATA_CHECK) & (nd.Inj.fillna('') != 'Q')]
        if len(chk):
            lines.append('projected 0, check before upload (no 2026 games): ' + ', '.join(
                f'{r.Name} ({r.Team} {r.Pos}, {r.NoDataProj:.1f})'
                for r in chk.sort_values('NoDataProj', ascending=False).itertuples()))
    heavy = names[names > len(sel) / 2]
    if len(heavy):
        lines.append(f'in more than half of the {len(sel)}: ' + ', '.join(f'{n} {k}' for n, k in heavy.items()))
    return lines
