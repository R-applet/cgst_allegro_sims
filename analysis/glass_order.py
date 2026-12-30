"""Crystal-like order of the melt-quenched glasses with the calibrated criterion of the anneals (3.9/0.6/4).

The melt-quench runs logged xfracGST with the LAMMPS default criterion (3.6 A / 0.5 / 4). This recomputes the fraction of crystal-like
Ge/Sb/Te atoms from the saved frames with the criterion recryst/ uses (bondorder.py; C counts as a neighbour, not in the fraction).
For every <cell>_{q10,q1L}_r* run of a model it writes meltquench/results/<MODEL_ID>/glass_order_q3.9_0.6_4.txt:
  'A' rows  run  frames  mean over the final 50 ps at 300 K: new criterion, default criterion, largest |c_ncb difference| from
            LAMMPS for the default criterion (check: 0, or 1 on a few atoms from rounded coordinates), fraction of atoms that differ
  'Q' rows  run  T_K  new criterion  default criterion, on cooling (nequip_no_zbl x0 and x10, r1, both rates)
Usage: python analysis/glass_order.py [MODEL_ID ...]   (Slurm: env/cgst-ana/bin/python, 8 processes, a few minutes)
"""
import gzip
import itertools
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bondorder import crystal_bonds  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MODELS = ("nequip_no_zbl", "nequip_zbl", "rushik_zbl_pairwise")
NEW, OLD, NMIN = (3.9, 0.6), (3.6, 0.5), 4
COOL = [f"{c}_{q}_r1" for c in ("x0", "x10") for q in ("q10", "q1L")]


def frames(path, want):
    """(step, L, type, pos, ncb) of the frames whose step satisfies want(step); other frames are skipped unparsed"""
    with gzip.open(path, "rt") as f:
        while f.readline():
            step = int(f.readline()); f.readline(); n = int(f.readline()); f.readline()
            box = np.array([f.readline().split() for _ in range(3)], float)
            col = f.readline().split()[2:]
            if not want(step):
                next(itertools.islice(f, n - 1, n)); continue
            a = np.loadtxt(itertools.islice(f, n), usecols=[col.index(k) for k in ("type", "x", "y", "z", "c_ncb")])
            assert len(a) == n
            yield step, box[:, 1] - box[:, 0], a[:, 0].astype(int), a[:, 1:4] - box[:, 0], a[:, 4].astype(int)


def one(model, run):
    d = ROOT / "meltquench/runs" / model / run
    m = np.genfromtxt(d / "mq.dat", names=True)
    dt = m["time_ps"][-1] / m["step"][-1]
    end = m["time_ps"][-1]
    st = dict(l.split()[:2] for l in open(d / "stages.txt"))
    q0, q1 = float(st["quench_start_ps"]), float(st["quench_end_ps"])
    cool = model == MODELS[0] and run in COOL
    fin, rows, worst, differ = [], [], 0, []
    for step, L, typ, pos, ncb in frames(d / "traj.lammpstrj.gz", lambda s: s * dt >= end - 50 - 1e-6 or (cool and q0 <= s * dt <= q1)):
        gst = typ != 4
        old = crystal_bonds(pos, L, *OLD)
        worst = max(worst, int(np.abs(old - ncb).max())); differ.append(np.mean(old != ncb))
        x = ((crystal_bonds(pos, L, *NEW) >= NMIN)[gst].mean(), (old >= NMIN)[gst].mean())
        t = step * dt
        if t >= end - 50 - 1e-6:
            fin.append(x)
        if cool and q0 <= t <= q1:
            rows.append((np.interp(t, m["time_ps"], np.convolve(m["T_K"], np.ones(5) / 5, "same")) if q0 + 3 < t < end - 3
                         else np.interp(t, m["time_ps"], m["T_K"]), *x))
    a = np.mean(fin, axis=0)
    out = [f"A {run} {len(fin)} {a[0]:.4f} {a[1]:.4f} {worst} {np.mean(differ):.2e}"]
    return out + [f"Q {run} {T:.1f} {x:.4f} {y:.4f}" for T, x, y in rows]


def spawn(job):
    # one process per run: env/cgst-ana has no _multiprocessing module
    p = subprocess.run([sys.executable, __file__, "--run", *job], capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError(f"{job}: {p.stderr}")
    return job, p.stdout.splitlines()


def main():
    if sys.argv[1:2] == ["--run"]:
        return print("\n".join(one(*sys.argv[2:4])))
    models = sys.argv[1:] or MODELS
    jobs = [(m, d.name) for m in models for q in ("q10", "q1L") for d in sorted((ROOT / "meltquench/runs" / m).glob(f"x*_{q}_r?"))]
    jobs.sort(key=lambda j: j[1] not in COOL)                 # the long ones first
    print(len(jobs), "runs", flush=True)
    res = {}
    with ThreadPoolExecutor(int(os.environ.get("SLURM_CPUS_PER_TASK", 4))) as pool:
        for f in as_completed([pool.submit(spawn, j) for j in jobs]):
            (m, run), lines = f.result()
            res[m, run] = lines
            print(m, lines[0], flush=True)
    for m in models:
        L = [f"# MODEL_ID {m}: crystal-like Ge/Sb/Te fraction, criterion {NEW[0]}/{NEW[1]}/{NMIN} (default {OLD[0]}/{OLD[1]}/{NMIN}); analysis/glass_order.py",
             "# A run frames x_new x_default max_ncb_diff frac_ncb_diff", "# Q run T_K x_new x_default"]
        L += [x for (mm, _), v in sorted(res.items()) if mm == m for x in v]
        (ROOT / f"meltquench/results/{m}/glass_order_q{NEW[0]}_{NEW[1]}_{NMIN}.txt").write_text("\n".join(L) + "\n")
    print("wrote", *models)


if __name__ == "__main__":
    main()
