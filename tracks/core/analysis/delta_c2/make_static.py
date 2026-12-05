#!/usr/bin/env python3
"""Static levels equivalent to the final mesh of an adaptive run (journal, test b, case S).

  make_static.py <athena.log with verbose = 2> --n N --nb NB --box X1MIN X1MAX

Prints one block <refined_region<l>> per level l >= 1: the box that holds every leaf of
level >= l at the last check of the log, drawn in by a tenth of a block of level l so that
rounding cannot pull in one more layer.  The box must not cross a periodic face."""
import argparse

from c2lib import read_log

ap = argparse.ArgumentParser()
ap.add_argument("log")
ap.add_argument("--n", type=int, required=True)
ap.add_argument("--nb", type=int, required=True)
ap.add_argument("--box", type=float, nargs=2, required=True)
a = ap.parse_args()
checks = read_log(a.log)
last = checks[max(checks)]
nroot = a.n//a.nb
lmax = max(k[0] for k in last["blocks"])
print(f"\n# static levels over the boxes of the final mesh of the adaptive run (cycle {max(checks)}, "
      f"{last['nmb']} blocks)")
for lev in range(1, lmax + 1):
    lo, hi = [1e300]*3, [-1e300]*3
    for (l, i, j, k) in last["blocks"]:
        if l < lev:
            continue
        w = (a.box[1] - a.box[0])/(nroot << l)
        for d, q in enumerate((i, j, k)):
            lo[d] = min(lo[d], a.box[0] + q*w)
            hi[d] = max(hi[d], a.box[0] + (q + 1)*w)
    eps = 0.1*(a.box[1] - a.box[0])/(nroot << lev)
    print(f"\n<refined_region{lev}>\nlevel = {lev}")
    for d in range(3):
        print(f"x{d+1}min = {lo[d] + eps!r}\nx{d+1}max = {hi[d] - eps!r}")
