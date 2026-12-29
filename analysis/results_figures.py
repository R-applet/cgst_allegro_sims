"""Figures for the RESULTS.md files that had none: melt-quench figures for the models without a report, trigonal
melting curves, and the recrystallization heating ramps. Same style as meltquench/results/nequip_no_zbl/report/
make_figures.py (imported for its style, helpers and per-model melt-quench figures).

Writes (png 200 dpi + pdf):
  meltquench/results/<m>/figures/{density_vs_T,properties_vs_C,coordination_vs_C,ge_angles,sq_nn,c_cutoffs}
      for nequip_zbl and rushik_zbl_pairwise (10 K/ps only: these models have no 5 and 1 K/ps quenches, so the
      rate figures of the nequip_no_zbl report are not drawn)
  meltquench/results/<m>/trig/trig_heating   density on the 10 K/ps heat of the trigonal cells (every model with trig/)
  meltquench/results/nequip_no_zbl/figures/quench_order_q1L   xfracGST on cooling at 10 and 1 K/ps from the same r1
      liquid, every composition (only nequip_no_zbl has <cell>_q1L_r1 runs)
  recryst/results/<ZBL model>/figures/grid_times   t_inc and t50 of the 2 ns anneal grid against nequip_no_zbl
  recryst/results/<m>/figures/ramp_xfrac     xfracGST on the 0.2 K/ps ramp, x0/x5/x10 r1 (from recryst/runs/<m>)

Usage: env/cgst-ana/bin/python analysis/results_figures.py
"""
import importlib.util
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MODELS = ["nequip_no_zbl", "nequip_zbl", "rushik_zbl_pairwise"]
_p = ROOT / "meltquench/results/nequip_no_zbl/report/make_figures.py"
_s = importlib.util.spec_from_file_location("mqfig", _p)
mf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(mf)                     # sets the rcParams style; its __main__ block does not run
_groups = mf.groups


def save(fig, out, name):
    out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / f"{name}.png", dpi=200, bbox_inches="tight")
    fig.savefig(out / f"{name}.pdf", bbox_inches="tight")
    plt.close(fig)
    print(f"wrote {(out / name).relative_to(ROOT)}.png/.pdf")


def meltquench(m):
    res = ROOT / "meltquench/results" / m
    mf.MODEL_ID, mf.RES, mf.RUNS, mf.OUT = m, res, ROOT / "meltquench/runs" / m, res / "figures"
    mf.groups = lambda res_=None: _groups(res)        # its default argument is bound to nequip_no_zbl
    for f in (mf.density_vs_T, mf.properties_vs_C, mf.coordination_vs_C, mf.ge_angles, mf.sq_nn, mf.c_cutoffs):
        f()
    print(f"  ({m}: meltquench/results/{m}/figures)")


TRIG = {"x0": "0% C", "x1": "1.07% C", "x2p5": "2.54% C"}


def trig(m):
    d = ROOT / "meltquench/results" / m / "trig"
    cells = [c for c in TRIG if (d / f"{c}_curves.dat").exists()]
    if not cells:
        return
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    ramp = dict(zip(TRIG, ["#86b6ef", "#2a78d6", "#104281"]))
    for c in cells:
        t = mf.table(d / f"{c}_curves.dat")
        k = t["stage"] == "heat"
        ax.plot(t["T_K"][k], t["rho_mean"][k], color=ramp[c], label=TRIG[c])
    ax.set_xlabel("temperature (K)"); ax.set_ylabel("density (g/cm³)")
    ax.set_title(f"{m}: trigonal GST, heating at 10 K/ps")
    ax.legend(title="composition", title_fontsize=9, fontsize=9)
    save(fig, d, "trig_heating")


RCELLS = {"x0": ("0% C (GST)", "#86b6ef"), "x5": ("5.14% C", "#1c5cab"), "x10": ("9.96% C", "#104281")}


def smooth(T, x, w=51):
    """running mean over w rows (ramp.dat has a row every 2 ps = 0.4 K; w = 51 is ~20 K)"""
    k = np.ones(w) / w
    return np.convolve(T, k, "valid"), np.convolve(x, k, "valid")


def ramp(m):
    runs = ROOT / "recryst/runs" / m
    if not (runs / "ramp_x0_h0.2_r1/ramp.dat").exists():
        return
    fig, ax = plt.subplots(figsize=(5.6, 3.6))
    for c, (lab, col) in RCELLS.items():
        f = runs / f"ramp_{c}_h0.2_r1/ramp.dat"
        if not f.exists():
            continue
        a = np.genfromtxt(f, names=True)
        ax.plot(*smooth(a["T_K"], a["xfracGST"]), color=col, label=lab, lw=1.6)
        if m != "nequip_no_zbl":
            r = ROOT / "recryst/runs/nequip_no_zbl" / f"ramp_{c}_h0.2_r1/ramp.dat"
            if r.exists():
                b = np.genfromtxt(r, names=True)
                ax.plot(*smooth(b["T_K"], b["xfracGST"]), color=col, lw=1.2, ls=":")
    if m != "nequip_no_zbl":
        ax.plot([], [], color=mf.MUTED, ls=":", label="nequip_no_zbl")
    ax.set_xlabel("temperature (K)"); ax.set_ylabel("xfracGST (Q4 crystalline fraction)")
    ax.set_title(f"{m}: glass heated at 0.2 K/ps (20 K running mean)")
    ax.set_ylim(0, 0.75)
    ax.legend(fontsize=9, loc="upper left")
    save(fig, ROOT / "recryst/results" / m / "figures", "ramp_xfrac")


CELLS5 = ["x0", "x1", "x2p5", "x5", "x10"]


def quench_order_q1L():
    m = "nequip_no_zbl"
    mf.RUNS = ROOT / "meltquench/runs" / m
    fig, axs = plt.subplots(1, 5, figsize=(13, 2.9), sharey=True)
    for ax, c in zip(axs, CELLS5):
        for q, lab, ls, col in (("q10", "10 K/ps", "--", mf.MUTED), ("q1L", "1 K/ps", "-", "#1c5cab")):
            ax.plot(*mf.quench_xfrac(f"{c}_{q}_r1"), ls=ls, color=col, label=lab, lw=1.6)
        ax.set_title(mf.LABEL[c], fontsize=10); ax.set_xlim(1000, 290); ax.set_xlabel("temperature (K)")
    axs[0].set_ylabel("xfracGST"); axs[0].legend(fontsize=9, loc="upper left")
    fig.tight_layout()
    save(fig, ROOT / "meltquench/results" / m / "figures", "quench_order_q1L")


def grid_rows(m, c, T):
    """per-run {column: value} of recryst/results/<m>/grid_<c>_T<T>_clusters.txt"""
    rows = []
    for line in open(ROOT / f"recryst/results/{m}/grid_{c}_T{T}_clusters.txt"):
        f = line.split()
        if f and f[0].startswith("anneal_") and f[0][-3:-1] == "_r":
            rows.append(dict(zip(f[1::2], f[2::2])))
    return rows


def grid_times(m):
    fig, axs = plt.subplots(2, 5, figsize=(13, 5.2), sharex=True, sharey="row")
    for j, c in enumerate(CELLS5):
        for i, k in enumerate(("t_inc", "t50")):
            for mm, col, mk, dx in (("nequip_no_zbl", mf.MUTED, "s", -5), (m, "#1c5cab", "o", 5)):
                Ts, mean = [], []
                for T in (500, 550, 600, 650, 700):
                    rows = grid_rows(mm, c, T)
                    v = [float(r[k]) for r in rows if r[k] != "nan"]
                    axs[i, j].plot([T + dx] * len(v), v, mk, color=col, ms=4, alpha=0.6)
                    if len(v) == len(rows):          # a mean only where every replica reached it
                        Ts.append(T + dx); mean.append(np.mean(v))
                axs[i, j].plot(Ts, mean, color=col, lw=1.4, marker=mk, ms=0, label=mm)
            axs[i, j].set_yscale("log")
        axs[0, j].set_title(mf.LABEL[c], fontsize=10); axs[1, j].set_xlabel("anneal temperature (K)")
    axs[0, 0].set_ylabel("t_inc (ps)"); axs[1, 0].set_ylabel("t50 (ps)"); axs[0, 0].legend(fontsize=8)
    fig.tight_layout()
    save(fig, ROOT / "recryst/results" / m / "figures", "grid_times")


if __name__ == "__main__":
    for m in MODELS[1:]:
        meltquench(m)
    for m in MODELS:
        trig(m)
        ramp(m)
    quench_order_q1L()
    for m in MODELS[1:]:
        grid_times(m)
