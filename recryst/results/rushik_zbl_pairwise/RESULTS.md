# Recrystallization, rushik_zbl_pairwise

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
