#!/usr/bin/env python3
"""Short-range repulsion of a model against universal ZBL, from the dimer scans of cascades/short_range (RUNBOOK.md,
cascades step 1). Run it before trusting a cascade with a model.

Why: a cascade drives atoms to 0.3-1.5 A, below anything in the DFT training data. The post-SURF scan of four other
models (/depot/prism/data/GST-cascades/post_SURF/gstc_C111_zbl_boxsizing/README.md, conclusion 4) found every model
softer than universal ZBL for C-X below ~0.75 A and unphysical wells (C-Sb -62 eV at 0.5 A, C-Ge -107 eV at 0.4 A);
fast C recoils then flew hundreds of A. Heavy pairs were not scanned there; head-on Ge-Ge/Sb-Ge collisions at
0.4-0.5 A caused the largest energy errors.

For each pair: E(r) relative to the last point (beyond the cutoff), the ratio E_model/E_ZBL at 0.3, 0.4, 0.5, 0.75,
1.0, 1.5 A, and WELL where E(r) rises with r anywhere below 1.5 A (an attractive force at a distance where only
repulsion is physical; a dip of < 1 eV between neighbouring points is ignored as noise). Universal ZBL (Ziegler,
Biersack, Littmark 1985): E = Z1 Z2 e^2/(4 pi eps0 r) phi(r/a), a = 0.46850 / (Z1^0.23 + Z2^0.23) A.

Usage:  cascade_dimer.py DIR [DIR ...]   (each with dimer_<A>-<B>.dat from cascades/short_range/in.dimer; the model
        name is the parent directory, cascades/runs/<MODEL_ID>/dimer/). Writes DIR/dimer_summary.txt and, with more
        than one DIR, compares them side by side.
"""
import glob
import os
import sys

import numpy as np

Z = {'Ge': 32, 'Sb': 51, 'Te': 52, 'C': 6}
KE2 = 14.399645          # e^2 / (4 pi eps0), eV A
R_REPORT = (0.3, 0.4, 0.5, 0.75, 1.0, 1.5)
WELL_TOL = 1.0           # eV


def zbl(r, z1, z2):
    a = 0.46850 / (z1 ** 0.23 + z2 ** 0.23)
    x = r / a
    phi = (0.18175 * np.exp(-3.19980 * x) + 0.50986 * np.exp(-0.94229 * x) + 0.28022 * np.exp(-0.40290 * x)
           + 0.02817 * np.exp(-0.20162 * x))
    return KE2 * z1 * z2 / r * phi


def scan(path):
    d = np.loadtxt(path)
    r, e = d[:, 0], d[:, 1] - d[-1, 1]
    return r, e


def analyse(dirpath):
    model = os.path.basename(os.path.dirname(os.path.normpath(dirpath)))
    files = sorted(glob.glob(os.path.join(dirpath, 'dimer_*-*.dat')))
    if not files:
        sys.exit(f'{dirpath}: no dimer_*.dat')
    lines = [f'# {model}: E_model / E_ZBL at r (A); E relative to the last point; WELL = E rises with r below 1.5 A',
             f'{"pair":7s}' + ''.join(f'{r:>8g}' for r in R_REPORT) + '   E(0.5 A) eV  ZBL(0.5 A) eV  verdict']
    table = {}
    for f in files:
        a, b = os.path.basename(f)[6:-4].split('-')
        r, e = scan(f)
        ez = zbl(r, Z[a], Z[b])
        ratio = [float(np.interp(x, r, e) / np.interp(x, r, ez)) for x in R_REPORT]
        sel = r <= 1.5
        de = np.diff(e[sel])                       # E must fall with r: any rise > WELL_TOL is a well
        rises = np.flatnonzero(de > WELL_TOL)
        if len(rises):
            k = rises[0]
            j = k + 1 + int(np.argmax(e[sel][k + 1:]))
            verdict = (f'WELL: E rises {e[sel][j] - e[sel][k]:.1f} eV from {r[sel][k]:.2f} to {r[sel][j]:.2f} A '
                       f'(min {e[sel].min():.1f} eV at {r[sel][np.argmin(e[sel])]:.2f} A)')
        elif min(ratio[:4]) < 0.3:
            verdict = 'SOFT: < 0.3 of ZBL somewhere in 0.3-0.75 A'
        else:
            verdict = 'ok'
        table[f'{a}-{b}'] = (ratio, verdict)
        lines.append(f'{a + "-" + b:7s}' + ''.join(f' {x:7.3g}' for x in ratio)
                     + f'   {np.interp(0.5, r, e):11.1f}  {np.interp(0.5, r, ez):13.1f}  {verdict}')
    with open(os.path.join(dirpath, 'dimer_summary.txt'), 'w') as fh:
        fh.write('\n'.join(lines) + '\n')
    print('\n'.join(lines) + '\n')
    return model, table


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    res = [analyse(d) for d in sys.argv[1:]]
    if len(res) > 1:
        pairs = sorted(set().union(*(t.keys() for _, t in res)))
        print('E_model / E_ZBL at 0.5 A:')
        print(f'{"pair":7s}' + ''.join(f'{m:>22s}' for m, _ in res))
        for p in pairs:
            print(f'{p:7s}' + ''.join(f'{t[p][0][2]:22.2f}' if p in t else f'{"-":>22s}' for _, t in res))
    bad = [(m, p) for m, t in res for p, (_, v) in t.items() if v.startswith('WELL')]
    sys.exit(2 if bad else 0)
