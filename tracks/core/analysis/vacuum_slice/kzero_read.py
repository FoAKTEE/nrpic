#!/usr/bin/env python3
"""The lockstep background against the shift of K_0 (JOURNAL-vacuum-slice.md entry 8).

    kzero_read.py OUT --members DIR [--pairs n:s,n:s,...]

Reads the `.sf.hst` of pairs of evolved members that differ only in
`<problem> slice_constraints` (today's slice n, solved slice s) and writes, per pair:
  P-L1  the largest difference of the lockstep columns 18 to 21 (lockstep time, phi_b,
        Pi_b, ln a) between the two members over all records (0 expected);
  P-L2  Delta<K> = <K>_s - <K>_n at t = 0 (the logged change of K_0);
  P-L3  |Delta<K>(t_end)| / |Delta<K>(0)| and the local decay rate
        -d ln|Delta<K>| / d ln a over the run (median and range of its later half);
  P-L4  D = -ln<chi>/2 - ln a (the lead of the mesh's e-fold clock over the lockstep's)
        for both members at t_end, and Delta D = D_s - D_n.
Writes OUT/kzero.json and OUT/fig_kzero.{png,pdf}; prints one line per pair.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import figstyle as fs          # noqa: E402


def hst(d):
    f = [x for x in glob.glob(os.path.join(d, "*.sf.hst")) if not x.endswith(".con.hst")]
    return np.atleast_2d(np.loadtxt(f[0]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--members", required=True)
    ap.add_argument("--pairs", default="E4n_p:E4s_p,E4ni:E4si,R4n:R4s")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = []
    for pr in a.pairs.split(","):
        n, s = pr.split(":")
        hn, hs = hst(os.path.join(a.members, n)), hst(os.path.join(a.members, s))
        m = min(len(hn), len(hs))
        hn, hs = hn[:m], hs[:m]
        dt_max = float(np.abs(hn[:, 0] - hs[:, 0]).max())
        lock = float(np.abs(hn[:, 17:21] - hs[:, 17:21]).max())
        t, lna = hs[:, 0], hs[:, 20]
        dk = hs[:, 4] - hn[:, 4]
        dn = -0.5*np.log(hn[:, 5]) - hn[:, 20]
        ds = -0.5*np.log(hs[:, 5]) - hs[:, 20]
        # local decay rate per e-fold of the lockstep clock, from neighbouring records
        ok = (np.abs(dk[1:]) > 0) & (np.abs(dk[:-1]) > 0)
        rate = -(np.log(np.abs(dk[1:])) - np.log(np.abs(dk[:-1])))/(lna[1:] - lna[:-1])
        rate = rate[ok]
        half = rate[len(rate)//2:]
        r = dict(pair=pr, records=int(m), t_end=float(t[-1]), lna_end=float(lna[-1]),
                 time_column_max_diff=dt_max, lockstep_max_diff=lock,
                 dK0=float(dk[0]), K0=float(hn[0, 4]), dK0_over_K0=float(dk[0]/hn[0, 4]),
                 dK_end=float(dk[-1]), dK_end_over_dK0=float(dk[-1]/dk[0]),
                 rate_median_late=float(np.median(half)), rate_min_late=float(half.min()),
                 rate_max_late=float(half.max()), rate_median_all=float(np.median(rate)),
                 D_today_end=float(dn[-1]), D_solved_end=float(ds[-1]),
                 dD_end=float(ds[-1] - dn[-1]), dD_max=float(np.max(np.abs(ds - dn))),
                 D_today_max=float(np.max(np.abs(dn))), D_solved_max=float(np.max(np.abs(ds))),
                 series=dict(t=t.tolist(), lna=lna.tolist(), dK=dk.tolist(),
                             D_today=dn.tolist(), D_solved=ds.tolist()))
        res.append(r)
        print(pr, json.dumps({k: v for k, v in r.items() if k != "series"}))
    with open(os.path.join(a.out, "kzero.json"), "w") as fp:
        json.dump(dict(pairs=res, members=os.path.abspath(a.members)), fp, indent=1)

    fs.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.2))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.16, top=0.95, wspace=0.3)
    cols = fs.series_colors(max(2, len(res)))
    for r, c in zip(res, cols):
        sr = r["series"]
        lna = np.array(sr["lna"])
        ax[0].semilogy(lna, np.abs(np.array(sr["dK"])/r["dK0"]), "-", color=c,
                       label=r["pair"].replace(":", " vs "))
        ax[1].plot(lna, np.array(sr["D_solved"]) - np.array(sr["D_today"]), "-", color=c,
                   label=r["pair"].replace(":", " vs "))
    x = np.linspace(0, max(r["lna_end"] for r in res), 50)
    ax[0].semilogy(x, np.exp(-2*x), **fs.GUIDE)
    ax[0].semilogy(x, np.exp(-4*x), **fs.GUIDE)
    ax[0].text(0.62*x[-1], np.exp(-2*0.62*x[-1])*2.0, r"$a^{-2}$", fontsize=8)
    ax[0].text(0.38*x[-1], np.exp(-4*0.38*x[-1])*0.25, r"$a^{-4}$", fontsize=8)
    ax[0].set_xlabel(r"lockstep $\ln a$")
    ax[0].set_ylabel(r"$|\Delta\langle K\rangle| / |\Delta K_0|$")
    ax[0].legend(fontsize=7)
    ax[1].set_xlabel(r"lockstep $\ln a$")
    ax[1].set_ylabel(r"$\Delta D$ (solved $-$ today), e-folds")
    ax[1].legend(fontsize=7)
    fs.save(fig, os.path.join(a.out, "fig_kzero"))


if __name__ == "__main__":
    main()
