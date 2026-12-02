#!/usr/bin/env python3
"""future/round1 (Track E): F3-c read of q0148 (four USR seeds at 128^3), entry 1 prediction.

    f3c_seeds.py OUT --run RUNDIR [--members USR128a USR128b USR128c USR128d] [--nmax2 1024]

Per seed, at the dumps nearest N = ln a = 4, 5, 6 (from the lockstep record .modes), the momentum-constraint split
of future/plan/f3/momsplit.py (analyse_dump) and the median over injected super-Hubble shells (k < 0.1 aH) of
r_M = sum|d_j At_ij|^2 / sum|(2/3) d_i K|^2 (fig_momsplit.per_dump, med_rM_super). Entry 1: every seed in [0.5, 1]
and the standard error of the seed mean below 10 per cent of it; refuted by a seed outside [0.3, 1.2] or the
standard error above 10 per cent. The 64^3 reading E-20261201-144726-86d8701 (one seed) is the comparison.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
ROOT = os.path.abspath(os.path.join(TRK, "..", ".."))
sys.path.insert(0, os.path.join(TRK, "future", "plan", "f3"))
sys.path.insert(0, os.path.join(TRK, "repro", "figs", "figures"))
sys.path.insert(0, os.path.join(ROOT, "python"))
import momsplit as ms  # noqa: E402
import fig_momsplit as fm  # noqa: E402
from nrpic.scalar_field import read_modes  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--run", required=True)
    ap.add_argument("--members", nargs="+", default=["USR128a", "USR128b", "USR128c", "USR128d"])
    ap.add_argument("--nmax2", type=int, default=1024)
    ap.add_argument("--targets", nargs="+", type=float, default=[4.0, 5.0, 6.0])
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {"run": a.run, "targets": a.targets, "members": {}}
    for m in a.members:
        d = os.path.join(a.run, m)
        dumps = sorted(x for x in os.listdir(d) if x.endswith(".dump"))
        Ns = []
        for x in dumps:
            hdr, _ = read_modes(os.path.join(d, x.replace(".dump", ".modes")))
            Ns.append(float(np.log(hdr["a"])))
        Ns = np.array(Ns)
        rows = []
        for tgt in a.targets:
            i = int(np.argmin(np.abs(Ns - tgt)))
            p = os.path.join(d, dumps[i])
            rec = ms.analyse_dump(p, p.replace(".dump", ".modes"))
            pdm = fm.per_dump(rec, a.nmax2)
            rows.append(dict(target=tgt, dump=dumps[i], N=pdm["N"], med_rM_super=pdm["med_rM_super"],
                             med_rM=pdm["med_rM"], n_super=int(np.sum(pdm["kaH"] < 0.1)),
                             kaH=pdm["kaH"].tolist(), rM=pdm["rM"].tolist()))
            print(m, dumps[i], f"N={pdm['N']:.3f}", "med_rM_super", pdm["med_rM_super"], "n", rows[-1]["n_super"],
                  flush=True)
        res["members"][m] = rows
    summ = {}
    allin = True
    anyout = False
    for j, tgt in enumerate(a.targets):
        v = np.array([res["members"][m][j]["med_rM_super"] for m in a.members], dtype=float)
        mean = float(np.mean(v))
        se = float(np.std(v, ddof=1) / np.sqrt(len(v)))
        summ[str(tgt)] = dict(values=v.tolist(), mean=mean, se=se, se_frac=se / mean)
        allin &= bool(np.all((v >= 0.5) & (v <= 1.0))) and se / mean < 0.10
        anyout |= bool(np.any((v < 0.3) | (v > 1.2))) or se / mean >= 0.10
    res["summary"] = summ
    res["holds"] = allin
    res["refuted"] = anyout
    json.dump(res, open(os.path.join(a.out, "f3c_seeds.json"), "w"))
    import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 2.9))
    cols = [fs.PAL["red"], fs.PAL["blue"], fs.PAL["green"], fs.PAL["orange"]]
    for k, m in enumerate(a.members):
        for j, r in enumerate(res["members"][m]):
            x = np.array(r["kaH"])
            y = np.array(r["rM"])
            o = np.argsort(x)
            axs[0].loglog(x[o], y[o], ".", ms=1.2, color=cols[k], alpha=0.35 + 0.3 * j,
                          label=m if j == 1 else None)
    axs[0].axvline(0.1, color="0.5", lw=0.6, ls=":")
    axs[0].axhspan(0.5, 1.0, color=fs.PAL["blue"], alpha=0.12, lw=0)
    axs[0].set_xlabel(r"$k/(aH)$")
    axs[0].set_ylabel(r"$r_M$ per shell")
    axs[0].set_title(r"(a) USR $128^3$, dumps near $N=4,5,6$", fontsize=8)
    axs[0].legend(frameon=False, fontsize=6)
    for k, m in enumerate(a.members):
        axs[1].plot([r["N"] for r in res["members"][m]], [r["med_rM_super"] for r in res["members"][m]], "o-",
                    ms=3, lw=0.8, color=cols[k], label=m)
    axs[1].errorbar([float(t) for t in summ], [s["mean"] for s in summ.values()],
                    yerr=[s["se"] for s in summ.values()], fmt="s", color="k", ms=3, capsize=2, label="mean, s.e.")
    axs[1].axhspan(0.5, 1.0, color=fs.PAL["blue"], alpha=0.12, lw=0)
    axs[1].set_xlabel(r"$N=\ln a$")
    axs[1].set_ylabel(r"median $r_M$, $k<0.1aH$")
    axs[1].set_title("(b) four seeds; band: entry-1 prediction", fontsize=8)
    axs[1].legend(frameon=False, fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_f3c_seeds.png"), dpi=150)
    print(json.dumps(dict(summary=summ, holds=res["holds"], refuted=res["refuted"]), indent=1))


if __name__ == "__main__":
    main()
