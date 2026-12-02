#!/usr/bin/env python3
"""future/round1 (Track E): judge prediction (c) of entry 1 from the two f1pair.json of the q0147 read.

    f1pair_fig.py OUT --sr SR/f1pair.json --usr USR/f1pair.json

Q = P_TT(s = 1)/P_TT(s = 1/2) per shell |n|^2 and direction class of the scalar-only pair (no tensor sources): 16 if
the transverse-traceless part is quadratic in the scalar amplitude (induced), 4 if linear (the stencil's leak).
Entry 1 (c): SR: Q in [15, 17] on every shell |n|^2 <= 4 and on the axis and diagonal classes up to |n| = 4; Q falls
towards 4 on at least some face/generic shells above |n| = 16. USR: Q in [15, 17] on at least 80 per cent of the
shells |n|^2 <= 256. Refuted by SR Q outside [14, 18] at |n|^2 <= 4, or USR with fewer than 50 per cent in [15, 17].
Shells are judged per class (every class-shell pair counts once) and also with the classes summed (count-weighted).
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(TRK, "repro", "figs", "figures"))


def combined(tab):
    acc = {}
    for c in tab.values():
        for n2, cnt, p1, ph in zip(c["n2"], c["count"], c["P1"], c["Phalf"]):
            a = acc.setdefault(n2, [0.0, 0.0, 0])
            a[0] += p1 * cnt
            a[1] += ph * cnt
            a[2] += cnt
    n2 = np.array(sorted(acc))
    q = np.array([acc[k][0] / acc[k][1] for k in n2])
    return n2, q


def judge(tab, which):
    out = {}
    n2c, qc = combined(tab)
    out["combined_n2"] = n2c.tolist()
    out["combined_Q"] = qc.tolist()
    rows = [(cl, n2, q) for cl, c in tab.items() for n2, q in zip(c["n2"], c["Q"])]
    if which == "SR":
        low = [(cl, n2, q) for cl, n2, q in rows if n2 <= 4]
        ad = [(cl, n2, q) for cl, n2, q in rows if cl in ("axis", "diag") and n2 <= 16]
        hi = [(cl, n2, q) for cl, n2, q in rows if cl in ("face", "generic") and n2 > 256]
        out["low_in_15_17"] = sum(15 <= q <= 17 for _, _, q in low)
        out["low_n"] = len(low)
        out["low_in_14_18"] = sum(14 <= q <= 18 for _, _, q in low)
        out["low_Q"] = [(cl, n2, q) for cl, n2, q in low]
        out["axdiag_in_15_17"] = sum(15 <= q <= 17 for _, _, q in ad)
        out["axdiag_n"] = len(ad)
        out["hi_near4"] = sum(3.0 <= q <= 6.0 for _, _, q in hi)
        out["hi_n"] = len(hi)
        out["hi_Q_median"] = float(np.median([q for _, _, q in hi])) if hi else None
        out["refuted"] = out["low_in_14_18"] < out["low_n"]
        out["holds"] = (out["low_in_15_17"] == out["low_n"] and out["axdiag_in_15_17"] == out["axdiag_n"]
                        and out["hi_near4"] > 0)
    else:
        sel = [(cl, n2, q) for cl, n2, q in rows if n2 <= 256]
        frac = sum(15 <= q <= 17 for _, _, q in sel) / len(sel)
        selc = qc[n2c <= 256]
        out["frac_in_15_17_class"] = frac
        out["n_class_shells"] = len(sel)
        out["frac_in_15_17_combined"] = float(np.mean((selc >= 15) & (selc <= 17)))
        out["Q_median_le256"] = float(np.median([q for _, _, q in sel]))
        out["Q_range_le256"] = [float(min(q for _, _, q in sel)), float(max(q for _, _, q in sel))]
        out["refuted"] = frac < 0.5
        out["holds"] = frac >= 0.8
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--sr", required=True)
    ap.add_argument("--usr", required=True)
    a = ap.parse_args()
    import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    res = {}
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.9))
    cols = dict(axis=fs.PAL["blue"], diag=fs.PAL["green"], face=fs.PAL["orange"], generic=fs.PAL["red"])
    for ax, key, path in ((axs[0], "SR", a.sr), (axs[1], "USR", a.usr)):
        tab = json.load(open(path))["classes"]
        res[key] = judge(tab, key)
        for cl, c in tab.items():
            ax.plot(np.sqrt(c["n2"]), c["Q"], ".", ms=2.5, color=cols[cl], label=cl)
        n2c = np.array(res[key]["combined_n2"])
        ax.plot(np.sqrt(n2c), res[key]["combined_Q"], "-", lw=0.8, color="k", label="all classes")
        ax.axhspan(15, 17, color=fs.PAL["blue"], alpha=0.15, lw=0)
        ax.axhspan(3.8, 4.2, color=fs.PAL["red"], alpha=0.15, lw=0)
        ax.axvline(16.0, color="0.5", lw=0.5, ls=":")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_ylim(1.0, 100.0)
        ax.set_xlabel(r"$|n|$")
        ax.set_title(("(a) " if key == "SR" else "(b) ") + key + r"$128^3$, scalar only, last dump", fontsize=8)
    axs[0].set_ylabel(r"$Q=P_{TT}(s{=}1)/P_{TT}(s{=}1/2)$")
    axs[0].legend(frameon=False, fontsize=6, loc="lower left")
    fig.tight_layout()
    os.makedirs(a.out, exist_ok=True)
    fig.savefig(os.path.join(a.out, "fig_f1pair_q0147.png"), dpi=150)
    json.dump(res, open(os.path.join(a.out, "f1pair_judge.json"), "w"), indent=1)
    for k in ("SR", "USR"):
        print(k, {kk: v for kk, v in res[k].items() if not kk.startswith("combined") and kk != "low_Q"})
    print("SR low shells:", res["SR"]["low_Q"])


if __name__ == "__main__":
    main()
