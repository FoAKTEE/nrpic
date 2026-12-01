#!/usr/bin/env python3
"""Condition (c), spherical part of the reading in stage/G2/DERIVATION_C.md (batch 46).

The central shell of a spherical dust peak evolves as a closed Friedmann universe in the proper time of the dust
(exact in Lemaitre-Tolman-Bondi for dust; the same equation, R'' = -M/R^2, in Newton). Its collapse time from the
initial slice therefore depends only on the local density rho0 and the local expansion rate H0 of the dust on that
slice. This script evaluates them for
  GR   the code's data at the peak (cosmo/ic/make_field.py build(), lines 106-131 at this commit):
       rho0 = rho_m (1 + delta_N - 2 Phi), K = -3 H (1 - Phi), alpha = sqrt(1 + 2 Phi),
       coordinate velocity v = H xi (Zel'dovich), so theta/3 = -K/3 + (1/alpha) (1/3) div v,
       div v / 3 = -H (d/3) / (1 - d/3) for the isotropic part (d = delta_N at the peak);
  NZA  the Newtonian control's data (scripts/a2_newton_ic.py: the same positions, equal masses, Zel'dovich momenta):
       rho0 = rho_m / J = rho_m (1 - d/3)^-3, H0 = H (1 - (d/3)/(1 - d/3));
with d = (2/5) mu eps_i^2 and Phi = -(3/5) mu at the peak (zeta = mu at the peak; make_peak_ic.py lines 119-121),
H = 1, a_i = 1, t_i = 2/3 (code units). Clock of the analysis: t_c = t_i + (proper time from the slice), a ~ t_c^(2/3)
(periodic_threshold JOURNAL, A2X). Outputs: lag_a and c = ln(lag_a)/mu for
  (1) GR(mu) against NZA(mu)                       [what N-q would measure at the quarter amplitude],
  (2) GR(mu) against NZA(0.3) scaled by (0.3/mu)^1.5 in t_c   [the scaled premise the track used],
and the first-order coefficients term by term. Spherical (isotropic) proxy only: the S1L family crosses first
along z (triaxial, e = 0.2); this script does not compute that.

    python3 c_sph.py --out DIR [--eps 1.0]
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle as fs   # noqa: E402

T_I = 2.0 / 3.0


def collapse_dtau(rho0, H0):
    """Proper time from the slice to the crunch of a closed Friedmann region (rho0 in units of 3/(8 pi), so that
    Omega = rho0 / H0^2)."""
    Om = rho0 / H0 ** 2
    if Om <= 1.0:
        return math.inf
    B = 0.5 * Om / (H0 * (Om - 1.0) ** 1.5)
    th0 = math.acos(1.0 - 2.0 * (Om - 1.0) / Om)      # expanding phase, theta0 < pi
    age = B * (th0 - math.sin(th0))
    return 2.0 * math.pi * B - age


def state(mu, eps, model, terms=("rho", "K", "alpha", "vel")):
    d = 0.4 * mu * eps ** 2
    Phi = -0.6 * mu
    if model == "NZA":
        return (1.0 - d / 3.0) ** -3, 1.0 - (d / 3.0) / (1.0 - d / 3.0)
    P_rho = Phi if "rho" in terms else 0.0
    P_K = Phi if "K" in terms else 0.0
    P_a = Phi if "alpha" in terms else 0.0
    rho0 = 1.0 + d - 2.0 * P_rho
    if "zarho" in terms:            # GR with the Zel'dovich density instead of the linear one (diagnostic)
        rho0 = (1.0 - d / 3.0) ** -3 - 2.0 * P_rho
    H0 = (1.0 - P_K) - (1.0 + 2.0 * P_a) ** -0.5 * (d / 3.0) / (1.0 - d / 3.0)
    return rho0, H0


def tc(mu, eps, model, terms=("rho", "K", "alpha", "vel")):
    r, h = state(mu, eps, model, terms)
    return T_I + collapse_dtau(r, h)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--eps", type=float, default=1.0)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    eps = a.eps
    mus = np.array([0.0741, 0.148, 0.296])          # zeta_max of S1L-q, S1L-h, S1L (JOURNAL A2Q, A2H, A2)
    grid = np.geomspace(0.005, 0.35, 60)
    out = {"eps_i": eps, "members": {}}
    tN03 = tc(0.296, eps, "NZA")
    for mu in mus:
        tg, tn = tc(mu, eps, "GR"), tc(mu, eps, "NZA")
        tn_scaled = tN03 * (0.296 / mu) ** 1.5
        lag1 = (tg / tn) ** (2.0 / 3.0)
        lag2 = (tg / tn_scaled) ** (2.0 / 3.0)
        out["members"][f"{mu:.4f}"] = dict(
            tc_GR=tg, tc_NZA=tn, tc_NZA_scaled_from_0p296=tn_scaled,
            tH_GR=tg / (T_I * (6.0 / eps ** 2) ** 1.5), tH_NZA=tn / (T_I * (6.0 / eps ** 2) ** 1.5),
            lag_a_same_mu=lag1, c_same_mu=math.log(lag1) / mu,
            lag_a_scaled=lag2, c_scaled=math.log(lag2) / mu,
            nza_selfsimilarity_ln_a=math.log((tn / tn_scaled) ** (2.0 / 3.0)))
    # first-order coefficients: d ln a_c / d mu at mu -> 0, term by term (finite differences at small mu)
    m0 = 1e-4

    def c_of(terms):
        tg = tc(m0, eps, "GR", terms)
        tn = tc(m0, eps, "NZA")
        return math.log((tg / tn) ** (2.0 / 3.0)) / m0
    parts = {
        "all": c_of(("rho", "K", "alpha", "vel")),
        "none (GR data without Phi)": c_of(("vel",)),
        "rho only": c_of(("rho", "vel")),
        "rho + K": c_of(("rho", "K", "vel")),
        "rho + K + alpha": c_of(("rho", "K", "alpha", "vel")),
        "all, Zel'dovich density in GR": c_of(("rho", "K", "alpha", "vel", "zarho")),
    }
    out["first_order_c_terms"] = parts
    # analytic first-order value (DERIVATION_C.md section 4): c1 = (2/3)[ (3/2)(18/25 + 27/(50 eps^2) + 4/25 eps^2) - 3/5 ]
    c_an = (2.0 / 3.0) * (1.5 * (18.0 / 25.0 + 27.0 / (50.0 * eps ** 2) + (4.0 / 25.0) * eps ** 2) - 0.6)
    out["first_order_c_analytic"] = c_an
    cg1 = [math.log((tc(m, eps, "GR") / tc(m, eps, "NZA")) ** (2.0 / 3.0)) / m for m in grid]
    cg2 = [math.log((tc(m, eps, "GR") / (tN03 * (0.296 / m) ** 1.5)) ** (2.0 / 3.0)) / m for m in grid]
    out["grid_mu"] = grid.tolist()
    out["grid_c_same_mu"] = cg1
    out["grid_c_scaled"] = cg2
    with open(os.path.join(a.out, "c_sph.json"), "w") as f:
        json.dump(out, f, indent=1)
    # measured c (periodic_threshold JOURNAL: A2 2026-11-28 08:14 PST lines 1539-1547; brackets)
    meas = [(0.296, 1.06, 1.57, "S1L (A2)"), (0.148, 1.38, 1.54, "S1L-h (A2H)"), (0.0741, 1.45, 1.78, "S1L-q (A2Q)")]
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, ax = plt.subplots(figsize=(5.2, 3.6))
    ax.plot(grid, cg1, color="C0", label="spherical, GR data vs Newton (same amplitude)")
    ax.plot(grid, cg2, color="C1", ls="--", label="spherical, GR vs Newton at 0.296 scaled")
    ax.axhline(c_an, color="0.5", lw=0.8, ls=":", label=f"first order, analytic: {c_an:.3f}")
    for mu, lo, hi, lab in meas:
        ax.errorbar([mu], [(lo + hi) / 2], yerr=[[(lo + hi) / 2 - lo], [hi - (lo + hi) / 2]], fmt="o", color="k",
                    capsize=3)
        ax.annotate(lab, (mu, hi), textcoords="offset points", xytext=(4, 4), fontsize=7)
    ax.set_xscale("log")
    ax.set_xlabel(r"$\zeta_{\max}=\mu$")
    ax.set_ylabel(r"$c=\ln(a_{\rm GR}/a_{\rm N})/\zeta_{\max}$")
    ax.set_ylim(0.0, 2.2)
    ax.legend(frameon=False, fontsize=7, loc="lower left")
    ax.set_title(r"central shell, $\epsilon_i=%.2g$; triaxial measurements (black)" % eps, fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_c_sph.png"), dpi=150)
    fig.savefig(os.path.join(a.out, "fig_c_sph.pdf"))
    print(json.dumps({k: v for k, v in out.items() if not k.startswith("grid")}, indent=1))


if __name__ == "__main__":
    main()
