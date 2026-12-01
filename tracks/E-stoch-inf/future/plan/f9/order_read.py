"""F9: order of convergence in the step of the release's scalar kicks at fixed draws (JOURNAL entry 1).

usage: order_read.py SCANDIR OUTDIR
SCANDIR is the output of run_scan.sh (run E-20261201-144554-f7a5540): members <group>_s<s>_c<j> with
cfl = 0.25/2^j and dumps <base>.sf.00001.dump (t = pi/2) and .00002.dump (t = pi). For every group and
dump time, E_j = rms over cells of (u_j - u_{j+1}) for the perturbation of each field (box mean
removed), divided by the rms of that perturbation in the finest member; the order of a pair is
p_j = log2(E_j / E_{j+1}). The box means (background) are compared the same way. lambda = s H dt with
H = 1 (the time unit is 1/H*; H changes by about 1 per cent over the run). Writes f9_order.json and
fig_f9_order.{png,pdf}.
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "../../../../.."))
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
from nrpic.scalar_field import read_dump  # noqa: E402
import figstyle  # noqa: E402

FIELDS = ["phi", "Pi", "K", "chi", "Axx", "Axy"]
GROUPS = [("sr", 5), ("sr", 20), ("sr", 80), ("sr", 320), ("off", 5), ("usr", 5)]
DT0 = 0.25*2*math.pi/32


def main(scandir, outdir):
    os.makedirs(outdir, exist_ok=True)
    out = {"scan": scandir, "groups": {}}
    for grp, s in GROUPS:
        base = "usr" if grp == "usr" else "sr"
        key = f"{grp}_s{s}"
        g = {"s": s, "dt": [DT0/2**j for j in range(4)], "lam": [s*DT0/2**j for j in range(4)], "times": {}}
        for idx in (1, 2):
            data = []
            for j in range(4):
                p = os.path.join(scandir, f"{key}_c{j}", f"{base}.sf.{idx:05d}.dump")
                d = read_dump(p)
                data.append(d)
            tvals = [d["time"] for d in data]
            rec = {"t": tvals, "fields": {}}
            for f in FIELDS:
                pert = [d["fields"][f] - d["fields"][f].mean() for d in data]
                means = [d["fields"][f].mean() for d in data]
                scale = math.sqrt(np.mean(pert[-1]**2))
                E = [math.sqrt(np.mean((pert[j] - pert[j + 1])**2))/scale for j in range(3)]
                Em = [abs(means[j] - means[j + 1])/max(abs(means[-1]), 1e-300) for j in range(3)]
                p_ = [math.log2(E[j]/E[j + 1]) if E[j + 1] > 0 else float("nan") for j in range(2)]
                pm = [math.log2(Em[j]/Em[j + 1]) if Em[j + 1] > 0 else float("nan") for j in range(2)]
                rec["fields"][f] = {"E": E, "order": p_, "E_mean": Em, "order_mean": pm, "rms": scale}
            g["times"][f"dump{idx}"] = rec
            print(key, f"dump{idx}", " ".join(
                f"{f}: E={['%.2e' % x for x in rec['fields'][f]['E']]} p={['%.2f' % x for x in rec['fields'][f]['order']]}"
                for f in ("phi", "K", "Axx")), flush=True)
        out["groups"][key] = g
    # the time step of the papers' set-ups
    out["lambda_papers"] = {"paper B 256^3, our cfl 0.25, s=5": 5*0.25*2*math.pi/256,
                            "G3 decks 128^3, cfl 0.25, s=5": 5*0.25*2*math.pi/128}
    with open(os.path.join(outdir, "f9_order.json"), "w") as fp:
        json.dump(out, fp, indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.4))
    cols = figstyle.series_colors(6)
    for ax, f, title in ((axs[0], "phi", r"(a) $\delta\phi$ at $t=\pi$"), (axs[1], "K", r"(b) $\delta K$ at $t=\pi$"),
                         (axs[2], "Axx", r"(c) $\tilde A_{xx}$ at $t=\pi$")):
        for i, (grp, s) in enumerate(GROUPS):
            g = out["groups"][f"{grp}_s{s}"]
            E = g["times"]["dump2"]["fields"][f]["E"]
            lam = g["lam"][:3]
            lab = {"sr": f"SR, s={s}", "off": "SR, kicks off", "usr": f"USR, s={s}"}[grp]
            ls = "--" if grp == "off" else (":" if grp == "usr" else "-")
            ax.loglog(lam, E, ls, marker="o", ms=3, color=cols[i], label=lab)
        lam = np.logspace(-2.2, 1.3, 20)
        ax.loglog(lam, 1e-4*lam**4, "k:", lw=0.7)
        for v in out["lambda_papers"].values():
            ax.axvline(v, color="0.6", lw=0.7)
        ax.set_xlabel(r"$\lambda = sH\,\Delta t$ of the coarser member")
        ax.set_ylabel(r"$\|u_{\Delta t}-u_{\Delta t/2}\|/\|u\|$")
        ax.set_title(title, fontsize=9)
    axs[0].legend(fontsize=6, frameon=False)
    fig.tight_layout()
    figstyle.save(fig, os.path.join(outdir, "fig_f9_order"))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
