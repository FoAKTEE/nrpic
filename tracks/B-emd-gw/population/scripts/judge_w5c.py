#!/usr/bin/env python3
"""Judge W5c (population/JOURNAL.md, entry 2026-11-28 10:30 PST): the mesh scale of the magnetic
Weyl statistics, 256^3 over 128^3 in the Gamma-driver gauge at one particle per cell, every dump
chosen by its header time, against the gauge ratios of the same statistics.

  judge_w5c.py --w5c weyl_splitx.json --w5 weyl_split.json --out DIR

--w5c: output of weyl_gauge.py splitx with --t256 12 14 18 21 (run B-20261128-182958-99fdfb5);
--w5:  W5's rows (B-20261128-040950-1404d91), whose 256^3 files 14 and 21 are t = 12 and 18.
Statistics are ratios of B_ij B^ij means or quantiles (power); amplitudes are their square roots.
  (i)   rows at t = 12, 18 equal W5's rows of the same files within 1e-4 relative;
  (ii)  M(I_B) in 1.7-2.6 at a = 64 and 132; REFUTED if M(I_B) at a = 132 lies in 0.84-1.19;
  (iii) |M - 1| of the median <= 0.015 and of the larger-lapse half <= 0.03 at a = 64, 132;
        REFUTED if |M - 1| of the median > 0.05 at a = 132.
Scope rule (SCOPE_G3 item 3): a statistic is admitted for G3 if M at a = 132 is in 0.95-1.05.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))

STATS = ("I_B", "I_B_core", "I_B_void", "B2_q50", "B2_q90", "V", "K_V", "alpha_V")
LABEL = {"I_B": "mean $I_B$ (core-weighted)", "I_B_core": "core part", "I_B_void": "larger-lapse half",
         "B2_q50": "median", "B2_q90": "90th percentile", "V": "proper volume",
         "K_V": r"$\langle K\rangle_V$", "alpha_V": r"$\langle\alpha\rangle_V$"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--w5c", required=True)
    ap.add_argument("--w5", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    W = json.load(open(args.w5c))
    rows = {(r["run"], r["t_req"]): r for r in W["rows"]}
    T = (12.0, 14.0, 18.0, 21.0)
    out = {"rows": [], "checks": {}}
    for t in T:
        g2, g1 = rows[("gd256", t)], rows[("gd128", t)]
        z1, g8, z8 = rows[("zs128", t)], rows[("gd8", t)], rows[("zs8", t)]
        e = {"t": t, "a": g2["a"], "t256": g2["t"], "t128": g1["t"]}
        for k in STATS:
            e[f"M_{k}"] = g2[k] / g1[k]
            e[f"R1_{k}"] = g1[k] / z1[k]
            e[f"R8_{k}"] = g8[k] / z8[k]
        out["rows"].append(e)
        print(json.dumps({k: (round(v, 5) if isinstance(v, float) else v) for k, v in e.items()}),
              flush=True)

    # (i) repeat of W5's rows of the same files
    W5 = json.load(open(args.w5))
    w5rows = W5["rows"] if isinstance(W5, dict) else W5
    rep = []
    for r in w5rows:
        if r.get("run") != "gd256":
            continue
        for t in (12.0, 18.0):
            n = rows[("gd256", t)]
            if os.path.basename(r.get("file", "")) == os.path.basename(n["file"]):
                d = max(abs(n[k] / r[k] - 1.0) for k in ("I_B", "I_B_void", "I_B_core", "B2_q50", "B2_q90"))
                rep.append({"t": t, "file": os.path.basename(n["file"]), "max_rel_diff": d})
    out["checks"]["i_repeat"] = rep
    i_hold = len(rep) == 2 and all(x["max_rel_diff"] <= 1e-4 for x in rep)
    by = {round(e["t"]): e for e in out["rows"]}
    mib = [by[14]["M_I_B"], by[21]["M_I_B"]]
    ii_hold = all(1.7 <= x <= 2.6 for x in mib)
    ii_ref = 0.84 <= by[21]["M_I_B"] <= 1.19
    med = [abs(by[14]["M_B2_q50"] - 1), abs(by[21]["M_B2_q50"] - 1)]
    llh = [abs(by[14]["M_I_B_void"] - 1), abs(by[21]["M_I_B_void"] - 1)]
    iii_hold = all(x <= 0.015 for x in med) and all(x <= 0.03 for x in llh)
    iii_ref = med[1] > 0.05
    admitted = {k: bool(0.95 <= by[21][f"M_{k}"] <= 1.05) for k in ("I_B", "I_B_core", "I_B_void",
                                                                     "B2_q50", "B2_q90")}
    out["verdict"] = {"i": "HOLDS" if i_hold else "REFUTED",
                      "ii": "HOLDS" if ii_hold else ("REFUTED" if ii_ref else "FAILS (not refuted)"),
                      "iii": "HOLDS" if iii_hold else ("REFUTED" if iii_ref else "FAILS (not refuted)"),
                      "M_I_B": mib, "abs_M_minus_1_median": med, "abs_M_minus_1_larger_lapse": llh,
                      "admitted_for_G3": admitted}
    print(json.dumps(out["checks"]), flush=True)
    print(json.dumps(out["verdict"]), flush=True)
    with open(os.path.join(args.out, "judge_w5c.json"), "w") as f:
        json.dump(out, f, indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nrpic import figstyle as fs
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(11.0, 3.6))
    A = [e["a"] for e in out["rows"]]
    for x, k in zip(ax, ("B2_q50", "I_B_void", "I_B")):
        x.plot(A, [np.sqrt(e[f"M_{k}"]) for e in out["rows"]], "s-", color="C2",
               label="mesh 256$^3$/128$^3$ (Gamma driver, 1 ppc)")
        x.plot(A, [np.sqrt(e[f"R1_{k}"]) for e in out["rows"]], "o:", color="C0",
               label="gauge, 1 ppc (Gamma driver/zero shift)")
        x.plot(A, [np.sqrt(e[f"R8_{k}"]) for e in out["rows"]], "o-", color="C1",
               label="gauge, 8 ppc")
        x.axhspan(np.sqrt(0.95), np.sqrt(1.05), color="0.9", zorder=0)
        x.axhline(1.0, color="0.5", lw=0.8)
        x.set_xscale("log")
        x.set_xlabel("$a$")
        x.set_ylabel("ratio (amplitude, square root of power)", fontsize=8)
        x.set_title(LABEL[k], fontsize=9)
    ax[0].legend(fontsize=6.5, loc="lower left")
    fig.tight_layout()
    fig.savefig(os.path.join(args.out, "judge_w5c.png"), dpi=150)
    print("wrote", os.path.join(args.out, "judge_w5c.png"))


if __name__ == "__main__":
    main()
