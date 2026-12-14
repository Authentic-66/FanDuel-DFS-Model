"""Build the week's projections and correlated sims: slate + lines + stats -> proj DataFrame, sims array (rows aligned)."""
import os

import numpy as np
import pandas as pd

from . import data, opponent, sim, snaps, usage


def load_usage(week, cfg):
    """Current-season aggregate (stats before this week only, so archived weeks can be re-run without leakage),
    blended toward the prior season per [model.prior_blend], plus the current stats frame."""
    st = data.load_stats(week.stats(), cfg, before_week=week.number)
    agg = usage.aggregate(st)
    pb = cfg['model']['prior_blend']
    if pb['usage_games'] or pb['efficiency_games']:
        prior = usage.aggregate(data.load_stats(week.stats(week.season - 1), cfg))
        agg = usage.blend_prior(agg, prior, pb)
    return agg, st


def build(week, cfg, agg=None, st=None):
    """Returns (proj, sims). Pass agg/st to reuse loaded stats (backtest sweeps)."""
    m, sc = cfg['model'], cfg['scoring']
    n = m['n_sims']
    rng = np.random.default_rng(m['seed'])
    fd_all = data.load_slate(week.fd_players, cfg['status'])
    fd = data.active(fd_all)
    lines = data.load_lines(week.lines)
    if agg is None:
        agg, st = load_usage(week, cfg)
    inj = m['injury']
    absent_mode = inj.get('absent_mode', 'skip')
    if inj.get('routing', 'pro_rata') not in ('pro_rata', 'position'):
        raise ValueError(f'[model.injury] routing must be "pro_rata" or "position", not {inj["routing"]!r}')
    routing = inj.get('position_share') if inj.get('routing') == 'position' else None
    within = inj.get('within_position', 'pro_rata')
    if within not in ('pro_rata', 'depth_rank'):
        raise ValueError(f'[model.injury] within_position must be "pro_rata" or "depth_rank", not {within!r}')
    if routing:     # keep the *_rank shares only where the depth split is on; elsewhere pro rata inside the position
        ranked = inj.get('depth_rank_positions', list(routing)) if within == 'depth_rank' else []
        routing = {pos: {k: v for k, v in rule.items() if pos in ranked or not k.endswith('_rank')}
                   for pos, rule in routing.items()}
    xt, xc = usage.redistribute_out(agg, data.newly_out(fd_all, cfg['status']), fd, inj['redistribute_share'],
                                    st if absent_mode == 'present_share' or inj.get('skip_already_absent', True) else None,
                                    absent_mode, routing, inj.get('bump_scale'))
    moved = data.trades(fd_all, cfg['status'])
    tx, tc = usage.trade_volume(agg, moved, fd, inj['redistribute_share'], routing, st, inj.get('trade_old_team', 'full'),
                                inj.get('trade_take_from', 'all'))
    for extra, gained in zip((xt, xc), (tx, tc)):
        for k, v in gained.items():
            extra[k] = extra.get(k, 0) + v
    for name, fd_team, stat_team in usage.team_mismatches(agg, fd, moved):
        print(f'WARNING: FanDuel lists {name} on {fd_team}, his stats are with {stat_team}: if he was traded, add a '
              f'[[status.trade]] entry (as-is he keeps his {stat_team} volume and no teammate is adjusted)')
    q_sits, q_gain = questionable_routes(fd, agg, st, inj, routing, m['seed'], n)
    tf = sim.team_factors(rng, lines, m['correlation'], n)
    league_dst = fd[fd.Position == 'D'].FPPG.mean()

    role = role_volume(st)                       # [model.role_guard]: 2026 targets + carries per game, before routing
    rows, sims, unrouted, q_bump, untraded = [], [], {}, {}, {}
    for r in fd.itertuples():
        t, k, pos = r.Team, r.Key, r.Position
        fallback = False
        opp, implied = lines.opp[t], lines.implied[t]
        scale, f = implied / m['league_team_total'], tf[t]
        if pos == 'D':
            pts = sim.sim_dst(rng, r.FPPG, league_dst, lines.implied[opp], tf[opp], m, sc['dst'], n)
        elif k in agg.index:
            before = rng.bit_generator.state
            pts = sim.sim_skill(rng, agg.loc[k], pos, scale, f, xt.get(k, 0), xc.get(k, 0), m, sc, n)
            base = pts
            for q, (gt, gc) in q_gain.items():  # [model.injury] questionable_routing: the draws where Q player q sits
                if k in gt or k in gc:          # get his volume (same noise, on a copy of the generator)
                    twin = np.random.default_rng()
                    twin.bit_generator.state = before
                    more = sim.sim_skill(twin, agg.loc[k], pos, scale, f, xt.get(k, 0) + gt.get(k, 0),
                                         xc.get(k, 0) + gc.get(k, 0), m, sc, n)
                    pts = pts + q_sits[q] * (more - base)
                    q_bump[len(sims)] = q_bump.get(len(sims), 0) + (q_sits[q] * (more - base)).mean()
            if xt.get(k, 0) or xc.get(k, 0):    # report only (RoutingBump): the same player without the redistributed
                twin = np.random.default_rng()  # volume, on a copy of the generator so the main draws are untouched
                twin.bit_generator.state = before
                unrouted[len(sims)] = (pts.mean(), sim.sim_skill(twin, agg.loc[k], pos, scale, f, 0, 0, m, sc, n).mean())
                if tx.get(k, 0) or tc.get(k, 0):    # report only (TradeBump): the same player without the trade volume
                    twin = np.random.default_rng()
                    twin.bit_generator.state = before
                    untraded[len(sims)] = (pts.mean(), sim.sim_skill(twin, agg.loc[k], pos, scale, f, xt.get(k, 0) - tx.get(k, 0),
                                                                     xc.get(k, 0) - tc.get(k, 0), m, sc, n).mean())
        else:
            pts = sim.sim_fallback(rng, r.FPPG, scale, f, m, n)
            fallback = True
        if r.Inj == 'Q':
            plays = rng.random(n) > m['injury']['questionable_inactive_prob']
            if k in q_sits:                     # routed Q player: sits in exactly the draws his teammates gain
                plays = ~q_sits[k]
            pts = pts * plays
        sims.append(pts)
        rows.append(dict(Id=r.Id, Name=r.Nickname, Pos=pos, Team=t, Opp=opp, Salary=r.Salary, Inj=r.Inj,
                         ImpliedTeamTotal=round(implied, 1), GameTotal=round(implied + lines.implied[opp], 1),
                         FD_FPPG=round(r.FPPG, 1), GainedVol=round(xt.get(k, 0) + xc.get(k, 0), 2), Key=k,
                         RoleVol=round(role.get(k, 0.0), 2) if pos != 'D' else np.nan, NoData=fallback and pos != 'D',
                         **summarize(pts, r.Salary)))
    proj = pd.DataFrame(rows)
    proj['StartingQB'] = (proj.Pos == 'QB') & proj.Key.isin(usage.starting_qbs(st))
    for team, name in cfg['status'].get('starting_qb', {}).items():   # Doug's call beats last game's attempts
        qbs = (proj.Pos == 'QB') & (proj.Team == team)
        if not (qbs & (proj.Name == name)).any():
            raise ValueError(f'[status.starting_qb] {team}: {name!r} is not an active {team} QB on the slate')
        proj.loc[qbs, 'StartingQB'] = proj.Name[qbs] == name
    proj['RoutingBump'] = routing_bump(proj, unrouted, m)
    if untraded:    # report only: the part of RoutingBump that comes from [[status.trade]] (permanent, not injury)
        proj['TradeBump'] = routing_bump(proj, untraded, m)
        proj['TradeVol'] = np.round([tx.get(k, 0) + tc.get(k, 0) for k in proj.Key], 2)   # part of GainedVol
    if q_gain:      # report only: raw points each player gains from questionable teammates sitting (before calibration)
        proj['QBump'] = np.round([q_bump.get(i, 0.0) for i in range(len(proj))], 1)
    sims = np.array(sims)
    rg = m.get('role_guard', {})
    feats = snap_features(week, cfg, st, rg)
    if feats is not None:       # recent-role columns (reporting; used only by switches that are on)
        for c in snaps.FEATURES:
            proj[c] = proj.Key.map(feats[c]).where(proj.Team.values == proj.Key.map(feats.team).values)
        proj['GuardRescue'] = guard_rescue(proj, rg)[0]
        proj['RoleDrop'] = role_drop(proj, rg, sims)
    proj['RoleGuard'] = role_guard(proj, sims, rg, cfg.get('overrides', {}),
                                   named_qbs=set(cfg['status'].get('starting_qb', {}).values()))
    sims = adjust(proj, sims, lines, m)
    opp = m.get('opponent', {})
    if opp.get('enabled'):      # last: a multiplier on the finished draws, so the calibration and spread fits still hold
        prior = data.load_stats(week.stats(week.season - 1), cfg)
        tilts = opponent.tilt(opponent.allowed(st, sc), opponent.allowed(prior, sc), opp)
        f = opponent.factors(proj.Pos.values, proj.Opp.values, tilts, opp)
        proj['OppAdj'] = np.round(sims.mean(axis=1) * (f - 1), 2)      # points added or removed by the matchup
        sims = sims * f[:, None]
    stats = pd.DataFrame([summarize(pts, sal) for pts, sal in zip(sims, proj.Salary)])
    proj[stats.columns] = stats
    order = proj.Proj.sort_values(ascending=False, kind='stable').index
    return proj.loc[order].drop(columns='Key').reset_index(drop=True), sims[order]


def questionable_routes(fd, agg, st, inj, routing, seed, n):
    """[model.injury] questionable_routing: each active RB / WR / TE marked Q sits in a fixed questionable_inactive_prob
    share of the draws, and in exactly those draws his teammates get his volume, routed as if he were ruled out
    (position routing, depth split, absent_mode and bump_scale as configured; redistribute_share where no rule applies). The sit
    draws come from their own generator, so no other player's draws move. Returns ({key: sit mask}, {key: (extra
    targets, extra carries)}); both empty when off."""
    if not inj.get('questionable_routing'):
        return {}, {}
    p = inj['questionable_inactive_prob']
    q = fd[(fd.Inj == 'Q') & fd.Position.isin(['RB', 'WR', 'TE']) & fd.Key.isin(agg.index)]
    qrng = np.random.default_rng([seed, 2])
    sits, gain = {}, {}
    mode = inj.get('absent_mode', 'skip')
    for r in q.sort_values('Key').itertuples():
        sits[r.Key] = qrng.random(n) < p
        gain[r.Key] = usage.redistribute_out(agg, q[q.Key == r.Key], fd, inj['redistribute_share'],
                                             st if mode == 'present_share' or inj.get('skip_already_absent', True) else None,
                                             mode, routing, inj.get('bump_scale'))
    return sits, gain


def role_volume(st):
    """Targets + carries per game in the current-season rows of st (games with a stat row), per name key, before any
    prior-season blend or injury / trade routing. Name collisions resolved as in usage.aggregate."""
    agg = usage.aggregate(st)
    return ((agg.tgt + agg.car) / agg.g).to_dict()


SNAP_SWITCHES = ('promotion', 'snap_projection')


def snap_features(week, cfg, st, rg):
    """dfs.snaps.features for the slate (snap counts before this week + the prior season), or None when the guard is
    off. Missing snap file: an error if a switch needs it, else a note (the role-drop flag is skipped)."""
    if not rg.get('enabled'):
        return None
    file = snaps.path(week.cache, week.season)
    if not os.path.exists(file):
        on = [s for s in SNAP_SWITCHES if rg.get(s)] + (['role_drop_action'] if rg.get('role_drop_action', 'flag') != 'flag' else [])
        if on:
            raise FileNotFoundError(f'[model.role_guard] {", ".join(on)} needs {file}: run fetch_stats.py')
        print(f'note: no snap counts ({file}); role-drop flag skipped (run fetch_stats.py)')
        return None
    sn = snaps.load(file, cfg, before_week=week.number)
    pf = snaps.path(week.cache, week.season - 1)
    prior = snaps.load(pf, cfg) if os.path.exists(pf) else None
    return snaps.features(sn, st, prior, games=rg.get('promotion_games', 2))


def injury_lifted(proj, min_bump=1.0, min_volume=3.0):
    """The elite rule's "not normal role" test (combine_entry) and optimize.py --injury-cap (Doug, Nov 6 / Nov 12):
    lifted min_bump+ points by teammates OUT (RoutingBump minus TradeBump), or kept by the role guard (GuardRescue).
    Trade boosts are permanent, not injury (Doug, Nov 12): TradeBump doesn't count, and a role-guard rescue that holds
    only through inherited trade volume ('inherits' with RoleVol + GainedVol - TradeVol under min_volume) doesn't
    either. Returns a boolean Series."""
    col = lambda c: proj[c].fillna(0) if c in proj else pd.Series(0.0, index=proj.index)
    bump = col('RoutingBump') - col('TradeBump')
    label = proj.GuardRescue.fillna('').astype(str) if 'GuardRescue' in proj else pd.Series('', index=proj.index)
    trade_only = (label == 'promoted: inherits') & (col('RoleVol') + col('GainedVol') - col('TradeVol') < min_volume)
    return (bump >= min_bump) | ((label != '') & ~trade_only)


def guard_rescue(proj, rg):
    """Players the role guard would zero but the recent-role switches keep (docs/role_guard_tests.md). Returns
    (label per row, '' = not rescued; draw multiplier per row). Needs the snaps.FEATURES columns.
      promotion (switch 1): a role-floor player under min_volume passes if RoleVol + GainedVol (volume inherited from
          OUT teammates this week) >= min_volume, or RecentVol (team's last promotion_games games) >= min_volume, or
          LastSnap >= promotion_snap_share.
      snap_projection (switch 2): a no-data player (active, no stat row this season) with LastSnap >= snap_min_share
          keeps his fallback draws scaled by LastSnap / PriorSnap (capped at 1; 1 without a prior-season share)."""
    n = len(proj)
    label, mult = np.full(n, '', dtype=object), np.ones(n)
    if 'LastSnap' not in proj or not rg.get('enabled'):
        return label, mult
    mv = rg.get('min_volume', 3.0)
    last = proj.LastSnap.fillna(0).values
    nodata = proj.NoData.astype(bool).values
    if rg.get('promotion'):
        low = (proj.Pos.isin(rg.get('positions', ['WR', 'TE'])).values & ~nodata
               & (proj.RoleVol.fillna(0).values < mv))
        inherit = proj.RoleVol.fillna(0).values + proj.GainedVol.fillna(0).values >= mv
        recent = proj.RecentVol.fillna(0).values >= mv
        snapped = last >= rg.get('promotion_snap_share', 0.5)
        for i in np.flatnonzero(low & (inherit | recent | snapped)):
            why = [w for w, h in (('inherits', inherit[i]), (f'last {rg.get("promotion_games", 2)} games', recent[i]),
                                  (f'snaps {last[i]:.0%}', snapped[i])) if h]
            label[i] = 'promoted: ' + ', '.join(why)
    if rg.get('snap_projection'):
        prior = proj.PriorSnap.values.astype(float)
        for i in np.flatnonzero(nodata & (last >= rg.get('snap_min_share', 0.5))):
            mult[i] = min(1.0, last[i] / prior[i]) if prior[i] > 0 else 1.0
            label[i] = f'snaps {last[i]:.0%}, fallback x{mult[i]:.2f}'
    return label, mult


def role_drop(proj, rg, sims=None):
    """Switch 3: flag players active in their team's last game with under role_drop_max of the snaps after averaging
    role_drop_min_avg+ in their earlier games, not tagged Q / O (Emanuel Wilson, SEA week 8: 0% after 32-48%).
    Returns the flag per row ('' = none) and prints the list. role_drop_action = "flag" (default) changes nothing;
    "scale" multiplies the flagged players' draws (sims, in place) by Recent2Snap / AvgSnap (capped at 1)."""
    out = np.full(len(proj), '', dtype=object)
    if 'LastSnap' not in proj or not rg.get('enabled'):
        return out
    hit = (proj.Pos.isin(['RB', 'WR', 'TE']).values & proj.ActiveLast.fillna(False).astype(bool).values
           & (proj.LastSnap.fillna(1).values < rg.get('role_drop_max', 0.10))
           & (proj.AvgSnap.fillna(0).values >= rg.get('role_drop_min_avg', 0.30))
           & ~proj.Inj.isin(['Q', 'O']).values)
    action = rg.get('role_drop_action', 'flag')
    if action not in ('flag', 'scale'):
        raise ValueError(f'[model.role_guard] role_drop_action must be "flag" or "scale", not {action!r}')
    for i in np.flatnonzero(hit):
        f = min(1.0, proj.Recent2Snap.iat[i] / proj.AvgSnap.iat[i])
        out[i] = f'snaps {proj.AvgSnap.iat[i]:.0%} -> {proj.LastSnap.iat[i]:.0%} last game'
        if action == 'scale' and sims is not None:
            sims[i] *= f
            out[i] += f' (draws x{f:.2f})'
    pre = sims.mean(axis=1) if sims is not None else np.zeros(len(proj))
    shown = [f'{proj.Name.iat[i]} ({proj.Team.iat[i]} {proj.Pos.iat[i]}, {pre[i]:.1f}: {out[i]})'
             for i in np.flatnonzero(hit) if pre[i] >= rg.get('report_min_proj', 3.0)]
    if shown:
        print(f'WARNING: role drop (last game under {rg.get("role_drop_max", 0.10):.0%} of snaps after '
              f'{rg.get("role_drop_min_avg", 0.30):.0%}+; red or read them): ' + ', '.join(shown))
    return out


def role_guard(proj, sims, rg, overrides, named_qbs=()):
    """[model.role_guard]: zero the draws (in place) of skill players with no current-season stats (projected from
    FanDuel FPPG alone) and of RB / WR / TE averaging under min_volume targets + carries a game in their current-season
    games. Players in [overrides] are exempt (their read sets the mean). The draws were already taken, so no other
    player's simulation changes. Returns the reason per row ('' = not guarded) and prints the lists.
    named_qb_fallback (Doug, Dec 14; on from week 15): a no-data QB Doug names in [status.starting_qb] keeps his
    fallback draws (mean = the figure the warning prints) instead of 0. Every no-data player's pre-guard mean goes in
    proj['NoDataProj'] (report only: the upload summary's "projected 0, check before upload" list)."""
    why = np.full(len(proj), '', dtype=object)
    if not rg.get('enabled'):
        return why
    proj['NoDataProj'] = np.where(proj.NoData.values, np.round(sims.mean(axis=1), 1), np.nan)
    exempt = proj.Name.isin(set(overrides)).values
    if rg.get('named_qb_fallback'):
        named = proj.NoData.values & (proj.Pos == 'QB').values & proj.Name.isin(set(named_qbs)).values & ~exempt
        if named.any():
            print('role guard: named starting QB with no 2026 data keeps his fallback projection: ' + ', '.join(
                f'{proj.Name.iat[i]} ({proj.Team.iat[i]} QB, {sims[i].mean():.1f})' for i in np.flatnonzero(named)))
        exempt = exempt | named
    nodata = proj.NoData.values & ~exempt
    low = ((proj.Pos.isin(rg.get('positions', ['RB', 'WR', 'TE']))).values & ~proj.NoData.values & ~exempt
           & (proj.RoleVol.fillna(0).values < rg.get('min_volume', 3.0)))
    rescued, mult = guard_rescue(proj, rg)          # switches 1-2 (off by default): recent role keeps the player
    kept = (rescued != '') & (nodata | low)
    if kept.any():
        sims[kept] *= mult[kept][:, None]
        nodata, low = nodata & ~kept, low & ~kept
        print('role guard: kept by recent role: ' + ', '.join(
            f'{proj.Name.iat[i]} ({proj.Team.iat[i]} {proj.Pos.iat[i]}, {sims[i].mean():.1f}: {rescued[i]})'
            for i in np.flatnonzero(kept)))
    why[nodata], why[low] = 'no 2026 data', f"role < {rg.get('min_volume', 3.0):g}"
    pre = sims.mean(axis=1)
    shown = lambda m: ', '.join(f'{proj.Name[i]} ({proj.Team[i]} {proj.Pos[i]}, {pre[i]:.1f})' for i in np.flatnonzero(m)
                                if pre[i] >= rg.get('report_min_proj', 3.0))
    if nodata.any():
        print(f'WARNING: role guard: no 2026 usage data, projected 0 unless given an [overrides] read: {shown(nodata) or "none projected 3+"}')
    if low.any() and shown(low):
        print(f"role guard: under {rg.get('min_volume', 3.0):g} targets + carries a game in 2026, projected 0: {shown(low)}")
    sims[nodata | low] = 0
    return why


def implied_shift(mean, pos, implied, spec, league):
    """[model.implied_sensitivity]: mean-only correction per position, b * mean * (implied / league - 1).
    one_sided = true: only teams above the league total move (down, for b < 0); teams below it are left alone
    (docs/week9_tests.md section 2: raising low-total WRs made them worse)."""
    b = np.array([spec.get(p, 0.0) for p in pos])
    rel = implied / league - 1
    if spec.get('one_sided'):
        rel = np.maximum(rel, 0)
    return b * mean * rel


def routing_bump(proj, unrouted, m):
    """Points each player's projection gained (or lost) from injury / trade redistribution: his calibrated mean with
    the redistributed volume minus the same without it. unrouted: {row: (raw mean with, raw mean without)}.
    For the exposure sheet, so depth players lifted into lineups can be spotted; it changes no projection."""
    bump = np.zeros(len(proj))
    cal = m.get('calibration', {})
    for i, (with_, without) in unrouted.items():
        pair, pos = np.array([with_, without]), np.repeat(proj.Pos[i], 2)
        if cal.get('enabled') and not (proj.Pos[i] == 'QB' and m['qb'].get('zero_backups') and not proj.StartingQB[i]):
            pair = calibrated(pair, pos, cal)
        bump[i] = pair[0] - pair[1]
    return np.round(bump, 1)


def calibrated(mean, pos, cal):
    """[model.calibration]: projected mean with the over-confident ranges pulled down. Every skill player loses
    top_slope of each point above top_knee; RBs also lose rb_slope of each point above rb_knee."""
    out = mean - cal['top_slope'] * np.maximum(mean - cal['top_knee'], 0)
    return out - np.where(pos == 'RB', cal['rb_slope'] * np.maximum(mean - cal['rb_knee'], 0), 0)


def dst_target(proj, lines, m):
    """[model.dst.flatten]: DST mean from opponent implied total and salary only, around the slate's simulated DST
    average. Drops the FanDuel-FPPG quality term, which has not predicted DST scoring (docs/week6_prep.md)."""
    fl = m['dst']['flatten']
    d = proj[proj.Pos == 'D']
    opp = d.Opp.map(lines.implied)
    return (d.Proj.mean() + fl['opp_implied'] * (opp - opp.mean())
            + fl['salary_per_1k'] * (d.Salary - d.Salary.mean()) / 1000)


def spread_factor(mean, spec, taper=None):
    """[model.spread] factor for players projected `mean`. spec = one number (the same for everyone) or
    {low, top}: `low` up to [model.spread_taper] from, falling in a straight line to `top` at `to` and above."""
    if not isinstance(spec, dict):
        return np.full(len(mean), float(spec))
    return np.interp(mean, [taper['from'], taper['to']], [spec['low'], spec['top']])


def widen(sims, k):
    """[model.spread]: every draw moved to k times its distance from the player's mean (rows = players; k = one
    number or one per row). Draws pushed below zero are set to zero and the row is rescaled, so the mean is unchanged."""
    mu = sims.mean(axis=1, keepdims=True)
    k = np.reshape(k, (-1, 1)) if np.ndim(k) else k
    out = np.maximum(mu + k * (sims - mu), 0)
    return out * mu / np.where(out.mean(axis=1, keepdims=True) > 0, out.mean(axis=1, keepdims=True), 1)


def adjust(proj, sims, lines, m):
    """Post-simulation corrections, in order: non-starting QBs to zero ([model.qb] zero_backups), calibration shrink
    of skill players ([model.calibration]: sims shifted, or rescaled with mode = "scale"), wider spread by position
    ([model.spread], mean kept), DST flattening ([model.dst.flatten], sims shifted). Returns the adjusted sims;
    proj.Proj must hold the unadjusted means."""
    sims = sims.copy()
    skill = (proj.Pos != 'D').values
    if m['qb'].get('zero_backups'):
        sims[((proj.Pos == 'QB') & ~proj.StartingQB).values] = 0
        no_qb = sorted(set(proj.Team) - set(proj.Team[proj.StartingQB]))
        if no_qb:
            print(f'WARNING: no starting QB flagged for {", ".join(no_qb)}: set [status.starting_qb] in week.toml')
    mean = sims.mean(axis=1)
    cal = m.get('calibration', {})
    if cal.get('enabled'):
        new = calibrated(mean, proj.Pos.values, cal)
        mode = cal.get('mode', 'shift')
        if mode not in ('shift', 'scale'):
            raise ValueError(f'[model.calibration] mode must be "shift" or "scale", not {mode!r}')
        hit = skill & (mean > 0)
        if mode == 'shift':     # lower the mean, keep the simulated spread
            sims += np.where(hit, new - mean, 0.0)[:, None]
        else:                   # shrink every draw in proportion (ceilings come down with the mean)
            sims *= np.where(hit, new / np.where(mean > 0, mean, 1), 1.0)[:, None]
    isens = m.get('implied_sensitivity', {})
    if isens.get('enabled'):    # after the calibration (it was fit on calibrated means), before the spread
        mean2 = sims.mean(axis=1)
        sims += np.where(skill & (mean2 > 0), implied_shift(mean2, proj.Pos.values, proj.ImpliedTeamTotal.values,
                                                            isens, m['league_team_total']), 0.0)[:, None]
    for pos, spec in m.get('spread', {}).items():
        rows = (proj.Pos == pos).values & (sims.mean(axis=1) > 0)
        if spec != 1 and rows.any():
            sims[rows] = widen(sims[rows], spread_factor(sims[rows].mean(axis=1), spec, m.get('spread_taper')))
    if m['dst'].get('flatten', {}).get('enabled'):
        target = dst_target(proj, lines, m)
        sims[target.index] += (target.values - mean[target.index])[:, None]
    return sims


def summarize(pts, salary):
    return dict(Proj=round(pts.mean(), 1), Median=round(np.median(pts), 1), Ceiling_p90=round(np.percentile(pts, 90), 1),
                P_20plus=round((pts >= 20).mean(), 3), Value_per_1k=round(pts.mean() / salary * 1000, 2))


def save(week, proj, sims):
    proj.to_csv(week.output('proj.csv'), index=False)
    np.save(week.output('sims.npy'), sims)


def load(week):
    return pd.read_csv(week.proj), np.load(week.sims)
