#!/usr/bin/env python3
"""Prediction of the unit test of <z4c_amr> method = lapse_ratio, and its comparison.

  predict.py predict <pred.json> --n N --nb NB --box X1MIN X1MAX --dip AMP SIGMA X Y Z
             --ladder R1 R2 ... --hyst H --levels NUM_LEVELS --check NC --interval NI
             --cycles NCYC [--static LEVEL X1MIN X1MAX X2MIN X2MAX X3MIN X3MAX]...
             [--radii RADIUS LEVEL ...]
  predict.py compare <pred.json> <athena.log> [--tol T]

predict: the lapse is the analytic dip at the cell centres of every leaf (frozen lapse);
the flags follow the rule of the interface text (c2lib.flag_of); the mesh follows the
emulation of the adaptive driver (c2lib.Tree).  Nothing of z4c_amr.cpp is used.  Written
per check cycle: every leaf with its ratio and flag, the mean, and the smallest distance
of a ratio from a threshold that decides its flag (the margin against the interpolation
error of the fields on blocks the code created by prolongation).
compare: the log of a run with <z4c_amr> verbose = 2.  At every check cycle the set of
MeshBlocks and every flag must be those of the prediction; the ratios may differ by the
interpolation error (reported; --tol bounds it).
"""
import argparse
import itertools
import json
import sys

import numpy as np

from c2lib import Tree, flag_of, lapse_dip, read_log


def block_stats(key, a):
    lev, i, j, k = key
    nroot = a.n//a.nb
    width = (a.box[1] - a.box[0])/(nroot << lev)
    d = width/a.nb
    c = lambda idx: a.box[0] + idx*width + (np.arange(a.nb) + 0.5)*d
    X, Y, Z = np.meshgrid(c(i), c(j), c(k), indexing="ij")
    al = lapse_dip(X, Y, Z, a.box, a.dip[0], a.dip[1], a.dip[2:5])
    return float(al.min()), float(al.sum())


def predict(a):
    nroot = a.n//a.nb
    tree = Tree(nroot)
    for st in (a.static or []):
        # <refined_region>: every block of the level below that the region overlaps is
        # refined whole (build_tree.cpp: the index range of the region on its level, the
        # lower end made even, the upper end odd)
        lev = int(st[0])
        lo, hi = st[1::2], st[2::2]
        width = (a.box[1] - a.box[0])/(nroot << lev)
        changed = set()
        n = nroot << lev
        rng = []
        for q in range(3):
            i0 = min(n - 1, max(0, int((lo[q] - a.box[0])/width)))
            i1 = min(n - 1, max(0, int((hi[q] - a.box[0])/width)))
            rng.append(range(i0 - i0 % 2, i1 + (1 - i1 % 2) + 1, 2))
        for i, j, k in itertools.product(*rng):
            tree.add_node((lev, i, j, k), changed)
    for key in tree.leaves:
        tree.leaves[key] = 0
    cache = {}
    out = {"args": vars(a), "checks": {}}
    for cyc in range(1, a.cycles + 1):
        tree.tick()
        if cyc % a.check:
            continue
        for key in tree.leaves:
            if key not in cache:
                cache[key] = block_stats(key, a)
        wsum = sum(cache[k][1]*8.0**(-k[0]) for k in tree.leaves)
        vsum = sum(a.nb**3*8.0**(-k[0]) for k in tree.leaves)
        mean = wsum/vsum
        flags, rows, margin = {}, [], 1.0e300
        for key in sorted(tree.leaves):
            ratio = cache[key][0]/mean
            f = flag_of(key[0], ratio, a.ladder, a.hyst)
            f_ladder = f    # what the criterion's line of the run shows (before the radii)
            # <z4c_amr> radius_<n>_rad, radius_<n>_reflevel (Z4c_AMR::RefineRadii, which
            # follows every method): a block with a corner nearer the origin than the radius
            # is refined below that level and not derefined on it
            if a.radii:
                lev = key[0]
                w = (a.box[1] - a.box[0])/(nroot << lev)
                rmin2 = min(sum((a.box[0] + (key[1 + q] + c[q])*w)**2 for q in range(3))
                            for c in itertools.product((0, 1), repeat=3))
                for rad, rl in zip(a.radii[0::2], a.radii[1::2]):
                    if rmin2 < rad*rad:
                        if lev < int(rl):
                            f = 1
                        elif lev == int(rl) and f == -1:
                            f = 0
            flags[key] = f
            rows.append([*key, ratio, f_ladder, f])
            lev = key[0]
            if lev < len(a.ladder):
                margin = min(margin, abs(ratio - a.ladder[lev]))
            if 1 <= lev <= len(a.ladder):
                margin = min(margin, abs(ratio - (1.0 + a.hyst)*a.ladder[lev - 1]))
        ref, der = tree.step(flags, a.levels - 1, a.interval)
        out["checks"][str(cyc)] = dict(mean=mean, nmb=len(rows), blocks=rows,
                                       margin=margin, refined=len(ref),
                                       derefined=len(der),
                                       nup=sum(r[5] > 0 for r in rows),
                                       ndown=sum(r[5] < 0 for r in rows),
                                       nmb_after=len(tree.leaves))
    out["final"] = sorted(tree.leaves)
    return out


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("predict")
    p.add_argument("out")
    p.add_argument("--n", type=int, required=True)
    p.add_argument("--nb", type=int, required=True)
    p.add_argument("--box", type=float, nargs=2, required=True)
    p.add_argument("--dip", type=float, nargs=5, required=True)
    p.add_argument("--ladder", type=float, nargs="+", required=True)
    p.add_argument("--hyst", type=float, default=0.1)
    p.add_argument("--levels", type=int, required=True)
    p.add_argument("--check", type=int, default=1)
    p.add_argument("--interval", type=int, default=5)
    p.add_argument("--cycles", type=int, required=True)
    p.add_argument("--static", type=float, nargs=7, action="append")
    p.add_argument("--radii", type=float, nargs="+")
    c = sub.add_parser("compare")
    c.add_argument("pred")
    c.add_argument("log")
    c.add_argument("--tol", type=float, default=1.0e-3)
    a = ap.parse_args()

    if a.cmd == "predict":
        out = predict(a)
        with open(a.out, "w") as f:
            json.dump(out, f)
        for cyc, ch in out["checks"].items():
            lv = {}
            for r in ch["blocks"]:
                lv[r[0]] = lv.get(r[0], 0) + 1
            print(f"predict cycle {cyc}: blocks {ch['nmb']} by level {dict(sorted(lv.items()))} "
                  f"mean {ch['mean']:.17g} flagged +{ch['nup']} -{ch['ndown']} "
                  f"driver refines {ch['refined']} derefines {ch['derefined']} parents "
                  f"-> {ch['nmb_after']} blocks; margin {ch['margin']:.3e}")
        return 0

    pred = json.load(open(a.pred))
    log = read_log(a.log)
    ok = True
    worst = 0.0
    for cyc, ch in pred["checks"].items():
        got = log.get(int(cyc))
        if got is None:
            print(f"cycle {cyc}: no check in the log  FAIL")
            ok = False
            continue
        want = {tuple(r[:4]): (r[4], r[5]) for r in ch["blocks"]}
        held = sum(1 for r in ch["blocks"] if len(r) > 6 and r[6] != r[5])
        have = got["blocks"]
        same_set = set(want) == set(have)
        nflag = sum(1 for k in want if k in have and want[k][1] != have[k][1])
        dr = max((abs(want[k][0] - have[k][0]) for k in want if k in have), default=0.0)
        worst = max(worst, dr)
        dm = abs(got["mean"] - ch["mean"])
        good = same_set and nflag == 0 and dr <= a.tol
        ok = ok and good
        print(f"cycle {cyc}: blocks {len(have)} (predicted {len(want)}) set "
              f"{'equal' if same_set else 'DIFFERS'}; flags differing {nflag}; flagged "
              f"+{got['nup']} -{got['ndown']} (predicted +{ch['nup']} -{ch['ndown']}); "
              f"max |ratio - predicted| {dr:.3e}; |mean - predicted| {dm:.3e}; "
              f"margin {ch['margin']:.3e}" + (f"; flags changed by the radii {held}" if held else "")
              + f"  {'ok' if good else 'FAIL'}")
        if not same_set:
            print("   only predicted:", sorted(set(want) - set(have))[:12])
            print("   only in the run:", sorted(set(have) - set(want))[:12])
        if nflag:
            lad, hy = pred["args"]["ladder"], pred["args"]["hyst"]
            shown = 0
            for k in sorted(want):
                if k in have and want[k][1] != have[k][1] and shown < 6:
                    thr = [lad[k[0]]] if k[0] < len(lad) else []
                    if 1 <= k[0] <= len(lad):
                        thr.append((1.0 + hy)*lad[k[0] - 1])
                    near = min(abs(want[k][0] - t) for t in thr) if thr else float("nan")
                    print(f"   flag of {k}: predicted {want[k][1]} at ratio {want[k][0]:.9f}, run "
                          f"{have[k][1]} at ratio {have[k][0]:.9f}; predicted ratio is {near:.2e} "
                          f"from its nearest threshold")
                    shown += 1
    extra = sorted(c for c in log if str(c) not in pred["checks"])
    if extra:
        print(f"checks in the log beyond the prediction: {extra[:10]}")
    print(f"largest |ratio - predicted| over all checks {worst:.3e}")
    print("UNIT COMPARE:", "HOLDS" if ok else "FAILS")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
