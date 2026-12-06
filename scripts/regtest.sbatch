#!/bin/bash
# RI-RS RPA/GW regtest directories with binary runtime_<tag> (master = the current CP2K master, s5 = with the PR), 2 ranks x 2 threads per test
# Usage: sbatch regtest.sbatch <tag>
#SBATCH -N 1 --exclusive --mem=0 --no-requeue -t 02:00:00 -p normal
module --force purge >/dev/null 2>&1; module load DefaultModules toolchain/foss/2025b >/dev/null 2>&1
B=/scratch/hpc-prf-metdyn/eprop2d1_Jan/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp/0000_build_s5
L=/scratch/hpc-prf-metdyn/eprop2d1_Jan/54_Claude/gw_p43_rpa_rirs_small_cell_full_kp/0000_build_libint_l7/install/lib
PY=/opt/software/pc2/EB-SW/software/Python/3.13.5-GCCcore-14.3.0/bin/python3
TAG=$1
cd $B/tree/source/tests
LD_LIBRARY_PATH=$B/runtime_$TAG:$L:$LD_LIBRARY_PATH $PY do_regtest.py --maxtasks 128 --mpiranks 2 --ompthreads 2 --timeout 1800 \
  --mpiexec "mpiexec --bind-to none -n {N}" --cp2kdatadir $B/tree/source/data --workbasedir $B/regtest_$TAG \
  --restrictdir QS/regtest-rpa-realspace-kp --restrictdir QS/regtest-gw-realspace-kp \
  --restrictdir QS/regtest-gw-realspace --restrictdir QS/regtest-rtbse-linearized-rirs --restrictdir QS/regtest-gw-kpoints \
  --skip_unittests $B/runtime_$TAG psmp
