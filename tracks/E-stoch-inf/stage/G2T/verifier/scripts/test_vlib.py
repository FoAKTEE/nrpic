"""Analytic tests of vlib.py before it reads any dump (verifier G2T). Writes tests.json and fig_tests.png.

V1 Philox: Random123 known-answer vectors of philox4x64-10 and numpy.random.Philox (whose counter is
   incremented before use) on 200 random counters and keys.
V2 normals: the AGM logarithm against numpy.log on 2000 draws; mean and variance of 40000 normals.
V3 polarisations (N = 32, 64; nmax2 = 64; stencil and continuum): symmetric, traceless, kappa.eps = 0,
   eps:eps' = 2 delta, right-handed (e1, e2, khat).
V4 Fourier: synthesis -> coefficients round trip; Parseval <X^2> = 2 L^-3 sum_H |c|^2.
V5 TT reader: planted c+, cx recovered; TT fraction 1 for a TT field, ~0 for scalar (delta f, kk g) and vector
   (k_i v_j + k_j v_i) fields; box variance 4 L^-3 sum (|c+|^2 + |cx|^2).
V6 R_lin: the real-space sixth-order diagnostic d_i d_j h_ij - lap h_kk (Dx Dy off the diagonal, Dxx on it) of a
   TT field (stencil vector) equals IFFT[sum_a (kappa_a^2 - qq_a^2) h_aa]; control: with the continuum vector the
   same formula misses (the field is then not transverse to kappa).
Usage: python3 test_vlib.py OUTDIR
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vlib  # noqa: E402
import figstyle  # noqa: E402


def main(out):
    res = {}
    # V1
    kat = [((0, 0, 0, 0), (0, 0), (0x16554d9eca36314c, 0xdb20fe9d672d0fdc, 0xd7e772cee186176b, 0x7e68b68aec7ba23b)),
           ((vlib.M64,) * 4, (vlib.M64,) * 2, (0x87b092c3013fe90b, 0x438c3c67be8d0224, 0x9cc7d7c69cd777b6,
                                               0xa09caebf594f0ba0)),
           ((0x243f6a8885a308d3, 0x13198a2e03707344, 0xa4093822299f31d0, 0x082efa98ec4e6c89),
            (0x452821e638d01377, 0xbe5466cf34e90c6c),
            (0xa528f45403e61d95, 0x38c72dbd566e9788, 0xa5a1610e72fd18b5, 0x57bd43b5e52b7fe6))]
    kat_ok = [vlib.philox4x64(c, k) == r for c, k, r in kat]
    rng = np.random.default_rng(1)
    np_ok = 0
    for _ in range(200):
        c = [int(x) for x in rng.integers(0, 2 ** 63, 4)]
        c[0] = max(c[0], 1)
        k = [int(x) for x in rng.integers(0, 2 ** 63, 2)]
        bg = np.random.Philox(counter=[c[0] - 1, c[1], c[2], c[3]], key=k)
        np_ok += tuple(int(x) for x in bg.random_raw(4)) == vlib.philox4x64(tuple(c), tuple(k))
    res["V1"] = dict(kat=kat_ok, numpy_agree=np_ok, of=200, held=all(kat_ok) and np_ok == 200)
    # V2
    devs, zs = [], []
    for i in range(2000):
        a = vlib.normal2(20261115, vlib.stream_word(1), vlib.mode_entity(i % 17, i // 17, 3))
        b = vlib.normal2(20261115, vlib.stream_word(1), vlib.mode_entity(i % 17, i // 17, 3), use_agm=False)
        devs.append(max(abs(a[0] - b[0]), abs(a[1] - b[1])))
    for i in range(20000):
        zs.extend(vlib.normal2(7, vlib.stream_word(2), vlib.mode_entity(i, 0, 0)))
    zs = np.array(zs)
    res["V2"] = dict(max_agm_vs_log=float(max(devs)), mean=float(zs.mean()), var=float(zs.var()),
                     n=len(zs), held=max(devs) < 1e-12 and abs(zs.mean()) < 0.02 and abs(zs.var() - 1) < 0.03)
    # V3
    worst = 0.0
    for N in (32, 64):
        for proj in ("stencil", "continuum"):
            for n in vlib.hemisphere(64):
                ep, ex, kh = vlib.polarisations(n, N, proj)
                kap = vlib.kappa_vec(n, N, proj)
                e = [np.abs(ep - ep.T).max(), np.abs(ex - ex.T).max(), abs(np.trace(ep)), abs(np.trace(ex)),
                     np.abs(ep @ kap).max() / np.linalg.norm(kap), np.abs(ex @ kap).max() / np.linalg.norm(kap),
                     abs(np.sum(ep * ep) - 2), abs(np.sum(ex * ex) - 2), abs(np.sum(ep * ex))]
                worst = max(worst, max(e))
    res["V3"] = dict(worst=float(worst), held=worst < 1e-14)
    # V4, V5, V6 on N = 32, L = 2 pi, nmax2 = 64
    N, L = 32, 2 * np.pi
    dx = L / N
    modes = vlib.hemisphere(64)
    cs = {n: complex(*rng.normal(size=2)) for n in modes}
    X = vlib.synth(cs, N, L)
    C = vlib.coeffs(X, L)
    err = max(abs(C[n[0] % N, n[1] % N, n[2] % N] - c) for n, c in cs.items())
    pars = np.mean(X ** 2) / (2 * L ** -3 * sum(abs(c) ** 2 for c in cs.values())) - 1
    res["V4"] = dict(max_coeff_err=float(err), parseval=float(pars), held=err < 1e-13 and abs(pars) < 1e-13)
    cp = {n: complex(*rng.normal(size=2)) for n in modes}
    cx = {n: complex(*rng.normal(size=2)) for n in modes}
    T = [[np.zeros((N, N, N)) for _ in range(3)] for _ in range(3)]
    for a in range(3):
        for b in range(3):
            T[a][b] = vlib.synth({n: (vlib.polarisations(n, N)[0][a, b] * cp[n]
                                      + vlib.polarisations(n, N)[1][a, b] * cx[n]) for n in modes}, N, L)
    tt = vlib.tt_coeffs(T, L, modes, N)
    errp = max(abs(t[0] - cp[n]) for t, n in zip(tt, modes))
    errx = max(abs(t[1] - cx[n]) for t, n in zip(tt, modes))
    ttfrac = sum(t[3] for t in tt) / sum(t[2] for t in tt)
    var = sum(np.mean(T[a][b] ** 2) for a in range(3) for b in range(3))
    var_ref = 4 * L ** -3 * sum(abs(cp[n]) ** 2 + abs(cx[n]) ** 2 for n in modes)
    # scalar and vector fields
    f = {n: complex(*rng.normal(size=2)) for n in modes}
    g = {n: complex(*rng.normal(size=2)) for n in modes}
    S = [[None] * 3 for _ in range(3)]
    V = [[None] * 3 for _ in range(3)]
    for a in range(3):
        for b in range(3):
            S[a][b] = vlib.synth({n: ((a == b) * f[n] + vlib.polarisations(n, N)[2][a] *
                                      vlib.polarisations(n, N)[2][b] * g[n]) for n in modes}, N, L)
    vv = {}
    for n in modes:
        ep, ex, kh = vlib.polarisations(n, N)
        e1 = np.array([-kh[1], kh[0], 0.0]) if (n[0] or n[1]) else np.array([1.0, 0, 0])
        e1 = e1 / np.linalg.norm(e1)
        vv[n] = (e1 * complex(*rng.normal(size=2)), kh)
    for a in range(3):
        for b in range(3):
            V[a][b] = vlib.synth({n: (vv[n][1][a] * vv[n][0][b] + vv[n][1][b] * vv[n][0][a]) for n in modes}, N, L)
    st = vlib.tt_coeffs(S, L, modes, N)
    vt = vlib.tt_coeffs(V, L, modes, N)
    sfrac = sum(t[3] for t in st) / sum(t[2] for t in st)
    vfrac = sum(t[3] for t in vt) / sum(t[2] for t in vt)
    res["V5"] = dict(err_plus=float(errp), err_cross=float(errx), tt_fraction=float(ttfrac),
                     scalar_tt_fraction=float(sfrac), vector_tt_fraction=float(vfrac),
                     variance_rel=float(var / var_ref - 1),
                     held=max(errp, errx) < 1e-13 and abs(ttfrac - 1) < 1e-13 and sfrac < 1e-28
                     and vfrac < 1e-28 and abs(var / var_ref - 1) < 1e-13)
    # V6
    out6 = {}
    for proj in ("stencil", "continuum"):
        H = [[None] * 3 for _ in range(3)]
        for a in range(3):
            for b in range(3):
                H[a][b] = vlib.synth({n: (vlib.polarisations(n, N, proj)[0][a, b] * cp[n]
                                          + vlib.polarisations(n, N, proj)[1][a, b] * cx[n]) * 1e-6 for n in modes},
                                     N, L)
        Rrs = sum(vlib.dx1(vlib.dx1(H[a][b], b, dx), a, dx) for a in range(3) for b in range(3) if a != b) + \
            sum(vlib.dx2(H[a][a], a, dx) for a in range(3)) - \
            sum(vlib.dx2(H[0][0] + H[1][1] + H[2][2], a, dx) for a in range(3))
        Rsym = vlib.r_lin_symbol([np.fft.fftn(H[a][a]) for a in range(3)], N, dx)
        out6[proj] = dict(rms_R=vlib.rms(Rrs), rel_diff=vlib.rms(Rrs - Rsym) / vlib.rms(Rrs))
        if proj == "stencil":
            keep = (Rrs, Rsym)
    res["V6"] = dict(out6, held=out6["stencil"]["rel_diff"] < 1e-12 and out6["continuum"]["rel_diff"] > 1e-3)
    res["all_held"] = all(v["held"] for k, v in res.items() if k.startswith("V"))
    with open(os.path.join(out, "tests.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=lambda o: bool(o) if isinstance(o, np.bool_) else float(o))
    # figure: V5 per-mode recovery errors and V6 real-space vs symbol R_lin
    figstyle.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 3.0))
    n2 = [n[0] ** 2 + n[1] ** 2 + n[2] ** 2 for n in modes]
    ax[0].semilogy(n2, [abs(t[0] - cp[n]) / abs(cp[n]) + 1e-18 for t, n in zip(tt, modes)], ".", ms=3,
                   label="plus")
    ax[0].semilogy(n2, [abs(t[1] - cx[n]) / abs(cx[n]) + 1e-18 for t, n in zip(tt, modes)], ".", ms=3,
                   label="cross")
    ax[0].semilogy(n2, [t[3] / t[2] + 1e-40 for t in st], "x", ms=3, label="TT share, scalar field")
    ax[0].set_xlabel(r"$|n|^2$")
    ax[0].set_ylabel("relative error / share")
    ax[0].legend(frameon=False, fontsize=7)
    ax[0].set_title("V5 TT reader, N = 32", fontsize=9)
    Rrs, Rsym = keep
    ax[1].plot(Rsym.ravel()[::7], Rrs.ravel()[::7], ".", ms=2)
    ax[1].set_xlabel(r"symbol $\sum_a(\kappa_a^2-qq_a^2)h_{aa}$")
    ax[1].set_ylabel("real-space diagnostic")
    ax[1].set_title("V6 R_lin, stencil vector (rel. diff %.1e)" % out6["stencil"]["rel_diff"], fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_tests.png"), dpi=150)
    print(json.dumps(res, indent=1, default=lambda o: bool(o) if isinstance(o, np.bool_) else float(o)))


if __name__ == "__main__":
    main(sys.argv[1])
