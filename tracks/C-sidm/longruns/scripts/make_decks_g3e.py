#!/usr/bin/env python3
"""Deck of test (d) of decision 0072 item 3 (batch 63; prediction QD, JOURNAL 2026-12-02 batch 63):
the b = 0.1 member 0.56 on mesh A (M/8) with an eighth of the particles, N = 125000, so that mesh A
has the particles per finest cell that mesh B (M/16) has at N = 1e6 (5.3 per M/8 cell against 5.3
per M/16 cell; the sampler prints 42.2 per M/4 cell at N = 125000, run C-20261202-122420-072e792).

    python3 make_decks_g3e.py --icrun RUNID [--check]
    python3 make_decks_g3e.py --icrun RUNID --N 250000 --icdir N250k/s1 --tlim 800 [--check]

Batch 77 (decision 0082 item 1(a): the collapse time against particles per cell on mesh A; scope
section 0h): --N, --icdir and --tlim make the members at a quarter and a half of the particles
(names N250k, N500k). Without them the deck of batch 63 (N125k, tlim 600) is written unchanged.

Built from G3A_tmb01_Z0p5600_N1e6_s2_kin (make_decks_g3d.py: mesh A, finder lmax 32 with ntheta 33
every 2 M, tlim 600 M, the deck of seed 2 of the series on release core-v0.10) by replacing only the
particle file, its table, rng_seed (1; collisionless decks do not use it) and the problem line.
Nothing else changes: the deposit (no deposit_adaptive, so deposit_ppc is inert), filter, gauge,
mesh, cadences and finder are those of the N = 1e6 members, so the pair differs in N (and in the
particle sample) alone.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from make_decks_g3c import sub1  # noqa: E402

INP = os.path.normpath(os.path.join(HERE, "..", "inputs"))
SCR = "/data/haiyangw/nrpic/scratch/C-sidm"
SRC = "G3A_tmb01_Z0p5600_N1e6_s2_kin.athinput"
SEED2 = "C-20261201-124023-f20a6b3"
NAME = "G3A_tmb01_Z0p5600_N125k_s1_kin"


def name_of(n):
    return f"G3A_tmb01_Z0p5600_N{n // 1000}k_s1_kin"


def deck(icrun, n=125000, icdir="s1", tlim=600):
    NAME = name_of(n)
    t = open(os.path.join(INP, SRC)).read()
    old_dir = f"{SCR}/{SEED2}/s2/tmb01_Z0p5600_stratified_N1000000_s2"
    new_dir = f"{SCR}/{icrun}/{icdir}/tmb01_Z0p5600_stratified_N{n}_s1"
    t = sub1(t, f"particle_file    = {old_dir}_kin.nrp", f"particle_file    = {new_dir}_kin.nrp")
    t = sub1(t, f"comp0_file       = {old_dir}.tab", f"comp0_file       = {new_dir}.tab")
    t = sub1(t, "rng_seed         = 2", "rng_seed         = 1")
    t = sub1(t, "problem          = F21 b = 0.1 thermal core G3A_tmb01_Z0p5600_N1e6_s2_kin",
             f"problem          = F21 b = 0.1 thermal core {NAME}")
    if tlim != 600:
        t = sub1(t, "tlim             = 600", f"tlim             = {tlim}")
    if n == 125000 and tlim == 600:
        head = (f"# longruns {NAME} (G3 batch 63, make_decks_g3e.py; decision 0072 item 3, test (d)): the deck of\n"
                f"# {SRC[:-9]} with N = 125000, sampler seed 1 (run {icrun}); nothing else changed.\n"
                "# Do not edit by hand.\n")
    else:
        head = (f"# longruns {NAME} (G3 batch 77, make_decks_g3e.py; decision 0082 item 1(a), scope 0h): the deck of\n"
                f"# {SRC[:-9]} with N = {n}, sampler seed 1 (run {icrun}), tlim {tlim}; nothing else changed.\n"
                "# Do not edit by hand.\n")
    return head + t


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--icrun", required=True)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--N", type=int, default=125000)
    ap.add_argument("--icdir", default="s1", help="directory of the particle file under the ic run")
    ap.add_argument("--tlim", type=int, default=600)
    a = ap.parse_args()
    text = deck(a.icrun, a.N, a.icdir, a.tlim)
    path = os.path.join(INP, name_of(a.N) + ".athinput")
    bad = 0
    for ln in text.splitlines():
        if "_file" in ln and "=" in ln and ln.split("=", 1)[1].strip().startswith("/"):
            f = ln.split("=", 1)[1].split()[0]
            if not os.path.exists(f):
                print("missing input", f)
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
