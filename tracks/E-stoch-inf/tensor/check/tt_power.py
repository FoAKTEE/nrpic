#!/usr/bin/env python3
"""Track E's own transverse-traceless (TT) reader for the tensor sector (decision 0057 item 5; stage/G2T).

Written by the lead of E-stoch-inf on 2026-12-01, apart from the spec session's `tensor/spec/ref/` (which it
only compares with, test A7). Conventions of tensor/spec/SPEC.md 4.3, 6.1, 6.2 and 10:

  field   h_ij(x) = L^(-3/2) sum_{n in H} 2 Re[ c_ij(n) e^(i k_n.(x - x0)) ],  c_ij(n) = sum_s eps^s_ij(n) h_q beta^s_n
  coeffs  hhat_ij(n) = FFT[h_ij](n) L^(3/2) / Ncell  (= c_ij(n) for n in H, its conjugate at -n; x0 = 0)
  TT      Lambda_ij,lm = P_il P_jm - (1/2) P_ij P_lm,  P = delta - khat khat,  khat from kappa (stencil or continuum)
  pol.    c^s(n) = (1/2) eps^s_ij(n) hhat_ij(n),  eps by the rule of SPEC 6.2 (built here independently)
  power   Delta(k) = k^3/(2 pi^2) < sum_ij |hhat_ij(n)|^2 >_shell  (expectation P_t = 4 k^3/(2 pi^2) |h_q|^2)
  box     <h_ij h_ij> = L^-3 sum_{all n} sum_ij |hhat_ij(n)|^2   (Parseval)

Arrays are indexed [ix, iy, iz]; `from_dump_order` transposes the [z, y, x] arrays of the dump readers.

    tt_power.py selftest OUT     the analytic tests A1-A8 (g3-style json + figure)
    tt_power.py dump OUT --dump FILE --nghost 4 [--projector stencil|continuum] [--names gt]
                                 TT power of gt_ij - delta_ij (and At_ij) of one dump, per shell
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(TRK, "repro", "figs", "figures"))

COMP = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]


# ---------------------------------------------------------------- lattice
def qh(theta, ng):
    """Symbol of the centred first difference of nghost ng (SPEC 6.1; utils/finite_diff.hpp)."""
    if ng == 2:
        return np.sin(theta)
    if ng == 3:
        return 4.0 / 3.0 * np.sin(theta) - np.sin(2.0 * theta) / 6.0
    if ng == 4:
        return 1.5 * np.sin(theta) - 0.3 * np.sin(2.0 * theta) + np.sin(3.0 * theta) / 30.0
    raise ValueError(ng)


def kappa_1d(N, L, projector, ng):
    n = np.fft.fftfreq(N, d=1.0 / N)
    k = 2.0 * math.pi * n / L
    if projector == "continuum":
        return n, k
    dx = L / N
    return n, qh(k * dx, ng) / dx


def kappa_grid(N, L, projector, ng):
    n, k = kappa_1d(N, L, projector, ng)
    return np.meshgrid(k, k, k, indexing="ij"), np.meshgrid(n, n, n, indexing="ij")


def in_hemisphere(nx, ny, nz):
    return (nx > 0) | ((nx == 0) & (ny > 0)) | ((nx == 0) & (ny == 0) & (nz > 0))


def basis(kap, n):
    """e1, e2, khat for wave vectors kap (M,3) with integer n (M,3), SPEC 6.2, built from cross products."""
    kap = np.asarray(kap, float)
    khat = kap / np.linalg.norm(kap, axis=1)[:, None]
    zhat = np.array([0.0, 0.0, 1.0])
    e1 = np.cross(np.broadcast_to(zhat, khat.shape), khat)          # z x khat
    on_axis = (n[:, 0] == 0) & (n[:, 1] == 0)
    nrm = np.linalg.norm(e1, axis=1)
    e1 = np.where(on_axis[:, None], np.array([1.0, 0.0, 0.0]), e1 / np.where(on_axis, 1.0, nrm)[:, None])
    e2 = np.where(on_axis[:, None], np.array([0.0, 1.0, 0.0]), np.cross(khat, e1))
    return e1, e2, khat


def eps_tensors(kap, n):
    e1, e2, _ = basis(kap, n)
    ep = e1[:, :, None] * e1[:, None, :] - e2[:, :, None] * e2[:, None, :]
    ex = e1[:, :, None] * e2[:, None, :] + e2[:, :, None] * e1[:, None, :]
    return ep, ex


# ---------------------------------------------------------------- transforms
def to_coeffs(h6, L):
    """h6: dict (i,j) -> real array [ix,iy,iz]; returns complex (3,3,N,N,N) hhat_ij(n)."""
    N = next(iter(h6.values())).shape[0]
    norm = L ** 1.5 / N ** 3
    H = np.zeros((3, 3, N, N, N), complex)
    for (i, j), f in h6.items():
        F = np.fft.fftn(f) * norm
        H[i, j] = F
        H[j, i] = F
    return H


def from_coeffs(H, L):
    N = H.shape[-1]
    out = {}
    for (i, j) in COMP:
        out[(i, j)] = np.real(np.fft.ifftn(H[i, j])) * N ** 3 / L ** 1.5
    return out


def tt_project(H, K):
    kx, ky, kz = K
    k2 = kx * kx + ky * ky + kz * kz
    with np.errstate(invalid="ignore", divide="ignore"):
        kh = [np.where(k2 > 0, c / np.sqrt(k2), 0.0) for c in (kx, ky, kz)]
    P = np.empty((3, 3) + kx.shape)
    for i in range(3):
        for j in range(3):
            P[i, j] = (1.0 if i == j else 0.0) - kh[i] * kh[j]
    P[:, :, k2 == 0] = 0.0
    PH = np.einsum("il...,lm...->im...", P, H)
    PHP = np.einsum("im...,mj...->ij...", PH, P)
    tr = np.einsum("lm...,lm...->...", P, H)
    return PHP - 0.5 * P * tr[None, None]


def shell_power(H, N, L, nmax2=None, min_count=1):
    n = np.fft.fftfreq(N, d=1.0 / N)
    nx, ny, nz = np.meshgrid(n, n, n, indexing="ij")
    n2 = (nx * nx + ny * ny + nz * nz).astype(int)
    S = np.sum(np.abs(H) ** 2, axis=(0, 1))
    sel = n2 > 0
    if nmax2 is not None:
        sel &= n2 <= nmax2
    q2 = n2[sel]
    vals = S[sel]
    u, inv, cnt = np.unique(q2, return_inverse=True, return_counts=True)
    mean = np.bincount(inv, weights=vals) / cnt
    k = 2.0 * math.pi * np.sqrt(u) / L
    D = k ** 3 / (2.0 * math.pi ** 2) * mean
    keep = cnt >= min_count
    return dict(n2=u[keep], k=k[keep], count_all=cnt[keep], Delta=D[keep])


def box_variance(H, L):
    return float(np.sum(np.abs(H) ** 2) / L ** 3)


def pol_amplitudes(H, nlist, kap):
    """c^+, c^x at the integer vectors nlist (M,3) (hemisphere), with eps built from kap (M,3)."""
    N = H.shape[-1]
    ep, ex = eps_tensors(kap, nlist)
    idx = tuple((nlist[:, d] % N) for d in range(3))
    Hn = H[:, :, idx[0], idx[1], idx[2]]                       # (3,3,M)
    cp = 0.5 * np.einsum("mij,ijm->m", ep, Hn)
    cx = 0.5 * np.einsum("mij,ijm->m", ex, Hn)
    return cp, cx


# ---------------------------------------------------------------- synthesis (tests only)
def hemisphere_list(nmax2):
    m = int(math.isqrt(nmax2))
    r = np.arange(-m, m + 1)
    g = np.stack(np.meshgrid(r, r, r, indexing="ij"), -1).reshape(-1, 3)
    n2 = (g * g).sum(1)
    sel = in_hemisphere(g[:, 0], g[:, 1], g[:, 2]) & (n2 > 0) & (n2 <= nmax2)
    return g[sel]


def kappa_of_list(nlist, N, L, projector, ng):
    k = 2.0 * math.pi * nlist / L
    if projector == "continuum":
        return k
    dx = L / N
    return qh(k * dx, ng) / dx


def synth(N, L, nlist, coeffs3x3):
    """Place c_ij(n) (M,3,3) at n and its conjugate at -n; return hhat (3,3,N,N,N)."""
    H = np.zeros((3, 3, N, N, N), complex)
    i0, i1, i2 = (nlist[:, d] % N for d in range(3))
    j0, j1, j2 = ((-nlist[:, d]) % N for d in range(3))
    for i in range(3):
        for j in range(3):
            H[i, j, i0, i1, i2] = coeffs3x3[:, i, j]
            H[i, j, j0, j1, j2] = np.conj(coeffs3x3[:, i, j])
    return H


def real_space_direct(x, nlist, kvec, coeffs3x3, L):
    """h_ij at points x (P,3) by the sum of SPEC 4.3 (x0 = 0), no FFT."""
    ph = np.exp(1j * (x @ (2.0 * math.pi * nlist.T / L)))       # continuum k in the exponent
    return L ** -1.5 * 2.0 * np.real(np.einsum("pm,mij->pij", ph, coeffs3x3))


def read_modefile(path):
    rows = np.loadtxt(path, comments="#")
    return {int(r[0]): complex(r[1], r[2]) for r in rows}


# ---------------------------------------------------------------- self test
def selftest(out):
    import figstyle as fs
    import matplotlib.pyplot as plt
    rng = np.random.default_rng(20261201)
    L = 2.0 * math.pi
    res = {}

    # A1 plane wave
    N = 32
    n0 = np.array([[1, 2, 3]])
    k0 = kappa_of_list(n0, N, L, "continuum", 4)
    ep, ex = eps_tensors(k0, n0)
    A = 1e-5
    H = synth(N, L, n0, (A * ep).astype(complex))
    K, _ = kappa_grid(N, L, "continuum", 4)
    T = tt_project(H, K)
    cp, cx = pol_amplitudes(H, n0, k0)
    res["A1"] = dict(cplus_rel_err=float(abs(cp[0] - A) / A), ccross_rel=float(abs(cx[0]) / A),
                     tt_fraction_minus_1=float(box_variance(T, L) / box_variance(H, L) - 1.0))

    # A2 scalar-type and A3 vector-type random fields (continuum kappa), and A6 with the stencil
    for tag, proj in (("continuum", "continuum"), ("stencil", "stencil")):
        K, _ = kappa_grid(N, L, proj, 4)
        k2 = sum(c * c for c in K)
        with np.errstate(invalid="ignore", divide="ignore"):
            kh = [np.where(k2 > 0, c / np.sqrt(k2), 0.0) for c in K]
        f = np.fft.fftn(rng.standard_normal((N, N, N)))
        Hs = np.zeros((3, 3, N, N, N), complex)
        for i in range(3):
            for j in range(3):
                Hs[i, j] = (kh[i] * kh[j] - (1.0 / 3.0 if i == j else 0.0) * (k2 > 0)) * f
        v = [np.fft.fftn(rng.standard_normal((N, N, N))) for _ in range(3)]
        vdk = sum(v[i] * kh[i] for i in range(3))
        v = [v[i] - vdk * kh[i] for i in range(3)]                  # transverse vector
        Hv = np.zeros((3, 3, N, N, N), complex)
        for i in range(3):
            for j in range(3):
                Hv[i, j] = kh[i] * v[j] + kh[j] * v[i]
        res[f"A2_scalar_{tag}"] = float(box_variance(tt_project(Hs, K), L) / box_variance(Hs, L))
        res[f"A3_vector_{tag}"] = float(box_variance(tt_project(Hv, K), L) / box_variance(Hv, L))

    # A4 Gaussian TT realisation with the tensor mode file spectrum (SR deck, nmax2 = 64), stencil kappa, nghost 4
    N, nmax2, ng = 64, 64, 4
    mf = read_modefile(os.path.join(TRK, "tensor", "spec", "modes", "modes_tensor_sr_n64.txt"))
    nl = hemisphere_list(nmax2)
    n2l = (nl * nl).sum(1)
    hq = np.array([mf[int(q)] for q in n2l])
    kap = kappa_of_list(nl, N, L, "stencil", ng)
    ep, ex = eps_tensors(kap, nl)
    bp = (rng.standard_normal(len(nl)) + 1j * rng.standard_normal(len(nl))) / math.sqrt(2.0)
    bx = (rng.standard_normal(len(nl)) + 1j * rng.standard_normal(len(nl))) / math.sqrt(2.0)
    C = ep * (hq * bp)[:, None, None] + ex * (hq * bx)[:, None, None]
    H = synth(N, L, nl, C)
    h6 = from_coeffs(H, L)
    H2 = to_coeffs(h6, L)                                            # round trip through real space
    K, _ = kappa_grid(N, L, "stencil", ng)
    T = tt_project(H2, K)
    cp, cx = pol_amplitudes(H2, nl, kap)
    # the realisation's own sum: L^-3 sum_all |hhat|^2 = L^-3 * 2 * sum_H 2 |h_q|^2 (|b+|^2 + |bx|^2)
    own = 4.0 / L ** 3 * float(np.sum(np.abs(hq) ** 2 * (np.abs(bp) ** 2 + np.abs(bx) ** 2)))
    box_real = float(np.mean(sum((1.0 if i == j else 2.0) * h6[(i, j)] ** 2 for (i, j) in COMP)))
    sp = shell_power(T, N, L, nmax2=nmax2)
    q2u, cntH = np.unique(n2l, return_counts=True)
    expect = np.array([4.0 * (2 * math.pi * math.sqrt(q) / L) ** 3 / (2 * math.pi ** 2) * abs(mf[int(q)]) ** 2
                       for q in sp["n2"]])
    ratio = sp["Delta"] / expect
    sd = 1.0 / np.sqrt(2.0 * cntH)
    z = (ratio - 1.0) / sd
    res["A4"] = dict(beta_plus_max_rel_err=float(np.max(np.abs(cp / hq - bp))),
                     beta_cross_max_rel_err=float(np.max(np.abs(cx / hq - bx))),
                     box_parseval_over_own_minus_1=float(box_variance(H2, L) / own - 1.0),
                     box_realspace_over_own_minus_1=float(box_real / own - 1.0),
                     tt_fraction_minus_1=float(box_variance(T, L) / box_variance(H2, L) - 1.0),
                     shells=int(len(ratio)), chi2_per_shell=float(np.mean(z ** 2)), max_abs_z=float(np.max(np.abs(z))))

    # A5 mixture: TT + scalar + vector, recover the TT part
    K2 = sum(c * c for c in K)
    with np.errstate(invalid="ignore", divide="ignore"):
        kh = [np.where(K2 > 0, c / np.sqrt(K2), 0.0) for c in K]
    f = np.fft.fftn(rng.standard_normal((N, N, N))) * 1e-5 * L ** 1.5 / N ** 3
    Hm = H2.copy()
    for i in range(3):
        for j in range(3):
            Hm[i, j] = Hm[i, j] + (kh[i] * kh[j] - (1.0 / 3.0 if i == j else 0.0) * (K2 > 0)) * f
    Tm = tt_project(Hm, K)
    res["A5"] = dict(scalar_over_tt_power=float(box_variance(Hm - H2, L) / box_variance(H2, L)),
                     tt_recovered_rel_err=float(math.sqrt(box_variance(Tm - T, L) / box_variance(T, L))))

    # A6 kappa mismatch: the stencil-built field read with the continuum projector
    Kc, _ = kappa_grid(N, L, "continuum", ng)
    Tc = tt_project(H2, Kc)
    sc = shell_power(H2 - Tc, N, L, nmax2=nmax2)
    st = shell_power(H2, N, L, nmax2=nmax2)
    res["A6"] = dict(leak_fraction_total=float(box_variance(H2 - Tc, L) / box_variance(H2, L)),
                     leak_fraction_top_shell=float(sc["Delta"][-1] / st["Delta"][-1]),
                     leak_fraction_stencil=float(box_variance(H2 - T, L) / box_variance(H2, L)))

    # A7 the polarisation rule against the spec session's tensor_ref.polarisations (independent code)
    sys.path.insert(0, os.path.join(TRK, "tensor", "spec", "ref"))
    import tensor_ref as tr
    worst = {}
    for proj, g in (("stencil", 4), ("stencil", 3), ("stencil", 2), ("continuum", 4)):
        nlb = hemisphere_list(4096)
        kb = kappa_of_list(nlb, 256, L, proj, g)
        a_p, a_x = eps_tensors(kb, nlb)
        b_p, b_x, *_ = tr.polarisations(kb, nlb)
        worst[f"{proj}_ng{g}"] = float(max(np.max(np.abs(a_p - b_p)), np.max(np.abs(a_x - b_x))))
    res["A7"] = dict(modes=int(len(nlb)), max_abs_diff=worst)

    # A8 the FFT normalisation against the direct sum of SPEC 4.3 at 200 random cells
    pts = rng.integers(0, N, size=(200, 3))
    x = pts * (L / N)
    d = real_space_direct(x, nl, None, C, L)
    f6 = np.stack([h6[c][pts[:, 0], pts[:, 1], pts[:, 2]] for c in COMP], 1)
    d6 = np.stack([d[:, i, j] for (i, j) in COMP], 1)
    res["A8"] = dict(max_abs_diff_over_rms=float(np.max(np.abs(f6 - d6)) / np.sqrt(np.mean(d6 ** 2))))

    os.makedirs(out, exist_ok=True)
    json.dump(res, open(os.path.join(out, "tt_selftest.json"), "w"), indent=1)

    fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 2.7))
    ax[0].errorbar(np.sqrt(sp["n2"]), ratio, yerr=sd, fmt="o", ms=3, color=fs.PAL["red"], lw=0.8,
                   label=r"$\Delta[h^{\rm TT}]$ / expectation, one realisation")
    ax[0].axhline(1.0, **fs.GUIDE)
    ax[0].set_xlabel(r"$|n|$")
    ax[0].set_ylabel("ratio")
    ax[0].legend(fontsize=6.5, frameon=False)
    ax[1].semilogy(np.sqrt(sc["n2"]), sc["Delta"] / st["Delta"], "s", ms=3, color=fs.PAL["blue"],
                   label="stencil-built field, continuum projector")
    sx = shell_power(H2 - T, N, L, nmax2=nmax2)
    ax[1].semilogy(np.sqrt(sx["n2"]), np.maximum(sx["Delta"] / st["Delta"], 1e-36), "o", ms=3, color=fs.PAL["red"],
                   label="stencil-built field, stencil projector")
    ax[1].set_xlabel(r"$|n|$")
    ax[1].set_ylabel("non-TT power fraction")
    ax[1].legend(fontsize=6.5, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_tt_selftest"))
    plt.close(fig)
    print(json.dumps(res, indent=1))


def dump_mode(a):
    sys.path.insert(0, os.path.join(TRK, "ladder", "scripts"))
    import ladder_lib as ll
    names = ["gt_xx", "gt_xy", "gt_xz", "gt_yy", "gt_yz", "gt_zz"]
    hdr, f = ll.read_dump(a.dump, names)
    N = f[names[0]].shape[0]
    L = a.box
    h6 = {c: np.transpose(f[nm], (2, 1, 0)) - (1.0 if c[0] == c[1] else 0.0) for c, nm in zip(COMP, names)}
    H = to_coeffs(h6, L)
    K, _ = kappa_grid(N, L, a.projector, a.nghost)
    T = tt_project(H, K)
    sp = shell_power(T, N, L)
    tot = shell_power(H, N, L)
    os.makedirs(a.out, exist_ok=True)
    json.dump(dict(dump=a.dump, N=N, L=L, projector=a.projector, nghost=a.nghost,
                   box_var=box_variance(H, L), box_var_tt=box_variance(T, L),
                   n2=sp["n2"].tolist(), Delta_tt=sp["Delta"].tolist(), Delta_all=tot["Delta"].tolist(),
                   count=sp["count_all"].tolist()), open(os.path.join(a.out, "tt_dump.json"), "w"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=("selftest", "dump"))
    ap.add_argument("out")
    ap.add_argument("--dump")
    ap.add_argument("--box", type=float, default=2.0 * math.pi)
    ap.add_argument("--nghost", type=int, default=4)
    ap.add_argument("--projector", default="stencil")
    a = ap.parse_args()
    if a.mode == "selftest":
        selftest(a.out)
    else:
        dump_mode(a)


if __name__ == "__main__":
    main()
