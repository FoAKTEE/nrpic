"""Cost of the double sum of python/nrpic/sf_tt2_mean.py and what makes large meshes
feasible (JOURNAL-tt2-ensemble.md, entry on cost).

    python3 cost.py <out> --mean32 DIR:TAG

(a) pair counts for kick sets and meshes (hemisphere and one-per-orbit sets of |q|^2 <=
16); (b) measured time per pair and step: all terms, the geometric terms on a cut of the
product set, the matter and decoupling channels alone; a large mode set (the F6 deck at
64 cells, 124 000 modes); the same pairs on 32 and 64 cells; (c) from the stored pair
responses of a 32-cell mean reference (ens_mean.py): the error of a cut on the product
set, for the whole power and for the geometric terms alone.  Writes cost.json and
fig_cost.png.
"""
import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_tt2_mean as tm       # noqa: E402
from nrpic import figstyle                # noqa: E402

PROB = os.path.join(ROOT, "problems", "scalar")


def timed(mr, nstep=3):
    t0 = time.time()
    for _ in range(nstep):
        mr.step()
    return (time.time() - t0)/nstep


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--mean32", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = dict(counts=[], timing=[], cut=[])
    qh, _ = tm.shell_vectors(16, which="hemisphere")
    qo, _ = tm.shell_vectors(16, which="orbit")
    # (a) counts.  Steps to t = 3 in a box L = 2 pi (kick decks) at cfl 0.25
    for nroot, nmax2, lab in ((32, 64, "kicks, nmax2 = 64"), (64, 64, "kicks, nmax2 = 64"),
                              (128, 1024, "kicks, nmax2 = 1024"),
                              (256, 1024, "kicks, nmax2 = 1024"),
                              (32, 225, "F6, nmax2 = (N/2 - 1)^2"),
                              (64, 961, "F6, nmax2 = (N/2 - 1)^2"),
                              (128, 3969, "F6, nmax2 = (N/2 - 1)^2"),
                              (256, 16129, "F6, nmax2 = (N/2 - 1)^2")):
        ch, modes = tm.pair_count(nroot, nmax2, qh) if nmax2 <= 1024 else (None, None)
        co, modes = tm.pair_count(nroot, nmax2, qo)
        row = dict(cells=nroot, nmax2=nmax2, kind=lab, modes=int(modes),
                   pairs_orbit=int(co.sum()), pairs_shell1=int(co[0]),
                   pairs_hemisphere=None if ch is None else int(ch.sum()),
                   steps_to_t3=int(round(3.0/(0.25*2.0*np.pi/nroot))))
        res["counts"].append(row)
        print(row, flush=True)
    # (b) timings
    ov = ["scalar_field/noise_mode_file=" + os.path.join(PROB, "sr_stochastic_modes.txt")]
    deck = os.path.join(PROB, "sr_stochastic.athinput")
    for lab, extra, kw in (("32 cells, all terms", [], {}),
                           ("64 cells, all terms", ["mesh/nx1=64"], {}),
                           ("32 cells, geometric terms on |k|^2 <= 16", [],
                            dict(rest_n2max=16)),
                           ("32 cells, matter and decoupling channels alone", [],
                            dict(rest=False))):
        mr = tm.from_deck(deck, ov + extra, n2max=16, which="orbit", **kw)
        s = timed(mr)
        nrest = (mr.i1.size if mr.rest_idx is None else mr.rest_idx.size) if mr.rest else 0
        res["timing"].append(dict(case=lab, pairs=int(mr.i1.size), pairs_rest=int(nrest),
                                  modes=int(2*mr.m), s_per_step=s,
                                  s_per_pair_step=s/mr.i1.size))
        print(res["timing"][-1], flush=True)
    f6 = ["scalar_field/noise_mode_file=" + os.path.join(PROB, "f6_scalar_modes.txt"),
          "mesh/nx1=64", "scalar_field/noise_nmax2=961",
          "scalar_field/noise_sigma=61.348853209049125",
          "scalar_field/noise_sharpness=5.026548245743669"]
    for lab, kw in (("F6 deck, 64 cells, shell 1, matter and decoupling alone", dict(rest=False)),
                    ("F6 deck, 64 cells, shell 1, geometric terms on |k|^2 <= 64",
                     dict(rest_n2max=64))):
        mr = tm.from_deck(os.path.join(PROB, "f6_scalar.athinput"), f6,
                          qvec=np.array([[1, 0, 0]]), mult=np.array([6.0]), **kw)
        s = timed(mr, 2)
        nrest = (mr.i1.size if mr.rest_idx is None else mr.rest_idx.size) if mr.rest else 0
        res["timing"].append(dict(case=lab, pairs=int(mr.i1.size), pairs_rest=int(nrest),
                                  modes=int(2*mr.m), s_per_step=s,
                                  s_per_pair_step=s/mr.i1.size))
        print(res["timing"][-1], flush=True)
    # (c) the cut on the product set, from stored pair responses (32 cells, cycle 60)
    mdir, tag = a.mean32.split(":")
    mz = np.load(os.path.join(mdir, tag + ".npz"))
    mj = json.load(open(os.path.join(mdir, tag + ".json")))
    mr = tm.MeanReference.from_tables(mz, 32, 2.0*np.pi, mj["dofs"])
    k2 = np.tile((np.concatenate([mr.n, -mr.n])**2).sum(axis=1), mr.nd)
    kmax2 = np.maximum(k2[mr.i1], k2[mr.i2])
    c = max(r["cycle"] for r in mj["cycles"])
    full = {v: mr.shell_power(mz[f"Z_{v}_{c}"])[2] for v in ("code", "matter", "rest")}
    for cut in (9, 16, 25, 36, 49, 64):
        keep = (kmax2 <= cut)[:, None]
        row = dict(cut_n2=cut, pairs_kept=int(keep.sum()), shells=mr.shells().tolist())
        for v in ("code", "rest"):
            row[v + "_over_full"] = (mr.shell_power(mz[f"Z_{v}_{c}"]*keep)[2]/full[v]).tolist()
        # all pairs for the matter term, the geometric terms on the cut alone
        zmix = mz[f"Z_matter_{c}"] + mz[f"Z_rest_{c}"]*keep
        row["matter_all_rest_cut_over_full"] = (mr.shell_power(zmix)[2]/full["code"]).tolist()
        res["cut"].append(row)
        print(f"cut |k|^2 <= {cut}: {row['pairs_kept']} of {mr.i1.size} pairs; power kept "
              f"{min(row['code_over_full']):.4f} to {max(row['code_over_full']):.4f}; with "
              f"the matter term on all pairs and the geometric terms on the cut: error "
              f"{np.abs(np.array(row['matter_all_rest_cut_over_full']) - 1).max():.2e}",
              flush=True)
    with open(os.path.join(a.out, "cost.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(8.2, 3.3))
    sh = np.array(res["cut"][0]["shells"])
    x = np.arange(sh.size)
    for row in res["cut"][:-1]:
        ax[0].plot(x, row["code_over_full"], "o-", ms=3, label=f"$|k|^2 \\leq {row['cut_n2']}$")
        ax[1].semilogy(x, np.abs(np.array(row["matter_all_rest_cut_over_full"]) - 1.0) + 1e-17,
                       "o-", ms=3, label=f"$|k|^2 \\leq {row['cut_n2']}$")
    ax[0].set_ylabel("power kept by a cut on the product set")
    ax[1].set_ylabel("error: matter term on all pairs, geometric on the cut")
    for b in ax:
        b.set_xticks(x)
        b.set_xticklabels(sh, fontsize=6)
        b.set_xlabel("$|n|^2$")
        b.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_cost.png"), dpi=150)


if __name__ == "__main__":
    main()
