#!/usr/bin/env python3
"""F1 of JOURNAL-noise-draws.md entry 2: the lattice sums of the box-mean momentum under one
draw and under two draws per pair of opposite wave vectors, for the model problem of the
knowledge base (tracks/kb/lead_b68/DRAWS.md section 6: massless field in de Sitter, H = 1,
16^3 cells, crossing at sigma; cases S and C), and a Monte Carlo of formula (1) (the basis the
code uses: Re u with draw A, Im u with draw B).

    formula_check.py <out directory>

m_a = J_a / sqrt(E<Pi^2> E<|grad phi|^2>/3), J_a = -<Pi d_a phi>_V.
"""
import json
import os
import sys

import numpy as np

KB = {"S": dict(mean=[0.5947, 0.1312, 0.0269], sd2=0.073),
      "C": dict(mean=[0.4901, 0.1054, 0.0263], sd2=0.037)}


def mode(k, tau):
    pref = 1.0/np.sqrt(2.0*k**3)
    ph = np.exp(-1j*k*tau)
    return pref*(1.0 + 1j*k*tau)*ph, -pref*k**2*tau**2*ph


def hemisphere(n, sel):
    f = np.fft.fftfreq(n)*n
    nx, ny, nz = np.meshgrid(f, f, f, indexing="ij")
    nn = np.sqrt(nx**2 + ny**2 + nz**2)
    hemi = (nx > 0) | ((nx == 0) & (ny > 0)) | ((nx == 0) & (ny == 0) & (nz > 0))
    m = sel(nn) & hemi
    return np.stack([nx[m], ny[m], nz[m]], axis=1), nn[m]


def case(name, sigma=1.0, n=16, n0=3, nmax=4, nmc=4000, seed=1):
    if name == "S":
        kv, k = hemisphere(n, lambda nn: (nn >= n0 - 0.5) & (nn < n0 + 0.5))
        tau = -sigma/k
    else:
        kv, k = hemisphere(n, lambda nn: (nn > 0) & (nn <= nmax + 1e-12))
        tau = -sigma/float(nmax)*np.ones_like(k)
    u, ud = mode(k, tau)
    w = np.imag(ud*np.conj(u))                      # Im[T^P conj T^f]
    den = np.sqrt(2.0*np.sum(np.abs(ud)**2)*2.0*np.sum(k**2*np.abs(u)**2)/3.0)
    # J_a = -<Pi d_a phi>: pair -sum 2 k_a w |a|^2, independent -sum 2 k_a w Re(A conj B)
    mean1 = -2.0*(kv*w[:, None]).sum(axis=0)/den
    sd1 = np.sqrt(4.0*((kv*w[:, None])**2).sum(axis=0))/den
    sd2 = np.sqrt(2.0*((kv*w[:, None])**2).sum(axis=0))/den
    rng = np.random.default_rng(seed)
    m = k.size
    a = (rng.standard_normal((nmc, m)) + 1j*rng.standard_normal((nmc, m)))/np.sqrt(2.0)
    b = (rng.standard_normal((nmc, m)) + 1j*rng.standard_normal((nmc, m)))/np.sqrt(2.0)
    out = {}
    for tag, bb in (("pair", a), ("independent", b)):
        cf = u.real*a + 1j*u.imag*bb                # formula (1)
        cp = ud.real*a + 1j*ud.imag*bb
        j = -2.0*np.einsum("rm,ma->ra", np.imag(cp*np.conj(cf)), kv)/den
        out[tag] = dict(mc_mean=j.mean(axis=0).tolist(), mc_sd=j.std(axis=0, ddof=1).tolist(),
                        pi2=float((2.0*np.abs(cp)**2).sum(axis=1).mean()),
                        phipi=float((2.0*np.real(cf*np.conj(cp))).sum(axis=1).mean()))
    return dict(case=name, pairs=int(m), formula_pair_mean=mean1.tolist(),
                formula_pair_sd=sd1.tolist(), formula_indep_sd=sd2.tolist(), mc=out,
                kb_pair_mean=KB[name]["mean"], kb_indep_sd=KB[name]["sd2"],
                e_pi2=float(2.0*np.sum(np.abs(ud)**2)),
                e_phipi=float(2.0*np.sum(np.real(u*np.conj(ud)))))


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res = [case("S"), case("C")]
    with open(os.path.join(out, "formula_check.json"), "w") as f:
        json.dump(res, f, indent=1)
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..",
                                    "..", "..", "python"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from nrpic import figstyle
    figstyle.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 3.0))
    for i, r in enumerate(res):
        x = np.arange(3)
        ax[i].errorbar(x - 0.15, r["mc"]["pair"]["mc_mean"], yerr=r["mc"]["pair"]["mc_sd"],
                       fmt="o", ms=4, label="one draw: Monte Carlo of (1), B = A")
        ax[i].errorbar(x + 0.15, r["mc"]["independent"]["mc_mean"],
                       yerr=r["mc"]["independent"]["mc_sd"], fmt="s", ms=4,
                       label="two draws: Monte Carlo of (1)")
        ax[i].plot(x - 0.15, r["formula_pair_mean"], "k_", ms=14, label="formula, mean")
        ax[i].plot(x, r["kb_pair_mean"], "rx", ms=6, label="knowledge base, one draw")
        ax[i].axhline(0.0, color="0.6", lw=0.5)
        ax[i].set_xticks(x)
        ax[i].set_xticklabels(["x", "y", "z"])
        ax[i].set_title(f"case {r['case']} ({r['pairs']} pairs)", fontsize=8)
        ax[i].set_ylabel(r"$m_a$ (bars: scatter of one realisation)")
    ax[0].legend(fontsize=5)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_formula_check.png"), dpi=160)
    for r in res:
        print(f"case {r['case']} ({r['pairs']} pairs): pair mean formula "
              f"{np.round(r['formula_pair_mean'], 4)} kb {r['kb_pair_mean']} MC "
              f"{np.round(r['mc']['pair']['mc_mean'], 4)}; pair sd formula "
              f"{r['formula_pair_sd'][0]:.4f} MC {r['mc']['pair']['mc_sd'][0]:.4f}; independent "
              f"mean MC {np.round(r['mc']['independent']['mc_mean'], 4)} sd formula "
              f"{r['formula_indep_sd'][0]:.4f} MC {r['mc']['independent']['mc_sd'][0]:.4f} kb "
              f"{r['kb_indep_sd']}; <Pi^2> {r['e_pi2']:.4f} MC {r['mc']['pair']['pi2']:.4f} "
              f"{r['mc']['independent']['pi2']:.4f}; <phi Pi> {r['e_phipi']:.4f} MC "
              f"{r['mc']['pair']['phipi']:.4f} {r['mc']['independent']['phipi']:.4f}")


if __name__ == "__main__":
    main()
