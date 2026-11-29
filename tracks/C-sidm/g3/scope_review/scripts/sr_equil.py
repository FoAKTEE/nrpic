#!/usr/bin/env python3
"""Reviewer's own static Einstein-Vlasov solver for the truncated Maxwell-Boltzmann family
f = A (exp((1 - eps/xi)/b) - 1) for 1 <= eps < xi (xi(r) = E0 exp(-nu(r)), the local cut-off of
the energy per unit rest mass), and static collision estimates for the G3 Knudsen scan.

Written from the definitions only (not from models/, equilibria/ or gravothermal/ of the track).
Units G = c = m = 1. One-parameter family per b (scale invariance removes A): label xi_c.

Outputs (in --out): sr_equil.json, fig_sr_equil.{pdf,png}.
  R2: E_b = 1 - M/M0 against Z(0) = xi_c/sqrt(1 - 2M/R) - 1, its first maximum, R/M, and
      K = 1/(rho_0c H_c M) with H_c = sqrt(v1_c^2/(4 pi rho_0c)), v1^2 = p/rho_0 (collide/SPEC.md:41-48);
      test: b = 1, maximum against y0 = ln xi_c (expected 0.334) and Z(0) at y0 = 0.33403.
  R3: for the models Z(0) = 0.5404, 0.56, 0.60 (b = 0.1): collisions per unit mass per M at
      Kn_c = 1, the fraction of collision products above E0 and above 1, and expected counts.
"""
import argparse
import json
import os
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, *[".."] * 5))
sys.path.insert(0, os.path.join(REPO, "python", "nrpic"))

GL_X, GL_W = np.polynomial.legendre.leggauss(96)
S_NODES = 0.5 * (GL_X + 1.0)
S_W = 0.5 * GL_W


def moments(xi, b):
    """n (rest-frame number density = rest-mass density), rho (energy density), p (pressure)
    of the isotropic distribution with cut-off xi, A = 1. Substitution eps = 1 + (xi-1) s^2."""
    if xi <= 1.0:
        return 0.0, 0.0, 0.0
    d = xi - 1.0
    eps = 1.0 + d * S_NODES ** 2
    g = np.expm1((1.0 - eps / xi) / b)
    pmom = np.sqrt(np.maximum(eps * eps - 1.0, 0.0))
    deps = 2.0 * d * S_NODES  # d eps / ds
    w = S_W * deps
    n = 4 * np.pi * np.sum(w * g * eps * pmom)
    rho = 4 * np.pi * np.sum(w * g * eps * eps * pmom)
    p = 4 * np.pi / 3 * np.sum(w * g * pmom ** 3)
    return n, rho, p


def solve(xi_c, b, rtol=1e-11):
    n_c, rho_c, p_c = moments(xi_c, b)

    def rhs(r, y):
        m, xi, m0 = y
        n, rho, p = moments(xi, b)
        dm = 4 * np.pi * r * r * rho
        dnu = (m + 4 * np.pi * r ** 3 * p) / (r * (r - 2 * m))
        dm0 = 4 * np.pi * r * r * n / np.sqrt(1 - 2 * m / r)
        return [dm, -xi * dnu, dm0]

    def surface(r, y):
        return y[1] - 1.0
    surface.terminal = True
    surface.direction = -1
    r0 = 1e-4 / np.sqrt(rho_c)
    dnu0 = (4 * np.pi / 3) * (rho_c + 3 * p_c) * r0  # dnu/dr ~ (4pi/3)(rho+3p) r
    y0 = [4 * np.pi / 3 * rho_c * r0 ** 3, xi_c * (1 - 0.5 * dnu0 * r0), 4 * np.pi / 3 * n_c * r0 ** 3]
    sol = solve_ivp(rhs, (r0, 1e4 / np.sqrt(rho_c)), y0, events=surface, rtol=rtol, atol=1e-14,
                    method="DOP853", dense_output=True)
    R = sol.t_events[0][0]
    M, _, M0 = sol.y_events[0][0]
    E0 = np.sqrt(1 - 2 * M / R)
    Z0 = xi_c / E0 - 1
    v1sq = p_c / n_c
    H = np.sqrt(v1sq / (4 * np.pi * n_c))
    K = 1.0 / (n_c * H * M)
    return dict(xi_c=xi_c, b=b, R=R, M=M, M0=M0, R_over_M=R / M, Z0=Z0, Eb=1 - M / M0,
                alpha_c=E0 / xi_c, rho0c_M2=n_c * M * M, H_c_over_M=H / M, K=K, E0=E0, sol=sol)


def eb_curve(b, xis):
    out = []
    for x in xis:
        s = solve(x, b)
        out.append((x, s["Z0"], s["Eb"], s["R_over_M"]))
    return np.array(out)


def first_max(b, xis, key):
    """First maximum of E_b along xi_c, refined; returns the solution there."""
    c = eb_curve(b, xis)
    i = int(np.argmax(c[:, 2] > np.roll(c[:, 2], -1)))  # first i with Eb[i] > Eb[i+1]
    lo, hi = xis[max(i - 1, 0)], xis[min(i + 1, len(xis) - 1)]
    r = minimize_scalar(lambda x: -solve(x, b)["Eb"], bounds=(lo, hi), method="bounded",
                        options=dict(xatol=1e-10))
    return solve(r.x, b), c


def xi_at_Z(b, Z, lo, hi):
    return brentq(lambda x: solve(x, b)["Z0"] - Z, lo, hi, xtol=1e-12)


# ---- R3: collisions -------------------------------------------------------------------------
def sample_eps(xi, b, n, rng):
    """Draw eps from the static-frame number distribution g(eps) eps sqrt(eps^2-1) on [1, xi]."""
    grid = 1.0 + (xi - 1.0) * np.linspace(0, 1, 4001) ** 2
    dens = np.expm1((1 - grid / xi) / b) * grid * np.sqrt(np.maximum(grid ** 2 - 1, 0))
    cdf = np.concatenate([[0], np.cumsum(0.5 * (dens[1:] + dens[:-1]) * np.diff(grid))])
    cdf /= cdf[-1]
    return np.interp(rng.random(n), cdf, grid)


def iso(n, rng):
    mu = 2 * rng.random(n) - 1
    ph = 2 * np.pi * rng.random(n)
    s = np.sqrt(1 - mu * mu)
    return np.stack([s * np.cos(ph), s * np.sin(ph), mu], axis=1)


def collide_stats(xi, b, nu_fac, E0, n, rng):
    """Pairs at a point with cut-off xi; nu_fac = exp(nu) there. Returns <v_Mol>,
    and fractions (weighted by v_Mol) of outgoing particles with E = eps' exp(nu) above E0, 1."""
    ea = sample_eps(xi, b, n, rng)
    eb = sample_eps(xi, b, n, rng)
    pa = np.sqrt(ea ** 2 - 1)[:, None] * iso(n, rng)
    pb = np.sqrt(eb ** 2 - 1)[:, None] * iso(n, rng)
    grel = ea * eb - np.sum(pa * pb, axis=1)
    vm = np.sqrt(np.maximum(grel ** 2 - 1, 0)) / (ea * eb)
    Pt = ea + eb
    Pv = pa + pb
    s = Pt ** 2 - np.sum(Pv ** 2, axis=1)
    sq = np.sqrt(s)
    pstar = np.sqrt(np.maximum(s / 4 - 1, 0))
    d = iso(n, rng)
    # outgoing in CM frame: (sqrt(s)/2, pstar d); boost with velocity V = Pv/Pt
    gam = Pt / sq
    V = Pv / Pt[:, None]
    vd = np.sum(V * d, axis=1)
    e1 = gam * (sq / 2 + pstar * vd)
    e2 = gam * (sq / 2 - pstar * vd)
    w = vm
    out = {}
    for name, thr in (("above_E0", E0), ("above_1", 1.0)):
        f1 = (e1 * nu_fac > thr)
        f2 = (e2 * nu_fac > thr)
        out[name] = float(np.sum(w * (f1 + f2)) / (2 * np.sum(w)))
    out["v_mol"] = float(np.mean(vm))
    out["check_energy"] = float(np.max(np.abs(e1 + e2 - Pt) / Pt))
    return out


def collision_profile(model, b, rng, nr=40, npair=40000):
    sol = model["sol"]
    M, R, E0, K = model["M"], model["R"], model["E0"], model["K"]
    rs = np.linspace(0, R, nr + 1)[1:] - 0.5 * R / nr
    rows = []
    for r in rs:
        m, xi, _ = sol.sol(r)
        if xi <= 1.0:
            continue
        n, rho, p = moments(xi, b)
        nu_fac = E0 / xi
        cs = collide_stats(xi, b, nu_fac, E0, npair, rng)
        rows.append(dict(r=r, m=m, xi=xi, n=n, nu_fac=nu_fac, dV=4 * np.pi * r * r / np.sqrt(1 - 2 * m / r) * (R / nr), **cs))
    # units M = 1: lengths / M, densities * M^2; sigma_m = K/Kn in M = 1 units -> rate per M
    # rate per particle (coordinate time, M units) = rho0 sigma_m v_Mol alpha
    rho_units = M * M
    tot_mass = sum(rw["n"] * rw["dV"] for rw in rows)
    C1 = sum(rw["n"] * rw["dV"] * (rw["n"] * rho_units) * K * rw["v_mol"] * rw["nu_fac"] for rw in rows) / tot_mass
    U1 = sum(rw["n"] * rw["dV"] * (rw["n"] * rho_units) * K * rw["v_mol"] * rw["nu_fac"] * rw["above_1"] for rw in rows) / tot_mass
    T1 = sum(rw["n"] * rw["dV"] * (rw["n"] * rho_units) * K * rw["v_mol"] * rw["nu_fac"] * rw["above_E0"] for rw in rows) / tot_mass
    c = rows[0]
    return dict(rows=[{k: v for k, v in rw.items()} for rw in rows],
                coll_per_particle_per_M_Kn1=C1, unbound_per_mass_per_M_Kn1=U1,
                above_E0_per_mass_per_M_Kn1=T1,
                central=dict(rate_per_M_Kn1=c["n"] * rho_units * K * c["v_mol"] * c["nu_fac"],
                             v_mol=c["v_mol"], above_E0=c["above_E0"], above_1=c["above_1"],
                             check_energy=c["check_energy"]),
                t_dyn_c=1.0 / np.sqrt(4 * np.pi * model["rho0c_M2"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    # R2.0: b = 1 test
    xis1 = np.exp(np.linspace(0.20, 0.50, 61))
    m1, c1 = first_max(1.0, xis1, "y0")
    x_k = np.exp(0.33403)
    s_k = solve(x_k, 1.0)
    res["b1"] = dict(y0_max=float(np.log(m1["xi_c"])), Z0_max=m1["Z0"], Eb_max=m1["Eb"],
                     RM_max=m1["R_over_M"], K_max=m1["K"], Z0_at_y0_0p33403=s_k["Z0"],
                     Eb_at_y0_0p33403=s_k["Eb"], RM_at_y0_0p33403=s_k["R_over_M"])
    # R2.1: b = 0.1
    xis = 1.0 / (1.0 - 0.1 * np.linspace(2.6, 4.0, 71))  # w0 = (1 - 1/xi)/b from 2.6 to 4.0
    m01, c01 = first_max(0.1, xis, "Z0")
    res["b01_max"] = dict(xi_c=m01["xi_c"], w0=(1 - 1 / m01["xi_c"]) / 0.1, Z0=m01["Z0"], Eb=m01["Eb"],
                          R_over_M=m01["R_over_M"], K=m01["K"], alpha_c=m01["alpha_c"],
                          H_c_over_M=m01["H_c_over_M"], rho0c_M2=m01["rho0c_M2"])
    members = {}
    for Z in (0.52, 0.54041, 0.56, 0.58, 0.60, 0.63482):
        x = xi_at_Z(0.1, Z, xis[0], xis[-1])
        s = solve(x, 0.1)
        members[f"{Z}"] = dict(xi_c=x, w0=(1 - 1 / x) / 0.1, Z0=s["Z0"], Eb=s["Eb"], dEb_from_max=m01["Eb"] - s["Eb"],
                               R_over_M=s["R_over_M"], K=s["K"], alpha_c=s["alpha_c"], H_c_over_M=s["H_c_over_M"])
    res["b01_members"] = members
    res["b01_curve"] = c01.tolist()
    res["b1_curve"] = c1.tolist()
    # R3: collisions for 0.5404, 0.56, 0.60 at Kn = 1 (scale 1/Kn)
    rng = np.random.default_rng(20261129)
    res["collisions"] = {}
    for Z in (0.54041, 0.56, 0.60):
        x = members[f"{Z}"]["xi_c"]
        s = solve(x, 0.1)
        # sigma_m is fixed by the model at the E_b maximum in the scope (K = 142.6 for all members)
        s_fix = dict(s)
        s_fix["K"] = m01["K"]
        cp = collision_profile(s_fix, 0.1, rng)
        res["collisions"][f"{Z}"] = {k: v for k, v in cp.items() if k != "rows"}
        res["collisions"][f"{Z}"]["profile"] = [dict(r=rw["r"] / s["M"], v_mol=rw["v_mol"], above_E0=rw["above_E0"],
                                                     above_1=rw["above_1"], n_M2=rw["n"] * s["M"] ** 2)
                                                for rw in cp["rows"]]
    # expected counts at N = 1e6 for (0, t_H] and the z of a one per cent shortfall
    tH = {"0.6": 233.0, "0.56": 600.0}
    res["counts"] = {}
    for Z, t in tH.items():
        C1 = res["collisions"][Z]["coll_per_particle_per_M_Kn1"]
        for Kn in (10.0, 1.0, 0.3):
            ncoll = 1e6 * C1 / Kn * t / 2
            res["counts"][f"{Z}_Kn{Kn}"] = dict(window=t, expected_collisions=ncoll,
                                                coll_per_particle=C1 / Kn * t,
                                                z_one_percent_short=-0.01 * np.sqrt(ncoll),
                                                unbound_mass_fraction=res["collisions"][Z]["unbound_per_mass_per_M_Kn1"] / Kn * (t + (100 if Z == "0.6" else 0)),
                                                above_E0_mass_fraction=res["collisions"][Z]["above_E0_per_mass_per_M_Kn1"] / Kn * (t + (100 if Z == "0.6" else 0)))
    with open(os.path.join(a.out, "sr_equil.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=float)
    printable = {k: v for k, v in res.items() if not k.endswith("curve")}
    for k in printable:
        if k == "collisions":
            for z, v in printable[k].items():
                print("collisions", z, {kk: vv for kk, vv in v.items() if kk != "profile"})
        else:
            print(k, json.dumps(printable[k], default=float))
    figure(res, a.out)


def figure(res, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(8, 3.0))
    fig.subplots_adjust(left=0.085, right=0.985, bottom=0.17, top=0.95, wspace=0.42)
    ax = axs[0]
    c = np.array(res["b01_curve"])
    ax.plot(c[:, 1], 1e3 * c[:, 2], color=fs.PAL["blue"], label="own solver, b = 0.1")
    fates = {"0.52": ("stable", fs.PAL["green"]), "0.54041": ("control holds", fs.PAL["blue"]),
             "0.56": ("stable to 600 M", fs.PAL["orange"]), "0.6": ("collapse", fs.PAL["red"])}
    for z, (lab, col) in fates.items():
        mm = res["b01_members"][z]
        ax.plot(mm["Z0"], 1e3 * mm["Eb"], "o", color=col, ms=5, label=f"{float(z):.2f}: {lab}")
    ax.axvline(res["b01_max"]["Z0"], **fs.MASK_LINE)
    ax.set_xlim(0.46, 0.66)
    ax.set_ylim(34.6, 35.25)
    ax.set_xlabel("Z(0)")
    ax.set_ylabel(r"$10^3\,E_b = 10^3(1-M/M_0)$")
    ax.legend(loc="lower center", fontsize=7)
    ax = axs[1]
    for z, col in (("0.54041", fs.PAL["blue"]), ("0.56", fs.PAL["orange"]), ("0.6", fs.PAL["red"])):
        pr = res["collisions"][z]["profile"]
        r = np.array([p["r"] for p in pr])
        ax.semilogy(r, [p["n_M2"] * res["b01_max"]["K"] * p["v_mol"] for p in pr], color=col, label=f"Z(0) = {float(z):.2f}")
    ax.set_xlabel("areal r / M")
    ax.set_ylabel(r"collisions per particle per M, Kn$_c$=1")
    ax.set_xlim(0, 22)
    ax.legend(loc="upper right", fontsize=8)
    ax = axs[2]
    for z, col in (("0.56", fs.PAL["orange"]), ("0.6", fs.PAL["red"])):
        pr = res["collisions"][z]["profile"]
        r = np.array([p["r"] for p in pr])
        ax.semilogy(r, np.maximum([p["above_E0"] for p in pr], 1e-7), color=col, label=f"{float(z):.2f}: E > E0")
        ax.semilogy(r, np.maximum([p["above_1"] for p in pr], 1e-7), "--", color=col, label=f"{float(z):.2f}: E > 1")
    ax.set_xlabel("areal r / M")
    ax.set_ylabel("fraction of collision products")
    ax.set_xlim(0, 22)
    ax.set_ylim(1e-7, 1)
    ax.legend(loc="lower right", fontsize=7)
    fs.save(fig, os.path.join(out, "fig_sr_equil"))


if __name__ == "__main__":
    main()
