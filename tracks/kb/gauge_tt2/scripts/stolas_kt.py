#!/usr/bin/env python3
"""Run S of kb/gauge_tt2: Track E's two open questions.

    python3 stolas_kt.py --out DIR

(D1) The lattice of STOLAS (arXiv:2405.10692v2) for Starobinsky's linear potential in
units of the kink mode k0: parameters from draft_JCAP.tex L745 (H0, A_+, A_-, phi_i,
pi_i), lattice N_L = 64 (L370, L639, L746), coarse-graining sigma = 0.1 with a sharp
window (L300, L310-311, L639), noise shells |n - n_sigma(N)| <= 1/2 (L448-451),
n_sigma = sigma a(N) H L / 2 pi with a(0) H L = 2 pi (L518).  Derived here: the e-fold
N0 of the kink (phi0 = 0 assumed, tested against the published peak n* = 4.47, L758),
the lattice range in k/k0, and the linear one-point variance of zeta summed over the
lattice modes (each mode P(k)/(4 pi |n|^3), from L595 and L599-605) for several cuts,
against the published sigma_zeta = 0.095 (L760).

(D2) The normalisation of the review arXiv:2109.01398v2 against Kohri-Terada
(1804.08577): the review's averaged RD kernel (template_review.tex L679-688, b = 0,
c_s^2 = 1/3, Ferrers P, Q and Olver's calligraphic Q of L1980-2000) divided by the
Kohri-Terada one (1804.08577 L300-301) on a (u, v) grid; the review's P_h (L527, factor 8,
P_Phi) and Omega (L227, 1/12) against KT's (L154, 1/24; L207-209, factor 4) give the
integrand ratio 4 (I_rev^2 / I_KT^2) (P_Phi / P_R)^2; with the review's conversion
P_Phi = (2/3)^2 P_R (L739) it must be 1.  The tail formulas L1012 (IR) and L1017-1028
(UV) are then compared with KT Omega for the broken power law (n_IR = 4, n_UV = 2,
L1003-1008) times 81/16 and times 1.

KT kernel and integrator are those of run R (tracks/kb/future_work/scripts/future_refs.py,
verified there to 7e-14 against the delta-peak closed form).
"""
import argparse
import json
import math
import os
import sys
import time

import numpy as np
from scipy import optimize, special

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "future_work", "scripts"))
import figstyle  # noqa: E402
import future_refs as fr  # noqa: E402


def stolas_lattice(out):
    H0 = 1e-5
    Ap = math.sqrt(9 * H0 ** 6 / (4 * math.pi ** 2 * 8.5e-10))
    V0 = 3 * H0 ** 2
    phi_i, pi_i = 1.93e-2, -5.45e-7
    dphidN_sr = -Ap / V0
    dphidN_ic = pi_i / H0
    N0 = (phi_i - 0.0) / abs(dphidN_sr)            # phi0 = 0 [assumption tested below]
    n0 = math.exp(N0)                              # n of k0 = a(N0) H with a(0) H L = 2 pi
    P = fr.starobinsky()
    kk = np.linspace(0.5, 10, 200001)
    kpk = kk[np.argmax(P(kk))]
    res = optimize.minimize_scalar(lambda k: -P(k), bracket=(kpk - 0.01, kpk, kpk + 0.01))
    kpeak = float(res.x)
    # dip
    kd = np.logspace(-3, 0, 200001)
    kdip = float(kd[np.argmin(P(kd))])
    out["A_plus"] = Ap
    out["dphidN_slowroll"] = dphidN_sr
    out["dphidN_initial"] = dphidN_ic
    out["N0_kink_if_phi0_0"] = N0
    out["n0"] = n0
    out["kpeak_over_k0"] = kpeak
    out["Ppeak"] = float(P(kpeak))
    out["kdip_over_k0"] = kdip
    out["n_star_predicted"] = kpeak * n0
    out["n_star_published"] = 4.47
    NL = 64
    out["k_over_k0_n1"] = 1.0 / n0
    out["k_over_k0_axisNyquist"] = (NL / 2) / n0
    out["k_over_k0_corner"] = (NL / 2) * math.sqrt(3) / n0
    sigma = 0.1
    out["N_first_shell_n0.5"] = math.log(0.5 / sigma)
    out["N_shell_n32"] = math.log(32 / sigma)
    out["N_shell_corner"] = math.log(32 * math.sqrt(3) / sigma)
    out["comoving_box_in_k0_units"] = "L = 2 pi n0 / k0"
    # lattice sum of the linear variance: modes ntilde in {-31..32}^3 \ 0
    nt = np.arange(-NL // 2 + 1, NL // 2 + 1)
    NX, NY, NZ = np.meshgrid(nt, nt, nt, indexing="ij")
    nn = np.sqrt(NX ** 2 + NY ** 2 + NZ ** 2).ravel()
    nn = nn[nn > 0]
    w = P(nn / n0) / (4 * math.pi * nn ** 3)
    cuts = {}
    for nmax in [8, 16, 24, 30, 31, 32, 33, 40, 48, 55.5]:
        cuts[str(nmax)] = float(math.sqrt(np.sum(w[nn <= nmax])))
    out["sigma_lin_lattice_by_nmax"] = cuts
    order = np.argsort(nn)
    cum = np.sqrt(np.cumsum(w[order]))
    i95 = int(np.searchsorted(cum, 0.095))
    out["nmax_reaching_0.095"] = float(nn[order][min(i95, len(nn) - 1)])
    # continuum integral over ln k from n = 1
    lk = np.linspace(np.log(1.0 / n0), np.log(60 / n0), 20001)
    Pk = P(np.exp(lk))
    cumc = np.sqrt(np.concatenate([[0], np.cumsum(0.5 * (Pk[1:] + Pk[:-1]) * np.diff(lk))]))
    j = int(np.searchsorted(cumc, 0.095))
    out["continuum_kmax_over_k0_for_0.095_from_n1"] = float(np.exp(lk[min(j, len(lk) - 1)]))
    out["continuum_sigma_n1_to_n32"] = float(np.interp(np.log(32 / n0), lk, cumc))
    return out, (nn[order], cum, n0, P)


# ----------------------------------------------------------------------------- review
S3 = math.sqrt(3.0)


def ferrersP0(y):
    return np.ones_like(y)


def ferrersP2(y):
    return 0.5 * (3 * y * y - 1)


def ferrersQ0(y):
    return 0.5 * np.log((1 + y) / (1 - y))


def ferrersQ2(y):
    return ferrersP2(y) * ferrersQ0(y) - 1.5 * y


def olverQ(nu, x):
    """Olver's Q_nu(x) = Q_nu(x)/Gamma(nu+1) for x > 1, mu = 0 (DLMF 14.3.10)."""
    Q0 = 0.5 * np.log((x + 1) / (x - 1))
    if nu == 0:
        return Q0
    Q2 = ferrersP2(x) * Q0 - 1.5 * x
    return Q2 / special.gamma(3)


def review_I2x2(u, v):
    """x^2 * overline{I^2} of the review, b = 0, c_s^2 = 1/3 (L679-688)."""
    b, cs2 = 0.0, 1.0 / 3.0
    y = 1 - (1 - cs2 * (u - v) ** 2) / (2 * cs2 * u * v)
    pref = 4 ** (2 * b) * special.gamma(b + 1.5) ** 4 * ((2 * b + 3) / (b + 2)) ** 2 / (2 * cs2 ** 2 * u * u * v * v)
    c = (b + 2) / (b + 1)
    on = math.sqrt(cs2) * (u + v) > 1
    term = np.where(on,
                    (ferrersP0(y) + c * ferrersP2(y)) ** 2
                    + 4 / math.pi ** 2 * (ferrersQ0(np.clip(y, -0.999999999, 0.999999999))
                                          + c * ferrersQ2(np.clip(y, -0.999999999, 0.999999999))) ** 2,
                    4 / math.pi ** 2 * (olverQ(0, np.maximum(-y, 1 + 1e-12))
                                        + 2 * c * olverQ(2, np.maximum(-y, 1 + 1e-12))) ** 2)
    return pref * term


def kt_I2x2(u, v):
    s = u * u + v * v - 3
    lg = np.log(np.abs((3 - (u + v) ** 2) / (3 - (u - v) ** 2)))
    return 0.5 * (3 * s / (4 * u ** 3 * v ** 3)) ** 2 * ((-4 * u * v + s * lg) ** 2
                                                         + math.pi ** 2 * s ** 2 * (u + v > S3))


def review_check(out):
    rng = np.random.default_rng(59)
    v = rng.uniform(0.05, 5.0, 4000)
    u = np.abs(1 - v) + rng.uniform(0.001, 0.999, 4000) * (2 * np.minimum(1, v))
    ok = np.abs(u + v - S3) > 1e-3
    r = review_I2x2(u[ok], v[ok]) / kt_I2x2(u[ok], v[ok])
    out["kernel_ratio_review_over_KT_min"] = float(r.min())
    out["kernel_ratio_review_over_KT_max"] = float(r.max())
    out["kernel_ratio_expected_81_64"] = 81 / 64
    # integrand ratio of Omega: [ (1/12) * 8 * I_rev^2 P_Phi^2 ] / [ (1/24) * 4 * I_KT^2 P_R^2 ]
    out["omega_ratio_if_PPhi_eq_PR"] = 4 * 81 / 64
    out["omega_ratio_with_L739_conversion"] = 4 * 81 / 64 * (4 / 9) ** 2
    # broken power law of L1003-1008, n_IR = 4, n_UV = 2 (as run R)
    nir, nuv = 4.0, 2.0
    Pb = fr.bpl(1.0, nir, nuv)
    kir = np.array([1e-3, 3e-3, 1e-2, 3e-2])
    kuv = np.array([5.0, 10.0, 30.0, 100.0])
    om_ir = fr.omega_numeric(Pb, kir)
    om_uv = fr.omega_numeric(Pb, kuv)
    ir_formula = 12 * (1 / (2 * nir - 3) + 1 / (2 * nuv + 3)) * kir ** 3 * np.log(kir) ** 2
    F = 41 + 16 * nuv ** 2 / math.sqrt(16 - nuv ** 2)
    uv_formula = F / 12 * kuv ** (-2 * nuv)
    out["bpl_k_IR"] = kir.tolist()
    out["bpl_KT_over_reviewIR"] = (om_ir / ir_formula).tolist()
    out["bpl_KT_x_81_16_over_reviewIR"] = (om_ir * 81 / 16 / ir_formula).tolist()
    out["bpl_k_UV"] = kuv.tolist()
    out["bpl_KT_over_reviewUV"] = (om_uv / uv_formula).tolist()
    out["bpl_KT_x_81_16_over_reviewUV"] = (om_uv * 81 / 16 / uv_formula).tolist()
    # F(n_UV) recomputed: F = 8 int (uv)^n I_rev^2 x^2 ... = 12 * Omega_rev / k^{-2n} with P_Phi = P_R
    out["F_fit_nUV2"] = F
    out["F_from_KT_x_81_16"] = float(np.mean(om_uv[-2:] * 81 / 16 * 12 / kuv[-2:] ** (-2 * nuv)))
    # exact F(n_UV) in KT normalisation with P_R: F_KT = 12 Omega_KT k^{2n} at large k
    Fs = {}
    for n in [0.5, 1.0, 2.0, 3.0]:
        Pn = fr.bpl(1.0, 4.0, n)
        kk = np.array([30.0, 100.0])
        om = fr.omega_numeric(Pn, kk)
        Fk = 12 * om * kk ** (2 * n)
        Ffit = 41 + 16 * n * n / math.sqrt(16 - n * n)
        Fs[str(n)] = {"F_KT_PR_k30": float(Fk[0]), "F_KT_PR_k100": float(Fk[1]), "F_fit": Ffit,
                      "fit_over_KT": float(Ffit / Fk[1])}
    out["F_table"] = Fs
    out["F_KT_n0_limit_12x0.8222"] = 12 * 0.82224356
    # IR leading coefficient: Omega_KT / [k^3 ln^2 k (1/(2nIR-3) + 1/(2nUV+3))]; derived limit 16/5
    kir2 = np.array([1e-2, 1e-3, 1e-4])
    om2 = fr.omega_numeric(Pb, kir2, tmax=4.0e5)
    coef = om2 / (kir2 ** 3 * np.log(kir2) ** 2 * (1 / (2 * nir - 3) + 1 / (2 * nuv + 3)))
    out["IR_coef_KT_k"] = kir2.tolist()
    out["IR_coef_KT"] = coef.tolist()
    out["IR_coef_leading_derived"] = 16 / 5
    out["IR_coef_review_L1012"] = 12.0
    return out, (kir, om_ir, ir_formula, kuv, om_uv, uv_formula, u[ok], v[ok], r)


def figure(lat, rev, path):
    figstyle.use_style()
    import matplotlib.pyplot as plt
    nn, cum, n0, P = lat
    kir, om_ir, ir_f, kuv, om_uv, uv_f, u, v, r = rev
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.9))
    fig.subplots_adjust(left=0.06, right=0.985, bottom=0.15, top=0.9, wspace=0.3)
    ax = axs[0]
    k = np.logspace(-2, 2, 2000)
    ax.loglog(k, P(k), color=figstyle.PAL["blue"], label="exact linear $P_\\zeta$ (L748-754)")
    ax.axvspan(1 / n0, 32 / n0, color=figstyle.PAL["red"], alpha=0.12,
               label="STOLAS lattice, |n| = 1..32")
    ax.axvline(32 * math.sqrt(3) / n0, color=figstyle.PAL["red"], lw=1.0, ls=":", label="cube corner")
    ax.axvline(4.47 / n0, color="k", lw=1.0, ls="--", label="published peak n* = 4.47")
    ax.set_xlabel("$k/k_0$")
    ax.set_ylabel("$\\mathcal{P}_\\zeta$")
    ax.set_title("Starobinsky linear: STOLAS range")
    ax.legend(loc="lower right", fontsize=8)
    ax = axs[1]
    ax.plot(nn, cum, color=figstyle.PAL["red"], label="linear lattice sum, $|n| \\leq n_{max}$")
    ax.axhline(0.095, color="k", ls="--", lw=1.0, label="published $\\sigma_\\zeta$ = 0.095")
    ax.axvline(32, color="grey", lw=1.0, alpha=0.6, label="axis Nyquist")
    ax.set_xlabel("$n_{max}$")
    ax.set_ylabel("$\\sigma_{\\zeta,\\rm lin}$")
    ax.set_title("One-point variance on the 64$^3$ lattice")
    ax.legend(loc="lower right", fontsize=8)
    ax = axs[2]
    ax.loglog(kir, om_ir, "o-", color=figstyle.PAL["blue"], label="KT, broken power law")
    ax.loglog(kir, ir_f, "s--", color=figstyle.PAL["red"], label="review IR tail (L1012)")
    ax.loglog(kir, ir_f * 16 / 81, "s:", color=figstyle.PAL["green"], label="review IR tail x 16/81")
    ax.loglog(kuv, om_uv, "o-", color=figstyle.PAL["blue"])
    ax.loglog(kuv, uv_f, "s--", color=figstyle.PAL["red"], label="review UV tail (L1017)")
    ax.loglog(kuv, uv_f * 16 / 81, "s:", color=figstyle.PAL["green"])
    ax.set_xlabel("$k/k_p$")
    ax.set_ylabel("$\\Omega_{GW}/A^2$")
    ax.set_title("Review tails vs Kohri-Terada")
    ax.legend(loc="lower center", fontsize=8)
    figstyle.save(fig, path)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    o1, lat = stolas_lattice({})
    o2, rev = review_check({})
    figure(lat, rev, os.path.join(a.out, "fig_stolas_kt"))
    out = {"stolas": o1, "review": o2, "wall_s": time.time() - t0}
    with open(os.path.join(a.out, "stolas_kt.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
