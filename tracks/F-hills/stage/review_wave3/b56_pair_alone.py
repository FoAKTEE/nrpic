#!/usr/bin/env python3
"""Batch 56, prediction P56 (tracks/F-hills/JOURNAL.md): the pair alone at m/12 (R12, 0-21 M,
joined with its continuation B12 = q0129, F-20261201-132855-a0e2e04, read while it still runs)
against the pair alone at m/16 (R16n + B + B2, 0-140 M), beside the passage's m/12 - m/16 pair
phase (C + C2 against A + A2). Trackers (coordinate quantities; b11_cards joins and pair()),
member finders (summary files, area mass). Output (--out): b56_pair_alone.json,
fig_b56_pair_alone.{png,pdf}.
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

bc.RUNS["B12"] = f"{bc.S}/F-20261201-132855-a0e2e04"
bc.CHAIN["R12x"] = ["R12", "B12"]
bc.RUNS["R12x"] = bc.RUNS["R12"]
TS = (20, 40, 60, 70, 80, 90, 100, 105, 110, 120, 130, 140)


def phase(name):
    t, s, ph, _ = bc.pair(bc.trackers(name), 0, 1)
    return t, s, ph


def diff(a, b):
    t, s, p = a
    tr, sr, pr = b
    tt = t[(t >= max(t[0], tr[0])) & (t <= min(t[-1], tr[-1]))]
    return tt, np.degrees(np.interp(tt, t, p) - np.interp(tt, tr, pr)), np.interp(tt, t, s) - np.interp(tt, tr, sr)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR", "."))
    o = ap.parse_args()
    os.makedirs(o.out, exist_ok=True)
    b16, b12 = phase("B"), phase("R12x")
    a16, c12 = phase("A"), phase("C")
    res = {"B12_parts": bc.parts("R12x"), "t_end_m12_alone": float(b12[0][-1]), "t_end_m16_alone": float(b16[0][-1])}
    ta, dpa, dsa = diff(b12, b16)
    tp, dpp, dsp = diff(c12, a16)
    res["alone: m/12 minus m/16"] = {
        "dphi_deg_at": {f"{T:g}": float(np.interp(T, ta, dpa)) for T in TS if T <= ta[-1]},
        "dsep_at": {f"{T:g}": float(np.interp(T, ta, dsa)) for T in TS if T <= ta[-1]},
        "max_abs_dphi_deg": float(np.max(np.abs(dpa))), "t_end": float(ta[-1])}
    res["passage: m/12 minus m/16"] = {
        "dphi_deg_at": {f"{T:g}": float(np.interp(T, tp, dpp)) for T in TS if T <= tp[-1]},
        "dsep_at": {f"{T:g}": float(np.interp(T, tp, dsp)) for T in TS if T <= tp[-1]}}
    # separation extrema of the pair alone, both meshes, after 21 M
    for lab, (t, s, _) in (("m/12 alone", b12), ("m/16 alone", b16)):
        k = t >= 21.0
        mins, maxs = bc.local_extrema(t[k], s[k])
        res[f"{lab}: separation minima"] = mins
        res[f"{lab}: separation maxima"] = maxs
        res[f"{lab}: separation at"] = {f"{T:g}": bc.at(t, s, T) for T in TS}
        kk = (t >= 21.0)
        j = int(np.argmin(s[kk]))
        res[f"{lab}: minimum after 21 M"] = (float(t[kk][j]), float(s[kk][j]))
    # member finders of the m/12 pair alone (area mass from the summary files)
    hz = bc.horizons("R12x")
    fin = {}
    for n, (h, nfail) in hz.items():
        if len(h["t"]) == 0:
            fin[str(n)] = {"found": 0, "failed": nfail}
            continue
        fin[str(n)] = {"found": int(len(h["t"])), "failed": nfail, "t_last": float(h["t"][-1]),
                       "mass_min": float(np.min(h["mass"])), "mass_max": float(np.max(h["mass"])),
                       "mass_last": float(h["mass"][-1]),
                       "n_above_0.2": int(np.sum(h["mass"] > 0.2))}
    res["m/12 alone: finders"] = fin
    fs.use_style()
    fig, axs = plt.subplots(3, 1, figsize=(6.4, 7.6), sharex=True)
    axs[0].plot(ta, dpa, lw=1.3, color="C0", label="pair alone: m/12 (R12 + B12) - m/16 (R16n + B + B2)")
    axs[0].plot(tp, dpp, lw=1.3, color="C3", label="passage: m/12 (C + C2) - m/16 (A + A2)")
    axs[0].axhline(0, color="0.6", lw=0.6)
    axs[0].set_ylabel(r"$\Delta\phi$ of the pair [deg]")
    axs[0].legend(fontsize=6, frameon=False)
    axs[1].plot(ta, dsa, lw=1.3, color="C0")
    axs[1].plot(tp, dsp, lw=1.3, color="C3")
    axs[1].axhline(0, color="0.6", lw=0.6)
    axs[1].set_ylabel(r"$\Delta |x_1 - x_2|$ [$M$]")
    axs[1].set_ylim(-1.5, 1.5)
    axs[2].plot(b16[0], b16[1], lw=1.0, color="0.3", label="pair alone m/16")
    axs[2].plot(b12[0], b12[1], lw=1.0, color="C0", ls="--", label="pair alone m/12")
    axs[2].set_ylabel(r"$|x_1 - x_2|$ [$M$]")
    axs[2].set_xlabel(r"$t$ [$M$]")
    axs[2].legend(fontsize=6, frameon=False)
    axs[0].set_title(f"Pair alone at m/12 read to {b12[0][-1]:.1f} M (q0129 still running); trackers, coordinate",
                     fontsize=8)
    fig.tight_layout()
    fs.save(fig, os.path.join(o.out, "fig_b56_pair_alone"))
    with open(os.path.join(o.out, "b56_pair_alone.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
