#!/usr/bin/env python3
"""future/round1 (Track E): reader of the 256^3 SIGN PAIR of JOURNAL entry 6 (decision 0074 items 4(b), 4(c), 5(b)).

Two members that differ only in the sign of every scalar source (noise_mode_scale = +1 and -1, same seed and modes):
    E = (g(+) + g(-))/2 - delta     (even in the sign: second order and above)
    O = (g(+) - g(-))/2             (odd in the sign: first order, here the stencil leak alone, and third order)
of the conformal metric g_ij (dump names gxx..gzz), TT part with the stencil projector of nghost 4 (the projector of
f1pair.py and tensor/check/tt_power.py, so the 128^3 numbers of entry 4 are on the same footing). Per shell |n|^2 and
direction class (axis, body diagonal, face diagonal, generic; f1pair.classes) it records
    P_E, P_O, X = Re sum TT(E) TT(O)^*   (so P(+) = P_E + P_O + 2X, P(-) = P_E + P_O - 2X)
and, for a reference dump (the 128^3 s = 1 member of q0147), its P_TT of g - delta on the same classes.

    pair256.py selftest OUT [--n 32]
    pair256.py read OUT --plus DUMP --minus DUMP --ref DUMP [--box L] [--nghost 4] [--nmax2-ref N] [--nmax2 N]
    pair256.py judge OUT                    (entry 6 (b)-(d) as written, figure fig_pair256.png)

Self-test (JOURNAL entry 7): synthetic fields on N^3 written as NRSFDMP2 dumps of two MeshBlocks each and read back
through the same path as the runs: h(s) = s A + s^2 B + s^2 C, A and B TT on every shell, C a trace plus a stencil-
longitudinal part. T1: P_E = TT power of B, P_O = TT power of A; T2: C leaves no trace; T3: P_E + P_O + 2X = power of
h(+1) read directly; T4: the classes partition every shell. Tolerance 1e-10 relative.
"""
import argparse
import json
import math
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(TRK, "tensor", "check"))
sys.path.insert(0, os.path.join(TRK, "ladder", "scripts"))
sys.path.insert(0, HERE)
import tt_power as tp  # noqa: E402
import ladder_lib as ll  # noqa: E402
from f1pair import classes  # noqa: E402

GNAMES = ["gxx", "gxy", "gxz", "gyy", "gyz", "gzz"]


# ------------------------------------------------------------------------------------------------ reading
def read_metric(path):
    """g_ij of a dump as arrays [ix, iy, iz] (the FFT axis order of tt_power)."""
    hdr, f = ll.read_dump(path, GNAMES)
    return hdr, {c: np.transpose(f[nm], (2, 1, 0)) for c, nm in zip(tp.COMP, GNAMES)}


def tt_coeffs(h6, L, ng):
    H = tp.to_coeffs(h6, L)
    N = H.shape[-1]
    K, _ = tp.kappa_grid(N, L, "stencil", ng)
    T = tp.tt_project(H, K)
    del H, K
    return T


def class_sums(S, n2, cl, nmax2):
    """Mean of the per-vector quantity S over each class-shell with 0 < |n|^2 <= nmax2."""
    out = {}
    for name, mask in cl.items():
        sel = mask & (n2 > 0) & (n2 <= nmax2)
        u, inv, cnt = np.unique(n2[sel], return_inverse=True, return_counts=True)
        out[name] = dict(n2=u.tolist(), count=cnt.tolist(), mean=(np.bincount(inv, weights=S[sel]) / cnt).tolist())
    return out


def pair_tables(gp, gm, L, ng, nmax2):
    N = gp[(0, 0)].shape[0]
    e6 = {c: 0.5 * (gp[c] + gm[c]) - (1.0 if c[0] == c[1] else 0.0) for c in tp.COMP}
    o6 = {c: 0.5 * (gp[c] - gm[c]) for c in tp.COMP}
    TE = tt_coeffs(e6, L, ng)
    del e6
    TO = tt_coeffs(o6, L, ng)
    del o6
    n2, cl = classes(N)
    SE = np.sum(np.abs(TE) ** 2, axis=(0, 1))
    SO = np.sum(np.abs(TO) ** 2, axis=(0, 1))
    SX = np.sum(np.real(TE * np.conj(TO)), axis=(0, 1))
    del TE, TO
    tE, tO, tX = (class_sums(S, n2, cl, nmax2) for S in (SE, SO, SX))
    tab = {}
    for name in cl:
        assert tE[name]["n2"] == tO[name]["n2"] == tX[name]["n2"]
        tab[name] = dict(n2=tE[name]["n2"], count=tE[name]["count"], PE=tE[name]["mean"], PO=tO[name]["mean"],
                         X=tX[name]["mean"])
    return tab


def single_table(g, L, ng, nmax2):
    N = g[(0, 0)].shape[0]
    h6 = {c: g[c] - (1.0 if c[0] == c[1] else 0.0) for c in tp.COMP}
    T = tt_coeffs(h6, L, ng)
    n2, cl = classes(N)
    S = np.sum(np.abs(T) ** 2, axis=(0, 1))
    t = class_sums(S, n2, cl, nmax2)
    return {k: dict(n2=v["n2"], count=v["count"], P=v["mean"]) for k, v in t.items()}


# ------------------------------------------------------------------------------------------------ self-test
def write_dump(path, fields, names, nblk3=2, time=1.0, cycle=0):
    """NRSFDMP2 writer for the self-test: fields[name] as [ix, iy, iz], split into nblk3 MeshBlocks along x3."""
    N = fields[names[0]].shape[0]
    nb = N // nblk3
    with open(path, "wb") as fp:
        fp.write(b"NRSFDMP2")
        fp.write(struct.pack("<7q", nblk3, N, N, nb, len(names), cycle, 0))
        fp.write(struct.pack("<d", time))
        for nm in names:
            fp.write(nm.encode().ljust(16, b"\0"))
        for b in range(nblk3):
            fp.write(struct.pack("<4q", 0, 0, 0, b))
            fp.write(b"\0" * 48)
            for nm in names:
                zyx = np.transpose(fields[nm], (2, 1, 0))[b * nb:(b + 1) * nb]       # [z, y, x], x fastest
                fp.write(np.ascontiguousarray(zyx, dtype="<f8").tobytes())


def selftest(a):
    rng = np.random.default_rng(20261204)
    N, L, ng = a.n, 2.0 * math.pi, 4
    K, _ = tp.kappa_grid(N, L, "stencil", ng)
    n2, cl = classes(N)
    nmax2 = 3 * (N // 2) ** 2

    def real_tt(scale):
        H = np.zeros((3, 3, N, N, N), complex)
        for (i, j) in tp.COMP:
            z = (rng.normal(size=(N, N, N)) + 1j * rng.normal(size=(N, N, N))) * scale
            H[i, j] = z
            H[j, i] = z
        h = tp.from_coeffs(tp.tt_project(H, K), L)      # real field (Hermitian part of the TT coefficients)
        return h

    A = real_tt(1.0e-3)
    B = real_tt(0.4e-3)
    # C: a trace psi delta_ij plus a stencil-longitudinal kappa_i kappa_j chi, both real
    psi = np.real(np.fft.ifftn(np.fft.fftn(rng.normal(size=(N, N, N)))) * 1e-3)
    chihat = np.fft.fftn(rng.normal(size=(N, N, N))) * 1e-5
    kk = [K[0], K[1], K[2]]
    C = {}
    for (i, j) in tp.COMP:
        lon = np.real(np.fft.ifftn(kk[i] * kk[j] * chihat))
        C[(i, j)] = lon + (psi if i == j else 0.0)

    def metric(s):
        return {nm: (1.0 if c[0] == c[1] else 0.0) + s * A[c] + s * s * B[c] + s * s * C[c]
                for c, nm in zip(tp.COMP, GNAMES)}

    os.makedirs(a.out, exist_ok=True)
    pth = {s: os.path.join(a.out, f"synthetic_{nm}.dump") for s, nm in ((1, "plus"), (-1, "minus"))}
    for s, p in pth.items():
        f = metric(float(s))
        f["phi"] = np.zeros((N, N, N))                    # an extra variable before the metric, as in the runs
        write_dump(p, f, ["phi"] + GNAMES)
    _, gp = read_metric(pth[1])
    _, gm = read_metric(pth[-1])
    tab = pair_tables(gp, gm, L, ng, nmax2)
    ref = single_table(gp, L, ng, nmax2)
    # planted powers, computed without the dump path
    plantA = single_table({c: (1.0 if c[0] == c[1] else 0.0) + A[c] for c in tp.COMP}, L, ng, nmax2)
    plantB = single_table({c: (1.0 if c[0] == c[1] else 0.0) + B[c] for c in tp.COMP}, L, ng, nmax2)
    Cpow = single_table({c: (1.0 if c[0] == c[1] else 0.0) + C[c] for c in tp.COMP}, L, ng, nmax2)

    def maxrel(x, y):
        x, y = np.asarray(x), np.asarray(y)
        return float(np.max(np.abs(x - y) / np.maximum(np.abs(y), 1e-300)))
    res = {}
    t1e = max(maxrel(tab[k]["PE"], plantB[k]["P"]) for k in tab)
    t1o = max(maxrel(tab[k]["PO"], plantA[k]["P"]) for k in tab)
    res["T1_PE_eq_B"] = dict(max_rel=t1e, ok=t1e < 1e-10)
    res["T1_PO_eq_A"] = dict(max_rel=t1o, ok=t1o < 1e-10)
    cmax = max(max(v["P"]) for v in Cpow.values())
    bmin = min(min(v["P"]) for v in plantB.values())
    res["T2_C_removed"] = dict(max_TT_power_of_C=cmax, min_planted_B=bmin, ok=cmax < 1e-10 * bmin)
    t3 = max(maxrel(np.array(tab[k]["PE"]) + np.array(tab[k]["PO"]) + 2 * np.array(tab[k]["X"]), ref[k]["P"])
             for k in tab)
    res["T3_Pplus_reconstructed"] = dict(max_rel=t3, ok=t3 < 1e-10)
    tot = np.bincount(n2[(n2 > 0) & (n2 <= nmax2)])
    cnt = np.zeros_like(tot)
    for k in tab:
        np.add.at(cnt, np.array(tab[k]["n2"], int), np.array(tab[k]["count"], int))
    res["T4_partition"] = dict(ok=bool(np.array_equal(cnt, tot)), shells=int(np.count_nonzero(tot)),
                               classes={k: len(v["n2"]) for k, v in tab.items()})
    res["all_ok"] = all(v["ok"] for v in res.values() if isinstance(v, dict))
    json.dump(res, open(os.path.join(a.out, "pair256_selftest.json"), "w"), indent=1)
    for p in pth.values():
        os.remove(p)
    # figure: planted against read, per class
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, os.path.join(TRK, "repro", "figs", "figures"))
    import figstyle as fs
    if hasattr(fs, "use_style"):
        fs.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(7.0, 3.0))
    for name, mk in (("axis", "o"), ("diag", "s"), ("face", "^"), ("generic", ".")):
        ax[0].loglog(plantB[name]["P"], tab[name]["PE"], mk, ms=3, label=f"E {name}")
        ax[0].loglog(plantA[name]["P"], tab[name]["PO"], mk, ms=3, mfc="none", label=f"O {name}")
        r = np.abs(np.array(tab[name]["PE"]) / np.array(plantB[name]["P"]) - 1) + 1e-17
        ax[1].semilogy(tab[name]["n2"], r, mk, ms=3, label=name)
    lo = min(ax[0].get_xlim()[0], ax[0].get_ylim()[0])
    hi = max(ax[0].get_xlim()[1], ax[0].get_ylim()[1])
    ax[0].plot([lo, hi], [lo, hi], color="0.6", lw=0.6)
    ax[0].set_xlabel("planted TT shell power")
    ax[0].set_ylabel("read from two dumps")
    ax[0].legend(frameon=False, fontsize=5, ncol=2)
    ax[1].axhline(1e-10, color="0.6", ls="--", lw=0.6)
    ax[1].set_xlabel(r"$|n|^2$")
    ax[1].set_ylabel(r"$|P_E/P_B - 1|$")
    ax[1].legend(frameon=False, fontsize=6)
    fig.suptitle(f"pair256 self-test, {N}^3: E and O against planted fields (C removed)", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_pair256_selftest.png"), dpi=150)
    print(json.dumps(res, indent=1))
    return 0 if res["all_ok"] else 1


# ------------------------------------------------------------------------------------------------ the read
def read(a):
    hp, gp = read_metric(a.plus)
    hm, gm = read_metric(a.minus)
    if abs(hp["time"] - hm["time"]) > 0 or hp["cycle"] != hm["cycle"]:
        raise SystemExit(f"members at different records: {hp['time']} {hm['time']}")
    tab = pair_tables(gp, gm, a.box, a.nghost, a.nmax2)
    del gp, gm
    hr, gr = read_metric(a.ref)
    ref = single_table(gr, a.box, a.nghost, a.nmax2_ref)
    del gr
    os.makedirs(a.out, exist_ok=True)
    meta = dict(plus=a.plus, minus=a.minus, ref=a.ref, box=a.box, nghost=a.nghost, nmax2=a.nmax2,
                nmax2_ref=a.nmax2_ref, time_pair=hp["time"], cycle_pair=hp["cycle"], time_ref=hr["time"],
                cycle_ref=hr["cycle"], N_pair=hp["nx"][0] * 1, N_ref=hr["nx"][0])
    json.dump(dict(meta=meta, pair=tab, ref=ref), open(os.path.join(a.out, "pair256.json"), "w"))
    print(json.dumps(meta, indent=1))


# ------------------------------------------------------------------------------------------------ judge
def judge(a):
    D = json.load(open(os.path.join(a.out, "pair256.json")))
    pair, ref = D["pair"], D["ref"]
    rows = []                                           # (class, n2, PE, PO, X, Pref or None)
    for name, t in pair.items():
        rmap = dict(zip(ref[name]["n2"], ref[name]["P"]))
        for n2, pe, po, x in zip(t["n2"], t["PE"], t["PO"], t["X"]):
            rows.append((name, n2, pe, po, x, rmap.get(n2)))
    res = {}
    # (b) O on face/generic shells 16 < |n| <= 32 below the 128^3 s = 1 power by >= 30; refuted below 10
    b = [(c, n2, pr / po) for c, n2, pe, po, x, pr in rows if c in ("face", "generic") and 256 < n2 <= 1024]
    rb = np.array([r for _, _, r in b])
    num = sum(pr * cnt for (c, n2, pe, po, x, pr), cnt in
              ((r, dict(zip(pair[r[0]]["n2"], pair[r[0]]["count"]))[r[1]]) for r in rows
               if r[0] in ("face", "generic") and 256 < r[1] <= 1024))
    den = sum(po * cnt for (c, n2, pe, po, x, pr), cnt in
              ((r, dict(zip(pair[r[0]]["n2"], pair[r[0]]["count"]))[r[1]]) for r in rows
               if r[0] in ("face", "generic") and 256 < r[1] <= 1024))
    res["b"] = dict(n_shells=len(b), ratio_min=float(rb.min()), ratio_median=float(np.median(rb)),
                    ratio_max=float(rb.max()), ratio_band=float(num / den), n_ge_30=int(np.sum(rb >= 30)),
                    n_lt_10=int(np.sum(rb < 10)),
                    verdict=("HOLDS" if rb.min() >= 30 else ("REFUTED" if rb.min() < 10 else "NOT HELD, NOT REFUTED")))
    # (c) E on |n|^2 <= 4 equals the 128^3 s = 1 power within 10 per cent; refuted above 25 per cent
    c_ = [(c, n2, pe / pr - 1.0) for c, n2, pe, po, x, pr in rows if n2 <= 4]
    dev = np.array([abs(d) for _, _, d in c_])
    res["c"] = dict(shells=[(c, n2, d) for c, n2, d in c_], max_abs_dev=float(dev.max()),
                    verdict=("HOLDS" if dev.max() <= 0.10 else ("REFUTED" if dev.max() > 0.25 else
                                                               "NOT HELD, NOT REFUTED")))
    # (d) first face/generic shell (in |n|) with O > E: holds if >= 18, refuted below 14
    fg = sorted((n2, c, pe, po) for c, n2, pe, po, x, pr in rows if c in ("face", "generic"))
    first = next(((n2, c) for n2, c, pe, po in fg if po > pe), None)
    nx = math.sqrt(first[0]) if first else float("inf")
    n_oe = sum(1 for n2, c, pe, po in fg if po > pe and n2 <= 1024)
    res["d"] = dict(first_O_gt_E=(first[1], first[0], nx) if first else None, n_O_gt_E_below_32=n_oe,
                    n_fg_below_32=sum(1 for n2, *_ in fg if n2 <= 1024),
                    verdict=("HOLDS" if nx >= 18 else ("REFUTED" if nx < 14 else "NOT HELD, NOT REFUTED")))
    # extra numbers, reported not judged: P(+)/P(-) and P(+) against the 128^3 member
    rp = [((pe + po + 2 * x) / pr) for c, n2, pe, po, x, pr in rows if pr and n2 <= 1024]
    res["extra"] = dict(Pplus_over_ref128_median_n2le1024=float(np.median(rp)),
                        cross_over_PE_PO_max=float(max(abs(x) / math.sqrt(pe * po) for c, n2, pe, po, x, pr in rows
                                                       if pe > 0 and po > 0)))
    json.dump(res, open(os.path.join(a.out, "pair256_judge.json"), "w"), indent=1)
    # figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sys.path.insert(0, os.path.join(TRK, "repro", "figs", "figures"))
    import figstyle as fs
    if hasattr(fs, "use_style"):
        fs.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.4))
    for name, col in (("axis", "C0"), ("diag", "C1"), ("face", "C2"), ("generic", "C3")):
        t = pair[name]
        n = np.sqrt(t["n2"])
        ax[0].loglog(n, t["PE"], ".", ms=2.5, color=col, label=f"E {name}")
        ax[0].loglog(n, t["PO"], "x", ms=2.5, color=col, alpha=0.6)
        r = ref[name]
        ax[1].loglog(np.sqrt(r["n2"]), r["P"], ".", ms=2.5, color=col, label=f"128$^3$ {name}")
        rmap = dict(zip(r["n2"], r["P"]))
        sel = [i for i, k in enumerate(t["n2"]) if k in rmap]
        ax[2].loglog(n[sel], [rmap[t["n2"][i]] / t["PO"][i] for i in sel], "x", ms=2.5, color=col,
                     label=f"P128/P_O {name}")
        ax[2].loglog(n[sel], [t["PE"][i] / rmap[t["n2"][i]] for i in sel], ".", ms=2.5, color=col)
    ax[0].set_title(r"256$^3$ pair: E (dots), O (crosses)", fontsize=8)
    ax[0].set_xlabel(r"$|n|$")
    ax[0].set_ylabel("TT shell power")
    ax[0].legend(frameon=False, fontsize=5)
    ax[1].set_title(r"128$^3$ $s=1$ member (q0147), $P_{TT}$", fontsize=8)
    ax[1].set_xlabel(r"$|n|$")
    ax[1].legend(frameon=False, fontsize=5)
    for y, ls in ((30, "--"), (10, ":"), (1.0, "-")):
        ax[2].axhline(y, color="0.5", lw=0.6, ls=ls)
    for xv in (2, 16, 32):
        ax[2].axvline(xv, color="0.8", lw=0.5)
    ax[2].set_title(r"crosses $P_{128}/P_O$ (b: $\geq 30$); dots $P_E/P_{128}$ (c)", fontsize=8)
    ax[2].set_xlabel(r"$|n|$")
    ax[2].legend(frameon=False, fontsize=5)
    for x in ax[:2]:
        if res["d"]["first_O_gt_E"]:
            x.axvline(res["d"]["first_O_gt_E"][2], color="k", lw=0.5, ls="--")
    fig.suptitle(f"F1-a3 sign pair at t = {D['meta']['time_pair']:.4f}: (b) {res['b']['verdict']}, "
                 f"(c) {res['c']['verdict']}, (d) {res['d']['verdict']}", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_pair256.png"), dpi=150)
    print(json.dumps({k: (v if k != "c" else {kk: vv for kk, vv in v.items()}) for k, v in res.items()}, indent=1))


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("selftest")
    s.add_argument("out")
    s.add_argument("--n", type=int, default=32)
    r = sub.add_parser("read")
    r.add_argument("out")
    r.add_argument("--plus", required=True)
    r.add_argument("--minus", required=True)
    r.add_argument("--ref", required=True)
    r.add_argument("--box", type=float, default=2.0 * math.pi)
    r.add_argument("--nghost", type=int, default=4)
    r.add_argument("--nmax2", type=int, default=128 * 128)
    r.add_argument("--nmax2-ref", type=int, default=64 * 64)
    j = sub.add_parser("judge")
    j.add_argument("out")
    a = ap.parse_args()
    if a.cmd == "selftest":
        sys.exit(selftest(a))
    if a.cmd == "read":
        read(a)
    else:
        judge(a)


if __name__ == "__main__":
    main()
