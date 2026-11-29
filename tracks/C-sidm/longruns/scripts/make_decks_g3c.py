#!/usr/bin/env python3
"""Decks of G3 steps 1c and 1c' for the unstable member 0.60 (scope/SCOPE_G3.md section 2a;
independent review g3/scope_review/SCOPE_REVIEW.md S1 and section 4 order 1-2; ruling
coord/DECISIONS/0056 item 4; predictions JOURNAL 2026-11-29T08:5xZ, batch 45).

The deck of G3A-60 (G3A_tmb01_Z0p6000_N1e6_s1_kin, mesh A = M/8, run C-20261128-155317-6cf328f)
on two other meshes, with the same model, seed, particle file, table, gauge, deposit and
finder settings (no start scan, no trapped_tol: the estimator of step 1a is compared across
meshes as it was run; the review's B1 says no deck sets trapped_tol before its floor is
measured):

  G3M4_tmb01_Z0p6000_N1e6_s1_kin   mesh C: cells of M/4 inside |x|_inf < 7.9 M (refined_region2,
                                   level 7, removed); dt = M/16, so the cycle cadences halve
  G3M16_tmb01_Z0p6000_N1e6_s1_kin  mesh B: cells of M/16 inside |x|_inf < 1.95 M (refined_region3,
                                   level 8, the geometry of the G2 deck A16N_y0p32400_N1e6_s1_kin);
                                   dt = M/64, so the cycle cadences double

Cadences in time are those of G3A-60: history every 0.25 M, a finder search every 1 M, a
cstat record every 1 M, trajectories every 25 M, restart every 10 M, tlim 600 M.

    python3 make_decks_g3c.py [--check]
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
INP = os.path.normpath(os.path.join(HERE, "..", "inputs"))
SRC = "G3A_tmb01_Z0p6000_N1e6_s1_kin.athinput"

REGION2 = """<refined_region2>
level = 7          # drift package: cells of M/8 inside |x|_inf < 3.9 M (SCAN.md block B, mesh leg)
x1min = -3.9
x1max = 3.9
x2min = -3.9
x2max = 3.9
x3min = -3.9
x3max = 3.9

"""
REGION3 = """<refined_region3>
level = 8          # G3 step 1c: cells of M/16 inside |x|_inf < 1.95 M (geometry of A16N_y0p32400_N1e6_s1_kin)
x1min = -1.95
x1max = 1.95
x2min = -1.95
x2max = 1.95
x3min = -1.95
x3max = 1.95

"""
# key = value at dt = M/32 on mesh A; scaled by the ratio of steps per M
CADENCE = [("ndiag            = ", 1600), ("hist_dcycle      = ", 8), ("cstat_dcycle     = ", 32),
           ("traj_dcycle      = ", 800), ("find_every          = ", 32)]


def sub1(text, old, new):
    n = text.count(old)
    if n != 1:
        sys.exit(f"make_decks_g3c: '{old[:60]}' occurs {n} times, expected once")
    return text.replace(old, new)


def deck(mesh):
    t = open(os.path.join(INP, SRC)).read()
    if mesh == "C":
        name, fac, what = "G3M4_tmb01_Z0p6000_N1e6_s1_kin", 0.5, "mesh C: cells of M/4 inside 7.9 M (no level 7)"
        t = sub1(t, REGION2, "")
    else:
        name, fac, what = "G3M16_tmb01_Z0p6000_N1e6_s1_kin", 2.0, "mesh B: cells of M/16 inside 1.95 M (level 8)"
        t = sub1(t, REGION2, REGION2 + REGION3)
    for key, val in CADENCE:
        t = sub1(t, f"{key}{val}", f"{key}{int(val * fac)}")
    t = t.replace("at dt = M/32", f"at dt = M/{int(32 * fac)}")
    t = sub1(t, "problem          = F21 b = 0.1 thermal core G3A_tmb01_Z0p6000_N1e6_s1_kin",
             f"problem          = F21 b = 0.1 thermal core {name}")
    head = (f"# longruns {name} (G3 step 1{'c' if mesh == 'B' else chr(39)}, make_decks_g3c.py; scope/SCOPE_G3.md 2a,"
            f" review S1): the deck of G3A-60\n# (G3A_tmb01_Z0p6000_N1e6_s1_kin, mesh A = M/8) on {what};"
            f" cycle cadences scaled by {fac:g} so that the cadences in time are equal. Do not edit by hand.\n")
    return name, head + t


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="compare with the committed decks, write nothing")
    a = ap.parse_args()
    bad = 0
    for mesh in ("C", "B"):
        name, text = deck(mesh)
        path = os.path.join(INP, name + ".athinput")
        if a.check:
            same = os.path.exists(path) and open(path).read() == text
            print(("same " if same else "DIFFERS ") + path)
            bad += not same
        else:
            with open(path, "w") as f:
                f.write(text)
            print("wrote", path)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
