# Periodic RI-RS RPA and GW in CP2K: charge neutralisation of χ at q = 0 taken from χ(q = 0)

Benchmark of a CP2K pull request for periodic RI-RS RPA and GW with k-points (`gw_ri_rs_small_cell_full_kp_utils.F`).
The RI fit gives the occupied-virtual pair densities of q = 0 a small spurious charge. The code removes it from χ(q).
The two quantities it needs at q = 0, v0ᴴ χ(0) v0 and χ(0) v0 (v0 = M(0)⁻¹ ĉ/|ĉ|, the charge vector in the RI metric), are:

- in the current CP2K master (ac741e6bd2): computed by a separate sum over occupied and virtual orbitals (`compute_charge_leak_q0`; renamed `charge_leak_q0_from_orbitals` by the PR),
- with the PR: taken from χ_PQ(q = 0, iω) itself (`charge_leak_q0_from_chi`), on every k mesh that contains q = 0 (odd Monkhorst-Pack and
  Γ-centred meshes).

Shifted even meshes do not contain q = 0 and keep the orbital sums. Both ways give the same numbers up to the screening
of χ. With the PR, the RPA energy depends on the orbitals only through χ_PQ(q, iω), which is what analytic RPA forces
and stress need.

All runs: PBE, GTH-PBE pseudopotentials, AUTO_RI with RI_AO_RATIO 3, Noctua 2 (PC2), 8 MPI ranks × 8 OpenMP threads.
Both binaries are built from the same source tree (the current CP2K master ac741e6bd2, with and without `patch/`).
RPA uses ccGRB-T and GW (G0W0, 20 time and frequency points) uses ccGRB-D.
Meshes: `o5` = 5x5x5 Monkhorst-Pack (odd, contains q = 0), `g6` = 6x6x6 Γ-centred, `s4`/`s6` = shifted even meshes (controls).
The anatase mesh is 3x3x1, h-BN 5x5x3, 2H-MoS₂ 5x5x1 and the MoS₂ monolayer 5x5x1.

## Result

Without RI-RS grid optimisation, the current CP2K master and the PR agree in every case: RPA E_c, E^EXX and total energy
within 1·10⁻⁹ Ha (≤ 0.0001 meV), and G0W0 gaps within 1 meV (CP2K prints the gaps with 3 decimals). Each binary was run
twice (`runs/no_grid_optimization/run1`, `run2`).

| LiF 5x5x5 | current CP2K master | with the PR |
|---|---|---|
| RPA E_c (Ha), run 1 | −0.4510372252 | −0.4510372254 |
| RPA E_c (Ha), run 2 | −0.4510372253 | −0.4510372275 |
| G0W0 gap (eV), run 1 | 14.303 | 14.302 |
| G0W0 gap (eV), run 2 | 14.302 | 14.302 |

With RI-RS grid optimisation (default `&GRID_OPTIMIZATION`), all 15 RPA cases (`runs/rpa`) also agree within 1·10⁻⁹ Ha.
The G0W0 gaps, however, differ between two runs of the same binary: the current CP2K master gives 14.289 and 14.274 eV
for LiF (HF gap 22.413 and 22.412 eV) and 8.118 and 8.115 eV for MgO (`runs/gw`, `runs/gw_repeat`). The HF gap does not
contain χ, so these differences come from the grid optimisation, not from the PR. The differences between the two
binaries in these runs (LiF −13 and +22 meV, MgO −3 and +2 meV) are of the same size.

Run time is unchanged; the separate orbital sum of the current CP2K master (0.1–2.7 s per run) is no longer needed.
Regression tests of the five RI-RS directories (rpa-realspace-kp, gw-realspace-kp, gw-realspace,
rtbse-linearized-rirs, gw-kpoints): 142 of 142 correct with both binaries, no reference value changes.

## Contents

- `table_all_cases.txt`: all test cases, current CP2K master vs PR (energies, HF and G0W0 gaps, run times, time of
  the q = 0 step), plus the comparison of two runs of the current CP2K master.
- `patch/`: the change (`git diff` on the current CP2K master ac741e6bd2).
- `inputs/`: inputs with RI-RS grid optimisation; `*_ef10`, `*_ef12`: GW with EPS_FILTER 1E-10 and 1E-12 (default 1E-8).
- `inputs_no_grid_optimization/`: the same inputs without `&GRID_OPTIMIZATION` (tabulated RI-RS grid).
- `runs/<set>/current_master/`, `runs/<set>/with_PR/`: outputs (`.out`), standard output (`.log`) and band-structure files.
  Sets: `rpa` (15 RPA cases), `gw` (6 G0W0 cases), `gw_repeat` (the same 6 again), `gw_eps_filter`,
  `no_grid_optimization/run1` and `run2`, `pilot` (Si 5x5x5 RPA and GW).
  `runs/gw/failed_eps_eigval_1e-11/`: the first LiF G0W0 run of the current CP2K master with SCF EPS_EIGVAL 1E-11
  (ccGRB-D), whose SCF did not converge (nearly linearly dependent diffuse Li functions); all LiF inputs then use
  EPS_EIGVAL 1E-8 for both binaries.
- `regtests/`: regression test output of both binaries.
- `scripts/`: `make_inputs.py` (all inputs, structures, the fixed list of cases), `run_pairs.sbatch` (runs each input
  with both binaries), `regtest.sbatch`, `collect.py` (writes the tables).
