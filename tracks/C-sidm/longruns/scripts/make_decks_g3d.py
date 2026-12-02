#!/usr/bin/env python3
"""Decks of G3 batch 46 (scope/SCOPE_G3.md section 0b, S1 order: 0.56 on mesh B with tlim 800 M,
then step 1b, seeds 2 and 3 of the 0.56 and 0.60 members on mesh A; ruling 0057 item 3: the
finder's angular grid is stated and set to the grid found converged offline; predictions
JOURNAL 2026-12-01, batch 46).

From the step-1a decks (make_decks_g3a.py) of the b = 0.1 members 0.56 and 0.60 on mesh A (M/8):

  G3M16_tmb01_Z0p5600_N1e6_s1_kin   0.56 on mesh B (level 8, cells of M/16 inside 1.95 M, as in
                                    make_decks_g3c.py), cycle cadences doubled, tlim 800 M
  G3A_tmb01_Z0p5600_N1e6_s<k>_kin   0.56 on mesh A, particle seed k (2, 3)
  G3A_tmb01_Z0p6000_N1e6_s<k>_kin   0.60 on mesh A, particle seed k (2, 3)

Every deck sets the finder grid `<fastflow> ntheta = lmax + 1, lmax = LMAX` (the defaults are 5
and 4, fastflow.cpp:59-61) and a search every FIND_EVERY_M M (2 by default; 1 in step 1a: a
search on a fine grid costs seconds of host time, fastflow.cpp's transforms run on the host), and
nothing else of the finder changes (no start scan, no
trapped_tol: SCOPE_G3 0b sets trapped_tol only after 1c and 1c'). The seed decks read the
particle file and table of the registered seed run SEEDRUN (make_ic_seeds.py --maker models)
and set <job> rng_seed = k.

    python3 make_decks_g3d.py --lmax L --seedrun56 RUNID --seedrun60 RUNID [--check]
    python3 make_decks_g3d.py --lmax 32 --only-b52 [--check]

Batch 60 (decision 0069 item 3, the 0.52 member on mesh B approved): --only-b52 writes only
G3M16_tmb01_Z0p5200_N1e6_s1_kin, built from G3A_tmb01_Z0p5200_N1e6_s1_kin (step 1a, make_decks_g3a.py)
exactly as G3M16-56 is built from G3A-56 (refined_region3, cadences doubled, tlim 800 M, finder grid).
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_decks_g3c import CADENCE, REGION2, REGION3, sub1  # noqa: E402

INP = os.path.normpath(os.path.join(HERE, "..", "inputs"))
SCR = "/data/haiyangw/nrpic/scratch/C-sidm"
SRC = {"0p5200": "G3A_tmb01_Z0p5200_N1e6_s1_kin.athinput",
       "0p5600": "G3A_tmb01_Z0p5600_N1e6_s1_kin.athinput",
       "0p6000": "G3A_tmb01_Z0p6000_N1e6_s1_kin.athinput"}
SEED1 = {"0p5600": "C-20261128-020724-14139b1", "0p6000": "C-20261128-020724-3fb58bb"}
EVERY = 2.0
FINDER_OLD = "diagnostics         = true      # cc.horizon_status_0.txt: found or not, reason, iterations\n"


def finder_grid(t, lmax, why, every_m, cpm):
    old = f"find_every          = {cpm}        # every 1 M at dt = M/{cpm}"
    t = sub1(t, old, f"find_every          = {int(every_m * cpm)}        # every {every_m:g} M at dt = M/{cpm}"
                     " (batch 46: a search on a fine grid costs more)")
    new = (FINDER_OLD + f"ntheta              = {lmax + 1}        # finder grid (defaults 5 and 4, fastflow.cpp:59-61);"
           f" {why}\nlmax                = {lmax}\n")
    return sub1(t, FINDER_OLD, new)


def head(name, what):
    return (f"# longruns {name} (G3 batch 46, make_decks_g3d.py; scope/SCOPE_G3.md 0b, ruling 0057 item 3): {what}.\n"
            "# Do not edit by hand.\n")


def deck_b56(lmax, why, z="0p5600"):
    name = f"G3M16_tmb01_Z{z}_N1e6_s1_kin"
    t = open(os.path.join(INP, SRC[z])).read()
    t = sub1(t, REGION2, REGION2 + REGION3)
    for key, val in CADENCE:
        if "find_every" in key:
            t = sub1(t, f"{key}{val}        # every 1 M at dt = M/32", f"{key}{int(val * 2)}        # every 1 M at dt = M/64")
            continue
        t = sub1(t, f"{key}{val}", f"{key}{int(val * 2)}")
    t = t.replace("at dt = M/32", "at dt = M/64")
    t = sub1(t, "tlim             = 600", "tlim             = 800")
    t = sub1(t, f"problem          = F21 b = 0.1 thermal core G3A_tmb01_Z{z}_N1e6_s1_kin",
             f"problem          = F21 b = 0.1 thermal core {name}")
    t = finder_grid(t, lmax, why, EVERY, 64)
    if z != "0p5600":  # batch 60 (decision 0069 item 3): the same construction for another member
        return name, head(name, f"the deck of G3A_tmb01_Z{z}_N1e6_s1_kin on mesh B (cells of M/16 inside 1.95 M), "
                                f"cadences doubled, tlim 800 M, finder grid lmax {lmax}") + t
    return name, head(name, "the deck of G3A-56 on mesh B (cells of M/16 inside 1.95 M), cadences doubled, "
                            f"tlim 800 M, finder grid lmax {lmax}") + t


def deck_seed(z, k, seedrun, lmax, why):
    name = f"G3A_tmb01_Z{z}_N1e6_s{k}_kin"
    t = open(os.path.join(INP, SRC[z])).read()
    old_dir = f"{SCR}/{SEED1[z]}/s1/tmb01_Z{z}_stratified_N1000000_s1"
    new_dir = f"{SCR}/{seedrun}/s{k}/tmb01_Z{z}_stratified_N1000000_s{k}"
    t = sub1(t, f"particle_file    = {old_dir}_kin.nrp", f"particle_file    = {new_dir}_kin.nrp")
    t = sub1(t, f"comp0_file       = {old_dir}.tab", f"comp0_file       = {new_dir}.tab")
    t = sub1(t, "rng_seed         = 1", f"rng_seed         = {k}")
    t = sub1(t, f"problem          = F21 b = 0.1 thermal core G3A_tmb01_Z{z}_N1e6_s1_kin",
             f"problem          = F21 b = 0.1 thermal core {name}")
    t = finder_grid(t, lmax, why, EVERY, 32)
    return name, head(name, f"the deck of G3A_tmb01_Z{z}_N1e6_s1_kin with particle seed {k} "
                            f"(run {seedrun}), finder grid lmax {lmax}") + t


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--lmax", type=int, required=True)
    ap.add_argument("--why", default="grid found converged offline, batch 46")
    ap.add_argument("--seedrun56")
    ap.add_argument("--seedrun60")
    ap.add_argument("--only-b52", action="store_true", help="write only the 0.52 deck on mesh B (batch 60)")
    ap.add_argument("--find-every-m", type=float, default=2.0, help="finder cadence in M (1 in step 1a)")
    ap.add_argument("--check", action="store_true", help="compare with the committed decks, write nothing")
    a = ap.parse_args()
    global EVERY
    EVERY = a.find_every_m
    if a.only_b52:
        decks = [deck_b56(a.lmax, a.why, z="0p5200")]
    else:
        if not (a.seedrun56 and a.seedrun60):
            ap.error("--seedrun56 and --seedrun60 are required without --only-b52")
        decks = [deck_b56(a.lmax, a.why)]
        for z, run in (("0p5600", a.seedrun56), ("0p6000", a.seedrun60)):
            for k in (2, 3):
                decks.append(deck_seed(z, k, run, a.lmax, a.why))
    bad = 0
    for name, text in decks:
        path = os.path.join(INP, name + ".athinput")
        for ln in text.splitlines():
            if "_file" in ln and "=" in ln and ln.split("=", 1)[1].strip().startswith("/"):
                f = ln.split("=", 1)[1].split()[0]
                if not os.path.exists(f):
                    print(f"missing input {f} for {name}")
                    bad += 1
        if a.check:
            same = os.path.exists(path) and open(path).read() == text
            print(("same " if same else "DIFFERS ") + path)
            bad += not same
        else:
            with open(path, "w") as fh:
                fh.write(text)
            print("wrote", path)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
