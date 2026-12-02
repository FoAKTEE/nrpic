#!/usr/bin/env python3
"""kick2/family_check: figure and table of Delta a_zeta per member from fc_dn.json (own reading), against core's
reading (kf_dn_table.json of run core-20261202-154003-54cead8) and core's leading-order model (+2.95e-4 pi,
-1.01e-4 flow, +2.34e-6 time above k; core journal entry 3b, run core-20261202-145333-086be0e).

    fc_fig.py OUT --dn <fc_dn.json> [--core <kf_dn_table.json>]

Panels: (a) standard slice, per seed and member, own reading (filled) and core's (open); (b) homogeneous initial
slice (test h) against the model and against the standard slice; (c) level 2 against level 0 on the mesh (if read).
Writes OUT/fig_members.{png,pdf} and OUT/members_summary.json.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "python")))
from nrpic import figstyle as fs  # noqa: E402

MODEL = {"pi": 2.95e-4, "flow": -1.01e-4, "time": 2.34e-6}     # above k (core journal entry 3b)
MEMBERS = ["k", "pi", "flow", "time"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--dn", required=True)
    ap.add_argument("--core", default="/data/haiyangw/nrpic/scratch/core/core-20261202-154003-54cead8/kf_dn_table.json")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    D = json.load(open(a.dn))
    C = json.load(open(a.core))["members"]
    G = D["groups"]
    summ = dict(standard={}, homogeneous={}, level2={})
    # standard slice: groups s0..s3
    for m in MEMBERS:
        vals = {}
        for g, rec in G.items():
            if not g.startswith("s"):
                continue
            key = f"{g}/{m}"
            if key in rec["members"]:
                vals[int(g[1:])] = rec["members"][key]["da"]
        core = dict(zip(C[m]["seeds"], C[m]["d_z_da"]["values"])) if m in C else {}
        v = np.array(list(vals.values()))
        summ["standard"][m] = dict(seeds=sorted(vals), own={str(k): vals[k] for k in sorted(vals)},
                                   core={str(k): core[k] for k in sorted(core)},
                                   mean=float(v.mean()) if v.size else None,
                                   se=float(v.std(ddof=1) / np.sqrt(v.size)) if v.size > 1 else None,
                                   max_rel_dev_from_core=float(max(abs(vals[k] / core[k] - 1) for k in vals if k in core))
                                   if any(k in core for k in vals) else None)
    for g in ("s0", "s1", "s2", "s3"):
        if g in G:
            summ["standard"].setdefault("var_O_ref", {})[g] = G[g]["var_O_ref"]
            summ["standard"].setdefault("a_ref", {})[g] = G[g]["a_ref"]
            summ["standard"].setdefault("skew_ref", {})[g] = G[g]["skew_ref"]
    if "h" in G:
        H = G["h"]["members"]
        k = H["h/k"]["da"]
        summ["homogeneous"] = dict(var_O_ref=G["h"]["var_O_ref"], a_ref=G["h"]["a_ref"],
                                   da={m: H[f"h/{m}"]["da"] for m in MEMBERS if f"h/{m}" in H},
                                   above_k={m: H[f"h/{m}"]["da"] - k for m in ("pi", "flow", "time") if f"h/{m}" in H},
                                   model_over_measured={m: MODEL[m] / (H[f"h/{m}"]["da"] - k) for m in MODEL
                                                        if f"h/{m}" in H})
    if "L" in G:
        summ["level2"] = dict(var_O_ref=G["L"]["var_O_ref"], a_ref=G["L"]["a_ref"], skew_ref=G["L"]["skew_ref"],
                              da=G["L"]["members"]["L/L2"]["da"], odd_rel=G["L"]["members"]["L/L2"]["odd_rel"],
                              da_rel=G["L"]["members"]["L/L2"]["da"] / G["L"]["a_ref"])
    with open(os.path.join(a.out, "members_summary.json"), "w") as fp:
        json.dump(summ, fp, indent=1)
    print(json.dumps(summ, indent=1))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH * 1.25, 3.2))
    for j, m in enumerate(MEMBERS):
        S = summ["standard"][m]
        xs = np.array([int(s) for s in S["own"]])
        ax[0].semilogy(j + 0.08 * (xs - 1.5), np.abs(list(S["own"].values())), "o", color=fs.SERIES[j], ms=5,
                       label=f"{m} (own)")
        xc = np.array([int(s) for s in S["core"]])
        ax[0].semilogy(j + 0.08 * (xc - 1.5), np.abs(list(S["core"].values())), "o", mfc="none", color="k", ms=8)
    ax[0].set_xticks(range(4))
    ax[0].set_xticklabels(MEMBERS)
    ax[0].set_ylabel(r"$|\Delta a_\zeta|$ (member $-$ absent)")
    ax[0].set_title("(a) standard slice, per seed\n(open: core's reading; flow < 0)", fontsize=9)
    if summ["homogeneous"]:
        Hh = summ["homogeneous"]
        Ss = {m: summ["standard"][m]["own"].get("0") for m in MEMBERS}
        for j, m in enumerate(("pi", "flow", "time")):
            meas_h = Hh["above_k"][m]
            meas_s = Ss[m] - Ss["k"]
            ax[1].semilogy([j - 0.15], [abs(meas_s)], "s", color=fs.SERIES[0], ms=6,
                           label="standard slice, seed 0" if j == 0 else None)
            ax[1].semilogy([j], [abs(meas_h)], "o", color=fs.SERIES[1], ms=6,
                           label="homogeneous slice, seed 0" if j == 0 else None)
            ax[1].semilogy([j + 0.15], [abs(MODEL[m])], "_", color="k", ms=14, mew=2,
                           label="core's model" if j == 0 else None)
        ax[1].set_xticks(range(3))
        ax[1].set_xticklabels(["pi", "flow", "time"])
        ax[1].set_ylabel(r"$|\Delta a_\zeta|$ above k")
        ax[1].set_title("(b) the predictor's factor: test (h)", fontsize=9)
        ax[1].legend(fontsize=7)
    if summ["level2"]:
        L = summ["level2"]
        bars = [("time-k", abs(summ["standard"]["time"]["mean"] - summ["standard"]["k"]["mean"])),
                ("pi-k", abs(summ["standard"]["pi"]["mean"] - summ["standard"]["k"]["mean"])),
                ("flow-k", abs(summ["standard"]["flow"]["mean"] - summ["standard"]["k"]["mean"])),
                ("L2-L0", abs(L["da"]))]
        ax[2].bar(range(4), [b[1] for b in bars], color=[fs.SERIES[3], fs.SERIES[1], fs.SERIES[2], fs.SERIES[0]])
        ax[2].set_yscale("log")
        ax[2].set_xticks(range(4))
        ax[2].set_xticklabels([b[0] for b in bars])
        ax[2].set_ylabel(r"$|\Delta a_\zeta|$")
        ax[2].set_title("(c) P1's level 2 against the family", fontsize=9)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_members"))


if __name__ == "__main__":
    main()
