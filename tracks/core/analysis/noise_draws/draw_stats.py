#!/usr/bin/env python3
"""Independence of the second draw (degree of freedom d + 256 of stream 3) from the first,
with the Python twin of the generator: for a few modes and many seeds the moments of A, B
and of Re(A conj B) (expected: <|A|^2> = <|B|^2> = 1, <A conj B> = <A B> = 0, variance of
Re(A conj B) 1/2, P(|Re(A conj B)| > 2) = exp(-4)), and the values of the eight seeds of the
tests for the mode (1, 0, 0).

    draw_stats.py <out directory> [number of seeds]
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "python")))
from nrpic import rng                     # noqa: E402
from nrpic import figstyle                # noqa: E402


def draws(seeds, dof, n):
    ent = rng.mode_entity(n[0], n[1], n[2])
    z1, z2 = rng.normal2(seed=seeds, stream=rng.stochastic_mode_stream(dof), entity=ent,
                         step=0, draw=0)
    return (np.asarray(z1) + 1j*np.asarray(z2))/np.sqrt(2.0)


def main():
    out = sys.argv[1]
    ns = int(sys.argv[2]) if len(sys.argv) > 2 else 200000
    os.makedirs(out, exist_ok=True)
    seeds = np.arange(1, ns + 1, dtype=np.uint64)
    res, allx = [], []
    for dof in (0, 1, 2, 3):
        for n in ((1, 0, 0), (1, 1, 0), (0, 0, 1), (2, -1, 3)):
            a = draws(seeds, dof, n)
            b = draws(seeds, rng.stochastic_second_draw(dof), n)
            x = np.real(a*np.conj(b))
            allx.append(x)
            row = dict(dof=dof, n=list(n), a2=float((np.abs(a)**2).mean()),
                       b2=float((np.abs(b)**2).mean()),
                       ab_conj=[float(np.mean(a*np.conj(b)).real),
                                float(np.mean(a*np.conj(b)).imag)],
                       ab=[float(np.mean(a*b).real), float(np.mean(a*b).imag)],
                       var_x=float(x.var()), tail2=float((np.abs(x) > 2.0).mean()))
            res.append(row)
            print(f"dof {dof} and {rng.stochastic_second_draw(dof)}, mode {n}: <|A|^2> "
                  f"{row['a2']:.4f} <|B|^2> {row['b2']:.4f} <A conj B> "
                  f"{row['ab_conj'][0]:+.4f}{row['ab_conj'][1]:+.4f}i <A B> "
                  f"{row['ab'][0]:+.4f}{row['ab'][1]:+.4f}i var Re(A conj B) "
                  f"{row['var_x']:.4f} P(|x|>2) {row['tail2']:.5f}")
    print(f"expected: 1, 1, 0 +- {1/np.sqrt(ns):.4f}, 0, 0.5 +- {np.sqrt(5.0/4/ns):.4f}, "
          f"{np.exp(-4.0):.5f} +- {np.sqrt(np.exp(-4.0)/ns):.5f}")
    test = np.arange(20261202, 20261210, dtype=np.uint64)
    a, b = draws(test, 0, (1, 0, 0)), draws(test, 256, (1, 0, 0))
    xs = np.real(a*np.conj(b))
    print("seeds 20261202..09, mode (1,0,0): Re(A conj B) =", np.round(xs, 3).tolist(),
          " |A|^2 =", np.round(np.abs(a)**2, 3).tolist())
    json.dump(dict(rows=res, test_seeds=xs.tolist(), nseeds=ns),
              open(os.path.join(out, "draw_stats.json"), "w"), indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    x = np.concatenate(allx)
    h, e = np.histogram(x, bins=121, range=(-4, 4), density=True)
    c = 0.5*(e[1:] + e[:-1])
    ax.semilogy(c, h, "o", ms=2, label=f"twin, {x.size} draws")
    ax.semilogy(c, np.exp(-2.0*np.abs(c)), "k-", lw=0.7, label=r"$e^{-2|x|}$")
    for v in xs:
        ax.axvline(v, color="C1", lw=0.6)
    ax.set_xlabel(r"Re$(A\,\bar B)$ of one mode (lines: the eight test seeds, mode (1,0,0))")
    ax.set_ylabel("density")
    ax.legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_draw_stats.png"), dpi=150)


if __name__ == "__main__":
    main()
