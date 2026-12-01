#!/usr/bin/env python3
"""Absolute band strain of the GR members against the Newtonian references (g3/scope_check2, item 3).

For each amplitude, the band strain h_B = sqrt(band power) (raw, exact per-mode, |k| <= 8 k_f) of
the GR member in the Gamma driver (gd1: 0.014; S-a: 0.028) and at zero shift (zs1: 0.014;
s028_zs: 0.028, to a = 25) is divided by the band strain of the Newtonian references of the same
particles: the quasi-static near field h_qs = F/(a k^2) and its propagation by the tensor equation
(R^{N,wave}'s h). Readers: own_band.py (dumps) and own_wave.py (source on ng = 64, Green's
function, linear in tau). Prediction: ../JOURNAL.md, entry 2026-12-01 06:20.

    python3 own_abs.py OUTDIR [--np 2]
"""
import argparse
import json
import os
import sys
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import own_wave as ow                # noqa: E402
import own_band as ob                # noqa: E402
import figstyle as fs                # noqa: E402
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402

EP = {"s014": (4.0, 8.0, 16.0, 32.0, 49.0, 64.0, 100.0, 132.0),
      "s028": (4.0, 8.0, 16.0, 25.0, 32.0, 49.0, 66.0)}
GR = {"s014": {"driver": "gd1", "zero shift": "zs1"},
      "s028": {"driver": "Sa", "zero shift": "s028_zs"}}


def gr_job(fn):
    g, t = ob.read_fields(fn)
    a = (1 + t/2)**2
    raw = {ij: g[nm] - (1.0 if ij[0] == ij[1] else 0.0) for nm, ij in zip(ob.NAMES, ob.IJ)}
    return {"file": fn, "a": a, "raw": ob.band(raw, a)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--np", type=int, default=2)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    ow.NGS = (64,)                                   # one analysis mesh here (inherited by the pool)
    b = ow.box(64)
    msk = ow.band(b)
    k, w = b.kk[msk], b.w[msk]
    res = {"newton": {}, "gr": {}}
    for name, (d, tmax) in ow.MEMBERS.items():
        files = []
        for fn in ow.an.snapshots(d):
            with open(fn, "rb") as fh:
                head = fh.read(16)
            if np.frombuffer(head[8:16], np.float64)[0] <= tmax:
                files.append(fn)
        with Pool(args.np) as p:
            rows = sorted(p.map(ow.snap_job, files, chunksize=2), key=lambda r: r["t"])
        tau = np.array([r["t"] for r in rows]) + 2.0
        H = np.stack([r[64] for r in rows])
        taus = [2*np.sqrt(e) for e in EP[name]]
        hw = ow.propagate(tau, H, k, taus, "linear")
        out = []
        for e, T in zip(EP[name], taus):
            i = int(np.clip(np.searchsorted(tau, T) - 1, 0, len(tau) - 2))
            x = (T - tau[i])/(tau[i + 1] - tau[i])
            q = (1 - x)*H[i] + x*H[i + 1]
            out.append({"a": e, "P_wave": ow.power(hw[T], w), "P_qs": ow.power(q, w)})
        res["newton"][name] = out
        print(name, out, flush=True)
    plan, need = set(), []
    for name, gauges in GR.items():
        for gname, m in gauges.items():
            last_t = ob.index(m)[-1][0]
            for e in EP[name]:
                if 2*(np.sqrt(e) - 1) > last_t - 0.3:
                    continue
                f3 = ob.nearest3(m, e)
                need.append((name, gname, e, f3))
                plan.update(f3)
    with Pool(args.np) as p:
        rows = {r["file"]: r for r in p.map(gr_job, sorted(plan))}
    for name, gname, e, f3 in need:
        P = ob.at([rows[f] for f in f3], e, "raw")
        nw = {x["a"]: x for x in res["newton"][name]}[e]
        res["gr"].setdefault(name, {}).setdefault(gname, []).append(
            {"a": e, "P_gr": P, "gr_over_wave": float(np.sqrt(P/nw["P_wave"])),
             "gr_over_qs": float(np.sqrt(P/nw["P_qs"]))})
    v = {}
    for name in GR:
        for gname, rr in res["gr"][name].items():
            v[f"{name} {gname}: h_GR/h_wave"] = {x["a"]: round(x["gr_over_wave"], 4) for x in rr}
    dr = res["gr"]["s014"]["driver"]
    zs = {x["a"]: x for x in res["gr"]["s014"].get("zero shift", [])}
    late = [x["gr_over_wave"] for x in dr if 49 <= x["a"] <= 132]
    v["A-1 driver 0.014 within 0.15 of the wave band at a = 49-132"] = bool(all(abs(r - 1) <= 0.15 for r in late))
    v["A-1 refuted (driver off by > 0.25 at some a in 16-132)"] = bool(
        any(abs(x["gr_over_wave"] - 1) > 0.25 for x in dr if 16 <= x["a"] <= 132))
    v["A-2 zero shift 0.014 off the wave band by > 0.20 at a = 100"] = bool(
        100.0 in zs and abs(zs[100.0]["gr_over_wave"] - 1) > 0.20)
    res["verdict"] = v
    json.dump(res, open(os.path.join(args.out, "own_abs.json"), "w"), indent=1)
    print(json.dumps(v, indent=1), flush=True)
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(10.5, 4.2))
    for j, name in enumerate(("s014", "s028")):
        for gname, mk in (("driver", "o-"), ("zero shift", "s--")):
            rr = res["gr"][name].get(gname, [])
            ax[j].plot([x["a"] for x in rr], [x["gr_over_wave"] for x in rr], mk,
                       label=f"GR {gname} / Newtonian wave")
            ax[j].plot([x["a"] for x in rr], [x["gr_over_qs"] for x in rr], mk[0] + ":", mfc="none",
                       label=f"GR {gname} / Newtonian quasi-static")
        ax[j].axhline(1, c="k", lw=0.6)
        ax[j].set_xscale("log")
        ax[j].set_xlabel("a")
        ax[j].set_ylabel(r"$h_B^{\rm GR}/h_B^{N}$ (raw band, 1 ppc)")
        ax[j].set_title(r"$\sigma_1$ = " + ("0.014" if name == "s014" else "0.028"))
        ax[j].legend(fontsize=7)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(args.out, f"own_abs.{ext}"), dpi=130)


if __name__ == "__main__":
    main()
