#!/usr/bin/env python3
"""Constraint levels of the halo-box members at the epochs the G3 scope quotes.

Reads pop.cstat.hst (columns: [1] t, [12] Hr_mean, [16] Mr_mean, the mean relative Hamiltonian
and momentum constraints) of the five Gamma-driver / zero-shift members of the halo box
(L = 8, sigma1 = 0.014) and prints them at a = 25, 49, 64, 100, 132, 141 (a = (1 + t/2)^2).
Restart segments repeat rows: the last row of each time is kept (analyze_gr.read_hst).

  read_constraints.py --out DIR

Judges, with the bounds written in population/JOURNAL.md before this run:
  G8b (constraint part, entry 2026-11-27 19:36): Mr(gd8, a=141) <= Mr(gd1, a=141);
  C1 (entry 2026-11-28 10:50): Mr(gd8)/Mr(gd1) in 0.25-0.45 at a = 49, 64, 100, 132;
       refuted if any lies outside 0.2-0.6.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "python"))
from analyze_gr import read_hst   # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
MEMBERS = {
    "zs1": ([f"{S}/B-20261123-014847-f295ab4"], "128^3, 1 ppc, zero shift"),
    "gd1": ([f"{S}/B-20261124-210431-6bf48af"], "128^3, 1 ppc, Gamma driver"),
    "zs8": ([f"{S}/B-20261124-223926-33194d9", f"{S}/B-20261125-221742-5100a22/p8_cont"],
            "128^3, 8 ppc, zero shift (q0006)"),
    "gd8": ([f"{S}/B-20261128-034731-640f4f4"], "128^3, 8 ppc, Gamma driver (q0107)"),
    "gd256": ([f"{S}/B-20261126-105021-6343c13"], "256^3, 1 ppc, Gamma driver"),
}
A_READ = (25.0, 49.0, 64.0, 100.0, 132.25, 141.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    H = {}
    for k, (ds, _) in MEMBERS.items():
        c = read_hst([os.path.join(d, "pop.cstat.hst") for d in ds])
        H[k] = {"t": c[:, 0], "a": (1.0 + c[:, 0] / 2.0) ** 2, "Hr": c[:, 11], "Mr": c[:, 15]}
    rows = []
    for a in A_READ:
        t = 2.0 * (np.sqrt(a) - 1.0)
        row = {"a": a, "t": t}
        for k, h in H.items():
            i = int(np.argmin(np.abs(h["t"] - t)))
            if abs(h["t"][i] - t) < 0.15:
                row[f"Mr_{k}"] = float(h["Mr"][i])
                row[f"Hr_{k}"] = float(h["Hr"][i])
                row[f"t_{k}"] = float(h["t"][i])
        if "Mr_gd8" in row and "Mr_gd1" in row:
            row["Mr_gd8_over_gd1"] = row["Mr_gd8"] / row["Mr_gd1"]
            row["Hr_gd8_over_gd1"] = row["Hr_gd8"] / row["Hr_gd1"]
        if "Mr_zs8" in row and "Mr_zs1" in row:
            row["Mr_zs8_over_zs1"] = row["Mr_zs8"] / row["Mr_zs1"]
        if "Mr_gd256" in row and "Mr_gd1" in row:
            row["Mr_gd256_over_gd1"] = row["Mr_gd256"] / row["Mr_gd1"]
        rows.append(row)
        print(json.dumps({k: (round(v, 5) if isinstance(v, float) else v) for k, v in row.items()}),
              flush=True)
    r141 = rows[-1]
    g8b = r141["Mr_gd8"] <= r141["Mr_gd1"]
    c1 = [r["Mr_gd8_over_gd1"] for r in rows if r["a"] in (49.0, 64.0, 100.0, 132.25)]
    c1_hold = all(0.25 <= x <= 0.45 for x in c1)
    c1_refuted = any(x < 0.2 or x > 0.6 for x in c1)
    verdict = {"G8b_constraint": "HOLDS" if g8b else "REFUTED",
               "C1": "HOLDS" if c1_hold else ("REFUTED" if c1_refuted else "FAILS (not refuted)"),
               "C1_ratios": c1}
    print(json.dumps(verdict), flush=True)
    with open(os.path.join(args.out, "constraints.json"), "w") as f:
        json.dump({"rows": rows, "verdict": verdict,
                   "members": {k: v[1] for k, v in MEMBERS.items()}}, f, indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nrpic import figstyle as fs
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.6))
    sty = {"zs1": ("C0", "-"), "gd1": ("C1", "-"), "zs8": ("C0", "--"), "gd8": ("C1", "--"),
           "gd256": ("C2", ":")}
    for k, h in H.items():
        col, ls = sty[k]
        ax[0].plot(h["a"], h["Mr"], color=col, ls=ls, lw=1.0, label=MEMBERS[k][1])
        ax[1].plot(h["a"], h["Hr"], color=col, ls=ls, lw=1.0, label=MEMBERS[k][1])
    for a_ in (49.0, 64.0, 100.0, 132.25):
        for x in ax:
            x.axvline(a_, color="0.85", lw=0.6, zorder=0)
    for x, yl, tt in ((ax[0], r"mean relative momentum constraint $\langle|M|\rangle_r$",
                       "(a) momentum constraint"),
                      (ax[1], r"mean relative Hamiltonian constraint $\langle|H|\rangle_r$",
                       "(b) Hamiltonian constraint")):
        x.set_xscale("log"); x.set_yscale("log")
        x.set_xlabel("$a$"); x.set_ylabel(yl, fontsize=8)
        x.set_title(tt, fontsize=9)
    ax[0].legend(fontsize=6.5, loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(args.out, "constraints.png"), dpi=150)
    print("wrote", os.path.join(args.out, "constraints.png"))


if __name__ == "__main__":
    main()
