#!/usr/bin/env python3
"""Tables from the files of th1_compare.py: th1_summary.py CMP.npz [CMP.npz ...]
Per file: at chosen dumps the paired residual and ratio per bin for each variable, the
ensemble z per bin for zeta_1, the reader, and the one-point moments."""
import sys

import numpy as np


def row(v):
    return " ".join(f"{x:9.2e}" for x in v)


for fn in sys.argv[1:]:
    d = np.load(fn)
    n, M, cnt = d["ln_a"], len(d["seeds"]), d["count"]
    nb = cnt.size
    bins = [b for b in (0, 1, 2, 3, 5, 7, 11, 15) if b < nb]
    print("==", fn, "members", M, "scale", sorted(set(np.round(d["scales"], 4))), "N_f", round(float(n[-1]), 3))
    print("   bins |n| =", [b + 1 for b in bins], "modes", [int(cnt[b]) for b in bins])
    usr = d["eps2"] > 3.0
    its = sorted(set([1, len(n)//4, len(n)//2, 3*len(n)//4, len(n) - 1]
                     + ([int(np.nonzero(usr)[0][-1])] if usr.any() else [])))
    for k in ("phi", "zeta1", "zetaS", "K"):
        print(f" {k}: paired resid r_b                       | all bins: resid, ratio-1")
        for it in its:
            print(f"   N={n[it]:5.2f} eps2={d['eps2'][it]:6.2f}", row(d[k + "_resid"][it, bins]),
                  f"| {d[k + '_tot_resid'][it]:.2e} {d[k + '_tot_ratio'][it] - 1:+.2e}")
    for k in ("phi", "zeta1", "zetaS", "K"):
        z = d[k + "_z"][1:]
        print(f" {k}: ensemble z: chi2/dof {np.mean(z**2):.2f}  max|z| {np.max(np.abs(z)):.1f}  "
              f"last dump z per bin:", " ".join(f"{x:+.1f}" for x in d[k + "_z"][-1, bins]))
        print(f"      last dump ratio-1 per bin (paired):", row(d[k + "_ratio"][-1, bins] - 1))
    if "reader_resid" in d and d["reader_resid"].shape[0]:
        for j in range(d["reader_resid"].shape[0]):
            print(f" reader (full, NR) against first-order transfer, t={d['reader_time'][j]:.3f}: resid",
                  row(d["reader_resid"][j, bins]), f"| {d['reader_tot_resid'][j]:.2e} {d['reader_tot_ratio'][j] - 1:+.2e}")
            print("      ratio-1:", row(d["reader_ratio"][j, bins] - 1), " z:", " ".join(f"{x:+.1f}" for x in d["reader_z"][j, bins]))
        rm = d["reader_mom"]          # (member, dump, 4): mean, var, skew, kurt
        z1 = d["mom_zeta1"][:, -1]
        se = lambda x: x.std(ddof=1)/np.sqrt(len(x)) if len(x) > 1 else float("nan")   # noqa: E731
        print(f" one-point at N_f: sigma reader {np.sqrt(rm[:, -1, 1].mean()):.5f}  sigma zeta1 {np.sqrt(z1[:, 1].mean()):.5f}")
        print(f"   skew reader {rm[:, -1, 2].mean():+.4f} +- {se(rm[:, -1, 2]):.4f}   skew zeta1 {z1[:, 2].mean():+.4f} +- {se(z1[:, 2]):.4f}")
        print(f"   exkurt reader {rm[:, -1, 3].mean():+.4f} +- {se(rm[:, -1, 3]):.4f}   exkurt zeta1 {z1[:, 3].mean():+.4f} +- {se(z1[:, 3]):.4f}")
