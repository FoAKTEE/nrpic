#!/usr/bin/env python3
"""Prediction R3 of JOURNAL-deposit-restart.md: Track A's S1L continued from a restart
file against its uninterrupted run, new build (dr_s1l.sh) beside the lead's pair a9 on
release core-v0.9 (run core-20261128-184151-393d854, analysis/restart_s1l/rs_run.sh).
Writes summary.json and fig_s1l.png/pdf: |B - A|/|A| per cycle and column of
<basename>.nrpic.hst, B continued from A's restart file of cycle 5388; a zero is drawn
at 1e-18.

    dr_s1l_compare.py --run <dr_s1l.sh output> --ref <rs_run.sh output> --out <directory>
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))

COLS = {"time": 1, "sum_mW": 5, "int_E": 9, "alpha_min": 16, "mean_K": 29,
        "alpha_max": 30, "E_max": 31}


def rows(path):
    out = {}
    if not os.path.exists(path):
        return out
    with open(path) as f:
        for line in f:
            if line.startswith("#") or not line.strip():
                continue
            out[int(line.split()[1])] = line     # last row of a cycle wins
    return out


def pair(adir, bdir):
    A, B = rows(os.path.join(adir, "peak.nrpic.hst")), rows(os.path.join(bdir,
                                                                        "peak.nrpic.hst"))
    cyc = sorted(c for c in B if c in A)
    rec = {"cycles": cyc, "rows_identical": [A[c] == B[c] for c in cyc], "rel": {},
           "values": {}}
    for name, c in COLS.items():
        a = [float(A[k].split()[c - 1]) for k in cyc]
        b = [float(B[k].split()[c - 1]) for k in cyc]
        rec["rel"][name] = [abs(y - x)/max(abs(x), 1e-300) for x, y in zip(a, b)]
        rec["values"][name] = [[x, y] for x, y in zip(a, b)]
    rec["max_rel"] = {k: (max(v) if v else None) for k, v in rec["rel"].items()}
    return rec, A


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--ref", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    res["new"], An = pair(os.path.join(a.run, "new", "A"), os.path.join(a.run, "new", "B"))
    res["v09"], Ao = pair(os.path.join(a.ref, "a9", "A"), os.path.join(a.ref, "a9", "B"))
    common = sorted(c for c in An if c in Ao)
    res["A_new_vs_A_v09"] = {"cycles": common,
                             "rows_identical": [An[c] == Ao[c] for c in common]}
    # the block in the restart file B started from, and the log line of B
    rst = sorted(f for f in os.listdir(os.path.join(a.run, "new", "A", "rst"))
                 if f.endswith(".prt")) if os.path.isdir(
                     os.path.join(a.run, "new", "A", "rst")) else []
    if rst:
        p = os.path.join(a.run, "new", "A", "rst", rst[0])
        with open(p, "rb") as f:
            d = f.read()
        res["prt"] = {"file": rst[0], "bytes": len(d), "NRPDEP01_at": d.find(b"NRPDEP01")}
        ref = os.path.join(a.ref, "a9", "A", "rst", rst[0])
        if os.path.exists(ref):
            res["prt"]["bytes_v09"] = os.path.getsize(ref)
    log = os.path.join(a.run, "new", "B", "athena.log")
    if os.path.exists(log):
        with open(log, errors="replace") as f:
            res["log_B"] = [ln.strip() for ln in f if "level caps" in ln
                            or "deposit block" in ln]
    with open(os.path.join(a.out, "summary.json"), "w") as f:
        json.dump(res, f, indent=1)

    from nrpic import figstyle
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.4), sharey=True)
    cols = figstyle.series_colors(len(COLS))
    for ax, key, title in ((axs[0], "v09", "core-v0.9"), (axs[1], "new", "new build")):
        rec = res[key]
        for c, name in zip(cols, COLS):
            if rec["cycles"]:
                ax.semilogy(rec["cycles"], np.maximum(rec["rel"][name], 1e-18), "o-",
                            color=c, label=name)
        ax.axhline(1e-12, color="0.6", lw=0.8, ls="--")
        ax.set_xticks(rec["cycles"])
        ax.set_xlabel("cycle (%s)" % title)
    axs[0].set_ylabel("|continued - straight| / |straight|")
    axs[0].set_ylim(3e-19, 10.0)
    axs[1].legend(fontsize=7, ncol=2)
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.15, top=0.97, wspace=0.05)
    figstyle.save(fig, os.path.join(a.out, "fig_s1l"))
    for key in ("v09", "new"):
        print(key, res[key]["cycles"], res[key]["rows_identical"],
              {k: ("%.2e" % v if v is not None else None)
               for k, v in res[key]["max_rel"].items()})
    print("A new vs A v09", res["A_new_vs_A_v09"])
    print(res.get("prt"), res.get("log_B"))


if __name__ == "__main__":
    main()
