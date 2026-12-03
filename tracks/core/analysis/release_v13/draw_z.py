"""z-scores of the second draw's statistics (CT5c of batch 72) against their sampling errors.

Usage: python3 draw_z.py <outdir> <draw_stats.json>
Writes draw_z.json and fig_draw_z.png into <outdir>.
"""
import json
import os
import sys

import numpy as np


def main():
    out, src = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    d = json.load(open(src))
    n = d["nseeds"]
    p = np.exp(-4.0)
    sig = dict(a2=1/np.sqrt(n), b2=1/np.sqrt(n), abc_re=np.sqrt(0.5/n), abc_im=np.sqrt(0.5/n),
               ab_re=np.sqrt(0.5/n), ab_im=np.sqrt(0.5/n), var_x=np.sqrt(1.25/n),
               tail2=np.sqrt(p*(1-p)/n))
    exp = dict(a2=1.0, b2=1.0, abc_re=0.0, abc_im=0.0, ab_re=0.0, ab_im=0.0, var_x=0.5, tail2=p)
    names = list(sig)
    z = []
    for r in d["rows"]:
        v = dict(a2=r["a2"], b2=r["b2"], abc_re=r["ab_conj"][0], abc_im=r["ab_conj"][1],
                 ab_re=r["ab"][0], ab_im=r["ab"][1], var_x=r["var_x"], tail2=r["tail2"])
        z.append([(v[k]-exp[k])/sig[k] for k in names])
    z = np.array(z)
    chi2 = float((z**2).mean())
    imax = np.unravel_index(np.argmax(np.abs(z)), z.shape)
    res = dict(nseeds=n, numbers=int(z.size), chi2_per_number=chi2, max_abs_z=float(np.abs(z).max()),
               max_at=dict(row=int(imax[0]), quantity=names[imax[1]]),
               rows_above_3=int((np.abs(z) > 3).any(axis=1).sum()),
               per_quantity_chi2={k: float((z[:, i]**2).mean()) for i, k in enumerate(names)},
               z=z.round(3).tolist(), quantities=names)
    held = 0.7 <= chi2 <= 1.4 and res["max_abs_z"] < 3.5 and res["rows_above_3"] == 0
    res["prediction_Z_held"] = bool(held)
    json.dump(res, open(os.path.join(out, "draw_z.json"), "w"), indent=1)
    print(json.dumps({k: res[k] for k in res if k not in ("z",)}, indent=1))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(6.4, 3.6))
    for i, k in enumerate(names):
        ax.plot(np.full(z.shape[0], i) + np.linspace(-0.3, 0.3, z.shape[0]), z[:, i], "o", ms=3)
    ax.axhline(0, color="0.5", lw=0.8)
    for s in (-3, 3):
        ax.axhline(s, color="0.6", ls="--", lw=0.8)
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names, rotation=30)
    ax.set_ylabel("z against sampling error (200000 seeds)")
    ax.set_title(f"16 rows (dof x mode); chi2 per number {chi2:.2f}, max |z| {res['max_abs_z']:.2f}",
                 fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_draw_z.png"), dpi=150)


if __name__ == "__main__":
    main()
