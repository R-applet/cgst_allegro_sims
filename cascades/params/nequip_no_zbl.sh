# Cascade design numbers for MODEL_ID=nequip_no_zbl, each with where it came from. Sourced by cascades/submit.sh.
# PROVISIONAL: no cascade has run with this model yet. The numbers are the SURF 2026 / post-SURF ones
# (cascades/README.md, "Prior work"), which used other potentials (the 0715_* ZBL models and ZBL_stress-0); the first
# runs must pass the checks in RUNBOOK.md (cascades) before this line is removed.
# Environment variables of the same name override these for one submission (e.g. --export=ALL,PKA_EV=500).

CELL=${CELL:-x1}            # 1.07 at.% C, the SURF base cell (the same 466-atom cell: 102 Ge, 103 Sb, 256 Te, 5 C)
SIZE=${SIZE:-555}           # 5x5x5 = 58,250 atoms, L ~ 121 A. A 1 keV ZBL cascade spans tens of A (SURF: 1 keV Sb
                            #   range ~17 A, damage within ~45 A of its centroid), so 555 holds it with the 8 A layer;
                            #   analysis/cascade_extent.py checks every run. 10 keV needs N >= 10-13 (README, box size)
NGPU=${NGPU:-2}             # 2 A100-40GB: ~29k atoms per GPU, ~32 GB each by the 444 scaling (recryst/README.md)
TEMP=${TEMP:-300}           # K, equilibration and Langevin layer
PKA_SPECIES=${PKA_SPECIES:-Sb}
PKA_EV=${PKA_EV:-1000}      # eV: the SURF production energy (gstc_Tsweep_1keV, gstc_species_1keV)
PKA_DIR=${PKA_DIR:-1,1,1}   # the paper's shared direction, decided 2026-10-13 (post_SURF/README.md); SURF used 1,3,5
LAUNCH=${LAUNCH:-center}    # replica 1; replicas r >= 2 launch from a random point with seed r (submit.sh)
DT_XMAX=${DT_XMAX:-0.02}    # A/step. 0.05 (SURF) left -255..+63 eV drift over 168 post-SURF runs, mostly in head-on
                            #   collisions at <= 0.5 A; 0.02 cut it to <= 5 eV in 4 of 5 reruns at ~2.5x the ballistic cost
NSTEP_A=${NSTEP_A:-2000}    # block A (dump every 20 steps), as SURF
NSTEP_B=${NSTEP_B:-10000}   # block B (dump every 100 steps), as SURF 1 keV
TC_PS=${TC_PS:-20}          # ps of recovery at 1 fs. SURF ran 30; the hot region had not thermalized at 24 ps at 10 keV
SHELL=${SHELL:-8}           # A, Langevin layer (0.1 ps damping) at the box faces: SURF gstc_cascade_Sb_200eV; without it
                            #   the pressure wave crosses the periodic box and returns (post-SURF, ~8 ps period at N=10)
MAX_PKA_EV=1000             # no short-range repulsion: post-SURF no_zbl lost only ~2 eV/A above ~1 keV and crossed an
                            #   N=10 box 2.5 times at 5 keV (gstc_C111_nozbl_boxsizing). submit.sh refuses PKA_EV above
                            #   this; at <= 1 keV compare with the ZBL models before trusting the result
