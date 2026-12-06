#!/bin/bash
# Benchmark on Noctua 2: each input is run with the current CP2K master (binary runtime_master) and with the PR
# (binary runtime_s5), both built from the current CP2K master ac741e6bd2, into current_master/ and with_PR/.
# NLANES parallel lanes of 8 MPI ranks x 8 threads, each lane sequential, stopped at the first failed run.
# Usage: sbatch -D <run dir> --export=ALL,NLANES=2 run_pairs.sbatch <input1> <input2> ...
#SBATCH -N 1 --ntasks-per-node=16 --cpus-per-task=8 --exclusive --mem=0 --no-requeue
module --force purge >/dev/null 2>&1; module load DefaultModules toolchain/foss/2025b >/dev/null 2>&1
B=/scratch/hpc-prf-metdyn/eprop2d1_Jan/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp/0000_build_s5
L=/scratch/hpc-prf-metdyn/eprop2d1_Jan/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp/0000_build_libint_l7/install/lib
export CP2K_DATA_DIR=$B/tree/source/data OMP_NUM_THREADS=8 OMP_PLACES=cores OMP_PROC_BIND=close \
  OPENBLAS_NUM_THREADS=1 OMP_STACKSIZE=256M
NLANES=${NLANES:-2}
MEM=$((230 / NLANES))G  # the job gets 240000 MB = 234 GiB
mkdir -p current_master with_PR
inputs=("$@")
lane() {
  for ((i = $1; i < ${#inputs[@]}; i += NLANES)); do
    p=${inputs[$i]}
    for v in current_master with_PR; do b=${v/current_master/master}; b=${b/with_PR/s5}
      (cd $v && LD_LIBRARY_PATH=$B/runtime_$b:$L:$LD_LIBRARY_PATH srun --exact -n 8 -c 8 --mem=$MEM --cpu-bind=cores \
        $B/runtime_$b/cp2k.psmp -i ../inputs/$p.inp -o $p.out > $p.log 2>&1)
      grep -q "PROGRAM ENDED" $v/$p.out || { echo "$v/$p failed, lane $1 stopped" >&2; return 1; }
    done
  done
}
for ((l = 0; l < NLANES; l++)); do lane $l & done
wait
