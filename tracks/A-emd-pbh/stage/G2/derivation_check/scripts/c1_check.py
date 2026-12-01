#!/usr/bin/env python3
"""Independent check of DERIVATION_C.md sections 2-6 (decision 0059 item 4). Written by the checker, not the lead;
does not import or read c_sph.py.

    c1_check.py --out DIR

D1  sympy: first-order coefficient of ln[(t_i + Dtau_GR)/(t_i + Dtau_N)]^(2/3) / mu for the spherical data map
    (GR: rho = 1 + d - 2 Phi, theta/3 = (1 - Phi) - (1/alpha)(d/3)/(1 - d/3), alpha = sqrt(1 + 2 Phi);
     Newton: rho = (1 - d/3)^-3, theta/3 = 1 - (d/3)/(1 - d/3); d = (2/5) mu eps_i^2, Phi = -(3/5) mu),
    units rho_m = 1 (i.e. (8 pi/3) rho_m = H_i^2 = 1), t_i = 2/3.
D2  the cycloid crunch time against a direct integration of Raychaudhuri + continuity along the central worldline.
D3  finite-amplitude c at zeta = 0.0741, 0.148, 0.296 (same-amplitude Newton, and Newton scaled from 0.296 as the
    track measured), with mu = zeta and with mu = zeta / 0.98787 (zeta_max is the value at the cell centre nearest
    the peak, id.json of P0: 0.29636 at mu = 0.3) and the box mean <zeta> = 0.005768 mu removed from Phi.
D4  measured c of DERIVATION_C.md section 1 from its own table.
Writes c1_check.json and fig_c1_check.{pdf,png}.
"""
import argparse
import json
import os
import sys

import numpy as np
import sympy as sp
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle  # noqa: E402

TI = 2.0 / 3.0
TH = (2.0 / 3.0) * 6.0 ** 1.5


# ---------------------------------------------------------------------------------------------------- data maps
def central_gr(mu, eps_i=1.0, zbar=0.0):
    d = 0.4 * mu * eps_i ** 2
    phi = -0.6 * (mu - zbar)
    rho = 1.0 + d - 2.0 * phi
    alpha = np.sqrt(1.0 + 2.0 * phi)
    h0 = (1.0 - phi) - (1.0 / alpha) * (d / 3.0) / (1.0 - d / 3.0)
    return rho, h0


def central_newton(mu, eps_i=1.0):
    d = 0.4 * mu * eps_i ** 2
    return (1.0 - d / 3.0) ** -3, 1.0 - (d / 3.0) / (1.0 - d / 3.0)


def crunch_cycloid(rho, h0):
    """Proper time from the slice to the crunch of a closed Friedmann element, (8 pi/3) rho in units of H_i^2."""
    om = rho / h0 ** 2
    e = om - 1.0
    if e <= 0:
        return np.inf
    b = om / (2.0 * h0 * e ** 1.5)
    c0 = 1.0 - 2.0 * e / om
    eta0 = np.arccos(c0)          # expanding slice: eta0 in (0, pi)
    return b * (2.0 * np.pi - eta0 + np.sin(eta0))


def crunch_ode(rho, h0):
    """Raychaudhuri d theta/d tau = -theta^2/3 - 4 pi rho, continuity d rho/d tau = -theta rho; 4 pi rho =
    (3/2) rho in units (8 pi/3) rho_m = 1. Integrated in ln(rho) to the point where rho = 1e12 rho0."""
    # variables: y = (theta, ln rho); stop when ln rho - ln rho0 = ln 1e12
    def f(t, y):
        th, lr = y
        return [-th * th / 3.0 - 1.5 * np.exp(lr), -th]

    def ev(t, y):
        return y[1] - np.log(rho) - np.log(1e12)
    ev.terminal = True
    sol = solve_ivp(f, [0, 1e4], [3.0 * h0, np.log(rho)], events=ev, rtol=1e-12, atol=1e-14, method="DOP853")
    t_ev = sol.t_events[0][0]
    # remaining time from rho = 1e12 rho0 to the crunch: free fall, tau_rem ~ sqrt(1/(6 pi rho)) * (2/3)*... use
    # the exact near-crunch law rho = 1/(6 pi (tau_c - tau)^2) -> tau_rem = 1/sqrt(6 pi rho); here 6 pi rho =
    # (9/4) rho_code (rho_code = (8 pi/3) rho)
    rho_end = rho * 1e12
    return t_ev + 1.0 / np.sqrt(2.25 * rho_end)


# ---------------------------------------------------------------------------------------------------- D1
def d1_symbolic():
    mu, e = sp.symbols("mu eps_i", positive=True)
    d = sp.Rational(2, 5) * mu * e ** 2
    phi = -sp.Rational(3, 5) * mu
    rho_g = 1 + d - 2 * phi
    al = sp.sqrt(1 + 2 * phi)
    h_g = (1 - phi) - (d / 3) / (1 - d / 3) / al
    rho_n = (1 - d / 3) ** -3
    h_n = 1 - (d / 3) / (1 - d / 3)
    om_g, om_n = rho_g / h_g ** 2, rho_n / h_n ** 2
    eps_g = sp.series(om_g - 1, mu, 0, 3).removeO()
    eps_n = sp.series(om_n - 1, mu, 0, 3).removeO()
    # ln Dtau = ln(pi Omega/H0) - (3/2) ln eps + O(eps^(3/2)); the age term and t_i enter at O(mu^(3/2))
    ratio = sp.expand(sp.simplify(eps_g / mu)), sp.expand(sp.simplify(eps_n / mu))
    lnr_eps = sp.series(sp.log(ratio[0] / ratio[1]), mu, 0, 2).removeO()
    ln_lag_t = (sp.series(sp.log(om_g / om_n), mu, 0, 2).removeO()
                - sp.series(sp.log(h_g / h_n), mu, 0, 2).removeO()
                - sp.Rational(3, 2) * lnr_eps)
    c1 = sp.simplify(sp.Rational(2, 3) * sp.expand(ln_lag_t).coeff(mu, 1))
    doc = sp.Rational(18, 25) + sp.Rational(27, 50) / e ** 2 + sp.Rational(4, 25) * e ** 2 - sp.Rational(2, 5)
    return dict(eps_GR_second_order=str(sp.expand(eps_g)), eps_N_second_order=str(sp.expand(eps_n)),
                c1=str(sp.expand(c1)), c1_minus_document=str(sp.simplify(c1 - doc)),
                c1_at_eps1=float(c1.subs(e, 1)))


def c_of(mu, zeta, eps_i=1.0, zbar=0.0, scaled_ref=None):
    tg = TI + crunch_cycloid(*central_gr(mu, eps_i, zbar))
    tn = TI + crunch_cycloid(*central_newton(mu, eps_i))
    if scaled_ref is not None:
        tn = scaled_ref
    return float(np.log((tg / tn) ** (2.0 / 3.0)) / zeta), float(tg), float(tn)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    res["D1"] = d1_symbolic()
    # first order by finite differences of my own numerics
    mu = 1e-4
    cfd = c_of(mu, mu)[0]
    res["D1"]["c1_finite_difference_mu_1e-4"] = cfd
    # D2
    rows = []
    for m in (0.075, 0.15, 0.3):
        for name, f in (("GR", central_gr), ("N", central_newton)):
            r, h = f(m)
            tc, to = crunch_cycloid(r, h), crunch_ode(r, h)
            rows.append(dict(mu=m, theory=name, rho0=r, H0=h, Omega=r / h ** 2, dtau_cycloid=tc, dtau_ode=to,
                             rel=abs(tc - to) / tc))
    res["D2"] = rows
    # D3
    zbar_c = (6 * np.pi) ** 1.5 / 20.0 ** 3      # <zeta>/mu for the profile exp(-r^2/6) in a box of 20
    cell = 0.29636015169420 / 0.3                   # id.json zeta_max / mu (P0, cell centre nearest the peak)
    d3 = []
    for z in (0.0741, 0.148, 0.296):
        rec = dict(zeta=z)
        for tag, m, zb in (("mu=zeta", z, 0.0), ("mu=zeta/cell, box mean", z / cell, z / cell * zbar_c)):
            same = c_of(m, z, zbar=zb)
            ref = c_of(0.296 / (cell if "cell" in tag else 1.0), 0.296, zbar=(0.296 / cell * zbar_c if zb else 0))
            scaled = ref[2] * (0.296 / z) ** 1.5
            sc = c_of(m, z, zbar=zb, scaled_ref=scaled)
            rec[tag] = dict(c_same=same[0], t_GR=same[1], t_N=same[2], lag_a_same=(same[1] / same[2]) ** (2 / 3),
                            c_scaled=sc[0], t_N_scaled=scaled, lag_a_scaled=(sc[1] / sc[2]) ** (2 / 3),
                            dtau_GR_from_slice=same[1] - TI)
        d3.append(rec)
    res["D3"] = d3
    res["D3_document"] = {"0.0741": [0.93, 0.69], "0.148": [0.85, 0.77], "0.296": [0.67, 0.67]}
    # D4: measured c from the table of DERIVATION_C.md section 1
    def cm(tg, tn, z):
        return float(np.log((tg / tn) ** (2 / 3)) / z)
    tab = [("S1L", 0.296, (6.19, 7.21), (3.59, 3.73), 3.62),
           ("S1L-h", 0.148, (13.85, 14.36), None, 10.2),
           ("S1L-q", 0.0741, (34.77, 35.28), (28.7, 29.8), None)]
    d4 = []
    for name, z, gb, nb, nc in tab:
        r = dict(member=name, zeta=z, GR=gb, N_central=nc, N_band=nb)
        if nc is not None:
            r["c_with_N_central"] = [cm(gb[0], nc, z), cm(gb[1], nc, z)]
        if nb is not None:
            r["c_over_N_band"] = [cm(gb[0], nb[1], z), cm(gb[1], nb[0], z)]
        d4.append(r)
    res["D4"] = d4
    res["D4_document"] = {"S1L": [1.06, 1.57], "S1L-h": [1.38, 1.54], "S1L-q": [1.45, 1.78]}
    json.dump(res, open(os.path.join(a.out, "c1_check.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))

    # figure: c(zeta) of the spherical proxy, first-order line, measured brackets
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(figsize=(figstyle.COLUMN_WIDTH * 1.4, 3.2))
    zz = np.linspace(0.005, 0.32, 120)
    same = [c_of(z, z)[0] for z in zz]
    ref296 = c_of(0.296, 0.296)[2]
    scl = [c_of(z, z, scaled_ref=ref296 * (0.296 / z) ** 1.5)[0] for z in zz]
    ax.plot(zz, same, color=figstyle.PAL["blue"], label="proxy, Newton at the same amplitude")
    ax.plot(zz, scl, color=figstyle.PAL["red"], label="proxy, Newton scaled from 0.296")
    ax.axhline(res["D1"]["c1_at_eps1"], **figstyle.GUIDE, label=r"first order $c_1 = 1.02$")
    for r in d4:
        lo, hi = r.get("c_over_N_band", r.get("c_with_N_central"))
        ax.plot([r["zeta"]] * 2, [lo, hi], color="k", lw=3, solid_capstyle="butt")
    ax.plot([], [], color="k", lw=3, label="measured triaxial c (table of section 1)")
    ax.set_xlabel(r"$\zeta_{\max}$")
    ax.set_ylabel(r"$c = \ln(\mathrm{lag}_a)/\zeta_{\max}$")
    ax.set_xlim(0, 0.32)
    ax.set_ylim(0.4, 2.0)
    ax.legend(frameon=False, fontsize=7, loc="upper right")
    fig.tight_layout()
    figstyle.save(fig, os.path.join(a.out, "fig_c1_check"))


if __name__ == "__main__":
    main()
