#!/usr/bin/env python3
"""Is the cascade contained? Run it on every cascade before using its numbers (RUNBOOK.md, cascades).

The criterion of the post-SURF box sizing (/depot/prism/data/GST-cascades/post_SURF/gstc_C111_zbl_boxsizing,
scripts/cascade_fit.py, ported here): atoms are unwrapped frame to frame through blocks A and B (fix dt/reset caps a
step at dt_xmax, so no atom moves half a box between dumped frames); the cascade region is every unwrapped position
of an atom while its KE > 5 eV. The cascade cannot touch its periodic image if that region's extent (max - min) on
every axis stays below L - MARGIN. N_need = ceil(N * (max extent + MARGIN) / L) is the box that would hold it.
A newly hot atom takes the image next to the hot atom nearest to it (the one that hit it), not the minimum image
around the launch point, which is wrong once the cascade passes L/2.

Also reported: whether any hot atom entered the Langevin layer (in.cascade shell > 0; the layer would damp the
cascade itself) and whether atoms were still hot at the end of block B (then the extent is a lower bound). Channelled
flights (long straight low-stopping tracks) show up only as a large extent; post-SURF cascade_channels.py finds them.
Exit status 2 if any run does not fit or has a warning.

Usage:  cascade_extent.py RUN_DIR [RUN_DIR ...]   (each with cascade_ballistic.dump, cascade_medium.dump,
        log_cascade.lammps, find_pka.log); writes RUN_DIR/cascade_extent.txt and prints its summary line.
"""
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cascade_io import frame_times, iter_run, langevin_shell  # noqa: E402

KE_HOT = 5.0       # eV: "hot" = part of the cascade (post-SURF definition; also in.cascade halt_hot)
KE_SEEN = 1.0      # eV: an atom's image is fixed once it is this energetic
MARGIN = 10.0      # A: about the ghost cutoff (common/in.potential 7.5 A) plus a skin


def pka_id(run_dir):
    with open(os.path.join(run_dir, 'find_pka.log')) as fh:
        for line in fh:
            if line.startswith('# PKA atom'):
                return int(line.split()[3])
    sys.exit(f'{run_dir}: no PKA line in find_pka.log')


def analyse(run_dir):
    pid = pka_id(run_dir)
    log = os.path.join(run_dir, 'log_cascade.lammps')
    shell = langevin_shell(log)
    lo_e, hi_e = np.zeros(3), np.zeros(3)
    rows, first_exceed, in_layer, orphans = [], None, 0, 0
    r0 = img = prev = seen = ref = ids0 = None
    for step, lo, hi, ids, types, pos, ke in iter_run(run_dir, 'cascade', ('ballistic', 'medium')):
        L = hi - lo
        if r0 is None:
            ids0 = ids
            ipka = np.flatnonzero(ids == pid)[0]
            r0 = pos[ipka].copy()
            img = -np.round((pos - r0) / L)             # frame 0: every atom at its minimum image around the PKA
            seen = ke > KE_SEEN
            ref = seen.copy()
        else:
            if not np.array_equal(ids, ids0):
                sys.exit(f'{run_dir}: atom ids changed at step {step}')
            img -= np.round((pos - prev) / L)
            new = (ke > KE_SEEN) & ~seen
            if new.any() and ref.any():
                w = np.mod(pos - lo, L)
                w[w >= L] = 0.0
                iref = np.flatnonzero(ref)
                dist, j = cKDTree(w[iref], boxsize=L).query(w[new])
                jj = iref[j]
                dv = pos[new] - pos[jj]
                dv -= L * np.round(dv / L)
                img[new] = np.round((pos[jj] + img[jj] * L + dv - pos[new]) / L)
                orphans += int((dist > 10.0).sum())
            seen |= new
            ref = (ke > KE_SEEN) & seen
        prev = pos
        u = pos + img * L - r0
        hot = ke > KE_HOT
        if hot.any():
            lo_e = np.minimum(lo_e, u[hot].min(0))
            hi_e = np.maximum(hi_e, u[hot].max(0))
            if shell > 0:
                x = pos[hot] - lo
                in_layer = max(in_layer, int(((x < shell) | (x > L - shell)).any(axis=1).sum()))
        ext = hi_e - lo_e
        if first_exceed is None and (ext > L - MARGIN).any():
            first_exceed = step
        rows.append((step, int(hot.sum()), float(ke.max()), float(np.linalg.norm(u[ipka])), *ext,
                     float((ext / L).max())))
    if r0 is None:
        sys.exit(f'{run_dir}: no cascade_ballistic.dump')
    rows = np.array(rows)
    t = frame_times(rows[:, 0], log)
    ncell = round((int((types == 3).sum()) / 256) ** (1 / 3))     # 256 Te per 24.12 A cell, every composition
    n_need = int(np.ceil(ncell * (ext.max() + MARGIN) / L.max()))
    still_hot = int(rows[-1, 1])
    verdict = 'FITS' if first_exceed is None else f'EXCEEDS L-{MARGIN:g} A from step {first_exceed}'
    flags = []
    if still_hot:
        flags.append(f'{still_hot} atoms still > {KE_HOT:g} eV at the end of block B: extent is a lower bound')
    if in_layer:
        flags.append(f'up to {in_layer} hot atoms inside the {shell:g} A Langevin layer: the layer touched the cascade')
    out = os.path.join(run_dir, 'cascade_extent.txt')
    with open(out, 'w') as fh:
        fh.write(f'# {run_dir}\n# PKA {pid}; L = {L[0]:.3f} A; Langevin layer {shell:g} A; KE_hot {KE_HOT} eV\n')
        fh.write('# step time_ps n_hot ke_max_eV pka_dist_A ext_x ext_y ext_z maxext_over_L\n')
        for r, tt in zip(rows, t):
            fh.write(f'{int(r[0])} {tt:.5f} {int(r[1])} {r[2]:.2f} {r[3]:.2f} {r[4]:.2f} {r[5]:.2f} {r[6]:.2f} '
                     f'{r[7]:.4f}\n')
        summary = (f'SUMMARY {os.path.basename(os.path.normpath(run_dir))}: L {L[0]:.2f} A, extent '
                   f'({ext[0]:.1f}, {ext[1]:.1f}, {ext[2]:.1f}) A, max/L {ext.max() / L[0]:.3f}, N_need {n_need}, '
                   f'last hot atom at {t[np.flatnonzero(rows[:, 1])[-1]] if rows[:, 1].any() else float("nan"):.3f} ps, '
                   f'orphans {orphans} -> {verdict}' + ''.join(f'; WARNING {f}' for f in flags))
        fh.write(summary + '\n')
    print(summary)
    return first_exceed is None and not flags


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    ok = [analyse(d) for d in sys.argv[1:]]
    sys.exit(0 if all(ok) else 2)
