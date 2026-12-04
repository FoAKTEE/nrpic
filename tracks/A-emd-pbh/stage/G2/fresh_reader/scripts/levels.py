#!/usr/bin/env python3
"""Fresh reader (batch 76): robustness of the lateness to the crossing definition, and the P0C-P0L lead.

    levels.py --jr RUN_J --an RUN_ANALYSE --out DIR

For each GR member, the probe proper time (and code time) at which the central cell's J (and the global min J)
first falls below the levels 0.1, 0.03, 0.01, 0.003, 0.001 (log-linear interpolation between snapshots). The first
J <= 0 sits at the end of a slow tail for the 1-ppc members; a level well above round-off tests whether the
latenesses depend on that tail. Also: code-time offset of P0C, P0S and P2p against P0L at equal central J (RISKS 81).
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

LEVELS = [0.1, 0.03, 0.01, 0.003, 0.001]


def cross_level(rows, key, tkey, lev):
    for a, b in zip(rows[:-1], rows[1:]):
        if a[key] > lev >= b[key]:
            if b[key] <= 0:
                return b[tkey]
            la, lb = math.log(a[key]), math.log(b[key])
            return a[tkey] + (math.log(lev) - la) * (b[tkey] - a[tkey]) / (lb - la)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--jr", required=True)
    ap.add_argument("--an", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    an = json.load(open(os.path.join(a.an, "fresh_reader.json")))
    out = {}
    J = {n: json.load(open(os.path.join(a.jr, n + ".json")))["rows"] for n in ["P0L", "P2p", "P0C", "P0S"]}
    for n, rows in J.items():
        out[n] = {}
        for key in ("J_centre_fwd", "J_min"):
            out[n][key] = {str(l): dict(tau=cross_level(rows, key, "tau_probe", l), t=cross_level(rows, key, "t", l))
                           for l in LEVELS}
    # latenesses at each level against P2p (same level), and against the continuum bracket of the lead
    rel = {}
    for l in LEVELS:
        p2 = out["P2p"]["J_centre_fwd"][str(l)]["tau"]
        rel[str(l)] = {n: (out[n]["J_centre_fwd"][str(l)]["tau"] / p2 - 1.0) * 100.0 for n in J if p2}
    off = {}
    for n in ["P0C", "P0S", "P2p"]:
        off[n] = {str(l): (out["P0L"]["J_centre_fwd"][str(l)]["t"] - out[n]["J_centre_fwd"][str(l)]["t"])
                  for l in LEVELS}
    res = dict(levels=out, tau_ratio_to_P2p_percent=rel, code_time_lead_over_P0L=off)
    json.dump(res, open(os.path.join(a.out, "levels.json"), "w"), indent=1)
    for n in J:
        print(n, {l: round(out[n]["J_centre_fwd"][str(l)]["tau"], 2) for l in LEVELS})
    print("tau ratio to P2p (%)", json.dumps({l: {n: round(v, 1) for n, v in d.items()} for l, d in rel.items()}))
    print("code-time lead over P0L", json.dumps({n: {l: round(v, 2) for l, v in d.items()} for n, d in off.items()}))

    figstyle.use_style()
    P = figstyle.PAL
    cols = {"P0L": P["red"], "P2p": P["blue"], "P0C": P["orange"], "P0S": P["green"]}
    fig, axs = plt.subplots(1, 2, figsize=(figstyle.FULL_WIDTH, 3.2))
    plt.subplots_adjust(left=0.08, right=0.98, bottom=0.15, top=0.9, wspace=0.28)
    ax = axs[0]
    for n, rows in J.items():
        rr = [r for r in rows if r["J_centre_fwd"] > 0]
        ax.semilogy([r["tau_probe"] for r in rr], [r["J_centre_fwd"] for r in rr], "o-", ms=2.5, lw=0.9,
                    color=cols[n], label=n)
    for l in LEVELS:
        ax.axhline(l, color="0.7", lw=0.5, ls=":")
    ax.axvspan(48.3, 49.1, color="0.5", alpha=0.3, label="lead continuum")
    ax.set_xlim(30, 80)
    ax.set_ylim(1e-6, 1)
    ax.set_xlabel(r"probe proper time $\tau$")
    ax.set_ylabel(r"$J_c$ (central cell, $J>0$ only)")
    ax.set_title("(a) central-cell J: the 1-ppc members end in a slow tail", fontsize=8)
    ax.legend(fontsize=7, loc="lower left")
    ax = axs[1]
    for n in ["P0L", "P0C", "P0S"]:
        ax.plot(LEVELS, [rel[str(l)][n] for l in LEVELS], "o-", color=cols[n], label=f"{n} / P2p - 1")
    ax.set_xscale("log")
    ax.invert_xaxis()
    ax.set_xlabel(r"level of $J_c$")
    ax.set_ylabel(r"$\tau$ at level, relative to P2p (%)")
    ax.set_title("(b) lateness against P2p at fixed levels of J", fontsize=8)
    ax.legend(fontsize=7)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(a.out, f"fig_levels.{ext}"), dpi=200)


if __name__ == "__main__":
    main()
