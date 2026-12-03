#!/usr/bin/env python3
"""Rounding yardsticks for two card clauses that failed as written in the release session of
batch 72 (JOURNAL.md, predictions D1 and D2). Nothing here re-judges a clause.

D1 (q0163, core/tracks-acf, K1): sum_m of the deck k1_dcs_u for two cycles with the branch's
   processor build, the serial build of release core-v0.12 and its threaded build (two threads);
   the card value is read from the card run.
D2 (q0168, core/defects, K1): <Pi> of k1_flat with the step changed by 1e-12 either way on the
   branch's processor build, against the processor run of the judge; the card value likewise.

    python3 yardsticks.py OUT --acf-card DIR --def-card DIR --def-cpu DIR
"""
import argparse
import glob
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
from nrpic import figstyle as fs   # noqa: E402
import matplotlib                   # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt     # noqa: E402

N = "/data/haiyangw/nrpic"
ACF = N + "/scratch/core/exe/core_tracks-acf"
DEF = N + "/scratch/core/exe/core_defects"
EXE_D1 = {"acf_cpu": (ACF + "/athena_cpu", 1),
          "v12_cpu": (N + "/.work/build_cpu_v12/src/athena", 1),
          "v12_omp2": (N + "/scratch/core/exe/core_nrpic_v12/athena_cpu_omp", 2)}
DECK_D1 = [ACF + "/examples/deposit_cap_spread.athinput",
           "particles/particle_file=" + ACF + "/examples/blob.nrp", "time/nlim=2",
           "output1/dt=100.0", "particles/deposit_cap_spread=uniform"]
DECK_D2 = [DEF + "/examples/f8l32_s0.1.athinput", "time/tlim=1.0",
           "scalar_field/noise_mode_file=" + DEF + "/examples/modes_flat_s0.1_n64.txt",
           "scalar_field/table_file=" + DEF + "/examples/flat_table.txt",
           "scalar_field/noise_mode_scale=0.0"]
CFL_D2 = {"p": "0.01000000000001", "m": "0.00999999999999"}


def run(exe, nthr, args, d):
    os.makedirs(d, exist_ok=True)
    env = dict(os.environ, OMP_NUM_THREADS=str(nthr), OMP_PROC_BIND="false")
    with open(os.path.join(d, "athena.log"), "w") as fp:
        rc = subprocess.call([exe, "-i"] + args, stdout=fp, stderr=subprocess.STDOUT, cwd=d,
                             env=env)
    print(os.path.basename(d), "rc", rc, flush=True)
    return rc


def table(path):
    names, rows = None, []
    for ln in open(path):
        if ln.startswith("#"):
            if "[1]=" in ln:
                names = [t.split("=", 1)[1] for t in ln[1:].split() if t.startswith("[")]
            continue
        if ln.split():
            rows.append([float(x) for x in ln.split()])
    a = np.array(rows)
    return {n: a[:, i] for i, n in enumerate(names)}


def one(d, pat):
    f = sorted(glob.glob(os.path.join(d, pat)))
    return table(f[0])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--acf-card", required=True)
    ap.add_argument("--def-card", required=True)
    ap.add_argument("--def-cpu", required=True)
    a = ap.parse_args()
    res = {"D1": {}, "D2": {}}
    # D1
    sums = {"card": one(os.path.join(a.acf_card, "k1_dcs_u"), "*.nrpic.hst")["sum_m"][:3]}
    for name, (exe, nthr) in EXE_D1.items():
        d = os.path.join(a.out, "D1_" + name)
        res["D1"][name + "_rc"] = run(exe, nthr, DECK_D1, d)
        sums[name] = one(d, "*.nrpic.hst")["sum_m"]
    for k, v in sums.items():
        res["D1"][k] = [repr(float(x)) for x in v]
        res["D1"][k + "_rel_to_4"] = [float(x/4.0 - 1.0) for x in v]
    # D2
    base = one(os.path.join(a.def_cpu, "k1_flat"), "*.sf.hst")["<Pi>"]
    card = one(os.path.join(a.def_card, "k1_flat"), "*.sf.hst")
    curves = {}
    for tag, cfl in CFL_D2.items():
        d = os.path.join(a.out, "D2_" + tag)
        res["D2"][tag + "_rc"] = run(DEF + "/athena_cpu", 1, DECK_D2 + ["time/cfl_number=" + cfl], d)
        h = one(d, "*.sf.hst")
        n = min(len(h["<Pi>"]), len(base))
        curves[tag] = (h["time"][:n], np.abs(h["<Pi>"][:n] - base[:n])/np.max(np.abs(base[:n])))
    n = min(len(card["<Pi>"]), len(base))
    curves["card"] = (card["time"][:n], np.abs(card["<Pi>"][:n] - base[:n])/np.max(np.abs(base[:n])))
    for k, (t, r) in curves.items():
        res["D2"][k + "_max"] = float(np.max(r))
        res["D2"][k + "_rows"] = int(len(r))
    fs.use_style()
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.4))
    labels = list(sums)
    vals = [abs(float(sums[k][-1])/4.0 - 1.0) for k in labels]
    axs[0].bar(range(len(labels)), np.maximum(vals, 1e-17), color=fs.series_colors(len(labels)))
    axs[0].set_yscale("log")
    axs[0].set_xticks(range(len(labels)))
    axs[0].set_xticklabels(labels, fontsize=8)
    axs[0].axhline(1e-12, color="k", lw=0.8)
    axs[0].set_ylabel("|sum_m/4 - 1| (last row; 1e-17 = exact)")
    axs[0].set_title("D1: sum of 40000 particle masses", fontsize=9)
    for k, (t, r) in curves.items():
        axs[1].semilogy(t, np.maximum(r, 1e-18), "-" if k == "card" else "--",
                        label={"card": "card - processor", "p": "step x (1+1e-12)",
                               "m": "step x (1-1e-12)"}[k])
    axs[1].axhline(1e-12, color="k", lw=0.8)
    axs[1].set_xlabel("t")
    axs[1].set_ylabel("|<Pi> - <Pi>_proc| / max|<Pi>_proc|")
    axs[1].set_title("D2: k1_flat (flat table, homogeneous)", fontsize=9)
    axs[1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_yardsticks.png"), dpi=150)
    fig.savefig(os.path.join(a.out, "fig_yardsticks.pdf"))
    json.dump(res, open(os.path.join(a.out, "yardsticks.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
