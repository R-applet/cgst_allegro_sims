#!/bin/bash -l
#SBATCH -A perc
#SBATCH --qos=normal
#SBATCH --partition=a100-40gb
#SBATCH --nodes=1
#SBATCH --gpus-per-node=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH -t 01:00:00
#SBATCH --job-name=cgst-dimer
#SBATCH --output=slurm-dimer-%j.out
# Dimer scans of all 10 element pairs for MODEL_ID (RUNBOOK.md, cascades step 1), then the comparison with universal ZBL:
#   cd cascades/short_range && sbatch --export=ALL,MODEL_ID=nequip_zbl submit.sh
# Output: cascades/runs/<MODEL_ID>/dimer/dimer_<A>-<B>.dat; then on the login node (env/cgst-ana), from the repository root:
#   python analysis/cascade_dimer.py cascades/runs/*/dimer/
set -euo pipefail
cd $SLURM_SUBMIT_DIR
ROOT=$(realpath ../..)
source $ROOT/common/defaults.sh           # MODEL_ID, MODEL (per node type)
OUT=$ROOT/cascades/runs/$MODEL_ID/dimer
mkdir -p $OUT && cd $OUT
names=(x Ge Sb Te C)
for ti in 1 2 3 4; do
    for tj in $(seq $ti 4); do
        f=dimer_${names[$ti]}-${names[$tj]}.dat
        $ROOT/common/run_lmp.sh 1 -in $ROOT/cascades/short_range/in.dimer -log log.dimer_${names[$ti]}-${names[$tj]} \
            -screen none -var root $ROOT -var model $MODEL -var ti $ti -var tj $tj -var out $f
    done
done
echo "done: $(ls dimer_*.dat | wc -l) pairs in $OUT"
