"""Training data and dimer curves (manuscript Figure 1, and all ten pairs for the supplement).

Reads training/data/cgst_train_paw.xyz.xz (training + validation structures) and dimers_atoms_nsp_Eform.xyz (the non-spin-polarized
DFT dimers and atoms, part of that set), and the model scans cascades/runs/<MODEL_ID>/dimer/dimer_<A>-<B>.dat
(cascades/short_range/submit.sh; untracked). Writes manuscript/figures/:
  training_dimers.png, .pdf   a    structures by composition
                              b-d  dimer energy near the bond, DFT points and the three models
                              e-g  the same pairs at short range, log scale, with bare ZBL
  dimers_all.png, .pdf        both views for all ten pairs
  dimers.txt                  per pair and model: RMSE against the DFT dimers, energy at short distances, ZBL ratio, attraction (WELL)
Energies are relative to two isolated atoms: DFT dimer minus the DFT atoms; model minus its last point (5.99 A, at the 6 A cutoff).
Gray band: closer than the shortest DFT dimer of the pair. Usage: env/cgst-ana/bin/python analysis/training_figure.py
"""
import collections
import lzma
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import glass_figure as gf  # noqa: E402  (model names, colors, save)
from cascade_dimer import Z, zbl  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA, RUNS = ROOT / "training/data", ROOT / "cascades/runs"
MAIN = ("C-C", "Ge-C", "Ge-Te")
PAIRS = ("C-C", "Ge-C", "Sb-C", "Te-C", "Ge-Ge", "Ge-Sb", "Ge-Te", "Sb-Sb", "Sb-Te", "Te-Te")
STYLE = {"allegro": dict(lw=2.4, ls="-"), "allegro_zbl": dict(lw=1.5, ls="-"), "allegro_pw_zbl": dict(lw=1.4, ls="-.")}
SHORT = (0.3, 0.5, 0.75, 1.0)


def composition():
    """{label: number of structures}"""
    n = collections.Counter()
    with lzma.open(DATA / "cgst_train_paw.xyz.xz", "rt") as f:
        for line in f:
            k = int(line); f.readline()
            c = collections.Counter(f.readline().split(None, 1)[0] for _ in range(k))
            if k <= 2:
                n["atoms and dimers"] += 1
            elif all(c[e] for e in ("Ge", "Sb", "Te")):
                x = 100 * c["C"] / k
                n["1 to 1.4" if 0.5 < x < 2 else f"{x:.0f}"] += 1
            else:
                n["elements, binaries"] += 1
    return n


def dft():
    """{pair: (r, E)}, eV relative to the two isolated atoms"""
    atoms, out = {}, {}
    with open(DATA / "dimers_atoms_nsp_Eform.xyz") as f:
        for line in f:
            h = f.readline()
            x = [f.readline().split() for _ in range(int(line))]
            e = float(h.split("free_energy=")[1].split()[0])
            if len(x) == 1:
                atoms[x[0][0]] = e
            else:
                r = np.linalg.norm(np.subtract(*[np.array(a[1:4], float) for a in x]))
                out.setdefault(h.split("config_type=Dimer_")[1].split("_")[0], []).append((r, e, x[0][0], x[1][0]))
    return {p: np.array(sorted((r, e - atoms[a] - atoms[b]) for r, e, a, b in v)).T for p, v in out.items()}


def model(m, pair):
    a, b = pair.split("-")
    d = RUNS / m / "dimer"
    x = np.loadtxt(next(f for f in (d / f"dimer_{a}-{b}.dat", d / f"dimer_{b}-{a}.dat") if f.exists()))
    assert len(x) == 580 and np.isfinite(x).all(), (m, pair, len(x))
    return x[:, 0], x[:, 1] - x[-1, 1]


def panel(ax, pair, D, short):
    r, e = D[pair]
    ax.axvspan(0, r[0], color="#efeee9", lw=0, zorder=0)
    for m, label, col, _, _ in gf.SERIES:
        x, y = model(m, pair)
        ax.plot(x, np.where(y > 0, y, np.nan) if short else y, color=col, zorder=3, **STYLE[label])
    if short:
        x = np.linspace(0.2, 2.2, 400)
        ax.plot(x, zbl(x, *(Z[k] for k in pair.split("-"))), color=gf.INK, lw=1, ls=":", zorder=4)
        ax.plot(r[e > 0], e[e > 0], "o", ms=3, mfc="white", mec=gf.INK, mew=0.8, zorder=5)
        ax.set(yscale="log", xlim=(0.2, 1.8), ylim=(1, 3e4), xlabel="distance (Å)")
    else:
        ax.plot(r, e, "o", ms=2.8, mfc="white", mec=gf.INK, mew=0.7, zorder=5)
        ax.axhline(0, color="#c9c7bf", lw=0.7, zorder=1)
        lo = e.min()
        ax.set(xlim=(0.7 * r[0], 6), ylim=(1.35 * lo, -1.35 * lo), xlabel="distance (Å)")


def handles():
    h = [plt.Line2D([], [], ls="", marker="o", ms=4, mfc="white", mec=gf.INK, label="DFT")]
    h += [plt.Line2D([], [], color=c, label=n, **STYLE[n]) for _, n, c, _, _ in gf.SERIES]
    return h + [plt.Line2D([], [], color=gf.INK, lw=1, ls=":", label="ZBL"),
                plt.Rectangle((0, 0), 1, 1, color="#e4e2da", label="no DFT data")]


def table(D):
    L = ["# analysis/training_figure.py; dimers, eV relative to isolated atoms; RMSE over the DFT dimers (r >= r_min), and within r <= 5 A below 5 eV;",
         f"# E_model / E_ZBL at {', '.join(map(str, SHORT))} A; WELL: E rises with r by > 1 eV below r_min (attraction without DFT data)"]
    for p in PAIRS:
        r, e = D[p]
        L.append(f"\n{p}  r_min {r[0]:.2f} A, {len(r)} DFT points, DFT minimum {e.min():.2f} eV at {r[e.argmin()]:.2f} A")
        for m, label, *_ in gf.SERIES:
            x, y = model(m, p)
            d = np.interp(r, x, y) - e
            k = e < 5
            s = x <= r[0]
            rise = np.maximum.accumulate((y[s])[::-1])[::-1] - y[s]          # how much higher E gets further out
            i = rise.argmax()
            q = [np.interp(v, x, y) / zbl(v, *(Z[a] for a in p.split("-"))) for v in SHORT]
            L.append(f"  {label:15s} RMSE {np.sqrt((d ** 2).mean()):6.3f} eV, below 5 eV {np.sqrt((d[k] ** 2).mean()):6.3f}   E/ZBL "
                     + " ".join(f"{v:7.3f}" for v in q) + (f"   WELL {rise[i]:.1f} eV deep at {x[s][i]:.2f} A" if rise[i] > 1 else ""))
    (gf.OUT / "dimers.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def main():
    plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
                         "font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
                         "font.size": 8, "axes.grid": False, "pdf.fonttype": 42, "axes.labelcolor": gf.INK,
                         "xtick.labelsize": 7.5, "ytick.labelsize": 7.5})
    D = dft()
    assert set(D) == set(PAIRS), set(D)
    table(D)
    n = composition()
    print(dict(n), sum(n.values()))
    fig = plt.figure(figsize=(7.1, 6.9), layout="constrained")
    top, bot = fig.subfigures(2, 1, height_ratios=(1, 2.5))
    ax = top.subplots()
    gst = ["0", "1 to 1.4", "5", "10", "14", "18"]
    names = gst + ["elements, binaries", "atoms and dimers"]
    assert set(n) == set(names), n
    x = list(range(6)) + [6.6, 7.6]
    ax.bar(x, [n[k] for k in names], width=0.75, color=["#2a78d6"] * 6 + ["#b9b7ae"] * 2)
    for i, k in zip(x, names):
        ax.text(i, n[k] + 90, f"{n[k]:,}", ha="center", fontsize=7.5, color=gf.INK2)
    ax.set_xticks(x, gst + ["elements,\nbinaries", "atoms,\ndimers"])
    ax.set(ylabel="DFT structures", ylim=(0, 1.12 * max(n.values())))
    ax.annotate("carbon in GST (at.%)", (2.5, 0), xycoords=ax.get_xaxis_transform(), xytext=(0, -18), textcoords="offset points",
                ha="center", va="top", color=gf.INK)
    gf.letter(ax, "a")
    axs = bot.subplots(2, 3)
    for j, p in enumerate(MAIN):
        for i in (0, 1):
            panel(axs[i, j], p, D, bool(i))
            gf.letter(axs[i, j], f"{'bcdefg'[3 * i + j]}  {p.replace('-', '–')}")
    axs[0, 0].set_ylabel("energy (eV)"); axs[1, 0].set_ylabel("energy (eV, log scale)")
    bot.legend(handles=handles(), loc="outside lower center", ncol=6, fontsize=7.5, columnspacing=1.2, handletextpad=0.5)
    gf.save(fig, "training_dimers")
    fig, axs = plt.subplots(5, 4, figsize=(7.1, 9.2), layout="constrained")
    for k, p in enumerate(PAIRS):
        for i in (0, 1):
            ax = axs[k % 5, 2 * (k // 5) + i]
            panel(ax, p, D, bool(i))
            if i == 0:
                gf.letter(ax, f"{'abcdefghij'[k]}  {p.replace('-', '–')}"); ax.set_ylabel("energy (eV)")
            if k % 5 < 4:
                ax.set_xlabel("")
    fig.legend(handles=handles(), loc="outside lower center", ncol=6, fontsize=7.5)
    gf.save(fig, "dimers_all")


if __name__ == "__main__":
    main()
