"""Carbon sites in the trigonal melting runs (meltquench/, PHASE=trig; structures/build_trig.py puts C at SbTe3 sites).

Per frame of traj.lammpstrj.gz (300 K equilibration, then every ps of the 10 K/ps heat), each C is classed by its
neighbours within RC: 'SbTe3' (3 Te + 1 metal: the starting site), 'M3Te' (1 Te + 3 Ge/Sb: the tetrahedron across
the same Te-metal interlayer, the site nequip_no_zbl prefers by ~1 eV per C at 0 K), or 'other'. T is the mq.dat
temperature at the frame's time (the thermostat target follows the ramp; the instantaneous T is noisy).

Writes <run>/csites.txt (time_ps T_K n_SbTe3 n_M3Te n_other) and prints, per run, the SbTe3 fraction at the start,
at the end of the 300 K equilibration, at 600/900 K and at the run's Tm_app (analysis/mq_summary.py).

Usage: env/cgst-ana/bin/python analysis/trig_csites.py meltquench/runs/<MODEL_ID>/trig/x1_r1 ...
"""
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bondorder import read_dump  # noqa: E402

RC = 2.8          # A: C-Te and C-metal bonds are 2.1-2.4 A; the next shell starts at ~3.3 A
GE, SB, TE, C = 1, 2, 3, 4


def classify(pos, typ, L):
    tree = cKDTree(np.mod(pos, L), boxsize=L)
    c = np.flatnonzero(typ == C)
    nte = np.zeros(len(c), int)
    nm = np.zeros(len(c), int)
    for k, nb in enumerate(tree.query_ball_point(np.mod(pos[c], L), RC)):
        t = typ[[j for j in nb if j != c[k]]]
        nte[k] = (t == TE).sum()
        nm[k] = ((t == GE) | (t == SB)).sum()
    sbte3 = (nte == 3) & (nm == 1)
    m3te = (nte == 1) & (nm == 3)
    return sbte3.sum(), m3te.sum(), len(c) - sbte3.sum() - m3te.sum()


def run_one(run):
    d = np.genfromtxt(run / "mq.dat", names=True)
    dt = d["time_ps"][-1] / d["step"][-1]
    rows = []
    for step, L, cols in read_dump(run / "traj.lammpstrj.gz"):
        t = step * dt
        rows.append((t, np.interp(t, d["time_ps"], d["T_K"]), *classify(cols["pos"], cols["type"].astype(int), L)))
    rows = np.array(rows)
    np.savetxt(run / "csites.txt", rows, fmt=["%.1f", "%.1f", "%d", "%d", "%d"],
               header=f"C sites (analysis/trig_csites.py, RC {RC} A)\ntime_ps T_K n_SbTe3 n_M3Te n_other")
    return rows


def main(runs):
    from mq_summary import summarize
    print(f"{'run':10s} {'nC':>5s}  SbTe3 fraction: start  heat_start  600K  900K  Tm_app (K)   | M3Te at Tm_app")
    for r in map(Path, runs):
        x = run_one(r)
        nc = x[0, 2:].sum()
        stages = dict(l.split() for l in (r / "stages.txt").read_text().splitlines() if l.strip())
        tm = summarize(r)["Tm_app"]
        at = lambda T: x[np.argmin(np.abs(x[:, 1] - T)), 2:] / nc
        hs = x[np.argmin(np.abs(x[:, 0] - float(stages["heat_start_ps"]))), 2:] / nc
        print(f"{r.name:10s} {nc:5.0f}  {x[0, 2] / nc:20.2f} {hs[0]:11.2f} {at(600)[0]:5.2f} {at(900)[0]:5.2f} "
              f"{at(tm)[0]:6.2f} ({tm:.0f})   | {at(tm)[1]:.2f}")


if __name__ == "__main__":
    main(sys.argv[1:])
