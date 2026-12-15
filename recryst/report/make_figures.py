"""Figures and the number table of the recrystallization report (recryst/report/): the nequip_no_zbl study (Phase B grid
over 5 compositions x Ta 500-700 K, interface velocity, grains, 700 K extensions) and the steps the three potentials
share so far (Q4 calibration, 0.2 K/ps ramps, the x0 Phase A grid).

Reads recryst/calib/<MODEL_ID>/calib_scan.csv, recryst/results/<MODEL_ID>/ (growth_summary.csv, grains_summary.csv,
grid_*.txt) and the run directories recryst/runs/<MODEL_ID>/ (ramp.dat, anneal.dat, grains_r0.15_m30.txt; not tracked:
rebuilding needs this checkout's runs). t_inc and t50 of the x0 Phase A runs come from analysis/recryst_summary.py's
anneal() with X_END 0.65 (finished runs only); v_flux from analysis/plot_grains.py's per_run() and flux().
The figures of recryst/results/nequip_no_zbl/figures (growth_times, grains_count, grains_size_dist, grains_carbon) are
used by the report as they are.

Writes recryst/report/figures/<name>.png (200 dpi, slides) and .pdf (LaTeX):
  calib_compare   xfracGST of the crystal and amorphous references against T, criterion 3.9/0.6/4, per potential
  ramp_compare    xfracGST on the 0.2 K/ps ramp, x0 / x5 / x10, per potential (20 K running mean)
  phaseA_x0       xfracGST(t) of the x0 anneals at each Ta, per potential (every replica)
  phaseA_times    t_inc and t50 of the x0 anneals against Ta, per potential
  curves_600      nequip_no_zbl at 600 K: xfracGST(t) per composition
  vflux           nequip_no_zbl interface velocity v_flux against Ta (x0, x1, x2p5), with the 700 K runs of section 7
  t700            nequip_no_zbl at 700 K: x0 r1-r6 (2 ns), x1 and x2p5 continued to 4 ns
and recryst/report/metrics_compare.txt (every number the report and the slides quote).
Colors: potentials as phases/report (#2a78d6, #eb6834, #1baf7a + dash-dot/triangle); compositions the blue ordinal ramp
of analysis/plot_growth.py.

Usage (from the repository root): env/cgst-ana/bin/python recryst/report/make_figures.py
"""
import csv
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "analysis"))
import plot_grains as pg  # noqa: E402
import recryst_summary as rs  # noqa: E402

RC = ROOT / "recryst"
OUT = Path(__file__).resolve().parent
FIG = OUT / "figures"
MODELS = ["nequip_no_zbl", "nequip_zbl", "rushik_zbl_pairwise"]
MCOL = dict(zip(MODELS, ["#2a78d6", "#eb6834", "#1baf7a"]))
MLS = dict(zip(MODELS, ["-", "-", "-."]))
MMK = dict(zip(MODELS, ["o", "s", "^"]))
MLAB = {"nequip_no_zbl": "nequip_no_zbl (no ZBL)", "nequip_zbl": "nequip_zbl (ZBL, all pairs)",
        "rushik_zbl_pairwise": "rushik_zbl_pairwise (per-pair ZBL)"}
CELLS = ["x0", "x1", "x2p5", "x5", "x10"]
XC = {"x0": 0.0, "x1": 1.07, "x2p5": 2.54, "x5": 5.14, "x10": 9.96}
CLAB = {"x0": "GST", "x1": "+1.07% C", "x2p5": "+2.54% C", "x5": "+5.14% C", "x10": "+9.96% C"}
CCOL = dict(zip(CELLS, ["#86b6ef", "#5598e7", "#2a78d6", "#1c5cab", "#0d366b"]))
TAS = [500, 550, 600, 650, 700]
SURF, INK, INK2, MUTED, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"

plt.rcParams.update({
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF, "font.size": 9,
    "font.family": "DejaVu Sans", "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.titlecolor": INK,
    "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left", "xtick.color": MUTED,
    "ytick.color": MUTED, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
    "lines.linewidth": 1.4, "legend.frameon": False, "legend.labelcolor": INK2})
TXT = []                                   # lines of metrics_compare.txt


def save(fig, name):
    FIG.mkdir(exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(FIG / f"{name}.{ext}", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote figures/{name}.png/.pdf")


def model_legend(fig, y=-0.06, models=MODELS):
    h = [plt.Line2D([], [], color=MCOL[m], ls=MLS[m], marker=MMK[m], ms=5, label=MLAB[m]) for m in models]
    fig.legend(handles=h, loc="lower center", ncol=len(h), bbox_to_anchor=(0.5, y))


def smooth(T, x, w=51):
    k = np.ones(w) / w
    return np.convolve(T, k, "valid"), np.convolve(x, k, "valid")


def runs(m, pattern):
    return sorted((RC / "runs" / m).glob(pattern))


# ---------------------------------------------------------------- calibration and ramps (three potentials)
def calib_compare():
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
    TXT.append("calibration, criterion 3.9/0.6/4: crystal min, amorphous max, margin (calib_scan.csv)")
    for m in MODELS:
        with open(RC / "calib" / m / "calib_scan.csv") as f:
            row = next(r for r in csv.DictReader(f) if (r["rc"], r["thr"], r["nmin"]) == ("3.9", "0.6", "4"))
        TXT.append(f"  {m:22s} {float(row['crystal_min']):.3f}  {float(row['amorphous_max']):.3f}  {float(row['margin']):.3f}")
        Ts = [300] + TAS
        for ax, kind, cells in ((axs[0], "crys", ("x0", "x5")), (axs[1], "amor", ("x0", "x10"))):
            for c, ls in zip(cells, ("-", "--")):
                y = [float(row[f"{kind}_{c}_{T}K.lammpstrj.gz"]) for T in Ts]
                ax.plot(Ts, y, color=MCOL[m], ls=ls, marker=MMK[m], ms=4, label=f"{CLAB[c]}" if m == MODELS[0] else None)
    axs[0].set_title("Crystal references (rocksalt): xfracGST"); axs[1].set_title("Glass references: xfracGST")
    for ax in axs:
        ax.set_xlabel("temperature (K)"); ax.legend(fontsize=8, title="solid / dashed", title_fontsize=8)
    axs[0].set_ylabel("xfracGST, criterion 3.9/0.6/4")
    fig.tight_layout(w_pad=2.5)
    model_legend(fig, y=-0.1)
    save(fig, "calib_compare")
    TXT.append("")


def ramp_compare():
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.3), sharey=True)
    TXT.append("0.2 K/ps ramps: Tx_xfrac (K) from results/<m>/ramp_tx_h0.2.txt")
    for m in MODELS:
        tx = {}
        for l in (RC / "results" / m / "ramp_tx_h0.2.txt").read_text().splitlines():
            if l.startswith("ramp_"):
                c = l.split()[0].split("_")[1]
                tx[c] = l.split("Tx_xfrac ")[1].split()[0] if "Tx_xfrac" in l else "none"
        TXT.append(f"  {m:22s} " + "  ".join(f"{c} {tx.get(c, '-')}" for c in ("x0", "x5", "x10")))
        for ax, c in zip(axs, ("x0", "x5", "x10")):
            f = RC / "runs" / m / f"ramp_{c}_h0.2_r1/ramp.dat"
            if f.exists():
                a = np.genfromtxt(f, names=True)
                ax.plot(*smooth(a["T_K"], a["xfracGST"]), color=MCOL[m], ls=MLS[m])
    for ax, c in zip(axs, ("x0", "x5", "x10")):
        ax.set_title(f"{CLAB[c]}: heated at 0.2 K/ps"); ax.set_xlabel("temperature (K)")
    axs[0].set_ylabel("xfracGST (20 K running mean)")
    fig.tight_layout()
    model_legend(fig, y=-0.08)
    save(fig, "ramp_compare")
    TXT.append("")


# ---------------------------------------------------------------- Phase A x0 (three potentials)
def phaseA():
    fig, axs = plt.subplots(1, 5, figsize=(14, 3.0), sharey=True)
    times = {m: {} for m in MODELS}
    for m in MODELS:
        for ax, T in zip(axs, TAS):
            for r in runs(m, f"anneal_x0_T{T}_r[123]"):
                d = rs.load_dat(r / "anneal.dat")
                t0 = rs.hold_start(r) if (r / "hold_start.txt").exists() else 0
                k = d["time_ps"] >= t0
                ax.plot((d["time_ps"][k] - t0) / 1000, d["xfracGST"][k], color=MCOL[m], ls=MLS[m], lw=1.0, alpha=0.9)
                if (r / "anneal_done.txt").exists():
                    a = rs.anneal(r, 1.0, x_end=0.65)
                    times[m].setdefault(T, []).append((a["t_inc"], a["t50"]))
    for ax, T in zip(axs, TAS):
        ax.set_title(f"{T} K"); ax.set_xlabel("hold time (ns)"); ax.set_xlim(0, 2.05)
    axs[0].set_ylabel("xfracGST")
    fig.suptitle("x0 (GST) anneals, every replica", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout()
    model_legend(fig, y=-0.1)
    save(fig, "phaseA_x0")

    fig, axs = plt.subplots(1, 2, figsize=(9.5, 3.3))
    off = dict(zip(MODELS, [-6, 0, 6]))
    TXT.append("x0 Phase A: t_inc / t50 (ps, X_END 0.65), mean +- std over the finished replicas; n done of 3")
    for m in MODELS:
        for ax, j in zip(axs, (0, 1)):
            pts = []
            for T in TAS:
                v = [x[j] for x in times[m].get(T, []) if np.isfinite(x[j])]
                if v:
                    pts.append((T + off[m], np.mean(v), np.std(v, ddof=1) if len(v) > 1 else 0))
                    ax.scatter([T + off[m]] * len(v), v, s=10, color=MCOL[m], alpha=0.4, lw=0)
            if pts:
                x, y, e = zip(*pts)
                ax.errorbar(x, y, yerr=e, color=MCOL[m], ls=MLS[m], marker=MMK[m], ms=5, capsize=2.5)
        for T in TAS:
            v = times[m].get(T, [])
            if v:
                ti = [x[0] for x in v if np.isfinite(x[0])]; t5 = [x[1] for x in v if np.isfinite(x[1])]
                TXT.append(f"  {m:22s} T{T}: done {len(v)}; t_inc " + (f"{np.mean(ti):.0f} +- {np.std(ti, ddof=1) if len(ti) > 1 else 0:.0f} (n {len(ti)})" if ti else "none")
                           + "; t50 " + (f"{np.mean(t5):.0f} +- {np.std(t5, ddof=1) if len(t5) > 1 else 0:.0f} (n {len(t5)})" if t5 else "none"))
    for ax, t in zip(axs, ("Incubation, t_inc (5% of the way to 0.65)", "Half-crystallized, t50")):
        ax.set_title(t); ax.set_xlabel("anneal temperature Ta (K)"); ax.set_yscale("log"); ax.set_xticks(TAS)
    axs[0].set_ylabel("time (ps)")
    fig.tight_layout(w_pad=2.5)
    model_legend(fig, y=-0.1)
    save(fig, "phaseA_times")
    TXT.append("")


# ---------------------------------------------------------------- nequip_no_zbl
NOZ = RC / "runs/nequip_no_zbl"


def curves_600():
    fig, ax = plt.subplots(figsize=(6.5, 3.6))
    for c in CELLS:
        for i, r in enumerate(sorted(NOZ.glob(f"anneal_{c}_T600_r[123]"))):
            d = rs.load_dat(r / "anneal.dat"); t0 = rs.hold_start(r); k = d["time_ps"] >= t0
            ax.plot((d["time_ps"][k] - t0) / 1000, d["xfracGST"][k], color=CCOL[c], lw=1.0, label=CLAB[c] if i == 0 else None)
    ax.axhline(0.65, color=MUTED, lw=0.8, ls=":"); ax.text(1.98, 0.665, "halt 0.65", ha="right", color=INK2, fontsize=8)
    ax.set_xlabel("hold time (ns)"); ax.set_ylabel("xfracGST"); ax.set_xlim(0, 2.05)
    ax.set_title("nequip_no_zbl, 600 K: every replica")
    ax.legend(fontsize=8, title="composition", title_fontsize=8, loc="upper left")
    save(fig, "curves_600")


def vflux():
    sets = {(c, T): [NOZ / f"anneal_{c}_T{T}_r{r}" for r in (1, 2, 3)] for c in ("x0", "x1", "x2p5") for T in TAS[:4]}
    sets[("x0", 700)] = [NOZ / f"anneal_x0_T700_r{r}" for r in range(1, 7)]
    sets[("x1", 700)] = [NOZ / f"anneal_x1_ext4_T700_r{r}" for r in (1, 2, 3)]
    vcl = {}
    for row in csv.DictReader(l for l in open(RC / "results/nequip_no_zbl/growth_summary.csv") if not l.startswith("#")):
        if row["v_mean"] not in ("", "nan"):
            vcl[(row["cell"], int(row["Ta"]))] = float(row["v_mean"])
    TXT.append("nequip_no_zbl v_flux (m/s): pooled, per-run mean +- std, runs with grains; cluster v_growth (growth_summary)")
    fig, ax = plt.subplots(figsize=(6.8, 3.9))
    off = {"x0": -5, "x1": 0, "x2p5": 5}
    for c in ("x0", "x1", "x2p5"):
        pts = []
        for T in TAS:
            if (c, T) not in sets:
                continue
            per = []
            num = den = 0.0
            for r in sets[(c, T)]:
                if not (r / pg.FNAME).exists():
                    continue
                x = pg.per_run(r)
                if x["flux"][1] > 0:
                    per.append(x["flux"][0] / x["flux"][1] * 100); num += x["flux"][0]; den += x["flux"][1]
            if per:
                vp = num / den * 100
                pts.append((T, vp, np.std(per, ddof=1) if len(per) > 1 else 0))
                ax.scatter([T + off[c]] * len(per), per, s=12, color=CCOL[c], alpha=0.45, lw=0)
                TXT.append(f"  {c:5s} T{T}: {vp:.2f}; {np.mean(per):.2f} +- {np.std(per, ddof=1) if len(per) > 1 else 0:.2f} (n {len(per)})"
                           + (f"; cluster {vcl[(c, T)]:.2f}" if (c, T) in vcl else ""))
        x, y, e = zip(*pts)
        ax.errorbar(np.array(x) + off[c], y, yerr=e, color=CCOL[c], marker="o", ms=6, capsize=2.5, label=f"{CLAB[c]} v_flux")
        cl = [(T, vcl[(c, T)]) for T in TAS if (c, T) in vcl]
        ax.plot([t + off[c] for t, _ in cl], [v for _, v in cl], color=CCOL[c], ls="--", lw=1, marker="o", mfc="none", ms=5)
    ax.plot([], [], color=MUTED, ls="--", marker="o", mfc="none", label="largest-cluster rate (not v)")
    ax.set_yscale("log"); ax.set_xticks(TAS); ax.set_xlabel("anneal temperature Ta (K)"); ax.set_ylabel("m/s")
    ax.set_title("nequip_no_zbl: interface velocity v_flux")
    ax.legend(fontsize=8, loc="lower right")
    save(fig, "vflux")
    TXT.append("")


def t700():
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.2), sharey=True)
    for ax, (c, pat, t) in zip(axs, (("x0", "anneal_x0_T700_r[1-6]", "GST: 6 replicas, 2 ns"),
                                     ("x1", "anneal_x1_ext4_T700_r[123]", "+1.07% C: continued to 4 ns"),
                                     ("x2p5", "anneal_x2p5_ext4_T700_r[123]", "+2.54% C: continued to 4 ns"))):
        for r in sorted(NOZ.glob(pat)):
            d = rs.load_dat(r / "anneal.dat"); t0 = rs.hold_start(r); k = d["time_ps"] >= t0
            ax.plot((d["time_ps"][k] - t0) / 1000, d["xfracGST"][k], color=CCOL[c], lw=1.0)
        ax.set_title(f"700 K, {t}"); ax.set_xlabel("hold time (ns)")
    axs[0].set_ylabel("xfracGST")
    fig.tight_layout()
    save(fig, "t700")


def main():
    calib_compare()
    ramp_compare()
    phaseA()
    curves_600()
    vflux()
    t700()
    (OUT / "metrics_compare.txt").write_text("# recryst/report/make_figures.py\n\n" + "\n".join(TXT) + "\n")
    print("wrote metrics_compare.txt")


if __name__ == "__main__":
    main()
