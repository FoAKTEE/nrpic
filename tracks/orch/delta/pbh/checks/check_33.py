#!/usr/bin/env python
"""Spot check for DESIGN.md equation (3.3): the translation-mixture importance weight.
1-D periodic toy with the structure of section 3.2: per wave number n two complex draws A_n, B_n,
c_n = Re(X_n) A_n + i Im(X_n) B_n, CV nu_x = Y(x)/sigma_Y, shift (3.2) at the origin.
Independent of analysis/.  Run on a compute node:  python check_33.py
"""
import sys
import numpy as np
from math import erfc, sqrt, pi

SEED = int(sys.argv[1]) if len(sys.argv) > 1 else 20261204
rng = np.random.default_rng(SEED)
N = 64; nmax = 12
n = np.arange(1, nmax + 1)
y = 2 * pi * n / N * 9.0                       # k r_0, r_0 = 9 cells
Gb = 4 * ((3 / y**3 - 1 / y) * np.sin(y) - 3 * np.cos(y) / y**2)
X = n**-0.5 * np.exp(1j * (0.7 * n + 0.3))      # complex shell factor, arbitrary
sigY = sqrt(np.sum(2 * Gb**2 * np.abs(X)**2))
Q = lambda v: 0.5 * erfc(v / sqrt(2))
logphi = lambda v: -0.5 * v**2 - 0.5 * np.log(2 * pi)

def draws(m):
    A = (rng.standard_normal((m, nmax)) + 1j * rng.standard_normal((m, nmax))) / sqrt(2)
    B = (rng.standard_normal((m, nmax)) + 1j * rng.standard_normal((m, nmax))) / sqrt(2)
    return A, B

def field(A, B, kern, offset=0.0):
    """2 Re Sum_n kern_n c_n e^{2 pi i n (x+offset)/N} at the N cells."""
    c = (X.real * A + 1j * X.imag * B) * kern * np.exp(2j * pi * n * offset / N)
    full = np.zeros((A.shape[0], N), complex); full[:, 1:nmax + 1] = c
    return 2 * N * np.fft.ifft(full, axis=1).real

def shift(A, B, nu_t):
    nu0 = field(A, B, Gb)[:, 0] / sigY
    s = (nu_t - nu0)[:, None]
    return A + s * Gb * X.real / sigY, B - 1j * s * Gb * X.imag / sigY     # (3.2) with L^(-3/2) -> 1

kern2 = np.ones(nmax); sig2 = sqrt(np.sum(2 * np.abs(X)**2))
def functionals(A, B, c1, c2):
    nu = field(A, B, Gb) / sigY
    xi = field(A, B, kern2) / sig2
    psi = xi + 0.1 * xi**2                       # a non-linear map of ANOTHER field of the same draws
    F1 = np.sum(nu > c1, axis=1).astype(float)
    F2 = np.sum(psi > c2, axis=1).astype(float)
    return nu, F1, F2

def g_density(v, edges, fr):
    out = np.zeros_like(v)
    for (lo, hi), f in zip(edges, fr):
        out += f * ((v >= lo) & (v < hi)) / (hi - lo)
    return out

def log_mean_ratio(nu, edges, fr):
    """log[(1/N_x) Sum_x g(nu_x)/phi(nu_x)], -inf if no cell in the support"""
    gv = g_density(nu, edges, fr)
    with np.errstate(divide="ignore"):
        t = np.where(gv > 0, np.log(np.where(gv > 0, gv, 1.0)) - logphi(nu), -np.inf)
    tm = np.max(t, axis=1, keepdims=True)
    tm = np.where(np.isfinite(tm), tm, 0.0)
    with np.errstate(divide="ignore"):
        return (tm + np.log(np.mean(np.exp(t - tm), axis=1, keepdims=True)))[:, 0]

def strat(vals):
    """vals: list over strata of arrays (equal allocation).  mean and standard error of the stratified mean"""
    S = len(vals)
    return sum(v.mean() for v in vals) / S, sqrt(sum(v.var(ddof=1) / v.size for v in vals)) / S

def run_is(edges, m_per, c1, c2, label, chunk=100000):
    fr = [1.0 / len(edges)] * len(edges)
    lo_all, hi_all = edges[0][0], edges[-1][1]
    keys = ["w_mix", "w_mix*F1", "w_mix*F2", "w_mix*Nin", "w_plain", "w_plain*F1", "w_half*F1", "w_half", "w_sub*F1", "w_sub",
            "wmax", "w_bound_ok", "above"]
    acc = {k: [] for k in keys}
    for (lo, hi) in edges:
        parts = {k: [] for k in keys}
        done = 0
        while done < m_per:
            m = min(chunk, m_per - done); done += m
            A, B = draws(m)
            nu_t = rng.uniform(lo, hi, m)
            A, B = shift(A, B, nu_t)
            nu, F1, F2 = functionals(A, B, c1, c2)
            assert np.max(np.abs(nu[:, 0] - nu_t)) < 1e-10
            w = np.exp(-log_mean_ratio(nu, edges, fr))
            wp = np.exp(logphi(nu[:, 0])) / g_density(nu[:, 0], edges, fr)
            nu_half = field(A, B, Gb, offset=0.5) / sigY
            wh = np.exp(-log_mean_ratio(nu_half, edges, fr))            # may be inf if no half-offset cell is in the support
            wh = np.where(np.isfinite(wh), wh, 0.0)
            ws = np.exp(-log_mean_ratio(nu[:, ::2], edges, fr))
            Nin = np.sum((nu >= lo_all) & (nu < hi_all), axis=1)
            # bound: w <= N min_{x in support} phi/g
            gv = g_density(nu, edges, fr)
            with np.errstate(divide="ignore", invalid="ignore"):
                bnd = N * np.min(np.where(gv > 0, np.exp(logphi(nu)) / gv, np.inf), axis=1)
            for k, v in (("w_mix", w), ("w_mix*F1", w * F1), ("w_mix*F2", w * F2), ("w_mix*Nin", w * Nin), ("w_plain", wp),
                         ("w_plain*F1", wp * F1), ("w_half*F1", wh * F1), ("w_half", wh), ("w_sub*F1", ws * F1), ("w_sub", ws),
                         ("above", (nu.max(axis=1) >= hi_all).astype(float)),
                         ("wmax", np.array([w.max()])), ("w_bound_ok", np.array([float(np.all(w <= bnd * (1 + 1e-12)))]))):
                parts[k].append(v)
        for k in keys:
            if parts[k]:
                acc[k].append(np.concatenate(parts[k]))
    print(f"--- importance sampling, {label}: strata {edges}, {m_per} members each ---")
    res = {}
    for k in ("w_mix", "w_mix*F1", "w_mix*F2", "w_mix*Nin", "w_plain", "w_plain*F1", "w_half", "w_half*F1", "w_sub", "w_sub*F1"):
        res[k] = strat(acc[k]); print(f"  E_q[{k:11s}] = {res[k][0]:.6e} +- {res[k][1]:.1e}")
    wf = np.concatenate(acc["w_mix*F1"])
    print(f"  n_eff/n for w F1 = {wf.sum()**2 / (wf**2).sum() / wf.size:.3f};  max w = {max(a.max() for a in acc['wmax']):.3e};"
          f"  bound w <= N min_supp phi/g holds for all members: {all(a.min() == 1.0 for a in acc['w_bound_ok'])}")
    w_all = np.concatenate(acc["w_mix"])
    print(f"  fraction of members whose nu_max lies ABOVE the support (g(nu_max) = 0, the bound as written is void): "
          f"{np.concatenate(acc['above']).mean():.4f}")
    print(f"  self-normalised Sum(w F1)/Sum(w) = {wf.sum() / w_all.sum():.6e}   (biased by 1/E_q[w] when E_q[w] != 1)")
    return res

def run_bf(edges, c1, c2, m_tot, chunk=200000):
    lo, hi = edges[0][0], edges[-1][1]
    out = {k: [] for k in ("F1", "F2", "S", "F1*S", "F2*S", "F1*O", "O", "Ssub", "F1*Ssub")}
    done = 0
    while done < m_tot:
        m = min(chunk, m_tot - done); done += m
        A, B = draws(m); nu, F1, F2 = functionals(A, B, c1, c2)
        S = np.any((nu >= lo) & (nu < hi), axis=1).astype(float)
        O = ((nu[:, 0] >= lo) & (nu[:, 0] < hi)).astype(float)
        Ss = np.any((nu[:, ::2] >= lo) & (nu[:, ::2] < hi), axis=1).astype(float)
        for k, v in (("F1", F1), ("F2", F2), ("S", S), ("F1*S", F1 * S), ("F2*S", F2 * S), ("F1*O", F1 * O), ("O", O),
                     ("Ssub", Ss), ("F1*Ssub", F1 * Ss)):
            out[k].append(v)
    print(f"--- brute force under p, {m_tot} members ---")
    for k in out:
        v = np.concatenate(out[k]); print(f"  E_p[{k:7s}] = {v.mean():.6e} +- {v.std(ddof=1) / sqrt(v.size):.1e}")

print(f"toy: N = {N} cells, modes 1..{nmax}, sigma_Y = {sigY:.6f}, seed = {SEED}")
# 0. unit variance and translation invariance of the law of nu_x under p
v0 = []
for _ in range(20):
    A, B = draws(200000); nu = field(A, B, Gb) / sigY; v0.append((nu[:, [0, 17, 40]]**2).mean(axis=0))
v0 = np.mean(v0, axis=0)
print(f"under p, 4e6 members: var(nu_x) at x = 0, 17, 40: {v0[0]:.5f} {v0[1]:.5f} {v0[2]:.5f} (expect 1 +- 0.0007)")

print("\n##### CASE LOW: g on [2.5, 5.5), thresholds c1 = 3.0 (CV field), c2 = 3.4 (non-linear functional of another field)")
edges = [(2.5, 3.5), (3.5, 4.5), (4.5, 5.5)]
print(f"exact: N Q(3.0) = {N * Q(3.0):.6e};  N [Q(2.5) - Q(5.5)] = {N * (Q(2.5) - Q(5.5)):.6e};  Q(2.5)-Q(5.5) = {Q(2.5)-Q(5.5):.6e}")
run_bf(edges, 3.0, 3.4, 6000000)
run_is(edges, 400000, 3.0, 3.4, "LOW")

print("\n##### CASE LOW-EDGE: the same g, threshold c1 = 2.5 = nu_lo (cells counted by F1 right at the edge of the support)")
print(f"exact: N Q(2.5) = {N * Q(2.5):.6e}")
run_bf(edges, 2.5, 3.4, 3000000)
run_is(edges, 400000, 2.5, 3.4, "LOW-EDGE")

print("\n##### CASE HIGH: g on [6, 9), threshold c1 = 6.5; c2 = 9.0")
edges = [(6.0, 7.0), (7.0, 8.0), (8.0, 9.0)]
print(f"exact: N Q(6.5) = {N * Q(6.5):.6e};  N [Q(6) - Q(9)] = {N * (Q(6.0) - Q(9.0)):.6e};  union bound on P(S): N Q(6) = {N * Q(6.0):.3e}")
run_is(edges, 400000, 6.5, 9.0, "HIGH")

print("\n##### CASE FULL SUPPORT: g = N(3, 1) (mean shift, section 3.4 row 1): E_q[w] should be 1")
def run_gauss(nub, m_tot, c1, chunk=100000):
    ws, wf = [], []
    done = 0
    while done < m_tot:
        m = min(chunk, m_tot - done); done += m
        A, B = draws(m); nu_t = nub + rng.standard_normal(m)
        A, B = shift(A, B, nu_t); nu, F1, F2 = functionals(A, B, c1, 9.0)
        t = nub * nu - 0.5 * nub**2                      # log g/phi
        tm = t.max(axis=1, keepdims=True)
        w = np.exp(-(tm[:, 0] + np.log(np.mean(np.exp(t - tm), axis=1))))
        ws.append(w); wf.append(w * F1)
    ws = np.concatenate(ws); wf = np.concatenate(wf)
    print(f"  E_q[w] = {ws.mean():.6f} +- {ws.std(ddof=1)/sqrt(ws.size):.1e};  E_q[w F1] = {wf.mean():.6e} +- {wf.std(ddof=1)/sqrt(wf.size):.1e}"
          f"  (exact N Q({c1}) = {N*Q(c1):.6e})")
run_gauss(3.0, 1200000, 3.0)
