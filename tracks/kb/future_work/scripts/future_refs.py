#!/usr/bin/env python3
"""Reference calculations of kb/future_work (batch 48a, decision 0058). Standard library + numpy.

Part A (items F1, F6): radiation-era scalar-induced gravitational waves from the closed kernel of
Kohri and Terada (arXiv:1804.08577v2, 2ndOrderGW_rev.tex):
  P_h(eta,k) = 4 int_0^inf dv int_|1-v|^{1+v} du [(4v^2-(1+v^2-u^2)^2)/(4vu)]^2 I^2 P(kv) P(ku)  (L207-209)
  Ibar^2_RD  = (1/2) [3(u^2+v^2-3)/(4u^3v^3x)]^2 { [-4uv+(u^2+v^2-3) ln|(3-(u+v)^2)/(3-(u-v)^2)|]^2
               + pi^2 (u^2+v^2-3)^2 Theta(u+v-sqrt3) }                                          (L300-301)
  Omega_GW   = (1/24) (k/aH)^2 Pbar_h, aH = 1/eta in radiation, so x^2 cancels                     (L154)
Checks: (A1) a delta peak through the same kernel against the closed form L322; (A2) a
scale-invariant spectrum against 0.8222 A^2 (L349); (A3) a broad log-normal against the Pi-Sasaki
peak approximation 0.125 A^2/Delta^2 quoted in arXiv:2109.01398v2 template_review.tex L981-984;
(A4) a broken power law (n_IR = 4, n_UV = 2) against the IR and UV tail formulas of the same review
L1011-1028. Then (A5) the USR-type spectra: Starobinsky's linear potential in the analytic form of
arXiv:2405.10692v2 draft_JCAP.tex L748-754 (Lambda = 1700, P_IR = 8.5e-10) and a k^4 broken power law.

Part B (item F9): strong order of three steps for dX = -gamma X dt + b(t) dW (additive noise, exact
solution), b(t) = b0 (1 + beta sin(2 pi t)): Euler-Maruyama; the deterministic RK4 step with the
increment dW/h held over the stages (what a Runge-Kutta code that adds integrated kicks does); the
order-1.5 stochastic Runge-Kutta step for additive noise as printed by Cruces and Germani
(arXiv:2107.12735v2 Stochastic_PRD.tex L793-855, Roessler's SRA family), with the printed beta^(2)
and with its sign reversed. The exact solution uses fine increments dW and dZ = int (u - t_j) dW_u
so that the reference error is O(h_fine^2).

    python future_refs.py --out DIR [--quick]
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SQ3 = math.sqrt(3.0)


# ----------------------------------------------------------------------------- part A
def kernel(u, v):
    """F^2 * Ibar^2 * x^2 of Kohri-Terada, so that Omega = (1/6) int int kernel P P (see module doc)."""
    F = (4.0 * v * v - (1.0 + v * v - u * u) ** 2) / (4.0 * v * u)
    s = u * u + v * v - 3.0
    arg = np.abs((3.0 - (u + v) ** 2) / (3.0 - (u - v) ** 2))
    with np.errstate(divide="ignore", invalid="ignore"):
        lg = np.log(arg)
    br = (-4.0 * u * v + s * lg) ** 2 + np.where(u + v > SQ3, math.pi ** 2 * s * s, 0.0)
    I2 = 0.5 * (3.0 * s / (4.0 * u ** 3 * v ** 3)) ** 2 * br
    return F * F * I2


def omega_delta_kt(kt):
    """Closed form, 1804.08577 L322 (divided by A^2)."""
    kt = np.asarray(kt, float)
    out = np.zeros_like(kt)
    m = kt < 2.0
    k = kt[m]
    a = 3.0 * k * k - 2.0
    with np.errstate(divide="ignore", invalid="ignore"):
        lg = np.log(np.abs(1.0 - 4.0 / (3.0 * k * k)))
    br = np.where(3.0 * k < 2.0 * SQ3, math.pi ** 2 * a * a, 0.0) + (4.0 + a * lg) ** 2
    out[m] = 3.0 / 64.0 * ((4.0 - k * k) / 4.0) ** 2 * k * k * a * a * br
    return out


def omega_delta_kernel(kt):
    """Delta peak through kernel(): P = A delta(ln k/kp) -> u = v = 1/kt, measure u v (d ln)."""
    kt = np.asarray(kt, float)
    u = 1.0 / kt
    val = (1.0 / 6.0) * u * u * kernel(u, u)
    return np.where(kt < 2.0, val, 0.0)


def gl(n):
    x, w = np.polynomial.legendre.leggauss(n)
    return 0.5 * (x + 1.0), 0.5 * w


def t_nodes(nseg=160, nlog=1600, tmax=4.0e4):
    """Nodes in t = u + v - 1 on [0, tmax]: clustered at the log singularity t0 = sqrt3 - 1."""
    t0 = SQ3 - 1.0
    z, w = gl(nseg)
    # [0, t0], singular at the right end: t = t0 - t0 z^3
    ta = t0 - t0 * z ** 3
    wa = w * 3.0 * t0 * z ** 2
    # [t0, t0 + 1], singular at the left end
    tb = t0 + z ** 3
    wb = w * 3.0 * z ** 2
    # [t0 + 1, tmax] in ln t
    y0, y1 = math.log(t0 + 1.0), math.log(tmax)
    zz, ww = gl(nlog)
    tc = np.exp(y0 + (y1 - y0) * zz)
    wc = ww * (y1 - y0) * tc
    return np.concatenate([ta, tb, tc]), np.concatenate([wa, wb, wc])


def omega_numeric(Pfun, kts, ns=192, **tk):
    """Omega_GW(k)/1 for a spectrum Pfun(k) (k in units of kp) at the wave numbers kts."""
    t, wt = t_nodes(**tk)
    s, ws = gl(ns)                 # s = u - v in [0, 1]; integrand symmetric in s -> factor 2
    T, S = np.meshgrid(t, s, indexing="ij")
    W = np.outer(wt, ws) * 2.0 * 0.5   # symmetric half + Jacobian du dv = (1/2) dt ds
    u = 0.5 * (T + S + 1.0)
    v = 0.5 * (T - S + 1.0)
    K = kernel(u, v)
    K[~np.isfinite(K)] = 0.0
    out = []
    for k in kts:
        out.append((1.0 / 6.0) * np.sum(W * K * Pfun(k * u) * Pfun(k * v)))
    return np.array(out)


def lognormal(A, D):
    return lambda k: A / (math.sqrt(2.0 * math.pi) * D) * np.exp(-np.log(k) ** 2 / (2.0 * D * D))


def bpl(A, nir, nuv):
    return lambda k: np.where(k <= 1.0, A * k ** nir, A * k ** (-nuv))


def starobinsky(Lam=1700.0, PIR=8.5e-10):
    """2405.10692v2 draft_JCAP.tex L748-754 (k in units of the mode crossing at the break)."""
    def P(k):
        k = np.asarray(k, float)
        ks = np.maximum(k, 1e-4)
        a = 9.0 * (Lam - 1.0) ** 2 / ks ** 6 * (np.sin(ks) - ks * np.cos(ks)) ** 4
        b = (3.0 * (Lam - 1.0) / (2.0 * ks ** 3) * ((ks * ks - 1.0) * np.sin(2.0 * ks)
                                                    + 2.0 * ks * np.cos(2.0 * ks)) + Lam) ** 2
        return PIR * (a + b)
    return P


# ----------------------------------------------------------------------------- part B
SRA_PRINTED = dict(c0=[0.0, 1.0, 0.5], A0=[[0, 0, 0], [1.0, 0, 0], [0.25, 0.25, 0]],
                   B0=[[0, 0, 0], [0, 0, 0], [1.0, 0.5, 0]], c1=[1.0, 0.0, 0.0],
                   alpha=[1 / 6, 1 / 6, 2 / 3], beta1=[1.0, 0.0, 0.0], beta2=[1.0, -1.0, 0.0])


def sra_step(a, b, t, y, h, I1, I10, tab):
    s = len(tab["alpha"])
    A0, B0, c0, c1 = tab["A0"], tab["B0"], tab["c0"], tab["c1"]
    H, fa = [], []
    for i in range(s):
        Hi = y.copy()
        for j in range(i):
            if A0[i][j]:
                Hi = Hi + A0[i][j] * fa[j] * h
            if B0[i][j]:
                Hi = Hi + B0[i][j] * b(t + c1[j] * h) * I10 / h
        H.append(Hi)
        fa.append(a(t + c0[i] * h, Hi))
    y1 = y.copy()
    for i in range(s):
        y1 = y1 + tab["alpha"][i] * fa[i] * h
        y1 = y1 + (tab["beta1"][i] * I1 + tab["beta2"][i] * I10 / h) * b(t + c1[i] * h)
    return y1


def strong_test(M=4000, T=1.0, gamma=2.0, b0=0.5, beta=0.5, kfine=14, levels=(3, 4, 5, 6, 7, 8, 9),
                seed=20261201, nonlin=0.0):
    rng = np.random.default_rng(seed)
    nf = 2 ** kfine
    hf = T / nf
    U1 = rng.standard_normal((nf, M))
    U2 = rng.standard_normal((nf, M))
    dW = U1 * math.sqrt(hf)
    dZ = 0.5 * hf ** 1.5 * (U1 + U2 / math.sqrt(3.0))      # int_{t_j}^{t_j+hf} (u - t_j) dW_u
    tf = np.arange(nf) * hf
    b = lambda t: b0 * (1.0 + beta * np.sin(2.0 * math.pi * t))
    db = lambda t: b0 * beta * 2.0 * math.pi * np.cos(2.0 * math.pi * t)
    a = lambda t, x: -gamma * x - nonlin * x ** 3
    x0 = 1.0
    # exact: X(T) = e^{-gamma T} x0 + int g(s) dW, g(s) = e^{-gamma (T-s)} b(s); g linearised per fine step
    g = np.exp(-gamma * (T - tf)) * b(tf)
    dg = np.exp(-gamma * (T - tf)) * (gamma * b(tf) + db(tf))
    tab_flip = dict(SRA_PRINTED)
    tab_flip["beta2"] = [-1.0, 1.0, 0.0]
    if nonlin == 0.0:
        Xex = math.exp(-gamma * T) * x0 + (g[:, None] * dW + dg[:, None] * dZ).sum(axis=0)
    else:   # no closed form: the reversed-sign SRK on the fine grid (its own error ~ hf^1.5)
        Xex = np.full(M, x0)
        for j in range(nf):
            Xex = sra_step(a, b, tf[j], Xex, hf, dW[j], hf * dW[j] - dZ[j], tab_flip)
    res = {"EM": [], "RK4_held": [], "SRA_printed": [], "SRA_beta2_flipped": [], "h": []}
    for L in levels:
        n = 2 ** L
        h = T / n
        r = nf // n
        y = {kk: np.full(M, x0) for kk in ("EM", "RK4_held", "SRA_printed", "SRA_beta2_flipped")}
        for m in range(n):
            sl = slice(m * r, (m + 1) * r)
            t = m * h
            I1 = dW[sl].sum(axis=0)
            tj = tf[sl]
            # I_(1,0) = int_{t}^{t+h} (t+h-u) dW_u = sum_j [(t+h-t_j) dW_j - dZ_j]
            I10 = ((t + h - tj)[:, None] * dW[sl] - dZ[sl]).sum(axis=0)
            y["EM"] = y["EM"] + a(t, y["EM"]) * h + b(t) * I1
            xi = I1 / h
            f = lambda tt, x: a(tt, x) + b(tt) * xi
            Y = y["RK4_held"]
            k1 = f(t, Y)
            k2 = f(t + h / 2, Y + h / 2 * k1)
            k3 = f(t + h / 2, Y + h / 2 * k2)
            k4 = f(t + h, Y + h * k3)
            y["RK4_held"] = Y + h / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
            y["SRA_printed"] = sra_step(a, b, t, y["SRA_printed"], h, I1, I10, SRA_PRINTED)
            y["SRA_beta2_flipped"] = sra_step(a, b, t, y["SRA_beta2_flipped"], h, I1, I10, tab_flip)
        res["h"].append(h)
        for kk in y:
            res[kk].append(float(np.mean(np.abs(y[kk] - Xex))))
    slopes = {}
    lh = np.log(res["h"])
    for kk in ("EM", "RK4_held", "SRA_printed", "SRA_beta2_flipped"):
        slopes[kk] = float(np.polyfit(lh[2:], np.log(res[kk])[2:], 1)[0])
    return res, slopes


def strong_test_constb(**kw):
    kw = dict(kw)
    kw["beta"] = 0.0
    return strong_test(**kw)


def strong_test_nonlin(**kw):
    kw = dict(kw)
    kw["nonlin"] = 1.0
    return strong_test(**kw)


# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=os.environ.get("NRPIC_RUN_DIR"))
    ap.add_argument("--quick", action="store_true")
    a = ap.parse_args()
    if not a.out:
        ap.error("no --out")
    os.makedirs(a.out, exist_ok=True)
    res = {}

    # A1: delta peak through the kernel vs the closed form
    kd = np.linspace(0.02, 1.99, 400)
    kd = kd[np.abs(kd - 2.0 / SQ3) > 2e-3]
    d_kt, d_ker = omega_delta_kt(kd), omega_delta_kernel(kd)
    res["A1_delta_max_rel_dev"] = float(np.max(np.abs(d_ker / d_kt - 1.0)))

    # A2: scale invariant
    flat = omega_numeric(lambda k: np.ones_like(k), [1.0])
    res["A2_flat_Omega_over_A2"] = float(flat[0])
    res["A2_flat_ref"] = 0.8222

    # A3: broad log-normal Delta = 1 (A = 1)
    kln = np.exp(np.linspace(-3.0, 3.0, 61))
    om_ln1 = omega_numeric(lognormal(1.0, 1.0), kln)
    i = int(np.argmax(om_ln1))
    res["A3_lognormal_D1_peak"] = float(om_ln1[i])
    res["A3_lognormal_D1_kpeak"] = float(kln[i])
    res["A3_ref_0p125_over_D2"] = 0.125

    # A4: broken power law n_IR = 4, n_UV = 2
    kb = np.exp(np.linspace(math.log(3e-3), math.log(60.0), 90))
    om_b = omega_numeric(bpl(1.0, 4.0, 2.0), kb)
    ir = 12.0 * (1.0 / (2 * 4 - 3) + 1.0 / (2 * 2 + 3)) * kb ** 3 * np.log(kb) ** 2
    Fuv = 41.0 + 16.0 * 4.0 / math.sqrt(16.0 - 4.0)
    uv = Fuv / 12.0 * kb ** (-4.0)
    mir = kb <= 1e-2
    muv = kb >= 10.0
    res["A4_bpl_IR_ratio_range"] = [float((om_b[mir] / ir[mir]).min()), float((om_b[mir] / ir[mir]).max())]
    res["A4_bpl_UV_ratio_range"] = [float((om_b[muv] / uv[muv]).min()), float((om_b[muv] / uv[muv]).max())]
    res["A4_bpl_peak"] = float(om_b.max())
    res["A4_bpl_kpeak"] = float(kb[int(np.argmax(om_b))])

    # A5: USR-type spectra
    Pst = starobinsky()
    kst = np.exp(np.linspace(math.log(0.01), math.log(40.0), 140))
    Pk = Pst(kst)
    om_st = omega_numeric(Pst, kst)
    res["A5_starobinsky_Pzeta_max"] = float(Pk.max())
    res["A5_starobinsky_k_Pmax"] = float(kst[int(np.argmax(Pk))])
    res["A5_starobinsky_Pzeta_UV"] = float(Pst(np.array([200.0]))[0])
    res["A5_starobinsky_Omega_max"] = float(om_st.max())
    res["A5_starobinsky_k_Omega_max"] = float(kst[int(np.argmax(om_st))])
    res["A5_starobinsky_Omega_at_k20"] = float(om_st[np.argmin(np.abs(kst - 20.0))])
    res["A5_starobinsky_Omega_over_0p8222PUV2_at_k20"] = float(
        res["A5_starobinsky_Omega_at_k20"] / (0.8222 * res["A5_starobinsky_Pzeta_UV"] ** 2))
    kdip = np.exp(np.linspace(math.log(1e-3), math.log(3.0), 8000))
    pd_ = Pst(kdip)
    jmin = int(np.argmin(pd_[: np.argmax(pd_)]))
    res["A5_starobinsky_dip_k"] = float(kdip[jmin])
    res["A5_starobinsky_dip_over_PIR"] = float(pd_[jmin] / 8.5e-10)
    # local slope between dip and first maximum
    sel = (kdip > kdip[jmin] * 3.0) & (kdip < 0.5 * kdip[np.argmax(pd_)])
    res["A5_starobinsky_max_local_slope"] = float(np.max(np.gradient(np.log(pd_[sel]), np.log(kdip[sel]))))

    # Part B
    M = 800 if a.quick else 4000
    rb, sb = strong_test(M=M)
    rc, sc = strong_test_constb(M=M)
    res["B_timedep_b_errors"] = rb
    res["B_timedep_b_slopes"] = sb
    res["B_const_b_errors"] = rc
    res["B_const_b_slopes"] = sc
    rn, sn = strong_test_nonlin(M=M)
    res["B_nonlin_errors"] = rn
    res["B_nonlin_slopes"] = sn
    res["B_note"] = ("strong error E|X_N - X(T)| over M paths; slopes fitted on the five finest levels; "
                     "gamma = 2, b0 = 0.5, beta = 0.5 (time-dependent) or 0 (constant), T = 1, fine level 2^14; "
                     "nonlin: drift -2x - x^3, beta = 0.5, reference = reversed-sign SRK on the fine grid")

    with open(os.path.join(a.out, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    np.savetxt(os.path.join(a.out, "sigw_curves.csv"),
               np.column_stack([kb, om_b, ir, uv]), delimiter=",", header="k_over_kp,Omega_bpl,IR_formula,UV_formula")
    np.savetxt(os.path.join(a.out, "sigw_starobinsky.csv"), np.column_stack([kst, Pk, om_st]), delimiter=",",
               header="k_over_k0,P_zeta,Omega_GW")
    print(json.dumps({k: v for k, v in res.items() if not k.startswith("B_") or k.endswith("slopes")}, indent=1))

    # ------------------------------------------------------------------ figures
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, HERE)
    import figstyle as fs
    fs.use_style()
    P = fs.PAL
    fig, axs = plt.subplots(2, 2, figsize=(fs.FULL_WIDTH, 6.0))
    fig.subplots_adjust(left=0.09, right=0.98, top=0.97, bottom=0.08, hspace=0.32, wspace=0.28)
    ax = axs[0, 0]
    ax.plot(kd, d_kt, "-", color=P["blue"], label="closed form (1804.08577 L322)")
    ax.plot(kd[::8], d_ker[::8], "o", color=P["red"], ms=3, label="kernel, delta peak")
    ax.set_yscale("log")
    ax.set_xlabel(r"$k/k_p$")
    ax.set_ylabel(r"$\Omega_{\rm GW}/A_\zeta^2$")
    ax.legend(frameon=False, fontsize=7)
    ax.set_title("(a) delta peak: kernel check", fontsize=9)
    ax = axs[0, 1]
    ax.loglog(kb, om_b, "-", color=P["red"], label=r"$n_{\rm IR}=4$, $n_{\rm UV}=2$ (numeric)")
    ax.loglog(kb[kb < 0.1], ir[kb < 0.1], "--", color=P["blue"], label="IR tail (2109.01398 L1011)")
    ax.loglog(kb[kb > 3], uv[kb > 3], ":", color=P["blue"], label="UV tail (L1018-1023)")
    ax.loglog(kln, om_ln1, "-", color=P["green"], label=r"log-normal $\Delta=1$")
    ax.axhline(0.125, **fs.MASK_LINE)
    ax.axhline(0.8222, color="k", lw=0.8, ls="-.")
    ax.text(4e-3, 0.95, "0.8222 (flat)", fontsize=7)
    ax.set_ylim(1e-7, 3)
    ax.set_xlabel(r"$k/k_p$")
    ax.set_ylabel(r"$\Omega_{\rm GW}/A_\zeta^2$")
    ax.legend(frameon=False, fontsize=6.5, loc="lower center")
    ax.set_title("(b) shapes against published limits", fontsize=9)
    ax = axs[1, 0]
    ax.loglog(kst, Pk, "-", color=P["blue"], label=r"$\mathcal{P}_\zeta$ (Starobinsky, $\Lambda=1700$)")
    ax.loglog(kst, om_st, "-", color=P["red"], label=r"$\Omega_{\rm GW}$ (radiation era)")
    ax.axhline(0.8222 * res["A5_starobinsky_Pzeta_UV"] ** 2, **fs.MASK_LINE)
    ax.set_xlabel(r"$k/k_0$")
    ax.legend(frameon=False, fontsize=7)
    ax.set_title("(c) USR-type spectrum and its induced GWs", fontsize=9)
    ax = axs[1, 1]
    cols = {"EM": P["blue"], "RK4_held": P["green"], "SRA_printed": P["orange"], "SRA_beta2_flipped": P["red"]}
    for kk, c in cols.items():
        ax.loglog(rb["h"], rb[kk], "o-", color=c, ms=3, label=f"{kk}: slope {sb[kk]:.2f}")
        ax.loglog(rc["h"], rc[kk], "x:", color=c, ms=3)
        ax.loglog(rn["h"], rn[kk], "s--", color=c, ms=2, alpha=0.6)
    hh = np.array(rb["h"])
    ax.loglog(hh, 0.5 * rb["EM"][-1] * (hh / hh[-1]), **fs.GUIDE)
    ax.loglog(hh, 0.5 * rb["SRA_beta2_flipped"][-1] * (hh / hh[-1]) ** 1.5, color="k", lw=1.0, ls="-.")
    ax.set_xlabel(r"step $h$")
    ax.set_ylabel(r"strong error $\langle|X_N-X(T)|\rangle$")
    ax.legend(frameon=False, fontsize=6.5)
    ax.set_title("(d) strong order (o: b(t); x: const b; s: cubic drift)", fontsize=9)
    fs.save(fig, os.path.join(a.out, "fig_future_refs"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
