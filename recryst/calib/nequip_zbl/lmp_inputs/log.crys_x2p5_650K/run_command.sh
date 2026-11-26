#!/bin/bash
# Recorded 2026-11-25 16:15:43 by common/record_inputs.sh; reference copy, not used to submit.
# The input as run is in.calib in this directory; the command reads the original path.
cd /scratch/gilbreth/rapplet/cgst_allegro_sims/recryst/calib/nequip_zbl
/scratch/gilbreth/rapplet/cgst_allegro_sims/common/run_lmp.sh 2 -in ../in.calib -log log.crys_x2p5_650K -var root /scratch/gilbreth/rapplet/cgst_allegro_sims -var src /scratch/gilbreth/rapplet/cgst_allegro_sims/structures/444/x2p5.data -var T 650 -var tag crys_x2p5_650K -var seed 680153 -var dt 0.002 -var minimize 1 -var model /scratch/gilbreth/rapplet/cgst_allegro_sims/models/nequip_zbl.N.nequip.pt2 
