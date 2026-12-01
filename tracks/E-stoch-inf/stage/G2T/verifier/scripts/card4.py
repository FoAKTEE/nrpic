"""Item (4): one quantity of Track E's card run E-20261201-153921-9bc2b1f (member SR128T, card build of the release
source, 128^3, nmax2 1024, quadratic deck, both sectors) read with the verifier's own reader: T8(a) per shell at the last
dump, mesh Delta[h^TT] over the realisation's linear spectrum (record W h x own draws), and the box variance.
Usage: python3 card4.py OUTDIR
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vlib  # noqa: E402
import figstyle  # noqa: E402

RUN = "/data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261201-153921-9bc2b1f/SR128T"
SEED = 20261115


def main(out):
    d = vlib.read_dump(RUN + "/sr.sf.00004.dump")
    hdr, rows = vlib.read_tmodes(RUN + "/sr.sf.00004.tmodes")
    N, L = d["n"][0], d["L"]
    modes = vlib.hemisphere(1024)
    n2of = lambda n: n[0] ** 2 + n[1] ** 2 + n[2] ** 2  # noqa: E731
    wh = {int(round(r[0])): r[7] * (r[1] + 1j * r[2]) for r in rows}
    B = {n: (vlib.beta(SEED, n, 1), vlib.beta(SEED, n, 2)) for n in modes}
    T = vlib.tensor_from(d["f"], vlib.GNAMES, sub_delta=True)
    tt = vlib.tt_coeffs(T, L, modes, N)
    per = {}
    num = den = 0.0
    for (cp, cx, tot, ttp), n in zip(tt, modes):
        ref = wh[n2of(n)]
        q = per.setdefault(n2of(n), [0.0, 0.0, 0])
        q[0] += abs(cp) ** 2 + abs(cx) ** 2
        q[1] += abs(ref) ** 2 * (abs(B[n][0]) ** 2 + abs(B[n][1]) ** 2)
        q[2] += 1
        if n2of(n) <= 256:
            num += abs(cp - ref * B[n][0]) ** 2 + abs(cx - ref * B[n][1]) ** 2
            den += abs(ref) ** 2 * (abs(B[n][0]) ** 2 + abs(B[n][1]) ** 2)
    sh = sorted(per)
    ratio = np.array([per[s][0] / per[s][1] for s in sh])
    low = np.array([s <= 256 for s in sh])
    f = d["f"]
    tr = (f["gxx"] + f["gyy"] + f["gzz"]) / 3.0
    var = sum((1 if a == b else 2) * np.mean((f[g] - (tr if a == b else 0.0)) ** 2)
              for (a, b), g in zip(vlib.COMP, vlib.GNAMES))
    own = 4 * L ** -3 * sum(abs(wh[n2of(n)]) ** 2 * (abs(B[n][0]) ** 2 + abs(B[n][1]) ** 2) for n in modes)
    res = dict(time=d["time"], N=N, nmodes=len(modes), nshells=len(sh),
               low_max_abs_dev=float(np.max(np.abs(ratio[low] - 1))), low_rms_dev=float(np.sqrt(np.mean((ratio[low] - 1) ** 2))),
               all_max_abs_dev=float(np.max(np.abs(ratio - 1))), e_low=float(np.sqrt(num / den)),
               variance_rel=float(var / own - 1), shells=[(int(s), float(r)) for s, r in zip(sh, ratio)])
    with open(os.path.join(out, "card4.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    figstyle.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(4.2, 3.0))
    k = np.sqrt(sh)
    ax.semilogy(k[low], np.abs(ratio[low] - 1) + 1e-12, "o", ms=2, label=r"$|n|^2\leq 256$")
    ax.semilogy(k[~low], np.abs(ratio[~low] - 1) + 1e-12, "s", ms=2, label=r"$|n|^2 > 256$")
    ax.axhline(1e-3, color="k", ls="--", lw=0.8)
    ax.set_xlabel(r"$k = |n|$")
    ax.set_ylabel(r"$|\Delta[h^{TT}]_{mesh}/\Delta_{real} - 1|$")
    ax.set_title("card SR128T, t = %.2f (E-20261201-153921)" % d["time"], fontsize=8)
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_card4.png"), dpi=150)
    print(json.dumps({k_: v for k_, v in res.items() if k_ != "shells"}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1])
