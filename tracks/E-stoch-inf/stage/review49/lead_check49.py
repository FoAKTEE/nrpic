#!/usr/bin/env python3
"""Lead's own checks of the plan review's blocking numbers B1-B4 (stage/review49/JOURNAL.md LR49-1..5)."""
import json
import math
import os
import sys

import numpy as np
from scipy.integrate import quad

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def D1(t):  # sixth-order centred first derivative, symbol over i/h
    return 1.5 * np.sin(t) - 0.3 * np.sin(2 * t) + np.sin(3 * t) / 30.0


def D2(t):  # sixth-order second derivative, symbol of -Dxx times h^2
    return 49.0 / 18.0 - 3.0 * np.cos(t) + 0.3 * np.cos(2 * t) - np.cos(3 * t) / 45.0


def stolas_P(k, Lam=1700.0, PIR=8.5e-10):
    a = 9 * (Lam - 1) ** 2 * (np.sin(k) - k * np.cos(k)) ** 4 / k ** 6
    b = (3 * (Lam - 1) / (2 * k ** 3) * ((k ** 2 - 1) * np.sin(2 * k) + 2 * k * np.cos(2 * k)) + Lam) ** 2
    return PIR * (a + b)


def sig(k0, k1):
    v, _ = quad(lambda lk: stolas_P(math.exp(lk)), math.log(k0), math.log(k1), limit=2000)
    return math.sqrt(v)


def main():
    out = os.environ.get("NRPIC_RUN_DIR", ".")
    res = {}
    th = np.array([1e-2, 2e-2, 5e-2])
    res["B1_limit"] = [float((D2(t) - D1(t) ** 2) / t ** 8) for t in th]
    kh = np.array([0.05, 0.1, 0.2, 0.4])
    lk = lambda t: ((D2(t) - D1(t) ** 2) / t ** 2) ** 2  # leaked power relative to the scalar's
    res["B1_ratio_per_doubling"] = {f"{x:.2f}": float(lk(x) / lk(x / 2)) for x in kh}
    # B2 sampling: integer-|n| shells in the hemisphere of a 256^3 box up to |n| = 32
    r = np.arange(-33, 34)
    nx, ny, nz = np.meshgrid(r, r, r, indexing="ij")
    n2 = nx ** 2 + ny ** 2 + nz ** 2
    hemi = (nx > 0) | ((nx == 0) & (ny > 0)) | ((nx == 0) & (ny == 0) & (nz > 0))
    nb = np.rint(np.sqrt(n2[hemi])).astype(int)
    M = np.bincount(nb, minlength=34)[1:33]
    sd = 1.0 / np.sqrt(4 * M)
    res["B2_shells_sd_above_1pc"] = int(np.sum(sd > 0.01))
    res["B2_sd_n8"] = float(sd[7])
    res["B2_sd_n32"] = float(sd[31])
    res["B2_p_all_pass_if_exact"] = float(np.prod([math.erf(0.01 / s / math.sqrt(2)) for s in sd]))
    ks = np.exp(np.linspace(math.log(0.01), math.log(30), 20000))
    P = stolas_P(ks)
    i = np.argmax(np.where(ks > 1, P, 0))
    res["B2_peak"] = [float(P[i]), float(ks[i])]
    res["B2_sigma"] = {"0.0625-4": sig(0.0625, 4), "0.0625-2": sig(0.0625, 2), "0.0625-8": sig(0.0625, 8)}
    lo, hi = 4.0, 100.0
    for _ in range(60):
        mid = math.sqrt(lo * hi)
        if sig(0.0625, mid) < 0.095:
            lo = mid
        else:
            hi = mid
    res["B2_kmax_for_0.095"] = math.sqrt(lo * hi)
    H = 1e-5
    dphi = H / (2 * math.sqrt(2) * math.pi)
    res["B3_dphi"] = dphi
    res["B3_coast_over_dphi"] = {str(e): math.sqrt(2 * e) / 3 / dphi for e in (1e-2, 1e-6, 1e-9)}
    ec = (3 * dphi) ** 2 / 2
    res["B3_eps_equal"] = ec
    res["B3_PR_at_eps_equal"] = H ** 2 / (8 * math.pi ** 2 * ec)
    res["B4"] = [math.log(32), math.log(64)]
    json.dump(res, open(os.path.join(out, "lead_check49.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))
    import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH * 0.8, 2.6))
    t = np.linspace(0.02, 1.2, 200)
    ax[0].semilogy(t, np.abs(D2(t) - D1(t) ** 2) / t ** 2, "-", color=fs.PAL["blue"], label=r"$|D_2-D_1^2|/\theta^2$")
    ax[0].semilogy(t, 0.0125 * t ** 6, "--", color="k", lw=0.8, label=r"$0.0125\,\theta^6$")
    ax[0].set_xlabel(r"$\theta = k h$")
    ax[0].legend(fontsize=6, frameon=False)
    kk = np.exp(np.linspace(math.log(0.0625), math.log(30), 300))
    cs = [sig(0.0625, x) for x in kk]
    ax[1].semilogx(kk, cs, "-", color=fs.PAL["red"], label=r"$\sigma_\zeta(k_{\min}=0.0625,k_{\max})$")
    ax[1].axhline(0.095, **fs.GUIDE)
    ax[1].axvline(4.0, color="0.6", lw=0.6)
    ax[1].set_xlabel(r"$k_{\max}/k_0$")
    ax[1].legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_lead_check49"))
    plt.close(fig)


if __name__ == "__main__":
    main()
