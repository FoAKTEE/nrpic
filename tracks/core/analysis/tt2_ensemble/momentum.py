"""The net momentum of a realisation (JOURNAL-tt2-ensemble.md, entry 8): the box mean of
Pi D_a phi in dumps of single runs against the travelling-wave sum of the first-order
transfer functions, sum over the hemisphere of |a_k|^2 2 q_a Im[T^P_k conj(T^f_k)].

    python3 momentum.py <out> LABEL:DIR:NAME[:k1,k2,..] [...]

DIR holds <NAME>/ (dumps, deck) and runs.json; k: dump indices (default 4,8,12).
Writes momentum.json and fig_momentum.png.
"""
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_tt2 as t2            # noqa: E402
from nrpic import sf_tt2_mean as tm       # noqa: E402
from nrpic import figstyle                # noqa: E402


def measured(dump, nroot, length, nghost):
    d = sf.read_dump(dump)
    phi, pi = d["fields"]["phi"], d["fields"]["Pi"]
    nvec = t2.grid_vectors(nroot)
    q, _ = t2.symbols(nvec, nroot, length, nghost)
    ph = np.fft.fftn(phi).ravel()
    out = []
    for a in range(3):
        dphi = np.fft.ifftn((1j*q[:, a]*ph).reshape(phi.shape)).real
        out.append(float((pi*dphi).mean()))
    return d["cycle"], d["time"], np.array(out)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res = []
    for item in sys.argv[2:]:
        parts = item.split(":")
        lab, mdir, name = parts[:3]
        ks = [int(k) for k in parts[3].split(",")] if len(parts) > 3 else [4, 8, 12]
        rec = [r for r in json.load(open(os.path.join(mdir, "runs.json")))
               if r["name"] == name][0]
        deck = t2.read_deck(os.path.join(mdir, name, name + ".athinput"), rec["args"])
        model, kicks = tm.model_from_deck(deck)
        tr = tm.Transfer("R", kicks, **model)
        alpha2 = np.abs(sf.mode_alpha(model["seed"], 0, 0, tr.n))**2
        dumps = sorted(glob.glob(os.path.join(mdir, name, "*.sf.*.dump")))
        for k in ks:
            cyc, time, meas = measured(dumps[k], model["nroot"], model["length"],
                                       model["nghost"])
            while tr.cycle < cyc:
                tr.step()
            f, p = tr.state[3][0], tr.state[3][1]
            w = 2.0*np.imag(p*np.conj(f))                     # per mode, times q_a
            pred = (alpha2[:, None]*tr.q*w[:, None]).sum(axis=0)
            mean = (tr.q*w[:, None]).sum(axis=0)
            sd = np.sqrt(((tr.q*w[:, None])**2).sum(axis=0))  # Var |a|^2 = 1
            row = dict(label=lab, name=name, seed=model["seed"], cycle=int(cyc), time=time,
                       measured=meas.tolist(), sum_seed=pred.tolist(),
                       ensemble_mean=mean.tolist(), ensemble_sd=sd.tolist(),
                       rel_x=float(meas[0]/pred[0] - 1.0))
            res.append(row)
            print(f"{lab} {name} seed {model['seed']} t = {time:.3f}: <Pi D phi> measured "
                  f"{meas[0]:+.6e} {meas[1]:+.3e} {meas[2]:+.3e}; sum with the seed's draws "
                  f"{pred[0]:+.6e} {pred[1]:+.3e} {pred[2]:+.3e}; x: measured/sum - 1 = "
                  f"{row['rel_x']:+.2e}; ensemble mean x {mean[0]:+.4e} +- {sd[0]:.2e} "
                  f"({abs(mean[0])/sd[0]:.0f} s.d. from zero), y/x {mean[1]/mean[0]:+.3f}, "
                  f"z/x {mean[2]/mean[0]:+.3f}", flush=True)
    with open(os.path.join(out, "momentum.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.3))
    m = np.array([r["measured"] for r in res])
    s = np.array([r["sum_seed"] for r in res])
    for a, mk, lab in ((0, "o", "x"), (1, "s", "y"), (2, "^", "z")):
        ax[0].loglog(np.abs(s[:, a]), np.abs(m[:, a]), mk, ms=4, label=f"component {lab}")
    lim = [np.abs(s).min()*0.5, np.abs(s).max()*2.0]
    ax[0].plot(lim, lim, "k-", lw=0.5)
    ax[0].set_xlabel(r"travelling-wave sum with the seed's $|a_k|^2$")
    ax[0].set_ylabel(r"box mean of $\Pi\,D_a\phi$ in the dump (abs.)")
    ax[0].legend(fontsize=7)
    ax[1].semilogy(range(len(res)), np.abs([r["rel_x"] for r in res]), "o", ms=4)
    ax[1].set_xticks(range(len(res)))
    ax[1].set_xticklabels([f"{r['label']} {r['time']:.1f}" for r in res], rotation=80,
                          fontsize=5)
    ax[1].set_ylabel("x component: |measured / sum - 1|")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_momentum.png"), dpi=150)


if __name__ == "__main__":
    main()
