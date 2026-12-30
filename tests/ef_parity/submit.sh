#!/bin/bash -l
#SBATCH -A perc
#SBATCH --qos=normal
#SBATCH --partition=a100-40gb
#SBATCH --nodes=1
#SBATCH --gpus-per-node=1
#SBATCH --ntasks-per-node=1
#SBATCH --cpus-per-task=8
#SBATCH --mem=48G
#SBATCH -t 00:15:00
#SBATCH --job-name=cgst-parity
#SBATCH --output=slurm-%j.out
# Model vs DFT energies and forces on the held-out test set (ef_parity.py) for every model in MODELS, about 1 min each.
# Eager checkpoint, so no AOT model file is involved and any sm_80 node works.
#   sbatch submit.sh;  sbatch --export=ALL,MODELS=nequip_zbl submit.sh
cd $SLURM_SUBMIT_DIR
module load cuda/12.6.0
export NEQUIP_FLOAT64_MODEL_TOL=1e-10
rc=0
for m in ${MODELS:-nequip_no_zbl nequip_zbl rushik_zbl_pairwise}; do
    ( export MODEL_ID=$m; source ../../common/model.sh      # CKPT, MODEL_SRC, SIF, TESTSET (exported into the container)
      apptainer exec --nv --bind /depot,/scratch --env PYTHONPATH=$MODEL_PYTHONPATH $SIF python ef_parity.py ) || rc=1
done
exit $rc
