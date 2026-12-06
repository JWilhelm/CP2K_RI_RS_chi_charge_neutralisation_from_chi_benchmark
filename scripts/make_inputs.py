#!/usr/bin/env python3
"""Benchmark inputs for the CP2K PR on the charge neutralisation of chi at q = 0 from chi_PQ(q=0): RI-RS RPA energies and RI-RS G0W0
gaps of 3D and 2D crystals, PBE start. The PR acts on every k mesh that contains q = 0 (odd Monkhorst-Pack and Γ-centred
meshes); shifted even meshes are controls that must give identical numbers. The set is fixed before any run."""
import math

DFT = """&GLOBAL
  PROJECT {name}
  PRINT_LEVEL MEDIUM
  RUN_TYPE ENERGY
  &TIMINGS
    THRESHOLD 0.0
  &END TIMINGS
&END GLOBAL
&FORCE_EVAL
  &DFT
    BASIS_SET_FILE_NAME BASIS_ccGRB_UZH
    POTENTIAL_FILE_NAME GTH_POTENTIALS
    SORT_BASIS EXP
    &KPOINTS
      SCHEME {scheme}
{gamma}      PARALLEL_GROUP_SIZE -1
    &END KPOINTS
{poisson}    &MGRID
      CUTOFF 1000
      REL_CUTOFF 60
    &END MGRID
    &QS
      EPS_DEFAULT 1.0E-24
    &END QS
    &SCF
      ADDED_MOS -1
      EPS_EIGVAL {eps_eigval}
      CHOLESKY OFF
      EPS_SCF 1.0E-5
      MAX_SCF 200
      &MIXING
        METHOD BROYDEN_MIXING
        ALPHA 0.2
        BETA 0.5
      &END MIXING
    &END SCF
    &XC
      &XC_FUNCTIONAL PBE
      &END XC_FUNCTIONAL
{rpa}    &END XC
  &END DFT
{gw}  &SUBSYS
    &CELL
{cell}    &END CELL
    &COORD
{coord}    &END COORD
{kinds}  &END SUBSYS
&END FORCE_EVAL
"""

RPA = """      &WF_CORRELATION
        &RI_RS_RPA
          &AUTO_RI
            RI_AO_RATIO 3
          &END AUTO_RI
          &RI_RS
            &GRID_OPTIMIZATION
            &END GRID_OPTIMIZATION
          &END RI_RS
        &END RI_RS_RPA
      &END WF_CORRELATION
"""

GW = """  &PROPERTIES
    &BANDSTRUCTURE
      &GW
{eps_filter}        NUM_TIME_FREQ_POINTS 20
        &AUTO_RI
          RI_AO_RATIO 3
        &END AUTO_RI
        &RI_RS
          &GRID_OPTIMIZATION
          &END GRID_OPTIMIZATION
        &END RI_RS
      &END GW
    &END BANDSTRUCTURE
  &END PROPERTIES
"""

POISSON_2D = "    &POISSON\n      PERIODIC XY\n      POISSON_SOLVER ANALYTIC\n    &END POISSON\n"


def kind(el, basis, pot):
    return f"    &KIND {el}\n      BASIS_SET {basis}\n      POTENTIAL {pot}\n    &END KIND\n"


def fcc(a, atoms):
    h = a / 2
    cell = f"      A 0.0 {h:.8f} {h:.8f}\n      B {h:.8f} 0.0 {h:.8f}\n      C {h:.8f} {h:.8f} 0.0\n"
    coord = "".join(f"      {el} {x*a:.8f} {y*a:.8f} {z*a:.8f}\n" for el, x, y, z in atoms)
    return cell, coord


def hexagonal(a, c, frac, periodic="XYZ"):
    cell = (f"      A {a:.8f} 0.0 0.0\n      B {-a/2:.8f} {a*math.sqrt(3)/2:.8f} 0.0\n      C 0.0 0.0 {c:.8f}\n"
            f"      PERIODIC {periodic}\n")
    coord = "      SCALED T\n" + "".join(f"      {el} {x:.10f} {y:.10f} {z:.10f}\n" for el, x, y, z in frac)
    return cell, coord


def anatase(a=3.785, c=9.514, u=0.2081):
    # I4_1/amd, origin choice 1: Ti 4a, O 8e (0, 0, u), conventional cell with 12 atoms
    ti = [(0, 0, 0), (0, 0.5, 0.25)]
    o = [(0, 0, u), (0, 0.5, u + 0.25), (0.5, 0, 0.75 - u), (0.5, 0.5, 0.5 - u)]
    shift = lambda p: ((p[0] + 0.5) % 1, (p[1] + 0.5) % 1, (p[2] + 0.5) % 1)
    frac = [("Ti", *p) for p in ti + [shift(p) for p in ti]] + [("O", *(x % 1 for x in p)) for p in o + [shift(p) for p in o]]
    cell = f"      ABC {a:.6f} {a:.6f} {c:.6f}\n"
    coord = "      SCALED T\n" + "".join(f"      {el} {x:.10f} {y:.10f} {z:.10f}\n" for el, x, y, z in frac)
    return cell, coord


T = "T"  # ccGRB-T for RPA, ccGRB-D for GW


def kinds(q, size):
    return "".join(kind(el, f"ccGRB-{size}-q{n}", f"GTH-PBE-q{n}") for el, n in q)


dz_mos2 = 1.586 / 12.294  # S height above the Mo plane (fraction of c of bulk 2H-MoS2)
structures = {
    "Si": (fcc(5.431, [("Si", 0, 0, 0), ("Si", 0.25, 0.25, 0.25)]), [("Si", 4)], ""),
    "SiC": (fcc(4.358, [("Si", 0, 0, 0), ("C", 0.25, 0.25, 0.25)]), [("Si", 4), ("C", 4)], ""),
    "MgO": (fcc(4.211, [("Mg", 0, 0, 0), ("O", 0.5, 0.5, 0.5)]), [("Mg", 10), ("O", 6)], ""),
    "LiF": (fcc(4.010, [("Li", 0, 0, 0), ("F", 0.5, 0.5, 0.5)]), [("Li", 3), ("F", 7)], ""),
    "CaO": (fcc(4.811, [("Ca", 0, 0, 0), ("O", 0.5, 0.5, 0.5)]), [("Ca", 10), ("O", 6)], ""),
    "hBN": (hexagonal(2.504, 6.661, [("B", 1/3, 2/3, 0.25), ("N", 2/3, 1/3, 0.25),
                                    ("B", 2/3, 1/3, 0.75), ("N", 1/3, 2/3, 0.75)]), [("B", 3), ("N", 5)], ""),
    "MoS2_bulk": (hexagonal(3.160, 12.294, [("Mo", 1/3, 2/3, 0.25), ("S", 2/3, 1/3, 0.25 - dz_mos2),
                                            ("S", 2/3, 1/3, 0.25 + dz_mos2), ("Mo", 2/3, 1/3, 0.75),
                                            ("S", 1/3, 2/3, 0.75 - dz_mos2), ("S", 1/3, 2/3, 0.75 + dz_mos2)]),
                  [("Mo", 14), ("S", 6)], ""),
    "MoS2_mono": (hexagonal(3.160, 20.0, [("Mo", 1/3, 2/3, 0.5), ("S", 2/3, 1/3, 0.5 - 1.586/20.0),
                                          ("S", 2/3, 1/3, 0.5 + 1.586/20.0)], periodic="XY"),
                  [("Mo", 14), ("S", 6)], POISSON_2D),
    "anatase": (anatase(), [("Ti", 12), ("O", 6)], ""),
}

# name: (structure, method, mesh). Mesh labels: o = odd Monkhorst-Pack (contains Γ), g = Γ-centred,
# s = shifted even Monkhorst-Pack (no q = 0: control, numbers must not change)
runs = [
    ("Si", "rpa", "o5"), ("Si", "rpa", "o7"), ("Si", "rpa", "g6"), ("Si", "rpa", "s6"),
    ("SiC", "rpa", "o5"), ("SiC", "rpa", "o7"),
    ("MgO", "rpa", "o5"), ("MgO", "rpa", "o7"), ("MgO", "rpa", "s6"),
    ("LiF", "rpa", "o5"), ("LiF", "rpa", "o7"),
    ("CaO", "rpa", "o5"),
    ("hBN", "rpa", "o5_5_3"),
    ("MoS2_bulk", "rpa", "o5_5_1"),
    ("anatase", "rpa", "o3_3_1"),
    ("Si", "gw", "o5"), ("Si", "gw", "s4"),
    ("MgO", "gw", "o5"), ("LiF", "gw", "o5"),
    ("MoS2_mono", "gw", "o5_5_1"),
    ("anatase", "gw", "o3_3_1"),
]
# Convergence of the screening of χ (GW EPS_FILTER, default 1E-8) for the GW cases whose gap changed between the two binaries:
# which of the two codes is closer at the default to the converged gap
eps_filter_runs = [("MgO", "gw", "o5", e) for e in ("1.0E-10", "1.0E-12")] + \
                  [("anatase", "gw", "o3_3_1", e) for e in ("1.0E-10", "1.0E-12")]


def scheme(label):
    dims = [int(x) for x in label[1:].split("_")]
    n = dims * 3 if len(dims) == 1 else dims
    gamma = "      GAMMA_CENTERED T\n" if label[0] == "g" else ""
    return f"MONKHORST-PACK {n[0]} {n[1]} {n[2]}", gamma


def check_distances(cell_coord, name):
    """Smallest interatomic distance (Å) as a sanity check of the structures."""
    import itertools
    cell_txt, coord_txt = cell_coord
    rows = [l.split() for l in cell_txt.splitlines()]
    if rows[0][0] == "ABC":
        a, b, c = (float(x) for x in rows[0][1:4])
        h = [[a, 0, 0], [0, b, 0], [0, 0, c]]
    else:
        h = [[float(x) for x in r[1:4]] for r in rows if r[0] in "ABC"]
    pos = [[float(x) for x in l.split()[1:4]] for l in coord_txt.splitlines() if "SCALED" not in l]
    to_cart = lambda f: [sum(f[k] * h[k][m] for k in range(3)) for m in range(3)]
    cart = [to_cart(p) for p in pos] if "SCALED T" in coord_txt else pos
    dmin = min(math.dist(cart[i], [cart[j][m] + to_cart(t)[m] for m in range(3)])
               for i in range(len(cart)) for j in range(len(cart))
               for t in itertools.product(range(-1, 2), repeat=3) if i != j or any(t))
    print(f"{name:12s} smallest distance {dmin:.3f} A")


def write_all():
    for s in structures:
        check_distances(structures[s][0], s)
    for struct, method, mesh, eps_filter in [r + (None,) for r in runs] + eps_filter_runs:
        (cell, coord), q, poisson = structures[struct]
        name = f"{method}_{struct}_{mesh}" + (f"_ef{eps_filter[-2:]}" if eps_filter else "")
        sch, gamma = scheme(mesh)
        # LiF in ccGRB: the diffuse Li functions are nearly linearly dependent; with EPS_EIGVAL 1E-11 the energy converges
        # to 1E-9 Ha but the density keeps changing along those AO combinations (residual ~10 after 200 steps)
        eps_eigval = "1.0E-8" if struct == "LiF" else "1.0E-11"
        text = DFT.format(eps_eigval=eps_eigval, name=name, scheme=sch, gamma=gamma, poisson=poisson, cell=cell, coord=coord,
                          kinds=kinds(q, "T" if method == "rpa" else "D"),
                          rpa=RPA if method == "rpa" else "",
                          gw=GW.format(eps_filter=f"        EPS_FILTER {eps_filter}\n" if eps_filter else "") if method == "gw" else "")
        open(f"inputs/{name}.inp", "w").write(text)
        print(name, sch, gamma.strip())


if __name__ == "__main__":
    write_all()
