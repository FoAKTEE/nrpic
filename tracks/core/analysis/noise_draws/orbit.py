#!/usr/bin/env python3
"""T9 of JOURNAL-noise-draws.md entry 4: the ensemble mean of the even second-order
transverse-traceless power within the orbits of the 48 lattice symmetries, with one draw
per pair of opposite wave vectors and with two (sf_tt2_mean with the parts ":re", ":im").

    orbit.py <out directory>

The 16-cell case of tt2_ensemble/aniso.py (slow-roll deck, noise_nmax2 = 9, cycle 12).
Also: the mean power of every wave vector under the two ensembles, and the pair run of
aniso.py with real mode functions (zero spread: the predecessor's control).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(HERE, "..", "tt2_ensemble"))
from nrpic import sf_tt2 as t2            # noqa: E402
from nrpic import sf_tt2_mean as tm       # noqa: E402
from nrpic import figstyle                # noqa: E402
import aniso                              # noqa: E402


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    deck = os.path.join(aniso.PROB, "sr_stochastic.athinput")
    ov = ["mesh/nx1=16", "scalar_field/noise_nmax2=9",
          "scalar_field/noise_mode_file=" + os.path.join(aniso.PROB,
                                                         "sr_stochastic_modes.txt")]
    model, kicks = tm.model_from_deck(t2.read_deck(deck, ov))
    qv, mult = tm.shell_vectors(9)
    res, power = {}, {}
    for lab in ("pair", "independent"):
        mdl = dict(model, draws=lab)
        trs = tm.transfers_of(mdl, kicks)
        mr = tm.MeanReference(trs, mdl["nroot"], mdl["length"], qv, mult,
                              nghost=mdl["nghost"])
        s = mr.run(cycles=[12])[0]
        rows = aniso.orbit_stats(mr, s["Z"]["code"])
        m = mr.moments(s["Z"]["code"])
        power[lab] = 2.0*(m[:, 0, 0] + m[:, 1, 1]).real
        res[lab] = dict(dofs=mr.dofs, orbit=rows, time=float(mr.time))
        print(f"{lab}: degrees of freedom {mr.dofs}; spread of the mean power within an "
              f"orbit, per shell: " + ", ".join(f"{r[0]}: {r[1]:.2e}" for r in rows),
              flush=True)
    ratio = power["independent"]/power["pair"]
    n2 = (qv*qv).sum(axis=1)
    res["ratio_independent_over_pair"] = dict(min=float(ratio.min()), max=float(ratio.max()),
                                              per_shell={int(s): float(
                                                  power["independent"][n2 == s].mean()
                                                  / power["pair"][n2 == s].mean())
                                                  for s in np.unique(n2)})
    print("mean power, independent over pair, per shell: "
          + ", ".join(f"{k}: {v:.4f}" for k, v in
                      res["ratio_independent_over_pair"]["per_shell"].items()))
    with open(os.path.join(out, "orbit.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.2))
    for lab, mk in (("pair", "o"), ("independent", "s")):
        r = res[lab]["orbit"]
        ax[0].semilogy([x[0] for x in r], [max(x[1], 1e-17) for x in r], mk, ms=5,
                       label=f"{lab}")
    ax[0].set_xlabel(r"shell $|q|^2$")
    ax[0].set_ylabel("spread of the mean TT power within a lattice orbit")
    ax[0].legend(fontsize=7)
    for s in np.unique(n2):
        sel = n2 == s
        ax[1].plot(np.full(sel.sum(), s) - 0.12, power["pair"][sel]/power["pair"][sel].mean(),
                   "o", ms=3, color="C0")
        ax[1].plot(np.full(sel.sum(), s) + 0.12,
                   power["independent"][sel]/power["independent"][sel].mean(), "s", ms=3,
                   color="C1")
    ax[1].set_xlabel(r"shell $|q|^2$")
    ax[1].set_ylabel("mean TT power of a wave vector / shell mean")
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_orbit.png"), dpi=150)


if __name__ == "__main__":
    main()
