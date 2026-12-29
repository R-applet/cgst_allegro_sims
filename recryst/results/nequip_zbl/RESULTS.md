# Recrystallization, nequip_zbl: calibration, ramps, x0 Phase A, full grid

## 1. Calibration (2026-11-25)

Jobs 12547982 (54 in.calib references, perc a100-40gb, 2 GPUs) and 12547983 (`submit_calibrate.sh`). Outputs:
`calib/nequip_zbl/` (`calibrate.out`, `calib.png`, `calib_scan.csv`, `calib_params.sh`).

| | nequip_zbl | nequip_no_zbl (reference) |
|---|---|---|
| best criterion (q_rc / q_thr / q_nmin) | 3.9 / 0.6 / 4 | 3.9 / 0.6 / 4 |
| crystal min / amorphous max xfracGST | 0.807 / 0.087 | 0.808 / 0.092 |
| margin | 0.720 | 0.716 |
| edge-of-grid warning | none | none |
| --nucleated-size 500/550/600/650/700 K | 160 / 160 / 190 / 150 / 110 | 200 / 200 / 210 / 280 / 120 |
| x0 glass xfracGST, 600 K | 0.070 | 0.074 |

RUNBOOK recryst step 1 passes: same criterion, same margin, every grid temperature (500-700 K) covered. Glasses
read slightly less crystalline (glass clusters smaller, so smaller nucleated sizes). `params/nequip_zbl.sh` is
still a PROVISIONAL copy of nequip_no_zbl's: TMAX/TX_GUARD need this model's ramp (RUNBOOK step 2), and
XSTOP/X_END/TAS need its own Phase A, before any anneal. Not started (by agreement, stop at calibration).

![Calibration of the Q4 criterion against crystal and glass references](../../calib/nequip_zbl/calib.png)
*Calibration of the Q4 criterion against crystal and glass references*

## 2. Ramp (2026-12-04 to 12-08)

Job 12842335 (array 0,9,12): x0, x5 and x10 r1 at HRATE 0.2 K/ps from 300 K to TMAX 900 K (`in.ramp`, perc a100-40gb, 2 GPUs,
self-chaining), the same set as nequip_no_zbl. `bash scripts/analyze_ramps.sh` -> `ramp_h0.2.txt`, `ramp_tx_h0.2.txt`
(no warnings: all finished, criterion 3.9/0.6/4, this model in every log).

| cell | Tx_xfrac (K) | peak xfracGST | nequip_no_zbl Tx_xfrac / peak |
|---|---|---|---|
| x0 | 583.5 | 0.672 | 583.0 / 0.666 |
| x5 | 650.4 | 0.350 | 649.7 / 0.391 |
| x10 | none below 900 K | 0.188 | none / 0.252 |

- Crystallization on heating matches nequip_no_zbl within 1 K for x0 and 1 K for x5; x10 does not crystallize below 900 K
  in any model. So the nequip_no_zbl anneal grid (500-700 K) brackets this model's Tx as well.
- The x0 crystal disorders again on further heating (xfracGST below half its peak at 874 K; nequip_no_zbl 850 K),
  as for nequip_no_zbl: the 900 K end reads 0.02-0.10 in every model.
- TMAX 900 K stays below the lowest superheated melting point (x10 Tm_app 954 ± 17 K, `meltquench/results/nequip_zbl/RESULTS.md`).
  No Tx at a rate comparable to the anneals' 10 K/ps heat exists, so TX_GUARD = TMAX = 900 K, as for nequip_no_zbl.
- Next (RUNBOOK step 3): Phase A x0 over the grid, section 3.

![nequip_zbl (solid) and nequip_no_zbl (dotted): xfracGST on the 0.2 K/ps ramp](figures/ramp_xfrac.png)
*nequip_zbl (solid) and nequip_no_zbl (dotted): xfracGST on the 0.2 K/ps ramp*

## 3. Phase A: x0 anneals (2026-12-14 to 12-16)

Jobs 13191794-13191798 (perc a100-40gb): x0 r1-r3 at Ta 500-700 K (50 K steps), `BARO=aniso`, hold ≤ 2 ns, halt at xfracGST 0.65, the
nequip_no_zbl Phase A design. All 15 runs finished. `CELLS=x0 bash scripts/analyze_grid.sh summary` (cluster job 13277857)
and `verdict` -> `grid_x0_T<Ta>.txt`, `grid_x0_T<Ta>_clusters.txt`, `grid_verdict.txt`, `growth_table.csv`.
Verdicts: USABLE at 500, 600, 650 and 700 K; TOO HOT at 550 K (see below).

| Ta | t_nuc | (no_zbl) | t_inc | (no_zbl) | t50 | (no_zbl) |
|---|---|---|---|---|---|---|
| 500 K | 83 ± 27 | 53 ± 25 | 86 ± 15 | 73 ± 5 | 998 ± 29 | 879 ± 69 |
| 550 K | 42 ± 25 * | 66 ± 9 | 57 ± 3 | 59 ± 4 | 436 ± 22 | 408 ± 32 |
| 600 K | 62 ± 4 | 47 ± 1 | 70 ± 5 | 67 ± 1 | 299 ± 21 | 275 ± 16 |
| 650 K | 32 ± 6 | 98 ± 44 | 142 ± 11 | 158 ± 33 | 311 ± 20 | 317 ± 38 |
| 700 K | 230 (1 of 3) | 214, 1970† | 392 (1 of 3) | 477 (1 of 3) | 580 (1 of 3) | 659 (1 of 3) |

Times in ps, mean ± sample std over 3 replicas (700 K: the nucleated runs only). t50 at X_END 0.65; nequip_no_zbl
columns from its r1-r3 (`../nequip_no_zbl/grid_x0_T*.txt`). † r2 reaches the nucleus size at 1970 ps without growing.
t_nuc is the time the largest cluster first reaches each model's calibrated nucleated size N (160/160/190/150/110 atoms at
500-700 K; nequip_no_zbl 200/200/210/280/120), so it is not directly comparable across models: t_inc and t50 are.

- **GST crystallizes as with nequip_no_zbl.** t50 is within 10% at 550-650 K and t_inc within the replica scatter at
  500-650 K. At 700 K t50 of the one nucleated run (580 ps, nequip_no_zbl 659) is set by when it nucleates. At 500 K, where no run reaches 0.65 in 2 ns (xfracGST 0.53–0.59 at 2 ns), t50 is 13-15% longer
  (998 ± 29 against 879 ± 69 ps); both ZBL models share this.
- **700 K is the same rare-event regime:** 1 of 3 runs nucleates (nequip_no_zbl 1 of 3 to t50, 2 of 6 with r4-r6), and
  it grows as a single grain (single_grain 1), so its cluster rate is an interface velocity: 11.0 m/s, against
  10.3 and 12.3 m/s for the two single-grain nequip_no_zbl runs (v_flux 10.3 ± 0.6).
- **550 K TOO HOT is the nucleated size, not crystallization during the heat.** The verdict fires on n_base 163 ≥ N 160 and r3 t_nuc 19 ps. r3's largest cluster flickers between 80 and 200 atoms in the first 40 ps of the hold (`runs/nequip_zbl/anneal_x0_T550_r3/clusters_q3.9_0.6_4.txt`), so N 160 (from the calibration) sits inside the glass's own fluctuations. x_a (0.078–0.084) and t_inc (55–60 ps) are those of the other models: t_inc and t50 at 550 K stand, t_nuc at 550 K (*) does not. A larger N at 550 K (about 200, as nequip_no_zbl) would be needed for C-containing anneals.
- **XSTOP = X_END = 0.65 and TAS 500-700 K stand** (`params/nequip_zbl.sh`, no longer provisional): the crystal halts at 0.65
  from 550 K up, the ramp peak is 0.672, and 500 K is still rising at 2 ns, as for nequip_no_zbl. n_base / N is 0.80–1.02.
- Cluster `v_growth` at 500-650 K is the coalescence rate of the largest cluster (nequip_no_zbl section 2), not reported.
- C-containing anneals (Phase B): section 4.

![x0 anneals per Ta: nequip_no_zbl, nequip_zbl, rushik_zbl_pairwise](../../report/figures/phaseA_x0.png)
*x0 anneals per Ta, every replica, the three potentials*

![t_inc and t50 of the x0 anneals, the three potentials](../../report/figures/phaseA_times.png)
*t_inc and t50 of the x0 anneals, the three potentials*

## 4. Phase B: C-containing anneals (2026-12-16 to 12-29)

Jobs 13278512-13278516 (perc a100-40gb, 2 GPUs): x1, x2p5, x5 and x10, r1-r3, Ta 500-700 K, the Phase A settings (aniso,
hold ≤ 2 ns, halt at xfracGST 0.65). All 60 runs finished. Three of them, 600 K x5 r3, x10 r1 and x10 r2, failed before LAMMPS
started (container and file-system errors on n012/n013, 2026-12-20) and were rerun with the same settings and seeds as
13739739. Cluster jobs 13739755, 13739760, 13780843 and 13780852, then `bash scripts/analyze_grid.sh verdict` over all
75 runs -> `grid_verdict.txt`, `growth_table.csv`.

**Verdicts:** every C-containing set is USABLE at 500-650 K, 3 of 3 nucleated, and TOO COLD at 700 K (none nucleated in 2 ns).
The only TOO HOT set of the grid is x0 at 550 K (section 3); n_base / N is 0.28-0.71 with carbon, so the nucleated size
at 550 K that failed for x0 holds here (0.33-0.66).

| cell, Ta | t_nuc | t_inc | (no_zbl) | t50 | (no_zbl) | t50 ratio | xfracGST at end | (no_zbl) |
|---|---|---|---|---|---|---|---|---|
| x1 500 K | 107 ± 34 | 108 ± 13 | 107 ± 18 | 1784 ± 295 | 1617 ± 92 | 1.10 | 0.39 | 0.40 |
| x1 550 K | 81 ± 28 | 82 ± 8 | 74 ± 13 | 665 ± 46 | 644 ± 41 | 1.03 | 0.61 | 0.61 |
| x1 600 K | 101 ± 21 | 94 ± 17 | 90 ± 5 | 433 ± 15 | 423 ± 10 | 1.02 | halt | halt |
| x1 650 K | 95 ± 60 | 229 ± 40 | 213 ± 39 | 481 ± 49 | 444 ± 41 | 1.08 | halt | halt |
| x2p5 500 K | 195 ± 51 | 135 ± 10 | 121 ± 6 | none | none | — | 0.28 | 0.29 |
| x2p5 550 K | 133 ± 25 | 110 ± 18 | 98 ± 9 | 913 ± 63 | 1015 ± 81 | 0.90 | 0.53 | 0.51 |
| x2p5 600 K | 113 ± 22 | 120 ± 15 | 128 ± 20 | 564 ± 17 | 555 ± 50 | 1.02 | halt | halt |
| x2p5 650 K | 251 ± 95 | 420 ± 113 | 426 ± 34 | 771 ± 142 | 757 ± 3 | 1.02 | halt | halt |
| x5 500 K | 310 ± 66 | 194 ± 29 | 189 ± 5 | none | none | — | 0.21 | 0.21 |
| x5 550 K | 176 ± 77 | 130 ± 20 | 129 ± 26 | 1675 ± 23 | 1718 ± 100 | 0.97 | 0.39 | 0.39 |
| x5 600 K | 207 ± 12 | 195 ± 13 | 169 ± 18 | 896 ± 39 | 868 ± 29 | 1.03 | 0.58 | 0.58 |
| x5 650 K | 584 ± 423 | 854 ± 525 | 581 ± 56 | 1121 (2 of 3) | 1091 ± 46 | 1.03 | halt (2), 0.30 | halt |
| x10 500 K | 330 ± 117 | 109 ± 5 | 137 ± 46 | none | none | — | 0.18 | 0.18 |
| x10 550 K | 211 ± 12 | 88 ± 8 | 112 ± 14 | 1245 ± 141 | 1369 ± 101 | 0.91 | 0.30 | 0.29 |
| x10 600 K | 235 ± 118 | 97 ± 17 | 132 ± 29 | 871 ± 52 | 956 ± 87 | 0.91 | 0.47 | 0.43 |
| x10 650 K | 482 ± 206 | 702 ± 239 | 1124 ± 179 | 1349 ± 221 | 1899 (2 of 3) | 0.71 | 0.52 | 0.25 |

Times in ps, mean ± sample std over 3 replicas; "none": no run reached it in 2 ns. "halt": runs stopped at 0.65.
700 K is omitted (xfracGST 0.03-0.04 at 2 ns, both models). t50 uses X_END 0.65, x10 0.40, so x10's t50 is comparable between
models but not with the other compositions. t_nuc uses each model's own nucleated size N (section 3) and is not compared.

- **Carbon slows crystallization, as with nequip_no_zbl.** At 600 K t50 goes from 299 ps (x0) to 433 / 564 / 896 ps
  (x1 / x2p5 / x5); at 500 K the fraction reached in 2 ns falls from 0.53-0.59 (x0) to 0.18 (x10). t50 is shortest at
  600 K for every composition.
- **No resolved difference from nequip_no_zbl for x1, x2p5 and x5.** Where all replicas of both models reached t50, the
  ratio is 0.90-1.10 with no trend in Ta or composition, and the fraction at 2 ns agrees within 0.02.
- **x10 may be somewhat faster:** t50 ratio 0.91 at 550 and 600 K, each within about 1.5 sample std. At 650 K the gap is larger:
  t50 1093 / 1473 / 1480 ps against 1830 / 1968 ps and one run that did not reach it, and xfracGST 0.46-0.59 at 2 ns against
  0.21-0.29. The ratio 0.71 there is an upper bound, since the missing run is left out of the nequip_no_zbl mean.
  rushik_zbl_pairwise shows the same at x10 650 K (0.68), but it is also faster at x2p5 and x5, which this model is not.
- **x5 at 650 K is set by nucleation:** t_nuc is 1047 / 487 / 217 ps, so r1 ends at 0.30 without reaching t50 while r2 and r3
  halt at 0.65. The mean t50 of 1121 ps leaves r1 out and is a lower bound. All three nequip_no_zbl runs halted
  (1040-1129 ps); with 3 replicas this spread is not evidence of a difference.
- **Cluster `v_growth` is not an interface velocity here:** single_grain is below 0.8 in every C-containing run except x5
  650 K r2 (single_grain 1, 3.7 m/s). It is in `growth_table.csv`, not interpreted. The interface velocity needs
  `analysis/grains.py` (v_flux), not run for this model.
- sdev_z (residual stress at the end of the run) exceeds 5 in 7 of the 60 runs, at most 10 (x5 650 K r2), under the aniso
  barostat, as in Phase A.

![t_inc and t50 of the anneal grid, nequip_zbl against nequip_no_zbl](figures/grid_times.png)
*t_inc and t50 per composition: every replica, and a line through the means where all three replicas reached it*
