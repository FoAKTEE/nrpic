#!/usr/bin/env python3
"""b61 P61-0: start test of bin_m24r12 and bin_m16r12 (one cycle, core-v0.5 threaded processor build).

Reads the member finder rows at t = 0 of the start-test run (finder grid 17/16 of the decks) and the
t = 0 masses of the earlier pair-alone members at puncture_setup's grid (16, 8) from the batch-60
reading (b60_pair_start.json: R8 = m/8, R12x = m/12, B = m/16, all 1.8-m region), and plots the
masses per member with the P61-0 band. Writes b61_start_test.json and fig_b61_start_test.{png,pdf}.

Usage: python3 b61_start_test.py --run <start-test run dir> --ref <b60_pair_start.json> --out DIR
"""
import argparse
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import figstyle as fs  # noqa: E402

BAND = (0.1274, 0.1277)  # P61-0, JOURNAL batch 61


def finder_t0(path):
    for line in open(path):
        if line.startswith("#") or not line.strip():
            continue
        c = line.split()
        if float(c[1]) == 0.0:
            return float(c[2])
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--ref", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    ref = json.load(open(a.ref))["horizon_mass"]
    res = {"new_17_16": {}, "ref_16_8": {}, "diff_vs_B": {}, "logs": {}}
    for d in ("bin_m24r12", "bin_m16r12"):
        res["new_17_16"][d] = [finder_t0(os.path.join(a.run, d, f"hills.horizon_summary_{n}.txt")) for n in (0, 1)]
        log = open(os.path.join(a.run, d, "athena.log")).read()
        res["logs"][d] = {"exit0": "athena exit 0" in log,
                          "meshblocks": [ln.split("=")[-1].strip() for ln in log.splitlines()
                                         if "Current number of MeshBlocks" in ln]}
    for k, lab in (("R12x", "bin_m12 (m/12, 1.8 m)"), ("B", "bin_m16 (m/16, 1.8 m)")):
        res["ref_16_8"][lab] = [ref[k]["0"]["0.0"], ref[k]["1"]["0.0"]]
    b = res["ref_16_8"]["bin_m16 (m/16, 1.8 m)"]
    for d, m in res["new_17_16"].items():
        res["diff_vs_B"][d] = [m[i] - b[i] for i in (0, 1)]
    res["P61_0_met"] = all(res["logs"][d]["exit0"] for d in res["logs"]) and all(
        BAND[0] <= x <= BAND[1] for m in res["new_17_16"].values() for x in m)
    json.dump(res, open(os.path.join(a.out, "b61_start_test.json"), "w"), indent=1)

    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 3.0), sharey=False)
    rows = list(res["ref_16_8"].items()) + [(f"{d} (17/16)", m) for d, m in res["new_17_16"].items()]
    for i, n in enumerate((0, 1)):
        for j, (lab, m) in enumerate(rows):
            ax[i].plot(j, m[n], "o", color=f"C{j}", label=lab)
        ax[i].axhspan(BAND[0], BAND[1], color="0.9", zorder=0)
        ax[i].axhline(b[n], color="0.4", lw=0.8, ls="--")
        ax[i].set_xticks(range(len(rows)))
        ax[i].set_xticklabels(["m/12", "m/16", "m/24 r1.2", "m/16 r1.2"], fontsize=8)
        ax[i].set_title(f"member {n}: area mass at t = 0", fontsize=9)
        ax[i].set_ylabel("horizon area mass")
        ax[i].ticklabel_format(axis="y", useOffset=False, style="plain")
    ax[0].legend(fontsize=6, loc="lower left")
    fig.suptitle("P61-0: start test (one cycle, core-v0.5 processors); grey band: prediction", fontsize=9)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(a.out, f"fig_b61_start_test.{ext}"), dpi=150)
    print(json.dumps({k: res[k] for k in ("new_17_16", "diff_vs_B", "logs", "P61_0_met")}, indent=1))


if __name__ == "__main__":
    main()
