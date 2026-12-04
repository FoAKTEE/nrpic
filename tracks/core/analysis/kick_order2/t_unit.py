#!/usr/bin/env python3
"""Unit tests of python/nrpic/sf_kick2.py; no run of the code and no dump is read.

    python3 t_unit.py OUTDIR

U1 clone of the constraint diagnostic on an exact Friedmann slice: H = M = 0 to rounding.
U2 second-order expansion: for a synthetic transverse-traceless slice of amplitude e,
   M_a of the clone minus Q_a[H, a] is of third order (it falls by 8 when e is halved),
   its even part of fourth order (16), and the even part of H of the clone equals
   R2 - a_ij a_ij up to fourth order (16).
U3 the correction of a kick (consistent_kick_correction) cancels arbitrary sources: the
   linearised constraint operators applied to it give -J_a (all wave vectors but zero)
   and -J_H; cA is symmetric and trace-free.
U4 the constraint subsystem, symbolically (sympy): the linearised right-hand sides of Z4c
   (z4c_calcrhs.cpp; alpha = 1, beta = 0, damping k1, k2) about a Friedmann background,
   with energy and momentum conservation of the matter, give exactly the four equations
   of ConstraintSystem for one Fourier mode.
U5 the integrator of ConstraintSystem against a closed solution: a transverse mode with
   chi_b = 1, K_b = 0 is the wave equation (M, Lam oscillate with frequency |kappa|).
Writes OUTDIR/unit.json; exit status 1 if a test fails."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))

from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_tensor as st         # noqa: E402
from nrpic import sf_kick2 as k2          # noqa: E402


def synthetic(eps, nroot=16, nmax2=9, seed=7):
    """A slice with a tensor part of amplitude eps: (hh, aa) first-order fields."""
    rg = np.random.default_rng(seed)
    n, _ = sf.mode_set(nmax2)
    m = n.shape[0]
    c = [eps*(rg.normal(size=m) + 1j*rg.normal(size=m)) for _ in range(4)]
    hh = st.synthesise(c[0], c[1], n, nroot)
    aa = st.synthesise(c[2], c[3], n, nroot)
    return hh, aa


def make_slice(hh, aa):
    g = hh.copy()
    for comp in (0, 3, 5):
        g[comp] += 1.0
    gm = k2.full(g)
    det = np.linalg.det(np.moveaxis(gm, (0, 1), (-2, -1)))
    g = g/np.cbrt(det)
    gu = np.moveaxis(np.linalg.inv(np.moveaxis(k2.full(g), (0, 1), (-2, -1))), (-2, -1), (0, 1))
    tr = np.einsum("ab...,ab...->...", gu, k2.full(aa))
    return g, aa - g*tr/3.0


def u1():
    n, h = 12, 0.3
    gt = np.zeros((6, n, n, n))
    for comp in (0, 3, 5):
        gt[comp] = 1.0
    hub = 0.9
    ham, mom, _ = k2.adm_constraints(gt, np.zeros_like(gt), 0.37, -3.0*hub,
                                     3.0*hub*hub/(8.0*np.pi), None, h)
    return dict(H=float(np.abs(ham).max()), M=float(np.abs(mom).max()),
                ok=bool(np.abs(ham).max() < 1e-13 and np.abs(mom).max() < 1e-13))


def u2():
    nroot, length = 16, 2.0*np.pi
    h = length/nroot
    hub, chi = 1.0, 0.8
    out = {}
    res = []
    for eps in (2e-4, 1e-4):
        hh, aa = synthetic(eps, nroot)
        q = k2.momentum_quadratic(hh, aa, h)
        qc = k2.momentum_quadratic(hh, aa, h, form="continuum")
        g, a = make_slice(hh, aa)
        hp, mp, rp = k2.adm_constraints(g, a, chi, -3.0*hub, 3.0*hub*hub/(8.0*np.pi), None, h)
        gn, an = make_slice(-hh, -aa)
        hn, mn, rn = k2.adm_constraints(gn, an, chi, -3.0*hub, 3.0*hub*hub/(8.0*np.pi), None, h)
        res.append(dict(eps=eps, rms_q=float(np.sqrt((q**2).mean())),
                        third=float(np.sqrt(((mp - q)**2).mean())),
                        even_minus_q=float(np.sqrt(((0.5*(mp + mn) - q)**2).mean())),
                        odd=float(np.sqrt(((0.5*(mp - mn))**2).mean())),
                        cont_minus_mesh=float(np.sqrt(((qc - q)**2).mean())),
                        h_even=float(np.sqrt(((0.5*(hp + hn))**2).mean())),
                        h_even_minus=float(np.sqrt(((0.5*(hp + hn) - (0.5*(rp + rn)
                                           - np.einsum("ab...,ab...->...", k2.full(aa),
                                                       k2.full(aa))))**2).mean()))))
    out["rows"] = res
    out["ratio_third"] = res[0]["third"]/res[1]["third"]
    out["rel_even"] = res[0]["even_minus_q"]/res[0]["rms_q"]
    # orders: M - Q third (factor 8 on halving), its even part and the remainder of the
    # even H fourth (factor 16); the first criterion of this test asked for 1e-5 of the
    # even part at eps = 2e-4 and failed at 2.1e-5 (run core-20261202-060705-251159e): the
    # field of 122 modes is larger than eps, the order was right
    out["ratio_even"] = res[0]["even_minus_q"]/res[1]["even_minus_q"]
    out["ratio_h_even"] = res[0]["h_even_minus"]/res[1]["h_even_minus"]
    out["ok"] = bool(7.5 < out["ratio_third"] < 8.5 and 14.0 < out["ratio_even"] < 18.0
                     and 14.0 < out["ratio_h_even"] < 18.0
                     and res[0]["third"]/res[0]["rms_q"] < 1e-2)
    return out


def u3():
    nroot, length = 16, 2.0*np.pi
    h = length/nroot
    rg = np.random.default_rng(3)
    ja = rg.normal(size=(3, nroot, nroot, nroot))
    ja -= ja.mean(axis=(1, 2, 3), keepdims=True)
    # no power on the planes where the first-difference symbol vanishes (Nyquist), where
    # no gradient can cancel a source
    kap = k2.kappa(nroot, h)
    good = np.ones((nroot,)*3, dtype=bool)
    idx = np.arange(nroot)
    for ax in range(3):
        sl = [None, None, None]
        sl[ax] = slice(None)
        good &= (idx != nroot//2)[tuple(sl)]
    for a in range(3):
        ja[a] = np.fft.ifftn(np.where(good, np.fft.fftn(ja[a]), 0.0)).real
    jh = rg.normal(size=(nroot, nroot, nroot))
    k_b = -2.7
    ck, ca = k2.consistent_kick_correction(ja, jh, k_b, h)
    cam = k2.full(ca)
    div = np.stack([sum(k2.d1(cam[a, b], b, h) for b in range(3)) for a in range(3)])
    grad = np.stack([k2.d1(ck, a, h) for a in range(3)])
    res_m = div - (2.0/3.0)*grad + ja
    res_h = (4.0/3.0)*k_b*ck + jh
    tr = cam[0, 0] + cam[1, 1] + cam[2, 2]
    out = dict(res_m=float(np.abs(res_m).max()/np.abs(ja).max()),
               res_h=float(np.abs(res_h).max()/np.abs(jh).max()),
               trace=float(np.abs(tr).max()/np.abs(ca).max()))
    out["ok"] = bool(out["res_m"] < 1e-11 and out["res_h"] < 1e-13 and out["trace"] < 1e-12)
    return out


def u4():
    import sympy as sp
    q = sp.symbols("q1:4", real=True)
    chi, kb, sb, k1, k2s = sp.symbols("chi K S_b kappa1 kappa2", real=True)
    pi = sp.pi
    rho_b = kb**2/(24*pi)                      # background Hamiltonian constraint
    dchi, k, th, drho, ds = sp.symbols("dchi k theta drho dS")
    g = sp.Matrix(3, 3, lambda a, b: sp.Symbol(f"g{min(a, b)}{max(a, b)}"))
    g[2, 2] = -g[0, 0] - g[1, 1]
    am = sp.Matrix(3, 3, lambda a, b: sp.Symbol(f"A{min(a, b)}{max(a, b)}"))
    am[2, 2] = -am[0, 0] - am[1, 1]
    sig = sp.Matrix(3, 3, lambda a, b: sp.Symbol(f"s{min(a, b)}{max(a, b)}"))
    sig[2, 2] = -sig[0, 0] - sig[1, 1]
    gam = sp.Matrix(sp.symbols("G1:4"))
    dsi = sp.Matrix(sp.symbols("dS1:4"))
    qv = sp.Matrix(q)
    q2 = (qv.T*qv)[0]
    iq = sp.I*qv
    dk = k + 2*th
    # linearised right-hand sides (alpha = 1, beta = 0)
    ric = sp.Matrix(3, 3, lambda a, b: sp.Rational(1, 2)*q2*g[a, b]
                    + sp.Rational(1, 2)*(iq[a]*gam[b] + iq[b]*gam[a])
                    + (1/(2*chi))*(-q[a]*q[b]*dchi - (1 if a == b else 0)*q2*dchi))
    rtr = ric.trace()
    rsc = chi*rtr
    d = {}
    d[dchi] = sp.Rational(2, 3)*chi*dk + sp.Rational(2, 3)*kb*dchi
    d[k] = sp.Rational(2, 3)*kb*dk + 4*pi*(ds + drho) + k1*(1 - k2s)*th
    d[th] = sp.Rational(1, 2)*(rsc + sp.Rational(4, 3)*kb*dk - 16*pi*drho) - k1*(2 + k2s)*th
    gtd = sp.Matrix([sum(iq[b]*g[a, b] for b in range(3)) for a in range(3)])
    d_g = -2*am
    d_a = sp.Matrix(3, 3, lambda a, b: chi*(ric[a, b] - sp.Rational(1, 3)*(1 if a == b else 0)*rtr
                                            - 8*pi*sig[a, b]) + kb*am[a, b])
    d_gam = sp.Matrix([-sp.Rational(4, 3)*iq[a]*k - sp.Rational(2, 3)*iq[a]*th - 16*pi*dsi[a]
                       - 2*k1*(gam[a] - gtd[a]) for a in range(3)])
    d_rho = (kb*drho + dk*rho_b + kb*ds/3 + dk*sb/3
             - chi*sum(iq[a]*dsi[a] for a in range(3)))
    d_si = sp.Matrix([kb*dsi[a] - iq[a]*ds/3 - chi*sum(iq[b]*sig[a, b] for b in range(3))
                      for a in range(3)])
    d_chi_b = sp.Rational(2, 3)*kb*chi
    d_kb = kb**2/3 + 4*pi*(sb + rho_b)
    # constraints
    qqg = sum(q[a]*q[b]*g[a, b] for a in range(3) for b in range(3))
    ham = -chi*qqg - 2*q2*dchi + sp.Rational(4, 3)*kb*dk - 16*pi*drho
    mom = sp.Matrix([sum(iq[b]*am[a, b] for b in range(3)) - sp.Rational(2, 3)*iq[a]*dk
                     - 8*pi*dsi[a] for a in range(3)])
    lam = gam - gtd
    # time derivatives by the chain rule
    d_qqg = sum(q[a]*q[b]*d_g[a, b] for a in range(3) for b in range(3))
    d_dk = d[k] + 2*d[th]
    d_ham = (-d_chi_b*qqg - chi*d_qqg - 2*q2*d[dchi] + sp.Rational(4, 3)*d_kb*dk
             + sp.Rational(4, 3)*kb*d_dk - 16*pi*d_rho)
    d_mom = sp.Matrix([sum(iq[b]*d_a[a, b] for b in range(3)) - sp.Rational(2, 3)*iq[a]*d_dk
                       - 8*pi*d_si[a] for a in range(3)])
    d_lam = d_gam - sp.Matrix([sum(iq[b]*d_g[a, b] for b in range(3)) for a in range(3)])
    divm = sum(iq[a]*mom[a] for a in range(3))
    divl = sum(iq[a]*lam[a] for a in range(3))
    dd = k1*(1 + k2s)
    c_ham = -2*chi*divm + 2*kb*ham + sp.Rational(4, 3)*kb*chi*divl - 4*kb*dd*th
    c_mom = sp.Matrix([-sp.Rational(1, 2)*iq[a]*ham + kb*mom[a]
                       + sp.Rational(1, 2)*chi*(-q2*lam[a] - iq[a]*divl) + 2*dd*iq[a]*th
                       for a in range(3)])
    c_th = sp.Rational(1, 2)*ham + sp.Rational(1, 2)*chi*divl - k1*(2 + k2s)*th
    c_lam = sp.Matrix([2*mom[a] + 2*iq[a]*th - 2*k1*lam[a] for a in range(3)])
    r = [sp.simplify(sp.expand(d_ham - c_ham)), sp.simplify(sp.expand(d[th] - c_th))]
    r += [sp.simplify(sp.expand(d_mom[a] - c_mom[a])) for a in range(3)]
    r += [sp.simplify(sp.expand(d_lam[a] - c_lam[a])) for a in range(3)]
    return dict(residuals=[str(x) for x in r], ok=bool(all(x == 0 for x in r)))


def u5():
    nroot, length = 8, 2.0*np.pi
    h = length/nroot
    cs = k2.ConstraintSystem(nroot, h)
    y0 = np.zeros((8, nroot, nroot, nroot), dtype=complex)
    # transverse mode: wave vector along z, Lam along x
    y0[5, 0, 0, 1] = 1.0
    t = np.linspace(0.0, 3.0, 601)
    y = cs.integrate(y0, t, lambda j: (0.0, 1.0), lambda j: None)
    w = abs(cs.kap[2][0, 0, 1])
    exact_lam, exact_m = np.cos(w*t[-1]), -0.5*w*np.sin(w*t[-1])
    out = dict(lam=float(abs(y[5, 0, 0, 1] - exact_lam)), m=float(abs(y[1, 0, 0, 1] - exact_m)),
               omega=float(w))
    out["ok"] = bool(out["lam"] < 1e-9 and out["m"] < 1e-9)
    return out


def main():
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    res = {name: fn() for name, fn in (("U1", u1), ("U2", u2), ("U3", u3), ("U4", u4),
                                       ("U5", u5))}
    with open(os.path.join(outdir, "unit.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    for name, r in res.items():
        print(name, "ok" if r["ok"] else "FAILED",
              {k: v for k, v in r.items() if k not in ("ok", "rows", "residuals")})
    if not all(r["ok"] for r in res.values()):
        print(json.dumps(res, indent=1))
        sys.exit(1)


if __name__ == "__main__":
    main()
