"""Energies and forces of one model against DFT on the held-out test set ($TESTSET, cgst_test_paw.xyz), for the parity
plots (analysis/parity_figure.py) and the errors split by element and by carbon content.

Evaluates the checkpoint ($CKPT, common/model.sh; eager, float64), as tests/stress_parity does.
Writes <MODEL_ID>.npz: per frame natoms, nC, config, e_dft, e_model (eV/atom, formation energy as in the labels);
per atom Z, frame, f_dft, f_model (eV/A).
Run inside the LAMMPS container (submit.sh).
"""
import os
import sys
import time
import warnings
from pathlib import Path

import numpy as np

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
MODEL_ID, TESTSET, CKPT = (os.environ.get(k) or sys.exit(f"set {k} (source common/model.sh)")
                           for k in ("MODEL_ID", "TESTSET", "CKPT"))


def main():
    import torch
    from ase.io import iread
    from nequip.integrations.ase import NequIPCalculator

    if not torch.cuda.is_available():
        sys.exit("no GPU")
    calc = NequIPCalculator._from_saved_model(CKPT, device="cuda")
    fr = {k: [] for k in ("natoms", "nC", "config", "e_dft", "e_model")}
    at = {k: [] for k in ("Z", "frame", "f_dft", "f_model")}
    t0 = time.time()
    for i, a in enumerate(iread(TESTSET)):
        e, f = a.get_potential_energy(), a.get_forces()     # the stored DFT labels, read before attaching the model
        b = a.copy()
        b.calc = calc
        n = len(a)
        for k, v in zip(fr, (n, int((a.numbers == 6).sum()), str(a.info.get("config_type", "None")), e / n,
                             b.get_potential_energy() / n)):
            fr[k].append(v)
        for k, v in zip(at, (a.numbers, np.full(n, i), f, b.get_forces())):
            at[k].append(v)
        if i % 200 == 0:
            print(i, n, f"{time.time() - t0:.0f} s", flush=True)
    out = {k: np.array(v) for k, v in fr.items()} | {k: np.concatenate(v) for k, v in at.items()}
    np.savez_compressed(HERE / f"{MODEL_ID}.npz", **out)
    de, df = out["e_model"] - out["e_dft"], out["f_model"] - out["f_dft"]
    print(f"{MODEL_ID}: {i + 1} frames, {len(df)} atoms; E RMSE {1e3 * np.sqrt((de ** 2).mean()):.2f} meV/atom, "
          f"F RMSE {np.sqrt((df ** 2).mean()):.4f} eV/A")


if __name__ == "__main__":
    main()
