#!/usr/bin/env python3
"""Judges the card check of branch core/deposit-restart (card.list; prediction K of
JOURNAL-deposit-restart.md entry 3) and writes summary.json and fig_card.png/pdf.

    dr_card_check.py --run <directory of the card run, with dar_A, dar_A2, ...> --out DIR

K1  dar_B (continued on the card from the processor's restart file of t = 2) against
    dar_A (straight on the card), rows of cycles 21 to 40: int_E within 1e-12, E_max no
    further off than ten times the difference between the two straight card runs dar_A
    and dar_A2 (card deposits do not repeat bit for bit) or 1e-10; refuted by more than
    0.05 in cycles 21 to 24 (the defect of core-v0.9 was 0.33 there).
K2  m1_bad: one particle without a finite Lorentz factor counted, np 9999, int_E finite.
K3  m2_bound stops at cycle 0 on the bound; g1_minf stops at cycle 0 on the sources.
K4  ga1: 55984 particles removed at cycle 3074, a stop by cycle 3081; l2: none removed at
    cycles 3074 to 3076.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))


def rows(path):
    out = {}
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                if line.startswith("#") or not line.strip():
                    continue
                v = line.split()
                out[int(v[1])] = v
    return out


def text(path, words):
    out = []
    if os.path.exists(path):
        with open(path, errors="replace") as f:
            out = [ln.strip()[:300] for ln in f if any(w in ln for w in words)]
    return out


def rel(A, B, c, cyc):
    return [abs(float(B[k][c-1]) - float(A[k][c-1]))/max(abs(float(A[k][c-1])), 1e-300)
            for k in cyc]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    r = a.run
    res = {}
    A = rows(os.path.join(r, "dar_A", "dar.nrpic.hst"))
    A2 = rows(os.path.join(r, "dar_A2", "dar.nrpic.hst"))
    B = rows(os.path.join(r, "dar_B", "dar.nrpic.hst"))
    cyc = sorted(c for c in B if c in A and c in A2)
    k1 = {"cycles": [min(cyc), max(cyc)] if cyc else None}
    if cyc:
        eb, ea = rel(A, B, 31, cyc), rel(A, A2, 31, cyc)
        k1.update(int_E_max_rel=max(rel(A, B, 9, cyc)), E_max_rel_B_vs_A=max(eb),
                  E_max_rel_A2_vs_A=max(ea),
                  E_max_rel_first_four=max(eb[:4]))
        k1["held"] = (k1["int_E_max_rel"] <= 1e-12 and
                      max(eb) <= max(10.0*max(ea), 1e-10))
        k1["refuted_by_defect"] = k1["E_max_rel_first_four"] > 0.05
    res["K1"] = k1
    h = rows(os.path.join(r, "m1_bad", "dep.nrpic.hst"))
    k2 = {"log": text(os.path.join(r, "m1_bad", "athena.log"), ["finite Lorentz"])[:2]}
    if h:
        last = h[max(h)]
        k2.update(np=int(last[2]), n_excised=int(last[16]),
                  int_E_finite=all(math.isfinite(float(v[8])) for v in h.values()))
        k2["held"] = (k2["np"] == 9999 and k2["n_excised"] == 1 and k2["int_E_finite"]
                      and len(k2["log"]) > 0)
    res["K2"] = k2
    g2 = text(os.path.join(r, "m2_bound", "rso.guard.txt"), ["the run stops", "reason:"])
    g3 = text(os.path.join(r, "g1_minf", "rso.guard.txt"), ["the run stops", "reason:"])
    res["K3"] = {"m2_bound": g2, "g1_minf": g3,
                 "held": (len(g2) >= 2 and "cycle 0," in g2[0] and "badmetric_max" in g2[1]
                          and len(g3) >= 2 and "cycle 0," in g3[0]
                          and "matter sources" in g3[1])}
    k4 = {}
    for nm in ("ga1", "l2"):
        h = rows(os.path.join(r, nm, "ball.nrpic.hst"))
        k4[nm] = {"rows": {c: [int(h[c][2]), float(h[c][15]), int(h[c][16])]
                           for c in sorted(h)},
                  "guard": text(os.path.join(r, nm, "ball.guard.txt"),
                                ["the run stops", "reason:", "of the excised"]),
                  "log": text(os.path.join(r, nm, "athena.log"), ["finite Lorentz"])[:3]}
    try:
        g = rows(os.path.join(r, "ga1", "ball.nrpic.hst"))
        l = rows(os.path.join(r, "l2", "ball.nrpic.hst"))
        k4["ga1_removed_at_3074"] = int(g[3074][16]) - int(g[3073][16])
        k4["l2_removed_3074_to_3076"] = int(l[3076][16]) - int(l[3073][16])
        k4["held"] = (k4["ga1_removed_at_3074"] == 55984 and len(k4["ga1"]["guard"]) > 0
                      and k4["l2_removed_3074_to_3076"] == 0)
    except (KeyError, IndexError):
        k4["held"] = False
    res["K4"] = k4
    with open(os.path.join(a.out, "summary.json"), "w") as f:
        json.dump(res, f, indent=1)

    from nrpic import figstyle
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    PAL = figstyle.PAL
    fig, axs = plt.subplots(1, 2, figsize=(8.0, 3.4))
    ax = axs[0]
    if cyc:
        ax.semilogy(cyc, np.maximum(rel(A, B, 31, cyc), 1e-18), "o-", ms=3,
                    color=PAL["red"], label="continued against straight")
        ax.semilogy(cyc, np.maximum(rel(A, A2, 31, cyc), 1e-18), "s--", ms=3,
                    color=PAL["blue"], label="straight run repeated")
    ax.axhline(0.33, color="0.6", lw=0.8, ls="--")
    ax.set_xlabel("cycle")
    ax.set_ylabel(r"relative difference of $E_{\max}$ (card)")
    ax.legend(fontsize=7)
    ax = axs[1]
    for nm, c in (("ga1", PAL["red"]), ("l2", PAL["blue"])):
        h = rows(os.path.join(r, nm, "ball.nrpic.hst"))
        ks = sorted(h)
        if ks:
            ax.plot(ks, [int(h[k][16]) - int(h[ks[0]][16]) for k in ks], "o-", ms=3,
                    color=c, label=nm)
    ax.set_xlabel("cycle")
    ax.set_ylabel("particles removed since the first row")
    ax.legend(fontsize=7)
    fig.subplots_adjust(left=0.11, right=0.98, bottom=0.15, top=0.97, wspace=0.3)
    figstyle.save(fig, os.path.join(a.out, "fig_card"))
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk not in ("ga1", "l2")}
                      for k, v in res.items()}, indent=1))
    print("CARD CHECK", "PASS" if all(res[k].get("held") for k in res) else "NOT PASSED")


if __name__ == "__main__":
    main()
