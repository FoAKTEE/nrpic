#!/usr/bin/env python3
"""Homogeneous runs of the code (bg_run.sh) against eta_H(N) of the model (prediction P-M1-3).

    python3 bg_check.py RUNDIR RESULTS_JSON OUT

eta_run = 3 + V'(phi)/(H Pi) from the box means of pbh.sf.hst (phi, Pi, K, chi; H = -K/3,
N = N* - (1/2) ln chi), V' from the Hermite twin of the deck's table (Track E's read_bg)."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "trackE"))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "..", "..", "python"))
import sigw_model as S  # noqa: E402
from nrpic import scalar_field as sf  # noqa: E402


def main():
    rundir, rj, out = sys.argv[1:4]
    res = json.load(open(rj))
    inputs = os.path.join(HERE, "..", "inputs")
    os.makedirs(out, exist_ok=True)
    o = {}
    curves = {}
    for tag, r in res.items():
        tab = S.Table(os.path.join(inputs, "p" + tag, r["table"]["file"]), r["code"]["v0"])
        model = S.Model(r["row"], r["delta_n"], r["w"])
        for n in (128, 256):
            d = os.path.join(rundir, f"p{tag}_dt{n}")
            h = sf.read_history(os.path.join(d, "pbh.sf.hst"))
            hub = -h["K"]/3.0
            ng = r["n_star"] - 0.5*np.log(h["chi"])
            _, dv = tab.eval(h["phi"])
            eta_run = 3.0 + dv/(hub*h["Pi"])
            eta_in = model.eta(ng)
            dd = np.abs(eta_run - eta_in)
            i = int(np.argmax(dd))
            o[f"{tag}_dt{n}"] = dict(cycles=int(h["cycle"][-1]), t_end=float(h["time"][-1]), N_end=float(ng[-1]),
                                     N_f=r["n_f"], dN_end=float(ng[-1] - r["n_f"]), max_abs_deta=float(dd[i]),
                                     at_N=float(ng[i]), eta_at=float(eta_in[i]),
                                     max_abs_deta_after_1efold=float(dd[ng > r["n_star"] + 1.0].max()),
                                     Pi_min=float(h["Pi"].min()), finite=bool(np.all(np.isfinite(eta_run))),
                                     passed=bool(dd[i] <= 1e-3))
            curves[f"{tag}_dt{n}"] = (ng, eta_run, eta_in)
            print(f"{tag} dt{n}: max |d eta| {dd[i]:.3e} at N = {ng[i]:.3f} (cycles {int(h['cycle'][-1])}, "
                  f"N_end - N_f = {ng[-1]-r['n_f']:.2e})", flush=True)
    o["all_passed"] = bool(all(v["passed"] for v in o.values()))
    json.dump(o, open(os.path.join(out, "bg_check.json"), "w"), indent=1)
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    cols = [fs.PAL["blue"], fs.PAL["red"], fs.PAL["green"], fs.PAL["orange"], "k", "grey"]
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.5))
    fig.subplots_adjust(left=0.08, right=0.98, bottom=0.15, top=0.93, wspace=0.27)
    for tag, c in zip(res, cols):
        for n, ls in ((128, "-"), (256, "--")):
            ng, er, ei = curves[f"{tag}_dt{n}"]
            if n == 128:
                axs[0].plot(ng, er, color=c, label=f"{tag}")
                axs[0].plot(ng, ei, color="k", lw=0.7, ls=":")
            axs[1].semilogy(ng, np.abs(er - ei) + 1e-16, color=c, ls=ls, lw=1.0)
    axs[0].set_ylabel(r"$\eta_H$: code run (colour), input (dotted)")
    axs[0].legend(fontsize=8, title=r"$P_{\max}$")
    axs[1].axhline(1e-3, **fs.GUIDE)
    axs[1].set_ylabel(r"$|\eta_{\rm run}-\eta_{\rm in}|$ (solid: dt of 128$^3$; dashed: 256$^3$)")
    axs[1].set_ylim(1e-10, 1e-2)
    for ax in axs:
        ax.set_xlabel(r"$N - N_{\rm in}$")
    fs.save(fig, os.path.join(out, "fig_bg_runs"))
    print("all passed:", o["all_passed"])


if __name__ == "__main__":
    main()
