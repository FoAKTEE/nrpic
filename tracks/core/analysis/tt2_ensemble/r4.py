"""Test R4 of JOURNAL-tt2-ensemble.md: the metric terms over the gradient-stress term
scale as eps1.  Two backgrounds of the quadratic potential: A, the slow-roll deck
problems/scalar/sr_stochastic.athinput as it is; B, the same deck with a background whose
eps1 at N* is a quarter of A's (mode file made here with python/nrpic/sf_inflation.py, as
tracks/core/analysis/scalar2/make_case.py makes the deck's).  Ensemble-mean reference of
both, 32 cells, one wave vector per lattice orbit of |q|^2 <= 16.

    python3 r4.py <out> [--cycles 20,40,60]

r = sqrt(<|X_rest|^2>/<|X_matter|^2>) (code's gauge), r_F = sqrt(<|X_flat - X_dec|^2>/
<|X_dec|^2>) (flat gauge) per shell; the test is r(A)/r(B).  Writes r4.json, fig_r4.png.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(HERE, "..", "scalar2"))
from nrpic import sf_inflation as inf     # noqa: E402
from nrpic import sf_tt2_mean as tm       # noqa: E402
from nrpic import figstyle                # noqa: E402
import common                             # noqa: E402

PROB = os.path.join(ROOT, "problems", "scalar")


def eps_star(e1):
    model = inf.quadratic_model(eps1=e1, eps2=-2.0*e1)
    bg = inf.Background(model)
    return bg.state(bg.n_star)["eps1"], model


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--cycles", default="20,40,60")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    cycles = [int(c) for c in a.cycles.split(",")]
    ea, _ = eps_star(0.01)
    lo, hi = 0.001, 0.01                       # bisection on eps1(N0) of B
    for _ in range(60):
        mid = 0.5*(lo + hi)
        if eps_star(mid)[0] > 0.25*ea:
            hi = mid
        else:
            lo = mid
    eb, model_b = eps_star(0.5*(lo + hi))
    case = inf.code_case(model_b, 64)
    args_b = common.write_case(case, a.out, "modes_B.txt")
    deck = os.path.join(PROB, "sr_stochastic.athinput")
    ov_a = ["scalar_field/noise_mode_file=" + os.path.join(PROB, "sr_stochastic_modes.txt")]
    res = dict(eps1_star_A=ea, eps1_star_B=eb, eps1_N0_B=0.5*(lo + hi), args_B=args_b, rows=[])
    out = {}
    for lab, ov in (("A", ov_a), ("B", args_b)):
        mr = tm.from_deck(deck, ov, n2max=16, which="orbit")
        snaps = mr.run(cycles=cycles)
        out[lab] = []
        for s in snaps:
            p = {v: mr.shell_power(s["Z"][v])[2] for v in ("code", "matter", "rest", "dec",
                                                          "flat", "flat_metric")}
            out[lab].append(dict(time=s["time"], eps1=s["eps1"], r=np.sqrt(p["rest"]/p["matter"]),
                                 rf=np.sqrt(p["flat_metric"]/p["dec"]), p=p))
        sh = mr.shells()
        print(lab, "pairs", mr.i1.size, "eps1 at t = 0:", mr.history[0][3])
    for i, c in enumerate(cycles):
        A, B = out["A"][i], out["B"][i]
        row = dict(cycle=c, time=A["time"], eps1_A=A["eps1"], eps1_B=B["eps1"],
                   eps_ratio=A["eps1"]/B["eps1"], shells=sh.tolist(), r_A=A["r"].tolist(),
                   r_B=B["r"].tolist(), rF_A=A["rf"].tolist(), rF_B=B["rf"].tolist(),
                   ratio=(A["r"]/B["r"]).tolist(), ratio_F=(A["rf"]/B["rf"]).tolist(),
                   matter_A_over_B=(A["p"]["matter"]/B["p"]["matter"]).tolist())
        res["rows"].append(row)
        print(f"cycle {c} t = {A['time']:.3f}: eps1 A {A['eps1']:.5f} B {B['eps1']:.5f} ratio "
              f"{row['eps_ratio']:.3f}; r(A)/r(B) {min(row['ratio']):.3f} to "
              f"{max(row['ratio']):.3f}; flat {min(row['ratio_F']):.3f} to "
              f"{max(row['ratio_F']):.3f}; r(A) {A['r'].min():.4f} to {A['r'].max():.4f}, "
              f"r_F(A) {A['rf'].min():.4f} to {A['rf'].max():.4f}")
    with open(os.path.join(a.out, "r4.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.4))
    x = np.arange(sh.size)
    for row, mk in zip(res["rows"], ("o", "s", "^")):
        ax[0].plot(x, row["ratio"], mk + "-", ms=3.5, label=f"code's gauge, $t = {row['time']:.2f}$")
        ax[0].plot(x, row["ratio_F"], mk + "--", ms=3.5, mfc="none",
                   label=f"flat gauge, $t = {row['time']:.2f}$")
        ax[0].axhline(row["eps_ratio"], color="0.6", lw=0.6)
        ax[1].semilogy(x, row["r_A"], mk + "-", ms=3.5, label=f"A, code, $t = {row['time']:.2f}$")
        ax[1].semilogy(x, row["rF_B"], mk + "--", ms=3.5, mfc="none",
                       label=f"B, flat, $t = {row['time']:.2f}$")
    ax[0].axhspan(3.6, 4.4, color="0.9", zorder=0)
    ax[0].set_ylabel("metric terms over gradient-stress term: A / B")
    ax[1].set_ylabel("metric terms over gradient-stress term (rms)")
    for b in ax:
        b.set_xticks(x)
        b.set_xticklabels(sh, fontsize=6)
        b.set_xlabel("$|n|^2$")
        b.legend(fontsize=5.5)
    ax[0].set_title(r"R4: $\epsilon_1$(A)/$\epsilon_1$(B) grey lines; band 3.6 to 4.4", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_r4.png"), dpi=150)


if __name__ == "__main__":
    main()
