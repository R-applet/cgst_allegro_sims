"""Carbon clustering (manuscript Figure 4) and crystal-like order against quench rate (Figure 5) of the melt-quenched glasses.

Reads meltquench/results/<MODEL_ID>/ (mq_structure*.txt: fraction of C bonded to C; <cell>_<rate>_cclusters.dat: cluster sizes;
glass_order_q3.9_0.6_4.txt from analysis/glass_order.py: crystal-like fraction with the criterion of the anneals, not the one
logged in mq.dat) and, for the snapshots, the untracked meltquench/runs/nequip_no_zbl/<cell>_{q10,q1L}_r1/amorphous_300K.data.
Writes manuscript/figures/ (.png at 300 dpi and .pdf):
  carbon_clusters  a-f  C atoms of the whole cell seen along z, colored by the size of their C-C cluster (bonds < 1.9 A,
                        periodic): 2.5, 5, 10% C (columns) at 10 and 1 K/ps (rows), allegro, r1
                   g    share of C by cluster size, allegro (10 K/ps: mean of 3 runs; 1 K/ps: one run)
                   h    fraction of C bonded to another C against C content: three models at 10 K/ps (mean, sample std of 3),
                        allegro at 1 K/ps (one run each, from the liquids of the 10 K/ps r1 runs)
  quench_order     a    crystal-like Ge/Sb/Te fraction on cooling (one frame per 10 K, mean of 3), allegro, 0 and 10% C, r1
                   b    the same fraction at 300 K against C content, series as h
Model names are the manuscript's (allegro = nequip_no_zbl). Usage: env/cgst-ana/bin/python analysis/glass_figure.py
"""
import importlib.util
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MQ = ROOT / "meltquench"
_s = importlib.util.spec_from_file_location("mqfig", MQ / "results/nequip_no_zbl/report/make_figures.py")
mf = importlib.util.module_from_spec(_s)
_s.loader.exec_module(mf)
mf.RUNS = MQ / "runs/nequip_no_zbl"
OUT = ROOT / "manuscript/figures"
XC = {"x0": 0, "x1": 1.07, "x2p5": 2.54, "x5": 5.14, "x10": 9.96}
SERIES = (("nequip_no_zbl", "allegro", "#2a78d6", "o", -0.12), ("nequip_zbl", "allegro_zbl", "#eb6834", "s", 0),
          ("rushik_zbl_pairwise", "allegro_pw_zbl", "#1baf7a", "^", 0.12))      # colors as in Figure 3
INK, INK2 = "#191919", "#555555"
SIZE_COL = {"isolated": "#b9b7ae", "2 to 9": "#a596ee", "10 or more": "#4a2fc0"}
CELLS, RATES = (("x2p5", "2.5% C"), ("x5", "5% C"), ("x10", "10% C")), (("q10", "10 K/ps"), ("q1L", "1 K/ps"))


def table(m, name):
    """{cell: [fraction of C bonded to C per run]}"""
    out, want = {}, "q1L" if "q1L" in name else "q10"
    for line in open(MQ / "results" / m / name):
        f = line.split()
        if f and f"_{want}_r" in f[0] and "clusters" in line:
            out.setdefault(f[0].split("_")[0], []).append(float(f[-1]))
    return out


def order_rows(m, kind):
    return [l.split()[1:] for l in open(MQ / "results" / m / "glass_order_q3.9_0.6_4.txt") if l.startswith(kind + " ")]


def order_300K(m, rate):
    """{cell: [crystal-like fraction per run]}, final 50 ps"""
    out = {}
    for f in order_rows(m, "A"):
        cell, q, _ = f[0].split("_")
        if q == {"10": "q10", "1": "q1L"}[rate]:
            out.setdefault(cell, []).append(float(f[2]))
    return out


def cooling(run):
    a = np.array([[float(f[1]), float(f[2])] for f in order_rows("nequip_no_zbl", "Q") if f[0] == run])
    k = np.ones(3) / 3
    return np.convolve(a[:, 0], k, "valid"), np.convolve(a[:, 1], k, "valid")


def snapshot(run, path):
    from ovito.io import import_file
    from ovito.modifiers import (ClusterAnalysisModifier, CreateBondsModifier, DeleteSelectedModifier,
                                 ExpressionSelectionModifier, WrapPeriodicImagesModifier)
    from ovito.vis import TachyonRenderer, Viewport
    p = import_file(str(mf.RUNS / run / "amorphous_300K.data"), atom_style="atomic")
    p.modifiers.append(WrapPeriodicImagesModifier())
    p.modifiers.append(ExpressionSelectionModifier(expression="ParticleType != 4"))
    p.modifiers.append(DeleteSelectedModifier())
    b = CreateBondsModifier(cutoff=1.9)
    b.vis.width, b.vis.use_particle_colors = 0.5, True
    p.modifiers.append(b)
    p.modifiers.append(ClusterAnalysisModifier(neighbor_mode=ClusterAnalysisModifier.NeighborMode.Bonding))
    rgb = [np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]) for c in SIZE_COL.values()]
    big = {}

    def color(frame, data):
        cid = np.asarray(data.particles["Cluster"])
        n = np.bincount(cid)[cid]
        k = np.where(n == 1, 0, np.where(n < 10, 1, 2))
        data.particles_.create_property("Color", data=np.array(rgb)[k])
        data.particles_.create_property("Radius", data=np.array([0.55, 0.65, 0.75])[k])
        big.update(n=len(n), bonded=(n > 1).mean(), ge10=(n >= 10).mean(), largest=n.max())

    p.modifiers.append(color)
    p.compute()
    p.source.data.cell.vis.line_width = 0.4
    p.add_to_scene()
    vp = Viewport(type=Viewport.Type.Top)
    vp.zoom_all((900, 900))
    vp.render_image(size=(900, 900), filename=str(path), background=(1, 1, 1),
                    renderer=TachyonRenderer(ambient_occlusion=False, shadows=False))
    p.remove_from_scene()
    print(run, {k: round(float(v), 3) for k, v in big.items()})
    return big


def against_c(ax, get, cells, ylabel):
    x = [XC[c] for c in cells]
    for m, label, col, mk, dx in SERIES:
        v = get(m, "10")
        assert all(len(v[c]) == 3 for c in cells), (m, v)
        ax.errorbar(np.add(x, dx), [np.mean(v[c]) for c in cells], [np.std(v[c], ddof=1) for c in cells], color=col, marker=mk,
                    ms=4, lw=1.3, capsize=2, label=label)
        print(ylabel.replace("\n", " "), label, [f"{np.mean(v[c]):.3f}+-{np.std(v[c], ddof=1):.3f}" for c in cells])
    v = get("nequip_no_zbl", "1")
    assert all(len(v[c]) == 1 for c in cells), v
    ax.plot(x, [v[c][0] for c in cells], color=SERIES[0][2], marker="o", mfc="white", ms=4.5, lw=1.3, ls="--",
            label="allegro, 1 K/ps")
    print("   1 K/ps", [v[c][0] for c in cells])
    ax.set(xlabel="carbon (at.%)", ylabel=ylabel, xlim=(-0.5, 10.6))
    ax.set_xticks([0, 2, 4, 6, 8, 10])


def shares(cell, rate):
    """% of C isolated, in clusters of 2 to 9, of 10 or more"""
    a = np.loadtxt(MQ / f"results/nequip_no_zbl/{cell}_{rate}_cclusters.dat", comments=("#", "cluster"), usecols=(0, 1))
    n, s = a[:, 0], 100 * a[:, 1]
    assert abs(s.sum() - 100) < 0.1
    return s[n == 1].sum(), s[(n > 1) & (n < 10)].sum(), s[n >= 10].sum()


def save(fig, name):
    for x in ("png", "pdf"):
        fig.savefig(OUT / f"{name}.{x}", dpi=300)
    print("wrote", name)


def letter(ax, s):
    ax.set_title(s, loc="left", fontsize=8.5, fontweight="bold", color=INK)


def carbon_clusters():
    fig = plt.figure(figsize=(7.1, 8.2), layout="constrained")
    top, bot = fig.subfigures(2, 1, height_ratios=(1.75, 1))
    snaps, (gx, hx) = top.subplots(2, 3), bot.subplots(1, 2)
    with tempfile.TemporaryDirectory() as tmp:
        for i, (q, rate) in enumerate(RATES):
            for j, (c, lab) in enumerate(CELLS):
                ax = snaps[i, j]
                snapshot(f"{c}_{q}_r1", f"{tmp}/{c}{q}.png")
                ax.imshow(plt.imread(f"{tmp}/{c}{q}.png")); ax.set_axis_off()
                letter(ax, f"{'abcdef'[3 * i + j]}  {lab}, {rate}")
    ax = gx
    x = [0, 1, 2.5, 3.5, 5, 6]
    for k, (c, q) in enumerate((c, q) for c, _ in CELLS for q, _ in RATES):
        s, b = shares(c, q), 0
        print("shares", c, q, np.round(s, 1))
        for v, col in zip(s, SIZE_COL.values()):
            ax.bar(x[k], v, bottom=b, color=col, width=0.8, edgecolor="white", lw=0.6); b += v
    ax.set_xticks(x, ["10", "1"] * 3)
    for m, (_, lab) in zip((0.5, 3, 5.5), CELLS):
        ax.annotate(lab, (m, 0), xycoords=ax.get_xaxis_transform(), xytext=(0, -17), textcoords="offset points", ha="center",
                    va="top", fontsize=8, color=INK)
    ax.set_xlabel("quench rate (K/ps)", labelpad=17)
    ax.set(ylabel="share of C atoms (%)", ylim=(0, 100)); letter(ax, "g")
    h = [plt.Rectangle((0, 0), 1, 1, color=c, label=k) for k, c in SIZE_COL.items()]
    bot.legend(handles=h, title="C atoms in cluster (a to g)", ncol=3, loc="outside lower center", fontsize=8, title_fontsize=8)
    ax = hx
    against_c(ax, lambda m, r: table(m, "mq_structure.txt" if r == "10" else "mq_structure_q1L.txt"), ["x1", "x2p5", "x5", "x10"],
              "fraction of C bonded to C")
    ax.set_ylim(0, 1); ax.legend(loc="lower right", fontsize=7); letter(ax, "h")
    save(fig, "carbon_clusters")


def quench_order():
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.1, 2.9), layout="constrained")
    for c, col, t in (("x0", "#0e3d7e", "0% C"), ("x10", "#6aabf1", "10% C")):
        for q, ls in (("q10", "-"), ("q1L", "--")):
            T, x = cooling(f"{c}_{q}_r1")
            ax.plot(T, x, color=col, ls=ls, lw=1.4, label=f"{t}, {'10' if q == 'q10' else '1'} K/ps")
    ax.set(xlim=(1000, 300), ylim=(0, 0.25), xlabel="temperature (K)", ylabel="crystal-like fraction")
    ax.legend(loc="upper left", fontsize=7.5); letter(ax, "a")
    against_c(bx, order_300K, list(XC), "crystal-like fraction, 300 K")
    bx.set_ylim(0, 0.25); letter(bx, "b")
    bx.legend(loc="upper right", ncol=2, fontsize=7.5)
    save(fig, "quench_order")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
                         "font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
                         "font.size": 8, "axes.grid": False, "pdf.fonttype": 42, "axes.labelcolor": INK,
                         "xtick.labelsize": 7.5, "ytick.labelsize": 7.5})
    carbon_clusters()
    quench_order()


if __name__ == "__main__":
    main()
