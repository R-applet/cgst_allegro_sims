# Recrystallization, nequip_zbl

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
- Next (RUNBOOK step 3): Phase A x0 over the grid sets XSTOP/X_END for this model. Not started.

![nequip_zbl (solid) and nequip_no_zbl (dotted): xfracGST on the 0.2 K/ps ramp](figures/ramp_xfrac.png)
*nequip_zbl (solid) and nequip_no_zbl (dotted): xfracGST on the 0.2 K/ps ramp*
