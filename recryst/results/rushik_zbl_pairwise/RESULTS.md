# Recrystallization, rushik_zbl_pairwise: calibration, ramps, x0 Phase A, full grid

## 1. Calibration (2026-11-25)

Jobs 12547984 (54 in.calib references, perc a100-40gb, 2 GPUs) and 12547985 (`submit_calibrate.sh`). Outputs:
`calib/rushik_zbl_pairwise/` (`calibrate.out`, `calib.png`, `calib_scan.csv`, `calib_params.sh`).

| | rushik_zbl_pairwise | nequip_no_zbl (reference) |
|---|---|---|
| best criterion (q_rc / q_thr / q_nmin) | 3.9 / 0.6 / 4 | 3.9 / 0.6 / 4 |
| crystal min / amorphous max xfracGST | 0.804 / 0.087 | 0.808 / 0.092 |
| margin | 0.717 | 0.716 |
| edge-of-grid warning | none | none |
| --nucleated-size 500/550/600/650/700 K | 220 / 210 / 220 / 170 / 150 | 200 / 200 / 210 / 280 / 120 |
| x0 glass xfracGST, 600 K | 0.075 | 0.074 |

RUNBOOK recryst step 1 passes: same criterion, same margin, every grid temperature (500-700 K) covered. Glass
baseline and nucleated sizes are close to nequip_no_zbl's. `params/rushik_zbl_pairwise.sh` is
still a PROVISIONAL copy of nequip_no_zbl's: TMAX/TX_GUARD need this model's ramp (RUNBOOK step 2), and
XSTOP/X_END/TAS need its own Phase A, before any anneal. Not started (by agreement, stop at calibration).

![Calibration of the Q4 criterion against crystal and glass references](../../calib/rushik_zbl_pairwise/calib.png)
*Calibration of the Q4 criterion against crystal and glass references*

## 2. Ramp (2026-12-04 to 12-08)

Job 12842336 (array 0,9,12): x0, x5 and x10 r1 at HRATE 0.2 K/ps from 300 K to TMAX 900 K (`in.ramp`, perc a100-40gb, 2 GPUs,
self-chaining), the same set as nequip_no_zbl. `bash scripts/analyze_ramps.sh` -> `ramp_h0.2.txt`, `ramp_tx_h0.2.txt`
(no warnings: all finished, criterion 3.9/0.6/4, this model in every log).

| cell | Tx_xfrac (K) | peak xfracGST | nequip_no_zbl Tx_xfrac / peak |
|---|---|---|---|
| x0 | 585.8 | 0.658 | 583.0 / 0.666 |
| x5 | 662.1 | 0.380 | 649.7 / 0.391 |
| x10 | none below 900 K | 0.268 | none / 0.252 |

- Crystallization on heating matches nequip_no_zbl within 3 K for x0 and 12 K for x5; x10 does not crystallize below 900 K
  in any model. So the nequip_no_zbl anneal grid (500-700 K) brackets this model's Tx as well.
- The x0 crystal disorders again on further heating (xfracGST below half its peak at 855 K; nequip_no_zbl 850 K),
  as for nequip_no_zbl: the 900 K end reads 0.02-0.10 in every model.
- TMAX 900 K stays below the lowest superheated melting point (x10 Tm_app 977 ± 11 K, `meltquench/results/rushik_zbl_pairwise/RESULTS.md`).
  No Tx at a rate comparable to the anneals' 10 K/ps heat exists, so TX_GUARD = TMAX = 900 K, as for nequip_no_zbl.
- Next (RUNBOOK step 3): Phase A x0 over the grid, section 3.

![rushik_zbl_pairwise (solid) and nequip_no_zbl (dotted): xfracGST on the 0.2 K/ps ramp](figures/ramp_xfrac.png)
*rushik_zbl_pairwise (solid) and nequip_no_zbl (dotted): xfracGST on the 0.2 K/ps ramp*

## 3. Phase A: x0 anneals (2026-12-14 to 12-16)

Jobs 13202061-13202065 (alta a100-80gb): x0 r1-r3 at Ta 500-700 K (50 K steps), `BARO=aniso`, hold ≤ 2 ns, halt at xfracGST 0.65, the
nequip_no_zbl Phase A design. All 15 runs finished. `CELLS=x0 bash scripts/analyze_grid.sh summary` (cluster job 13277865)
and `verdict` -> `grid_x0_T<Ta>.txt`, `grid_x0_T<Ta>_clusters.txt`, `grid_verdict.txt`, `growth_table.csv`.
Verdicts: USABLE at every Ta.

| Ta | t_nuc | (no_zbl) | t_inc | (no_zbl) | t50 | (no_zbl) |
|---|---|---|---|---|---|---|
| 500 K | 113 ± 13 | 53 ± 25 | 75 ± 10 | 73 ± 5 | 1012 ± 26 | 879 ± 69 |
| 550 K | 67 ± 30 | 66 ± 9 | 57 ± 7 | 59 ± 4 | 435 ± 26 | 408 ± 32 |
| 600 K | 71 ± 16 | 47 ± 1 | 72 ± 8 | 67 ± 1 | 295 ± 22 | 275 ± 16 |
| 650 K | 93 ± 36 | 98 ± 44 | 161 ± 16 | 158 ± 33 | 329 ± 9 | 317 ± 38 |
| 700 K | 154 (1 of 3) | 214, 1970† | 355 (1 of 3) | 477 (1 of 3) | 551 (1 of 3) | 659 (1 of 3) |

Times in ps, mean ± sample std over 3 replicas (700 K: the nucleated runs only). t50 at X_END 0.65; nequip_no_zbl
columns from its r1-r3 (`../nequip_no_zbl/grid_x0_T*.txt`). † r2 reaches the nucleus size at 1970 ps without growing.
t_nuc is the time the largest cluster first reaches each model's calibrated nucleated size N (220/210/220/170/150 atoms at
500-700 K; nequip_no_zbl 200/200/210/280/120), so it is not directly comparable across models: t_inc and t50 are.

- **GST crystallizes as with nequip_no_zbl.** t50 is within 10% at 550-650 K and t_inc within the replica scatter at
  500-650 K. At 700 K t50 of the one nucleated run (551 ps, nequip_no_zbl 659) is set by when it nucleates. At 500 K, where no run reaches 0.65 in 2 ns (xfracGST 0.51–0.55 at 2 ns), t50 is 13-15% longer
  (1012 ± 26 against 879 ± 69 ps); both ZBL models share this.
- **700 K is the same rare-event regime:** 1 of 3 runs nucleates (nequip_no_zbl 1 of 3 to t50, 2 of 6 with r4-r6), and
  it grows as a single grain (single_grain 1), so its cluster rate is an interface velocity: 10.3 m/s, against
  10.3 and 12.3 m/s for the two single-grain nequip_no_zbl runs (v_flux 10.3 ± 0.6).
- n_base / N is 0.46–0.70, the lowest of the three models: its calibrated nucleated sizes (150–220) sit well above the glass's largest cluster, so t_nuc here is the most conservative of the three.
- **XSTOP = X_END = 0.65 and TAS 500-700 K stand** (`params/rushik_zbl_pairwise.sh`, no longer provisional): the crystal halts at 0.65
  from 550 K up, the ramp peak is 0.658, and 500 K is still rising at 2 ns, as for nequip_no_zbl. n_base / N is 0.46–0.70.
- Cluster `v_growth` at 500-650 K is the coalescence rate of the largest cluster (nequip_no_zbl section 2), not reported.
- C-containing anneals (Phase B): section 4.

![x0 anneals per Ta: nequip_no_zbl, nequip_zbl, rushik_zbl_pairwise](../../report/figures/phaseA_x0.png)
*x0 anneals per Ta, every replica, the three potentials*

![t_inc and t50 of the x0 anneals, the three potentials](../../report/figures/phaseA_times.png)
*t_inc and t50 of the x0 anneals, the three potentials*

## 4. Phase B: C-containing anneals (2026-12-16 to 12-22; analysed 2026-12-28)

Jobs 13278517-13278521 (alta a100-80gb, 2 GPUs): x1, x2p5, x5 and x10, r1-r3, Ta 500-700 K, the Phase A settings (aniso, hold ≤ 2 ns,
halt at xfracGST 0.65). All 60 runs finished. x10 T600 r1 (13278519_12) has Slurm state FAILED: a bus error on exit,
after the last step and all outputs were written; it is used as is. Cluster jobs 13739756-13739759, then
`bash scripts/analyze_grid.sh verdict` over all 75 runs -> `grid_verdict.txt`, `growth_table.csv`.

**Verdicts:** USABLE at 500-650 K for every composition, 3 of 3 nucleated. At 700 K x0 and x1 are USABLE with 1 of 3;
x2p5, x5 and x10 are TOO COLD (none nucleated in 2 ns).

| cell, Ta | t_nuc | t_inc | (no_zbl) | t50 | (no_zbl) | t50 ratio | xfracGST at end | (no_zbl) |
|---|---|---|---|---|---|---|---|---|
| x1 500 K | 147 ± 35 | 106 ± 16 | 107 ± 18 | 1574 ± 187 | 1617 ± 92 | 0.97 | 0.40 | 0.40 |
| x1 550 K | 96 ± 14 | 64 ± 3 | 74 ± 13 | 625 ± 28 | 644 ± 41 | 0.97 | 0.60 | 0.61 |
| x1 600 K | 70 ± 12 | 86 ± 5 | 90 ± 5 | 377 ± 11 | 423 ± 10 | 0.89 | halt | halt |
| x1 650 K | 98 ± 36 | 226 ± 43 | 213 ± 39 | 455 ± 83 | 444 ± 41 | 1.02 | halt | halt |
| x1 700 K | 500 (1 of 3) | 776 (1 of 3) | none | 1039 (1 of 3) | none | — | halt (1), 0.03 (2) | 0.03 |
| x2p5 500 K | 175 ± 31 | 144 ± 20 | 121 ± 6 | none | none | — | 0.32 | 0.29 |
| x2p5 550 K | 105 ± 12 | 88 ± 10 | 98 ± 9 | 887 ± 78 | 1015 ± 81 | 0.87 | 0.54 | 0.51 |
| x2p5 600 K | 127 ± 10 | 103 ± 6 | 128 ± 20 | 495 ± 26 | 555 ± 50 | 0.89 | halt | halt |
| x2p5 650 K | 126 ± 28 | 270 ± 60 | 426 ± 34 | 651 ± 79 | 757 ± 3 | 0.86 | halt | halt |
| x5 500 K | 287 ± 56 | 181 ± 53 | 189 ± 5 | none | none | — | 0.24 | 0.21 |
| x5 550 K | 172 ± 65 | 111 ± 3 | 129 ± 26 | 1426 ± 104 | 1718 ± 100 | 0.83 | 0.42 | 0.39 |
| x5 600 K | 192 ± 7 | 150 ± 25 | 169 ± 18 | 761 ± 20 | 868 ± 29 | 0.88 | 0.59 | 0.58 |
| x5 650 K | 214 ± 108 | 413 ± 76 | 581 ± 56 | 852 ± 77 | 1091 ± 46 | 0.78 | halt | halt |
| x10 500 K | 332 ± 83 | 111 ± 13 | 137 ± 46 | none | none | — | 0.20 | 0.18 |
| x10 550 K | 254 ± 50 | 77 ± 20 | 112 ± 14 | 1125 ± 75 | 1369 ± 101 | 0.82 | 0.33 | 0.29 |
| x10 600 K | 265 ± 19 | 120 ± 64 | 132 ± 29 | 791 ± 68 | 956 ± 87 | 0.83 | 0.48 | 0.43 |
| x10 650 K | 393 ± 127 | 613 ± 184 | 1124 ± 180 | 1298 ± 207 | 1899 (2 of 3) | 0.68 | 0.54 | 0.25 |

Times in ps, mean ± sample std over 3 replicas; "none": no run reached it in 2 ns. "halt": all runs stopped at 0.65.
x2p5, x5 and x10 at 700 K are omitted (xfracGST 0.03-0.04 at 2 ns). t50 uses X_END 0.65, x10 0.40, so x10's t50 is
comparable between models but not with the other compositions. t_nuc uses each model's own nucleated size N
(section 3) and is not compared.

- **Carbon slows crystallization, as with nequip_no_zbl.** At 600 K t50 goes from 295 ps (x0) to 377 / 495 / 761 ps
  (x1 / x2p5 / x5); at 500 K the fraction reached in 2 ns falls from 0.51-0.55 (x0) to 0.20 (x10). t50 is shortest at 600 K
  for every composition.
- **This model crystallizes C-containing GST somewhat faster than nequip_no_zbl, and the gap grows with C.** The t50
  ratio is 0.89-1.02 for x1, 0.86-0.89 for x2p5, 0.78-0.88 for x5 and 0.82-0.83 for x10 at 550-600 K. x10 at 650 K shows
  the largest gap (0.68, a lower limit on the difference, since one nequip_no_zbl run did not reach t50). At x0 it was
  7% slower at 550-600 K (section 3). At x2p5 and 550-600 K the difference is within about 1.5 sample std; with 3
  replicas only the trend over compositions, not each cell, should be relied on.
- **700 K stays a rare-event regime.** x1 nucleates in 1 of 3 runs; nequip_no_zbl had 0 of 3 in 2 ns but 3 of 3 by
  4 ns, so this is not a resolved difference. The x1 run grows as a single grain (single_grain 1), so its cluster rate, 8.9 m/s, is an
  interface velocity; nequip_no_zbl's x1 single-grain runs give 7.6-7.9 m/s by the same measure.
- **Cluster `v_growth` elsewhere is not an interface velocity:** single_grain is below 0.8 in every other
  C-containing run except x10 650 K r2 (0.85). It is in `growth_table.csv`, not interpreted here. The interface
  velocity needs `analysis/grains.py` (v_flux), not run for this model.
- **x10 at 650 K does not level off at 0.40:** the runs end at 0.42 / 0.59 / 0.62. X_END 0.40 comes from nequip_no_zbl
  and is kept so that the two t50 compare; it is not a plateau here either.
- sdev_z (residual stress at the end of the run) exceeds 5 in 11 of the 60 runs, at most 15 (x10 650 K r3), under the aniso barostat, as in Phase A.

![t_inc and t50 of the anneal grid, rushik_zbl_pairwise against nequip_no_zbl](figures/grid_times.png)
*t_inc and t50 per composition: every replica, and a line through the means where all three replicas reached it*
