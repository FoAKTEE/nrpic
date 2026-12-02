#!/usr/bin/env python3
"""R^{N,wave} of a second realisation (A12 R2): the reference of the independent check
(../../scope_check2/scripts/own_wave.py: the code's Newtonian source of a 128^3, L = 8 pair on the
analysis meshes ng = 64 and ng = 128 in one pass, exact Green's-function propagation in the matter
era) run unchanged on another Newtonian pair. Only the member directories differ.

    python3 wave_seed.py OUTDIR --s014 DIR --s028 DIR [--np 4]

The judgement keys own_wave.py writes (W-a .. W-f) were written for seed 1 and are not read for
seed 2; the R values per variant (lin64, lin128, ...) and the jackknife are.
"""
import argparse
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(TRK, "g3", "scope_check2", "scripts"))
import own_wave as ow                 # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--s014", required=True)
    ap.add_argument("--s028", required=True)
    ap.add_argument("--np", type=int, default=4)
    a = ap.parse_args()
    ow.MEMBERS = {"s014": (a.s014, ow.MEMBERS["s014"][1]), "s028": (a.s028, ow.MEMBERS["s028"][1])}
    print("members:", ow.MEMBERS, flush=True)
    sys.argv = [sys.argv[0], a.out, "--np", str(a.np)]
    ow.main()


if __name__ == "__main__":
    main()
