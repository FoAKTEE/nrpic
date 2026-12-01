#!/usr/bin/env python3
"""Step (4) of tensor/audit_check: read the constraint records of the 64^3 tests and of existing
runs, and measure the SR plateau of <|H|/[H]> (and <|M|/[M]>) over N in [0.75, 2.0].

Records `<base>.sf.con.hst` (coord/INTERFACES/scalar_field_2.md section 3): [1] time, [3] e-folds,
[4] <|H|/[H]>, [7] <|M|/[M]>, [10] <[H]>, [12] <|H|>, [21] <H>, [25] <|H-<H>|/[H]>.
Writes tests.json and fig_tests.png into --out.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
T6 = SCR + "/E-20261201-144630-eb61ebc"      # Z1 Z2 Z3 C1 L2 (B1 failed at start there)
TB = SCR + "/E-20261201-144918-70aba34"      # B1 (BSSN)
LADDER = SCR + "/E-20261123-020704-2b99463"  # card ladder, release v0.6
RUNS = {
    "Z1": T6 + "/Z1/sr.sf.con.hst", "Z2": T6 + "/Z2/sr.sf.con.hst", "Z3": T6 + "/Z3/sr.sf.con.hst",
    "C1": T6 + "/C1/sr.sf.con.hst", "L2": T6 + "/L2/sr.sf.con.hst", "B1": TB + "/B1/sr.sf.con.hst",
    "C64S_card": LADDER + "/C64S/sr.sf.con.hst", "C128S_card": LADDER + "/C128S/sr.sf.con.hst",
    "FL128h_card": None,
    "S4": None, "B4": None, "B0": None,     # run_scaled.sh (found by search below)
}
WIN = (0.75, 2.0)


def con_record(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            if line.startswith("#") or not line.strip():
                continue
            v = line.split()
            if len(v) < 27:
                continue
            rows.append([float(x) for x in v[:27]])
    a = np.array(rows)
    _, idx = np.unique(a[:, 1][::-1], return_index=True)
    a = a[::-1][idx]
    return a[np.argsort(a[:, 1])]


def find_fl128h():
    base = SCR + "/E-20261125-041742-71d74fb"
    for root, _, files in os.walk(base):
        for fn in files:
            if fn.endswith(".sf.con.hst"):
                return os.path.join(root, fn)
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--scaled-run", default="", help="run id of run_scaled.sh")
    ap.add_argument("--p1-h", type=float, default=0.0,
                    help="P1's SR <|H|/[H]> plateau as read off its Fig. 8a (not stored here)")
    ap.add_argument("--p1-m", type=float, default=0.0, help="the same for <|M|/[M]>")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    RUNS["FL128h_card"] = find_fl128h()
    if args.scaled_run:
        for c in ("S4", "B4", "B0"):
            RUNS[c] = os.path.join(SCR, args.scaled_run, c, "sr.sf.con.hst")
    recs = {}
    for lab, p in RUNS.items():
        if p and os.path.exists(p):
            recs[lab] = con_record(p)
    out = {"window": WIN, "runs": {}, "ratios": {}}
    for lab, r in recs.items():
        N = r[:, 2]
        sel = (N >= WIN[0]) & (N <= WIN[1])
        d = {"path": RUNS[lab], "N_max": float(N.max()), "n_in_window": int(sel.sum())}
        if sel.sum() > 0:
            d["H_plateau"] = float(np.median(r[sel, 3]))
            d["M_plateau"] = float(np.median(r[sel, 6]))
            d["Hdev_plateau"] = float(np.median(r[sel, 24]))          # <|H-<H>|/[H]>
            d["meanH_over_absH"] = float(np.median(np.abs(r[sel, 20]) / r[sel, 11]))
        out["runs"][lab] = d
        print(lab, {k: (("%.4g" % v) if isinstance(v, float) else v) for k, v in d.items()
                    if k != "path"})
    # time-matched ratios against Z1 (interpolation in N), median over the common window
    def matched(a, b, col):
        ra, rb = recs[a], recs[b]
        n1 = min(WIN[1], ra[:, 2].max(), rb[:, 2].max())
        grid = np.linspace(WIN[0], n1, 40)
        if n1 <= WIN[0]:
            return None, None
        ya = np.interp(grid, ra[:, 2], ra[:, col])
        yb = np.interp(grid, rb[:, 2], rb[:, col])
        return float(np.median(ya / yb)), float(n1)
    pairs = [("B1", "Z1"), ("C1", "Z1"), ("L2", "Z1"), ("Z1", "Z2"), ("Z3", "Z1"),
             ("Z1", "C64S_card"), ("C128S_card", "FL128h_card"), ("S4", "Z1"), ("B4", "B1"),
             ("B4", "S4"), ("B0", "Z3")]
    for a, b in pairs:
        if a in recs and b in recs:
            h, n1 = matched(a, b, 3)
            m, _ = matched(a, b, 6)
            out["ratios"]["%s/%s" % (a, b)] = {"H": h, "M": m, "N_to": n1}
            print("%s/%s: H %s  M %s  (N in [0.75, %s])" % (a, b, h, m, n1))
    if args.p1_h > 0:
        out["P1_read"] = {"H": args.p1_h, "M": args.p1_m}
        for c in ("Z1", "S4", "B1", "B4"):
            if c in out["runs"] and "H_plateau" in out["runs"][c]:
                r = out["runs"][c]
                out["P1_over_" + c] = {"H": args.p1_h / r["H_plateau"],
                                        "M": (args.p1_m / r["M_plateau"]) if args.p1_m else None}
                print("P1(read)/%s: H %.3g  M %s" % (c, args.p1_h / r["H_plateau"],
                                                     out["P1_over_" + c]["M"]))
    with open(os.path.join(args.out, "tests.json"), "w") as fh:
        json.dump(out, fh, indent=1)
    figure(recs, os.path.join(args.out, "fig_tests"), args.p1_h)


def figure(recs, path, p1h=0.0):
    import matplotlib
    matplotlib.use("Agg")
    from nrpic import figstyle
    figstyle.use_style()
    import matplotlib.pyplot as plt
    PAL = figstyle.PAL
    sty = {"Z1": (PAL["blue"], "-"), "Z2": (PAL["blue"], "--"), "Z3": (PAL["blue"], ":"),
           "B1": (PAL["red"], "-"), "C1": (PAL["yellow"], "-"), "L2": ("0.35", "-"),
           "C64S_card": ("k", "-."), "C128S_card": ("0.6", "-."), "FL128h_card": ("0.6", ":"),
           "S4": (PAL["blue"], "-."), "B4": (PAL["red"], "-."), "B0": (PAL["red"], ":")}
    lab = {"Z1": "Z1 Z4c", "Z2": "Z2 s=1/2", "Z3": "Z3 s=0", "B1": "B1 BSSN",
           "C1": "C1 Courant 1/8", "L2": "L2 level 2", "C64S_card": "C64S card",
           "C128S_card": "C128S card", "FL128h_card": "FL128h (s=1/2)",
           "S4": "S4 Z4c s=3.97", "B4": "B4 BSSN s=3.97", "B0": "B0 BSSN s=0"}
    fig = plt.figure(figsize=(8, 3.6))
    ax1 = fig.add_axes([0.08, 0.14, 0.40, 0.80])
    ax2 = fig.add_axes([0.58, 0.14, 0.40, 0.80])
    for k, r in recs.items():
        c, ls = sty.get(k, ("k", "-"))
        keep = r[:, 2] <= 2.3
        ax1.plot(r[keep, 2], r[keep, 3], color=c, ls=ls, lw=1.2, label=lab.get(k, k))
        if k in ("B1", "C1", "L2", "Z2", "Z3", "S4", "B4") and "Z1" in recs:
            z = recs["Z1"]
            n = r[keep, 2]
            ok = n <= z[:, 2].max()
            ax2.plot(n[ok], r[keep, 3][ok] / np.interp(n[ok], z[:, 2], z[:, 3]), color=c, ls=ls,
                     lw=1.2, label=lab.get(k, k) + " / Z1")
    if p1h > 0:
        ax1.axhline(p1h, color="k", lw=1.0, ls="--")
        ax1.text(0.05, p1h * 1.15, "P1 Fig. 8a, read", fontsize=7)
    for ax in (ax1, ax2):
        ax.axvspan(WIN[0], WIN[1], color="0.5", alpha=0.1)
        ax.set_yscale("log")
        ax.set_xlabel(r"$\mathcal{N}$")
    ax2.axhline(1.0, **figstyle.GUIDE)
    ax2.axhline(2.5, color="k", lw=1.0, ls=":")
    ax2.axhline(0.25, color="k", lw=1.0, ls=":")
    ax1.set_ylabel(r"$\langle|\mathcal{H}|/[\mathcal{H}]\rangle$")
    ax2.set_ylabel("ratio to Z1 at equal $\\mathcal{N}$")
    ax1.legend(loc="lower right", frameon=False, fontsize=7, ncol=2)
    ax2.legend(loc="lower right", frameon=False, fontsize=7, ncol=1)
    figstyle.save(fig, path)


if __name__ == "__main__":
    main()
