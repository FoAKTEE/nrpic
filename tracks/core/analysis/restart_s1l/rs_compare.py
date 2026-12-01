#!/usr/bin/env python3
"""Comparison of the pairs of rs_run.sh (batch 42, core, item 1b): continued (B) against
straight (A) from S1L's restart file at t = 50, history rows of the cycles after B's
restart.  Writes summary.json and fig_rs.png/pdf (relative difference |B - A|/|A| per
cycle for time, int_E, sum_mW, alpha_min, E_max of <basename>.nrpic.hst, one panel per
pair).
Usage: rs_compare.py --run <rs_run.sh output directory> --out <directory>
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))

COLS = {"time": 1, "int_E": 9, "sum_mW": 5, "alpha_min": 16, "E_max": 31, "alpha_max": 30,
        "mean_K": 29}


def read_hst(path):
    rows = []
    with open(path) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            rows.append([float(v) for v in line.split()])
    a = np.array(rows)
    out = {}
    for r in a:                         # last row of each cycle wins (restarts append)
        out[int(r[1])] = r
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    for pair in ("a6", "n6", "a9"):
        pa = os.path.join(a.run, pair, "A", "peak.nrpic.hst")
        pb = os.path.join(a.run, pair, "B", "peak.nrpic.hst")
        if not (os.path.exists(pa) and os.path.exists(pb)):
            res[pair] = {"missing": True}
            continue
        A, B = read_hst(pa), read_hst(pb)
        cyc = sorted(c for c in B if c in A)
        b0 = min(B)                      # first row of B: the cycle after its restart
        rec = {"cycles_compared": cyc, "first_B_cycle": b0, "rel": {}, "values": {}}
        for name, col in COLS.items():
            i = col - 1
            rel = [abs(B[c][i] - A[c][i])/max(abs(A[c][i]), 1e-300) for c in cyc]
            rec["rel"][name] = rel
            rec["values"][name] = [[A[c][i], B[c][i]] for c in cyc]
        rec["max_rel"] = {k: (max(v) if v else None) for k, v in rec["rel"].items()}
        res[pair] = rec
    with open(os.path.join(a.out, "summary.json"), "w") as f:
        json.dump(res, f, indent=1)

    from nrpic import figstyle
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    labels = {"a6": "core-v0.6, deck as is (deposit_adaptive)",
              "n6": "core-v0.6, deposit_adaptive = false",
              "a9": "core-v0.9, deck as is (deposit_adaptive)"}
    fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.0), sharey=True)
    cols = figstyle.series_colors(len(COLS))
    for ax, pair in zip(axs, ("a6", "n6", "a9")):
        rec = res.get(pair, {})
        ax.set_title(labels[pair], fontsize=9)
        ax.set_xlabel("cycle")
        if rec.get("missing") or not rec.get("cycles_compared"):
            ax.text(0.5, 0.5, "missing", transform=ax.transAxes, ha="center")
            continue
        for c, name in zip(cols, COLS):
            y = np.maximum(np.array(rec["rel"][name]), 1e-18)
            ax.semilogy(rec["cycles_compared"], y, "o-", color=c, label=name)
        ax.axhline(1e-14, color="0.6", lw=0.8, ls=":")
        ax.set_xticks(rec["cycles_compared"])
    axs[0].set_ylabel("|continued - straight| / |straight|  (floor 1e-18)")
    axs[0].legend(fontsize=7)
    fig.tight_layout()
    figstyle.save(fig, os.path.join(a.out, "fig_rs"))
    for pair, rec in res.items():
        print(pair, rec.get("first_B_cycle"), rec.get("cycles_compared"),
              {k: (f"{v:.2e}" if v is not None else None)
               for k, v in rec.get("max_rel", {}).items()})


if __name__ == "__main__":
    main()
