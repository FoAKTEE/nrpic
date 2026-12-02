#!/usr/bin/env python3
"""Central density and source-filter reader of batch 71 (predictions CD and FL: tracks/C-sidm/JOURNAL.md
entry 2026-12-02T23:07Z).

    python3 cd_read.py --out DIR --ref LABEL LABEL:RUN [LABEL:RUN ...]

LABEL a name, RUN a run id under scratch/C-sidm or a run directory with cc.nrpic.hst at its top.
--ref names the member the others are divided by (the full-particle 0.56 member on mesh A).

Per member, from the particle history cc.nrpic.hst (nseries.read_hist: a restarted segment replaces
rows from its first time on):
- t_c, the first linear crossing of alpha_min = 0.3;
- E_probe (column 14, the energy density at the probe; the probe sits at the centre, alpha_probe(0)
  equals alpha_min(0)): 20 M block means over [0, min(t_end, t_c, 300)], and their ratio to the
  reference member's block means;
- the scatter of single samples about their block's mean, relative to the mean (the median over the
  blocks before 200 M), and its ratio to the reference member's (CD.3);
- delta_f = int_E_filtered / int_E - 1 (columns 24 and 9: the integral of the deposited energy
  density after and before the binomial filter with compensation; decision 0075 item 6 says the
  filter is not conservative at faces between refinement levels): at t = 0, its extremes before t_c,
  and after t_c + 50 M.
Writes DIR/cd_read.json and DIR/fig_cd.png. Numbers only; verdicts in the journal.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from nseries import crossing, read_hist, wmean  # noqa: E402

TR = os.path.normpath(os.path.join(HERE, "..", ".."))
WT = os.path.normpath(os.path.join(TR, "..", ".."))
sys.path.insert(0, os.path.join(WT, "python"))
SCR = "/data/haiyangw/nrpic/scratch/C-sidm"
BLOCK = 20.0
TMAX = 300.0


def rdir(x):
    return x if os.path.isdir(x) else os.path.join(SCR, x)


def member(lab, run):
    d = rdir(run)
    h = read_hist(os.path.join(d, "cc.nrpic.hst"))
    t = h["time"]
    o = dict(label=lab, run=os.path.basename(d), t_end=float(t[-1]))
    o["t_c"] = crossing(t, h["alpha_min"], 0.3)
    o["alpha_probe0_minus_alpha_min0"] = float(h["alpha_probe"][0] - h["alpha_min"][0])
    tb = min(o["t_end"], TMAX, o["t_c"] if o["t_c"] is not None else o["t_end"])
    edges = np.arange(0.0, tb - BLOCK + 1e-9, BLOCK)
    e = h["E_probe"]
    bm, sc = [], []
    for a in edges:
        m = wmean(t, e, a, a + BLOCK)
        bm.append(np.nan if m is None else m)
        w = (t >= a) & (t <= a + BLOCK) & np.isfinite(e)
        sc.append(float(np.std(e[w]) / m) if (m is not None and w.sum() > 3) else np.nan)
    o["E_probe0"] = float(e[0])
    o["block_t"] = (edges + BLOCK / 2).tolist()
    o["E_probe_block"] = [None if not np.isfinite(x) else float(x) for x in bm]
    o["scatter_block"] = [None if not np.isfinite(x) else float(x) for x in sc]
    early = [x for tt, x in zip(o["block_t"], sc) if tt < 200 and np.isfinite(x)]
    o["scatter_median_before_200"] = float(np.median(early)) if early else None
    df = h["int_E_filtered"] / h["int_E"] - 1.0
    o["delta_f0"] = float(df[0])
    pre = t <= (o["t_c"] if o["t_c"] is not None else t[-1])
    o["delta_f_pre_min"] = float(df[pre].min())
    o["delta_f_pre_max"] = float(df[pre].max())
    o["delta_f_pre_absmax_t"] = float(t[pre][int(np.argmax(np.abs(df[pre])))])
    # batch 71, added after the first reading (C-20261202-232108-484b281) put the extreme at t_c:
    # the extreme up to 10 M before t_c, and the first times |delta_f| exceeds 3e-4 and 1e-3
    pre10 = t <= ((o["t_c"] - 10.0) if o["t_c"] is not None else t[-1])
    o["delta_f_absmax_to_tc_minus10"] = float(np.max(np.abs(df[pre10])))
    for lev in (3e-4, 1e-3):
        k = np.nonzero(np.abs(df) > lev)[0]
        o[f"delta_f_first_above_{lev:g}_t"] = float(t[k[0]]) if len(k) else None
    if o["t_c"] is not None and t[-1] > o["t_c"] + 50:
        post = t >= o["t_c"] + 50
        o["delta_f_post50_min"] = float(df[post].min())
        o["delta_f_post50_max"] = float(df[post].max())
        o["delta_f_end"] = float(df[-1])
    o["_h"] = dict(t=t, e=e, df=df, amin=h["alpha_min"])
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--ref", required=True)
    ap.add_argument("members", nargs="+")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    ms = [member(*s.split(":")) for s in a.members]
    ref = [m for m in ms if m["label"] == a.ref][0]
    rb = np.array([np.nan if x is None else x for x in ref["E_probe_block"]])
    for m in ms:
        b = np.array([np.nan if x is None else x for x in m["E_probe_block"]])
        n = min(len(b), len(rb))
        m["ratio_to_ref_block"] = [None if not np.isfinite(x) else float(x)
                                   for x in b[:n] / rb[:n]]
        if m["scatter_median_before_200"] and ref["scatter_median_before_200"]:
            m["scatter_ratio_to_ref"] = m["scatter_median_before_200"] / \
                ref["scatter_median_before_200"]
    out = {"ref": a.ref, "members": [{k: v for k, v in m.items() if k != "_h"} for m in ms]}
    json.dump(out, open(os.path.join(a.out, "cd_read.json"), "w"), indent=1)
    for m in out["members"]:
        print(json.dumps({k: v for k, v in m.items() if k not in ("E_probe_block", "scatter_block")}))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nrpic import figstyle as fs
    fs.use_style()
    cols = dict(zip([m["label"] for m in ms], fs.series_colors(max(3, len(ms)))))
    fig, axs = plt.subplots(2, 2, figsize=(9.0, 6.6))
    ax = axs.ravel()
    for m in ms:
        c, hh = cols[m["label"]], m["_h"]
        w = hh["t"] <= (m["t_c"] + 30 if m["t_c"] is not None else hh["t"][-1])
        ax[0].plot(hh["t"][w], hh["e"][w], color=c, lw=0.4, alpha=0.35)
        ax[0].plot(m["block_t"], m["E_probe_block"], "o-", ms=3, color=c, lw=1.2,
                   label=m["label"])
        if m["t_c"] is not None:
            ax[0].axvline(m["t_c"], color=c, ls=":", lw=1.0)
        r = m["ratio_to_ref_block"]
        ax[1].plot(m["block_t"][:len(r)], r, "o-", ms=3, color=c, lw=1.2, label=m["label"])
        # batch 71: up to t_c + 5 M only (after the collapse the ratio of the few particles left
        # swings by up to 1 and hides the values before it; those are in the json)
        wc = hh["t"] <= (m["t_c"] + 5.0 if m["t_c"] is not None else hh["t"][-1])
        ax[2].plot(hh["t"][wc], hh["df"][wc], color=c, lw=0.8, label=m["label"])
        ax[3].plot(hh["t"], hh["amin"], color=c, lw=1.0, label=m["label"])
    ax[0].set_yscale("log")
    ax[0].set_xlim(0, TMAX)
    ax[0].set_xlabel("t / M")
    ax[0].set_ylabel("E at the centre (probe)")
    ax[0].set_title("(a) E at the centre; 20 M means; dotted t_c")
    ax[0].legend(loc="upper left", fontsize=7)
    for y in (0.99, 1.01):
        ax[1].axhline(y, **fs.GUIDE)
    ax[1].set_xlabel("t / M (20 M block centres, up to t_c)")
    ax[1].set_ylabel("block mean / " + a.ref)
    ax[1].set_title("(b) block means / " + a.ref)
    ax[1].legend(loc="upper left", fontsize=7)
    for y in (1.4e-4, 6.5e-4, -1.4e-4, -6.5e-4):
        ax[2].axhline(y, **fs.GUIDE)
    ax[2].set_xlabel("t / M")
    ax[2].set_ylabel("int E_filtered / int E - 1")
    ax[2].set_ylim(-2.5e-3, 1.0e-3)
    ax[2].set_title("(c) filter: int after/before - 1, to t_c + 5 M")
    ax[2].legend(loc="lower right", fontsize=7)
    ax[3].axhline(0.3, **fs.GUIDE)
    ax[3].set_xlabel("t / M")
    ax[3].set_ylabel("alpha_min")
    ax[3].set_title("(d) lapse minimum")
    ax[3].legend(loc="lower left", fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_cd.png"), dpi=150)
    print("wrote", os.path.join(a.out, "fig_cd.png"))


if __name__ == "__main__":
    main()
