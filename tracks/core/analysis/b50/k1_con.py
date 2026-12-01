#!/usr/bin/env python3
"""Prediction KM of tracks/core/JOURNAL.md (batch 50): is the constraint record of the K1
card run (k1_la32 of q0136) against the processor run c_la25 a rounding quantity?

    python3 k1_con.py OUTDIR --card CARD_RUN_DIR --cpu BATTERY_RUN_DIR --floor F_RUN_DIR

Reads `srt.sf.con.hst` of k1_la32 (card), runs/c_la25 (processor, scale 1) and runs/la25s
(processor, noise_tensor_scale = 1e-3, test F). Columns (1-based in the file header):
1 time, 4 <|H|/[H]>, 7 <|M|/[M]>, 10 <[H]>, 11 <[M]>, 12 <|H|>, 13 <|M|>.
Writes OUTDIR/summary.json and fig_k1_con.{png,pdf}."""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import figstyle as fs  # noqa: E402

T, HR, MR, HS, MS, HA, MA = 0, 3, 6, 9, 10, 11, 12


def load(d):
    return np.loadtxt(os.path.join(d, "srt.sf.con.hst"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--card", required=True)
    ap.add_argument("--cpu", required=True)
    ap.add_argument("--floor", required=True)
    ap.add_argument("--pert", default=None,
                    help="processor rerun of the K1 deck with cfl_number 0.25*(1+1e-12)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    c = load(os.path.join(a.card, "k1_la32"))
    p = load(os.path.join(a.cpu, "runs", "c_la25"))
    s = load(os.path.join(a.floor, "runs", "la25s"))
    m = min(len(c), len(p), len(s))
    c, p, s = c[:m], p[:m], s[:m]
    assert np.abs(c[:, T] - p[:, T]).max() == 0.0
    tdiff = float(np.abs(s[:, T] - p[:, T]).max())
    late = p[:, T] > 0.5
    early_h = late & (p[:, T] < 1.2)
    out = dict(records=m, time_mismatch_floor_run=tdiff)
    # (i) absolute <|M|> at scale 1e-3 against scale 1
    rM = s[:, MA]/p[:, MA]
    out["absM_scale1e-3_over_scale1"] = [float(rM[late].min()), float(rM[late].max())]
    rH = s[:, HA]/p[:, HA]
    out["absH_scale1e-3_over_scale1_t_lt_1.2"] = [float(rH[early_h].min()),
                                                  float(rH[early_h].max())]
    out["absH_scale1e-3_over_scale1_all_late"] = [float(rH[late].min()), float(rH[late].max())]
    # (ii) the scale [M] against the amplitude
    rS = s[:, MS]/p[:, MS]
    out["scaleM_scale1e-3_over_scale1"] = [float(rS[late].min()), float(rS[late].max())]
    out["relM_scale1e-3_over_scale1"] = [float((s[:, MR]/p[:, MR])[late].min()),
                                         float((s[:, MR]/p[:, MR])[late].max())]
    # (iii) card against processor
    dM = np.abs(c[:, MA]/p[:, MA] - 1.0)
    dH = np.abs(c[:, HA]/p[:, HA] - 1.0)
    out["card_vs_cpu_absM_rel_max"] = float(dM[late].max())
    out["card_vs_cpu_absH_rel_max"] = float(dH[late].max())
    out["card_vs_cpu_relM_rel_max"] = float(np.abs(c[:, MR]/p[:, MR] - 1.0)[late].max())
    out["absM_range_scale1"] = [float(p[late, MA].min()), float(p[late, MA].max())]
    out["absM_range_scale1e-3"] = [float(s[late, MA].min()), float(s[late, MA].max())]
    out["held_i"] = bool(rM[late].min() > 1/3 and rM[late].max() < 3)
    out["refuted"] = bool(rM[late].min() < 1e-2)
    out["held_iii"] = bool(out["card_vs_cpu_absM_rel_max"] <= 1e-2)
    if a.pert:
        q = load(a.pert)[:m]
        out["pert_time_max_rel"] = float(np.abs(q[late, T]/p[late, T] - 1.0).max())
        dq = np.abs(q[:, MR]/p[:, MR] - 1.0)
        dqh = np.abs(q[:, HR]/p[:, HR] - 1.0)
        out["pert_vs_cpu_relM_rel_max"] = float(dq[late].max())
        out["pert_vs_cpu_relH_rel_max_t_lt_1.2"] = float(dqh[early_h].max())
        out["pert_vs_cpu_relH_rel_max"] = float(dqh[late].max())
        out["pert_vs_card_relM_rel_max"] = float(np.abs(q[:, MR]/c[:, MR] - 1.0)[late].max())
        out["KP_refuted"] = bool(out["pert_vs_cpu_relM_rel_max"] < 2.5e-5)
        out["KP_held"] = bool(out["card_vs_cpu_relM_rel_max"]/10 <= out["pert_vs_cpu_relM_rel_max"]
                              <= 10*out["card_vs_cpu_relM_rel_max"])
    with open(os.path.join(a.out, "summary.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    print(json.dumps(out, indent=1))

    fs.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH, 2.8))
    t = p[:, T]
    ax[0].semilogy(t, p[:, MA], color=fs.PAL["blue"], label=r"processor, $s=1$")
    ax[0].semilogy(t, c[:, MA], color=fs.PAL["red"], ls="--", label=r"card, $s=1$")
    ax[0].semilogy(t, s[:, MA], color=fs.PAL["yellow"], label=r"processor, $s=10^{-3}$")
    ax[0].set_ylabel(r"$\langle|M|\rangle$")
    ax[0].legend(fontsize=6)
    ax[1].semilogy(t, p[:, MS], color=fs.PAL["blue"], label=r"$\langle[M]\rangle$, $s=1$")
    ax[1].semilogy(t, s[:, MS], color=fs.PAL["yellow"],
                   label=r"$\langle[M]\rangle$, $s=10^{-3}$")
    ax[1].semilogy(t, p[:, HA], color=fs.PAL["blue"], ls=":", label=r"$\langle|H|\rangle$, $s=1$")
    ax[1].semilogy(t, s[:, HA], color=fs.PAL["yellow"], ls=":",
                   label=r"$\langle|H|\rangle$, $s=10^{-3}$")
    ax[1].legend(fontsize=6)
    ax[2].semilogy(t[1:], dM[1:] + 1e-17, color=fs.PAL["red"], label=r"$\langle|M|\rangle$")
    ax[2].semilogy(t[1:], dH[1:] + 1e-17, color=fs.PAL["blue"], label=r"$\langle|H|\rangle$")
    if a.pert:
        ax[2].semilogy(t[1:], dq[1:] + 1e-17, color=fs.PAL["green"],
                       label=r"processor $c(1+10^{-12})$ over processor, $\langle|M|/[M]\rangle$")
    ax[2].axhline(1e-6, **fs.GUIDE)
    ax[2].set_ylabel("card over processor, minus 1")
    ax[2].legend(fontsize=6)
    for x in ax:
        x.set_xlabel(r"$t\,H_*$")
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_k1_con"))


if __name__ == "__main__":
    main()
