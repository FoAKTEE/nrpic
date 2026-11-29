#!/usr/bin/env python3
"""L0 and L0b of the G3 scope (population/JOURNAL 2026-11-28 10:40; ../JOURNAL.md 00:58):
the 64^3, 8 ppc, sigma1 = 0.014 box with the volume lapse and the Gamma driver
(B-20261128-185816-4861ad2), against q0070 (B-20261127-232258-37c6773, same data, zero
shift, conformal-time lapse). Every dump is chosen by the time in its header.

    python3 read_l0.py OUTDIR
"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(TRK, "gw_diag"))
from nrpic import figstyle as fs       # noqa: E402
import matplotlib                      # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt        # noqa: E402
from gwdiag import binio, readers      # noqa: E402

S = "/data/haiyangw/nrpic/scratch/B-emd-gw"
RUNS = {"L0 volume lapse, driver": f"{S}/B-20261128-185816-4861ad2",
        "q0070 conformal lapse, zero shift": f"{S}/B-20261127-232258-37c6773"}


def hst(fn):
    return np.loadtxt(fn, comments="#")


def dumps(run):
    out = []
    for fn in sorted(glob.glob(os.path.join(run, "bin", "pop.z4cd.*.bin"))):
        d = binio.read_bin(fn, strip_prefix=True)
        t = float(d["time"])
        chi, gt, At, trK, alpha, beta = readers.z4c_tensors(d)
        w = chi**-1.5
        out.append({"file": os.path.basename(fn), "t": t, "a": (1 + t/2)**2,
                    "alpha_mean": float(alpha.mean()),
                    "alpha_volw": float((alpha*w).sum()/w.sum()),
                    "alpha_min": float(alpha.min()), "alpha_max": float(alpha.max()),
                    "beta_rms": float(np.sqrt((beta**2).sum(0).mean()))})
    return out


def main():
    od = sys.argv[1] if len(sys.argv) > 1 else os.environ.get("NRPIC_RUN_DIR", ".")
    os.makedirs(od, exist_ok=True)
    res = {}
    for name, run in RUNS.items():
        log = open(os.path.join(run, "run.log")).read() if os.path.exists(os.path.join(run, "run.log")) else ""
        nr = hst(os.path.join(run, "pop.nrpic.hst"))
        cs = hst(os.path.join(run, "pop.cstat.hst"))
        dd = dumps(run)
        r = {"guard_file": os.path.exists(os.path.join(run, "pop.guard.txt")),
             "exit0_in_log": "# exit=0" in log, "t_end_nrpic": float(nr[-1, 0]),
             "dumps": dd,
             "nrpic_t": nr[:, 0].tolist(), "alpha_min_hst": nr[:, 15].tolist(),
             "cstat_t": cs[:, 0].tolist(), "Hr_mean": cs[:, 11].tolist(), "Mr_mean": cs[:, 15].tolist()}
        for tq in (8.0, 21.0):
            x = min(dd, key=lambda z: abs(z["t"] - tq))
            r[f"at_t{tq:g}"] = x
        res[name] = r
    L0 = res["L0 volume lapse, driver"]
    Q = res["q0070 conformal lapse, zero shift"]
    x8 = L0["at_t8"]
    # the history is written every 0.5 in t; the end time is that of the last dump and the log
    t_last = max(x["t"] for x in L0["dumps"])
    log = open(os.path.join(RUNS["L0 volume lapse, driver"], "athena.log")).read()
    res["L0"] = {"t_last_dump": t_last, "time_limit_in_log": "Terminating on time limit" in log,
                 "holds": bool((not L0["guard_file"]) and t_last >= 21.9 and L0["exit0_in_log"]
                               and "Terminating on time limit" in log)}
    res["L0b_part1"] = {"t": x8["t"], "a": x8["a"], "alpha_mean_over_a": x8["alpha_mean"]/x8["a"],
                        "alpha_volw_over_a": x8["alpha_volw"]/x8["a"],
                        "holds": bool(abs(x8["alpha_mean"]/x8["a"] - 1) < 1e-3)}
    res["L0b_part2"] = {"alpha_min_over_a_L0": L0["at_t21"]["alpha_min"]/L0["at_t21"]["a"],
                        "alpha_min_over_a_q0070": Q["at_t21"]["alpha_min"]/Q["at_t21"]["a"],
                        "t_L0": L0["at_t21"]["t"], "t_q0070": Q["at_t21"]["t"]}
    res["L0b_part2"]["holds"] = bool(res["L0b_part2"]["alpha_min_over_a_L0"]
                                     < res["L0b_part2"]["alpha_min_over_a_q0070"])
    json.dump(res, open(os.path.join(od, "read_l0.json"), "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("L0", "L0b_part1", "L0b_part2")}, indent=1))
    print("L0 guard", L0["guard_file"], "t_end", L0["t_end_nrpic"], "q0070 t_end", Q["t_end_nrpic"])

    fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(13, 4.0))
    for name, r in res.items():
        if name in ("L0", "L0b_part1", "L0b_part2"):
            continue
        a = np.array([x["a"] for x in r["dumps"]])
        ax[0].plot(a, [x["alpha_mean"]/x["a"] for x in r["dumps"]], label=name + r", $\langle\alpha\rangle/a$")
        ax[0].plot(a, [x["alpha_volw"]/x["a"] for x in r["dumps"]], ls="--",
                   label=name + r", $\chi^{-3/2}$-weighted")
        ax[1].plot(a, [x["alpha_min"]/x["a"] for x in r["dumps"]], label=name)
        tc = np.array(r["cstat_t"])
        ax[2].plot((1 + tc/2)**2, r["Mr_mean"], label=name + " Mr")
        ax[2].plot((1 + tc/2)**2, r["Hr_mean"], ls=":", label=name + " Hr")
    ax[0].axvline(25, c="grey", lw=0.5, ls=":")
    ax[0].set_xscale("log")
    ax[0].set_xlabel("a")
    ax[0].set_ylabel(r"$\langle\alpha\rangle / a$")
    ax[0].legend(fontsize=7)
    ax[0].set_title("L0b (i): mean lapse against a")
    ax[1].set_xscale("log")
    ax[1].set_yscale("log")
    ax[1].set_xlabel("a")
    ax[1].set_ylabel(r"$\alpha_{\min}/a$")
    ax[1].legend(fontsize=7)
    ax[1].set_title("L0b (ii): minimum lapse")
    ax[2].set_xscale("log")
    ax[2].set_yscale("log")
    ax[2].set_xlabel("a")
    ax[2].set_ylabel("mean relative constraint")
    ax[2].legend(fontsize=7)
    ax[2].set_title("constraints, 64$^3$, 8 ppc")
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(od, f"read_l0.{ext}"), dpi=130)


if __name__ == "__main__":
    main()
