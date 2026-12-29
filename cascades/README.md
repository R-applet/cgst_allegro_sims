# Cascades: primary radiation damage in rocksalt Ge₂Sb₂Te₅ + C

This folder contains results for cascade simulations

A primary knock-on atom (PKA) gets a recoil energy in an equilibrated crystal and the collision cascade is followed
until the damage relaxes. Each cascade can be paired with a no-PKA control that sees the same crystal, integrator and
block lengths, so that the background of the defect analysis can be subtracted.

**Status (2026-12-16):** scaffolded and logic-tested, **no production run yet with any of this repo's potentials**.
The method is taken from the SURF 2026 and post-SURF cascade work of the summer undergraduates (see "Prior work"
below), which used other potentials. `params/<MODEL_ID>.sh` are PROVISIONAL until the first runs pass the checks in
`RUNBOOK.md` (cascades).

## Files

| File | What |
|---|---|
| `in.equil` | minimize → NPT 0 bar (box set to the mean length of the second half) → NVT, at `TEMP`; writes `equil.data`, `equil_snap.dump` |
| `find_pka.py` | the PKA (species nearest a launch point) and its velocity; checks the energy and reports the angle to the nearest channelling axis |
| `in.cascade` | one cascade (`out cascade`) or its control (`out control`): NVE, adaptive timestep, optional Langevin layer, blocks A/B/C |
| `submit.sh` | Slurm: equilibrates the crystal if needed, then one cascade (and/or control) per array task = replica |
| `params/<MODEL_ID>.sh` | the design numbers, each with its source |
| `short_range/in.dimer`, `short_range/submit.sh` | isolated-dimer scans E(r), 0.2–7 Å, of all 10 element pairs for one model (1 GPU, `runs/<MODEL_ID>/dimer/`) |
| `../analysis/cascade_dimer.py` | those scans against universal ZBL: ratio at 0.3–1.5 Å and attractive wells; run it before any cascade |
| `../analysis/cascade_extent.py` | containment check (every run) |
| `../analysis/cascade_ws.py` | Wigner–Seitz on the full rocksalt lattice, control subtracted |
| `../analysis/cascade_io.py` | dump and log readers the two share |

Run directories: `runs/<MODEL_ID>/<cell>_<size>_<T>K/equil/` (one per crystal) and
`runs/<MODEL_ID>/<cell>_<size>_<T>K/<species><E>eV_d<dir>_r<r>/` (one per replica, cascade and control together).

## Method

**Crystal.** The cleaned rocksalt cells of `structures/` (x1 = the SURF cell, 102 Ge, 103 Sb, 256 Te, 5 C: 1.07 at.%
C), replicated N×N×N (466·N³ atoms for x1, L ≈ 24.1·N Å). Each model equilibrates its own crystal: the models relax to
different volumes (post-SURF: up to 3 % in box length between models).

**PKA.** The atom of the chosen species nearest the launch point; its velocity is **set** (not added) to
v = √(2E/m) along the direction, after one force evaluation, so the energy is exact (thermal velocity of Sb at 300 K
is ~1 % of a 200 eV PKA's). Replica 1 launches at the box center; replicas r ≥ 2 at random points in the central
24.12 Å cube (one unit cell holds every distinct site of the replicated crystal), seed r. The direction is
`PKA_DIR`: `1,1,1` (the shared direction the group chose for the paper on 2026-10-13: the longest path in the box,
and a cation PKA on ⟨111⟩ always meets a Te head-on at a√3/2 first, so it does not channel), a vector, or `random`
(uniform on the sphere, φ = 2πu₁, cos θ = 1 − 2u₂). SURF used (1,3,5), 28.6° from ⟨111⟩ but only 17° from the
nearest ⟨110⟩ (SURF's docs quote 61.4°, the angle to one particular [110]).

**Integration.** NVE for every atom. `fix dt/reset` caps the fastest atom's displacement at `DT_XMAX` per step (dt
between 1e-6 and 1e-3 ps); after blocks A and B the timestep is fixed at 1 fs. A fixed 1–2 fs step would move a 1 keV
Sb (398 Å/ps) 0.4–0.8 Å per step, far too much in a head-on collision. `DT_XMAX` is 0.02 Å, not SURF's 0.05: over 168
post-SURF runs 0.05 left a total-energy drift of −255 to +63 eV (median −13.5), almost all in head-on collisions of
heavy atoms at ≤ 0.5 Å in the first ~50 fs, from the timestep lagging the collision; 0.02 cut it to ≤ 5 eV in 4 of 5
reruns at ~2.5× the cost of the ballistic phase (the rest of the run is unchanged).

**Boundary.** A Langevin layer of thickness `SHELL` (8 Å, 0.1 ps damping, at `TEMP`) on the box faces, NVE inside.
Without it the pressure wave from the thermal spike crosses the periodic box and returns: post-SURF saw a pressure
oscillation of ~8 ps period at N = 10 (wave front 21–26 Å/ps), a finite-size effect on recrystallization. The layer
removes the cascade's energy over tens of ps; `<out>_etot.dat` logs etotal and the energy removed, whose sum must stay
constant after block A. `SHELL=0` gives pure NVE (the SURF temperature sweep), which is a different ensemble:
recovery times from the two do not compare.

**Blocks** (dump cadence is per step, so frames are not evenly spaced in time):

| Block | Steps | Dump | Purpose |
|---|---|---|---|
| A `<out>_ballistic.dump` | `NSTEP_A` = 2000, adaptive dt | every 20 | collisions |
| B `<out>_medium.dump` | `NSTEP_B` = 10000, adaptive dt | every 100 | thermal spike; `HALT_HOT=1` ends here once no atom is above 5 eV (box-sizing runs) |
| C `<out>_coarse.dump` | `TC_PS` = 20 ps at 1 fs | every 500 | recovery |

Dumps are `id type x y z c_ke` (wrapped, sorted by id). **Time is never step × dt**: take it from the Time column of
`log_<out>.lammps` (the analyses do). The control runs at dt ≈ 1 fs from the start, so the same step is a different
time in the cascade and its control; compare them on time.

**Containment** (`analysis/cascade_extent.py`, every run). The cascade region is every position, unwrapped frame to
frame, of an atom while its kinetic energy is above 5 eV. The run is valid if that region's extent stays below
L − 10 Å on every axis (it cannot then touch its periodic image) and no hot atom enters the Langevin layer. It prints
N_need, the box that would hold the cascade. Exit status 2 flags a run that fails.

**Defects** (`analysis/cascade_ws.py`). Wigner–Seitz with the full rocksalt lattice as reference (both sublattices,
including the ~20 % empty cation sites; C left out), counted as excess over the first frame in sites within 15 Å of
the hot set, and in the far field (> 30 Å) as a check that should stay ~0. With the control in the same directory it
writes the net count (cascade − control on a common time axis). Within ~1 ps the count is the disordered core
(~10× NRT, post-SURF), not Frenkel pairs; it becomes a defect count only after the core recrystallizes.

**Sizes and cost.** 466·N³ atoms. GPU memory with this repo's container, estimated from the two 444 points in recryst/README.md
(34.3 GB for 32.8k atoms on 1 GPU, 23.3 GB each on 2): ~12 GB + ~0.67 GB per 1000 atoms per GPU, so 555 (58k atoms) fits 2 A100-40GB and 666 (101k) 2 A100-80GB. Larger
boxes need more than one node, which `common/run_lmp.sh` has not been tested on (see "Prior work", launch). Energy
guide, from SURF/post-SURF (other models): a 1 keV Sb with ZBL travelled ~17 Å (damage within ~45 Å of its centroid),
and even without ZBL a 1 keV PKA fit N = 10 (projected range 43 Å); 10 keV on ⟨111⟩ needed N = 11–13 (Ge, Te PKAs)
with the stiffer ZBL models and had no affordable N with a too-short ZBL cutoff.

## Prior work: SURF 2026 and post-SURF (`/depot/prism/data/GST-cascades`)

Static copy (692 GB) of the undergraduates' cascade work (maintainer Agustín Abt; Aryan's data in `Aryan_data/` and
`GSTC_Aryan_Handoff/`), from `/scratch/gilbreth/aaabt/`. Start with its `README.md` and `_START_HERE/`
for the summer campaigns, and `post_SURF/README.md` (Spanish) for the Sept.–Nov. box-sizing study.
`post_SURF/CORRIDAS.md` logs every post-SURF job with its purpose and result.

**Potentials differ from this repo's.** SURF used `ZBL_stress-0` (2026-06-04); post-SURF compared four 0715 models
(`/depot/prism/data/rushik/CGST/final_models/`: `no_zbl`, `base_zbl`, `short_cutoff`, `super_short_cutoff`). This
repo's three are retrained on the PAW data. The method carries over; the numbers (ranges, box sizes, drift, defect
counts) must be measured again.

| Where | What it established |
|---|---|
| `gstc_cascade_Sb_200eV/docs/CASCADE_METHODOLOGY_v2.md` | the workflow (equil → PKA → cascade with Langevin layer → analysis), adaptive dt, SET velocity; analysis spheres must be centered on the damage, not the launch point (200 eV Sb: ~12 Å offset) |
| `docs/METHODS_radiation_damage.md` | snapshot Wigner–Seitz is unreliable here (500 eV Sb: 127 pairs at 6×6×6, 279 at 9×9×9; a no-PKA control reached 59); Steinhardt q₆ disorder count (r_c = 3.5 Å, per-species 1st-percentile thresholds calibrated on the hot crystal) and the healing time τ |
| `gstc_Tsweep_1keV/` (NVE), `gstc_species_1keV/`, `gstc_Csweep/` (paused), `gstc_pka_angular_sweep_1keV/` | 1 keV production campaigns (10×10×10, 466k atoms, cascade + control, 200–500 K); `the_method/` has their q₆/phase analysis |
| `post_SURF/gstc_C111_nozbl_boxsizing/` | without ZBL a PKA above ~1 keV loses only ~2 eV/Å in any direction: 5 keV crossed an N = 10 box ~2.5 times; 1 keV fits N = 10 (hence `MAX_PKA_EV` in `params/nequip_no_zbl.sh`) |
| `post_SURF/gstc_C111_zbl_boxsizing/README.md` | the containment criterion; box size per model and species at 10 keV; first-collision physics on ⟨111⟩; energy drift vs `DT_XMAX`; the pressure wave; the hot region not thermalized at 24 ps (10 keV); C–X short-range scan (below) |
| `post_SURF/gstc_C456_zbl_boxsizing/`, `gstc_Crand_zbl_boxsizing/` | ⟨111⟩ needs a smaller box than (4,5,6) (p = 0.01); 162 cascades in 6 random directions |
| `post_SURF/gstc_ws_check/README.md` | Wigner–Seitz on the full lattice: far-field background ~0 and controls ~0, against snapshot noise from C motion (dominant at ≤ 1 ps), hops into empty cation sites and mixing; needs r_in ≥ 15 Å |

**Open problems found there that apply here:**
- **C–(Ge/Sb/Te) at short range.** None of the four post-SURF models repelled C as hard as universal ZBL below
  ~0.75 Å, and some had unphysical wells (C–Sb −62 eV at 0.5 Å in `base_zbl`; C–Ge −107 eV at 0.4 Å in
  `super_short_cutoff`); fast C recoils flew hundreds of Å in every model. `short_range/` ports that scan (C pairs only there; all 10
  pairs here, since the largest energy errors came from head-on Ge–Ge and Sb–Ge collisions at 0.4–0.5 Å); on the
  undergraduates' saved scans `analysis/cascade_dimer.py` reproduces both wells. RUNBOOK.md, cascades step 1.
- **No electronic stopping** (no `fix electron/stopping`): in long low-stopping flights it would be nearly the only loss.
- **Launch recipe.** The undergraduates' 466k-atom runs needed 8 A100-80GB on 4 nodes (~60k atoms per GPU; 4 GPUs ran
  out of memory) and used `lammps_stable.sif` without Kokkos, launched with
  `mpirun --mca plm slurm --map-by ppr:2:node:pe=6` (`docs/MULTIRANK_LAUNCH_AND_TROUBLESHOOTING.md`). This repo's
  `common/run_lmp.sh` (Kokkos, `srun`) is validated on one node only.
