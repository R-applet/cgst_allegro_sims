"""RDF, ADF and VDOS of the three potentials against DFT-MD at 300 K (manuscript Figure 3 and its all-phase version).

Uses the loading, averaging and metrics of phases/report/make_figures.py and analysis/phases_compare.py, so curves and
numbers equal those of phases/results/. Needs this checkout's phases/runs/ (not tracked). Writes, png (300 dpi) and pdf:
  manuscript/figures/phases_dft       amorphous GST, amorphous + 10% C, cubic GST, hexagonal GST
  manuscript/figures/phases_dft_all   all 8 DFT cells (supplement)
Columns: total g(r); bond-angle distribution; total VDOS (normalized over 0-60 THz, shown to 10 THz). Lines are means
over 3 seeds, DFT dashed. Model names are the manuscript's.

Usage: env/cgst-ana/bin/python analysis/phases_figure.py
"""
import importlib.util
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("phfig", ROOT / "phases/report/make_figures.py")
ph = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ph)                        # sets its rcParams; its __main__ block does not run
pc = ph.pc
OUT = ROOT / "manuscript/figures"
NAMES = {"nequip_no_zbl": "allegro", "nequip_zbl": "allegro_zbl", "rushik_zbl_pairwise": "allegro_pw_zbl"}
PHASE = {"am_gst": "Amorphous GST", "am_c1": "Amorphous, 1.4% C", "am_c5": "Amorphous, 5.3% C",
         "am_c10": "Amorphous, 10% C", "cub_gst": "Cubic GST", "cub_c1": "Cubic, 1.4% C",
         "hex_gst": "Hexagonal GST", "hex_c1": "Hexagonal, 1.4% C"}
WIDTH = {"nequip_no_zbl": 2.0, "nequip_zbl": 1.4, "rushik_zbl_pairwise": 1.2}   # overlapping lines stay visible
#        data index, column, DFT key, normalize, x range, x label, y label
COLS = ((0, 1, "rdf", False, (1.5, 6), "r (Å)", "g(r)"),
        (1, 1, "adf", False, (40, 180), "angle (°)", "Bond angles (1/°)"),
        (2, 1, "dos", True, (0, 10), "frequency (THz)", "VDOS (1/THz)"))


def figure(D, phases, name, height):
    plt.rcParams.update({"figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
                         "font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
                         "font.size": 8, "axes.grid": False, "pdf.fonttype": 42, "xtick.labelsize": 7.5,
                         "ytick.labelsize": 7.5})
    fig, axs = plt.subplots(len(phases), 3, figsize=(7.1, height), sharex="col", layout="constrained")
    for i, p in enumerate(phases):
        dft = pc.load_dft(p)
        for j, (k, col, key, norm, xlim, xl, yl) in enumerate(COLS):
            ax, f, top = axs[i, j], (pc.unit if norm else None), 0
            for m in ph.MODELS:
                x, y = ph.mean_curve(D[m][p], k, col, f)
                ax.plot(x, y, color=ph.COLOR[m], ls=ph.LS[m], lw=WIDTH[m])
                top = max(top, y[(x >= xlim[0]) & (x <= xlim[1])].max())
            x, y = dft[key][:, 0], dft[key][:, 1]
            if key == "adf":
                y = y / (y.sum() * 180.0 / len(y))
            y = f(x, y) if f else y
            ax.plot(x, y, "--", color=ph.INK, lw=1.0)
            top = max(top, y[(x >= xlim[0]) & (x <= xlim[1])].max())
            ax.set(xlim=xlim, ylim=(0, 1.08 * top), ylabel=yl)
            ax.yaxis.set_major_locator(plt.MaxNLocator(4))
            if i == len(phases) - 1:
                ax.set_xlabel(xl)
        axs[i, 0].set_title(f"{'abcdefgh'[i]}  {PHASE[p]}", loc="left", fontsize=8.5, fontweight="bold", color=ph.INK)
    h = [plt.Line2D([], [], color=ph.COLOR[m], ls=ph.LS[m], lw=WIDTH[m], label=NAMES[m]) for m in ph.MODELS]
    h.append(plt.Line2D([], [], color=ph.INK, ls="--", lw=1.0, label="DFT"))
    fig.legend(handles=h, loc="outside lower center", ncol=4)
    for x in ("png", "pdf"):
        fig.savefig(OUT / f"{name}.{x}", dpi=300)
    print("wrote", name)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    D = {m: ph.load_model(m) for m in ph.MODELS}
    figure(D, ["am_gst", "am_c10", "cub_gst", "hex_gst"], "phases_dft", 6.4)
    figure(D, list(pc.PHASES), "phases_dft_all", 9.6)
