"""Energy and force parity of the three potentials against DFT on the held-out test set (manuscript Figure 2).

Reads tests/ef_parity/<MODEL_ID>.npz (tests/ef_parity/submit.sh). Writes manuscript/figures/parity.png (300 dpi) and
.pdf, and manuscript/figures/parity_errors.txt: RMSE and MAE overall, of the forces by element, and by carbon content.
Panels are 2D histograms (every frame, every force component; log color scale). Model names are the manuscript's.

Usage: env/cgst-ana/bin/python analysis/parity_figure.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap, LogNorm

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "manuscript/figures"
MODELS = {"nequip_no_zbl": "allegro", "nequip_zbl": "allegro_zbl", "rushik_zbl_pairwise": "allegro_pw_zbl"}
ELEMENTS = {"Ge": 32, "Sb": 51, "Te": 52, "C": 6}
INK, INK2, GRID, AXIS = "#191919", "#555555", "#e7e7e7", "#c2c2c2"
CMAP = LinearSegmentedColormap.from_list("blue", ["#9dc8f7", "#519ced", "#2370cd", "#0e3d7e", "#071f40"])
plt.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["Arial", "Liberation Sans", "DejaVu Sans"],
                     "font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "pdf.fonttype": 42})

rmse = lambda d: float(np.sqrt((d ** 2).mean()))
mae = lambda d: float(np.abs(d).mean())


def limits(pairs, pad=0.03):
    lo, hi = min(p.min() for q in pairs for p in q), max(p.max() for q in pairs for p in q)
    return lo - pad * (hi - lo), hi + pad * (hi - lo)


def panel(ax, x, y, lim, bins, norm):
    e = np.linspace(*lim, bins + 1)
    h, _, _ = np.histogram2d(x, y, bins=(e, e))
    assert h.sum() == len(x), "points outside the panel"
    ax.plot(lim, lim, color=INK2, lw=0.7, zorder=1)
    im = ax.pcolormesh(e, e, np.ma.masked_equal(h.T, 0), cmap=CMAP, norm=norm, zorder=2, rasterized=True)
    ax.set(xlim=lim, ylim=lim, aspect="equal")
    return im


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = {m: dict(np.load(ROOT / f"tests/ef_parity/{m}.npz")) for m in MODELS}
    ref = data["nequip_no_zbl"]
    for d in data.values():                                 # the same frames and labels for every model
        assert np.array_equal(d["Z"], ref["Z"]) and np.array_equal(d["e_dft"], ref["e_dft"])
        assert np.array_equal(d["f_dft"], ref["f_dft"])
    E = {m: (d["e_dft"], d["e_model"]) for m, d in data.items()}
    F = {m: (d["f_dft"].ravel(), d["f_model"].ravel()) for m, d in data.items()}
    fig, axs = plt.subplots(2, 3, figsize=(7.1, 4.9), layout="constrained")
    for i, (D, name, unit, bins, scale, u2) in enumerate(((E, "energy", "eV/atom", 90, 1e3, "meV/atom"),
                                                          (F, "force", "eV/Å", 160, 1, "eV/Å"))):
        lim = limits(D.values())
        e = np.linspace(*lim, bins + 1)
        norm = LogNorm(1, max(np.histogram2d(*D[m], bins=(e, e))[0].max() for m in D))
        for j, (m, label) in enumerate(MODELS.items()):
            ax = axs[i, j]
            im = panel(ax, *D[m], lim, bins, norm)
            d = (D[m][1] - D[m][0]) * scale
            f = "{:.1f}" if scale > 1 else "{:.3f}"
            ax.text(0.04, 0.96, f"RMSE {f.format(rmse(d))}\nMAE {f.format(mae(d))}\n{u2}", transform=ax.transAxes, va="top",
                    fontsize=8, color=INK)
            ax.set_xlabel(f"DFT {name} ({unit})")
            ax.set_title(f"{'abcdef'[3 * i + j]}  {label}", loc="left", fontsize=9.5, fontweight="bold", color=INK)
            ax.set_yticks(ax.get_xticks()); ax.set(xlim=lim, ylim=lim)
        axs[i, 0].set_ylabel(f"Model {name} ({unit})")
        cb = fig.colorbar(im, ax=axs[i], shrink=0.85, pad=0.02)
        cb.set_label("structures per bin" if i == 0 else "components per bin"); cb.outline.set_visible(False)
    for x in ("png", "pdf"):
        fig.savefig(OUT / f"parity.{x}", dpi=300)

    lines = [f"# analysis/parity_figure.py; {len(ref['e_dft'])} test frames, {len(ref['Z'])} atoms; "
             "E in meV/atom, F in eV/A (per component)"]
    for m, label in MODELS.items():
        d = data[m]; de = 1e3 * (d["e_model"] - d["e_dft"]); df = d["f_model"] - d["f_dft"]
        lines += [f"\n{label} ({m})", f"  all        n {len(de):5d}  E RMSE {rmse(de):6.2f} MAE {mae(de):6.2f}   "
                  f"F RMSE {rmse(df):.4f} MAE {mae(df):.4f}   largest |dE| {np.abs(de).max():.1f}, |dF| {np.abs(df).max():.2f}"]
        for el, z in ELEMENTS.items():
            s = d["Z"] == z
            lines.append(f"  {el:2s} atoms   n {s.sum():6d}  F RMSE {rmse(df[s]):.4f} MAE {mae(df[s]):.4f}   "
                         f"RMS DFT force {rmse(d['f_dft'][s]):.3f}")
        x = 100 * d["nC"] / d["natoms"]
        for lo, hi, t in ((-1, 0, "0% C"), (0, 2, "0-2% C"), (2, 7, "2-7% C"), (7, 12, "7-12% C"), (12, 101, ">12% C")):
            s = (x > lo) & (x <= hi); a = s[d["frame"]]
            if s.any():
                lines.append(f"  {t:9s}  n {s.sum():5d}  E RMSE {rmse(de[s]):6.2f} MAE {mae(de[s]):6.2f}   F RMSE {rmse(df[a]):.4f}")
    (OUT / "parity_errors.txt").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
