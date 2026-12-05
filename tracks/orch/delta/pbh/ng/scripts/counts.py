#!/usr/bin/env python3
"""Number of plain members for a given error of f_NL (journal entry 4).

    counts.py OUT [--m0-pfine FILE.npy] [--inflate X]

For M1 (tree-level shell factors of the M1 build) at the four amplitudes, on the 128^3 band (|n| <= 32) and on
the 256^3 band (|n| <= 64), and for M0 if a measured spectrum per |n|^2 is given: the one-member Gaussian error
sigma_1 of the amplitude of the local and the equilateral template for several selections of triangle bins,
and the members M = ceil(inflate * (sigma_1/sigma)^2) for sigma = 0.1 and 0.3, with card-hours.
Selections: 'peak' = every bin with its three shells in k_p/2 <= k <= 2 k_p (the primary definition of "f_NL at
the peak"), 'peak_equil_bin' = the single equilateral bin of the peak shell, 'all', 'squeezed', 'folded', 'equil'."""
import argparse
import json
import math
import os
import sys

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):   # one thread per process: the
    os.environ[_v] = "1"                                                    # parallelism is the pool's
import numpy as np  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C  # noqa: E402
import estimators as E  # noqa: E402

CARD_H = {128: 0.022, 256: 0.47}          # M1 journal entry 5 and 7 (measured on the A100-40GB)
CARD_H_TASK = {128: 100.0 / 3600, 256: 26.0 / 60}     # the brief's round numbers


def sigmas(grid, pfine, kp):
    mod = grid.model(pfine)
    i, j, k = grid.tri.T
    ipk = int(np.argmin(np.abs(grid.neff - kp)))
    sel = {"peak": grid.select("range", lo=0.5 * kp, hi=2.0 * kp),
           "peak_equil_bin": (i == ipk) & (j == ipk) & (k == ipk),
           "all": grid.select("all"), "squeezed": grid.select("squeezed"), "folded": grid.select("folded"),
           "equil": grid.select("equil")}
    out = {}
    for s, m in sel.items():
        fl = np.sum(mod["t_local"][m] ** 2 / mod["var"][m])
        fe = np.sum(mod["t_equil"][m] ** 2 / mod["var"][m])
        fle = np.sum(mod["t_local"][m] * mod["t_equil"][m] / mod["var"][m])
        det = fl * fe - fle ** 2
        out[s] = dict(bins=int(m.sum()), triangles=float(grid.ntri[m].sum()), local=1 / math.sqrt(fl),
                      equil=1 / math.sqrt(fe),
                      local_marg=math.sqrt(fe / det) if det > 0 and m.sum() > 1 else float("nan"),
                      corr_local_equil=fle / math.sqrt(fl * fe))
    out["all"]["local_unbinned"] = 1 / math.sqrt(E.fisher_local_unbinned(grid, pfine))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--m0-pfine", default=None)
    ap.add_argument("--inflate", type=float, default=1.0)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    cases = []
    for tag in C.M1_AMPS:
        cases.append((f"m1:{tag}:128", C.grid_for("m1", 128), C.m1_linear_pfine(tag, 1024), 4.0, 128))
    e2 = E.unit_shell_edges2(4096, wide_from=9, wide_edges=(8.5, 10.5, 12.5, 16.5, 20.5, 25.5, 32.5, 40.5, 50.5, 64.0))
    g256 = E.BispecGrid(256, C.BOX, 4096, edges2=e2)
    for tag in C.M1_AMPS:
        cases.append((f"m1:{tag}:256", g256, C.m1_linear_pfine(tag, 4096), 4.0, 256))
    if a.m0_pfine:
        cases.append(("m0:128", C.grid_for("m0", 128), np.load(a.m0_pfine), 8.0, 128))
    for name, grid, pfine, kp, n in cases:
        s = sigmas(grid, pfine, kp)
        r = dict(sigma1=s, members={}, calp_shell=grid.calp(grid.power_shell(pfine)), neff=grid.neff)
        for selname in ("peak", "peak_equil_bin", "all"):
            for tgt in (0.1, 0.3):
                m = math.ceil(a.inflate * (s[selname]["local"] / tgt) ** 2)
                r["members"][f"{selname}:{tgt}"] = dict(members=m, card_hours=m * CARD_H[n],
                                                        card_hours_brief=m * CARD_H_TASK[n])
        res[name] = r
        print(f"{name:14s} sigma1 local: peak {s['peak']['local']:.4f} (marg. over equil {s['peak']['local_marg']:.4f})"
              f" peak-equil-bin {s['peak_equil_bin']['local']:.3f} all {s['all']['local']:.4f}"
              f" unbinned {s['all']['local_unbinned']:.4f} squeezed {s['squeezed']['local']:.4f}"
              f" | equil template: peak {s['peak']['equil']:.4f} all {s['all']['equil']:.4f}"
              f" | members peak 0.1/0.3: {r['members']['peak:0.1']['members']}/{r['members']['peak:0.3']['members']}"
              f" equil-bin: {r['members']['peak_equil_bin:0.1']['members']}/{r['members']['peak_equil_bin:0.3']['members']}",
              flush=True)
    json.dump(dict(inflate=a.inflate, cases=res), open(os.path.join(a.out, "counts.json"), "w"), indent=1,
              default=lambda o: o.tolist() if hasattr(o, "tolist") else float(o))


if __name__ == "__main__":
    main()
