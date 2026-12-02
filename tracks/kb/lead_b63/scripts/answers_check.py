#!/usr/bin/env python3
"""Checks behind the knowledge base's answers to Track E's items 2-5 (kb lead session of batch 63).

    python answers_check.py --out DIR

Four independent parts, each a calculation of our own (no paper code is run or imported; the
paper sources were only read as text):

F  Florio-Shellard (arXiv:2412.19731) units and normalisation: H0, phidot0 and eps from their own
   slow-roll equations with G = 1/m_pl^2; the window width Delta_k = L/30 in mode-index units; the
   lattice standard deviation of one polarisation field under their stated conventions (P_h without
   16 pi, inverse FFT scaled by (2 pi/L)^3, Rayleigh amplitudes with <M^2> = 2P, deterministic phase)
   against the physical Bunch-Davies value, both as an expectation and as one realisation.
T  Two-field spectrum of the PyTransport double-quadratic example (arXiv:1609.00381): slow-roll
   trajectory and delta N spectrum, normalised at the mode leaving at the start.
C  Curvaton f_NL (arXiv:2006.16182 eq. fnl): series solution of the nonlinear sudden-decay relation
   with sympy, and a numerical root-solve check.
A  Artigas et al. (arXiv:2504.05937) anisotropic momentum constraint against the code's At_ij:
   symbolic linear perturbation theory for arbitrary scalar perturbations (A, B, psi, E).

Writes DIR/results.json and DIR/fig_answers.{png,pdf}.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


# ----------------------------------------------------------------------------------------------
# F: Florio-Shellard
# ----------------------------------------------------------------------------------------------
def part_f(rng_seed=12345):
    out = {}
    m, phi0 = 1e-4, 4.0                     # m_pl = 1 (numerical-methods.tex L44)
    # slow roll: 3 H phidot = -m^2 phi; H^2 = (8 pi/3)(phidot^2/2 + m^2 phi^2/2)  (L39-42)
    # -> x = H^2 solves x^2 - (8pi/3)(m^2 phi^2/2) x - (8pi/3) m^4 phi^2/18 = 0
    b = (8 * math.pi / 3) * (m * m * phi0 * phi0 / 2)
    c = (8 * math.pi / 3) * (m ** 4 * phi0 * phi0 / 18)
    x = 0.5 * (b + math.sqrt(b * b + 4 * c))
    H0 = math.sqrt(x)
    phidot0 = -m * m * phi0 / (3 * H0)
    eps_H = 4 * math.pi * phidot0 ** 2 / H0 ** 2            # -Hdot/H^2 with G = 1
    eps_V = 1.0 / (4 * math.pi * phi0 ** 2)                 # (1/16pi)(V'/V)^2
    kin_over_rho = 0.5 * phidot0 ** 2 / (0.5 * phidot0 ** 2 + 0.5 * m * m * phi0 * phi0)
    H0_reduced = m * phi0 / math.sqrt(6.0)                  # if m_pl were the reduced mass
    out["H0"] = H0
    out["phidot0"] = phidot0
    out["eps_H"] = eps_H
    out["eps_V"] = eps_V
    out["kinetic_over_rho"] = kin_over_rho
    out["eps_H_over_3"] = eps_H / 3
    out["H0_if_reduced"] = H0_reduced
    out["paper"] = {"H0": 8.1934e-4, "phidot0": -1.6273e-5, "eps0": 2e-3}

    # box of the horizon-crossing case (results.tex L133-154)
    N, L = 128, 3000.0
    kNyq = math.pi * N / L
    kstar = 0.75 * kNyq
    Dk = L / 30.0
    out["box"] = {"N": N, "L": L, "k_DC_unit": 2 * math.pi / L, "k_DC_sqrt3": math.sqrt(3) * 2 * math.pi / L,
                  "k_Nyq": kNyq, "k_star": kstar, "Delta_k": Dk,
                  "window_index_width": 1.0 / (Dk * 2 * math.pi / L), "n_star": kstar * L / (2 * math.pi),
                  "k_aH_pi_H0": math.pi * H0}

    def P_fs(k):           # numerical-methods.tex L77-81, a = 1, m_pl = 1
        return 1.0 / (2 * k) + H0 * H0 / (2 * k ** 3)

    def W(k):              # numerical-methods.tex L148
        return 0.5 * (1.0 - np.tanh(Dk * (k - kstar)))

    n = np.fft.fftfreq(N, d=1.0 / N)
    nz = np.arange(N // 2 + 1)
    KX, KY, KZ = np.meshgrid(n, n, nz, indexing="ij")
    kk = 2 * math.pi / L * np.sqrt(KX ** 2 + KY ** 2 + KZ ** 2)
    mult = np.where((KZ == 0) | (KZ == N // 2), 1.0, 2.0)   # half grid -> full grid weights
    good = kk > 0
    Pw_amp = np.zeros_like(kk)
    Pw_amp[good] = P_fs(kk[good]) * W(kk[good]) ** 2
    Pw_pow = np.zeros_like(kk)
    Pw_pow[good] = P_fs(kk[good]) * W(kk[good])
    S_amp = float(np.sum(mult * Pw_amp))
    S_pow = float(np.sum(mult * Pw_pow))
    var_fs_amp = (2 * math.pi / L) ** 6 * 2.0 * S_amp
    var_fs_pow = (2 * math.pi / L) ** 6 * 2.0 * S_pow
    var_phys_amp = 16 * math.pi / L ** 3 * S_amp
    var_phys_pow = 16 * math.pi / L ** 3 * S_pow
    # literal reading of appendices.tex L22: indices 0..N-1 on the first two axes used as |k|
    il = np.arange(N)
    IX, IY, IZ = np.meshgrid(il, il, nz, indexing="ij")
    kl = 2 * math.pi / L * np.sqrt(IX ** 2 + IY ** 2 + IZ ** 2)
    gl = kl > 0
    Sl = float(np.sum(np.where(gl, mult * P_fs(np.where(gl, kl, 1.0)) * W(kl) ** 2, 0.0)))
    var_fs_literal = (2 * math.pi / L) ** 6 * 2.0 * Sl
    out["sigma"] = {"fs_conv_window_on_amplitude": math.sqrt(var_fs_amp),
                    "fs_conv_window_on_power": math.sqrt(var_fs_pow),
                    "fs_conv_literal_indices": math.sqrt(var_fs_literal),
                    "physical_window_on_amplitude": math.sqrt(var_phys_amp),
                    "physical_window_on_power": math.sqrt(var_phys_pow),
                    "ratio_fs_over_physical": math.sqrt(var_fs_amp / var_phys_amp),
                    "ratio_formula": (2 * math.pi) ** 3 / (L ** 1.5 * math.sqrt(8 * math.pi)),
                    "track_E_physical_sigma": 0.0768}
    # one realisation in FS's conventions (Rayleigh amplitude, deterministic phase of appendices L10-14)
    rng = np.random.default_rng(rng_seed)
    U = rng.random(kk.shape)
    U[U == 0] = 1e-300
    M = np.zeros_like(kk)
    M[good] = np.sqrt(-2.0 * np.log(U[good]) * P_fs(kk[good])) * W(kk[good])
    kp = np.where(good, kk / H0, 1.0)
    theta = np.arctan2(np.cos(kp) + kp * np.sin(kp), kp * np.cos(kp) - np.sin(kp))
    X = M * np.exp(1j * theta)
    X[0, 0, 0] = 0.0
    Y = np.fft.irfftn(X, s=(N, N, N), axes=(0, 1, 2)) * N ** 3 * (2 * math.pi / L) ** 3
    out["sigma"]["fs_conv_realisation"] = float(Y.std())
    out["sigma"]["fs_conv_realisation_seed"] = rng_seed
    # shell contributions for the figure
    nmag = np.sqrt(KX ** 2 + KY ** 2 + KZ ** 2)
    bins = np.arange(0.5, N // 2 * math.sqrt(3) + 1, 1.0)
    hist_amp, _ = np.histogram(nmag, bins=bins, weights=mult * Pw_amp)
    out["_shell"] = {"n": (0.5 * (bins[1:] + bins[:-1])).tolist(),
                     "fs": ((2 * math.pi / L) ** 6 * 2.0 * hist_amp).tolist(),
                     "phys": (16 * math.pi / L ** 3 * hist_amp).tolist()}
    out["noise_tensor_scale_A1"] = {"track_E_used": 1.302814e-4,
                                    "from_fs_conventions": math.sqrt(var_fs_amp) / math.sqrt(var_phys_amp),
                                    "from_fs_conventions_realisation": float(Y.std()) / math.sqrt(var_phys_amp)}
    return out


# ----------------------------------------------------------------------------------------------
# T: two-field double quadratic (PyTransport example)
# ----------------------------------------------------------------------------------------------
def part_t():
    from scipy.integrate import solve_ivp
    m = np.array([1e-5, 9e-5])               # p[0], p[1] (shot2b.png line 38; shot1c2.png line 24)
    f0 = np.array([12.0, 12.0])              # shot2b.png line 34

    def V(f):
        return 0.5 * np.sum(m ** 2 * f ** 2)

    def rhs(N, f):                           # slow roll in e-folds, reduced Planck units
        return -(m ** 2 * f) / V(f)

    def end(N, f):                           # eps_V = 1
        Vi = m ** 2 * f
        return 0.5 * np.sum(Vi ** 2) / V(f) ** 2 - 1.0
    end.terminal = True
    sol = solve_ivp(rhs, (0, 200), f0, events=end, rtol=1e-10, atol=1e-12, dense_output=True,
                    max_step=0.05)
    Ns = sol.t
    F = sol.y.T
    Vs = np.array([V(f) for f in F])
    H = np.sqrt(Vs / 3.0)
    P = H ** 2 / (4 * math.pi ** 2) * np.sum(F ** 2, axis=1) / 4.0     # N_i = phi_i/2
    lnk = Ns + np.log(H / H[0])                                         # k = aH, a = e^N
    heavy_frac = 0.5 * m[1] ** 2 * F[:, 1] ** 2 / Vs
    N_end = float(sol.t_events[0][0]) if len(sol.t_events[0]) else float(Ns[-1])
    sum_check = np.max(np.abs(np.sum(F ** 2, axis=1) - (288.0 - 4 * Ns)))
    i15 = np.argmin(np.abs(Ns - 15.0))
    out = {"N_end": N_end, "sum_phi2_minus_288_plus_4N_max": float(sum_check),
           "N_heavy_frac_half": float(np.interp(0.5, heavy_frac[::-1], Ns[::-1])),
           "N_heavy_below_1e-3": float(Ns[np.argmax(heavy_frac < 1e-3)]),
           "N_chi_below_0.1": float(Ns[np.argmax(np.abs(F[:, 1]) < 0.1)]),
           "P_at_N15": float(P[i15]), "fields_at_N15": F[i15].tolist(),
           "ns_at_N15": float(1 + np.gradient(np.log(P), lnk)[i15]),
           "P_ratio_at_lnk28": float(np.interp(28.0, lnk, P / P[0])),
           "P_ratio_at_lnk37": float(np.interp(37.0, lnk, P / P[0])),
           "P_ratio_at_lnk20": float(np.interp(20.0, lnk, P / P[0])),
           "read_off_Pz_png": {"lnk20": 0.17, "lnk28": 0.008, "lnk37": 0.0042},
           "P_pivot": float(P[0])}
    # the source's own pivot: the mode leaving at N = 10 (shot6b.png lines 59-63, 70: NExit = 10 + 0.08 ii,
    # x = ln(kOut/kOut[0]), y = Pz/Pz[0] kOut^3/kOut[0]^3 = dimensionless power over its value at the pivot)
    ip = int(np.argmin(np.abs(Ns - 10.0)))
    x10 = lnk - lnk[ip]
    r10 = P / P[ip]
    out["pivot10"] = {"N_pivot": float(Ns[ip]), "P_pivot": float(P[ip]),
                      "P_ratio_at_lnk20": float(np.interp(20.0, x10, r10)),
                      "P_ratio_at_lnk28": float(np.interp(28.0, x10, r10)),
                      "P_ratio_at_lnk37": float(np.interp(37.0, x10, r10)),
                      "x_of_N50": float(np.interp(50.0, Ns, x10))}
    out["_curve"] = {"lnk": lnk[::20].tolist(), "ratio": (P / P[0])[::20].tolist(),
                     "lnk10": x10[::20].tolist(), "ratio10": r10[::20].tolist()}
    return out


# ----------------------------------------------------------------------------------------------
# C: curvaton f_NL in the sudden-decay approximation
# ----------------------------------------------------------------------------------------------
def part_c():
    import sympy as sp
    s, Om = sp.symbols("s Omega", positive=True)
    a1, a2 = sp.symbols("a1 a2")
    zs = sp.Rational(2, 3) * sp.log(1 + s)              # e^{3 zeta_sigma} = (1 + ds/s)^2
    z = a1 * s + a2 * s ** 2
    eq = (1 - Om) * sp.exp(-4 * z) + Om * sp.exp(3 * (zs - z)) - 1
    ser = sp.series(eq, s, 0, 3).removeO()
    c1 = sp.solve(sp.expand(ser).coeff(s, 1), a1)[0]
    c2 = sp.solve(sp.expand(ser).coeff(s, 2).subs(a1, c1), a2)[0]
    r = 3 * Om / (4 - Om)
    fnl = sp.Rational(5, 3) * c2 / c1 ** 2               # zeta = zg + (3/5) f zg^2, zg = a1 s
    formula = 5 / (4 * r) - sp.Rational(5, 3) - 5 * r / 6
    lin = sp.simplify(c1 - r * sp.Rational(2, 3))        # zeta_1 = r zeta_sigma,1 with zeta_sigma,1 = (2/3) s
    res = sp.simplify(fnl - formula)
    out = {"linear_residual": str(lin), "fnl_residual": str(res), "fnl_series": str(sp.simplify(fnl))}
    # numerical: root solve and finite differences
    from scipy.optimize import brentq
    num = []
    for Omv in np.linspace(0.05, 0.999, 40):
        def zeta_of(sv):
            zsv = (2.0 / 3.0) * math.log(1 + sv)
            g = lambda zz: (1 - Omv) * math.exp(-4 * zz) + Omv * math.exp(3 * (zsv - zz)) - 1
            return brentq(g, -1, 1, xtol=1e-15)
        h = 1e-3
        zp, z0, zm = zeta_of(h), zeta_of(0.0), zeta_of(-h)
        d1 = (zp - zm) / (2 * h)
        d2 = (zp - 2 * z0 + zm) / h ** 2
        fn = (5.0 / 3.0) * (d2 / 2) / d1 ** 2
        rv = 3 * Omv / (4 - Omv)
        num.append((rv, fn, 5 / (4 * rv) - 5 / 3 - 5 * rv / 6))
    num = np.array(num)
    out["max_abs_diff_numeric"] = float(np.max(np.abs(num[:, 1] - num[:, 2])))
    out["max_rel_diff_numeric"] = float(np.max(np.abs(num[:, 1] - num[:, 2]) / np.abs(num[:, 2])))
    out["_curve"] = {"r": num[:, 0].tolist(), "numeric": num[:, 1].tolist(), "formula": num[:, 2].tolist()}
    return out


# ----------------------------------------------------------------------------------------------
# A: Artigas et al. anisotropic momentum constraint against the code's At_ij
# ----------------------------------------------------------------------------------------------
def part_a():
    import sympy as sp
    eta = sp.symbols("eta")
    k1, k2, k3, Mp, eps = sp.symbols("k1 k2 k3 M_p epsilon", positive=True)
    a = sp.Function("a")(eta)
    Ap, Bp, psi, E = [sp.Function(nm)(eta) for nm in ("A", "B", "psi", "E")]
    kv = sp.Matrix([k1, k2, k3])
    ksq = k1 ** 2 + k2 ** 2 + k3 ** 2
    kk = kv * kv.T
    I3 = sp.eye(3)
    # metric of 2504.05937 app. A (L658): d_i d_j -> -k_i k_j on one Fourier mode
    gam = a ** 2 * ((1 - 2 * eps * psi) * I3 + 2 * eps * (-kk) * E)
    lapse = a * (1 + eps * Ap)
    DN = -2 * a ** 2 * eps * kk * Bp                     # D_i N_j + D_j N_i, N_j = a^2 d_j B
    Kl = -(gam.diff(eta) - DN) / (2 * lapse)             # code sign: K_ij = -(1/2alpha)(d_t g - L_beta g)

    def lin(expr):
        return sp.expand(sp.series(expr, eps, 0, 2).removeO())

    gin = (I3 / a ** 2 + 2 * eps * psi * I3 / a ** 2 + 2 * eps * kk * E / a ** 2)   # inverse to O(eps)
    Kmix = (gin * Kl).applyfunc(lin)                      # K^i_j
    trK = lin(Kmix.trace())
    Amix = (Kmix - trK * I3 / 3).applyfunc(lin)          # A^i_j = At^i_j (conformal = physical mixed)
    dA = Amix.applyfunc(lambda e: sp.expand(e).coeff(eps, 1))
    khat = kv / sp.sqrt(ksq)
    kAk = sp.simplify((khat.T * dA * khat)[0, 0])
    # ADM momentum, code-sign K: pi^ij = s (Mp^2/2) sqrt(gamma) (K^ij - gamma^ij K); both signs tried, the
    # flat-gauge relation of the source (L604-606) selects one
    sqrtg = lin(a ** 3 * (1 - 3 * eps * psi - eps * ksq * E))   # det: a^6 (1 - 6 psi - 2 k^2 E)
    Kup = (Kmix * gin).applyfunc(lin)
    M1 = I3 / sp.sqrt(3)
    M2 = sp.sqrt(sp.Rational(3, 2)) * (kk / ksq - I3 / 3)
    dgam = (gam - a ** 2 * I3).applyfunc(lambda e: sp.expand(e).coeff(eps, 1))
    dg1 = sp.simplify(sum(M1[i, j] * dgam[i, j] for i in range(3) for j in range(3)))
    dg2 = sp.simplify(sum(M2[i, j] * dgam[i, j] for i in range(3) for j in range(3)))
    # app. A definitions of psi and E in terms of delta gamma_1,2 (L665-666)
    chk_psi = sp.simplify((-dg1 / (2 * sp.sqrt(3)) + dg2 / (2 * sp.sqrt(6))) / a ** 2 - psi)
    chk_E = sp.simplify(-sp.Rational(1, 2) * sp.sqrt(sp.Rational(3, 2)) * dg2 / (ksq * a ** 2) - E)
    Hc = a.diff(eta) / a ** 2                             # cosmic-time Hubble rate
    res = {}
    for sgn in (+1, -1):
        piup = (sgn * Mp ** 2 / 2 * sqrtg * (Kup - gin * trK)).applyfunc(lin)
        dpi = piup.applyfunc(lambda e: sp.expand(e).coeff(eps, 1))
        dp1 = sp.simplify(sum(M1[i, j] * dpi[i, j] for i in range(3) for j in range(3)))
        dp2 = sp.simplify(sum(M2[i, j] * dpi[i, j] for i in range(3) for j in range(3)))
        # flat-gauge relation (L604-606): dA^i_j = -(k^i k_j/k^2) sqrt6/(a Mp^2) dpi2, i != j
        flat = sp.simplify((dA[0, 1] + k1 * k2 / ksq * sp.sqrt(6) / (a * Mp ** 2) * dp2).subs({psi: 0, E: 0}).doit())
        Dt_art = 2 * sp.sqrt(2) / sp.sqrt(3) * (Mp ** 2 * a * Hc * dg2 - a ** 2 * dp2)
        r_aniso = sp.simplify(Dt_art - a ** 3 * Mp ** 2 * kAk)
        r_aniso_geo = sp.simplify(r_aniso.subs({Ap: 0, Bp: 0}).doit())
        dK = sp.expand(trK).coeff(eps, 1)
        dH_art = -Hc * dg1 / (2 * sp.sqrt(3) * a ** 2) - dp1 / (sp.sqrt(3) * Mp ** 2 * a)
        r_dH = sp.simplify(dH_art - (-dK / 3))
        r_dH_geo = sp.simplify(r_dH.subs({Ap: 0, Bp: 0}).doit())
        res[f"s={sgn:+d}"] = {"flat_gauge_relation_residual": str(flat),
                              "aniso_residual_general": str(r_aniso),
                              "aniso_residual_geodesic": str(r_aniso_geo),
                              "deltaH_residual_general": str(r_dH),
                              "deltaH_residual_geodesic": str(r_dH_geo)}
    # divergence: i k_j dA^j_i = i k_i (khat khat dA) for scalar perturbations
    div = [sp.simplify(sum(sp.I * kv[j] * dA[j, i] for j in range(3)) - sp.I * kv[i] * kAk) for i in range(3)]
    out = {"psi_from_dgamma_residual": str(chk_psi), "E_from_dgamma_residual": str(chk_E),
           "divergence_residuals": [str(d) for d in div], "by_sign": res,
           "kAk_geodesic": str(sp.simplify(kAk.subs({Ap: 0, Bp: 0}).doit()))}
    # numbers for the figure: de Sitter a = -1/(H eta), sample psi, E in geodesic slicing
    Hn, kn = 1.0, 3.0
    etas = np.linspace(-3.0, -0.05, 200)
    subs_num = {Mp: 1.0, k1: kn, k2: 0.0 + 1e-30, k3: 0.0 + 1e-30}
    aa = -1 / (Hn * eta)
    psi_s = sp.cos(kn * eta) * sp.exp(eta / 4)
    E_s = sp.sin(kn * eta) / kn ** 2
    sgn = -1                                             # the convention the symbolic check selects (s=-1)
    piup = (sgn * Mp ** 2 / 2 * sqrtg * (Kup - gin * trK)).applyfunc(lin)
    dpi = piup.applyfunc(lambda e: sp.expand(e).coeff(eps, 1))
    dp2 = sum(M2[i, j] * dpi[i, j] for i in range(3) for j in range(3))
    Dt_art = 2 * sp.sqrt(2) / sp.sqrt(3) * (Mp ** 2 * a * Hc * dg2 - a ** 2 * dp2)
    code = a ** 3 * Mp ** 2 * kAk
    vals = []
    for ex in (Dt_art, code):
        e2 = ex.subs({Ap: 0, Bp: 0}).subs({psi: psi_s, E: E_s, a: aa}).doit()
        e2 = e2.subs(subs_num)
        f = sp.lambdify(eta, sp.simplify(e2), "numpy")
        vals.append(np.real(np.array([complex(f(t)) for t in etas])))
    out["_curve"] = {"eta": etas.tolist(), "artigas": vals[0].tolist(), "code": vals[1].tolist()}
    return out


def figure(res, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle
    figstyle.use_style()
    fig, axs = plt.subplots(2, 2, figsize=(figstyle.FULL_WIDTH, 6.4))
    P = figstyle.PAL
    # (a) FS amplitude per shell
    ax = axs[0, 0]
    sh = res["F"]["_shell"]
    n = np.array(sh["n"]); fs = np.array(sh["fs"]); ph = np.array(sh["phys"])
    ax.semilogy(n, np.cumsum(fs) ** 0.5, color=P["blue"], label="FS conventions (cumulative $\\sigma_h$)")
    ax.semilogy(n, np.cumsum(ph) ** 0.5, color=P["red"], label="physical Bunch-Davies")
    ax.axhline(1e-5, **figstyle.GUIDE)
    ax.axvline(res["F"]["box"]["n_star"], **figstyle.MASK_LINE)
    ax.set_xlabel("shell $|\\mathbf{n}|$ ($k = 2\\pi|\\mathbf{n}|/L$)")
    ax.set_ylabel("$\\sigma_h$ up to $|\\mathbf{n}|$")
    ax.set_title("(a) 2412.19731, $N=128$, $L=3000/m_{pl}$", fontsize=9)
    ax.legend(fontsize=7, loc="center right")
    # (b) two-field spectrum
    ax = axs[0, 1]
    cv = res["T"]["_curve"]
    ax.semilogy(cv["lnk"], cv["ratio"], color=P["yellow"], lw=1, label="ours, pivot at $N=0$ (P-T2 as written)")
    ax.semilogy(cv["lnk10"], cv["ratio10"], color=P["blue"], label="ours, pivot at $N_{\\rm exit}=10$ (source's)")
    ro = res["T"]["read_off_Pz_png"]
    ax.semilogy([20, 28, 37], [ro["lnk20"], ro["lnk28"], ro["lnk37"]], "o", color=P["red"], ms=4,
                label="read off 1609.00381 Pz.png")
    ax.set_xlabel("$\\ln(k/k_{\\rm pivot})$"); ax.set_ylabel("$\\mathcal{P}_\\zeta/\\mathcal{P}_{\\rm pivot}$")
    ax.set_title("(b) double quadratic, $m_\\chi/m_\\phi=9$", fontsize=9)
    ax.set_xlim(0, 40); ax.legend(fontsize=7)
    # (c) curvaton
    ax = axs[1, 0]
    cc = res["C"]["_curve"]
    ax.plot(cc["r"], cc["formula"], **figstyle.GUIDE, label="$5/(4r)-5/3-5r/6$")
    ax.plot(cc["r"], cc["numeric"], "o", ms=3, color=P["blue"], label="sudden-decay root solve")
    ax.set_xlabel("$r_{\\rm decay}$"); ax.set_ylabel("$f_{\\rm NL}$")
    ax.set_title("(c) quadratic curvaton (2006.16182)", fontsize=9)
    ax.set_ylim(-3, 10); ax.legend(fontsize=7)
    # (d) Artigas mapping
    ax = axs[1, 1]
    ca = res["A"]["_curve"]
    eta = np.array(ca["eta"]); va = np.array(ca["artigas"]); vc = np.array(ca["code"])
    ax.plot(eta, va, color=P["blue"], label="$\\widetilde{\\delta\\mathcal{D}}$ (2504.05937 eq. momtilde)")
    ax.plot(eta, vc, "--", color=P["red"], label="$a^3M_p^2\\hat k^i\\hat k^j\\delta\\tilde A_{ij}$ (code)")
    ax.plot(eta, (va - vc) * 1e12, color="grey", lw=1, label="difference $\\times 10^{12}$")
    ax.set_xlabel("$\\eta$ (de Sitter, $H=1$, $k=3$)"); ax.set_ylabel("geodesic slicing, $M_p=1$")
    ax.set_title("(d) anisotropic momentum constraint, max|diff| = %.1e" % np.max(np.abs(va - vc)), fontsize=9)
    ax.set_yscale("symlog", linthresh=1.0); ax.legend(fontsize=6.5)
    fig.tight_layout()
    figstyle.save(fig, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR"))
    a = ap.parse_args()
    if not a.out:
        ap.error("no output directory")
    os.makedirs(a.out, exist_ok=True)
    res = {"F": part_f(), "T": part_t(), "C": part_c(), "A": part_a()}
    figure(res, os.path.join(a.out, "fig_answers"))
    clean = {k: {kk: vv for kk, vv in v.items() if not kk.startswith("_")} for k, v in res.items()}
    with open(os.path.join(a.out, "results.json"), "w") as f:
        json.dump(clean, f, indent=1, default=str)
    print(json.dumps(clean, indent=1, default=str))


if __name__ == "__main__":
    main()
