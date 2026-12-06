#!/usr/bin/env python3
"""Collect E^EXX, E_c and E_total (RPA) or HF and G0W0 gaps (GW) of current_master/ and with_PR/ outputs,
the difference PR - master in meV, and the wall times. Usage: collect.py <run dir>  (writes table_all_cases.txt)"""
import glob
import os
import re
import sys

HA = 27211.386245988  # meV


def last_float(text, pattern, col):
    hits = [l for l in text.splitlines() if pattern in l]
    return float(hits[-1].split()[col - 1]) if hits else None


def walltime(text):
    m = re.findall(r"^ CP2K +1 +[\d.]+ +[\d.]+ +[\d.]+ +[\d.]+ +([\d.]+)", text, re.M)
    return float(m[-1]) if m else None


def routine_time(text, name):
    m = re.findall(rf"^ {name} +\d+ +[\d.]+ +[\d.]+ +[\d.]+ +[\d.]+ +([\d.]+)", text, re.M)
    return float(m[-1]) if m else 0.0


def values(path):
    text = open(path).read()
    ok = "PROGRAM ENDED" in text
    v = {"ok": ok, "time": walltime(text),
         "leak": routine_time(text, "compute_charge_leak_q0") + routine_time(text, "charge_leak_from_chi_q0")}
    v["exx"] = last_float(text, "RI-RS-RPA| Exact exchange energy", 6)
    v["ec"] = last_float(text, "RI-RS-RPA| RPA correlation energy", 6)
    v["etot"] = last_float(text, "ENERGY| Total FORCE_EVAL", 9)
    v["gap_ind"] = last_float(text, "G0W0 indirect band gap", 6)
    v["gap_dir"] = last_float(text, "G0W0 direct band gap", 6)
    v["gap_hf"] = last_float(text, "Hartree-Fock with SCF orbitals indirect band gap", 9)
    return v


def main():
    run = sys.argv[1]
    lines = []
    head = (f"{'case':28s} {'quantity':10s} {'current master':>18s} {'with PR':>18s} {'PR - master':>12s}  unit"
            f"   {'t_master/s':>10s} {'t_PR/s':>8s} {'t_leak m/PR (s)':>16s}")
    lines.append(head)
    for out in sorted(glob.glob(f"{run}/current_master/*.out")):
        name = os.path.basename(out)[:-4]
        pr = f"{run}/with_PR/{name}.out"
        if not os.path.exists(pr):
            lines.append(f"{name:28s} PR output missing")
            continue
        m, p = values(out), values(pr)
        if not (m["ok"] and p["ok"]):
            lines.append(f"{name:28s} not finished: master {m['ok']}, PR {p['ok']}")
            continue
        t = f"   {m['time']:10.1f} {p['time']:8.1f} {m['leak']:7.1f}/{p['leak']:<7.1f}"
        if name.startswith("rpa"):
            for q, label in (("exx", "E^EXX"), ("ec", "E_c"), ("etot", "E_total")):
                d = (p[q] - m[q]) * HA
                lines.append(f"{name:28s} {label:10s} {m[q]:18.10f} {p[q]:18.10f} {d:12.4f}  Ha/meV" + (t if q == "etot" else ""))
        else:
            for q, label in (("gap_hf", "HF gap"), ("gap_ind", "gap ind."), ("gap_dir", "gap dir.")):
                d = (p[q] - m[q]) * 1000
                lines.append(f"{name:28s} {label:10s} {m[q]:18.4f} {p[q]:18.4f} {d:12.1f}  eV/meV" + (t if q == "gap_dir" else ""))
    open(f"{run}/table_all_cases.txt", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
