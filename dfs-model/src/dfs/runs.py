"""Sunday runs of weekly.py (Doug, Dec 28; docs/commands.md): a rerun never overwrites an earlier run.

entry_20/stage.txt (written by weekly.py) records the run in the week's main folder and which run was UPLOADED:
    sunday 2027-01-03 11:31      stage and time finished
    run: 1127                    this run's start time
    build: median70_injcap ...
    uploaded: 1127               the uploaded run: the first Sunday run, unless Doug says otherwise
                                 (python src/weekly.py --week <week> --uploaded <HHMM>|latest)
Before a rerun writes anything, the previous run's entry, sets, projections, logs and inputs move to
weeks/<week>/run_<HHMM>/ (archive). paper_results.py and interventions.py grade the uploaded run (uploaded_run).
Weeks without these lines (to week 16) are graded from the main folder, as before."""
import datetime as dt
import glob
import os
import re
import shutil

FILES = ['proj.csv', 'sims.npy', 'upload.csv', 'readable.csv', 'exposure.csv', 'stacks.csv', 'projections.csv',
         'model_log.txt']
INPUTS = 'run_inputs'   # the run's own week.toml, auto.toml, fd_players.csv, lines.csv
ENTRY = 'entry_20'


def stage_path(week):
    return os.path.join(week.out, ENTRY, 'stage.txt')


def read_stage(week):
    """{'stage', 'when', 'run', 'build', 'uploaded', 'status'} from stage.txt (keys missing if not recorded)."""
    path = stage_path(week)
    if not os.path.exists(path):
        return {}
    with open(path, encoding='utf-8') as f:
        lines = f.read().splitlines()
    out = {}
    if lines and lines[0].strip():
        out['stage'], _, out['when'] = lines[0].strip().partition(' ')
    for line in lines[1:]:
        k, sep, v = line.partition(': ')
        if sep:
            out[k.strip()] = v.strip()
    return out


def write_stage(week, st):
    os.makedirs(os.path.dirname(stage_path(week)), exist_ok=True)
    with open(stage_path(week), 'w', encoding='utf-8') as f:
        f.write(f"{st['stage']} {st['when']}\n" + ''.join(f'{k}: {st[k]}\n' for k in ('run', 'build', 'uploaded', 'status')
                                                         if st.get(k)))


def archived(week):
    """{run: folder} of the archived runs."""
    return {os.path.basename(p)[4:]: p for p in sorted(glob.glob(os.path.join(week.out, 'run_*')))
            if os.path.exists(os.path.join(p, ENTRY, 'upload.csv'))}


def _label(week, base, taken=()):
    k, label = 1, base
    while os.path.exists(os.path.join(week.out, f'run_{label}')) or label in taken:
        k += 1
        label = f'{base}_{k}'
    return label


def _complete(week, st):
    return (st.get('stage') == 'sunday' and st.get('status') != 'building'
            and os.path.exists(os.path.join(week.out, ENTRY, 'upload.csv')))


def begin(week, stage, folders, now=None):
    """Start of a run, before it writes anything: move a finished Sunday run to run_<HHMM>/ (all or nothing) and mark
    this one as building. folders = the set folders. -> (this run's label, the archive folder or None)."""
    now = now or dt.datetime.now()
    st, dest = read_stage(week), None
    uploaded = st.get('uploaded')
    if _complete(week, st):
        old = st.get('run') or _label(week, st['when'][-5:].replace(':', ''))   # to week 16: finish time
        dest = os.path.join(week.out, f'run_{old}')
        if os.path.exists(dest):
            raise SystemExit(f'{dest} already exists: nothing was moved or changed')
        items = [f for f in FILES + [INPUTS, ENTRY] + [f for f in folders if f]]
        items += [os.path.basename(p) for p in glob.glob(os.path.join(week.out, 'build_log_*.txt'))]
        os.makedirs(dest)
        moved = []
        try:
            for f in items:
                src = os.path.join(week.out, f)
                if os.path.exists(src):
                    os.rename(src, os.path.join(dest, f))
                    moved.append(f)
        except OSError as e:   # e.g. readable.csv open in Excel: put everything back
            for f in reversed(moved):
                os.rename(os.path.join(dest, f), os.path.join(week.out, f))
            os.rmdir(dest)
            raise SystemExit(f'could not move the previous run ({e}). Close any of its files (Excel?) and rerun; '
                             'nothing was changed')
        uploaded = uploaded or old
    run = _label(week, f'{now:%H%M}')
    write_stage(week, dict(stage=stage, when=f'{now:%Y-%m-%d %H:%M}', run=run, uploaded=uploaded, status='building'))
    return run, dest


def save_inputs(week):
    """Copy the run's own inputs beside its outputs, so an archived run can be rebuilt as it was."""
    dest = os.path.join(week.out, INPUTS)
    os.makedirs(dest, exist_ok=True)
    for p in (os.path.join(week.config_dir, 'week.toml'), os.path.join(week.config_dir, 'auto.toml'), week.fd_players,
              week.lines):
        shutil.copyfile(p, os.path.join(dest, os.path.basename(p)))


def finish(week, stage, build, now=None):
    """The entry is written: record it. The first finished Sunday run is the uploaded one by default. -> stage dict."""
    st = read_stage(week)
    st.update(stage=stage, when=f'{now or dt.datetime.now():%Y-%m-%d %H:%M}', build=build)
    st.pop('status', None)
    if stage == 'sunday' and not st.get('uploaded'):
        st['uploaded'] = st['run']
    write_stage(week, st)
    return st


def set_uploaded(week, run):
    """Doug's word on which run he uploaded: HHMM, or 'latest' = the run in the main folder. -> its label."""
    st, runs = read_stage(week), archived(week)
    current = st.get('run') if _complete(week, st) else None
    if run == 'latest':
        run = current
    known = list(runs) + ([current] if current else [])
    if not run or run not in known:
        raise SystemExit(f'{week.name}: no finished Sunday run {run or "in the main folder"}; runs: {", ".join(known) or "none"}')
    write_stage(week, dict(st, uploaded=run))
    return run


def uploaded_run(week):
    """The folder under weeks/<week>/ holding the uploaded run: '' = the main folder, or 'run_<HHMM>'."""
    st = read_stage(week)
    up = st.get('uploaded')
    if not up or up == st.get('run'):
        return ''
    if up not in archived(week):
        raise SystemExit(f'{week.name}: stage.txt says run {up} was uploaded but run_{up}/ is missing')
    return f'run_{up}'


def best_match(week, kept):
    """{run folder ('' = main): how many of the kept entries (lists of Ids) are in its entry}."""
    mine = {frozenset(x) for x in kept}
    out = {}
    for folder in [''] + [os.path.basename(p) for p in archived(week).values()]:
        p = os.path.join(week.out, folder, ENTRY, 'upload.csv')
        if os.path.exists(p):
            with open(p) as f:
                rows = [re.split(',', x.strip())[:9] for x in f.readlines()[1:] if x.strip()]
            out[folder] = len(mine & {frozenset(r) for r in rows})
    return out
