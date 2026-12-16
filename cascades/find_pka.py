#!/usr/bin/env python3
"""Pick the primary knock-on atom (PKA) and its velocity for cascades/in.cascade.

From the SURF 2026 cascade work (/depot/prism/data/GST-cascades/post_SURF/gstc_C111_zbl_boxsizing/scripts/find_pka.py,
itself from gstc_cascade_Sb_1keV_rangecal): the atom of the requested species nearest a launch point, given the
kinetic energy along a direction. Changes: --direction random and --launch-point random (with --seed), the angle to
the nearest channelling axis, and the standard library only.

  v = sqrt(2 E / m), with 1 eV/amu = 9648.53 (A/ps)^2; the back-computed energy must match within 0.1 % or it exits 1.

Launch point: center (default), corner (xlo,ylo,zlo), random (uniform in the central cube of side --random-side,
one 24.12 A cell by default, --seed), or x,y,z in A.
Direction: hx,hy,hz (need not be normalized) or random: uniform on the whole sphere, phi = 2 pi u1,
cos(theta) = 1 - 2 u2 (the sampling the post-SURF random-direction runs used, gstc_Crand_zbl_boxsizing).

Usage:  find_pka.py --data equil_snap.dump --energy 1000 --species Sb --direction 1,1,1 [--launch-point center]
stdout, one line, read by submit.sh:  PKA_ID PKA_TYPE X Y Z VX VY VZ
stderr: the choice and checks, for the run directory's find_pka.log.
"""
import argparse
import math
import random
import sys

MASSES = {1: 72.63, 2: 121.76, 3: 127.60, 4: 12.011}      # as structures/*.data
SPECIES = {1: 'Ge', 2: 'Sb', 3: 'Te', 4: 'C'}
EV_AMU_TO_APS2 = 9648.53
AXES = {'<100>': (1, 0, 0), '<110>': (1, 1, 0), '<111>': (1, 1, 1)}


def read_dump(path):
    """First frame of a LAMMPS custom dump with id type x y z: (atoms, lo, hi)."""
    with open(path) as f:
        lines = f.readlines()
    i, lo, hi, atoms = 0, [0.0] * 3, [0.0] * 3, []
    while i < len(lines):
        if lines[i].startswith('ITEM: BOX BOUNDS'):
            for k in range(3):
                lo[k], hi[k] = map(float, lines[i + 1 + k].split()[:2])
            i += 4
        elif lines[i].startswith('ITEM: ATOMS'):
            col = {h: j for j, h in enumerate(lines[i].split()[2:])}
            i += 1
            while i < len(lines) and not lines[i].startswith('ITEM:'):
                f = lines[i].split()
                atoms.append((int(f[col['id']]), int(f[col['type']]),
                              float(f[col['x']]), float(f[col['y']]), float(f[col['z']])))
                i += 1
            break
        else:
            i += 1
    if not atoms:
        sys.exit(f'ERROR: no atoms in {path}')
    return atoms, lo, hi


def min_axis_angle(d):
    """Smallest angle (deg) between unit vector d and any member of each axis family. The largest |d . a| over
    every permutation and sign of a pairs the sorted |components| (rearrangement inequality)."""
    out = {}
    da = sorted(abs(c) for c in d)
    for name, a in AXES.items():
        aa = sorted(abs(c) for c in a)
        cos = sum(x * y for x, y in zip(da, aa)) / math.sqrt(sum(x * x for x in aa))
        out[name] = math.degrees(math.acos(max(-1.0, min(1.0, cos))))
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('--data', required=True, help='equil_snap.dump (id type x y z)')
    p.add_argument('--energy', type=float, required=True, help='PKA kinetic energy, eV')
    p.add_argument('--species', choices=sorted(SPECIES.values()), required=True)
    p.add_argument('--direction', default='1,1,1', help='hx,hy,hz or random (default 1,1,1)')
    p.add_argument('--launch-point', default='center', help='center | corner | random | x,y,z (A)')
    p.add_argument('--seed', type=int, default=None, help='for random direction / launch point')
    p.add_argument('--random-side', type=float, default=24.12,
                   help='side (A) of the central cube a random launch point is drawn in (default: one cell)')
    a = p.parse_args()
    rng = random.Random(a.seed)
    if (a.direction == 'random' or a.launch_point == 'random') and a.seed is None:
        sys.exit('ERROR: random direction or launch point needs --seed (reproducibility)')

    atoms, lo, hi = read_dump(a.data)
    L = [hi[k] - lo[k] for k in range(3)]

    if a.launch_point == 'center':
        pt = [(lo[k] + hi[k]) / 2 for k in range(3)]
    elif a.launch_point == 'corner':
        pt = list(lo)
    elif a.launch_point == 'random':
        # uniform in a cube of side --random-side at the box center: the supercell repeats one 24.12 A cell, so
        # that cube holds every distinct site, and the PKA starts as far from the Langevin layer as at center
        pt = [(lo[k] + hi[k]) / 2 + (rng.random() - 0.5) * min(a.random_side, L[k]) for k in range(3)]
    else:
        pt = [float(v) for v in a.launch_point.split(',')]
        if len(pt) != 3:
            sys.exit('ERROR: --launch-point must be center, corner, random or x,y,z')

    if a.direction == 'random':
        phi, cth = 2 * math.pi * rng.random(), 1 - 2 * rng.random()
        sth = math.sqrt(1 - cth * cth)
        d = [sth * math.cos(phi), sth * math.sin(phi), cth]
    else:
        d = [float(v) for v in a.direction.split(',')]
        if len(d) != 3 or not any(d):
            sys.exit('ERROR: --direction must be hx,hy,hz (not all zero) or random')
    n = math.sqrt(sum(c * c for c in d))
    u = [c / n for c in d]

    want = {v: k for k, v in SPECIES.items()}[a.species]

    def d2(at):  # minimum-image distance^2 to the launch point
        s = 0.0
        for k in range(3):
            x = at[2 + k] - pt[k]
            x -= L[k] * round(x / L[k])
            s += x * x
        return s

    cand = sorted((at for at in atoms if at[1] == want), key=d2)
    if not cand:
        sys.exit(f'ERROR: no {a.species} atoms in {a.data}')
    aid, atype, x, y, z = cand[0]
    m = MASSES[atype]
    v = math.sqrt(2 * a.energy * EV_AMU_TO_APS2 / m)
    vel = [v * c for c in u]
    ke = 0.5 * m * sum(c * c for c in vel) / EV_AMU_TO_APS2
    if abs(ke - a.energy) > 1e-3 * a.energy:
        sys.exit(f'ERROR: back-computed KE {ke:.4f} eV != {a.energy} eV')

    e = sys.stderr
    print(f'# box lo {lo} hi {hi}', file=e)
    print(f'# launch point {a.launch_point} = ({pt[0]:.3f}, {pt[1]:.3f}, {pt[2]:.3f}) A', file=e)
    print(f'# PKA atom {aid} ({SPECIES[atype]}) at ({x:.3f}, {y:.3f}, {z:.3f}) A, '
          f'{math.sqrt(d2(cand[0])):.3f} A from the launch point', file=e)
    print(f'# direction {a.direction} -> unit ({u[0]:.5f}, {u[1]:.5f}, {u[2]:.5f})', file=e)
    ang = min_axis_angle(u)
    print('# angle to nearest axis: ' + ', '.join(f'{k} {v:.1f} deg' for k, v in ang.items())
          + ('   (within 10 deg of a low-index axis: check the run for channelling, analysis/cascade_extent.py)'
             if min(ang.values()) < 10 else ''), file=e)
    print(f'# E {a.energy} eV, m {m} amu -> |v| {v:.4f} A/ps, v ({vel[0]:.4f}, {vel[1]:.4f}, {vel[2]:.4f}); '
          f'back-computed KE {ke:.4f} eV: PASS', file=e)
    if a.seed is not None:
        print(f'# seed {a.seed}', file=e)
    print(f'{aid} {atype} {x:.6f} {y:.6f} {z:.6f} {vel[0]:.6f} {vel[1]:.6f} {vel[2]:.6f}')


if __name__ == '__main__':
    main()
