#!/usr/bin/env python3
"""Phase B benchmark profiles: the zeta(r) the generator takes, the compaction of each, the start of each
source, and a check on generated initial data (bench/JOURNAL.md entries 1 and 2).

    python3 profiles.py OUT [--n 96] [--workers 8]

Conventions (roadmap sections 06, 07): metric a^2 e^{2 zeta} delta_ij on the initial slice, r the
conformally flat coordinate; areal coordinate rbar = r e^{zeta}; radiation f = 2/3;
C = f [1 - (1 + r zeta')^2] = f K(rbar) rbar^2 (comoving compaction, = 2 dM/R of Musco and Escriva);
C_l = -2 f r zeta' (linear compaction). r_m: radius of the maximum of C (and of C_l).

Benchmarks:
  G   zeta = mu exp(-r^2/r_m^2), r the conformally flat coordinate (Ning et al. 2512.21151, 2608.13206):
      mu_c = 0.79579 +- 1e-5 (1D).
  Q1  Escriva 1907.13065: Kbar(rbar) = exp[-(rbar/rbar_m)^(2q)/q], q = 1, in the areal coordinate of
      ds^2 = a^2 [drbar^2/(1 - K rbar^2) + rbar^2 dOmega^2]; C(rbar) = f K rbar^2 = delta_m x^2 exp(1 - x^2),
      x = rbar/rbar_m; delta_c = C(r_m) = 0.49774 +- 2e-5. Mapped to zeta by collapse/qfamily.py.

Writes OUT/profiles.json and OUT/profiles.txt (and the q = 1 zeta table at delta_c, OUT/q1_dc_zeta.txt).
"""
import argparse
import json
import os
import sys

import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import minimize_scalar
from scipy.special import spherical_jn

HERE = os.path.dirname(os.path.abspath(__file__))
PBH = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(PBH, "collapse"))
import qfamily as qf          # noqa: E402
import radiation_id as rid    # noqa: E402

F = 2.0 / 3.0
MU_C = 0.79579                # Ning et al., 1D Misner-Sharp, 2512.21151
DC_Q1 = 0.49774               # Escriva 1907.13065, q = 1
# start of each source, eps = 1/(a_i H_i r_m) with the r_m of the source's own coordinate
EPS = {
    "ning_1d": dict(eps=0.1, coord="conformally flat r (r_m = 10 r_H)"),
    "ning_3d": dict(eps=1.0 / (50.0 * np.sqrt(6.0) / 10.0), coord="conformally flat r (H_i = 50, r_m = sqrt(6)/10)"),
    "escriva": dict(eps=0.1, coord="areal rbar (rbar_m = 10 R_H(t_0), a_0 = 1)"),
}


def gaussian(mu):
    s = 2.0 * mu / np.e                       # -r zeta' at r_m
    C = F * (1.0 - (1.0 - s) ** 2)
    Cl = 2.0 * F * s
    q = 1.0 / ((1.0 - 3.0 * Cl / 8.0) * (1.0 - 3.0 * Cl / 4.0))   # q_l = 1 for a Gaussian zeta
    zm = mu / np.e
    return dict(mu=mu, rzp_at_rm=-s, C_rm=C, Cl_rm=Cl, q_l=1.0, q=q, zeta0=mu, zeta_rm=zm,
                rbar_m_over_r_m=float(np.exp(zm)), mass_norm_factor_e2zeta=float(np.exp(2.0 * zm)),
                type2_mu=np.e / 2.0)


def q_profile(q, dm):
    """zeta(r) of the family at C_m = dm and the checks of its compaction against Escriva's form."""
    t = qf.table(q, dm)
    r, z = t["r"], t["zeta"]
    spl = CubicSpline(r, z)
    neg = lambda x: -F * (1.0 - (1.0 + x * spl(x, 1)) ** 2)   # C from zeta by differentiation
    res = minimize_scalar(neg, bounds=(0.5, 1.5), method="bounded", options=dict(xatol=1e-12))
    rmax, cmax = float(res.x), float(-res.fun)
    zm = float(spl(1.0))
    rbm = float(np.exp(zm))                   # rbar_m / r_m
    rr = np.linspace(1e-3, 4.0, 40001)
    zp = spl(rr, 1)
    Cn = F * (1.0 - (1.0 + rr * zp) ** 2)
    x = rr * np.exp(spl(rr)) / rbm
    Cesc = dm * x ** 2 * np.exp((1.0 - x ** (2.0 * q)) / q)
    K = Cn / (F * (rr * np.exp(spl(rr))) ** 2)              # K(rbar) in units 1/r_m^2
    K0 = dm * np.exp(1.0 / q) / (F * rbm ** 2)
    Cl = 2.0 * F * (-(1.0 + rr * zp) + 1.0)
    Clm = (4.0 / 3.0) * (1.0 - np.sqrt(1.0 - 1.5 * dm))
    # shape parameter in the zeta coordinate, eq. (qzeta) of section 06
    h = 1e-3
    c2 = (-neg(1.0 + h) - 2.0 * (-neg(1.0)) + (-neg(1.0 - h))) / h ** 2
    qz = -c2 / (4.0 * cmax * (1.0 - 1.5 * cmax))
    return dict(q=q, delta_m=dm, r_of_Cmax_over_r_m=rmax, Cmax_from_zeta=cmax,
                Cmax_minus_delta_m=cmax - dm,
                max_abs_C_from_zeta_minus_escriva_x_in_0_to_4=float(np.max(np.abs(Cn - Cesc))),
                max_abs_K_over_K0_minus_exp=float(np.max(np.abs(K / K0 - np.exp(-x ** (2.0 * q) / q)))),
                Cl_rm=Clm, Cl_rm_check=float(np.interp(1.0, rr, Cl)), zeta0=float(z[0]), zeta_rm=zm,
                rbar_m_over_r_m=rbm, mass_norm_factor_e2zeta=float(np.exp(2.0 * zm)),
                q_from_zeta_coordinate=float(qz)), spl, t


def radial_ft(zfun, kk, rmax=8.0, n=16001):
    r = np.linspace(0.0, rmax, n)
    zr = zfun(r) * r * r
    out = np.empty_like(kk)
    for i, k in enumerate(kk):
        out[i] = 4.0 * np.pi * np.trapezoid(zr * spherical_jn(0, k * r), r)
    return out


def spectrum(zfun):
    """Content of the profile by wave number, lengths in units of r_m. w_rho = k^4 zt(k): the weight of each k
    in the linear central density; w_C = k^3 zt(k) j1(k): in C_l(r_m)."""
    kk = np.linspace(1e-4, 30.0, 6001)
    zt = radial_ft(zfun, kk)
    wr = kk ** 4 * zt
    wc = kk ** 3 * zt * spherical_jn(1, kk)
    out = {}
    for name, w in (("central_density", wr), ("C_l_at_r_m", wc)):
        a = np.abs(w)
        cum = np.cumsum(a)
        cum /= cum[-1]
        tot = np.trapezoid(w, kk)
        out[name] = dict(k_peak=float(kk[np.argmax(a)]),
                         k_50=float(kk[np.searchsorted(cum, 0.5)]),
                         k_99=float(kk[np.searchsorted(cum, 0.99)]),
                         k_999=float(kk[np.searchsorted(cum, 0.999)]),
                         k_at_1e_3_of_peak=float(kk[np.where(a > 1e-3 * a.max())[0][-1]]),
                         mean_k2=float(np.trapezoid(w * kk ** 2, kk) / tot),
                         mean_k4=float(np.trapezoid(w * kk ** 4, kk) / tot))
    return out


def start_errors(sp, eps_rm):
    """Section 07, (AB) and (Dx): decaying mode (2/15) x^2 and growing-mode density error (17/1080) x^4,
    averaged with the central-density weight, and x at k_999, for eps = 1/(a_i H_i r_m)."""
    s = sp["central_density"]
    return dict(eps_zeta_coordinate=eps_rm, x_peak=s["k_peak"] * eps_rm, x_999=s["k_999"] * eps_rm,
                decaying_share=(2.0 / 15.0) * s["mean_k2"] * eps_rm ** 2,
                density_error=(17.0 / 1080.0) * s["mean_k4"] * eps_rm ** 4)


def check3d(zr_fun, n, L, r_m, H, workers, cexpect):
    """Lay zeta (peak at a mesh point), make the data of the generator, and read C(r_m) on the slice two
    ways: geometric, f (1 - Gamma^2) with Gamma = dR/dl along the x axis (R = x sqrt(g_yy)); and from the
    density, C(r_m) = 3 f delta_CMC (H R_m)^2 (section 06, (delta3) with (comcmc))."""
    zeta = np.zeros((n, n, n))
    x1 = (np.arange(n) - n // 2) * (L / n)
    for a in (-1, 0, 1):
        for b in (-1, 0, 1):
            for c in (-1, 0, 1):
                rr = np.sqrt((x1[:, None, None] - a * L) ** 2 + (x1[None, :, None] - b * L) ** 2
                             + (x1[None, None, :] - c * L) ** 2)
                m = rr < 6.0 * r_m
                zeta[m] += zr_fun(rr[m] / r_m)
    d = rid.radiation_id(zeta, L, H, order="full", workers=workers)
    D = rid.Spectral(n, L, workers)
    c = n // 2
    g = d["gamma"]
    gyy = g[1, 1][c:, c, c]
    gxx = g[0, 0][c:, c, c]
    dgyy = D.d(g[1, 1], 0)[c:, c, c]
    x = x1[c:]
    R = x * np.sqrt(gyy)
    dRdx = np.sqrt(gyy) + x * dgyy / (2.0 * np.sqrt(gyy))
    Gam = dRdx / np.sqrt(gxx)
    Cg = F * (1.0 - Gam ** 2)
    i = int(np.argmax(Cg[: n // 4]))
    sp = CubicSpline(x[: n // 4], Cg[: n // 4])
    res = minimize_scalar(lambda v: -sp(v), bounds=(x[max(i - 2, 1)], x[i + 2]), method="bounded")
    xm = float(res.x)
    Cgm = float(-res.fun)
    E = d["E"][c:, c, c]
    rb = d["rho_b"]
    dcmc = CubicSpline(x[: n // 4], E[: n // 4] / rb - 1.0)(xm)
    Rm = float(CubicSpline(x[: n // 4], R[: n // 4])(xm))
    Cd = 3.0 * F * dcmc * (H * Rm) ** 2
    cons = rid.constraints(d)
    return dict(n=n, L=L, r_m=r_m, H=H, eps_zeta_coordinate=1.0 / (H * r_m), x_of_max_over_r_m=xm / r_m,
                C_rm_geometric=Cgm, C_rm_geometric_minus_expected=Cgm - cexpect,
                C_rm_density=float(Cd), C_rm_density_minus_expected=float(Cd - cexpect),
                areal_R_m_over_r_m=Rm / r_m, ham_rel=cons["ham_rel"], mom_rel=cons["mom_rel"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--n", type=int, default=96)
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = dict(sources=EPS)
    # Gaussian
    g = gaussian(MU_C)
    gsp = spectrum(lambda x: MU_C * np.exp(-x * x))
    res["G"] = dict(at_mu_c=g, spectrum=gsp,
                    start={k: start_errors(gsp, v["eps"]) for k, v in EPS.items() if k.startswith("ning")},
                    our_start=start_errors(gsp, 0.1),
                    analytic_ft_check=float(np.max(np.abs(
                        radial_ft(lambda x: np.exp(-x * x), np.array([0.5, 2.0, 5.0]))
                        - np.pi ** 1.5 * np.exp(-np.array([0.5, 2.0, 5.0]) ** 2 / 4.0)))))
    # q = 1
    qd, spl, t = q_profile(1.0, DC_Q1)
    qsp = spectrum(lambda x: np.where(x < t["r"][-1], spl(np.minimum(x, t["r"][-1])), 0.0))
    eps_z = 0.1 * qd["rbar_m_over_r_m"]       # Escriva's eps = 0.1 in rbar_m -> in the zeta-coordinate r_m
    res["Q1"] = dict(at_delta_c=qd, spectrum=qsp, escriva_start_in_zeta_coordinate=eps_z,
                     start=start_errors(qsp, eps_z),
                     hubble_for_r_m_10=1.0 / (0.1 * 10.0 * qd["rbar_m_over_r_m"]))
    # q = 1 at the ends of the bracket of the bisection, for the mapping
    res["Q1_family"] = []
    for dm in (0.46, 0.48, 0.49, 0.50, 0.51, 0.52, 0.54):
        e, _, _ = q_profile(1.0, dm)
        res["Q1_family"].append({k: e[k] for k in ("delta_m", "Cl_rm", "zeta0", "zeta_rm", "rbar_m_over_r_m",
                                                   "Cmax_minus_delta_m")})
    res["G_family"] = [{k: gaussian(m)[k] for k in ("mu", "C_rm", "Cl_rm", "q", "zeta_rm")}
                       for m in (0.75, 0.77, 0.79, 0.79579, 0.80, 0.81, 0.83, 0.85)]
    np.savetxt(os.path.join(a.out, "q1_dc_zeta.txt"), np.c_[t["r"], t["zeta"], t["C"], t["R"]][::20],
               header="q = 1 at delta_m = 0.49774: r/r_m (zeta coordinate), zeta, C, rbar/r_m", fmt="%.12e")
    # generated initial data, r_m = 10 on [-46, 46)^3 (the F6 geometry)
    L, r_m = 92.0, 10.0
    res["check3d"] = []
    for eps in (0.1, 0.05):
        H = 1.0 / (eps * r_m)
        e = check3d(lambda x: MU_C * np.exp(-x * x), a.n, L, r_m, H, a.workers, g["C_rm"])
        e["profile"] = "G"
        res["check3d"].append(e)
        print(json.dumps(e), flush=True)
    for eps_a in (0.1, 0.05):
        H = 1.0 / (eps_a * r_m * qd["rbar_m_over_r_m"])
        e = check3d(lambda x: np.where(x < t["r"][-1], spl(np.minimum(x, t["r"][-1])), 0.0), a.n, L, r_m, H,
                    a.workers, DC_Q1)
        e["profile"] = "Q1"
        e["eps_areal"] = eps_a
        res["check3d"].append(e)
        print(json.dumps(e), flush=True)
    json.dump(res, open(os.path.join(a.out, "profiles.json"), "w"), indent=1, default=float)
    print(json.dumps({k: res[k] for k in ("G", "Q1")}, indent=1, default=float))


if __name__ == "__main__":
    main()
