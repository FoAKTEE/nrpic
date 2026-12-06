#!/usr/bin/env python3
"""Supplement to check 1 of future/vacuum_slice_check: an own reading of core's fixed-band mesh
ladder (scratch/core/core-20261205-161446-db7e198/L{16,32,64}: F6 deck, band |n| <= 6, no
window, amplitude 1e-3, to t = 3.2), from the code's constraint record `.sf.con.hst` (column 7,
<|M|/[M]>; column 4, <|H|/[H]>) with my own text reader. The code's M_i is the textbook
momentum constraint to 2e-14 (check 2, run E-20261206-144642-909676b), so the record is read
here, not recomputed. Claim read: the maximum of <|M|/[M]> over 0.2 <= t <= 3 is 0.170,
8.12e-3, 1.88e-4 at 16, 32, 64 cells (factors 21.0, 43.1)."""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle  # noqa: E402

RUN = "/data/haiyangw/nrpic/scratch/core/core-20261205-161446-db7e198"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--fig", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    curves = {}
    for N in (16, 32, 64):
        d = np.loadtxt(os.path.join(RUN, f"L{N}", "sigw.sf.con.hst"), comments="#")
        t, h, m = d[:, 0], d[:, 3], d[:, 6]
        sel = (t >= 0.2) & (t <= 3.0)
        i = np.argmax(m[sel])
        res[N] = dict(max_M_ratio=float(m[sel][i]), t_at_max=float(t[sel][i]), M_ratio_t0=float(m[0]),
                      max_H_ratio=float(h[sel].max()), nrec=int(len(t)))
        curves[N] = (t, m, h)
        print(N, res[N])
    res["factor_16_32"] = res[16]["max_M_ratio"]/res[32]["max_M_ratio"]
    res["factor_32_64"] = res[32]["max_M_ratio"]/res[64]["max_M_ratio"]
    print("factors", res["factor_16_32"], res["factor_32_64"])
    json.dump(res, open(os.path.join(a.out, "ladder_read.json"), "w"), indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(figsize=(4.8, 3.3))
    for N in (16, 32, 64):
        t, m, h = curves[N]
        ax.semilogy(t, m, label=f"{N} cells, M")
    ax.axvspan(0.2, 3.0, color="0.9", zorder=0)
    ax.set_xlabel("t (code units)")
    ax.set_ylabel(r"$\langle |M|/[M]\rangle$ (code record)")
    ax.set_title("fixed band |n| <= 6: core's ladder, own reading")
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(a.fig, dpi=150)
    fig.savefig(os.path.join(a.out, os.path.basename(a.fig)), dpi=150)


if __name__ == "__main__":
    main()
