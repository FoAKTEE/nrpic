#!/usr/bin/env python3
"""Card check of F1 by decision 0083: card against processor, judged by two yardsticks.

    f1_card_check.py CPU_RUN Y1_RUN Y2_RUN [CARD_RUN]

CPU_RUN  the processor run (t_f1.sh case c1), Y1_RUN the same with the step times
(1 + 1e-12), Y2_RUN the same from the build without contraction (cpu_nofma). For the
columns of <run>/*.user.hst at the last common record: Y1 = |CPU - Y1_RUN|,
Y2 = |CPU - Y2_RUN|, D = |CPU - CARD|, all relative to |CPU|; the card passes a column if
D <= 10 max(Y1, Y2), or D <= 1e-13 (the floor for values that rounding alone moves).
Without CARD_RUN the yardsticks alone are printed (they are prepared before the card run).
"""
import glob
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hst  # noqa: E402

COLS = ("alpha-mean", "chi-mean", "rho-mean", "rhoa4-mean", "D-min", "alpha-min", "rho-max")


def main():
    runs = [hst.read(glob.glob(os.path.join(r, "*.user.hst"))[0]) for r in sys.argv[1:]]
    n = min(len(r["time"]) for r in runs)
    i = n - 1
    print("last common record: t = %.6f (%d records)" % (runs[0]["time"][i], n))
    ok = True
    for c in COLS:
        v = runs[0][c][i]
        rel = [abs(r[c][i] - v)/abs(v) for r in runs[1:]]
        y = max(rel[0], rel[1])
        line = "%-11s cpu %.16e  Y1 %.3e  Y2 %.3e" % (c, v, rel[0], rel[1])
        if len(rel) > 2:
            good = rel[2] <= 10.0*y or rel[2] <= 1e-13
            ok = ok and good
            line += "  D %.3e  %s" % (rel[2], "pass" if good else "FAIL")
        print(line)
    if len(runs) > 3:
        print("card check:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
