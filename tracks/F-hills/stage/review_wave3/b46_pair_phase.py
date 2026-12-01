#!/usr/bin/env python3
"""Batch 46, prediction PP46 (tracks/F-hills/JOURNAL.md): the orbital phase of the pair alone at
m/8 (R8) and m/12 (R12, 0-21 M) against m/16 (R16n + B + B2, 0-140 M), and of the passage (C + C2
against A + A2), from the trackers (coordinate quantities; b11_cards joins and pair()).
Output (--out): b46_pair_phase.json, fig_b46_pair_phase.{png,pdf}.
"""
import argparse
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WT, "tracks/F-hills/nr_first/scripts"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(WT, "python"))
import b11_cards as bc  # noqa: E402
from nrpic import figstyle as fs  # noqa: E402


def phase(name):
    t, s, ph, _ = bc.pair(bc.trackers(name), 0, 1)
    return t, s, ph


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR", "."))
    o = ap.parse_args()
    os.makedirs(o.out, exist_ok=True)
    ref = {"alone": phase("B"), "passage": phase("A")}
    others = {"alone": {"m/12 (R12)": "R12", "m/8 (R8)": "R8"}, "passage": {"m/12 (C + C2)": "C"}}
    res = {}
    fs.use_style()
    fig, axs = plt.subplots(2, 1, figsize=(6.4, 6.0), sharex=True)
    for k, (kind, d) in enumerate(others.items()):
        tr, sr, pr = ref[kind]
        for lab, name in d.items():
            t, s, p = phase(name)
            tt = t[(t >= max(t[0], tr[0])) & (t <= min(t[-1], tr[-1]))]
            dph = np.degrees(np.interp(tt, t, p) - np.interp(tt, tr, pr))
            ds = np.interp(tt, t, s) - np.interp(tt, tr, sr)
            res[f"{kind}: {lab} minus m/16"] = {
                "t_end": float(tt[-1]),
                "dphi_deg_at": {f"{T:g}": float(np.interp(T, tt, dph)) for T in (5, 10, 15, 20, 40, 60, 80, 100, 120)
                                if T <= tt[-1]},
                "dsep_at": {f"{T:g}": float(np.interp(T, tt, ds)) for T in (5, 10, 15, 20, 40, 60, 80, 100, 120)
                            if T <= tt[-1]}}
            axs[0].plot(tt, dph, lw=1.2, label=f"{kind}: {lab} - m/16")
            axs[1].plot(tt, ds, lw=1.2, label=f"{kind}: {lab} - m/16")
    axs[0].set_ylabel(r"$\Delta\phi$ of the pair [deg]")
    axs[0].set_ylim(-100, 20)
    axs[0].axhline(0, color="0.6", lw=0.6)
    axs[0].legend(fontsize=6)
    axs[1].set_ylabel(r"$\Delta |x_1 - x_2|$ [$M$]")
    axs[1].set_ylim(-1.5, 1.5)
    axs[1].axhline(0, color="0.6", lw=0.6)
    axs[1].set_xlabel(r"$t$ [$M$]")
    axs[0].set_title("Pair phase and separation against m/16 (trackers, coordinate)", fontsize=8)
    fig.tight_layout()
    fs.save(fig, os.path.join(o.out, "fig_b46_pair_phase"))
    with open(os.path.join(o.out, "b46_pair_phase.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
