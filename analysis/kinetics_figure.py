"""Crystallization kinetics from the isothermal anneals (manuscript Figure 6).

Reads recryst/results/<MODEL_ID>/ (growth_table.csv: t_nuc, t50 per run; grid_<cell>_T600_clusters.txt; grains_summary.csv)
and, for nequip_no_zbl, the untracked runs recryst/runs/nequip_no_zbl/anneal_*. Writes manuscript/figures/kinetics.{png,pdf}:
  a-c  2.5% C at 600 K (r1), 15 A slab: Te atoms of each grain colored by lattice orientation (analysis/grains.py
       segmentation), other Ge/Sb/Te gray, C black
  d    crystal-like Ge/Sb/Te fraction (criterion 3.9/0.6/4) against time at 600 K, three runs per composition
  e,f  nucleation time and half-crystallization time against temperature, allegro (nequip_no_zbl); mean and sample std, only where all
       three 2 ns runs reached it. No t50 for 10% C (f, h): its end point is 0.40, not 0.65, so it does not compare
  g    interface velocity v_flux (not the largest-cluster rate, see RESULTS.md section 2). 700 K: single-grain runs, x0 r3 r4,
       x1 4 ns runs. 2.5% C at 500 K is noise (RESULTS.md) and left out
  h    t50 at 600 K, three models
  i    where C and Ge/Sb sit at the last analysed frame, 600 K, summed over the three runs
Usage: env/cgst-ana/bin/python analysis/kinetics_figure.py
"""
import csv
import gzip
import itertools
import sys
import tempfile
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glass_figure as gf  # noqa: E402  (model names, colors, shared rcParams through the report module)
import grains  # noqa: E402
import plot_grains as pgr  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
RES, RUNS, OUT = ROOT / "recryst/results", ROOT / "recryst/runs/nequip_no_zbl", ROOT / "manuscript/figures"
CELLS = {"x0": ("0% C", "#dc9dbf", "o"), "x1": ("1% C", "#cb70a4", "s"), "x2p5": ("2.5% C", "#ad4384", "^"),
         "x5": ("5% C", "#7d2364", "D"), "x10": ("10% C", "#3d0d34", "v")}
SNAP_RUN, SNAP_X, SLAB = "anneal_x2p5_T600_r1", (0.15, 0.35, 0.64), 15.0


def snap_times():
    F = pgr.load(RUNS / SNAP_RUN)[0]
    return [(F[k, 0], F[k, 1]) for k in (np.flatnonzero(F[:, 1] >= x)[0] for x in SNAP_X)]


def dump_frames(times):
    """{hold time: (L, type, pos)}; only the wanted frames are parsed"""
    run = RUNS / SNAP_RUN
    d = np.genfromtxt(run / "anneal.dat", names=True)
    dt = d["time_ps"][-1] / d["step"][-1]
    t0 = float((run / "hold_start.txt").read_text().split()[1])
    want = {round((t + t0) / dt): t for t in times}
    out = {}
    files = list(run.glob("traj.*.lammpstrj.gz"))
    assert len(files) == 1, files
    with gzip.open(files[0], "rt") as f:
        while len(out) < len(want) and f.readline():
            step = int(f.readline()); f.readline(); n = int(f.readline()); f.readline()
            box = np.array([f.readline().split() for _ in range(3)], float); f.readline()
            if step not in want:
                next(itertools.islice(f, n - 1, n)); continue
            a = np.loadtxt(itertools.islice(f, n), usecols=(1, 2, 3, 4))
            L = box[:, 1] - box[:, 0]
            out[want[step]] = (L, a[:, 0].astype(int), (a[:, 1:] - box[:, 0]) % L)
    assert len(out) == len(want), (want, list(out))
    return out


def ori_rgb(q):
    """color of a cubic orientation (x y z w): Rodrigues vector in the cubic fundamental zone, components +-(sqrt2 - 1)"""
    from scipy.spatial.transform import Rotation as R
    r = (R.from_quat(q) * R.create_group("O")).as_quat()
    r = r[np.argmax(np.abs(r[:, 3]))]
    return 0.15 + 0.75 * np.clip(r[:3] / r[3] / 0.8285 + 0.5, 0, 1)


def snapshot(L, typ, pos, path):
    from ovito.data import DataCollection, SimulationCell
    from ovito.pipeline import Pipeline, StaticSource
    from ovito.vis import TachyonRenderer, Viewport
    te = np.flatnonzero(typ == 3)
    gid, ori = grains.segment(pos[te], L)
    col, rad = np.tile([0.86, 0.86, 0.84], (len(typ), 1)), np.full(len(typ), 0.9)
    n = 0
    for g, q in ori.items():
        m = te[gid == g]
        if g >= 0 and len(m) >= grains.MIN_TE:
            col[m] = ori_rgb(q); rad[m] = 1.5; n += 1
    col[typ == 4], rad[typ == 4] = 0.05, 0.9
    k = pos[:, 2] < SLAB
    d = DataCollection()
    d.objects.append(SimulationCell(matrix=np.column_stack([np.diag([L[0], L[1], SLAB]), np.zeros(3)]), pbc=(True,) * 3))
    d.cell.vis.line_width = 0.4
    p = d.create_particles(count=int(k.sum()))
    for name, v in (("Position", pos), ("Color", col), ("Radius", rad)):
        p.create_property(name, data=v[k])
    pipe = Pipeline(source=StaticSource(data=d))
    pipe.add_to_scene()
    vp = Viewport(type=Viewport.Type.Top)
    vp.zoom_all((900, 900))
    vp.render_image(size=(900, 900), filename=str(path), background=(1, 1, 1),
                    renderer=TachyonRenderer(ambient_occlusion=False, shadows=False))
    pipe.remove_from_scene()
    return n


def table():
    out = {}
    for r in csv.DictReader(l for l in open(RES / "nequip_no_zbl/growth_table.csv") if l[0] != "#"):
        out.setdefault((r["cell"], int(r["Ta"])), []).append(r)
    assert len(out) == 25 and all(len(v) == 3 for v in out.values())
    return out


def plain(ax, ticks):
    ax.set_yticks(ticks, [f"{t:g}" for t in ticks])
    ax.yaxis.set_minor_formatter(plt.NullFormatter())


def times(ax, tab, key, ylabel):
    for c, (lab, col, mk) in CELLS.items():
        if key == "t50_ps" and c == "x10":
            continue
        T, m, s = [], [], []
        for Ta in (500, 550, 600, 650, 700):
            v = np.array([float(r[key] or "nan") for r in tab[c, Ta]])
            if np.isfinite(v).all():
                T.append(Ta); m.append(v.mean()); s.append(v.std(ddof=1))
        ax.errorbar(T, m, s, color=col, marker=mk, ms=4, lw=1.3, capsize=2)
        print(key, lab, T, np.round(m).tolist(), np.round(s).tolist())
    ax.set(yscale="log", xlabel="temperature (K)", ylabel=ylabel, xlim=(485, 715), xticks=[500, 600, 700])
    plain(ax, [30, 100, 300, 1000] if key == "t_nuc_ps" else [300, 500, 1000, 2000])


def velocity(ax):
    rows = list(csv.DictReader(l for l in open(RES / "nequip_no_zbl/grains_summary.csv") if l[0] != "#"))
    r700 = {"x0": ["anneal_x0_T700_r3", "anneal_x0_T700_r4"], "x1": [f"anneal_x1_ext4_T700_r{i}" for i in (1, 2, 3)]}
    for c in ("x0", "x1", "x2p5"):
        lab, col, mk = CELLS[c]
        p = [(int(r["Ta"]), float(r["v_flux"]), float(r["v_flux_sd"])) for r in rows
             if r["cell"] == c and int(r["Ta"]) < 700 and (c, r["Ta"]) != ("x2p5", "500")]
        if c in r700:
            v = [100 * a / b for a, b in (pgr.per_run(RUNS / r)["flux"] for r in r700[c])]
            p.append((700, np.mean(v), np.std(v, ddof=1)))
        print("v", lab, [(t, round(a, 2), round(b, 2)) for t, a, b in p])
        ax.errorbar(*np.transpose(p), color=col, marker=mk, ms=4, lw=1.3, capsize=2)
    ax.set(yscale="log", xlabel="temperature (K)", ylabel="growth velocity (m/s)", xlim=(485, 715), xticks=[500, 600, 700])
    plain(ax, [0.3, 1, 3, 10])


def models(ax):
    for m, label, col, mk, dx in gf.SERIES:
        y = []
        for c in list(CELLS)[:4]:
            v = []
            for line in open(RES / m / f"grid_{c}_T600_clusters.txt"):
                f = line.split()
                if f[0].startswith(f"anneal_{c}_T600_r"):
                    v.append(float(f[f.index("t50") + 1]))
            assert len(v) == 3, (m, c, v)
            y.append((gf.XC[c] + dx, np.mean(v), np.std(v, ddof=1)))
        print("t50 600 K", label, [round(b) for _, b, _ in y])
        y = np.array(y).T
        ax.errorbar(*y, color=col, marker=mk, ms=4, lw=1.3, capsize=2, label=label)
    ax.set(xlabel="carbon (at.%)", ylabel="half-crystallization time\nat 600 K (ps)", xlim=(-0.4, 5.6), ylim=(0, 1000), xticks=[0, 1, 2, 3, 4, 5])
    ax.legend(loc="lower right", fontsize=7)


def sites(ax):
    names, y = [], 0
    cols = ("#ad4384", "#e3b3cf", "#d5d3cb")
    for c in ("x1", "x2p5"):
        F = np.sum([pgr.load(RUNS / f"anneal_{c}_T600_r{r}")[0][-1, 4:10] for r in (1, 2, 3)], axis=0)
        for lab, n in (("Ge, Sb", F[3:]), ("C", F[:3])):
            f = 100 * n / n.sum()
            print("sites", c, lab, f.round(1).tolist())
            ax.barh([y], [f[0]], color=cols[0], height=0.7)
            ax.barh([y], [f[1]], left=f[0], color=cols[1], height=0.7)
            ax.barh([y], [f[2]], left=f[0] + f[1], color=cols[2], height=0.7)
            names.append(f"{lab}\n({CELLS[c][0]})"); y += 1
        y += 0.3
    ax.set_yticks([0, 1, 2.3, 3.3], names, fontsize=7)
    ax.invert_yaxis()
    ax.set(xlabel="share of atoms (%)", xlim=(0, 100))
    ax.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=k, label=l) for k, l in zip(cols, ("in grain", "boundary", "not in grain"))],
              ncol=3, loc="lower center", bbox_to_anchor=(0.45, 1.0), fontsize=6.5, handlelength=0.9, handletextpad=0.3, columnspacing=0.7)


def main():
    plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
                         "font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
                         "font.size": 8, "axes.grid": False, "pdf.fonttype": 42, "axes.labelcolor": gf.INK,
                         "xtick.labelsize": 7.5, "ytick.labelsize": 7.5})
    fig, axs = plt.subplots(3, 3, figsize=(7.1, 7.2), layout="constrained", height_ratios=(1.2, 1, 1))
    ts = snap_times()
    fr = dump_frames([t for t, _ in ts])
    titles = []
    with tempfile.TemporaryDirectory() as tmp:
        for i, (t, x) in enumerate(ts):
            n = snapshot(*fr[t], f"{tmp}/{i}.png")
            print("snapshot", t, x, "grains", n)
            axs[0, i].imshow(plt.imread(f"{tmp}/{i}.png")); axs[0, i].set_axis_off()
            titles.append(f"{t / 1000:.2f} ns, {100 * x:.0f}% crystal-like")
    tab = table()
    ax = axs[1, 0]
    for c, (lab, col, mk) in CELLS.items():
        for r in (1, 2, 3):
            run = RUNS / f"anneal_{c}_T600_r{r}"
            d = np.genfromtxt(run / "anneal.dat", names=True)
            t = d["time_ps"] - float((run / "hold_start.txt").read_text().split()[1])
            x, k = d["xfracGST"][t >= 0], np.ones(10) / 10
            ax.plot(np.convolve(t[t >= 0], k, "valid") / 1000, np.convolve(x, k, "valid"), color=col, lw=1.1)
    ax.set(xlabel="time at 600 K (ns)", ylabel="crystal-like fraction", xlim=(0, 2), ylim=(0, 0.7))
    times(axs[1, 1], tab, "t_nuc_ps", "nucleation time (ps)")
    times(axs[1, 2], tab, "t50_ps", "half-crystallization time (ps)")
    velocity(axs[2, 0]); models(axs[2, 1]); sites(axs[2, 2])
    for i, a in enumerate(axs.ravel()):
        a.set_title("abcdefghi"[i] + (f"  {titles[i]}" if i < 3 else ""), loc="left", fontsize=8.5, fontweight="bold", color=gf.INK,
                    x=-0.32 if i == 8 else 0)
    h = [plt.Line2D([], [], color=col, marker=mk, ms=4, lw=1.3, label=lab) for lab, col, mk in CELLS.values()]
    fig.legend(handles=h, loc="outside lower center", ncol=5, fontsize=8, title="Panels d to g", title_fontsize=7.5)
    for x in ("png", "pdf"):
        fig.savefig(OUT / f"kinetics.{x}", dpi=300)
    print("wrote kinetics")


if __name__ == "__main__":
    main()
