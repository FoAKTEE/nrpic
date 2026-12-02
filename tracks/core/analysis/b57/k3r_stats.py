#!/usr/bin/env python3
"""Statistics of the three per-shell differences of the rounding test K3R (decision 0067
item 2), read from k3r.json of k3r_judge.py; NOT part of the rule of the decision (which is
applied in k3r_judge.py as written), numbers for the next ruling.

  k3r_stats.py OUT --judge JUDGE_RUN_DIR

On the shells over 1e-6 (card minus processor) per field: medians and rms of dC = |e_C-e_P|,
dR = |e_R-e_P|, dCR = |e_C-e_R|; the two-sample Kolmogorov-Smirnov test of log dC against
log dR; the fraction of shells with dR < dC/3, and the fraction expected if dC and dR were
two independent zero-mean Gaussian differences with the measured ratio r of their rms,
(2/pi) arctan(1/(3 r)). Writes OUT/k3r_stats.json and OUT/fig_k3r_stats.png.
"""
import argparse
import json
import os
import sys

import numpy as np
from scipy import stats

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..",
                                "..", "python"))
import matplotlib                                    # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt                      # noqa: E402
from nrpic import figstyle as fs                     # noqa: E402


def main():
    p = argparse.ArgumentParser()
    p.add_argument("out")
    p.add_argument("--judge", required=True)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    r = json.load(open(os.path.join(a.judge, "k3r.json")))
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.6), constrained_layout=True)
    res = []
    for fi, f in enumerate(r["per_field"]):
        ps = f["per_shell"]
        eC, eP, eR = (np.array(ps[k]) for k in ("eC", "eP", "eR"))
        dC, dR, dCR = np.abs(eC - eP), np.abs(eR - eP), np.abs(eC - eR)
        over = dC > 1e-6
        rr = float(np.sqrt(np.mean(dR[over] ** 2) / np.mean(dC[over] ** 2)))
        ks = stats.ks_2samp(np.log(dC[over]), np.log(dR[over]))
        ks2 = stats.ks_2samp(np.log(dC[over]), np.log(dCR[over]))
        frac = float(np.mean(dR[over] < dC[over] / 3.0))
        res.append(dict(field=fi + 1, n_over=int(over.sum()),
                        median=dict(dC=float(np.median(dC[over])), dR=float(np.median(dR[over])),
                                    dCR=float(np.median(dCR[over]))),
                        rms=dict(dC=float(np.sqrt(np.mean(dC[over] ** 2))),
                                 dR=float(np.sqrt(np.mean(dR[over] ** 2))),
                                 dCR=float(np.sqrt(np.mean(dCR[over] ** 2)))),
                        r_rms=rr, ks_dC_dR=dict(stat=float(ks.statistic), p=float(ks.pvalue)),
                        ks_dC_dCR=dict(stat=float(ks2.statistic), p=float(ks2.pvalue)),
                        frac_below_third=frac,
                        frac_expected_gauss=float(2.0 / np.pi * np.arctan(1.0 / (3.0 * rr)))))
        for d, lab, c in ((dC, "card $-$ K3P2", 0), (dR, "K3R $-$ K3P2", 1), (dCR, "card $-$ K3R", 2)):
            x = np.sort(np.log10(d[over]))
            ax[fi].step(x, np.arange(1, len(x) + 1) / len(x), where="post", color=fs.SERIES[c],
                        label=lab)
        ax[fi].set_xlabel(rf"$\log_{{10}}|\Delta e_{{Q_{fi + 1}}}|$, shells with card $-$ processor $>10^{{-6}}$")
        ax[fi].set_ylabel("cumulative fraction of shells")
        ax[fi].legend(frameon=False, fontsize=7, loc="upper left")
    fs.save(fig, os.path.join(a.out, "fig_k3r_stats"))
    with open(os.path.join(a.out, "k3r_stats.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
