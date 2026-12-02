#!/usr/bin/env python3
"""Lead batch 70: one number of repro/seeds recomputed from the dumps, not from the package's reader.

The primary row of repro/seeds (delta phi/phi_b at dump 8, N = 2.07): for each of the fifty new seeds U10-U59 of run
E-20261202-145502-9471150 the 68 per cent half-width of (phi - <phi>)/|<phi>| from the dump, read with
ladder/scripts/ladder_lib.read_dump (not amp_rows.Dump, the package's reader) and an own order-statistic quantile
(linear interpolation between sorted values, written out here, not np.percentile). Compared with the package's
results/seeds60.json case by case; then mean, sd, min and the count of seeds below P1's pixel value over (2 pi)^(3/4)
recomputed from the pixel value stored in seeds60.json.

    review_b70.py OUT
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(TRK, "ladder", "scripts"))
import ladder_lib as ll  # noqa: E402

RUN = "/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261202-145502-9471150"
PKG = os.path.join(TRK, "repro", "seeds", "results", "seeds60.json")


def quantile(sorted_x, q):
    """Type-7 quantile from sorted data, by hand."""
    n = sorted_x.size
    h = (n - 1) * q
    lo = int(math.floor(h))
    hi = min(lo + 1, n - 1)
    return sorted_x[lo] + (h - lo) * (sorted_x[hi] - sorted_x[lo])


def main():
    out = sys.argv[1]
    pkg = json.load(open(PKG))
    p1 = pkg["rows"]["dphi68_d8"]["p1_pixel"]
    fac = (2.0 * math.pi) ** 0.75
    target = p1 / fac
    rows = []
    for k in range(10, 60):
        case = f"U{k}"
        path = os.path.join(RUN, case, "usr.sf.00008.dump")
        _, f = ll.read_dump(path, ["phi"])
        phi = f["phi"].ravel()
        m = phi.mean()
        c = np.sort((phi - m) / abs(m))
        w = 0.5 * (quantile(c, 0.8413447460685429) - quantile(c, 0.15865525393145708))
        theirs = [r for r in pkg["cases"][case]["rows"] if r["i"] == 8][0]["dphi68"]
        rows.append(dict(case=case, mine=float(w), package=float(theirs), rel=float(w / theirs - 1.0)))
    w = np.array([r["mine"] for r in rows])
    res = dict(run=RUN, p1_pixel=p1, target=target, n=len(rows), mean=float(w.mean()), sd=float(w.std(ddof=1)),
               min=float(w.min()), argmin=rows[int(np.argmin(w))]["case"], below=int(np.sum(w < target)),
               max_abs_rel_vs_package=float(max(abs(r["rel"]) for r in rows)),
               package_mean_new=pkg["rows"]["dphi68_d8"]["mean_new"], package_sd_new=pkg["rows"]["dphi68_d8"]["sd_new"],
               rows=rows)
    json.dump(res, open(os.path.join(out, "review_b70.json"), "w"), indent=1)
    print(f"fifty new seeds, dump 8: mean {res['mean']:.4e} sd {res['sd']:.4e} min {res['min']:.4e} ({res['argmin']}); "
          f"target P1/(2pi)^(3/4) = {target:.4e}; below: {res['below']}; max |mine/package - 1| = "
          f"{res['max_abs_rel_vs_package']:.2e}; package mean_new {res['package_mean_new']:.4e} sd_new {res['package_sd_new']:.4e}")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        sys.path.insert(0, os.path.join(TRK, "repro", "seeds", "scripts"))
        import figstyle  # noqa: F401
        fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.8))
        ax[0].plot([r["package"] * 1e6 for r in rows], [r["mine"] * 1e6 for r in rows], "o", ms=3)
        lo, hi = w.min() * 1e6 * 0.98, w.max() * 1e6 * 1.02
        ax[0].plot([lo, hi], [lo, hi], "-", lw=0.8)
        ax[0].set_xlabel(r"package half-width $/10^{-6}$")
        ax[0].set_ylabel(r"recomputed $/10^{-6}$")
        ax[0].set_title("(a) fifty new seeds, N = 2.07", fontsize=9)
        ax[1].hist(w * 1e6, bins=15)
        ax[1].axvline(target * 1e6, color="k", ls="--", lw=1)
        ax[1].set_xlabel(r"$\delta\phi/\phi_b$ half-width $/10^{-6}$")
        ax[1].set_ylabel("seeds")
        ax[1].set_title("(b) recomputed; dashed: P1/(2pi)^(3/4)", fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(out, "fig_review_b70.png"), dpi=150)
    except Exception as e:  # the numbers stand without the figure
        print("figure failed:", e)


if __name__ == "__main__":
    main()
