"""Readers shared by the cascade analyses (analysis/cascade_extent.py, analysis/cascade_ws.py).

The cascade dumps (cascades/in.cascade) are LAMMPS custom dumps `id type x y z c_ke`, sorted by id, with step-based
cadence while the timestep is adaptive: the time of a frame comes from the thermo Time column of the run's log, never
from step * dt.
"""
import itertools
import os
import re

import numpy as np

BLOCKS = ('ballistic', 'medium', 'coarse')     # in.cascade blocks A, B, C


def iter_dump(path):
    """Yield (step, lo, hi, ids, types, pos, ke) per frame, one frame in memory at a time, rows sorted by id."""
    with open(path) as fh:
        while True:
            line = fh.readline()
            if not line:
                return
            if not line.startswith('ITEM: TIMESTEP'):
                continue
            step = int(fh.readline())
            fh.readline()
            n = int(fh.readline())
            fh.readline()
            lo, hi = np.zeros(3), np.zeros(3)
            for k in range(3):
                lo[k], hi[k] = map(float, fh.readline().split()[:2])
            col = {h: j for j, h in enumerate(fh.readline().split()[2:])}
            arr = np.loadtxt(list(itertools.islice(fh, n)), ndmin=2)
            arr = arr[np.argsort(arr[:, col['id']])]
            kcol = next((c for c in ('c_ke', 'c_ke_at') if c in col), None)
            yield (step, lo, hi, arr[:, col['id']].astype(np.int64), arr[:, col['type']].astype(np.int64),
                   arr[:, [col['x'], col['y'], col['z']]], arr[:, col[kcol]] if kcol else None)


def iter_run(run_dir, prefix='cascade', blocks=BLOCKS):
    """Frames of <prefix>_<block>.dump in block order, dropping a step already seen (each block repeats the last
    frame of the one before)."""
    last = None
    for b in blocks:
        path = os.path.join(run_dir, f'{prefix}_{b}.dump')
        if not os.path.exists(path):
            continue
        for fr in iter_dump(path):
            if last is not None and fr[0] <= last:
                continue
            last = fr[0]
            yield fr


def step_time(log_path):
    """(steps, times_ps, dt_last_ps) from every thermo block of a LAMMPS log with Step and Time columns."""
    steps, times, cols, dt_last = [], [], None, None
    with open(log_path, errors='replace') as fh:
        for line in fh:
            f = line.split()
            if f and f[0] == 'Step' and 'Time' in f:
                cols = (f.index('Step'), f.index('Time'), f.index('Dt') if 'Dt' in f else None)
                continue
            if cols is None or not f:
                continue
            try:
                s, t = int(f[cols[0]]), float(f[cols[1]])
                if cols[2] is not None:
                    dt_last = float(f[cols[2]])
            except (ValueError, IndexError):
                cols = None
                continue
            steps.append(s)
            times.append(t)
    steps, times = np.array(steps), np.array(times)
    _, keep = np.unique(steps, return_index=True)
    return steps[keep], times[keep], dt_last


def frame_times(steps, log_path, halt_every=100):
    """Time (ps) of each dumped step: interpolated on the log's thermo rows; a fix-halt frame up to halt_every steps
    past the last row is extrapolated with the last Dt (post-SURF gstc_ws_check rule)."""
    steps = np.asarray(steps)
    if not os.path.exists(log_path):
        return np.full(len(steps), np.nan)
    st, tt, dt_last = step_time(log_path)
    if not len(st):
        return np.full(len(steps), np.nan)
    t = np.interp(steps, st, tt)
    if dt_last is not None:
        late = (steps > st[-1]) & (steps <= st[-1] + halt_every)
        t[late] = tt[-1] + (steps[late] - st[-1]) * dt_last
    return t


def langevin_shell(log_path):
    """Thickness (A) of the Langevin layer printed by in.cascade, 0 if none."""
    if os.path.exists(log_path):
        with open(log_path, errors='replace') as fh:
            for line in fh:
                m = re.match(r'Langevin layer ([0-9.eE+-]+) A:', line)
                if m:
                    return float(m.group(1))
    return 0.0
