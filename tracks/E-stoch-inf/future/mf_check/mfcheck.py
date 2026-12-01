#!/usr/bin/env python3
"""Track E's independent check of core's several scalar fields (future/mf_check): analyses.

Helper mf_check of E-stoch-inf, 2026-12-01. Uses only Track E's own code: `mfref.py` (this package), the dump
reader `ladder/scripts/ladder_lib.py`, the Philox re-implementation `noise/ref/philox_ref.py`. Nothing of core's
python/nrpic/ or tracks/core/analysis/ is imported.

    mfcheck.py predict OUT --case S2                 the two slices of the case in the reference: constraint residuals
    mfcheck.py slice   OUT --plus DIR --minus DIR    item 1: odd parts of H, M at t = 0; slice per mode vs both forms
    mfcheck.py kicks   OUT --run DIR --case C        item 2: noise fields and mode matrices vs the reference
    mfcheck.py cross   OUT --run DIR --case C        item 2: Q_I per wave vector and cross power vs the reference
    mfcheck.py con     OUT --runs ... --scales ...   M5: even/odd parts of the constraints under mode scales
    mfcheck.py m4      OUT --run DIR                 M4: per-shell P_R after the turn and growth through it
    mfcheck.py bytes   OUT --a DIR --b DIR           item 3: byte comparison of output files
    mfcheck.py lean    OUT --full DIR --lean DIR     item 3: lean dump against the full dump column by column
Conventions: fields [ix, iy, iz] (ladder_lib gives [z, y, x]); c(n) the hemisphere coefficients of
f(x) = L^-1.5 sum_H 2 Re[c e^{ik.(x - x0)}], cell centres x - x0 = (j + 1/2) dx (mfref.place / coeffs).
"""
import argparse
import glob
import hashlib
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mfref as R  # noqa: E402
import ladder_lib as ll  # noqa: E402  (path set by mfref)

INP = os.path.join(HERE, "inputs")


def load_case(name):
    with open(os.path.join(INP, "cases.json")) as fp:
        c = json.load(fp)[name]
    c["M2_code"] = np.array(c["M2_code"])
    c["phi"] = np.array(c["phi"])
    c["pi"] = np.array(c["pi"])
    c["n"] = len(c["phi"])
    c["modes"] = R.read_mode_file(os.path.join(INP, f"{name}_modes.txt"), c["n"])
    return c


def rms_c(c):
    """rms over the box of the real field with hemisphere coefficients c (M,)."""
    return math.sqrt(float(np.sum(2 * np.abs(c) ** 2)) / R.L ** 3)


def realisation_t0(c, nlist, N=32, scale=1.0):
    """A_I = W Q_I, B_I = (W Q_I)' per hemisphere vector at t* (code's window, continuum k)."""
    n = c["n"]
    b = R.bg_quantities(c["M2_code"], c["phi"], c["pi"])
    n2 = (nlist * nlist).sum(1)
    k = np.sqrt(n2.astype(float))
    W, Wd, Wdd = R.window(k, b["H"], 1.0, b["e1"], b["e2"])
    a = R.draws(c["seed"], nlist, n)                     # (M, n)
    U = np.array([c["modes"][int(q)][0] for q in n2]) * scale   # (M, I, alpha)
    D = np.array([c["modes"][int(q)][1] for q in n2]) * scale
    Q = np.einsum("mia,ma->mi", U, a)
    dQ = np.einsum("mia,ma->mi", D, a)
    A = W[:, None] * Q
    B = Wd[:, None] * Q + W[:, None] * dQ
    return dict(k=k, n2=n2, W=W, Wd=Wd, Wdd=Wdd, a=a, U=U, D=D, Q=Q, dQ=dQ, A=A, B=B, bg=b)


# ------------------------------------------------------------------ predict
def cmd_predict(a):
    c = load_case(a.case)
    nlist = R.hemisphere(c["nmax2"])
    r = realisation_t0(c, nlist)
    out = {"case": a.case, "modes": int(len(nlist)), "eps1": c["eps1"], "turn": c["turn"]}
    b = r["bg"]
    perp = b["dpi"] - c["pi"] * float(c["pi"] @ b["dpi"]) / b["P2"]
    out["Pi_perp_prime"] = perp.tolist()
    for k2name in ("continuum", "stencil"):
        k2 = r["k"] ** 2 if k2name == "continuum" else R.stencil_k2(nlist, a.N, 6)
        for kind in ("core", "spec"):
            s = R.slice_coeffs(c["M2_code"], c["phi"], c["pi"], r["k"], r["A"], r["B"], kind=kind, k2=k2)
            con = R.lin_constraints(c["M2_code"], c["phi"], c["pi"], k2, s["Psi"], s["dphi"], s["dPi"], s["dK"])
            terms = {t: rms_c(con[t]) for t in ("tR", "tK", "tE")}
            big = max(terms.values())
            out[f"{kind}_{k2name}"] = dict(H_rms=rms_c(con["H"]), M_rms=rms_c(con["M"]), terms=terms,
                                           H_rel=rms_c(con["H"]) / big, Psi_rms=rms_c(s["Psi"]))
        # the closed form of DERIVATION.md section 4
        pred = 32 * math.pi * r["W"] * (r["Q"] @ perp)
        sp = R.slice_coeffs(c["M2_code"], c["phi"], c["pi"], r["k"], r["A"], r["B"], kind="spec", k2=k2)
        con = R.lin_constraints(c["M2_code"], c["phi"], c["pi"], k2, sp["Psi"], sp["dphi"], sp["dPi"], sp["dK"])
        out[f"closed_form_dev_{k2name}"] = float(np.max(np.abs(con["H"] - pred)) / np.max(np.abs(pred)))
        cs = R.slice_coeffs(c["M2_code"], c["phi"], c["pi"], r["k"], r["A"], r["B"], kind="core", k2=k2)
        out[f"Psi_spec_over_core_{k2name}"] = rms_c(sp["Psi"] - cs["Psi"]) / rms_c(cs["Psi"])
    # per shell (|n|^2 = 1, 2): the ratio of the residual to the largest term
    for k2name in ("continuum",):
        k2 = r["k"] ** 2
        sp = R.slice_coeffs(c["M2_code"], c["phi"], c["pi"], r["k"], r["A"], r["B"], kind="spec", k2=k2)
        con = R.lin_constraints(c["M2_code"], c["phi"], c["pi"], k2, sp["Psi"], sp["dphi"], sp["dPi"], sp["dK"])
        sh = {}
        for q in sorted(set(r["n2"].tolist()))[:6]:
            m = r["n2"] == q
            big = max(np.sqrt(np.mean(np.abs(con[t][m]) ** 2)) for t in ("tR", "tK", "tE"))
            sh[int(q)] = dict(W=float(r["W"][m][0]), H_rel=float(np.sqrt(np.mean(np.abs(con["H"][m]) ** 2)) / big))
        out["spec_per_shell"] = sh
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, f"predict_{a.case}.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k not in ("Pi_perp_prime",)}, indent=1))


# ------------------------------------------------------------------ dumps
def dumps(run, base="mfc"):
    return sorted(glob.glob(os.path.join(run, f"{base}.sf.*.dump")))


def read_fields(path, names):
    h, f = ll.read_dump(path, names)
    return h, {nm: np.transpose(f[nm], (2, 1, 0)).copy() for nm in names}


def field_names(n):
    ph = ["phi"] + [f"phi{I}" for I in range(2, n + 1)]
    pi = ["Pi"] + [f"Pi{I}" for I in range(2, n + 1)]
    return ph, pi


# ------------------------------------------------------------------ slice (item 1)
def cmd_slice(a):
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    c = load_case(a.case)
    n = c["n"]
    phn, pin = field_names(n)
    names = phn + pin + ["chi", "K", "H", "Mx", "My", "Mz", "E"]
    hp, fp_ = read_fields(dumps(a.plus)[0], names)
    hm, fm = read_fields(dumps(a.minus)[0], names)
    assert hp["time"] == 0.0 and hm["time"] == 0.0
    N = fp_["chi"].shape[0]
    nlist = R.hemisphere(c["nmax2"])
    out = {"case": a.case, "N": N, "dump": os.path.basename(dumps(a.plus)[0]), "names": hp["names"]}
    odd = {k: 0.5 * (fp_[k] - fm[k]) for k in names}
    even = {k: 0.5 * (fp_[k] + fm[k]) for k in names}
    b = R.bg_quantities(c["M2_code"], c["phi"], c["pi"])
    H = b["H"]
    chi_b = float(np.mean(even["chi"]))
    # (a) the code's own constraint fields: odd part against the first-order terms
    psi_odd = odd["chi"] / chi_b / 2.0              # chi = chi_b (1 + 2 Psi) (scalar_field_2.md, p = -4)
    cPsi = R.coeffs(psi_odd, nlist)
    cK = R.coeffs(odd["K"], nlist)
    cphi = np.array([R.coeffs(odd[nm], nlist) for nm in phn]).T
    cpi = np.array([R.coeffs(odd[nm], nlist) for nm in pin]).T
    k2s = R.stencil_k2(nlist, N, 6)
    k2c = (nlist * nlist).sum(1).astype(float)
    con_s = R.lin_constraints(c["M2_code"], c["phi"], c["pi"], k2s, cPsi, cphi, cpi, cK)
    con_c = R.lin_constraints(c["M2_code"], c["phi"], c["pi"], k2c, cPsi, cphi, cpi, cK)
    big = max(rms_c(con_s[t]) for t in ("tR", "tK", "tE"))
    out["terms_rms"] = {t: rms_c(con_s[t]) for t in ("tR", "tK", "tE")}
    rmsH_odd = float(np.sqrt(np.mean(odd["H"] ** 2)))
    rmsM_odd = float(np.sqrt(np.mean(odd["Mx"] ** 2 + odd["My"] ** 2 + odd["Mz"] ** 2)))
    # momentum first-order term: 8 pi |sum Pi grad dphi| (rms of the vector)
    grad = np.zeros(3)
    kk = nlist.astype(float)
    sPi = cphi @ c["pi"]
    mterm = math.sqrt(float(np.sum(2 * np.abs(sPi) ** 2 * (kk * kk).sum(1))) / R.L ** 3) * 8 * math.pi
    out["code_H_odd_rel"] = rmsH_odd / big
    out["code_M_odd_rel"] = rmsM_odd / mterm
    out["code_H_even_rel"] = float(np.sqrt(np.mean((even["H"] - np.mean(even["H"])) ** 2))) / big
    # (b) my own linear H on the dumped odd fields: stencil k^2 (what the code's slice satisfies) and continuum
    out["own_H_stencil_rel"] = rms_c(con_s["H"]) / big
    out["own_H_continuum_rel"] = rms_c(con_c["H"]) / big
    out["own_M_rel"] = rms_c(con_s["M"]) / rms_c(8 * math.pi * sPi)
    # (c) the slice per mode against both forms built from the reference realisation (stencil k^2, as the deck)
    r = realisation_t0(c, nlist, N)
    ref = {}
    for kind in ("core", "spec"):
        s = R.slice_coeffs(c["M2_code"], c["phi"], c["pi"], r["k"], r["A"], r["B"], kind=kind, k2=k2s)
        dev = dict(Psi=rms_c(cPsi - s["Psi"]) / rms_c(s["Psi"]),
                   dK=rms_c(cK - s["dK"]) / rms_c(s["dK"]))
        for I in range(n):
            dev[f"dphi{I+1}"] = rms_c(cphi[:, I] - s["dphi"][:, I]) / rms_c(s["dphi"][:, I])
            dev[f"dPi{I+1}"] = rms_c(cpi[:, I] - s["dPi"][:, I]) / rms_c(s["dPi"][:, I])
        ref[kind] = dev
        con = R.lin_constraints(c["M2_code"], c["phi"], c["pi"], k2s, s["Psi"], s["dphi"], s["dPi"], s["dK"])
        ref[kind]["H_rel_reference"] = rms_c(con["H"]) / max(rms_c(con[t]) for t in ("tR", "tK", "tE"))
    out["slice_vs_reference"] = ref
    # gauge-invariant Q_I = dphi_I + (Pi_I/H) Psi of the dump vs the reference W Q_I
    Qd = cphi + np.outer(cPsi, c["pi"] / H)
    out["Q_vs_reference"] = [rms_c(Qd[:, I] - r["A"][:, I]) / rms_c(r["A"][:, I]) for I in range(n)]
    # the spec's residual on the same realisation (closed form 32 pi W Pi'_perp . Q)
    perp = b["dpi"] - c["pi"] * float(c["pi"] @ b["dpi"]) / b["P2"]
    spec_res = 32 * math.pi * r["W"] * (r["Q"] @ perp)
    out["spec_H_rel"] = rms_c(spec_res) / big
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, f"slice_{a.case}.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    print(json.dumps({k: v for k, v in out.items() if k != "names"}, indent=1))
    # figure: per-mode residual of H (odd part), code vs the spec form, against |n|
    fs.use_style()
    cols = fs.series_colors(4)
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.4))
    ax = axs[0]
    kk = np.sqrt(k2c)
    cH = R.coeffs(odd["H"], nlist)
    sc = lambda x: np.abs(x) / big
    ax.semilogy(kk, sc(spec_res) + 1e-30, "o", ms=3, color=cols[1], label="specification's slice (reference)")
    ax.semilogy(kk, sc(cH) + 1e-30, "s", ms=3, color=cols[0], label="core's slice: code's $H$ (odd part)")
    ax.semilogy(kk, sc(con_c["H"]) + 1e-30, "^", ms=3, color=cols[2], label="core's slice: own linear $H$, continuum $k^2$")
    ax.set_xlabel(r"$|n|$")
    ax.set_ylabel(r"$|\delta H_n|/\mathrm{rms}$ of largest term")
    ax.set_title(f"(a) {a.case}: odd part of $H$ at $t=0$ per mode", fontsize=9)
    ax.legend(fontsize=6, frameon=False, loc="lower right")
    ax = axs[1]
    for I in range(n):
        ax.semilogy(kk, np.abs(Qd[:, I] - r["A"][:, I]) / (np.abs(r["A"][:, I]) + 1e-300), "o", ms=2.5, color=cols[I],
                    label=f"$Q_{I+1}$: dump vs reference")
    ax.semilogy(kk, np.abs(cPsi - ref_psi(c, r, k2s, "spec")) / (np.abs(cPsi) + 1e-300), "x", ms=3, color=cols[3],
                label=r"$\Psi$ dump vs spec form")
    ax.set_xlabel(r"$|n|$")
    ax.set_ylabel("relative deviation per mode")
    ax.set_title("(b) slice per mode", fontsize=9)
    ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, f"fig_slice_{a.case}"))


def ref_psi(c, r, k2, kind):
    return R.slice_coeffs(c["M2_code"], c["phi"], c["pi"], r["k"], r["A"], r["B"], kind=kind, k2=k2)["Psi"]


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("predict"); q.add_argument("out"); q.add_argument("--case", default="S2"); q.add_argument("--N", type=int, default=32)
    q = sub.add_parser("slice"); q.add_argument("out"); q.add_argument("--plus"); q.add_argument("--minus"); q.add_argument("--case", default="S2")
    a = p.parse_args()
    {"predict": cmd_predict, "slice": cmd_slice}[a.cmd](a)


if __name__ == "__main__":
    main()
