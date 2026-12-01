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
    ax.legend(fontsize=6, frameon=False, loc="upper right")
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


# ------------------------------------------------------------------ the code's .modes record
def read_modes_record(path, n):
    hdr = {}
    with open(path) as fp:
        lines = [ln for ln in fp if ln.startswith("#")]
    for ln in lines:
        w = ln[1:].split()
        if w[0] == "time":
            hdr["time"] = float(w[1]); hdr["lock_time"] = float(w[4])
        elif w[0] == "ln_a":
            v = [float(x) for x in w[1:] if _isnum(x)]
            hdr["lna"] = v[0]
            hdr["phi_b"] = np.array(v[1::2][:n]); hdr["pi_b"] = np.array(v[2::2][:n])
        elif w[0] == "H":
            hdr["H"] = float(w[1]); hdr["a"] = float(w[3]); hdr["eps1"] = float(w[5]); hdr["eps2"] = float(w[7])
    rows = np.loadtxt(path, comments="#")
    U, D, S = {}, {}, {}
    for r in rows:
        q, I, al = int(r[0]), int(r[1]) - 1, int(r[2]) - 1
        if q not in U:
            U[q] = np.zeros((n, n), complex); D[q] = np.zeros((n, n), complex); S[q] = np.zeros((n, n), complex)
        U[q][I, al] = complex(r[3], r[4]); D[q][I, al] = complex(r[5], r[6]); S[q][I, al] = complex(r[7], r[8])
    return hdr, U, D, S


def _isnum(x):
    try:
        float(x)
        return True
    except ValueError:
        return False


def modes_files(run, base="mfc"):
    return sorted(glob.glob(os.path.join(run, f"{base}.sf.*.modes")))


def sources_ref(c, t, phi, pi, lna, U, D, k):
    """S_I^alpha = u W'' + (2 u' + 3 H u) W' from my own integration (my background, my window)."""
    b = R.bg_quantities(c["M2_code"], phi, pi)
    a = math.exp(lna)
    W, Wd, Wdd = R.window(k, b["H"], a, b["e1"], b["e2"])
    return U * Wdd[:, None, None] + (2 * D + 3 * b["H"] * U) * Wd[:, None, None], W


# ------------------------------------------------------------------ kicks (item 2, B5 direct test)
def cmd_kicks(a):
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    c = load_case(a.case)
    n = c["n"]
    nlist = R.hemisphere(c["nmax2"])
    n2 = (nlist * nlist).sum(1)
    k = np.sqrt(n2.astype(float))
    al = R.draws(c["seed"], nlist, n)
    mfs = modes_files(a.run)
    ds = dumps(a.run)
    recs = [read_modes_record(p, n) for p in mfs]
    times = [h["time"] for h, *_ in recs]
    ref = R.evolve_after(c["M2_code"], c["phi"], c["pi"], c["modes"], [max(t, 1e-12) for t in times])
    ref0 = R.evolve_after(c["M2_code"], c["phi"], c["pi"], c["modes"], [max(t, 1e-12) for t in times], offdiag_zero=True)
    rk = sorted(ref.keys()); rk0 = sorted(ref0.keys())
    out = {"case": a.case, "run": a.run, "dumps": []}
    for j, (p, (h, U, D, S)) in enumerate(zip(ds, recs)):
        hd, f = read_fields(p, [f"noise{i}" for i in range(n + 1)])
        assert abs(hd["time"] - h["time"]) < 1e-12
        rec = {"t": h["time"]}
        # (1) contraction: dumped I_I and J against my synthesis from the code's own src column and my draws
        Sm = np.array([S[int(q)] for q in n2]) * R.L ** 1.5         # (M, I, alpha) = S_I^alpha
        cI = np.einsum("mia,ma->mi", Sm, al)
        dev = []
        for I in range(n):
            syn = R.place(f["noise0"].shape[0], nlist, cI[:, I])
            fld = f[f"noise{I}"]
            dev.append(float(np.sqrt(np.mean((fld - syn) ** 2)) / max(np.sqrt(np.mean(fld ** 2)), 1e-300)))
        synJ = R.place(f["noise0"].shape[0], nlist, cI @ h["pi_b"])
        fJ = f[f"noise{n}"]
        rec["I_vs_own_src"] = dev
        rec["J_vs_own_src"] = float(np.sqrt(np.mean((fJ - synJ) ** 2)) / max(np.sqrt(np.mean(fJ ** 2)), 1e-300))
        rec["I_rms"] = [float(np.sqrt(np.mean(f[f"noise{I}"] ** 2))) for I in range(n)]
        # (2) mode matrices against my integration (and against the decoupled control)
        tt = rk[j]
        phi_r, pi_r, lna_r, Ur = ref[tt]
        _, _, _, U0 = ref0[rk0[j]]
        du_, dd_, dz_ = [], [], []
        for q in sorted(U):
            sc = np.max(np.abs(Ur[q][0]))
            du_.append(np.max(np.abs(U[q] - Ur[q][0])) / sc)
            dd_.append(np.max(np.abs(D[q] - Ur[q][1])) / np.max(np.abs(Ur[q][1])))
            dz_.append(np.max(np.abs(U[q] - U0[q][0])) / sc)
        rec["u_dev_max"] = float(max(du_)); rec["du_dev_max"] = float(max(dd_)); rec["u_dev_vs_decoupled_max"] = float(max(dz_))
        rec["u_dev_vs_decoupled_min"] = float(min(dz_))
        rec["bg_dev"] = dict(phi=float(np.max(np.abs(h["phi_b"] - phi_r))), pi=float(np.max(np.abs(h["pi_b"] - pi_r))),
                             lna=float(abs(h["lna"] - lna_r)))
        # (3) sources from my own integration and window
        Ua = np.array([Ur[int(q)][0] for q in n2]); Da = np.array([Ur[int(q)][1] for q in n2])
        Sr, Wr = sources_ref(c, tt, phi_r, pi_r, lna_r, Ua, Da, k)
        cr = np.einsum("mia,ma->mi", Sr, al)
        dev2 = []
        for I in range(n):
            syn = R.place(f["noise0"].shape[0], nlist, cr[:, I])
            fld = f[f"noise{I}"]
            dev2.append(float(np.sqrt(np.mean((fld - syn) ** 2)) / max(np.sqrt(np.mean(fld ** 2)), 1e-300)))
        rec["I_vs_my_integration"] = dev2
        # expected correlation of the two noises per shell (reference): r = Re C_12 / sqrt(C_11 C_22)
        if n >= 2:
            rr = {}
            for q in sorted(set(n2.tolist())):
                m = np.where(n2 == q)[0][0]
                C = Sr[m] @ Sr[m].conj().T
                if abs(C[0, 0]) > 0 and abs(C[1, 1]) > 0:
                    rr[int(q)] = float(C[0, 1].real / math.sqrt(abs(C[0, 0]) * abs(C[1, 1])))
            rec["noise_corr_ref"] = rr
        out["dumps"].append(rec)
        print(f"t={h['time']:.3f} I/src {dev} J {rec['J_vs_own_src']:.2e} u {rec['u_dev_max']:.2e} du {rec['du_dev_max']:.2e} "
              f"decoupled {rec['u_dev_vs_decoupled_min']:.2e}..{rec['u_dev_vs_decoupled_max']:.2e} I/myint {dev2}", flush=True)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, f"kicks_{a.case}.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    fs.use_style()
    cols = fs.series_colors(5)
    T = [r["t"] for r in out["dumps"]]
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.4))
    ax = axs[0]
    for I in range(n):
        ax.semilogy(T, [max(r["I_vs_own_src"][I], 1e-17) for r in out["dumps"]], "o-", color=cols[I], ms=3,
                    label=f"$I_{I+1}$ vs own synthesis (code's src, my draws)")
        ax.semilogy(T, [max(r["I_vs_my_integration"][I], 1e-17) for r in out["dumps"]], "s--", color=cols[I], ms=3,
                    label=f"$I_{I+1}$ vs my integration and window")
    ax.semilogy(T, [max(r["J_vs_own_src"], 1e-17) for r in out["dumps"]], "^-", color=cols[2], ms=3, label="$J$ vs own synthesis")
    ax.set_xlabel("$t$"); ax.set_ylabel("rms deviation / rms field")
    ax.set_title(f"(a) {a.case}: kick fields", fontsize=9)
    ax.legend(fontsize=5.5, frameon=False)
    ax = axs[1]
    ax.semilogy(T, [max(r["u_dev_max"], 1e-17) for r in out["dumps"]], "o-", color=cols[0], ms=3, label="$u$ vs my integration (max over shells)")
    ax.semilogy(T, [max(r["du_dev_max"], 1e-17) for r in out["dumps"]], "s-", color=cols[1], ms=3, label="$u'$ vs my integration")
    ax.semilogy(T, [max(r["u_dev_vs_decoupled_min"], 1e-17) for r in out["dumps"]], "v--", color=cols[3], ms=3,
                label="$u$ vs control with $M_{IJ}$ diagonal (min over shells)")
    ax.set_xlabel("$t$"); ax.set_ylabel("relative deviation")
    ax.set_title("(b) mode matrices of the lockstep", fontsize=9)
    ax.legend(fontsize=5.5, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, f"fig_kicks_{a.case}"))


# ------------------------------------------------------------------ Q per wave vector, cross power (item 2)
def q_from_dump(path, c, nlist, hdr):
    n = c["n"]
    phn, _ = field_names(n)
    G = ["gxx", "gxy", "gxz", "gyy", "gyz", "gzz"]
    h, f = read_fields(path, phn + ["chi"] + G)
    chi_b = float(np.mean(f["chi"]))
    kk = nlist.astype(float)
    kh = kk / np.linalg.norm(kk, axis=1)[:, None]
    cchi = R.coeffs(f["chi"], nlist) / chi_b
    pairs = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]
    proj = np.zeros(len(nlist), complex)
    for nm, (i, j) in zip(G, pairs):
        w = 1.0 if i == j else 2.0
        proj += w * R.coeffs(f[nm], nlist) * kh[:, i] * kh[:, j]
    psi = 0.5 * cchi + 0.25 * proj
    Q = np.array([R.coeffs(f[nm], nlist) for nm in phn]).T + np.outer(psi, hdr["pi_b"] / hdr["H"])
    return h, Q, psi


def cmd_cross(a):
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    c = load_case(a.case)
    n = c["n"]
    nlist = R.hemisphere(c["nmax2"])
    n2 = (nlist * nlist).sum(1)
    k = np.sqrt(n2.astype(float))
    al = R.draws(c["seed"], nlist, n)
    ds = dumps(a.run)
    mfs = modes_files(a.run)
    recs = [read_modes_record(p, n) for p in mfs]
    times = [max(h["time"], 1e-12) for h, *_ in recs]
    ref = R.evolve_after(c["M2_code"], c["phi"], c["pi"], c["modes"], times)
    rk = sorted(ref.keys())
    shells = sorted(set(n2.tolist()))
    out = {"case": a.case, "run": a.run, "dumps": []}
    rng = np.random.default_rng(12345)
    last = None
    for j, (p, (h, *_)) in enumerate(zip(ds, recs)):
        hd, Q, psi = q_from_dump(p, c, nlist, h)
        phi_r, pi_r, lna_r, Ur = ref[rk[j]]
        b = R.bg_quantities(c["M2_code"], phi_r, pi_r)
        W, _, _ = R.window(k, b["H"], math.exp(lna_r), b["e1"], b["e2"])
        Ua = np.array([Ur[int(q)][0] for q in n2])
        Qr = W[:, None] * np.einsum("mia,ma->mi", Ua, al)
        rec = {"t": h["time"], "Q_dev_all": [rms_c(Q[:, I] - Qr[:, I]) / rms_c(Qr[:, I]) for I in range(n)]}
        low = n2 <= 9
        rec["Q_dev_n2le9"] = [rms_c((Q[:, I] - Qr[:, I])[low]) / rms_c(Qr[:, I][low]) for I in range(n)]
        sh = {}
        for q in shells:
            m = n2 == q
            sh[int(q)] = [float(np.sqrt(np.mean(np.abs(Q[m, I] - Qr[m, I]) ** 2) / np.mean(np.abs(Qr[m, I]) ** 2)))
                          for I in range(n)]
        rec["Q_dev_shell"] = sh
        out["dumps"].append(rec)
        print(f"t={h['time']:.2f} Q dev all {rec['Q_dev_all']} n2<=9 {rec['Q_dev_n2le9']}", flush=True)
        last = (h, Q, Qr, W, Ua)
    # cross power per shell at the last dump, every pair
    h, Q, Qr, W, Ua = last
    pairs = [(I, J) for I in range(n) for J in range(I + 1, n)]
    cp = {}
    chi2 = {}
    for (I, J) in pairs:
        rows = []
        for q in shells:
            m = np.where(n2 == q)[0]
            Pm = float(np.mean((Q[m, I] * np.conj(Q[m, J])).real))
            Po = float(np.mean((Qr[m, I] * np.conj(Qr[m, J])).real))
            Nm = math.sqrt(float(np.mean(np.abs(Q[m, I]) ** 2) * np.mean(np.abs(Q[m, J]) ** 2)))
            U = Ua[m[0]] * W[m[0]]
            C = U @ U.conj().T
            E = float(C[I, J].real)
            # sampling error of the shell mean of Re(X_I X_J*) by Monte Carlo over the draws
            z = (rng.standard_normal((4000, len(m), n)) + 1j * rng.standard_normal((4000, len(m), n))) / math.sqrt(2)
            X = np.einsum("ia,rma->rmi", U, z)
            est = np.mean((X[:, :, I] * np.conj(X[:, :, J])).real, axis=1)
            sig = float(np.std(est))
            rows.append(dict(n2=int(q), count=int(len(m)), mesh=Pm, own=Po, expect=E, sigma=sig, norm=Nm,
                             dev_own=abs(Pm - Po) / Nm, pull=(Pm - E) / sig if sig > 0 else 0.0,
                             r_expect=E / math.sqrt(abs(C[I, I].real * C[J, J].real))))
        cp[f"{I+1}{J+1}"] = rows
        pulls = np.array([r["pull"] for r in rows])
        from scipy.stats import chi2 as C2
        x2 = float(np.sum(pulls ** 2))
        chi2[f"{I+1}{J+1}"] = dict(chi2=x2, dof=len(rows), p=float(C2.sf(x2, len(rows))),
                                   max_dev_own_n2le9=max(r["dev_own"] for r in rows if r["n2"] <= 9),
                                   max_dev_own_all=max(r["dev_own"] for r in rows))
    out["cross_last"] = cp
    out["chi2_last"] = chi2
    out["t_last"] = h["time"]
    print(json.dumps(chi2, indent=1))
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, f"cross_{a.case}.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    fs.use_style()
    cols = fs.series_colors(5)
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.4))
    ax = axs[0]
    T = [r["t"] for r in out["dumps"]]
    for I in range(n):
        ax.semilogy(T, [max(r["Q_dev_n2le9"][I], 1e-17) for r in out["dumps"]], "o-", color=cols[I], ms=3,
                    label=f"$Q_{I+1}$, $|n|^2\\leq 9$")
        ax.semilogy(T, [max(r["Q_dev_all"][I], 1e-17) for r in out["dumps"]], "s--", color=cols[I], ms=3,
                    label=f"$Q_{I+1}$, all shells")
    ax.set_xlabel("$t$"); ax.set_ylabel("rms deviation / rms reference")
    ax.set_title(f"(a) {a.case}: mesh $Q_I$ vs reference $W\\sum_\\alpha u_I^\\alpha a^\\alpha$", fontsize=8)
    ax.legend(fontsize=6, frameon=False)
    ax = axs[1]
    for i, (key, rows) in enumerate(cp.items()):
        x = np.sqrt([r["n2"] for r in rows])
        ax.errorbar(x, [r["expect"] / r["norm"] for r in rows], yerr=[r["sigma"] / r["norm"] for r in rows], fmt="none",
                    ecolor=cols[3], elinewidth=0.8, capsize=1.5)
        ax.plot(x, [r["own"] / r["norm"] for r in rows], "o", mfc="none", color=cols[1], ms=5, label="realisation (reference)" if i == 0 else None)
        ax.plot(x, [r["mesh"] / r["norm"] for r in rows], "x", color=cols[0], ms=4, label=f"mesh, pair {key}")
        ax.plot(x, [r["r_expect"] for r in rows], "-", color=cols[3], lw=0.8, label="expectation $\\pm$ sampling error" if i == 0 else None)
    ax.axhline(0, color="0.6", lw=0.6)
    ax.set_xlabel("$|n|$"); ax.set_ylabel(r"$\langle \mathrm{Re}\,Q_IQ_J^*\rangle/\sqrt{P_{II}P_{JJ}}$")
    ax.set_title(f"(b) cross power per shell at $t={h['time']:.2f}$", fontsize=9)
    ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, f"fig_cross_{a.case}"))


# ------------------------------------------------------------------ constraints: even and odd parts (M5)
def con_fields(run, j, c, nlist):
    n = c["n"]
    phn, _ = field_names(n)
    h, f = read_fields(dumps(run)[j], ["H", "Mx", "My", "Mz", "E", "K"] + phn)
    return h, f


def cmd_con(a):
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    c = load_case(a.case)
    nlist = R.hemisphere(c["nmax2"])
    runs = dict(zip(a.labels, a.runs))
    nd = min(len(dumps(r)) for r in a.runs)
    recs = []
    for j in range(nd):
        F = {lab: con_fields(r, j, c, nlist)[1] for lab, r in runs.items()}
        t = con_fields(runs["p1"], j, c, nlist)[0]["time"]
        hdr = read_modes_record(modes_files(runs["p1"])[j], c["n"])[0]

        def odd(x, y, key):
            return 0.5 * (F[x][key] - F[y][key])

        def even(x, y, key):
            v = 0.5 * (F[x][key] + F[y][key])
            return v - np.mean(v) if key == "H" else v

        def rms(v):
            return float(np.sqrt(np.mean(v ** 2)))

        def rmsv(x, y, f):
            return float(np.sqrt(np.mean(f(x, y, "Mx") ** 2 + f(x, y, "My") ** 2 + f(x, y, "Mz") ** 2)))
        # first-order scales from the odd fields of the +-1 pair
        sE = 16 * math.pi * rms(odd("p1", "m1", "E"))
        sK = 4 * hdr["H"] * rms(odd("p1", "m1", "K"))
        Hscale = max(sE, sK)
        # 8 pi |sum Pi grad dphi|: spectral gradient of the odd field perturbations
        N = F["p1"]["H"].shape[0]
        kx = np.fft.fftfreq(N, d=1.0 / N)
        g2 = 0.0
        phn, _ = field_names(c["n"])
        S = sum(hdr["pi_b"][I] * odd("p1", "m1", nm) for I, nm in enumerate(phn))
        Sh = np.fft.fftn(S)
        for d in range(3):
            sh = [1, 1, 1]; sh[d] = N
            g = np.real(np.fft.ifftn(1j * kx.reshape(sh) * Sh))
            g2 = g2 + g ** 2
        Mscale = 8 * math.pi * float(np.sqrt(np.mean(g2)))
        rec = dict(t=t, Hscale=Hscale, Mscale=Mscale,
                   H_odd=rms(odd("p1", "m1", "H")) / Hscale, M_odd=rmsv("p1", "m1", odd) / Mscale,
                   H_even_ratio=rms(even("p05", "m05", "H")) / max(rms(even("p1", "m1", "H")), 1e-300),
                   M_even_ratio=rmsv("p05", "m05", even) / max(rmsv("p1", "m1", even), 1e-300),
                   H_even_rel=rms(even("p1", "m1", "H")) / Hscale, M_even_rel=rmsv("p1", "m1", even) / Mscale,
                   H_odd_05=rms(odd("p05", "m05", "H")) / (0.5 * Hscale))
        if "ncp" in runs:
            rec["H_odd_negctl"] = rms(odd("ncp", "ncm", "H")) / Hscale
            rec["M_odd_negctl"] = rmsv("ncp", "ncm", odd) / Mscale
        if "f1m" in runs:
            rec["H_odd_mode1"] = rms(odd("p1", "f1m", "H")) / Hscale
            rec["M_odd_mode1"] = rmsv("p1", "f1m", odd) / Mscale
        if "f1m" in runs and "f2m" in runs:
            # first order in quantum mode alpha alone: (+,+), (-,+), (+,-), (-,-) = p1, f1m, f2m, m1
            def lin(key, al):
                if al == 1:
                    return 0.25 * (F["p1"][key] - F["f1m"][key] + F["f2m"][key] - F["m1"][key])
                return 0.25 * (F["p1"][key] + F["f1m"][key] - F["f2m"][key] - F["m1"][key])

            def mix(key):
                return 0.25 * (F["p1"][key] - F["f1m"][key] - F["f2m"][key] + F["m1"][key])
            for al in (1, 2):
                rec[f"H_lin_mode{al}"] = rms(lin("H", al)) / Hscale
                rec[f"M_lin_mode{al}"] = float(np.sqrt(np.mean(lin("Mx", al) ** 2 + lin("My", al) ** 2 + lin("Mz", al) ** 2))) / Mscale
            rec["H_mixed_a1a2"] = rms(mix("H")) / Hscale
        recs.append(rec)
        print(json.dumps(rec), flush=True)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, f"con_{a.case}.json"), "w") as fp:
        json.dump(recs, fp, indent=1)
    fs.use_style()
    cols = fs.series_colors(7)
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.4))
    T = [r["t"] for r in recs]
    ax = axs[0]
    for key, lab, col, mk in (("H_odd", "odd $H$, scales $\\pm1$", 0, "o"), ("M_odd", "odd $M_i$", 1, "s"),
                              ("H_odd_negctl", "odd $H$, negative control", 2, "^"), ("M_odd_negctl", "odd $M_i$, negative control", 3, "v"),
                              ("H_odd_mode1", "$H$ odd in quantum mode 1 (with $a_1a_2$ terms)", 4, "d"),
                              ("H_lin_mode1", "$H$ linear in quantum mode 1 alone", 5, "x"),
                              ("H_lin_mode2", "$H$ linear in quantum mode 2 alone", 1, "+")):
        if key in recs[0]:
            ax.semilogy(T, [max(r[key], 1e-18) for r in recs], mk + "-", color=cols[col], ms=3, label=lab)
    ax.set_xlabel("$t$"); ax.set_ylabel("rms / rms of first-order terms")
    ax.set_title(f"(a) {a.case}: first-order parts", fontsize=9)
    ax.legend(fontsize=6, frameon=False)
    ax = axs[1]
    ax.semilogy(T, [abs(r["H_even_ratio"] - 0.25) + 1e-12 for r in recs], "o-", color=cols[0], ms=3, label="even $H-\\langle H\\rangle$: |ratio(1/2 over 1) - 1/4|")
    ax.semilogy(T, [abs(r["M_even_ratio"] - 0.25) + 1e-12 for r in recs], "s-", color=cols[2], ms=3, label="even $M_i$: |ratio - 1/4|")
    ax.axhline(5e-3, color="0.5", lw=0.7, ls="--")
    ax.set_xlabel("$t$"); ax.set_ylabel("|ratio - 1/4|")
    ax.set_title("(b) second-order parts", fontsize=9)
    ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, f"fig_con_{a.case}"))


# ------------------------------------------------------------------ M4: P_R per shell through the turn
def cmd_m4(a):
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    c = load_case("M4")
    n = c["n"]
    nlist = R.hemisphere(c["nmax2"])
    n2 = (nlist * nlist).sum(1)
    k = np.sqrt(n2.astype(float))
    al = R.draws(c["seed"], nlist, n)
    shells = sorted(set(n2.tolist()))
    out = {"runs": {}}
    tdump = None
    allres = {}
    for lab, run in zip(a.labels, a.runs):
        ds = dumps(run)
        recs = [read_modes_record(p, n)[0] for p in modes_files(run)]
        times = [max(h["time"], 1e-12) for h in recs]
        if tdump is None:
            tdump = times
            ref = R.evolve_after(c["M2_code"], c["phi"], c["pi"], c["modes"], times)
            ref0 = R.evolve_after(c["M2_code"], c["phi"], c["pi"], c["modes"], times, offdiag_zero=True)
        rk = sorted(ref.keys()); rk0 = sorted(ref0.keys())
        res = []
        for j, (p, h) in enumerate(zip(ds, recs)):
            _, Q, _ = q_from_dump(p, c, nlist, h)
            phi_r, pi_r, lna_r, Ur = ref[rk[j]]
            _, _, _, U0 = ref0[rk0[j]]
            b = R.bg_quantities(c["M2_code"], phi_r, pi_r)
            W, _, _ = R.window(k, b["H"], math.exp(lna_r), b["e1"], b["e2"])
            Ua = np.array([Ur[int(q)][0] for q in n2]); U0a = np.array([U0[int(q)][0] for q in n2])
            Qr = W[:, None] * np.einsum("mia,ma->mi", Ua, al)
            Q0 = W[:, None] * np.einsum("mia,ma->mi", U0a, al)
            Rm = b["H"] * (Q @ pi_r) / b["P2"]       # mesh R with the reference background (lockstep agrees, kicks test)
            Rr = b["H"] * (Qr @ pi_r) / b["P2"]
            R0 = b["H"] * (Q0 @ pi_r) / b["P2"]
            rec = dict(t=h["time"], N=lna_r, turn=R.turn_rate(R.quad_model(c["M2_code"])[0], phi_r, pi_r), shells={})
            for q in shells:
                m = n2 == q
                Pm = float(np.mean(np.abs(Rm[m]) ** 2)); Pr = float(np.mean(np.abs(Rr[m]) ** 2)); P0 = float(np.mean(np.abs(R0[m]) ** 2))
                rec["shells"][int(q)] = dict(mesh=Pm, ref=Pr, decoupled=P0)
            res.append(rec)
        allres[lab] = res
        print(lab, "done", flush=True)
    # judgement: after the turn (N > N_turn_peak + 1 = 34.25 - 29.5 + 1 = 5.75 e-folds after t*) and growth through it
    N_peak = 34.25 - 29.5
    summ = {}
    for lab, res in allres.items():
        after = [r for r in res if r["N"] >= N_peak + 1.0]
        before = [r for r in res if r["N"] <= N_peak - 1.5 and r["N"] >= 2.5]
        rb, ra = before[-1], after[-1]
        dev_after = {q: max(abs(r["shells"][q]["mesh"] / r["shells"][q]["ref"] - 1) for r in after) for q in rb["shells"]}
        grow_m = {q: ra["shells"][q]["mesh"] / rb["shells"][q]["mesh"] for q in rb["shells"]}
        grow_r = {q: ra["shells"][q]["ref"] / rb["shells"][q]["ref"] for q in rb["shells"]}
        grow_dev = {q: abs(grow_m[q] / grow_r[q] - 1) for q in rb["shells"]}
        dec = {q: abs(ra["shells"][q]["decoupled"] / ra["shells"][q]["ref"] - 1) for q in rb["shells"]}
        summ[lab] = dict(t_before=rb["t"], N_before=rb["N"], t_after=ra["t"], N_after=ra["N"],
                         max_dev_after=max(dev_after.values()), dev_after=dev_after,
                         growth_ref=grow_r, growth_mesh=grow_m, max_growth_dev=max(grow_dev.values()),
                         decoupled_change_min=min(dec.values()), decoupled_change_max=max(dec.values()))
        print(lab, json.dumps({k: v for k, v in summ[lab].items() if not isinstance(v, dict)}), flush=True)
    out = dict(results=allres, summary=summ)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "m4.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    fs.use_style()
    cols = fs.series_colors(6)
    fig, axs = plt.subplots(1, 3, figsize=(12.0, 3.4))
    lab0 = a.labels[0]
    res = allres[lab0]
    ax = axs[0]
    for i, q in enumerate([1, 4, 9, 16, 25, 36]):
        if q in res[0]["shells"]:
            ax.semilogy([r["N"] for r in res], [r["shells"][q]["ref"] for r in res], "-", color=cols[i], lw=0.9, label=f"$|n|^2={q}$")
            ax.semilogy([r["N"] for r in res], [r["shells"][q]["mesh"] for r in res], "o", color=cols[i], ms=2.5)
    ax2 = ax.twinx()
    ax2.plot([r["N"] for r in res], [r["turn"] for r in res], color="0.5", lw=0.8, ls=":")
    ax2.set_ylabel("turn rate / H", fontsize=7)
    ax.set_xlabel(r"$N-N_*$"); ax.set_ylabel(r"shell $\langle|\mathcal{R}_n|^2\rangle$")
    ax.set_title(f"(a) M4 {lab0}: mesh (dots) and paired reference", fontsize=8)
    ax.legend(fontsize=5.5, frameon=False, loc="lower right")
    ax = axs[1]
    for i, lab in enumerate(a.labels):
        r = allres[lab]
        after = [x for x in r if x["N"] >= N_peak + 1.0]
        qs = sorted(r[0]["shells"])
        ax.semilogy(np.sqrt(qs), [summ[lab]["dev_after"][q] for q in qs], "o", color=cols[i], ms=3, label=lab)
    ax.axhline(1e-2, color="0.5", lw=0.7, ls="--")
    ax.set_xlabel("$|n|$"); ax.set_ylabel(r"max $|P^{\rm mesh}/P^{\rm ref}-1|$ after the turn")
    ax.set_title("(b) M4 criterion 1 (1e-2)", fontsize=9)
    ax.legend(fontsize=6, frameon=False)
    ax = axs[2]
    for i, lab in enumerate(a.labels):
        qs = sorted(summ[lab]["growth_ref"])
        ax.plot(np.sqrt(qs), [summ[lab]["growth_mesh"][q] for q in qs], "o", color=cols[i], ms=3, label=f"mesh {lab}")
    ax.plot(np.sqrt(qs), [summ[a.labels[0]]["growth_ref"][q] for q in qs], "-", color="k", lw=0.8, label="reference")
    ax.set_xlabel("$|n|$"); ax.set_ylabel("growth of shell $P_\\mathcal{R}$ through the turn")
    ax.set_title("(c) M4 criterion 2 (2 per cent)", fontsize=9)
    ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_m4"))


# ------------------------------------------------------------------ spectator deck: SPEC M1, M2, M3, M7
def cmd_spect(a):
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from scipy.stats import chi2 as C2
    c = load_case("SP")
    n = 2
    nlist = R.hemisphere(c["nmax2"])
    n2 = (nlist * nlist).sum(1)
    k = np.sqrt(n2.astype(float))
    al = R.draws(c["seed"], nlist, n)
    shells = sorted(set(n2.tolist()))
    d2, d1 = dumps(a.run2), dumps(a.run1, base="mfc")
    recs = [read_modes_record(p, n)[0] for p in modes_files(a.run2)]
    times = [max(h["time"], 1e-12) for h in recs]
    ref = R.evolve_after(c["M2_code"], c["phi"], c["pi"], c["modes"], times)
    rk = sorted(ref.keys())
    out = {"M1": [], "M2": {}, "M3": None, "M7": None}
    names_inf = ["phi", "Pi", "K", "chi", "gxx", "Axx", "Axy"]
    # M1: J from field 1 alone; inflaton sector against the single-field twin
    for j, (p2, p1) in enumerate(zip(d2, d1)):
        h2, f2 = read_fields(p2, names_inf + ["phi2", "noise0", "noise1", "noise2"])
        h1, f1 = read_fields(p1, names_inf)
        hdr = recs[j]
        Jdev = float(np.max(np.abs(f2["noise2"] - hdr["pi_b"][0] * f2["noise0"])))
        dchi = float(np.sqrt(np.mean((f2["phi2"] - np.mean(f2["phi2"])) ** 2)))
        rel = {}
        for nm in names_inf:
            pert = f1[nm] - np.mean(f1[nm])
            rel[nm] = float(np.sqrt(np.mean((f2[nm] - f1[nm]) ** 2)) / max(np.sqrt(np.mean(pert ** 2)), 1e-300))
        out["M1"].append(dict(t=h2["time"], J_minus_Pi1_I1_max=Jdev, rms_dchi=dchi, bound=10 * dchi ** 2, rel=rel,
                              max_rel=max(rel.values())))
        print(f"M1 t={h2['time']:.2f} J-Pi1 I1 {Jdev:.1e} max rel {max(rel.values()):.2e} bound {10 * dchi ** 2:.2e}", flush=True)
    # M2: spectator shell power at N_k + 3 against the realisation's own linear field
    lnas = np.array([ref[t][2] for t in rk])
    Hs_ = np.array([R.bg_quantities(c["M2_code"], ref[t][0], ref[t][1])["H"] for t in rk])
    m2rows = {}
    for q in shells:
        kq = math.sqrt(q)
        aH = np.exp(lnas) * Hs_
        if aH[-1] < kq:
            continue
        # crossing by interpolation in ln(aH)
        Nk = float(np.interp(math.log(kq), np.log(aH), lnas))
        jt = int(np.argmin(np.abs(lnas - (Nk + 3.0))))
        if lnas[jt] < Nk + 2.75:
            continue
        m2rows[q] = dict(Nk=Nk, j=jt, N=float(lnas[jt]))
    cache = {}
    for q, r_ in m2rows.items():
        j = r_["j"]
        if j not in cache:
            _, Q, _ = q_from_dump(d2[j], c, nlist, recs[j])
            phi_r, pi_r, lna_r, Ur = ref[rk[j]]
            b = R.bg_quantities(c["M2_code"], phi_r, pi_r)
            W, _, _ = R.window(k, b["H"], math.exp(lna_r), b["e1"], b["e2"])
            Ua = np.array([Ur[int(x)][0] for x in n2])
            cache[j] = (Q, W[:, None] * np.einsum("mia,ma->mi", Ua, al))
        Q, Qr = cache[j]
        m = n2 == q
        r_["ratio_minus_1"] = float(np.mean(np.abs(Q[m, 1]) ** 2) / np.mean(np.abs(Qr[m, 1]) ** 2) - 1)
    out["M2"] = {int(q): v for q, v in m2rows.items()}
    kmax = math.sqrt(c["nmax2"])
    low = [abs(v["ratio_minus_1"]) for q, v in m2rows.items() if math.sqrt(q) <= kmax / 2]
    allv = [abs(v["ratio_minus_1"]) for v in m2rows.values()]
    out["M2_summary"] = dict(shells_judged=len(m2rows), max_low=max(low) if low else None, max_all=max(allv) if allv else None)
    print("M2", out["M2_summary"], flush=True)
    # M3 and M7 at the last dump
    j = len(d2) - 1
    _, Q, _ = q_from_dump(d2[j], c, nlist, recs[j])
    phi_r, pi_r, lna_r, Ur = ref[rk[j]]
    b = R.bg_quantities(c["M2_code"], phi_r, pi_r)
    W, _, _ = R.window(k, b["H"], math.exp(lna_r), b["e1"], b["e2"])
    Ua = np.array([Ur[int(x)][0] for x in n2])
    Qr = W[:, None] * np.einsum("mia,ma->mi", Ua, al)
    rows = []
    for q in shells:
        m = n2 == q
        cnt = int(m.sum())
        r = float(np.mean((Q[m, 0] * np.conj(Q[m, 1])).real) / math.sqrt(np.mean(np.abs(Q[m, 0]) ** 2) * np.mean(np.abs(Q[m, 1]) ** 2)))
        rows.append(dict(n2=int(q), count=cnt, r=r, z=r * math.sqrt(2 * cnt)))
    zz = np.array([x["z"] for x in rows])
    frac_ok = float(np.mean([abs(x["r"]) < 3 / math.sqrt(x["count"]) for x in rows]))
    x2 = float(np.sum(zz ** 2))
    out["M3"] = dict(t=recs[j]["time"], shells=len(rows), frac_within_3_over_sqrt_count=frac_ok,
                     chi2=x2, dof=len(rows), p=float(C2.sf(x2, len(rows))), rows=rows)
    print("M3", {k_: v for k_, v in out["M3"].items() if k_ != "rows"}, flush=True)
    _, fphi2 = read_fields(d2[j], ["phi2"])
    var_mesh = float(np.mean((fphi2["phi2"] - np.mean(fphi2["phi2"])) ** 2))
    var_own = float(np.sum(2 * np.abs(Qr[:, 1]) ** 2) / R.L ** 3)
    var_exp = float(np.sum(2 * W ** 2 * np.sum(np.abs(Ua[:, 1, :]) ** 2, axis=1)) / R.L ** 3)
    nind = int(np.sum(W > 0.5))
    # sampling scatter of the box variance: each hemisphere mode contributes 2 W^2 |u|^2 |a|^2 / L^3 with |a|^2 ~ Exp(1)
    contrib = 2 * W ** 2 * np.sum(np.abs(Ua[:, 1, :]) ** 2, axis=1) / R.L ** 3
    sig = float(np.sqrt(np.sum(contrib ** 2)))
    out["M7"] = dict(t=recs[j]["time"], var_mesh=var_mesh, var_own=var_own, var_expect=var_exp, n_ind=nind,
                     mesh_over_expect_minus_1=var_mesh / var_exp - 1, criterion_as_written=3 / math.sqrt(nind),
                     mesh_over_own_minus_1=var_mesh / var_own - 1, sampling_sigma_rel=sig / var_exp)
    print("M7", out["M7"], flush=True)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "spect.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    fs.use_style()
    cols = fs.series_colors(5)
    fig, axs = plt.subplots(1, 3, figsize=(12.0, 3.4))
    ax = axs[0]
    T = [x["t"] for x in out["M1"]]
    ax.semilogy(T, [max(x["max_rel"], 1e-18) for x in out["M1"]], "o-", color=cols[0], ms=3, label="inflaton sector: two fields vs one (max over fields)")
    ax.semilogy(T, [x["bound"] for x in out["M1"]], "--", color=cols[1], label=r"M1 bound $10\,(\mathrm{rms}\,\delta\chi)^2$")
    ax.set_xlabel("$t$"); ax.set_ylabel("rms difference / rms perturbation")
    ax.set_title("(a) M1", fontsize=9); ax.legend(fontsize=6, frameon=False)
    ax = axs[1]
    qs = sorted(m2rows)
    ax.semilogy(np.sqrt(qs), [abs(m2rows[q]["ratio_minus_1"]) + 1e-18 for q in qs], "o", color=cols[0], ms=3, label=r"$|P^{\rm mesh}_{\chi}/P^{\rm own}_{\chi}-1|$ at $N_k+3$")
    ax.axhline(1e-3, color="0.5", ls="--", lw=0.7); ax.axhline(5e-3, color="0.5", ls=":", lw=0.7)
    ax.set_xlabel("$|n|$"); ax.set_title("(b) M2", fontsize=9); ax.legend(fontsize=6, frameon=False)
    ax = axs[2]
    ax.plot(np.sqrt([x["n2"] for x in rows]), [x["r"] for x in rows], "o", color=cols[0], ms=3, label=r"$r_{\phi\chi}$ per shell")
    ax.plot(np.sqrt([x["n2"] for x in rows]), [3 / math.sqrt(x["count"]) for x in rows], "--", color="0.5", lw=0.7, label=r"$\pm 3/\sqrt{\rm count}$")
    ax.plot(np.sqrt([x["n2"] for x in rows]), [-3 / math.sqrt(x["count"]) for x in rows], "--", color="0.5", lw=0.7)
    ax.set_xlabel("$|n|$"); ax.set_title(f"(c) M3 at t = {recs[j]['time']:.2f}", fontsize=9); ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_spect"))


def cmd_ratio(a):
    """Second-order test of M1: per field and dump, rms(B - Z)/rms(A - Z) (A: spectator scale 1, B: scale 2, Z: off)."""
    names = ["phi", "Pi", "K", "chi", "gxx", "Axx", "Axy"]
    out = []
    for pa, pb, pz in zip(dumps(a.A), dumps(a.B), dumps(a.Z)):
        ha, fa = read_fields(pa, names); _, fb = read_fields(pb, names); _, fz = read_fields(pz, names)
        r = {}
        for nm in names:
            da = float(np.sqrt(np.mean((fa[nm] - fz[nm]) ** 2))); db = float(np.sqrt(np.mean((fb[nm] - fz[nm]) ** 2)))
            r[nm] = db / da if da > 0 else None
        out.append(dict(t=ha["time"], ratio=r))
        print(f"t={ha['time']:.2f} " + " ".join(f"{k}:{v:.4f}" if v else f"{k}:-" for k, v in r.items()), flush=True)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "ratio_M1.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    cols = fs.series_colors(len(names))
    fig, ax = plt.subplots(figsize=(5.0, 3.4))
    for i, nm in enumerate(names):
        ax.plot([x["t"] for x in out[1:]], [x["ratio"][nm] for x in out[1:]], "o-", ms=3, color=cols[i], label=nm)
    ax.axhline(4.0, color="0.5", ls="--", lw=0.7); ax.axhline(2.0, color="0.5", ls=":", lw=0.7)
    ax.set_xlabel("$t$"); ax.set_ylabel("(spectator x2 - off)/(x1 - off)")
    ax.set_title("M1: order of the spectator's effect on the inflaton sector", fontsize=8)
    ax.legend(fontsize=6, frameon=False, ncol=2)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_ratio_M1"))


# ------------------------------------------------------------------ tensor sector beside two fields (item 4)
def read_tmodes(path):
    hdr = {}
    with open(path) as fp:
        for ln in fp:
            if not ln.startswith("#"):
                continue
            w = ln[1:].split()
            for i, x in enumerate(w[:-1]):
                if x in ("time", "H", "a", "eps1", "eps2") and _isnum(w[i + 1]) and x not in hdr:
                    hdr[x] = float(w[i + 1])
    rows = np.loadtxt(path, comments="#")
    return hdr, rows


def cmd_tensor(a):
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import make_tensor as MT
    import make_cases as MC
    import tensor_ref as TR
    cs = MC.CASES["S2"]
    cc = R.CodeCase(cs["M2"], cs["p0"], cs["Nstar"], MC.HS, cs["nmax2"])
    bg = MT.TwoFieldBG(cc)
    ms = TR.ModeSolver(bg, MC.HS * math.sqrt(8 * math.pi), x_start=200.0)
    c = load_case("S2")
    tms = sorted(glob.glob(os.path.join(a.run, "mfc.sf.*.tmodes")))
    hdrs = [read_tmodes(p) for p in tms]
    times = [max(h["time"], 1e-12) for h, _ in hdrs]
    ref = R.evolve_after(c["M2_code"], c["phi"], c["pi"], c["modes"], times)
    rk = sorted(ref.keys())
    out = {"run": a.run, "twin": a.twin, "records": []}
    shells = [int(q) for q in hdrs[0][1][:, 0]]
    sol = {}
    Nts = [ref[t][2] for t in rk]
    for q in shells:
        h, hN = ms.solve(math.sqrt(q), np.array(Nts), "t")
        sol[q] = (h, hN)
    for j, (h, rows) in enumerate(hdrs):
        phi_r, pi_r, lna_r, _ = ref[rk[j]]
        b = R.bg_quantities(c["M2_code"], phi_r, pi_r)
        dh, ddh = [], []
        for r in rows:
            q = int(r[0])
            hc = complex(r[1], r[2]); dhc = complex(r[3], r[4])
            hr = sol[q][0][j]; dhr = sol[q][1][j] * b["H"]
            dh.append(abs(hc - hr) / abs(hr)); ddh.append(abs(dhc - dhr) / max(abs(dhr), 1e-300))
        rec = dict(t=h["time"], lna_code=math.log(h["a"]), lna_ref=lna_r, H_code=h["H"], H_ref=b["H"],
                   h_dev_max=float(max(dh)), dh_dev_max=float(max(ddh)), h_dev_med=float(np.median(dh)))
        out["records"].append(rec)
        print(json.dumps(rec), flush=True)
    # the scalar sector beside the tensor one: fields against the scalar-only twin, and the scalar .modes bytes
    phn, pin = field_names(2)
    names = phn + pin + ["chi", "K"]
    sc = []
    for p, q in zip(dumps(a.run), dumps(a.twin)):
        _, f1 = read_fields(p, names); h0, f0 = read_fields(q, names)
        d = {}
        for nm in names:
            pert = f0[nm] - np.mean(f0[nm])
            d[nm] = float(np.sqrt(np.mean((f1[nm] - f0[nm]) ** 2)) / max(np.sqrt(np.mean(pert ** 2)), 1e-300))
        sc.append(dict(t=h0["time"], rel=d))
    out["scalar_vs_twin"] = sc
    print("scalar sector vs twin (max over fields):", [max(x["rel"].values()) for x in sc], flush=True)
    mm = [(os.path.basename(p), sha(p) == sha(os.path.join(a.twin, os.path.basename(p))))
          for p in modes_files(a.run) if os.path.exists(os.path.join(a.twin, os.path.basename(p)))]
    out["scalar_modes_identical"] = mm
    print("scalar .modes identical:", sum(x[1] for x in mm), "of", len(mm), flush=True)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "tensor_S2.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    fs.use_style()
    cols = fs.series_colors(4)
    fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.4))
    T = [r["t"] for r in out["records"]]
    ax = axs[0]
    ax.semilogy(T, [max(r["h_dev_max"], 1e-17) for r in out["records"]], "o-", color=cols[0], ms=3, label="$h$ (max over shells)")
    ax.semilogy(T, [max(r["dh_dev_max"], 1e-17) for r in out["records"]], "s-", color=cols[1], ms=3, label="$h'$ (max over shells)")
    ax.semilogy(T, [max(abs(r["lna_code"] - r["lna_ref"]), 1e-17) for r in out["records"]], "^-", color=cols[2], ms=3, label=r"$|\ln a_{\rm code}-\ln a_{\rm ref}|$")
    ax.set_xlabel("$t$"); ax.set_ylabel("relative deviation")
    ax.set_title("(a) S2 + tensor: lockstep tensor modes vs Track E's solver", fontsize=8)
    ax.legend(fontsize=6, frameon=False)
    ax = axs[1]
    for i, nm in enumerate(names):
        ax.semilogy([x["t"] for x in sc], [max(x["rel"][nm], 1e-18) for x in sc], "o-", ms=2.5, color=fs.series_colors(len(names))[i], label=nm)
    ax.set_xlabel("$t$"); ax.set_ylabel("rms(with tensor - without)/rms perturbation")
    ax.set_title("(b) scalar sector beside the tensor sector", fontsize=9)
    ax.legend(fontsize=6, frameon=False, ncol=2)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_tensor_S2"))


# ------------------------------------------------------------------ bytes and lean dumps (item 3)
def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as fp:
        for chunk in iter(lambda: fp.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def data_files(d):
    out = []
    for root, _, files in os.walk(d):
        for f in files:
            if f.endswith(".athinput") or f == "athena.log":
                continue
            out.append(os.path.relpath(os.path.join(root, f), d))
    return sorted(out)


def cmd_bytes(a):
    res = []
    for A, B, lab in zip(a.a, a.b, a.labels):
        fa, fb = set(data_files(A)), set(data_files(B))
        common = sorted(fa & fb)
        if a.after is not None:
            # restart comparison: only dumps/records written after the restart time
            keep = []
            for f in common:
                if f.endswith(".dump"):
                    if ll.read_header(os.path.join(A, f))["time"] > a.after + 1e-12:
                        keep.append(f)
                elif f.endswith(".modes"):
                    if read_modes_record(os.path.join(A, f), 2)[0]["time"] > a.after + 1e-12:
                        keep.append(f)
                elif f.startswith("rst/"):
                    keep.append(f)          # restart files both runs wrote (after the restart time)
            common = keep
        same = [f for f in common if sha(os.path.join(A, f)) == sha(os.path.join(B, f))]
        diff = [f for f in common if f not in same]
        # a restart file begins with the text of the input deck (to the marker <par_end>): compare what follows
        tails = {}
        for f in diff:
            if f.endswith(".rst") or f.endswith(".rst.sf"):
                ra = open(os.path.join(A, f), "rb").read(); rb = open(os.path.join(B, f), "rb").read()
                ia, ib = ra.find(b"<par_end>"), rb.find(b"<par_end>")
                tails[f] = bool(ia >= 0 and ib >= 0 and ra[ia:] == rb[ib:])
        res.append(dict(label=lab, a=A, b=B, common=len(common), identical=len(same), differ=diff,
                        rst_identical_after_deck_text=tails, only_a=sorted(fa - fb), only_b=sorted(fb - fa)))
        print(f"{lab}: {len(same)} of {len(common)} common files identical; differ {diff}; rst identical after the deck text {tails}; only a {sorted(fa - fb)}; only b {sorted(fb - fa)}", flush=True)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, f"bytes_{a.name}.json"), "w") as fp:
        json.dump(res, fp, indent=1)


def cmd_hist(a):
    """History and constraint records after the restart time: rows of R1 against the same times of R0."""
    res = {}
    for f in ("mfc.sf.hst", "mfc.sf.con.hst"):
        def rows(path):
            out = []
            with open(path) as fp:
                for ln in fp:
                    if ln.startswith("#") or not ln.strip():
                        continue
                    out.append(ln.rstrip("\n"))
            return out
        r0 = rows(os.path.join(a.full, f)); r1 = rows(os.path.join(a.cont, f))
        t0 = {float(x.split()[0]): x for x in r0}
        t1 = {float(x.split()[0]): x for x in r1 if float(x.split()[0]) > a.after + 1e-12}
        both = sorted(set(t0) & set(t1))
        same = sum(1 for t in both if t0[t] == t1[t])
        res[f] = dict(rows_after=len(t1), matched_times=len(both), identical_text=same)
        print(f, res[f], flush=True)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "hist_restart.json"), "w") as fp:
        json.dump(res, fp, indent=1)


def cmd_lean(a):
    full = dumps(a.full)
    res = []
    for p in dumps(a.lean):
        hl = ll.read_header(p)
        match = [q for q in full if ll.read_header(q)["time"] == hl["time"]]
        if not match:
            continue
        hf = ll.read_header(match[0])
        _, fl = ll.read_dump(p, hl["names"])
        _, ff = ll.read_dump(match[0], hl["names"])
        cols = {nm: bool(np.array_equal(fl[nm].view(np.uint64), ff[nm].view(np.uint64))) for nm in hl["names"]}
        res.append(dict(time=hl["time"], names=hl["names"], identical=cols, size_lean=os.path.getsize(p),
                        size_full=os.path.getsize(match[0]), nvar_full=hf["nvar"]))
        print(f"t={hl['time']}: {sum(cols.values())} of {len(cols)} columns byte-identical; size {os.path.getsize(p)} vs {os.path.getsize(match[0])}", flush=True)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "lean.json"), "w") as fp:
        json.dump(res, fp, indent=1)


def main():
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("predict"); q.add_argument("out"); q.add_argument("--case", default="S2"); q.add_argument("--N", type=int, default=32)
    q = sub.add_parser("slice"); q.add_argument("out"); q.add_argument("--plus"); q.add_argument("--minus"); q.add_argument("--case", default="S2")
    q = sub.add_parser("kicks"); q.add_argument("out"); q.add_argument("--run"); q.add_argument("--case", default="S2")
    q = sub.add_parser("cross"); q.add_argument("out"); q.add_argument("--run"); q.add_argument("--case", default="S2")
    q = sub.add_parser("con"); q.add_argument("out"); q.add_argument("--runs", nargs="+"); q.add_argument("--labels", nargs="+"); q.add_argument("--case", default="S2")
    q = sub.add_parser("m4"); q.add_argument("out"); q.add_argument("--runs", nargs="+"); q.add_argument("--labels", nargs="+")
    q = sub.add_parser("bytes"); q.add_argument("out"); q.add_argument("--a", nargs="+"); q.add_argument("--b", nargs="+")
    q.add_argument("--labels", nargs="+"); q.add_argument("--name", default="cmp"); q.add_argument("--after", type=float, default=None)
    q = sub.add_parser("hist"); q.add_argument("out"); q.add_argument("--full"); q.add_argument("--cont"); q.add_argument("--after", type=float)
    q = sub.add_parser("lean"); q.add_argument("out"); q.add_argument("--full"); q.add_argument("--lean")
    q = sub.add_parser("tensor"); q.add_argument("out"); q.add_argument("--run"); q.add_argument("--twin")
    q = sub.add_parser("spect"); q.add_argument("out"); q.add_argument("--run2"); q.add_argument("--run1")
    q = sub.add_parser("ratio"); q.add_argument("out"); q.add_argument("--A"); q.add_argument("--B"); q.add_argument("--Z")
    a = p.parse_args()
    {"predict": cmd_predict, "slice": cmd_slice, "kicks": cmd_kicks, "cross": cmd_cross, "con": cmd_con, "m4": cmd_m4,
     "bytes": cmd_bytes, "hist": cmd_hist, "lean": cmd_lean, "tensor": cmd_tensor, "spect": cmd_spect, "ratio": cmd_ratio}[a.cmd](a)


if __name__ == "__main__":
    main()
