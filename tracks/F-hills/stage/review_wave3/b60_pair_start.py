#!/usr/bin/env python3
"""Batch 60, prediction P60-2 (tracks/F-hills/JOURNAL.md): is the m/12 - m/16 difference of the
pair there from the start, or does it grow from truncation?

Pair alone: R8 (m/8, 0-21 M), R12x = R12 + B12 (m/12; B12 = q0129 F-20261201-132855-a0e2e04 is
STILL RUNNING: read to its last row and labelled so), B = R16n + B + B2 (m/16, 0-140 M). Closed
witness: the pair inside the passages, C (= C + C2, m/12) and A (= A + A2, m/16).
Trackers (coordinate quantities; b11_cards joins), member finders (area masses).
Osculating Newtonian elements from s, ds/dt, dphi/dt (quadratic fits over +-2 M), total mass 0.25.
Output (--out): b60_pair_start.json, fig_b60_pair_start.{png,pdf}.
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
MTOT = 0.25
TS = (0.0, 5.0, 10.0, 15.0, 20.0, 25.0, 30.0, 40.0, 50.0, 60.0)
LABEL = {"R8": "alone m/8", "R12x": "alone m/12 (B12 running)", "B": "alone m/16",
         "C": "passage m/12", "A": "passage m/16"}


def elements(name, dt=0.25, half=2.0):
    t, s, ph, _ = bc.pair(bc.trackers(name), 0, 1)
    k = np.r_[True, np.diff(t) > 0]
    t, s, ph = t[k], s[k], ph[k]
    tg = np.arange(0.0, t[-1] - half + 1e-9, dt)
    out = {c: [] for c in ("t", "s", "ph", "sd", "w", "E", "L", "e", "a")}
    for tc in tg:
        m = (t >= tc - half) & (t <= tc + half)
        if m.sum() < 5:
            continue
        x = t[m] - tc
        ps = np.polyfit(x, s[m], 2)
        pp = np.polyfit(x, ph[m], 2)
        sv, sd = ps[2], ps[1]
        w = pp[1]
        E = 0.5 * (sd ** 2 + sv ** 2 * w ** 2) - MTOT / sv
        L = sv ** 2 * w
        e2 = 1.0 + 2.0 * E * L ** 2 / MTOT ** 2
        out["t"].append(tc)
        out["s"].append(sv)
        out["ph"].append(pp[2])
        out["sd"].append(sd)
        out["w"].append(w)
        out["E"].append(E)
        out["L"].append(L)
        out["e"].append(np.sqrt(max(e2, 0.0)))
        out["a"].append(-MTOT / (2.0 * E) if E < 0 else np.inf)
    return {c: np.array(v) for c, v in out.items()}


def at(d, c, t):
    if len(d["t"]) == 0 or t > d["t"][-1] or t < d["t"][0]:
        return None
    return float(np.interp(t, d["t"], d[c]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    el = {n: elements(n) for n in LABEL}
    res = {"elements_at": {}, "horizon_mass": {}, "last_time": {}}
    for n, d in el.items():
        res["last_time"][n] = float(d["t"][-1])
        res["elements_at"][n] = {str(t): {c: at(d, c, t) for c in ("s", "ph", "w", "E", "e", "a")}
                                 for t in TS}
        hz = bc.horizons(n)
        hm = {}
        for i, (h, _) in hz.items():
            if len(h.get("time", [])):
                hm[str(i)] = {str(t): (float(np.interp(t, h["time"], h["mass"]))
                                       if h["time"][0] <= t <= h["time"][-1] else None)
                              for t in (0.0, 5.0, 10.0, 20.0)}
        res["horizon_mass"][n] = hm
    # differences m/12 - m/16, alone and passage
    diffs = {}
    for lo, hi, key in (("R12x", "B", "alone"), ("C", "A", "passage"), ("R8", "B", "alone_m8")):
        rows = {}
        for t in TS:
            r = {}
            for c in ("s", "ph", "e", "a", "E"):
                x, y = at(el[lo], c, t), at(el[hi], c, t)
                r[c] = None if (x is None or y is None) else x - y
            if r["ph"] is not None:
                r["ph"] = float(np.degrees(r["ph"]))
            rows[str(t)] = r
        diffs[key] = rows
    res["diffs_lo_minus_hi"] = diffs
    with open(os.path.join(a.out, "b60_pair_start.json"), "w") as f:
        json.dump(res, f, indent=1)
    for key, rows in diffs.items():
        print(key)
        for t, r in rows.items():
            print(f"  t={float(t):5.1f} " + " ".join(
                f"d{c}={r[c]:+.4f}" if r[c] is not None else f"d{c}=   n/a" for c in ("s", "ph", "e", "a")))
    for n, hm in res["horizon_mass"].items():
        print(n, {i: v["0.0"] for i, v in hm.items()})

    fs.apply() if hasattr(fs, "apply") else None
    fig, ax = plt.subplots(2, 2, figsize=(12, 7.5), sharex=True)
    sty = {"R8": ("C2", "-"), "R12x": ("C1", "-"), "B": ("C0", "-"), "C": ("C1", "--"), "A": ("C0", "--")}
    for n, d in el.items():
        c, ls = sty[n]
        k = d["t"] <= 80.0
        ax[0, 0].plot(d["t"][k], d["s"][k], color=c, ls=ls, lw=1, label=LABEL[n])
        ax[0, 1].plot(d["t"][k], d["e"][k], color=c, ls=ls, lw=1)
        ax[1, 0].plot(d["t"][k], d["a"][k], color=c, ls=ls, lw=1)
    for lo, hi, c, lab in (("R12x", "B", "k", "alone m/12 - m/16"), ("C", "A", "0.5", "passage m/12 - m/16"),
                           ("R8", "B", "C2", "alone m/8 - m/16")):
        tt = np.arange(0.0, 80.0, 0.5)
        tt = tt[(tt <= el[lo]["t"][-1]) & (tt <= el[hi]["t"][-1])]
        de = np.interp(tt, el[lo]["t"], el[lo]["e"]) - np.interp(tt, el[hi]["t"], el[hi]["e"])
        da = (np.interp(tt, el[lo]["t"], el[lo]["a"]) - np.interp(tt, el[hi]["t"], el[hi]["a"]))
        ax[1, 1].plot(tt, de, color=c, lw=1.1, label=f"de, {lab}")
        ax[1, 1].plot(tt, da / 10.0, color=c, lw=1.1, ls=":", label=f"da/10, {lab}")
    for axx in ax.flat:
        axx.axvspan(0, 15, color="0.9", zorder=0)
    ax[0, 0].set_ylabel("pair separation s [M]")
    ax[0, 0].legend(fontsize=7)
    ax[0, 1].set_ylabel("osculating e (Newtonian, M = 0.25)")
    ax[0, 1].set_ylim(0, 1.2)
    ax[1, 0].set_ylabel("osculating a [M]")
    ax[1, 0].set_ylim(0, 15)
    ax[1, 1].set_ylabel("difference")
    ax[1, 1].axhline(0, color="k", lw=0.5)
    ax[1, 1].legend(fontsize=6.5)
    for axx in ax[1]:
        axx.set_xlabel("t [M]  (grey: gauge settling, elements not orbital)")
    fig.suptitle("Pair alone and in the passage: osculating elements per mesh (B12 still running)", fontsize=10)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(a.out, f"fig_b60_pair_start.{ext}"), dpi=150)


if __name__ == "__main__":
    main()
