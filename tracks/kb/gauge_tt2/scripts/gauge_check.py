#!/usr/bin/env python3
"""Run G of kb/gauge_tt2: an independent check of equation (9.1) of core's
`tracks/core/interfaces/kick_second_order.md` (branch core/kick-order2), section 9.

    python3 gauge_check.py --out DIR [--n 16]

Part A (exact coordinate change, no Lie-derivative rule used).  A synchronous metric
    ds^2 = -dt^2 + a^2(t) (delta_ij + eps X1_ij) dx^i dx^j,  X1 = -2 psi delta + 2 d_i d_j E + h_ij
with plane-wave fields (integer wave vectors on the 2 pi torus, polynomial time
dependence, a(t) not a power law) is rewritten in new coordinates y defined by
    x = y + eps xi(y) + eps^2 w(y),   xi = (T, d_i L), T = -a^2 dE/dt, L = -E,
by the tensor transformation law g~_mn(y) = J^a_m J^b_n g_ab(x(y)), expanded to eps^2.
Checks: (A1) the first-order part is the Poisson gauge with Psi = psi + H a^2 E', Phi =
-(a^2 E')'; (A2) the TT part (exact projector per Fourier mode) of the eps^2 spatial part
over a^2 equals the right-hand side of (9.1); (A3) it does not depend on w (three
choices); (A4) the same quantity in the exponential (conformal, unit-determinant) form of
Domenech-Sasaki 2012.14016 L254-262 / Domenech-Pi-Wang 2512.15704 L236-240 extended by
the scalar x tensor and tensor x tensor terms; (A5) E and E' from gt1 and At1 = -(1/2)
d_t gt1 as core's section 9 says.

Part C (radiation era, literature).  With the synchronous-gauge transfer functions of
Inomata-Terada 1912.00785 (L178-179 as printed and corrected, L307, L313-317), the E'E'
term of (9.1) in their normalisation (h = 2X, h_k = (4/k^2) int e_ij q_i q_j zeta zeta I)
is compared with their gauge difference L191; the terms of (9.1) that contain E itself
are evaluated for the residual-gauge choice D1 = 0 (theirs) and for the choice that makes
E decay inside the horizon (Lu et al. 2006.03450 L611-640, Domenech-Sasaki L456-466).

Nothing under kb-data is read or executed; all inputs are written in this file.
"""
import argparse
import json
import os
import sys
import time

import numpy as np
import sympy as sp
from scipy import integrate, special

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle  # noqa: E402

# ----------------------------------------------------------------------------- part A
t, X, Y, Z = sp.symbols("t x y z", real=True)
CO = (t, X, Y, Z)


def wave(k):
    return k[0] * X + k[1] * Y + k[2] * Z


def build_fields():
    R = sp.Rational
    a = sp.exp(R(3, 10) * t) * (1 + t ** 2 / 7)
    k1, k2, k3, k4, k5 = (1, 0, 1), (0, 2, -1), (1, -1, 1), (1, 2, 2), (2, -1, 2)
    E = (R(3, 10) + t / 5 - t ** 2 / 20) * sp.cos(wave(k1)) \
        + (R(1, 5) - t / 7) * sp.sin(wave(k2) + R(2, 5))
    psi = (R(1, 4) - t / 9) * sp.cos(wave(k1) + R(1, 3)) + (R(1, 6) + t ** 2 / 11) * sp.sin(wave(k3))
    # transverse-traceless polarisations with rational components (|k| = 3)
    e4, b4 = sp.Matrix([2, 1, -2]) / 3, sp.Matrix([-2, 2, -1]) / 3
    e5, b5 = sp.Matrix([2, 2, -1]) / 3, sp.Matrix([-1, 2, 2]) / 3
    ep4, ex4 = e4 * e4.T - b4 * b4.T, e4 * b4.T + b4 * e4.T
    ep5 = e5 * e5.T - b5 * b5.T
    h = (R(2, 5) + t / 3) * sp.cos(wave(k4)) * ep4 \
        + (R(1, 3) - t ** 2 / 13) * sp.sin(wave(k4) + R(1, 2)) * ex4 \
        + (R(1, 4) + t / 6) * sp.cos(wave(k5) - R(1, 5)) * ep5
    return a, E, psi, h


def tt_project(F):
    """F: (3,3,N,N,N) real field on the 2 pi torus. Exact TT projector per integer mode."""
    N = F.shape[-1]
    Fk = np.fft.fftn(F, axes=(2, 3, 4))
    kk = np.fft.fftfreq(N, d=1.0 / N)
    KX, KY, KZ = np.meshgrid(kk, kk, kk, indexing="ij")
    K = np.stack([KX, KY, KZ])
    K2 = np.sum(K * K, axis=0)
    K2s = np.where(K2 == 0, 1.0, K2)
    P = np.eye(3)[:, :, None, None, None] - K[:, None] * K[None, :] / K2s
    PF = np.einsum("ik...,kj...->ij...", P, Fk)
    PFP = np.einsum("ik...,kj...->ij...", PF, P)
    trPF = np.einsum("ii...->...", PF)
    TT = PFP - 0.5 * P * trPF
    TT[:, :, K2 == 0] = 0.0
    return np.real(np.fft.ifftn(TT, axes=(2, 3, 4)))


def fourier_inv_lap2_dd(F):
    """lap^-2 d_i d_j F_ij on the torus (zero mode set to zero)."""
    N = F.shape[-1]
    Fk = np.fft.fftn(F, axes=(2, 3, 4))
    kk = np.fft.fftfreq(N, d=1.0 / N)
    KX, KY, KZ = np.meshgrid(kk, kk, kk, indexing="ij")
    K = np.stack([KX, KY, KZ])
    K2 = np.sum(K * K, axis=0)
    num = -np.einsum("i...,j...,ij...->...", K, K, Fk)
    out = np.where(K2 == 0, 0.0, num / np.where(K2 == 0, 1.0, K2 ** 2))
    return np.real(np.fft.ifftn(out))


def part_a(n, tvals):
    a, E, psi, h = build_fields()
    H = sp.diff(a, t) / a
    Edot = sp.diff(E, t)
    xi = [-a ** 2 * Edot] + [-sp.diff(E, c) for c in (X, Y, Z)]
    X1 = sp.zeros(3, 3)
    for i in range(3):
        for j in range(3):
            X1[i, j] = 2 * sp.diff(E, CO[1 + i], CO[1 + j]) + h[i, j] - (2 * psi if i == j else 0)
    h1 = sp.zeros(4, 4)                      # delta g (first order), synchronous
    for i in range(3):
        for j in range(3):
            h1[1 + i, 1 + j] = a ** 2 * X1[i, j]
    g0 = sp.diag(-1, a ** 2, a ** 2, a ** 2)
    g0d, g0dd = sp.diff(g0, t), sp.diff(g0, t, 2)
    # second-order generators: exponential map (1/2) xi.d xi, zero, and xi.d xi
    xdx = [sum(xi[nu] * sp.diff(xi[al], CO[nu]) for nu in range(4)) for al in range(4)]
    wsets = {"exp": [c / 2 for c in xdx], "zero": [0, 0, 0, 0], "full": xdx}
    # (9.1) right-hand side, core's convention: A_(i B_j) = (A_i B_j + A_j B_i)/2
    rhs = sp.zeros(3, 3)
    for i in range(3):
        for j in range(3):
            di, dj = CO[1 + i], CO[1 + j]
            s = a ** 2 * sp.diff(Edot, di) * sp.diff(Edot, dj)
            s += -2 * (sp.diff(psi, di) * sp.diff(E, dj) + sp.diff(psi, dj) * sp.diff(E, di))
            s += -sum(sp.diff(E, di, CO[1 + k]) * sp.diff(E, dj, CO[1 + k]) for k in range(3))
            s += -Edot * sp.diff(a ** 2 * h[i, j], t)
            s += -sum(sp.diff(E, CO[1 + k]) * sp.diff(h[i, j], CO[1 + k]) for k in range(3))
            s += -sum(h[k, i] * sp.diff(E, dj, CO[1 + k]) + h[k, j] * sp.diff(E, di, CO[1 + k])
                      for k in range(3))
            rhs[i, j] = s
    # Domenech-Sasaki exponential form, extended (scalar x tensor, tensor x tensor)
    Ep = Edot  # cosmic time; a^2 Edot_i Edot_j = E'_i E'_j in conformal time
    dsx = sp.zeros(3, 3)
    for i in range(3):
        for j in range(3):
            di, dj = CO[1 + i], CO[1 + j]
            s = a ** 2 * sp.diff(Ep, di) * sp.diff(Ep, dj)
            s += sum(sp.diff(E, di, CO[1 + k]) * sp.diff(E, dj, CO[1 + k]) for k in range(3))
            s += -2 * psi * h[i, j] - Ep * sp.diff(a ** 2 * h[i, j], t)
            s += -sum(sp.diff(E, CO[1 + k]) * sp.diff(h[i, j], CO[1 + k]) for k in range(3))
            s += sp.Rational(1, 2) * sum(h[i, k] * h[k, j] for k in range(3))
            dsx[i, j] = s
    Phi = -sp.diff(a ** 2 * Edot, t)
    Psi = psi + H * a ** 2 * Edot
    gt1 = sp.zeros(3, 3)
    for i in range(3):
        for j in range(3):
            gt1[i, j] = X1[i, j] - (sp.trace(X1) / 3 if i == j else 0)
    At1 = -sp.diff(gt1, t) / 2

    ax = np.arange(n) * 2 * np.pi / n
    GX, GY, GZ = np.meshgrid(ax, ax, ax, indexing="ij")
    res = {}
    for tv in tvals:
        def ev(expr):
            f = sp.lambdify(CO, expr, "numpy")
            v = f(tv, GX, GY, GZ)
            return np.broadcast_to(np.asarray(v, dtype=float), GX.shape).copy()
        av = float(a.subs(t, tv))
        G0 = np.array([[float(g0[m, q].subs(t, tv)) for q in range(4)] for m in range(4)])
        G0d = np.array([[float(g0d[m, q].subs(t, tv)) for q in range(4)] for m in range(4)])
        G0dd = np.array([[float(g0dd[m, q].subs(t, tv)) for q in range(4)] for m in range(4)])
        XI = np.array([ev(c) for c in xi])                                   # (4,N,N,N)
        A = np.array([[ev(sp.diff(xi[al], CO[mu])) for mu in range(4)] for al in range(4)])
        H1 = np.array([[ev(h1[m, q]) for q in range(4)] for m in range(4)])
        dH1 = np.array([[[ev(sp.diff(h1[m, q], CO[l])) for q in range(4)] for m in range(4)]
                        for l in range(4)])                                   # (l,m,q,...)
        G0f = G0[:, :, None, None, None] * np.ones_like(GX)
        G1 = XI[0] * G0d[:, :, None, None, None] + H1
        first = np.einsum("am...,an...->mn...", A, G0f) + np.einsum("an...,ma...->mn...", A, G0f) + G1
        out = {"t": tv, "a": av}
        # A1: Poisson gauge at first order
        PhiV, PsiV = ev(Phi), ev(Psi)
        hV = np.array([[ev(h[i, j]) for j in range(3)] for i in range(3)])
        e0i = max(np.abs(first[0, i]).max() for i in range(1, 4))
        e00 = np.abs(first[0, 0] + 2 * PhiV).max()
        sp1 = first[1:, 1:] / av ** 2 - hV + 2 * PsiV * np.eye(3)[:, :, None, None, None]
        out["A1_max_g0i"] = float(e0i)
        out["A1_max_g00_plus_2Phi"] = float(e00)
        out["A1_max_spatial_residual"] = float(np.abs(sp1).max())
        out["A1_scale"] = float(max(np.abs(PhiV).max(), np.abs(PsiV).max(), np.abs(hV).max()))
        rhsV = np.array([[ev(rhs[i, j]) for j in range(3)] for i in range(3)])
        TTrhs = tt_project(rhsV)
        TTw = {}
        for name, w in wsets.items():
            W = np.array([ev(c) for c in w])
            B = np.array([[ev(sp.diff(w[al], CO[mu])) if w[al] != 0 else np.zeros_like(GX)
                           for mu in range(4)] for al in range(4)])
            G2 = W[0] * G0d[:, :, None, None, None] + 0.5 * XI[0] ** 2 * G0dd[:, :, None, None, None] \
                + np.einsum("l...,lmq...->mq...", XI, dH1)
            sec = (np.einsum("am...,an...->mn...", B, G0f) + np.einsum("an...,ma...->mn...", B, G0f)
                   + np.einsum("am...,ab...,bn...->mn...", A, G0f, A)
                   + np.einsum("am...,an...->mn...", A, G1) + np.einsum("an...,ma...->mn...", A, G1) + G2)
            TTw[name] = tt_project(sec[1:, 1:] / av ** 2)
        sc = np.abs(TTrhs).max()
        out["A2_rel_err_exp"] = float(np.abs(TTw["exp"] - TTrhs).max() / sc)
        out["A2_scale"] = float(sc)
        out["A3_rel_diff_zero_vs_exp"] = float(np.abs(TTw["zero"] - TTw["exp"]).max() / sc)
        out["A3_rel_diff_full_vs_exp"] = float(np.abs(TTw["full"] - TTw["exp"]).max() / sc)
        # A2b: drop single terms of (9.1) -> how large is each (sensitivity of the test)
        # A4: exponential (conformal) form
        X1V = np.array([[ev(X1[i, j]) for j in range(3)] for i in range(3)])
        trA = np.einsum("ii...->...", X1V)
        trA2 = np.einsum("ik...,ki...->...", X1V, X1V)
        I3 = np.eye(3)[:, :, None, None, None]
        m1 = X1V - trA / 3 * I3
        m2 = -trA / 3 * X1V + (trA2 / 6 + trA ** 2 / 18) * I3
        lngt2 = m2 - 0.5 * np.einsum("ik...,kj...->ij...", m1, m1)
        dsV = np.array([[ev(dsx[i, j]) for j in range(3)] for i in range(3)])
        TTds = tt_project(lngt2) + tt_project(dsV)
        out["A4_rel_err_exponential_form"] = float(np.abs(TTds - TTw["exp"]).max() / sc)
        # item 1 of section 9: TT[gamma2/a^2] = TT[gt2] + TT[c1 gt1], c1 = -chi1/chi_b = trA/3
        item1 = tt_project(m2) + tt_project((trA / 3) * m1)
        out["A4_item1_residual"] = float(np.abs(item1).max() / sc)
        # A5: E and E' from gt1 and At1
        gt1V = np.array([[ev(gt1[i, j]) for j in range(3)] for i in range(3)])
        At1V = np.array([[ev(At1[i, j]) for j in range(3)] for i in range(3)])
        Erec = 0.75 * fourier_inv_lap2_dd(gt1V)
        Edrec = -1.5 * fourier_inv_lap2_dd(At1V)
        EV, EdV = ev(E), ev(Edot)
        EV0, EdV0 = EV - EV.mean(), EdV - EdV.mean()
        out["A5_rel_err_E"] = float(np.abs(Erec - EV0).max() / np.abs(EV0).max())
        out["A5_rel_err_Edot"] = float(np.abs(Edrec - EdV0).max() / np.abs(EdV0).max())
        # per-term sizes (to show every term of (9.1) is exercised)
        terms = {}
        names = ["EdEd", "psiE", "EE", "Ed_h", "dE_dh", "h_ddE"]
        for nm in names:
            T_ = sp.zeros(3, 3)
            for i in range(3):
                for j in range(3):
                    di, dj = CO[1 + i], CO[1 + j]
                    if nm == "EdEd":
                        T_[i, j] = a ** 2 * sp.diff(Edot, di) * sp.diff(Edot, dj)
                    elif nm == "psiE":
                        T_[i, j] = -2 * (sp.diff(psi, di) * sp.diff(E, dj) + sp.diff(psi, dj) * sp.diff(E, di))
                    elif nm == "EE":
                        T_[i, j] = -sum(sp.diff(E, di, CO[1 + k]) * sp.diff(E, dj, CO[1 + k]) for k in range(3))
                    elif nm == "Ed_h":
                        T_[i, j] = -Edot * sp.diff(a ** 2 * h[i, j], t)
                    elif nm == "dE_dh":
                        T_[i, j] = -sum(sp.diff(E, CO[1 + k]) * sp.diff(h[i, j], CO[1 + k]) for k in range(3))
                    else:
                        T_[i, j] = -sum(h[k, i] * sp.diff(E, dj, CO[1 + k]) + h[k, j] * sp.diff(E, di, CO[1 + k])
                                        for k in range(3))
            TV = tt_project(np.array([[ev(T_[i, j]) for j in range(3)] for i in range(3)]))
            terms[nm] = float(np.abs(TV).max() / sc)
        out["A2_term_sizes_rel"] = terms
        # a control that must fail: (9.1) with the psi-E term halved
        bad = TTrhs - 0.5 * tt_project(np.array([[ev(-2 * (sp.diff(psi, CO[1 + i]) * sp.diff(E, CO[1 + j])
                                                              + sp.diff(psi, CO[1 + j]) * sp.diff(E, CO[1 + i])))
                                                   for j in range(3)] for i in range(3)]))
        out["A2_control_psiE_halved_rel_err"] = float(np.abs(TTw["exp"] - bad).max() / sc)
        out["_slices"] = {"transform": TTw["exp"][0, 1, :, :, 0].tolist(),
                          "rhs": TTrhs[0, 1, :, :, 0].tolist()}
        res[f"t={tv}"] = out
    return res


# ----------------------------------------------------------------------------- part C
S3 = np.sqrt(3.0)


def Tsig_corr(s):
    return (-3 * S3 * s + 9 * np.sin(s / S3)) / s ** 2


def Tsig_printed(s):
    return (-3 * S3 + 9 * np.sin(s / S3)) / s ** 2


def Tpsi(s):
    return (9 - 9 * np.cos(s / S3)) / s ** 2


def part_c():
    """Units: zeta = 1, q = 1 for the single-mode checks (Psi0 = -2/3)."""
    out = {}
    Psi0 = -2.0 / 3.0

    def Psi(eta, q=1.0):
        y = q * eta / S3
        return Psi0 * 3 * (np.sin(y) - y * np.cos(y)) / y ** 3

    etas = np.array([0.05, 0.3, 1.0, 3.0, 10.0, 40.0])
    sig_num, psi_num = [], []
    for e in etas:
        I, _ = integrate.quad(lambda eb: eb * Psi(eb), 0.0, e, limit=400, epsabs=1e-14, epsrel=1e-12)
        s = -I / e                                    # D1 = 0, a ~ eta
        sig_num.append(s)
        psi_num.append(Psi(e) - s / e)
    sig_num, psi_num = np.array(sig_num), np.array(psi_num)
    sig_corr = Psi0 * S3 * Tsig_corr(etas)            # sigma = -(2/3) zeta (sqrt3/k) T_sigma
    sig_print = Psi0 * S3 * Tsig_printed(etas)
    psi_it = Psi0 * Tpsi(etas)
    out["C1_sigma_rel_err_corrected"] = float(np.max(np.abs(sig_num - sig_corr) / np.abs(sig_num)))
    out["C1_sigma_rel_err_printed"] = float(np.max(np.abs(sig_num - sig_print) / np.abs(sig_num)))
    out["C1_psi_rel_err"] = float(np.max(np.abs(psi_num - psi_it) / np.abs(psi_num)))
    # sync-gauge equation of I-T L307: sigma' = -(psi + 2 H sigma), H = 1/eta
    e = np.linspace(0.2, 30, 400)
    sc = Psi0 * S3 * Tsig_corr(e)
    dsc = np.gradient(sc, e, edge_order=2)
    resid = dsc + (Psi0 * Tpsi(e) + 2 * sc / e)
    out["C1_L307_residual_corrected"] = float(np.max(np.abs(resid[5:-5])) / np.max(np.abs(dsc)))
    sp_ = Psi0 * S3 * Tsig_printed(e)
    dsp = np.gradient(sp_, e, edge_order=2)
    out["C1_L307_residual_printed"] = float(np.max(np.abs((dsp + Psi0 * Tpsi(e) + 2 * sp_ / e)[5:-5]))
                                            / np.max(np.abs(dsc)))
    # C2: E'E' term of (9.1) vs I-T L191, h = 2X:  dI = (k^2/2) sigma_q sigma_p / (zeta zeta)
    grid = []
    for (u, v) in [(1.0, 1.0), (1.0, 0.01), (1.3, 0.5), (0.6, 0.9), (2.5, 2.0)]:
        x = np.logspace(-2, 4, 400)
        dI_ss = (2.0 / (3.0 * u * v)) * Tsig_corr(v * x) * Tsig_corr(u * x)
        dcal_ss = x * dI_ss
        it = 18.0 / (u * u * v * v * x) * (1 - S3 / (u * x) * np.sin(u * x / S3)) \
            * (1 - S3 / (v * x) * np.sin(v * x / S3))
        grid.append({"u": u, "v": v,
                     "max_rel_err": float(np.max(np.abs(dcal_ss - it) / np.abs(it)))})
    out["C2_EdEd_vs_IT_L191"] = grid
    # small-x limit: I-T L224-226 give (2/9 - 1/6) x^2 = x^2/18 for I^N - I^TT
    xs = 1e-3
    out["C2_small_x_dI_over_x2"] = float((2.0 / 3.0) * Tsig_corr(xs) ** 2 / xs ** 2)
    return out


def E_terms(u, v, x, gauge):
    """x * dI of the E-containing terms of (9.1) in I-T normalisation, zeta = 1, k = 1.
    gauge = 'D1=0' (superhorizon-regular, I-T) or 'fixed' (sigma, E decaying inside)."""
    Psi0 = -2.0 / 3.0

    def fields(q):
        eta = x
        y = q * eta / S3
        Psi = Psi0 * 3 * (np.sin(y) - y * np.cos(y)) / y ** 3
        if gauge == "D1=0":
            sig = -Psi0 * 9.0 / (q * q * eta) * (1 - np.sin(y) / y)
            E = -Psi0 * 9.0 / (q * q) * (np.log(y) + np.sin(y) / y - special.sici(y)[1] - 1 + np.euler_gamma)
        else:
            sig = Psi0 * 9.0 / (q * q * eta) * np.sin(y) / y
            E = -Psi0 * 9.0 / (q * q) * (np.sin(y) / y - special.sici(y)[1])
        psi = Psi - sig / eta
        return sig, E, psi

    sq, Eq, pq = fields(v)
    sp_, Ep, pp = fields(u)
    qp = (1 - u * u - v * v) / 2.0
    dI_E = 0.5 * (qp * Eq * Ep - 2 * (pq * Ep + Eq * pp))
    dI_ss = 0.5 * sq * sp_
    return x * dI_E, x * dI_ss


def kt_asym(u, v):
    """sqrt of lim overline{(x I)^2}, Kohri-Terada / Inomata-Terada L200-201."""
    s = u * u + v * v - 3
    lg = np.log(abs((3 - (u + v) ** 2) / (3 - (u - v) ** 2)))
    val = 0.5 * (3 * s / (4 * u ** 3 * v ** 3)) ** 2 * ((-4 * u * v + s * lg) ** 2
                                                        + np.pi ** 2 * s ** 2 * (u + v > S3))
    return np.sqrt(val)


def figure(resA, resC, path):
    figstyle.use_style()
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.9))
    fig.subplots_adjust(left=0.06, right=0.985, bottom=0.15, top=0.9, wspace=0.32)
    # left: slice of the TT field from the coordinate change vs (9.1)
    key = sorted(resA)[0]
    tr = np.array(resA[key]["_slices"]["transform"])
    rh = np.array(resA[key]["_slices"]["rhs"])
    ax = axs[0]
    ax.plot(rh.ravel(), tr.ravel(), "o", ms=2.5, color=figstyle.PAL["red"], alpha=0.6,
            label="cells of one slice")
    lim = np.abs(rh).max() * 1.1
    ax.plot([-lim, lim], [-lim, lim], ls="--", color="k", lw=1.0, label="equality")
    ax.set_xlabel("TT[(9.1) right-hand side]$_{xy}$")
    ax.set_ylabel("TT[$g_2$ after the coordinate change]$_{xy}/a^2$")
    ax.set_title(f"Coordinate change vs (9.1), {key}")
    ax.legend(loc="upper left")
    # middle: E'E' term vs I-T L191
    ax = axs[1]
    x = np.logspace(-1, 4, 600)
    for (u, v), col in [((1.0, 1.0), figstyle.PAL["blue"]), ((1.0, 0.01), figstyle.PAL["green"])]:
        it = 18.0 / (u * u * v * v * x) * (1 - S3 / (u * x) * np.sin(u * x / S3)) \
            * (1 - S3 / (v * x) * np.sin(v * x / S3))
        ss = x * (2.0 / (3.0 * u * v)) * Tsig_corr(v * x) * Tsig_corr(u * x)
        ax.loglog(x, np.abs(it), color=col, lw=2.5, alpha=0.5, label=f"I-T L191, u={u}, v={v}")
        ax.loglog(x, np.abs(ss), "--", color=col, lw=1.2, label="E'E' term of (9.1)")
    ax.set_xlabel("$x = k\\eta$")
    ax.set_ylabel("$|\\mathcal{I}^N - \\mathcal{I}^{TT}|$")
    ax.set_title("Radiation era: gauge difference")
    ax.legend(loc="lower left", fontsize=8)
    # right: E-terms for the two residual-gauge choices, against the GW level
    ax = axs[2]
    x = np.logspace(-0.5, 4, 600)
    u, v = 1.0, 1.0
    eD, sD = E_terms(u, v, x, "D1=0")
    eF, sF = E_terms(u, v, x, "fixed")
    ax.loglog(x, np.abs(sD), color=figstyle.PAL["blue"], label="E'E' term, D1 = 0")
    ax.loglog(x, np.abs(eD), color=figstyle.PAL["red"], label="E-terms, D1 = 0 (I-T choice)")
    ax.loglog(x, np.abs(eF + sF), color=figstyle.PAL["green"], label="all terms, E decaying inside")
    ax.axhline(kt_asym(u, v), color="k", lw=1.0, ls="--", label="GW level (KT, late time)")
    ax.set_xlabel("$x = k\\eta$")
    ax.set_ylabel("$|x\\,\\Delta I|$ (u = v = 1)")
    ax.set_title("Synchronous gauge: terms with E")
    ax.legend(loc="upper left", fontsize=8)
    figstyle.save(fig, path)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--n", type=int, default=16)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    t0 = time.time()
    resA = part_a(a.n, [0.4, 1.3])
    resC = part_c()
    for (u, v) in [(1.0, 1.0), (1.3, 0.5)]:
        x = np.array([10.0, 100.0, 1000.0, 1e4])
        eD, sD = E_terms(u, v, x, "D1=0")
        eF, sF = E_terms(u, v, x, "fixed")
        resC[f"C3_u{u}_v{v}"] = {"x": x.tolist(), "Eterms_D1eq0": eD.tolist(), "EdEd_D1eq0": sD.tolist(),
                                 "all_fixed": (eF + sF).tolist(), "GW_level": float(kt_asym(u, v))}
    figure(resA, resC, os.path.join(a.out, "fig_gauge_check"))
    for k in resA:
        resA[k].pop("_slices", None)
    out = {"part_A": resA, "part_C": resC, "wall_s": time.time() - t0, "n": a.n}
    with open(os.path.join(a.out, "gauge_check.json"), "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
