"""Table of the allocation study from the cached cases. Usage: show_alloc.py DIR"""
import glob
import os
import sys

import numpy as np

d = sys.argv[1]
p = os.path.join(d, "alloc_oracle.npy")
if os.path.exists(p):
    print("oracle (R, members for 0.15 dex, nu_lo, p_coll at nu_lo) per truncation share tau")
    for r in np.load(p, allow_pickle=True).item()["rows"]:
        line = f"  w_c {r['w_c']:.2f} beta {r['beta']:.3e} nu* {r['nu_star']:.2f} |"
        for tau in (0.0, 0.01, 0.05, 0.1, 0.2):
            o = r[tau]
            line += f" tau {tau:.2f}: R {o['r']:.1f} n {o['n_015dex']:.0f} lo {o['nu_lo']:.2f} p {o['p_lo']:.1e} |"
        print(line)
for pat in ("alloc_sigmoid_*.npy", "alloc_lattice_*.npy"):
    print(pat, ": w_c n | mean/exact +- sem | median | dex | R_eff | cover plain lognorm jeffreys anchored | "
          "anchored misses low | width dex anchored, jeffreys | fit w_c median")
    rows = [np.load(f, allow_pickle=True).item() for f in glob.glob(os.path.join(d, pat))]
    for r in sorted(rows, key=lambda r: (r["w_c"], r["n"])):
        print(f"  {r['w_c']:.1f} {r['n']:5d} | {r['mean_ratio']:.3f} +- {r['sem_ratio']:.3f} | {r['median_ratio']:.3f} | "
              f"{r['log10_std']:.3f} | {r['r_eff']:7.1f} | {r['cover_plain']:.3f} {r['cover_lognormal']:.3f} "
              f"{r['cover_jeffreys']:.3f} {r['cover_anchored']:.3f} | {r['miss_low_anchored']:.3f} | "
              f"{r['width_dex_anchored']:.2f} {r['width_dex_jeffreys']:.2f} | {np.median(r['fit_w_c']):.3f}"
              + (f" | sum_w {np.mean(r['sum_w']):.3e} reach {r['reach']:.3e} nu_lo {r['nu_lo']} p_coll(nu_lo) {r.get('p_lo', np.nan):.1e}"
                 f" E[w N_in]/N_x Q {np.mean(r.get('w_in', [np.nan])):.4f} +- "
                 f"{np.std(r.get('w_in', [np.nan])) / np.sqrt(len(r.get('w_in', [1]))):.4f} w_max/bound {r.get('w_max_over_bound', np.nan):.3f}"
                 if "sum_w" in r
                 else f" | model share {r['model_share']:.3f} nu_lo median {np.median(r['nu_lo']):.2f}"))
