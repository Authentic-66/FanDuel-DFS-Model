"""Week paths and config loading: config/defaults.toml deep-merged with config/<week>/week.toml."""
import copy
import os
import re
import tomllib
from dataclasses import dataclass

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEFAULT_WEEK = '2026-w04'


@dataclass(frozen=True)
class Week:
    """All file locations for one slate, keyed by its folder name (e.g. 2026-w04)."""
    name: str
    root: str = ROOT
    run: str = ''   # an archived Sunday run ('run_1127', dfs/runs.py): outputs and inputs are read from its folder

    @property
    def season(self):
        return int(re.match(r'(\d{4})-w(\d+)$', self.name).group(1))

    @property
    def number(self):
        return int(re.match(r'(\d{4})-w(\d+)$', self.name).group(2))

    @property
    def _inputs(self):   # '' = the live files (also for a run archived from before run_inputs/ existed)
        p = os.path.join(self.out, 'run_inputs')
        return p if self.run and os.path.isdir(p) else ''
    @property
    def data(self): return os.path.join(self.root, 'data', self.name)
    @property
    def cache(self): return os.path.join(self.root, 'data', 'cache')
    @property
    def out(self): return os.path.join(self.root, 'weeks', self.name, *([self.run] if self.run else []))
    @property
    def config_dir(self): return self._inputs or os.path.join(self.root, 'config', self.name)
    @property
    def fd_players(self): return os.path.join(self._inputs or self.data, 'fd_players.csv')
    @property
    def lines(self): return os.path.join(self._inputs or self.data, 'lines.csv')
    @property
    def results_players(self): return os.path.join(self.data, 'results_players.csv')
    @property
    def results_entries(self): return os.path.join(self.data, 'results_my_entries.csv')
    @property
    def proj(self): return os.path.join(self.out, 'proj.csv')
    @property
    def sims(self): return os.path.join(self.out, 'sims.npy')

    def stats(self, season=None):
        return os.path.join(self.cache, f'stats_player_week_{season or self.season}.csv')

    def output(self, filename):
        os.makedirs(self.out, exist_ok=True)
        return os.path.join(self.out, filename)


def current_week(name=None, run=''):
    return Week(name or os.environ.get('DFS_WEEK', DEFAULT_WEEK), run=run)


def deep_merge(base, override):
    out = copy.deepcopy(base)
    for k, v in override.items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else copy.deepcopy(v)
    return out


def _read_toml(path):
    with open(path, 'rb') as f:
        return tomllib.load(f)


WEEK_DEFAULTS = {
    'status': {'out': [], 'questionable': [], 'starting_qb': {}},
    'overrides': {},
    'prefs': {'starters_only': True, 'red': [], 'red_teams': [], 'yellow': {}, 'green': {}, 'green_floor': {},
              'player_cap': {}, 'green_mode': 'floor', 'green_boost': 0.15},
    'stacks': {'weights': {}, 'rules': {}, 'extra_receivers': []},
    'contest': {'field_size': 0, 'guru': {}},
}


def load_config(week, **overrides):
    """defaults.toml <- week.toml <- keyword overrides (nested dicts, e.g. model={'prior_blend': {...}})."""
    cfg = deep_merge(_read_toml(os.path.join(week.root, 'config', 'defaults.toml')), WEEK_DEFAULTS)
    week_file = os.path.join(week.config_dir, 'week.toml')
    wk = _read_toml(week_file) if os.path.exists(week_file) else {}
    auto_file = os.path.join(week.config_dir, 'auto.toml')
    if os.path.exists(auto_file):
        # written by src/weekly.py (FanDuel tags -> status, nflverse lines -> stack weights). week.toml wins on any
        # key; status out / questionable lists are joined, and week.toml's [status] active takes names off both.
        auto = _read_toml(auto_file)
        cfg = deep_merge(cfg, auto)
        wk = copy.deepcopy(wk)
        st = wk.setdefault('status', {})
        back = set(st.get('active', []))
        for k in ('out', 'questionable'):
            names = list(auto.get('status', {}).get(k, [])) + list(st.get(k, []))
            st[k] = [n for n in dict.fromkeys(names) if n not in back]
        both = set(st['out']) & set(st['questionable'])   # week.toml out beats an auto Q
        st['questionable'] = [n for n in st['questionable'] if n not in both]
    cfg = deep_merge(cfg, wk)
    return deep_merge(cfg, overrides)


def cli(doc, extra_args=None):
    """Parse --week (default: DFS_WEEK env, else DEFAULT_WEEK) for the src/*.py scripts. Returns (week, cfg, args)."""
    import argparse
    ap = argparse.ArgumentParser(description=doc)
    ap.add_argument('--week', help='week folder, e.g. 2026-w05 (default: $DFS_WEEK)')
    for args, kwargs in extra_args or []:
        ap.add_argument(*args, **kwargs)
    a = ap.parse_args()
    week = current_week(a.week)
    return week, load_config(week), a
