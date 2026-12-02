"""F8 design numbers: which diffusion-dominated set-ups a box of 32-256 cells can hold.

Semi-analytic only (closed forms of the separate-universe first-passage problem); no simulation.
Sources (read-only, kb-data/raw/arxiv/<id>/<v>/src/):
  P17 = 1707.00537v3 PBH.tex: mu^2 = Dphi^2/(v0 Mpl^2), v = V/(24 pi^2 Mpl^4) (L162-164, L462);
        PDF of the flat well (L552-555); <N> = mu^2 x (1 - x/2) (L640); P_zeta = (2/3) mu^2 (1-x)^2
        (L645-647); kick/drift per e-fold = sqrt(P_zeta) (L106-108).
  P21 = 2101.05741v3 USRStochastic.tex: mu = 2 sqrt2 pi Dphi/H (L234-237); x, y (L219-232);
        drift-dominated P_zeta = 2/(9 mu^2 (y-x)^2) (L372-376); second moment (L504);
        tail rate pi^2/(4 mu^2) independent of y_in (L521, L641).
Tilted well (constant drift v towards the exit, diffusion D = 1/mu^2 in x): eigenfunctions
exp(v x/(2D)) sin(k x) with tan k = -2 D k / v, Lambda = D k^2 + v^2/(4D) [BACKGROUND: standard
Sturm-Liouville problem of the adjoint Fokker-Planck operator D d2/dx2 - v d/dx; derived in
DESIGN.md section 3; checked against Monte Carlo in onepatch_tests.py].

Usage: python3 design_numbers.py --out DIR   (writes design.json, fig_design.png/.pdf)
"""
import argparse
import json
import os
import sys

import numpy as np
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

H = 1.0e-5            # Hubble rate in reduced Planck units (paper B's H0 ~ 1e-5 Mpl)
BOXES = {32: np.log(8.0), 64: np.log(16.0), 128: np.log(32.0), 256: np.log(64.0)}


def dphi_of_mu(mu):
    """Width of the well in Mpl for a given mu (P21 L234-237)."""
    return mu*H/(2.0*np.sqrt(2.0)*np.pi)


def survival_flat(n_efolds, mu, x=1.0, nterms=400):
    """P(N > n_efolds) for the flat well from x (term-by-term integral of P17 L552-555)."""
    n = np.arange(nterms)[:, None]
    lam = np.pi**2*(n + 0.5)**2/mu**2
    terms = 2.0/(np.pi*(n + 0.5))*np.sin((n + 0.5)*np.pi*x)*np.exp(-lam*np.atleast_1d(n_efolds)[None, :])
    return terms.sum(axis=0)


def tilted_rate(mu, v):
    """Lowest decay rate of the first-passage PDF in a well with constant drift v (x units per
    e-fold, towards the absorbing end x = 0), diffusion D = 1/mu^2, reflecting at x = 1."""
    d = 1.0/mu**2
    if v == 0.0:
        return np.pi**2*d/4.0, np.pi/2.0
    f = lambda k: np.tan(k) + 2.0*d*k/v
    k0 = brentq(f, np.pi/2 + 1e-12, np.pi - 1e-12)
    return d*k0**2 + v**2/(4.0*d), k0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    res = {}

    # D1: entry + well, P_zeta of the coasting phase and of the diffusion phase
    mu = np.linspace(0.2, 3.0, 2801)
    p_coast = 2.0/(9.0*mu**2)
    p_well = 2.0*mu**2/3.0
    pmax = np.maximum(p_coast, p_well)
    i = np.argmin(pmax)
    res["D1"] = dict(min_over_mu_of_max_P=float(pmax[i]), at_mu2=float(mu[i]**2),
                     exact_min=2.0/(3.0*np.sqrt(3.0)), exact_mu2=1.0/np.sqrt(3.0))

    # D2: density contrast bound on constant-time slices in a diffusion-dominated phase
    res["D2"] = {"bound_H2_over_4pi2": H**2/(4*np.pi**2),
                 "eps_after_beta_1e-4": 0.5*(1e-4)**2,
                 "drho_over_rho_after_exit_per_unit_zeta": 2*0.5*(1e-4)**2}

    # D3: entry from slow roll into a well of mu = 1 (and coasting phase of candidate c)
    d3 = {}
    dphi1 = dphi_of_mu(1.0)
    eps_crit = 0.5*(3.0*dphi1)**2
    d3["eps_crit_mu1"] = eps_crit
    d3["P_zeta_entry_at_crit"] = H**2/(8*np.pi**2*eps_crit)
    for eps in (1e-2, 1e-6, 1e-9):
        y = np.sqrt(2*eps)/(3*dphi1)
        d3[f"eps_{eps:g}"] = dict(y_in=y, coasting_over_well=y,
                                  coasting_efolds_to_y1=float(np.log(y)/3.0),
                                  P_zeta_slow_roll_before=H**2/(8*np.pi**2*eps))
    res["D3"] = d3

    # D4: survival at the end of the noise interval, flat well from x = 1
    d4 = {}
    for n, dn in BOXES.items():
        mus = np.linspace(0.3, 2.0, 1701)
        s = np.array([survival_flat(dn, m)[0] for m in mus])
        d4[str(n)] = dict(noise_efolds=dn,
                          mu2_max_S_1e3=float(mus[np.where(s < 1e-3)[0][-1]]**2),
                          mu2_max_S_1e5=float(mus[np.where(s < 1e-5)[0][-1]]**2),
                          S_mu1=float(survival_flat(dn, 1.0)[0]),
                          S_mu2_05=float(survival_flat(dn, np.sqrt(0.5))[0]),
                          patches_end=(2**int(np.log2(n)) // 4)**3)
    res["D4"] = d4

    # candidates (a), (b), (c) in numbers
    cand = {}
    for m in (np.sqrt(0.5), 1.0 / 3**0.25, 1.0):
        lam, _ = tilted_rate(m, 0.0)
        mean = m**2*0.5
        var = (2 + 1*(1 - 2))/3.0*m**2*mean
        cand[f"a_flat_mu{m:.3f}"] = dict(
            mu=m, dphi_Mpl=dphi_of_mu(m), mean_N=mean, sigma_zeta=float(np.sqrt(var)),
            tail_rate=lam, tail_rate_times_sigma=float(lam*np.sqrt(var)),
            P_zeta_well_max=2*m**2/3, kick_over_drift="infinite (no drift)",
            S_end_noise={str(n): float(survival_flat(dn, m)[0]) for n, dn in BOXES.items()})
    for v in (0.1, 0.2, 1.0/3.0, 1.0):
        lam, k0 = tilted_rate(1.0, v)
        cand[f"b_tilt_mu1_v{v:.3f}"] = dict(mu=1.0, v=v, peclet=v*1.0, k0=k0, tail_rate=lam,
                                           tail_rate_flat=np.pi**2/4, classical_crossing_efolds=1/v,
                                           P_zeta_classical_slow_roll=2.0/(v**2*1.0))
    for eps in (1e-9, 1e-6, 1e-2):
        mr = 1.0
        coast = np.log(np.sqrt(2*eps)/(3*dphi_of_mu(mr)))/3.0
        cand[f"c_plateau_eps{eps:g}"] = dict(eps_in=eps, mu_rem=mr, P_zeta_coasting=2/(9*mr**2),
                                            coasting_efolds=float(coast),
                                            diffusion_efolds_mean=mr**2/2,
                                            fits_128=bool(coast + 1.5 < BOXES[128]),
                                            fits_256=bool(coast + 1.5 < BOXES[256]))
    res["candidates"] = cand

    with open(os.path.join(args.out, "design.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=float)

    # figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle
    figstyle.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.8))
    a = ax[0]
    a.loglog(mu**2, p_coast, label=r"coasting into the well, $2/(9\mu^2)$")
    a.loglog(mu**2, p_well, label=r"inside the well, $(2/3)\mu^2$")
    a.loglog(mu**2, pmax, "k", lw=0.8, label="larger of the two")
    a.axhline(2/(3*np.sqrt(3)), color="0.5", ls=":", lw=0.8)
    a.set_xlabel(r"$\mu_{\rm rem}^2$")
    a.set_ylabel(r"$\mathcal{P}_\zeta$ of the box's modes")
    a.legend(fontsize=6, loc="upper center")
    a.set_ylim(0.03, 20)
    b = ax[1]
    nn = np.linspace(0, 5, 501)
    for m in (np.sqrt(0.5), 1.0, np.sqrt(1.5)):
        b.semilogy(nn, survival_flat(nn, m), label=rf"$\mu^2={m*m:.2f}$")
    for n, dn in BOXES.items():
        b.axvline(dn, color="0.6", lw=0.6, ls="--")
        b.text(dn, 2e-7, f"{n}$^3$", fontsize=6, rotation=90, ha="right", va="bottom")
    b.set_ylim(1e-7, 2)
    b.set_xlabel(r"e-folds after $N_*$")
    b.set_ylabel(r"$P(\mathcal{N} > N)$, flat well, $x=1$")
    b.legend(fontsize=6)
    fig.tight_layout()
    fig.subplots_adjust(bottom=0.19)
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(args.out, f"fig_design.{ext}"), dpi=200)
    print(json.dumps(res["D1"]), json.dumps(res["D4"]))


if __name__ == "__main__":
    main()
