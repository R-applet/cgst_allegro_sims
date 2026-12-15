# Melt-quench results: nequip_zbl

Allegro with ZBL for every pair out to r_max (`models/provenance.md`). Method: `meltquench/README.md`. Settings: `meltquench/params/nequip_zbl.sh`, the values
of nequip_no_zbl (4×4×4 cells, 29.5k–32.8k atoms; melt 1500 K, 100 ps hold, 10 K/ps quench; 2 A100s per run), the
same seeds. Runs in `meltquench/runs/nequip_zbl/`. nequip_no_zbl's values (`../nequip_no_zbl/RESULTS.md`) in parentheses.

**Status (2026-11-19):** the 15 runs at 10 K/ps done (5 compositions × 3 replicas; pilot job 12431656 = x0 r1
and x10 r1, replica 1 job 12432650, replicas 2–3 job 12434152; perc A100-40GB n-nodes, 3.6–6.3 h each). Every run
passed the MSD gate (smallest per-species MSD in the hold ≥ 318 Å², gate 100) with no errors. Analysis:
`mq_summary.txt` (`analysis/mq_summary.py`), `mq_structure.txt` and the per-group `.dat` tables
(`analysis/mq_structure.py`, job 12445193). No 5 or 1 K/ps runs for this model.

## Properties against C content (mean ± sample std, 3 replicas)

| C (at.%) | ρ liquid, 1500 K (g/cc) | ρ glass, 300 K (g/cc) | Tm_app (K) | Tg (K) | xfracGST, 300 K |
|---|---|---|---|---|---|
| 0 | 5.464 ± 0.001 (5.472) | 6.237 ± 0.002 (6.239) | 1143 ± 9 (1139) | 798 ± 8 (765) | 0.140 ± 0.004 (0.142) |
| 1.07 | 5.461 ± 0.001 (5.470) | 6.230 ± 0.001 (6.231) | 1139 ± 1 (1138) | 820 ± 22 (802) | 0.128 ± 0.003 (0.132) |
| 2.54 | 5.450 ± 0.001 (5.463) | 6.210 ± 0.001 (6.213) | 1118 ± 6 (1112) | 807 ± 53 (778) | 0.121 ± 0.006 (0.128) |
| 5.14 | 5.427 ± 0.001 (5.442) | 6.174 ± 0.003 (6.174) | 1073 ± 7 (1069) | 798 ± 29 (787) | 0.121 ± 0.004 (0.123) |
| 9.96 | 5.368 ± 0.001 (5.388) | 6.099 ± 0.002 (6.094) | 954 ± 17 (978) | 793 ± 34 (760) | 0.125 ± 0.005 (0.129) |

- **Glass density** follows nequip_no_zbl's within 0.005 g/cc at every composition (−2.3% from 0 to 10% C).
- **Liquid density at 1500 K** is -0.15% (x0) to -0.37% (x10) from nequip_no_zbl's, against a replica
  scatter of ≤ 0.002 g/cc.
- **Tm_app** is within 24 K of nequip_no_zbl's (largest at x10, 954 against 978 K). **Tg** differs by +12 to +33 K, with a replica scatter of up to 53 K: not resolved, as for nequip_no_zbl.
- **Closest approach in the liquid** (`mq_summary.txt`, per pair): C–C 1.11 1.09 1.09 1.09 Å (x1…x10 group means), Ge/Sb/Te pairs ≥ 2.0 Å;
  the same as nequip_no_zbl, so the short-range term changes nothing at the contacts these liquids reach.

![Density on the 10 K/ps heat and quench, mean of 3 replicas per composition](figures/density_vs_T.png)
*Density on the 10 K/ps heat and quench, mean of 3 replicas per composition*

![Glass and liquid density, Tm_app and Tg against C content](figures/properties_vs_C.png)
*Glass and liquid density, Tm_app and Tg against C content*

## Structure of the glass (`mq_structure.txt`, final 50 ps at 300 K; mean of 3 replicas)

| C (at.%) | Z_Ge | Z_Sb | Z_Te | Z_C | C bonded to C |
|---|---|---|---|---|---|
| 0 | 4.41 (4.42) | 3.80 (3.81) | 2.98 (2.99) | — | — |
| 1.07 | 4.41 (4.41) | 3.79 (3.78) | 2.94 (2.94) | 3.74 (3.76) | 0.26 ± 0.05 (0.24) |
| 2.54 | 4.39 (4.40) | 3.77 (3.77) | 2.91 (2.91) | 3.35 (3.44) | 0.59 ± 0.02 (0.51) |
| 5.14 | 4.38 (4.39) | 3.75 (3.75) | 2.88 (2.88) | 3.14 (3.19) | 0.75 ± 0.02 (0.70) |
| 9.96 | 4.36 (4.37) | 3.73 (3.72) | 2.85 (2.84) | 3.01 (3.04) | 0.90 ± 0.01 (0.87) |

Coordination agrees with nequip_no_zbl's within 0.01–0.02 per species. **C clusters more at intermediate C content:**
0.59 ± 0.02 of C bonded to C at 2.54% C and 0.75 ± 0.02 at 5.14% (nequip_no_zbl
0.51 and 0.70), several replica standard deviations apart, with a correspondingly
lower Z_C; at 1.07% and 9.96% C the potentials agree. Angles, S(q), C motifs and cluster sizes: the per-group `.dat` files.

<p>
  <img src="figures/coordination_vs_C.png" width="49%" alt="Mean coordination of Ge, Sb, Te, C against C content">
  <img src="figures/sq_nn.png" width="49%" alt="Bhatia–Thornton S_NN(q) per composition">
</p>

*Left: Mean coordination of Ge, Sb, Te, C against C content · Right: Bhatia–Thornton S_NN(q) per composition*

<p>
  <img src="figures/ge_angles.png" width="49%" alt="Ge bond-angle distribution per composition">
  <img src="figures/c_cutoffs.png" width="49%" alt="x10 partial g(r) of C pairs with the fixed bond cutoffs">
</p>

*Left: Ge bond-angle distribution per composition · Right: x10 partial g(r) of C pairs with the fixed bond cutoffs*

## Glass vs DFT (`tests/dft_glass`, x0 r1 glass)
**CONSISTENT:** model glass 6.234 g/cc against DFT's coldest-20 melt-quench frames 6.235 (−0.02%), largest
coordination difference 0.12 (criterion 0.15); nequip_no_zbl +0.01%, 0.14
(`tests/results/nequip_zbl/dft_glass.txt`).

## Superheating pilot (job 12431656; x0 r1 and x10 r1, also production runs)
`mq_summary_pilot.txt`. TMELT 1500 K and HOLD_PS 100 ps confirmed (`meltquench/params/nequip_zbl.sh`): see the params
comments for the pilot's Tm_app, MSD and closest approaches.

## Trigonal melting, x0 (2026-11-25)

The x0 trigonal cell of nequip_no_zbl's study (`structures/trig/x0.data`, 31104 atoms, `submit.sh PHASE=trig`, same
seeds), heated at 10 K/ps after 20 ps at 300 K (job 12547986). Summary: `trig/mq_summary.txt`; curves: `trig/x0_curves.dat`.

| phase | Tm_app (K), r1 / r2 / r3 | mean ± std | nequip_no_zbl |
|---|---|---|---|
| trigonal | 1302 / 1298 / 1297 | 1299 ± 2 | 1304 ± 4 |
| rocksalt (production, above) | | 1143 ± 9 | 1139 ± 5 |

The trigonal phase superheats about 160 K further than rocksalt, as for nequip_no_zbl. The three potentials agree
within 6 K. Carbon-containing trigonal cells were not run for this model.

![Trigonal x0: density on the 10 K/ps heat, mean of 3 replicas](trig/trig_heating.png)
*Trigonal x0: density on the 10 K/ps heat, mean of 3 replicas*
