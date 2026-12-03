"""Lattice anisotropy of the ensemble mean (JOURNAL-tt2-ensemble.md, entry 7).

    python3 aniso.py <out> --mean DIR:TAG:LABEL [--mean ...]

(a) the 16-cell case with the complex mode functions of the mode file and with their
real parts alone: spread of tr m_q within each lattice orbit; (b) from stored hemisphere
runs (ens_mean.py): the error of taking one wave vector per orbit for the shell mean,
per shell and cycle; (c) the F6 deck, 32 cells, window at |n| = 12: the three axes of
shell 1 and the six face diagonals of shell 2 at t = 1.  Writes aniso.json, fig_aniso.png.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import sf_tt2 as t2            # noqa: E402
from nrpic import sf_tt2_mean as tm       # noqa: E402
from nrpic import figstyle                # noqa: E402

PROB = os.path.join(ROOT, "problems", "scalar")


def orbit_stats(mr, zv):
    """Per shell: (n2, largest spread (max - min)/mean of tr m_q within an orbit, error
    of the orbit representative q_x >= q_y >= q_z >= 0 against the shell mean)."""
    m = mr.moments(zv)
    p = 2.0*(m[:, 0, 0] + m[:, 1, 1]).real
    rows = []
    for n2 in mr.shells():
        sel = np.nonzero(mr.n2 == n2)[0]
        a = np.sort(np.abs(mr.qvec[sel]), axis=1)[:, ::-1]
        spread, est, wsum = 0.0, 0.0, 0.0
        for u in np.unique(a, axis=0):
            inorb = (a == u).all(axis=1)
            pp = p[sel][inorb]
            spread = max(spread, float((pp.max() - pp.min())/pp.mean()))
            # the representative: u itself, or minus it (same power)
            qs = mr.qvec[sel][inorb]
            rep = [i for i, q in enumerate(qs) if (q == u).all() or (q == -u).all()]
            est += pp[rep[0]]*inorb.sum()
            wsum += inorb.sum()
        rows.append((int(n2), spread, float(est/wsum/p[sel].mean() - 1.0)))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--mean", action="append", default=[])
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    # (a) complex against real mode functions
    deck = os.path.join(PROB, "sr_stochastic.athinput")
    ov = ["mesh/nx1=16", "scalar_field/noise_nmax2=9",
          "scalar_field/noise_mode_file=" + os.path.join(PROB, "sr_stochastic_modes.txt")]
    model, kicks = tm.model_from_deck(t2.read_deck(deck, ov))
    qv, mult = tm.shell_vectors(9)
    for lab in ("complex", "real"):
        mdl = dict(model)
        if lab == "real":
            mdl["mode_r"] = model["mode_r"].real.astype(complex)
            mdl["mode_dr"] = model["mode_dr"].real.astype(complex)
        mr = tm.MeanReference(tm.transfers_of(mdl, kicks), mdl["nroot"], mdl["length"], qv,
                              mult, nghost=mdl["nghost"])
        s = mr.run(cycles=[12])[0]
        rows = orbit_stats(mr, s["Z"]["code"])
        res["small_" + lab] = rows
        print(f"16 cells, {lab} mode functions: spread within an orbit "
              f"{min(r[1] for r in rows):.2e} to {max(r[1] for r in rows):.2e}", flush=True)
    # (b) stored hemisphere runs
    for item in a.mean:
        mdir, tag, lab = item.split(":")
        mz = np.load(os.path.join(mdir, tag + ".npz"))
        mj = json.load(open(os.path.join(mdir, tag + ".json")))
        mr = tm.MeanReference.from_tables(mz, 32, 2.0*np.pi, mj["dofs"])
        res[lab] = {}
        for row in mj["cycles"]:
            c = row["cycle"]
            for v in ("code", "flat", "dec"):
                rows = orbit_stats(mr, mz[f"Z_{v}_{c}"])
                res[lab][f"{v}_{c}"] = rows
                print(f"{lab} cycle {c} {v}: spread within an orbit up to "
                      f"{max(r[1] for r in rows):.2e}; error of one wave vector per orbit "
                      f"for the shell mean {min(r[2] for r in rows):+.2e} to "
                      f"{max(r[2] for r in rows):+.2e}", flush=True)
    # (c) the F6 deck
    f6 = ["scalar_field/noise_mode_file=" + os.path.join(PROB, "f6_scalar_modes.txt")]
    qf = np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1], [1, 1, 0], [1, -1, 0], [1, 0, 1],
                   [1, 0, -1], [0, 1, 1], [0, 1, -1]])
    mr = tm.from_deck(os.path.join(PROB, "f6_scalar.athinput"), f6, qvec=qf,
                      mult=2.0*np.ones(len(qf)), rest=False)
    s = mr.run(times=[1.0])[0]
    m = mr.moments(s["Z"]["matter"])
    p = 2.0*(m[:, 0, 0] + m[:, 1, 1]).real
    res["f6"] = dict(time=s["time"], qvec=qf.tolist(), power=p.tolist(),
                     shell1_over_mean=(p[:3]/p[:3].mean()).tolist(),
                     shell2_over_mean=(p[3:]/p[3:].mean()).tolist())
    print(f"F6, 32 cells, window at 12, t = {s['time']:.3f}: shell 1 axes over their mean "
          f"{np.round(p[:3]/p[:3].mean(), 4).tolist()}; shell 2 face diagonals "
          f"{np.round(p[3:]/p[3:].mean(), 4).tolist()}")
    with open(os.path.join(a.out, "aniso.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(11.0, 3.3))
    for lab, mk in (("complex", "o-"), ("real", "s-")):
        r = res["small_" + lab]
        ax[0].semilogy([str(x[0]) for x in r], [max(x[1], 1e-17) for x in r], mk, ms=4,
                       label=f"{lab} mode functions")
    ax[0].set_xlabel("$|n|^2$")
    ax[0].set_ylabel("spread of tr $m_q$ within a lattice orbit")
    ax[0].set_title("16 cells, nmax2 = 9, 12 steps", fontsize=9)
    ax[0].legend(fontsize=7)
    for item in a.mean:
        lab = item.split(":")[2]
        for key, r in res[lab].items():
            if key.startswith("code"):
                ax[1].plot([str(x[0]) for x in r], [x[2] for x in r], "o-", ms=3,
                           label=f"{lab}, cycle {key.split('_')[1]}")
    ax[1].axhline(0.0, color="k", lw=0.5)
    ax[1].set_xlabel("$|n|^2$")
    ax[1].set_ylabel("one wave vector per orbit: error of the shell mean")
    ax[1].legend(fontsize=5.5, ncol=2)
    ax[2].plot(range(3), res["f6"]["shell1_over_mean"], "o", label="shell 1: three axes")
    ax[2].plot(range(3, 9), res["f6"]["shell2_over_mean"], "s", label="shell 2: six face diagonals")
    ax[2].axhline(1.0, color="k", lw=0.5)
    ax[2].set_xticks(range(9))
    ax[2].set_xticklabels(["".join(str(c) for c in q) for q in qf.tolist()], fontsize=5,
                          rotation=60)
    ax[2].set_ylabel("mean power of a wave vector over its shell's")
    ax[2].set_title("F6 deck, 32 cells, $t = 1$", fontsize=9)
    ax[2].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_aniso.png"), dpi=150)


if __name__ == "__main__":
    main()
