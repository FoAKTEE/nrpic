#!/usr/bin/env python3
"""Judge the step-2 processor runs against the predictions written before them
(g3/step01/JOURNAL.md 04:40 for J1-J4; g3/step2/JOURNAL.md 2026-12-01 09:20 for D64-a..c,
D2-a..c, NS2-a..b): the initial data of the 0.028 member at 8 ppc (A2), of the 64^3/8 ppc 0.028
member (M64b), of seed 2 at 0.014 and 0.028 (S2a, S2b), and the Newtonian seed-2 pair.

Reads meta.json of each data run and the snapshot files and run.log of the Newtonian runs
(read-only); writes judge_data.json and judge_data.png into OUTDIR.

    python3 judge_data.py OUTDIR
"""
import glob
import json
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import figstyle as fs     # noqa: E402
import matplotlib                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt      # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
SEED1_SIGMA = 0.024686041063967625          # seed 1, 0.028 target, 146 modes (meta of the 1 ppc data)
DATA = {
    "J (A2 data, 0.028, 128^3, 8 ppc)": ("B-20261201-124121-61d2b30", "gr_L8_n128",
                                         dict(n=128, ppc=2, seed=1, sig=0.028, N=16777216,
                                              wall=(4*3600, 8*3600), mom=(5.598e-6, 0.05))),
    "D64 (M64b data, 0.028, 64^3, 8 ppc)": ("B-20261201-172212-a2dadef", "gr_L8_n64",
                                            dict(n=64, ppc=2, seed=1, sig=0.028, N=2097152,
                                                 wall=(3600, 4*3600), mom=None)),
    "D2a (seed 2, 0.014, 128^3, 1 ppc)": ("B-20261201-172248-c8a7ae6", "gr_L8_n128",
                                          dict(n=128, ppc=1, seed=2, sig=0.014, N=2097152,
                                               wall=(1800, 3*3600), mom=None)),
    "D2b (seed 2, 0.028, 128^3, 1 ppc)": ("B-20261201-172303-098ca8d", "gr_L8_n128",
                                          dict(n=128, ppc=1, seed=2, sig=0.028, N=2097152,
                                               wall=(1800, 3*3600), mom=None)),
}
NEWTON = {"NS2a": ("B-20261201-172732-6b235fe", "newton_s014_seed2", "B-20261124-172958-fc4a2cf", "newton_s014"),
          "NS2b": ("B-20261201-172744-bcc6297", "newton_s028_seed2", "B-20261124-172958-73b0662", "newton_s028")}


def manifest(rid):
    return json.load(open(os.path.join(TRK, "runs", rid, "manifest.json")))


def wall_of(rid):
    m = manifest(rid)
    from datetime import datetime
    f = "%Y-%m-%dT%H:%M:%SZ"
    t0 = m.get("started") or m.get("submitted")
    t1 = m.get("finished")
    return (datetime.strptime(t1, f) - datetime.strptime(t0, f)).total_seconds()


def snap_times(d):
    out = []
    for fn in sorted(glob.glob(os.path.join(d, "*.part.*.bin"))):
        with open(fn, "rb") as fh:
            head = fh.read(16)
        if head[:8] == b"NRPSNAP1":
            out.append(float(np.frombuffer(head[8:16], np.float64)[0]))
    return np.array(out)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res = {"data": {}, "newton": {}}
    realised = {}
    for name, (rid, sub, exp) in DATA.items():
        m = json.load(open(os.path.join(S, rid, sub, "meta.json")))
        g = m["gr"]
        rows = {}
        rows["modes_146"] = m["mesh_modes_kept"] == 146
        rows["N_particles"] = (m["N_particles"], m["N_particles"] == exp["N"])
        rows["ham_below_1e-10"] = (g["max_hamiltonian_residual"], g["max_hamiltonian_residual"] < 1e-10)
        rows["outer_below_1e-7"] = (g["outer_last_change_of_psi"], g["outer_last_change_of_psi"] < 1e-7)
        rows["mass_min_max"] = (m["mass_min_over_mean"], m["mass_max_over_mean"])
        rows["mom_residual"] = g["max_momentum_residual"]
        if exp["mom"] is not None:
            rows["mom_within"] = abs(g["max_momentum_residual"]/exp["mom"][0] - 1) <= exp["mom"][1]
            rows["mass_within_7e-3"] = max(abs(1 - m["mass_min_over_mean"]),
                                          abs(m["mass_max_over_mean"] - 1)) <= 7e-3
        rows["sigma1_realized"] = m["sigma1_realized"]
        rows["sigma1_realized_over_target"] = m["sigma1_realized"]/m["sigma1_target"]
        if exp["seed"] == 1:
            rows["sigma1_rel_diff_seed1"] = abs(m["sigma1_realized"]/SEED1_SIGMA - 1)
            rows["sigma1_same_1e-12"] = rows["sigma1_rel_diff_seed1"] < 1e-12
        else:
            rows["sigma1_within_0.75_1.25"] = 0.75 <= rows["sigma1_realized_over_target"] <= 1.25
            realised[exp["sig"]] = m["sigma1_realized"]
        rows["wall_s_meta"] = m["wall_s"]
        rows["wall_in_window"] = exp["wall"][0] <= m["wall_s"] <= exp["wall"][1]
        rows["wall_window_s"] = exp["wall"]
        rows["meta"] = {k: m[k] for k in ("n", "ppc", "seed", "sigma1_target")}
        res["data"][name] = {"run": rid, **{k: v for k, v in rows.items()}}
    res["seed2_ratio_028_over_014"] = realised[0.028]/realised[0.014]
    res["seed2_ratio_is_2_within_1e-12"] = abs(res["seed2_ratio_028_over_014"]/2 - 1) < 1e-12
    for name, (rid, sub, rid1, sub1) in NEWTON.items():
        log = open(os.path.join(S, rid, "run.log")).read()
        ex = re.findall(r"# exit=(\d+)", log)
        t2 = snap_times(os.path.join(S, rid, sub))
        t1 = snap_times(os.path.join(S, rid1, sub1))
        tmax = 21.2 if "014" in sub else 14.5
        res["newton"][name] = {"run": rid, "exit": int(ex[-1]) if ex else None, "wall_s": wall_of(rid),
                               "wall_in_9_16h": 9*3600 <= wall_of(rid) <= 16*3600,
                               "n_snap": len(t2), "n_snap_seed1": len(t1),
                               "n_snap_le_tmax": int((t2 <= tmax).sum()),
                               "n_snap_le_tmax_seed1": int((t1 <= tmax).sum()), "tmax_read": tmax,
                               "t_last": float(t2.max()), "t_last_seed1": float(t1.max()),
                               "same_times_as_seed1": bool(len(t1) == len(t2) and np.allclose(t1, t2))}
    json.dump(res, open(os.path.join(out, "judge_data.json"), "w"), indent=1, default=str)
    print(json.dumps(res, indent=1, default=str))

    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    names = list(res["data"])
    short = ["J", "D64", "D2a", "D2b"]
    x = np.arange(len(names))
    ham = [res["data"][n]["ham_below_1e-10"][0] for n in names]
    outer = [res["data"][n]["outer_below_1e-7"][0] for n in names]
    ax[0].semilogy(x, ham, "o", label="max Hamiltonian residual (bound 1e-10)")
    ax[0].semilogy(x, outer, "s", label="outer change of psi (bound 1e-7)")
    ax[0].axhline(1e-10, c="C0", lw=0.6, ls="--")
    ax[0].axhline(1e-7, c="C1", lw=0.6, ls="--")
    ax[0].set_xticks(x)
    ax[0].set_xticklabels(short)
    ax[0].set_ylabel("initial-data residual")
    ax[0].legend(fontsize=7)
    ax[0].set_title("step-2 initial data")
    wall = [res["data"][n]["wall_s_meta"]/3600 for n in names]
    lo = [res["data"][n]["wall_window_s"][0]/3600 for n in names]
    hi = [res["data"][n]["wall_window_s"][1]/3600 for n in names]
    for nm in res["newton"]:
        wall.append(res["newton"][nm]["wall_s"]/3600)
        lo.append(9)
        hi.append(16)
        short.append(nm)
    x2 = np.arange(len(wall))
    ax[1].vlines(x2, lo, hi, color="0.6", lw=6, label="predicted window")
    ax[1].plot(x2, wall, "ko", label="measured")
    ax[1].set_xticks(x2)
    ax[1].set_xticklabels(short)
    ax[1].set_ylabel("wall time on one core (h)")
    ax[1].legend(fontsize=7)
    ax[1].set_title("wall time against the predictions")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "judge_data.png"), dpi=130)


if __name__ == "__main__":
    main()
