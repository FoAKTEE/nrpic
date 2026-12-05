"""The ensemble-mean power per shell in the gauges and parts the reference returns, from
the output of ens_mean.py: figure and table.

    python3 gauge_fig.py <out> DIR:TAG:LABEL [DIR:TAG:LABEL ...]

Writes gauges.json and fig_gauges.png (per deck: mean Delta_tt of the code's gauge with
the standard deviation of one realisation; the other variants over the code's; the band
between the lattice forms and the leak's symbol factor).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import figstyle                # noqa: E402


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    items = [a.split(":") for a in sys.argv[2:]]
    fig, ax = plt.subplots(3, len(items), figsize=(4.4*len(items), 8.4), squeeze=False)
    res = {}
    for j, (mdir, tag, lab) in enumerate(items):
        mj = json.load(open(os.path.join(mdir, tag + ".json")))
        row = mj["cycles"][-1]
        sh = np.array(row["shells"])
        x = np.arange(sh.size)
        code = np.array(row["mean"]["code"])
        sd = np.sqrt(np.array(row["var_gauss"]["code"]) + np.array(row["var_conn"]["code"]))
        ax[0, j].errorbar(x, code, yerr=sd, fmt="o", ms=3.5, capsize=2,
                          label="code's gauge, bars: s.d. of one realisation (E.7)")
        ax[0, j].plot(x, code + np.array(row["sd_gauss"]["code"]), "_", color="0.5", ms=8,
                      label="+ Gaussian part of the s.d. alone")
        ax[0, j].set_ylabel(r"$\langle\Delta_{tt}\rangle$")
        ax[0, j].set_title(f"{lab}, $t = {row['time']:.2f}$, {mj['pairs']} pairs", fontsize=9)
        ax[0, j].legend(fontsize=6)
        tab = dict(shells=sh.tolist(), time=row["time"], code=code.tolist(), sd=sd.tolist())
        for v, mk in (("matter", "s"), ("dec", "D"), ("syn", "v"), ("poisson", "^"),
                      ("flat", "x")):
            r = np.array(row["mean"][v])/code
            tab[v + "_over_code"] = r.tolist()
            ax[1, j].plot(x, r, mk + "-", ms=3.5, lw=0.6, label=v)
        ax[1, j].axhline(1.0, color="k", lw=0.5)
        ax[1, j].set_ylabel("mean power over the code's gauge")
        ax[1, j].legend(fontsize=6, ncol=2)
        pb = np.abs(np.array(row["mean"]["poisson"]) - np.array(row["mean"]["poisson91"]))/code
        fb = np.abs(np.array(row["mean"]["flat"]) - np.array(row["mean"]["flat2"]))/code
        tab.update(poisson_band=pb.tolist(), flat_band=fb.tolist(),
                   leak_factor=row["leak_factor"],
                   rest_over_code=(np.array(row["mean"]["rest"])/code).tolist(),
                   flat_metric_over_code=(np.array(row["mean"]["flat_metric"])/code).tolist())
        floor = 1e-12
        ax[2, j].semilogy(x, np.maximum(pb, floor), "^-", ms=3.5, lw=0.6,
                          label="Poisson: |G1 - 91| / code")
        ax[2, j].semilogy(x, np.maximum(fb, floor), "x-", ms=3.5, lw=0.6,
                          label="flat: |F1 - F2| / code")
        ax[2, j].semilogy(x, np.maximum(row["leak_factor"], floor), "o-", ms=3.5, lw=0.6,
                          label="leak symbol factor $\\lambda/q_2$ (rms)")
        ax[2, j].semilogy(x, tab["rest_over_code"], "s-", ms=3.5, lw=0.6,
                          label="power of the geometric terms / code")
        ax[2, j].set_ylabel("bands and small parts")
        ax[2, j].legend(fontsize=6)
        for i in range(3):
            ax[i, j].set_xticks(x)
            ax[i, j].set_xticklabels(sh, fontsize=6)
        ax[2, j].set_xlabel("$|n|^2$")
        res[lab] = tab
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_gauges.png"), dpi=150)
    with open(os.path.join(out, "gauges.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    for lab, t in res.items():
        print(lab, "t =", round(t["time"], 3))
        for k in ("matter_over_code", "dec_over_code", "syn_over_code", "poisson_over_code",
                  "flat_over_code", "poisson_band", "flat_band"):
            print("  ", k, f"{min(t[k]):.3e} to {max(t[k]):.3e}")


if __name__ == "__main__":
    main()
