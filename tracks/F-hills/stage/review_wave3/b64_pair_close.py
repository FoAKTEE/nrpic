#!/usr/bin/env python3
"""Batch 64, prediction P64 (tracks/F-hills/JOURNAL.md): closing reading of q0129, the pair alone at
m/12 (R12 F-20261121-153707-1eaa5d4, 0-21 M, + B12 F-20261201-132855-a0e2e04, 21-140 M, CLOSED),
against the pair alone at m/16 (R16n + B + B2, 0-140 M), over the common time.

Read: pair phase and separation differences (trackers, coordinate); osculating Newtonian elements as
b60_pair_start (quadratic fits over +-2 M, total mass 0.25); an orbit eccentricity from consecutive
separation extremes, e_x = (s_max - s_min)/(s_max + s_min), and a_x = (s_max + s_min)/2 (no
velocities needed); the bound of P61-1 (5 deg, 0.15 M at every sample) applied to m/12 - m/16;
member finders (area mass) of both meshes; cost of B12 from its chain events; size of its directory.
Output (--out): b64_pair_close.json, fig_b64_pair_close.{png,pdf}.
"""
import argparse
import json
import os
import re
import sys
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b60_pair_start as b60  # noqa: E402  (sets bc.RUNS["B12"], bc.CHAIN["R12x"])
bc = b60.bc
fs = b60.fs

TS = (0, 5, 10, 15, 20, 25, 30, 40, 50, 60, 70, 80, 90, 100, 105, 110, 120, 130, 135, 140)
PHI_BOUND, S_BOUND = 5.0, 0.15
LAB = {"R12x": "pair alone m/12 (R12 + B12)", "B": "pair alone m/16 (R16n + B + B2)"}


def orbit_from_extrema(t, s, t0=5.0):
    k = t >= t0
    mins, maxs = bc.local_extrema(t[k], s[k], width=4.0)
    ext = sorted([(a, b, "min") for a, b in mins] + [(a, b, "max") for a, b in maxs])
    # keep alternating extrema only (the smoothing can leave twin points on a flat top)
    alt = []
    for e in ext:
        if alt and alt[-1][2] == e[2]:
            if (e[2] == "min" and e[1] < alt[-1][1]) or (e[2] == "max" and e[1] > alt[-1][1]):
                alt[-1] = e
            continue
        alt.append(e)
    # maxima at the ends of the record (after the gauge settling, 15 M, and at the last sample)
    # are taken as the largest separation in the stretch before the first or after the last
    # minimum; flagged "edge" when that largest value sits at the window's end (a lower bound).
    t15 = t >= 15.0
    if alt and alt[0][2] == "min":
        k = t15 & (t <= alt[0][0])
        if k.any():
            j = int(np.argmax(s[k]))
            alt.insert(0, (float(t[k][j]), float(s[k][j]), "max-edge" if j in (0, k.sum() - 1) else "max"))
    if alt and alt[-1][2] == "min":
        k = t >= alt[-1][0]
        j = int(np.argmax(s[k]))
        alt.append((float(t[k][j]), float(s[k][j]), "max-edge" if j >= k.sum() - 5 else "max"))
    alt = [(a, b, "max" if c == "max" else c) for a, b, c in alt]
    rows = []
    for p, q in zip(alt[:-1], alt[1:]):
        smax = p[1] if p[2] != "min" else q[1]
        smin = p[1] if p[2] == "min" else q[1]
        edge = "max-edge" in (p[2], q[2])
        rows.append({"t_from": p[0], "t_to": q[0], "s_max": smax, "s_min": smin,
                     "e_x": (smax - smin) / (smax + smin), "a_x": 0.5 * (smax + smin),
                     "max_at_edge_lower_bound": edge})
    return alt, rows


def chain_cost(rundir):
    ev = os.path.join(rundir, "chain", "events.log")
    if not os.path.exists(ev):
        return None
    start, total, nseg = {}, 0.0, set()
    pat = re.compile(r"^(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d) seg=(\d+) job=(\d+) (.*)$")
    for line in open(ev, errors="replace"):
        m = pat.match(line.strip())
        if not m:
            continue
        ts = datetime.strptime(m.group(1), "%Y-%m-%d %H:%M:%S")
        seg, msg = int(m.group(2)), m.group(4)
        if msg.startswith("STATUS RUNNING"):
            start[seg] = ts
        elif seg in start and ("wall-clock limit reached" in msg or msg.startswith("finished")
                               or "exit" in msg or "FAILED" in msg or "killed" in msg):
            total += (ts - start.pop(seg)).total_seconds()
            nseg.add(seg)
    return {"segments_with_end": len(nseg), "card_hours_from_events": total / 3600.0}


def dir_size(path):
    tot, rst = 0, 0
    for root, _, files in os.walk(path):
        for f in files:
            p = os.path.join(root, f)
            if os.path.islink(p):
                continue
            n = os.path.getsize(p)
            tot += n
            if f.endswith(".rst"):
                rst += n
    return tot, rst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {"parts": {n: bc.parts(n) for n in LAB}}
    tr = {n: bc.pair(bc.trackers(n), 0, 1) for n in LAB}
    el = {n: b60.elements(n) for n in LAB}
    t12, s12, p12, _ = tr["R12x"]
    t16, s16, p16, _ = tr["B"]
    res["t_end"] = {"R12x": float(t12[-1]), "B": float(t16[-1])}
    tc = t16[(t16 >= max(t12[0], t16[0])) & (t16 <= min(t12[-1], t16[-1]))]
    dphi = np.degrees(np.interp(tc, t12, p12) - np.interp(tc, t16, p16))
    ds = np.interp(tc, t12, s12) - np.interp(tc, t16, s16)
    res["diff_m12_minus_m16_at"] = {}
    for T in TS:
        if T > tc[-1]:
            continue
        r = {"dphi_deg": float(np.interp(T, tc, dphi)), "ds": float(np.interp(T, tc, ds))}
        for c in ("e", "a"):
            x, y = b60.at(el["R12x"], c, float(T)), b60.at(el["B"], c, float(T))
            r["d" + c] = None if (x is None or y is None) else x - y
        r["e_m16"] = b60.at(el["B"], "e", float(T))
        r["e_m12"] = b60.at(el["R12x"], "e", float(T))
        res["diff_m12_minus_m16_at"][str(T)] = r
    # P61-1 bound applied to m/12 - m/16
    kp = np.nonzero(np.abs(dphi) > PHI_BOUND)[0]
    ks = np.nonzero(np.abs(ds) > S_BOUND)[0]
    res["P61-1_bound_first_exceeded"] = {
        "phase_5deg_at": float(tc[kp[0]]) if len(kp) else None,
        "sep_0.15M_at": float(tc[ks[0]]) if len(ks) else None,
        "max_abs_dphi_deg": float(np.max(np.abs(dphi))), "t_of_max_abs_dphi": float(tc[np.argmax(np.abs(dphi))]),
        "dphi_after_105_min_abs": float(np.min(np.abs(dphi[tc >= 105.0]))) if np.any(tc >= 105.0) else None}
    # orbit from separation extrema
    res["orbit_extrema"] = {}
    for n, (t, s, _, _) in tr.items():
        alt, rows = orbit_from_extrema(t, s)
        res["orbit_extrema"][n] = {"extrema": alt, "half_orbits": rows}
    # osculating e time means over windows (orbit-averaged reading)
    res["osc_e_mean"] = {}
    for n in LAB:
        d = el[n]
        res["osc_e_mean"][n] = {f"{w0}-{w1}": float(np.mean(d["e"][(d["t"] >= w0) & (d["t"] < w1)]))
                                for w0, w1 in ((15, 50), (50, 100), (100, 138))
                                if np.any((d["t"] >= w0) & (d["t"] < w1))}
    # member finders
    res["finders"] = {}
    for n in LAB:
        fin = {}
        for i, (h, nfail) in bc.horizons(n).items():
            if len(h.get("t", [])) == 0:
                fin[str(i)] = {"found": 0, "failed": nfail}
                continue
            fin[str(i)] = {"found": int(len(h["t"])), "failed": nfail, "t_last": float(h["t"][-1]),
                           "mass_min": float(np.min(h["mass"])), "mass_max": float(np.max(h["mass"])),
                           "n_above_0.2": int(np.sum(h["mass"] > 0.2))}
        res["finders"][n] = fin
    # cost and size of B12
    rd = bc.RUNS["B12"]
    res["B12_cost"] = chain_cost(rd)
    tot, rst = dir_size(rd)
    res["B12_size"] = {"bytes": tot, "TB": tot / 1e12, "TiB": tot / 2 ** 40, "rst_bytes": rst,
                       "n_rst": len([f for f in os.listdir(os.path.join(rd, "rst")) if f.endswith(".rst")])}
    with open(os.path.join(a.out, "b64_pair_close.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "orbit_extrema"}, indent=1))
    for n, o in res["orbit_extrema"].items():
        print(n)
        for r in o["half_orbits"]:
            print(f"  {r['t_from']:7.2f}-{r['t_to']:7.2f}  smax {r['s_max']:.3f} smin {r['s_min']:.3f}"
                  f"  e_x {r['e_x']:.3f}  a_x {r['a_x']:.3f}  edge {r['max_at_edge_lower_bound']}")

    fs.use_style()
    fig, ax = plt.subplots(2, 2, figsize=(11, 7.2), sharex=True)
    col = {"R12x": "C0", "B": "0.25"}
    for n in LAB:
        t, s, _, _ = tr[n]
        ax[0, 0].plot(t, s, color=col[n], lw=1.0, ls="--" if n == "R12x" else "-", label=LAB[n])
        for e in res["orbit_extrema"][n]["extrema"]:
            ax[0, 0].plot(e[0], e[1], "v" if e[2] == "min" else ("^" if e[2] == "max" else ">"),
                          color=col[n], ms=5)
        d = el[n]
        ax[1, 0].plot(d["t"], d["e"], color=col[n], lw=0.9, ls="--" if n == "R12x" else "-")
        for r in res["orbit_extrema"][n]["half_orbits"]:
            ax[1, 0].plot([r["t_from"], r["t_to"]], [r["e_x"]] * 2, color=col[n], lw=2.4, alpha=0.7)
    ax[0, 0].set_ylabel(r"pair separation $s$ [$M$]")
    ax[0, 0].legend(fontsize=7, frameon=False)
    ax[0, 1].plot(tc, dphi, color="C3", lw=1.2, label=r"$\Delta\phi$ [deg]")
    ax[0, 1].axhspan(-PHI_BOUND, PHI_BOUND, color="C3", alpha=0.12, lw=0)
    ax[0, 1].axhline(0, color="0.6", lw=0.6)
    ax[0, 1].set_ylabel(r"$\Delta\phi$ (m/12 $-$ m/16) [deg]; band $\pm 5$")
    axr = ax[0, 1].twinx()
    axr.plot(tc, ds, color="C0", lw=1.0, label=r"$\Delta s$")
    axr.axhspan(-S_BOUND, S_BOUND, color="C0", alpha=0.10, lw=0)
    axr.set_ylabel(r"$\Delta s$ [$M$] (blue); band $\pm 0.15$", color="C0")
    ax[1, 0].set_ylim(0, 0.8)
    ax[1, 0].set_ylabel("e: osculating (thin), from extrema (thick)")
    tt = np.arange(0.0, min(el["R12x"]["t"][-1], el["B"]["t"][-1]), 0.5)
    de = np.interp(tt, el["R12x"]["t"], el["R12x"]["e"]) - np.interp(tt, el["B"]["t"], el["B"]["e"])
    da = np.interp(tt, el["R12x"]["t"], el["R12x"]["a"]) - np.interp(tt, el["B"]["t"], el["B"]["a"])
    ax[1, 1].plot(tt, de, color="k", lw=1.0, label="de (osculating)")
    ax[1, 1].plot(tt, da / 10.0, color="k", lw=1.0, ls=":", label="da/10 [M] (osculating)")
    ax[1, 1].axhline(0, color="0.6", lw=0.6)
    ax[1, 1].set_ylabel("m/12 $-$ m/16")
    ax[1, 1].set_ylim(-0.4, 0.4)
    ax[1, 1].legend(fontsize=7, frameon=False)
    for axx in ax.flat:
        axx.axvspan(0, 15, color="0.92", zorder=0)
    for axx in ax[1]:
        axx.set_xlabel(r"$t$ [$M$]  (grey: gauge settling)")
    fig.suptitle("Pair alone, m/12 (q0129 closed, 0-140 M) against m/16; trackers, coordinate", fontsize=10)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_b64_pair_close"))


if __name__ == "__main__":
    main()
