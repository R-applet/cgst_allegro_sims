#!/bin/bash -l
#SBATCH -A perc
#SBATCH --qos=normal
#SBATCH --partition=a100-40gb
#SBATCH --nodes=1
#SBATCH --gpus-per-node=2
#SBATCH --ntasks-per-node=2
#SBATCH --cpus-per-task=4
#SBATCH --mem=64G
#SBATCH -t 04:00:00
#SBATCH --job-name=cgst-cascade
#SBATCH --output=slurm-%A_%a.out
# One cascade (and/or its no-PKA control) per array task, after equilibrating the crystal if it is not there yet.
#   one sample cascade:                    sbatch --array=1 submit.sh
#   equilibrate only (before an array):    sbatch --array=0 --export=ALL,STAGE=equil submit.sh
#   replicas 1-5 after that:               sbatch --array=1-5 --dependency=afterok:<equil job> submit.sh
#   matched controls:                      ... --export=ALL,MODE=control (or MODE=both: cascade then control)
#   another model / energy / species:      --export=ALL,MODEL_ID=rushik_zbl_pairwise,PKA_EV=500,PKA_SPECIES=Ge
# Array index = replica r. r = 1 launches from LAUNCH (params; center), r >= 2 from a random point in the central
# 24.12 A cube with seed r (find_pka.py), so a replica set samples sites (post-SURF r01-r10 did the same). The
# direction is PKA_DIR for every replica (PKA_DIR=random: a random direction per replica, seed r).
# MODEL_ID defaults to nequip_no_zbl (common/model.sh), which has no short-range repulsion: cascades should name a ZBL
# model, --export=ALL,MODEL_ID=nequip_zbl (or rushik_zbl_pairwise).
# Settings: cascades/params/<MODEL_ID>.sh (MODEL_ID from common/model.sh); the environment overrides each one.
# Run directories (runs/ is not tracked):
#   runs/<MODEL_ID>/<CELL>_<SIZE>_<TEMP>K/equil/                         in.equil: equil.data, equil_snap.dump
#   runs/<MODEL_ID>/<CELL>_<SIZE>_<TEMP>K/<SPECIES><E>eV_d<dir>_r<r>/    in.cascade: find_pka.log, <out>_*.dump, logs
# Then on the login node (env/cgst-ana): analysis/cascade_extent.py and analysis/cascade_ws.py (RUNBOOK.md, cascades).
set -euo pipefail
cd $SLURM_SUBMIT_DIR
ROOT=$(realpath ..)
STAGE=${STAGE:-all}     # equil | all (equil if missing, then the cascade)
MODE=${MODE:-cascade}   # cascade | control | both
source $ROOT/common/defaults.sh               # DT, MODEL_ID, MODEL (per node type)
source $ROOT/cascades/params/$MODEL_ID.sh     # CELL SIZE NGPU TEMP PKA_* LAUNCH DT_XMAX NSTEP_* TC_PS SHELL [MAX_PKA_EV]
[ "$SLURM_NTASKS" = "$NGPU" ] || {
    echo "this job has $SLURM_NTASKS ranks, params NGPU=$NGPU: submit with --gpus-per-node=$NGPU --ntasks-per-node=$NGPU" >&2
    exit 1; }
if [ -n "${MAX_PKA_EV:-}" ] && awk "BEGIN{exit !($PKA_EV > $MAX_PKA_EV)}"; then
    echo "PKA_EV=$PKA_EV is above MAX_PKA_EV=$MAX_PKA_EV for $MODEL_ID (params: no short-range repulsion)" >&2; exit 1
fi
DATA=$ROOT/structures/$SIZE/$CELL.data
[ -e $DATA ] || { echo "no $DATA: python structures/build_supercells.py --nrep ${SIZE:0:1}" >&2; exit 1; }

BASE=$ROOT/cascades/runs/$MODEL_ID/${CELL}_${SIZE}_${TEMP}K
EQ=$BASE/equil
if [ ! -e $EQ/equil.data ]; then
    mkdir -p $EQ && cd $EQ
    # one equilibration per crystal: refuse to start a second one beside a running one
    if ! mkdir equil.lock 2>/dev/null; then
        echo "$EQ/equil.lock exists: another job is equilibrating this crystal (or one died: remove the lock)" >&2; exit 1
    fi
    $ROOT/common/run_lmp.sh $SLURM_NTASKS -in $ROOT/cascades/in.equil -log log.equil \
        -var root $ROOT -var model $MODEL -var dt $DT -var cell $CELL -var size $SIZE -var temp $TEMP \
        -var seed $((87654 + TEMP))
    rmdir equil.lock
fi
[ $STAGE = equil ] && exit 0

r=${SLURM_ARRAY_TASK_ID:-1}
[ "$r" -ge 1 ] || { echo "array index = replica, from 1 (index 0 only with STAGE=equil)" >&2; exit 1; }
if [ $r = 1 ]; then launch=(--launch-point $LAUNCH); else launch=(--launch-point random); fi
launch+=(--seed $r)     # used only by random launch points / directions
dtag=$([ "$PKA_DIR" = random ] && echo rand || echo ${PKA_DIR//,/})
RUN=$BASE/${PKA_SPECIES}${PKA_EV}eV_d${dtag}_r${r}
mkdir -p $RUN && cd $RUN
read -r PKA_ID PKA_TYPE PX PY PZ VX VY VZ < <(python3 $ROOT/cascades/find_pka.py --data $EQ/equil_snap.dump \
    --energy $PKA_EV --species $PKA_SPECIES --direction $PKA_DIR "${launch[@]}" 2> find_pka.log)
cat find_pka.log
case $MODE in cascade) outs=(cascade) ;; control) outs=(control) ;; both) outs=(cascade control) ;;
    *) echo "MODE must be cascade, control or both" >&2; exit 1 ;; esac
for out in "${outs[@]}"; do
    $ROOT/common/run_lmp.sh $SLURM_NTASKS -in $ROOT/cascades/in.cascade -log log_$out.lammps \
        -var root $ROOT -var model $MODEL -var equil $EQ/equil.data -var out $out \
        -var pka_id $PKA_ID -var pka_vx $VX -var pka_vy $VY -var pka_vz $VZ \
        -var dt_xmax $DT_XMAX -var nstep_a $NSTEP_A -var nstep_b $NSTEP_B -var halt_hot ${HALT_HOT:-0} \
        -var tc_ps $TC_PS -var shell $SHELL -var temp $TEMP -var lseed $((54321 + r))
done
