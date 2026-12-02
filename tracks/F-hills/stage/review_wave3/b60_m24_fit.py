#!/usr/bin/env python3
"""Batch 60, prediction P60-0 (tracks/F-hills/JOURNAL.md): does the pair alone at m/24
(binary_conv/inputs/bin_m24.athinput) fit one card, and what does it cost to 80 M?

MeshBlock tree model: g2mesh/scripts/tree3.py (exact against `athena -m` at t = 0, JOURNAL BC-0),
evaluated along the MEASURED puncture tracks of the closed pair-alone runs (m/16: R16n + B + B2,
0-140 M; m/12: R12, 0-21 M), not along a Newtonian track. Calibration: the model on each run's
own deck along its own track against the MeshBlock counts its segment logs print at the end of
every segment. Robustness: a sweep of the pair's separation (2.5-8 M) and orientation about the
centre of mass at each sampled time of the m/16 track. Memory: the card's peak memory against
max_nmb_per_rank from the segment logs of every chain of this owner on bc-ak05-gpu.
Cost: card-hours per M of the closed m/16 and m/12 pair-alone chains (PHASE_PLAN section 2)
scaled by MeshBlock-cycles per M (cycles per M = 1/(cfl h_finest)).

Output (--out): b60_m24_fit.json, fig_b60_m24_fit.{png,pdf}.
"""
import argparse
import glob
import json
import os
import re
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
WT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(WT, "tracks/F-hills/nr_first/scripts"))
sys.path.insert(0, os.path.join(WT, "tracks/F-hills/g2mesh/scripts"))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(WT, "python"))
import b11_cards as bc  # noqa: E402
import tree3  # noqa: E402
from nrpic import figstyle as fs  # noqa: E402

INP = os.path.join(WT, "tracks/F-hills/binary_conv/inputs")
DECK = {"m12": f"{INP}/bin_m12.athinput", "m16": f"{INP}/bin_m16.athinput",
        "m24": f"{INP}/bin_m24.athinput"}
# measured card-hours per M of evolution of the closed pair-alone chains (PHASE_PLAN.md section 2:
# R16n + B + B2 2.51 + 9.28 + 3.53 over 140 M; R12 1.67 over 21.06 M)
CH_PER_M = {"m16": (2.51 + 9.28 + 3.53) / 140.0, "m12": 1.67 / 21.06}
CARD_MIB = 81920


def seg_counts(run):
    """(time, MeshBlocks) at the end of each segment of a chain (segment logs)."""
    out = []
    for log in sorted(glob.glob(os.path.join(run, "chain", "seg*.log"))):
        txt = open(log, errors="replace").read()
        nm = re.findall(r"Current number of MeshBlocks = (\d+)", txt)
        tt = re.findall(r"time=([0-9.eE+-]+)\s+cycle=(\d+)", txt)
        if nm and tt:
            out.append((float(tt[-1][0]), int(nm[-1])))
    return out


def mem_points():
    pts = []
    for run in sorted(glob.glob("/data/haiyangw/nrpic/scratch/F-hills/F-2026112*")
                      + glob.glob("/data/haiyangw/nrpic/scratch/F-hills/F-202612*")):
        deck = os.path.join(run, "chain", "input.athinput")
        if not os.path.exists(deck):
            continue
        slots = None
        for line in open(deck, errors="replace"):
            m = re.match(r"\s*max_nmb_per_rank\s*=\s*(\d+)", line)
            if m:
                slots = int(m.group(1))
        peaks = []
        for log in glob.glob(os.path.join(run, "chain", "seg*.log")):
            peaks += [int(x) for x in re.findall(r"gpu_mem_peak_MiB=(\d+)",
                                                 open(log, errors="replace").read())]
        if slots and peaks:
            pts.append((os.path.basename(run), slots, max(peaks)))
    return pts


def model_series(deck, t, x):
    T = tree3.Tree(tree3.read_athinput(deck))
    return np.array([tree3.total(T.build(x[k])) for k in range(len(t))]), T


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--dt", type=float, default=1.0)
    ap.add_argument("--tend", type=float, default=140.0)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}

    # measured tracks
    tracks = {}
    for name, key in (("B", "m16"), ("R12", "m12")):
        tr = bc.trackers(name)
        t0 = tr[0]["t"]
        ts = np.arange(0.0, min(a.tend, t0[-1]) + 1e-9, a.dt)
        X = np.stack([np.stack([np.interp(ts, tr[n]["t"], tr[n]["x"][:, c]) for c in range(3)], 1)
                      for n in (0, 1)], 1)                 # (nt, 2, 3)
        tracks[key] = (ts, X)

    # calibration: each run's deck along its own track against its segment logs
    calib = {}
    for key, runs in (("m16", ["R16n", "B", "B2"]), ("m12", ["R12"])):
        ts, X = tracks[key]
        ser, _ = model_series(DECK[key], ts, X)
        logs = [p for r in runs for p in seg_counts(bc.RUNS[r])]
        rows = []
        for tl, nl in logs:
            if tl <= ts[-1]:
                k = int(np.argmin(np.abs(ts - tl)))
                rows.append(dict(t=tl, log=nl, model=int(ser[k]), rel=(ser[k] - nl) / nl))
        calib[key] = dict(series=ser.tolist(), t=ts.tolist(), rows=rows,
                          max_rel=max((abs(r["rel"]) for r in rows), default=None))
        print(f"calibration {key}: {len(rows)} segment ends; model/log - 1 in "
              f"[{min(r['rel'] for r in rows):+.3f}, {max(r['rel'] for r in rows):+.3f}]")
    res["calibration"] = calib

    # m/24 along the measured m/16 and m/12 tracks
    m24 = {}
    for key in ("m16", "m12"):
        ts, X = tracks[key]
        ser, T24 = model_series(DECK["m24"], ts, X)
        k80 = ts <= 80.0 + 1e-9
        m24[key] = dict(t=ts.tolist(), series=ser.tolist(), max_to80=int(ser[k80].max()),
                        mean_to80=float(ser[k80].mean()), max_all=int(ser.max()),
                        start=int(tree3.total(T24.build(X[0], start=True))))
        print(f"m24 along {key} track: start {m24[key]['start']} max(0-80) {m24[key]['max_to80']} "
              f"mean(0-80) {m24[key]['mean_to80']:.0f} max(all, to {ts[-1]:.0f}) {m24[key]['max_all']}")
    res["m24"] = m24
    res["h_finest_m24"] = T24.h(T24.lmax)

    # sweep of separation and orientation about the centre of mass of the m/16 track
    ts, X = tracks["m16"]
    seps = np.arange(2.5, 8.01, 0.5)
    angs = np.deg2rad(np.arange(0, 180, 15))
    T24 = tree3.Tree(tree3.read_athinput(DECK["m24"]))
    T16 = tree3.Tree(tree3.read_athinput(DECK["m16"]))
    sweep24, sweep16 = [], []
    for k in range(0, len(ts), max(1, int(round(20.0 / a.dt)))):
        cm = 0.5 * (X[k, 0] + X[k, 1])
        row24, row16 = [], []
        for s in seps:
            best24 = best16 = 0
            for th in angs:
                d = 0.5 * s * np.array([np.cos(th), np.sin(th), 0.0])
                pos = np.array([cm + d, cm - d])
                best24 = max(best24, tree3.total(T24.build(pos)))
                best16 = max(best16, tree3.total(T16.build(pos)))
            row24.append(best24)
            row16.append(best16)
        sweep24.append(dict(t=float(ts[k]), max_over_angle=row24))
        sweep16.append(dict(t=float(ts[k]), max_over_angle=row16))
    res["sweep"] = dict(seps=seps.tolist(), m24=sweep24, m16=sweep16,
                        m24_max=int(max(max(r["max_over_angle"]) for r in sweep24)),
                        m16_max=int(max(max(r["max_over_angle"]) for r in sweep16)))
    print(f"sweep (sep 2.5-8 M, 12 angles, every 20 M of the m16 track's centre of mass): "
          f"m24 max {res['sweep']['m24_max']}, m16 max {res['sweep']['m16_max']}")

    # memory against slots
    pts = mem_points()
    res["memory_points"] = pts
    sl = np.array([p[1] for p in pts], float)
    mb = np.array([p[2] for p in pts], float)
    uniq = sorted(set(sl))
    if len(uniq) >= 2:
        A = np.vstack([sl, np.ones_like(sl)]).T
        slope, icpt = np.linalg.lstsq(A, mb, rcond=None)[0]
        res["memory_fit"] = dict(slope_MiB_per_slot=float(slope), intercept_MiB=float(icpt),
                                 slots_at_card=float((CARD_MIB - icpt) / slope),
                                 spread_MiB={str(int(s)): [int(mb[sl == s].min()), int(mb[sl == s].max())]
                                             for s in uniq})
        print(f"memory: {len(pts)} chains, slots {uniq}; peak MiB per slot {slope:.2f}, "
              f"card full at {res['memory_fit']['slots_at_card']:.0f} slots")

    # cost: card-hours per M scaled by MeshBlock-cycles per M from the measured chains
    cfl = 0.25
    cyc = {k: 1.0 / (cfl * tree3.Tree(tree3.read_athinput(DECK[k])).h(
        tree3.Tree(tree3.read_athinput(DECK[k])).lmax)) for k in DECK}
    mean_own = {"m16": float(np.mean(calib["m16"]["series"])),
                "m12": float(np.mean(calib["m12"]["series"]))}
    cost = {}
    for ref in ("m16", "m12"):
        rate = cyc[ref] * mean_own[ref] / (CH_PER_M[ref] * 3600.0)   # MeshBlock-cycles per s
        for trk in ("m16", "m12"):
            ch80 = 80.0 * cyc["m24"] * m24[trk]["mean_to80"] / rate / 3600.0
            cost[f"rate_from_{ref}_track_{trk}"] = dict(rate_mbcps=rate, card_hours_to_80=ch80)
            print(f"cost: rate from {ref} chains {rate:.0f} MeshBlock-cycles/s; m24 along {trk} "
                  f"track to 80 M: {ch80:.1f} card-hours")
    res["cycles_per_M"] = cyc
    res["cost"] = cost
    with open(os.path.join(a.out, "b60_m24_fit.json"), "w") as f:
        json.dump(res, f, indent=1)

    # figure
    fs.apply() if hasattr(fs, "apply") else None
    fig, ax = plt.subplots(1, 3, figsize=(13.5, 4.0))
    for key, c in (("m16", "C0"), ("m12", "C1")):
        cal = calib[key]
        ax[0].plot(cal["t"], cal["series"], color=c, lw=1.0, label=f"model, {key} deck on its track")
        ax[0].plot([r["t"] for r in cal["rows"]], [r["log"] for r in cal["rows"]], "o", color=c,
                   ms=4, mfc="none", label=f"segment logs, {key}")
    for key, ls in (("m16", "-"), ("m12", "--")):
        ax[0].plot(m24[key]["t"], m24[key]["series"], color="C3", ls=ls, lw=1.3,
                   label=f"model, m24 deck on {key} track")
    ax[0].axhline(3000, color="k", lw=0.8, ls=":")
    ax[0].text(2, 3020, "3000 slots", fontsize=8)
    ax[0].axvline(80, color="0.5", lw=0.6)
    ax[0].set_xlabel("t [M_pair units of the deck]")
    ax[0].set_ylabel("MeshBlocks")
    ax[0].set_title("(a) tree along measured tracks")
    ax[0].legend(fontsize=6.5, loc="lower right")
    for r in res["sweep"]["m24"]:
        ax[1].plot(seps, r["max_over_angle"], color="C3", alpha=0.35 + 0.65 * r["t"] / ts[-1], lw=1)
    for r in res["sweep"]["m16"]:
        ax[1].plot(seps, r["max_over_angle"], color="C0", alpha=0.35 + 0.65 * r["t"] / ts[-1], lw=1)
    ax[1].axhline(3000, color="k", lw=0.8, ls=":")
    ax[1].set_xlabel("pair separation [deck units]")
    ax[1].set_ylabel("MeshBlocks (max over 12 orientations)")
    ax[1].set_title("(b) sweep: m24 (red), m16 (blue)")
    if pts:
        ax[2].plot(sl, mb / 1024.0, "o", color="C2", ms=4)
        if "memory_fit" in res:
            xx = np.linspace(1800, 3200, 10)
            ax[2].plot(xx, (res["memory_fit"]["slope_MiB_per_slot"] * xx
                            + res["memory_fit"]["intercept_MiB"]) / 1024.0, color="C2", lw=0.8)
        ax[2].axhline(CARD_MIB / 1024.0, color="k", lw=0.8, ls=":")
        ax[2].text(1850, CARD_MIB / 1024.0 + 0.5, "card (80 GiB)", fontsize=8)
    ax[2].set_xlabel("max_nmb_per_rank (slots)")
    ax[2].set_ylabel("peak card memory [GiB]")
    ax[2].set_title("(c) memory, bc-ak05-gpu chains")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(a.out, f"fig_b60_m24_fit.{ext}"), dpi=150)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
