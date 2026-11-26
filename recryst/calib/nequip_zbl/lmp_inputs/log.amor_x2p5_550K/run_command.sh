#!/bin/bash
# Recorded 2026-11-25 17:01:39 by common/record_inputs.sh; reference copy, not used to submit.
# The input as run is in.calib in this directory; the command reads the original path.
cd /scratch/gilbreth/rapplet/cgst_allegro_sims/recryst/calib/nequip_zbl
/scratch/gilbreth/rapplet/cgst_allegro_sims/common/run_lmp.sh 2 -in ../in.calib -log log.amor_x2p5_550K -var root /scratch/gilbreth/rapplet/cgst_allegro_sims -var src /scratch/gilbreth/rapplet/cgst_allegro_sims/meltquench/runs/nequip_zbl/x2p5_q10_r1/amorphous_300K.data -var T 550 -var tag amor_x2p5_550K -var seed 1560351 -var dt 0.002 -var minimize 0 -var model /scratch/gilbreth/rapplet/cgst_allegro_sims/models/nequip_zbl.N.nequip.pt2 
