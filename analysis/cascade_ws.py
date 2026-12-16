#!/usr/bin/env python3
"""Wigner-Seitz defect count of a cascade against the full rocksalt lattice, with the no-PKA control subtracted.

Why not the textbook version: in rocksalt GST ~20 % of the cation sites are empty by stoichiometry. With the atoms of
the pre-cascade snapshot as reference sites (the SURF 2026 method), each thermal hop into an empty cation site, each
moving C, and atomic mixing all count as Frenkel pairs: SURF's 500 eV no-PKA control reached 59 "pairs" in 31 ps,
and the count grew with box size (127 at 6x6x6, 279 at 9x9x9). The post-SURF check
(/depot/prism/data/GST-cascades/post_SURF/gstc_ws_check, ws_check.py "ws_lattice", ported here) takes as reference
the full lattice, both sublattices including the empty cation sites, fitted to the box (n cells from the Te count,
n_Te = 4 n^3; origin from the Te positions); C is left out of the occupancy (it sits ~1.3 A off the sites). Counts
are excesses over the first frame. Result there: far-field background 0 to a few per 1e5 sites, control ~0.

Regions, from every position an atom reached while KE > 5 eV (the hot set): the cascade region = sites within R_IN
of it (15 A: at 5 A the interstitials fell outside, post-SURF T4); the far field = sites beyond R_FAR (30 A), whose
count should stay ~0 (a check, not a result). The control uses its cascade's regions (hot_positions.npy).

Caveat (post-SURF): within ~1 ps the cascade-region count is the disordered core, ~10x NRT, not Frenkel pairs; only
after the region recrystallizes (tens of ps) is it a defect count.

Usage:  cascade_ws.py RUN_DIR EQUIL_SNAP   (RUN_DIR has cascade_*.dump and log_cascade.lammps, and optionally
        control_*.dump and log_control.lammps; EQUIL_SNAP is the equil_snap.dump the run started from)
Writes RUN_DIR/ws_lattice.txt (the lattice fit), ws_cascade.csv, ws_control.csv, hot_positions.npy, and prints the
final counts with the control interpolated onto the cascade's times.
"""
import os
import sys

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cascade_io import frame_times, iter_dump, iter_run  # noqa: E402

TYPE_TE, TYPE_C = 3, 4
R_IN, R_FAR, KE_HOT = 15.0, 30.0, 5.0


class RocksaltLattice:
    """The a/2 simple-cubic grid holding both rocksalt sublattices; anion sites have the parity of (ix+iy+iz) the Te
    atoms occupy."""

    def __init__(self, pos, types, lo, hi):
        L = hi - lo
        if not np.allclose(L, L[0], rtol=1e-6):
            sys.exit(f'box is not cubic: {L}')
        self.L, self.lo = L[0], lo
        n_te = int((types == TYPE_TE).sum())
        self.ncell = int(round((n_te / 4) ** (1 / 3)))
        if 4 * self.ncell ** 3 != n_te:
            sys.exit(f'{n_te} Te is not 4 n^3: not a full anion sublattice')
        self.a = self.L / self.ncell
        self.h = self.a / 2
        self.m = 2 * self.ncell
        te = (pos[types == TYPE_TE] - lo) % self.L
        ph = np.exp(2j * np.pi * (te % self.h) / self.h)
        self.origin = (np.angle(ph.mean(axis=0)) / (2 * np.pi) * self.h) % self.h
        idx, _ = self._grid(pos)
        self.anion_parity = int(np.round((idx.sum(axis=1) % 2)[types == TYPE_TE].mean()))

    def _grid(self, pos):
        x = (pos - self.lo - self.origin) % self.L
        idx = np.rint(x / self.h).astype(np.int64)
        r = x - idx * self.h
        r -= np.rint(r / self.L) * self.L
        return idx % self.m, np.linalg.norm(r, axis=1)

    def assign(self, pos):
        idx, d = self._grid(pos)
        return idx[:, 0] + self.m * (idx[:, 1] + self.m * idx[:, 2]), (idx.sum(axis=1) % 2 != self.anion_parity), d

    def site_pos(self):
        i = np.arange(self.m ** 3)
        idx = np.stack([i % self.m, (i // self.m) % self.m, i // self.m ** 2], axis=1)
        return (idx * self.h + self.origin) % self.L


def fit_report(lat, types, pos):
    site, cation, d = lat.assign(pos)
    nonc = types != TYPE_C
    occ = np.bincount(site[nonc], minlength=lat.m ** 3)
    wrong = ((types == TYPE_TE) & cation) | (((types == 1) | (types == 2)) & ~cation)
    i = np.arange(lat.m ** 3)
    cat_site = ((i % lat.m + (i // lat.m) % lat.m + i // lat.m ** 2) % 2) != lat.anion_parity
    f_empty = (occ[cat_site] == 0).mean()
    f_wrong, f_far, f_dbl = wrong.sum() / nonc.sum(), (d[nonc] > 1).mean(), (occ > 1).sum() / nonc.sum()
    lines = [f'L {lat.L:.4f} A, {lat.ncell} cells, a {lat.a:.4f} A, origin {np.round(lat.origin, 4)} A',
             f'empty cation sites {f_empty:.2%} (rocksalt GST: ~20 %)',
             f'non-C atoms on the wrong sublattice {f_wrong:.2e}, > 1 A from a site {f_far:.2e}, doubly occupied '
             f'sites {f_dbl:.2e}',
             f'C: {int((~nonc).sum())} atoms, mean distance to a site {d[~nonc].mean():.2f} A (left out of the occupancy)']
    # FAIL = not a rocksalt crystal at all (amorphous, trigonal, melted); WARN = a warm crystal with a few atoms off
    # site. Post-SURF: base_zbl < 1e-3 on all three; short/super_short 2-3e-3 beyond 1 A, used with that caveat.
    ok = 0.15 < f_empty < 0.25 and f_wrong < 1e-2 and f_dbl < 1e-2
    if ok and max(f_wrong, f_far, f_dbl) >= 1e-3:
        lines.append('WARN: some fraction >= 1e-3: equilibrium defects or hops add to the counts; the control '
                     'measures them')
    return lines, ok


def sites_per_frame(run_dir, prefix, lat, ids0):
    steps, sites, hot = [], [], []
    for step, lo, hi, ids, types, pos, ke in iter_run(run_dir, prefix):
        if not np.array_equal(ids, ids0):
            sys.exit(f'{run_dir}/{prefix}: atom ids differ from the equilibrated snapshot')
        sites.append(lat.assign(pos)[0].astype(np.int32))
        hot.append((pos[ke > KE_HOT] - lat.lo) % lat.L)
        steps.append(step)
    times = frame_times(steps, os.path.join(run_dir, f'log_{prefix}.lammps'))
    return np.array(steps), times, sites, np.concatenate(hot) if hot else np.zeros((0, 3))


def counts(sites, nonc, in_mask, far_mask, nsite):
    occ0 = np.bincount(sites[0][nonc], minlength=nsite)
    rows = []
    for s in sites:
        occ = np.bincount(s[nonc], minlength=nsite)
        row = []
        for m in (in_mask, far_mask):
            n_int = int(np.maximum(occ[m] - 1, 0).sum() - np.maximum(occ0[m] - 1, 0).sum())
            n_vac = int((occ[m] == 0).sum() - (occ0[m] == 0).sum())
            row += [n_int, n_vac]
        rows.append(row)
    return np.array(rows)


def main(run_dir, equil_snap):
    _, lo, hi, ids0, types0, pos0, _ = next(iter_dump(equil_snap))
    lat = RocksaltLattice(pos0, types0, lo, hi)
    lines, ok = fit_report(lat, types0, pos0)
    with open(os.path.join(run_dir, 'ws_lattice.txt'), 'w') as fh:
        fh.write('\n'.join(lines) + f'\nFIT {"PASS" if ok else "FAIL"}\n')
    print('\n'.join(lines))
    if not ok:
        sys.exit('lattice fit FAIL: the crystal is not rocksalt enough for Wigner-Seitz on the lattice')
    nonc = types0 != TYPE_C
    out = {}
    steps, t, sites, hot = sites_per_frame(run_dir, 'cascade', lat, ids0)
    if not sites:
        sys.exit(f'{run_dir}: no cascade_*.dump')
    np.save(os.path.join(run_dir, 'hot_positions.npy'), hot)
    d = cKDTree(hot, boxsize=lat.L).query(lat.site_pos(), workers=-1)[0] if len(hot) else np.full(lat.m ** 3, np.inf)
    in_mask, far_mask = d <= R_IN, d > R_FAR
    hdr = ('step,time_ps,int_in,vac_excess_in,int_far,vac_excess_far  '
           f'# in: {int(in_mask.sum())} sites within {R_IN:g} A of the hot set; far: {int(far_mask.sum())} beyond {R_FAR:g} A')
    for prefix in ('cascade', 'control'):
        if prefix == 'control':
            if not os.path.exists(os.path.join(run_dir, 'control_ballistic.dump')):
                break
            steps, t, sites, _ = sites_per_frame(run_dir, 'control', lat, ids0)
        c = counts(sites, nonc, in_mask, far_mask, lat.m ** 3)
        np.savetxt(os.path.join(run_dir, f'ws_{prefix}.csv'), np.column_stack([steps, t, c]),
                   fmt=['%d', '%.5f', '%d', '%d', '%d', '%d'], delimiter=',', header=hdr)
        out[prefix] = (t, c)
    t, c = out['cascade']
    print(f'cascade at {t[-1]:.2f} ps: {c[-1, 0]} interstitials / {c[-1, 1]} excess vacancies within {R_IN:g} A '
          f'of the hot set (peak {c[:, 0].max()}); far field {c[-1, 2]} / {c[-1, 3]} (should be ~0)')
    if 'control' in out:
        tc, cc = out['control']
        net = c[:, 0] - np.interp(t, tc, cc[:, 0])     # by time, not frame: dt differs between the two runs
        np.savetxt(os.path.join(run_dir, 'ws_net.csv'), np.column_stack([t, net]), fmt=['%.5f', '%.1f'],
                   delimiter=',', header='time_ps,net_int_in  # cascade minus control (interpolated on time)')
        k = int(np.argmax(net))
        print(f'net (cascade - control, interpolated on time): peak {net[k]:.0f} at {t[k]:.3f} ps, '
              f'final {net[-1]:.0f} at {t[-1]:.2f} ps')
        if tc[-1] < t[-1]:
            print(f'WARNING: the control ends at {tc[-1]:.2f} ps, before the cascade: later net values use its '
                  f'last frame')
    else:
        print('no control in this run directory (MODE=control or both): the count is not background-subtracted')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(*sys.argv[1:])
