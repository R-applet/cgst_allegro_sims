"""Figures and the number table of the melt-quench comparison report (meltquench/report/): the three potentials in
MODELS, melt-quenched with the same protocol (4x4x4 rocksalt cells, 1500 K, 100 ps hold, 10 K/ps, 3 replicas, the same
seeds), and heated from the trigonal crystal.

Reads meltquench/results/<MODEL_ID>/ (mq_summary.txt, mq_structure.txt, the per-group .dat tables, trig/) for every
model, and the carbon-site tables meltquench/runs/nequip_no_zbl/trig/<cell>_r<k>/csites.txt (analysis/trig_csites.py;
the run directories are not tracked). tests/results/<MODEL_ID>/dft_glass.txt for the glass-vs-DFT check.

Writes meltquench/report/figures/<name>.png (200 dpi, slides) and .pdf (LaTeX):
  properties_vs_C   glass density, liquid density, Tm_app, Tg against C content (mean +- sample std, 3 replicas)
  diff_vs_noz       the same four, nequip_zbl and rushik_zbl_pairwise minus nequip_no_zbl (error: the two stds in quadrature)
  density_vs_T      rho(T) on the 10 K/ps heat and quench, x0 and x10, mean of 3 replicas
  coordination      Z_Ge, Z_Sb, Z_Te, Z_C and the fraction of C bonded to C against C content
  glass_structure   S_NN(q) x0 and x10, Ge bond angles x0, C bond angles x10
  closest_approach  closest C-C, Ge-C, Te-C and Ge/Sb/Te-pair distances in the 1500 K liquid against C content
  trig              Tm_app of the rocksalt and trigonal phases per model; nequip_no_zbl against C; C sites on heating
and meltquench/report/metrics_compare.txt (every number the report and the slides quote).
Colors as phases/report (dataviz categorical slots 1-3, validated): nequip_no_zbl #2a78d6, nequip_zbl #eb6834,
rushik_zbl_pairwise #1baf7a (below 3:1 contrast, so also dash-dot and a triangle).

Usage (from the repository root): env/cgst-ana/bin/python meltquench/report/make_figures.py
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "meltquench/results"
RUNS = ROOT / "meltquench/runs"
OUT = Path(__file__).resolve().parent
FIG = OUT / "figures"
MODELS = ["nequip_no_zbl", "nequip_zbl", "rushik_zbl_pairwise"]
COLOR = dict(zip(MODELS, ["#2a78d6", "#eb6834", "#1baf7a"]))
LS = dict(zip(MODELS, ["-", "-", "-."]))
MARK = dict(zip(MODELS, ["o", "s", "^"]))
LABEL = {"nequip_no_zbl": "nequip_no_zbl (no ZBL)", "nequip_zbl": "nequip_zbl (ZBL, all pairs)",
         "rushik_zbl_pairwise": "rushik_zbl_pairwise (per-pair ZBL)"}
CELLS = ["x0", "x1", "x2p5", "x5", "x10"]
XC = {"x0": 0.0, "x1": 1.07, "x2p5": 2.54, "x5": 5.14, "x10": 9.96}           # actual at.% C (README.md)
OFF = dict(zip(MODELS, [-0.15, 0.0, 0.15]))                                     # x offset (at.% C) so error bars separate
SURF, INK, INK2, MUTED, GRID, AXIS = "#fcfcfb", "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"

plt.rcParams.update({
    "figure.facecolor": SURF, "axes.facecolor": SURF, "savefig.facecolor": SURF, "font.size": 9,
    "font.family": "DejaVu Sans", "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "axes.titlecolor": INK,
    "axes.titlesize": 10, "axes.titleweight": "bold", "axes.titlelocation": "left", "xtick.color": MUTED,
    "ytick.color": MUTED, "xtick.labelcolor": INK2, "ytick.labelcolor": INK2, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.spines.top": False, "axes.spines.right": False, "axes.axisbelow": True,
    "lines.linewidth": 1.4, "legend.frameon": False, "legend.labelcolor": INK2})


# ---------------------------------------------------------------- data
def table(path):
    """Header line (first non-# line) + rows of a results .dat file -> dict of columns (stage kept as str)."""
    lines = [l.split() for l in Path(path).read_text().splitlines() if l.strip() and not l.startswith("#")]
    head, rows = lines[0], lines[1:]
    cols = {}
    for k, h in enumerate(head):
        vals = [r[k] for r in rows]
        try:
            cols[h] = np.array([float(v) for v in vals])
        except ValueError:
            cols[h] = np.array(vals)
    return cols


def summary(path, pattern=r"(x\w+_q10)"):
    """mq_summary.txt: ({group: {key: (mean, std)}}, {run: {pair: (liquid, glass)}})."""
    txt = Path(path).read_text().splitlines()
    keys = txt[0].split()[1:]
    groups, pairs, pk = {}, {}, None
    for i, l in enumerate(txt):
        m = re.match(pattern + r"\s+n=\d+\s+(.*)", l)
        if m:
            groups[m[1]] = {k: (float(a), float(b)) for k, a, b in zip(keys, m[2].split(), txt[i + 1].split())}
        if l.startswith("run") and "Ge-Ge" in l:
            pk = l.split()[1:]
        elif pk and re.match(r"x\w+_r\d+\s", l):
            f = l.split()
            pairs[f[0]] = {p: tuple(float(v) for v in s.split("/")) for p, s in zip(pk, f[1:])}
        elif pk and not l.strip():
            pk = None
    return groups, pairs


def structure(path):
    """mq_structure.txt per-run rows -> {group: {key: (mean, std)}} for Z_* and the C-C fraction."""
    per = {}
    for l in Path(path).read_text().splitlines():
        m = re.match(r"(x\w+_q10)_r\d+\s+frames\s+\d+\s+(.*)", l)
        if not m:
            continue
        d = dict(re.findall(r"(Z_\w+) ([\d.]+)", m[2]))
        c = re.search(r"clusters \(size > 1\) ([\d.]+)", m[2])
        if c:
            d["CC"] = c[1]
        for k, v in d.items():
            per.setdefault(m[1], {}).setdefault(k, []).append(float(v))
    return {g: {k: (np.mean(v), np.std(v, ddof=1)) for k, v in d.items()} for g, d in per.items()}


def trig_tm(m):
    """trigonal Tm_app per cell: (mean, std, [per run])"""
    p = RES / m / "trig/mq_summary.txt"
    out = {}
    for l in p.read_text().split("\n\n")[0].splitlines():          # the first block: one row per run
        f = l.split()
        if f and re.match(r"x\w+_r\d+$", f[0]):
            out.setdefault(f[0].rsplit("_", 1)[0], []).append(float(f[1]))
    return {c: (np.mean(v), np.std(v, ddof=1), v) for c, v in out.items()}


def dft_glass(m):
    t = (ROOT / "tests/results" / m / "dft_glass.txt").read_text()
    a = re.search(r"density ([+-][\d.]+)%, max \|dZ\| ([\d.]+)", t)
    return float(a[1]), float(a[2]), re.search(r"VERDICT: (\w+)", t)[1]


def load():
    D = {}
    for m in MODELS:
        g, p = summary(RES / m / "mq_summary.txt")
        D[m] = dict(g=g, pairs=p, s=structure(RES / m / "mq_structure.txt"), trig=trig_tm(m), dft=dft_glass(m))
    return D


# ---------------------------------------------------------------- figures
def save(fig, name):
    FIG.mkdir(exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(FIG / f"{name}.{ext}", dpi=200, bbox_inches="tight")
    plt.close(fig)
    print(f"wrote figures/{name}.png/.pdf")


def legend_below(fig, extra=(), y=-0.03):
    h = [plt.Line2D([], [], color=COLOR[m], ls=LS[m], marker=MARK[m], ms=5, label=LABEL[m]) for m in MODELS]
    fig.legend(handles=h + list(extra), loc="lower center", ncol=len(h) + len(extra), bbox_to_anchor=(0.5, y))


def vs_c(ax, D, get, cells=CELLS, diff=False):
    for m in MODELS:
        if diff and m == MODELS[0]:
            continue
        x, y, e = [], [], []
        for c in cells:
            v = get(D[m], c)
            if v is None:
                continue
            if diff:
                r = get(D[MODELS[0]], c)
                v = (v[0] - r[0], np.hypot(v[1], r[1]))
            x.append(XC[c] + OFF[m]); y.append(v[0]); e.append(v[1])
        ax.errorbar(x, y, yerr=e, color=COLOR[m], ls=LS[m], marker=MARK[m], ms=5, capsize=2.5, lw=1.3)
    ax.set_xlabel("C content (at.%)")
    if diff:
        ax.axhline(0, color=COLOR[MODELS[0]], lw=1)


def G(key, scale=1.0):
    return lambda d, c: (d["g"][f"{c}_q10"][key][0] * scale, d["g"][f"{c}_q10"][key][1] * scale)


def properties_vs_C(D, diff=False):
    fig, axs = plt.subplots(1, 4, figsize=(12, 3.2))
    spec = [("rho_a", "Glass density, 300 K", "g/cm³"), ("rho_l", "Liquid density, 1500 K", "g/cm³"),
            ("Tm_app", "Apparent melting point", "K"), ("Tg", "Glass transition (bilinear fit)", "K")]
    for ax, (k, t, u) in zip(axs, spec):
        vs_c(ax, D, G(k), diff=diff)
        ax.set_title(t); ax.set_ylabel(("difference from nequip_no_zbl, " if diff else "") + u)
    fig.suptitle("Difference from nequip_no_zbl (line at 0); error: the two replica stds in quadrature" if diff else
                 "4×4×4 rocksalt cells, 10 K/ps: mean ± sample std of 3 replicas", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout(w_pad=1.8)
    legend_below(fig, y=-0.08)
    save(fig, "diff_vs_noz" if diff else "properties_vs_C")


def density_vs_T(D):
    fig, axs = plt.subplots(1, 2, figsize=(10, 3.6), sharey=True)
    for ax, c, t in zip(axs, ("x0", "x10"), ("0% C (GST)", "9.96% C")):
        for m in MODELS:
            d = table(RES / m / f"{c}_q10_curves.dat")
            for stage, lw in (("heat", 1.4), ("quench", 1.0)):
                k = d["stage"] == stage
                ax.plot(d["T_K"][k], d["rho_mean"][k], color=COLOR[m], ls=LS[m], lw=lw)
        ax.set_title(f"{t}: heat, then quench (thinner), 10 K/ps"); ax.set_xlabel("temperature (K)")
    axs[0].set_ylabel("density (g/cm³)")
    fig.tight_layout()
    legend_below(fig, y=-0.08)
    save(fig, "density_vs_T")


def S(key):
    return lambda d, c: d["s"].get(f"{c}_q10", {}).get(key)


def coordination(D):
    fig, axs = plt.subplots(1, 5, figsize=(13, 3.0))
    for ax, (k, t) in zip(axs, (("Z_Ge", "Ge"), ("Z_Sb", "Sb"), ("Z_Te", "Te"), ("Z_C", "C"), ("CC", "C bonded to C"))):
        vs_c(ax, D, S(k), cells=CELLS if k in ("Z_Ge", "Z_Sb", "Z_Te") else CELLS[1:])
        ax.set_title(t); ax.set_ylabel("fraction of C" if k == "CC" else "coordination")
    fig.suptitle("Glass at 300 K (fixed bond cutoffs), mean ± sample std of 3 replicas", x=0.01, ha="left", fontweight="bold")
    fig.tight_layout(w_pad=1.4)
    legend_below(fig, y=-0.1)
    save(fig, "coordination")


def glass_structure(D):
    fig, axs = plt.subplots(1, 4, figsize=(13, 3.0))
    for m in MODELS:
        for ax, c in zip(axs[:2], ("x0", "x10")):
            d = table(RES / m / f"{c}_q10_sq.dat")
            ax.plot(d["q_invA"], d["SNN_mean"], color=COLOR[m], ls=LS[m])
        d = table(RES / m / "x0_q10_angles.dat")
        axs[2].plot(d["angle_deg"], d["Ge_mean"], color=COLOR[m], ls=LS[m])
        d = table(RES / m / "x10_q10_angles.dat")
        axs[3].plot(d["angle_deg"], d["C_mean"], color=COLOR[m], ls=LS[m])
    for ax, t in zip(axs, ("S_NN(q), 0% C", "S_NN(q), 9.96% C", "Ge bond angles, 0% C", "C bond angles, 9.96% C")):
        ax.set_title(t)
    for ax in axs[:2]:
        ax.set_xlabel("q (Å⁻¹)"); ax.set_xlim(0.5, 12)
    for ax in axs[2:]:
        ax.set_xlabel("angle (°)"); ax.set_xlim(40, 180)
    axs[0].set_ylabel("S_NN(q)"); axs[2].set_ylabel("distribution (1/°)")
    fig.tight_layout(w_pad=1.4)
    legend_below(fig, y=-0.1)
    save(fig, "glass_structure")


def rmin(d, c, pair, phase=0):
    v = [d["pairs"][r][pair][phase] for r in d["pairs"] if r.startswith(f"{c}_q10_r")]
    v = [x for x in v if np.isfinite(x)]
    return (np.mean(v), np.std(v, ddof=1)) if v else None


def closest_approach(D):
    fig, axs = plt.subplots(1, 4, figsize=(12, 3.0))
    for ax, p in zip(axs, ("C-C", "Ge-C", "Te-C")):
        vs_c(ax, D, lambda d, c, p=p: rmin(d, c, p), cells=CELLS[1:])
        ax.set_title(f"closest {p.replace('-', '–')}"); ax.set_ylabel("Å")
    vs_c(axs[3], D, lambda d, c: min((rmin(d, c, p) for p in ("Ge-Ge", "Ge-Sb", "Ge-Te", "Sb-Sb", "Sb-Te", "Te-Te")),
                                     key=lambda v: v[0]))
    axs[3].set_title("closest Ge/Sb/Te pair"); axs[3].set_ylabel("Å")
    fig.suptitle("Closest approach in the 1500 K liquid (hold), mean ± sample std of the 3 replicas' minima", x=0.01, ha="left",
                 fontweight="bold")
    fig.tight_layout(w_pad=1.6)
    legend_below(fig, y=-0.1)
    save(fig, "closest_approach")


def csites():
    """{cell: (T grid, SbTe3 fraction mean, M3Te fraction mean)} over the nequip_no_zbl trigonal heats"""
    out = {}
    for c in ("x1", "x2p5"):
        fs = sorted((RUNS / "nequip_no_zbl/trig").glob(f"{c}_r*/csites.txt"))
        if not fs:
            continue
        Tg = np.arange(300, 1301, 10)
        sb, m3 = [], []
        for f in fs:
            a = np.loadtxt(f)
            n = a[0, 2:].sum()
            h = a[:, 0] >= 20                                        # the heat (after 20 ps at 300 K)
            sb.append(np.interp(Tg, a[h, 1], a[h, 2] / n)); m3.append(np.interp(Tg, a[h, 1], a[h, 3] / n))
        out[c] = (Tg, np.mean(sb, 0), np.mean(m3, 0))
    return out


def trig(D):
    fig, axs = plt.subplots(1, 3, figsize=(12.5, 3.4))
    ax = axs[0]
    for i, m in enumerate(MODELS):
        rs, tr = D[m]["g"]["x0_q10"]["Tm_app"], D[m]["trig"]["x0"]
        for j, (v, e) in enumerate((rs, tr[:2])):
            ax.bar(j + (i - 1) * 0.26, v, 0.24, yerr=e, color=COLOR[m], capsize=2, edgecolor=SURF,
                   hatch="///" if m == MODELS[2] else None)
    ax.set_xticks([0, 1], ["rocksalt", "trigonal"]); ax.set_ylim(1000, 1350); ax.set_ylabel("Tm_app (K)")
    ax.set_title("GST: apparent melting point, 10 K/ps"); ax.grid(axis="x", visible=False)
    ax = axs[1]
    m = MODELS[0]
    cs = [c for c in ("x0", "x1", "x2p5")]
    ax.errorbar([XC[c] for c in cs], [D[m]["g"][f"{c}_q10"]["Tm_app"][0] for c in cs],
                yerr=[D[m]["g"][f"{c}_q10"]["Tm_app"][1] for c in cs], color=COLOR[m], marker="o", capsize=2.5, label="rocksalt")
    ax.errorbar([XC[c] for c in cs], [D[m]["trig"][c][0] for c in cs], yerr=[D[m]["trig"][c][1] for c in cs],
                color=COLOR[m], marker="D", ls="--", capsize=2.5, mfc=SURF, label="trigonal (C at SbTe3 at start)")
    ax.set_xlabel("C content (at.%)"); ax.set_ylabel("Tm_app (K)"); ax.set_title("nequip_no_zbl: Tm_app against C")
    ax.legend(fontsize=8, loc="center left")
    ax = axs[2]
    cc = csites()
    for c, ls in (("x1", "-"), ("x2p5", "--")):
        if c in cc:
            T, sb, m3 = cc[c]
            ax.plot(T, sb, color=COLOR[m], ls=ls, label=f"{XC[c]:g}% C at SbTe3")
            ax.plot(T, m3, color=INK2, ls=ls, label=f"{XC[c]:g}% C at M3Te")
    ax.set_xlabel("temperature on the heat (K)"); ax.set_ylabel("fraction of C"); ax.set_ylim(0, 1)
    ax.set_title("nequip_no_zbl trigonal: where the C sits"); ax.legend(fontsize=8)
    fig.tight_layout(w_pad=2.0)
    legend_below(fig, y=-0.08)
    save(fig, "trig")


# ---------------------------------------------------------------- numbers
def write_table(D):
    L = ["# meltquench/report/make_figures.py: mean +- sample std over 3 replicas per model (10 K/ps, 4x4x4 rocksalt)",
         "# columns: " + "   ".join(MODELS), ""]
    f = lambda v, p=3: f"{v[0]:.{p}f} +- {v[1]:.{p}f}" if v is not None else "-"
    for c in CELLS:
        L.append(f"{c} ({XC[c]:g}% C)")
        for k, p in (("rho_l", 3), ("rho_a", 3), ("Tm_app", 0), ("Tg", 0), ("xfracGST_a", 3)):
            L.append(f"  {k:12s}" + "".join(f"{f(D[m]['g'][f'{c}_q10'][k], p):>22s}" for m in MODELS))
        for k in ("Z_Ge", "Z_Sb", "Z_Te", "Z_C", "CC"):
            L.append(f"  {k:12s}" + "".join(f"{f(S(k)(D[m], c), 3):>22s}" for m in MODELS))
        for p in ("C-C", "Ge-C", "Te-C"):
            L.append(f"  rmin_l {p:5s}" + "".join(f"{f(rmin(D[m], c, p), 2):>22s}" for m in MODELS))
        L.append("")
    L.append("trigonal Tm_app (K): per run; mean +- std")
    for m in MODELS:
        for c, (a, s, v) in D[m]["trig"].items():
            L.append(f"  {m:22s} {c:5s} " + " / ".join(f"{x:.0f}" for x in v) + f";  {a:.0f} +- {s:.1f}")
    L.append("")
    L.append("glass vs DFT (tests/dft_glass, x0 r1): density difference %, largest |dZ|, verdict")
    for m in MODELS:
        L.append(f"  {m:22s} {D[m]['dft'][0]:+.2f}%  {D[m]['dft'][1]:.2f}  {D[m]['dft'][2]}")
    cc = csites()
    if cc:
        L.append("")
        L.append("nequip_no_zbl trigonal: fraction of C at SbTe3 / M3Te on the heat (mean of 3 replicas)")
        for c, (T, sb, m3) in cc.items():
            L.append(f"  {c:5s} " + "  ".join(f"{t:.0f} K {s:.2f}/{q:.2f}" for t, s, q in zip(T, sb, m3) if t in (300, 600, 900, 1200)))
    (OUT / "metrics_compare.txt").write_text("\n".join(L) + "\n")
    print("wrote metrics_compare.txt")


def main():
    D = load()
    properties_vs_C(D)
    properties_vs_C(D, diff=True)
    density_vs_T(D)
    coordination(D)
    glass_structure(D)
    closest_approach(D)
    trig(D)
    write_table(D)


if __name__ == "__main__":
    main()
