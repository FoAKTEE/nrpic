#!/usr/bin/env python3
"""future/round1 (Track E): the F1 pair reader of PLAN.md section 6, A-B1 (F1-a1, F1-a2).

For two members that differ only in the scalar mode scale (s = 1 and s = 1/2, same seed), per shell |n|^2 and per
direction class at one dump:
  Q = P_TT(s = 1) / P_TT(s = 1/2)  of the TT part of gt_ij - delta_ij (stencil projector, tensor/check/tt_power.py);
  class: "induced" if 15 <= Q <= 17, "leak" if 3.8 <= Q <= 4.2, else "mixed";
  P_ind(1) = (16/12) (P(1) - 4 P(1/2))  (two-term model P(s) = s^2 P_lin + s^4 P_ind, no cross term).
Direction classes (F1-a2): axis (n,0,0), body diagonal (n,n,n), face diagonal (n,n,0), generic; the first two are
where the static stencil leak vanishes to rounding.

    f1pair.py selftest OUT                         analytic tests (below), json and figure
    f1pair.py pair OUT --one DUMP1 --half DUMP2 [--box L] [--nghost 4] [--nmax2 1024]

Self-test: synthetic TT fields h(s) = s A + s^2 B on 32^3 with A on shells |n|^2 in [1, 8] (linear only) and B on
shells [9, 16] (quadratic only) gives Q = 4 and 16 to rounding; on shells [17, 24] both, with B = i c A per mode
(a quarter-period phase, so the cross term vanishes per mode), the solved P_ind equals the planted |c|^2 P_A to
rounding and Q = (1 + |c|^2)/(1/4 + |c|^2/16).
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(TRK, "tensor", "check"))
sys.path.insert(0, HERE)
import tt_power as tp  # noqa: E402


def classes(N):
    n = np.fft.fftfreq(N, d=1.0 / N).astype(int)
    nx, ny, nz = np.meshgrid(n, n, n, indexing="ij")
    a = np.sort(np.abs(np.stack([nx, ny, nz])), axis=0)       # sorted |components|: a0 <= a1 <= a2
    axis = (a[0] == 0) & (a[1] == 0) & (a[2] > 0)
    diag = (a[0] > 0) & (a[0] == a[1]) & (a[1] == a[2])
    face = (a[0] == 0) & (a[1] > 0) & (a[1] == a[2])
    gen = ~(axis | diag | face)
    n2 = (nx * nx + ny * ny + nz * nz).astype(int)
    return n2, dict(axis=axis, diag=diag, face=face, generic=gen)


def shell_class_power(T, n2, mask, nmax2):
    S = np.sum(np.abs(T) ** 2, axis=(0, 1))
    sel = mask & (n2 > 0) & (n2 <= nmax2)
    u, inv, cnt = np.unique(n2[sel], return_inverse=True, return_counts=True)
    return u, np.bincount(inv, weights=S[sel]) / cnt, cnt


def pair_table(T1, Th, nmax2):
    N = T1.shape[-1]
    n2, cl = classes(N)
    out = {}
    for name, mask in cl.items():
        u, p1, cnt = shell_class_power(T1, n2, mask, nmax2)
        u2, ph, _ = shell_class_power(Th, n2, mask, nmax2)
        assert np.array_equal(u, u2)
        with np.errstate(divide="ignore", invalid="ignore"):
            q = p1 / ph
        pind = (16.0 / 12.0) * (p1 - 4.0 * ph)
        kind = np.where((q >= 15) & (q <= 17), "induced", np.where((q >= 3.8) & (q <= 4.2), "leak", "mixed"))
        out[name] = dict(n2=u.tolist(), count=cnt.tolist(), P1=p1.tolist(), Phalf=ph.tolist(), Q=q.tolist(),
                         P_ind=pind.tolist(), kind=kind.tolist())
    return out


def tt_of(h6, L, ng):
    H = tp.to_coeffs(h6, L)
    N = H.shape[-1]
    K, _ = tp.kappa_grid(N, L, "stencil", ng)
    return tp.tt_project(H, K)


def selftest(out):
    rng = np.random.default_rng(20261201)
    N, L, ng = 32, 2.0 * math.pi, 4
    K, _ = tp.kappa_grid(N, L, "stencil", ng)
    n2, _ = classes(N)
    # random symmetric coefficients, made TT with the stencil projector, Hermitian by construction of a real field
    def field(lo, hi, scale=1.0):
        H = np.zeros((3, 3, N, N, N), complex)
        sel = (n2 >= lo) & (n2 <= hi)
        for (i, j) in tp.COMP:
            z = (rng.normal(size=(N, N, N)) + 1j * rng.normal(size=(N, N, N))) * scale
            H[i, j] = np.where(sel, z, 0.0)
            H[j, i] = H[i, j]
        T = tp.tt_project(H, K)
        h = tp.from_coeffs(T, L)                          # real part: Hermitian-symmetrised field
        return tp.to_coeffs(h, L)
    A = field(1, 8)
    B = field(9, 16)
    C = field(17, 24)
    c = 0.7
    res = {}
    def make(s):
        H = s * A + s * s * B + s * C + s * s * (1j * c) * C
        return tp.tt_project(H, K)
    tab = pair_table(make(1.0), make(0.5), 24)
    allq = {}
    for cls in tab.values():
        for n, q, pi_, p1 in zip(cls["n2"], cls["Q"], cls["P_ind"], cls["P1"]):
            allq.setdefault(n, []).append((q, pi_, p1))
    lin = [q for n, v in allq.items() if n <= 8 for q, _, _ in v]
    quad = [q for n, v in allq.items() if 9 <= n <= 16 for q, _, _ in v]
    qmix = (1 + c * c) / (0.25 + c * c / 16)
    mix = [q for n, v in allq.items() if 17 <= n <= 24 for q, _, _ in v]
    pind_rel = [abs(pi_ - c * c * p1 / (1 + c * c)) / (c * c * p1 / (1 + c * c))
                for n, v in allq.items() if 17 <= n <= 24 for _, pi_, p1 in v]
    res["A1_linear_Q"] = dict(max_dev=float(np.max(np.abs(np.array(lin) - 4.0))), ok=bool(np.max(np.abs(np.array(lin) - 4.0)) < 1e-9))
    res["A2_quadratic_Q"] = dict(max_dev=float(np.max(np.abs(np.array(quad) - 16.0))), ok=bool(np.max(np.abs(np.array(quad) - 16.0)) < 1e-9))
    res["A3_mixed_Q"] = dict(expected=qmix, max_dev=float(np.max(np.abs(np.array(mix) - qmix))), ok=bool(np.max(np.abs(np.array(mix) - qmix)) < 1e-9))
    res["A4_mixed_Pind"] = dict(max_rel=float(np.max(pind_rel)), ok=bool(np.max(pind_rel) < 1e-9))
    res["classes_present"] = {k: len(v["n2"]) for k, v in tab.items()}
    res["all_ok"] = all(v["ok"] for k, v in res.items() if isinstance(v, dict) and "ok" in v)
    os.makedirs(out, exist_ok=True)
    json.dump(res, open(os.path.join(out, "f1pair_selftest.json"), "w"), indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle
    if hasattr(figstyle, "use_style"):
        figstyle.use_style()
    fig, ax = plt.subplots(figsize=(5.0, 3.4))
    for name, mk in (("axis", "o"), ("diag", "s"), ("face", "^"), ("generic", ".")):
        ax.plot(tab[name]["n2"], tab[name]["Q"], mk, ms=4, label=name)
    for y in (4.0, 16.0, qmix):
        ax.axhline(y, color="0.6", lw=0.6, ls="--")
    ax.set_xlabel(r"$|n|^2$")
    ax.set_ylabel(r"$Q = P_{TT}(1)/P_{TT}(1/2)$")
    ax.set_title("f1pair self-test: linear, quadratic, mixed shells", fontsize=8)
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_f1pair_selftest.png"), dpi=150)
    print(json.dumps(res, indent=1))
    return 0 if res["all_ok"] else 1


def read_gt(path, L):
    sys.path.insert(0, os.path.join(TRK, "ladder", "scripts"))
    import ladder_lib as ll
    # The release dumps name the conformal metric gxx..gzz (as tensor/check/tcheck.py reads it); the first
    # version of this reader asked for gt_xx and failed on q0147 (run E-20261202-124725-7b191e7).
    have = ll.read_header(path)["names"]
    names = ["gxx", "gxy", "gxz", "gyy", "gyz", "gzz"] if "gxx" in have else \
        ["gt_xx", "gt_xy", "gt_xz", "gt_yy", "gt_yz", "gt_zz"]
    hdr, f = ll.read_dump(path, names)
    return {c: np.transpose(f[nm], (2, 1, 0)) - (1.0 if c[0] == c[1] else 0.0) for c, nm in zip(tp.COMP, names)}


def pair(a):
    T1 = tt_of(read_gt(a.one, a.box), a.box, a.nghost)
    Th = tt_of(read_gt(a.half, a.box), a.box, a.nghost)
    tab = pair_table(T1, Th, a.nmax2)
    os.makedirs(a.out, exist_ok=True)
    json.dump(dict(one=a.one, half=a.half, box=a.box, nmax2=a.nmax2, classes=tab),
              open(os.path.join(a.out, "f1pair.json"), "w"), indent=1)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("selftest")
    s.add_argument("out")
    p = sub.add_parser("pair")
    p.add_argument("out")
    p.add_argument("--one", required=True)
    p.add_argument("--half", required=True)
    p.add_argument("--box", type=float, default=2.0 * math.pi)
    p.add_argument("--nghost", type=int, default=4)
    p.add_argument("--nmax2", type=int, default=1024)
    a = ap.parse_args()
    if a.cmd == "selftest":
        sys.exit(selftest(a.out))
    pair(a)


if __name__ == "__main__":
    main()
