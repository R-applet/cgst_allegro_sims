# Recrystallization, rushik_zbl_pairwise: calibration, ramps, x0 Phase A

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
- Not run: C-containing anneals (Phase B) with this model.

![x0 anneals per Ta: nequip_no_zbl, nequip_zbl, rushik_zbl_pairwise](../../report/figures/phaseA_x0.png)
*x0 anneals per Ta, every replica, the three potentials*

![t_inc and t50 of the x0 anneals, the three potentials](../../report/figures/phaseA_times.png)
*t_inc and t50 of the x0 anneals, the three potentials*
