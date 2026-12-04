#!/usr/bin/env python3
"""sf_tt2.Reference with draws = "independent" against runs: the coefficients of delta phi
and delta Pi of every mode of the dumps of a two-draw run (slice and later, with the kicks)
against the reference's first-order state.

    ref_check.py <out> <runs directory of nd_runs.py> [--k 0,4,8]
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "python")))
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_tt2 as t2            # noqa: E402
from nrpic import figstyle                # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("runs")
    ap.add_argument("--k", default="0,4,8")
    ap.add_argument("--seed", type=int, default=20261202)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    ks = [int(k) for k in a.k.split(",")]
    rows = []
    for run in json.load(open(os.path.join(a.runs, "runs.json"))):
        if run["seed"] != a.seed:
            continue
        deck = t2.read_deck(os.path.join(run["dir"], run["name"] + ".athinput"), run["args"])
        model = t2.model_from_deck(deck)
        rf = t2.Reference(second_order=False, **model)
        dumps = sorted(glob.glob(os.path.join(run["dir"], "*.sf.*.dump")))
        for k in ks:
            d = sf.read_dump(dumps[k])
            while rf.cycle < d["cycle"]:
                rf.step()
            e = []
            for name, row in (("phi", 0), ("Pi", 1)):
                cm, _ = sf.analyse(d["fields"][name], rf.n)
                cp = rf.state[3][row]
                e.append(float(np.abs(cm - cp).max()/np.abs(cp).max()))
            rows.append(dict(deck=run["deck_key"], ensemble=run["ensemble"], draws=rf.draws,
                             k=k, time=float(d["time"]), err_phi=e[0], err_pi=e[1]))
            print(f"{run['deck_key']} {run['ensemble']} (reference draws = {rf.draws}) t = "
                  f"{d['time']:.2f}: coefficients against the reference, phi {e[0]:.1e} Pi "
                  f"{e[1]:.1e}", flush=True)
    json.dump(rows, open(os.path.join(a.out, "ref_check.json"), "w"), indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    for dk, mk in (("SR", "o"), ("US", "s"), ("UT", "^")):
        rr = [r for r in rows if r["deck"] == dk]
        if rr:
            ax.semilogy([r["time"] for r in rr], [r["err_phi"] for r in rr], mk, ms=5,
                        label=f"{dk} {rr[0]['ensemble']}, " + r"$\delta\phi$")
            ax.semilogy([r["time"] for r in rr], [r["err_pi"] for r in rr], mk, ms=5,
                        mfc="none", label=f"{dk}, " + r"$\delta\Pi$")
    ax.set_xlabel("time")
    ax.set_ylabel("largest coefficient difference / largest coefficient")
    ax.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_ref_check.png"), dpi=150)


if __name__ == "__main__":
    main()
