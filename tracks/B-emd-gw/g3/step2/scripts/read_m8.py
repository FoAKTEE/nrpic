#!/usr/bin/env python3
"""Early reading of M8 (q0127; 0.014, 256^3, 8 ppc, Gamma driver) at the dumps it has reached.

Raw exact per-mode band power (|k| <= 8 k_f, the reader of A1: review_check2.measure_arrays,
dumps chosen by header time) of M8 against its particle partner q0060 (256^3, 1 ppc,
B-20261126-105021-6343c13; K2) and its mesh partner q0107 (128^3, 8 ppc,
B-20261128-034731-640f4f4; G3-2), at every M8 dump with t > 0; a partner without a dump at that
time is log-interpolated in a between the two dumps around it (read_step1.bracket/interp).
Writes m8_early.json and m8_early.png/pdf into the output directory only.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "step01", "scripts"))
import read_step1 as r1                                   # noqa: E402
import matplotlib                                         # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                           # noqa: E402

S = r1.S
M = {"M8": f"{S}/B-20261201-143118-79d4c7a/bin",
     "q0060": f"{S}/B-20261126-105021-6343c13/bin",
     "q0107": f"{S}/B-20261128-034731-640f4f4/bin"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--np", type=int, default=2)
    ap.add_argument("--coarse", action="store_true",
                    help="cause test: q0107 at the M8 times interpolated from its dumps at integer t only "
                         "(the cadence of q0060) against its own neighbouring dumps")
    o = ap.parse_args()
    if o.coarse:
        return coarse(o)
    times = [th for th, fn in r1.index(M["M8"]) if th > 1e-6]
    plan, sel = [], {}
    for t in times:
        for m, d in M.items():
            b = r1.bracket(d, t)
            if b is None:
                continue
            sel[(m, t)] = b
            plan += [(fn, False) for th, fn in b]
    rows = r1.measure(plan, o.np)
    res = []
    for t in times:
        a = float(r1.rc.vlib.scale(t))
        rec = {"t": t, "a": a}
        for m in M:
            if (m, t) in sel:
                rec["P_" + m] = r1.interp([rows[fn] for th, fn in sel[(m, t)]], a, "raw_exact")
        if "P_q0060" in rec:
            rec["K2_amp_ratio_M8_q0060"] = float(np.sqrt(rec["P_M8"]/rec["P_q0060"]))
        if "P_q0107" in rec:
            rec["G32_amp_ratio_M8_q0107"] = float(np.sqrt(rec["P_M8"]/rec["P_q0107"]))
        res.append(rec)
        print(json.dumps(rec), flush=True)
    json.dump({"rows": res, "dirs": M}, open(os.path.join(o.out, "m8_early.json"), "w"), indent=1)
    r1.fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(10, 4))
    for m, mk in (("M8", "o"), ("q0060", "s"), ("q0107", "^")):
        xs = [r["a"] for r in res if "P_" + m in r]
        ax[0].semilogy(xs, [r["P_" + m] for r in res if "P_" + m in r], mk + "-", label=m)
    ax[0].set_xlabel("a")
    ax[0].set_ylabel(r"band power $h_B^2$ (raw, exact, $|k|\leq 8k_f$)")
    ax[0].legend(fontsize=8)
    ax[0].set_title("M8 early dumps and partners")
    for key, mk, lab in (("K2_amp_ratio_M8_q0060", "s", "M8 / q0060 (8 vs 1 ppc, 256^3)"),
                         ("G32_amp_ratio_M8_q0107", "^", "M8 / q0107 (256^3 vs 128^3, 8 ppc)")):
        xs = [r["a"] for r in res if key in r]
        ax[1].plot(xs, [r[key] for r in res if key in r], mk + "-", label=lab)
    ax[1].axhspan(0.97, 1.03, color="0.9", label="G3-2 band 0.97-1.03")
    ax[1].axhline(1.0, c="k", lw=0.6)
    ax[1].set_xlabel("a")
    ax[1].set_ylabel(r"amplitude ratio $h_B/h_B$")
    ax[1].legend(fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(o.out, f"m8_early.{ext}"), dpi=130)


def coarse(o):
    d = M["q0107"]
    rows_all = r1.index(d)
    times = [th for th, fn in r1.index(M["M8"]) if th > 1e-6]
    plan = []
    sel = {}
    for t in times:
        fine = r1.bracket(d, t)
        ints = [(th, fn) for th, fn in rows_all if abs(th - round(th)) < 0.02]   # header times are 0.25 n + 0.008
        lo = [x for x in ints if x[0] <= t + 0.02]
        hi = [x for x in ints if x[0] > t + 0.02]
        crs = [lo[-1]] if abs(lo[-1][0] - t) < 1e-6 else [lo[-1], hi[0]]
        sel[t] = (fine, crs)
        plan += [(fn, False) for th, fn in fine + crs]
    rows = r1.measure(plan, o.np)
    res = []
    for t in times:
        a = float(r1.rc.vlib.scale(t))
        fine, crs = sel[t]
        pf = r1.interp([rows[fn] for th, fn in fine], a, "raw_exact")
        pc = r1.interp([rows[fn] for th, fn in crs], a, "raw_exact")
        rec = {"t": t, "a": a, "P_fine": pf, "P_coarse": pc, "fine_files": [fn for th, fn in fine],
               "coarse_files": [fn for th, fn in crs], "amp_ratio_fine_over_coarse": float(np.sqrt(pf/pc))}
        res.append(rec)
        print(json.dumps(rec), flush=True)
    json.dump({"rows": res}, open(os.path.join(o.out, "m8_coarse.json"), "w"), indent=1)
    r1.fs.use_style()
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.plot([r["a"] for r in res], [r["amp_ratio_fine_over_coarse"] for r in res], "o-",
            label="q0107: neighbouring dumps / dumps at integer t")
    ax.axhline(1.0, c="k", lw=0.6)
    ax.set_xlabel("a")
    ax.set_ylabel("amplitude ratio")
    ax.set_title("interpolation over 1.0 in t, early band")
    ax.legend(fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(o.out, f"m8_coarse.{ext}"), dpi=130)


if __name__ == "__main__":
    main()
