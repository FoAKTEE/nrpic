#!/usr/bin/env python3
"""repro/seeds, JOURNAL entry 1: numbers of the prediction, from the ten seeds of repro/gaps ONLY
(their reading, run E-20261202-102406-c8cbd5b, committed as ../../gaps/fig/seeds.json), before any
of the fifty new seeds runs.

For each early ultra-slow-roll row of repro/gaps RESULTS.md row B4c (dphi at dumps 7, 8, 9; dK at
dumps 6, 7) and for the joint statistic J (mean over the five rows of ln(w / m10), m10 the ten-seed
median of the row), it gives:
  (a) the exchangeable (rank) prediction under H0 "P1's run is one more draw of our ensemble":
      the count r of the 50 new seeds below P1's value, given 0 of the 10 old ones below it, is
      beta-binomial(50, 1, 11): P(r = k), mean, P(r <= 1);
  (b) a parametric prediction: a gamma law fitted by moments to w^2 of the ten seeds (w^2 is a
      weighted sum of squared Gaussian amplitudes, the variance of a field with few dominant modes);
      its probability below P1's value, the expected count among 50, the expected minimum of 60;
  (c) the Pearson correlation of ln w between rows over the ten seeds.
Writes predict.json and prints it. Standard library + numpy + scipy.
Usage: predict.py --out DIR
"""
import argparse
import json
import math
import os

import numpy as np
from scipy import special, stats

HERE = os.path.dirname(os.path.abspath(__file__))
SEEDS10 = os.path.join(HERE, "..", "..", "gaps", "fig", "seeds.json")
FAC = (2.0 * np.pi) ** 0.75
ROWS = (("dphi68", 7), ("dphi68", 8), ("dphi68", 9), ("dK68", 6), ("dK68", 7))


def betabinom_pmf(k, n, a, b):
    return math.exp(math.lgamma(n + 1) - math.lgamma(k + 1) - math.lgamma(n - k + 1)
                    + special.betaln(k + a, n - k + b) - special.betaln(a, b))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    s = json.load(open(SEEDS10))
    cases = sorted(c for c, v in s["cases"].items() if len(v["rows"]) == 10)
    assert len(cases) == 10, cases
    res = {"source": "repro/gaps/fig/seeds.json (run E-20261202-102406-c8cbd5b)", "cases": cases,
           "factor": FAC, "rows": {}}
    logs = {}
    p1log = {}
    for key, i in ROWS:
        name = f"{key}_d{i}"
        st = s["stats"][name]
        w = np.array([s["cases"][c]["rows"][i][key] for c in cases])
        target = st["p1_over_fac"]
        m10 = float(np.median(w))
        logs[name] = np.log(w / m10)
        p1log[name] = math.log(target / m10)
        # (b) gamma fit to w^2 by moments
        v = w ** 2
        mu, var = v.mean(), v.var(ddof=1)
        kshape, theta = mu * mu / var, var / mu
        q = float(stats.gamma.cdf(target ** 2, kshape, scale=theta))
        # expected minimum of 60 draws of w under the fitted law
        u = np.linspace(0.5 / 2000, 1 - 0.5 / 2000, 2000)
        wq = np.sqrt(stats.gamma.ppf(u, kshape, scale=theta))
        emin60 = float(np.sum(wq * 60 * (1 - u) ** 59) / 2000)
        res["rows"][name] = dict(N=st["N"], p1_N=st["p1_N"], p1_over_fac=target, mean10=st["mean"],
                                 sd10=st["std"], min10=st["min"], median10=m10,
                                 gamma_shape_w2=kshape, gamma_tail_q=q, gamma_expected_r50=50 * q,
                                 gamma_expected_min60=emin60,
                                 gamma_p_r50_zero=(1 - q) ** 50)
    # joint statistic
    J = np.mean([logs[k] for k in logs], axis=0)
    J0 = float(np.mean([p1log[k] for k in p1log]))
    names = list(logs)
    corr = np.corrcoef(np.array([logs[k] for k in names]))
    res["joint"] = dict(J10=J.tolist(), J0_p1=J0, J10_min=float(J.min()), J10_mean=float(J.mean()),
                        J10_sd=float(J.std(ddof=1)), z=(J0 - float(J.mean())) / float(J.std(ddof=1)))
    res["corr_lnw_rows"] = {"names": names, "matrix": corr.round(4).tolist(),
                            "min_offdiag": float(corr[~np.eye(len(names), dtype=bool)].min())}
    # (a) exchangeable prediction: same for every row and for J (0 of 10 below in each)
    pmf = [betabinom_pmf(k, 50, 1, 11) for k in range(51)]
    res["rank_H0"] = dict(law="beta-binomial(50, 1, 11)", p_r0=pmf[0], p_r1=pmf[1],
                          p_r_le1=pmf[0] + pmf[1], p_r_ge2=1 - pmf[0] - pmf[1],
                          mean=50 / 12, pmf_0_10=pmf[:11],
                          p_value_two_sided={str(r): min(1.0, 2 * min(r + 1, 51 - r) / 51)
                                             for r in range(0, 6)})
    with open(os.path.join(a.out, "predict.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
