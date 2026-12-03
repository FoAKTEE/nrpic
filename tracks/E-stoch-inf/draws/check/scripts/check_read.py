#!/usr/bin/env python3
"""draws/check reader (Track E helper, batch 74): my own reading of the members of the
second-agent check of <scalar_field> noise_draws, and of the lead's eight-seed pairs.

Own parsers of the NRSFDMP2 dump and the .modes record (formats of coord/INTERFACES/
scalar_field_2.md section 4 and scalar_field_noise.cpp NoiseWriteState), own FFT with the
cell-centre phase, own slice transfer (scalar_field_slice.cpp formulae, written out here).
No module of python/nrpic and no script of core or of the lead is imported.

  check_read.py slice   --runs DIR --out DIR      members s{p,i,e}1..8
  check_read.py evolved --runs DIR --out DIR      members e{p,i}1..8, ee1
  check_read.py tensor  --runs DIR --out DIR      members t{p,i}1..4, te1
  check_read.py vzeta   --pair DIR --ind DIR --deck FILE --out DIR   (lead's members)
"""
import argparse
import filecmp
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle  # noqa: E402

L = 2.0 * np.pi  # box side of every deck read here (x1max - x1min)


# ------------------------------------------------------------------ parsers
def read_dump(path):
    b = open(path, "rb").read()
    assert b[:8] == b"NRSFDMP2", path
    h = np.frombuffer(b[8:64], dtype="<i8")
    nmb, nx1, nx2, nx3, nvar = (int(v) for v in h[:5])
    t = float(np.frombuffer(b[64:72], "<f8")[0])
    names = [b[72 + 16 * i:88 + 16 * i].rstrip(b"\0").decode() for i in range(nvar)]
    assert nmb == 1, "one MeshBlock expected"
    off = 72 + 16 * nvar + 4 * 8 + 6 * 8
    n = nx1 * nx2 * nx3
    out = {"time": t}
    for i, nm in enumerate(names):
        out[nm] = np.frombuffer(b[off + 8 * n * i: off + 8 * n * (i + 1)], "<f8").reshape(nx3, nx2, nx1)
    return out


def read_modes(path):
    hd = {}
    rows = []
    for line in open(path):
        if line.startswith("#"):
            w = line[1:].split()
            for j in range(len(w) - 1):
                try:
                    hd[w[j]] = float(w[j + 1])
                except ValueError:
                    pass
        elif line.strip():
            rows.append([float(x) for x in line.split()])
    r = np.array(rows)
    return hd, {int(n2): (complex(a, b), complex(c, d)) for n2, a, b, c, d in r[:, :5]}


# ------------------------------------------------------------------ modes, coefficients
def hemi_modes(nmax2):
    nmax = int(np.floor(np.sqrt(nmax2) + 1e-9))
    out = []
    for nx in range(0, nmax + 1):
        for ny in range(-nmax, nmax + 1):
            for nz in range(-nmax, nmax + 1):
                n2 = nx * nx + ny * ny + nz * nz
                if n2 < 1 or n2 > nmax2:
                    continue
                if nx > 0 or (nx == 0 and ny > 0) or (nx == 0 and ny == 0 and nz > 0):
                    out.append((nx, ny, nz))
    return np.array(out)


def coeffs(f, modes):
    """c_n of f = sum_n c_n exp(i k.x) at the modes n (x = cell centres from x1min = 0)."""
    N = f.shape[0]
    F = np.fft.fftn(f) / f.size  # axes (z, y, x)
    c = F[modes[:, 2] % N, modes[:, 1] % N, modes[:, 0] % N]
    return c * np.exp(-1j * np.pi * modes.sum(1) / N)


def dx_spectral(f):
    N = f.shape[0]
    k = 2 * np.pi / L * np.fft.fftfreq(N, 1.0 / N)
    k[N // 2] = 0.0
    return np.real(np.fft.ifftn(1j * k[None, None, :] * np.fft.fftn(f)))


def box_pi_dphi(d):
    return float(np.mean(d["Pi"] * dx_spectral(d["phi"])))


def stencil2(kh):  # nghost = 4 (StencilSecondSymbol of scalar_field_slice.cpp)
    return 49.0 / 18.0 - 3.0 * np.cos(kh) + 0.3 * np.cos(2 * kh) - np.cos(3 * kh) / 45.0


# ------------------------------------------------------------------ slice transfer
def slice_transfer(hd, tab, modes, N):
    """T^f, T^P per mode of the slice with slice_window = false (A = norm R, B = norm dR)."""
    pib, hub, a, e1, e2 = hd["Pi_b"], hd["H"], hd["a"], hd["eps1"], hd["eps2"]
    norm = 1.0 / (L * np.sqrt(L))
    h = L / N
    kh = 2 * np.pi * modes / N
    k2 = stencil2(kh).sum(1) / h ** 2
    psi = -e1 * hub * a * a / k2
    n2 = (modes ** 2).sum(1)
    A = norm * np.array([tab[int(s)][0] for s in n2])
    B = norm * np.array([tab[int(s)][1] for s in n2])
    amp = A - psi * B
    c_phi, c_pi = pib / hub, pib * (e1 + 0.5 * e2)
    return c_phi * amp, c_phi * B - c_pi * amp


def solve_xi_eta(phi, pi, Tf, Tp):
    """phi = Re(Tf) xi + i Im(Tf) eta, pi = Re(Tp) xi + i Im(Tp) eta, per mode."""
    a11, a12, a21, a22 = Tf.real, 1j * Tf.imag, Tp.real, 1j * Tp.imag
    det = a11 * a22 - a12 * a21
    xi = (phi * a22 - a12 * pi) / det
    eta = (a11 * pi - a21 * phi) / det
    return xi, eta


def files_identical(d1, d2):
    names = sorted(os.path.basename(p) for p in glob.glob(os.path.join(d1, "*"))
                   if os.path.isfile(p) and not p.endswith("athena.log"))
    bad = [n for n in names if not filecmp.cmp(os.path.join(d1, n), os.path.join(d2, n), shallow=False)]
    return len(names), bad


# ------------------------------------------------------------------ slice members
def do_slice(a):
    modes = hemi_modes(64)
    kx = 2 * np.pi / L * modes[:, 0]
    res = {"members": {}, "modes_on_H": int(len(modes))}
    xs, es, xps = [], [], []
    J = {"pair": [], "independent": []}
    Jform = {}
    worst_pair = worst_keep = 0.0
    for i in range(1, 9):
        P = read_dump(f"{a.runs}/sp{i}/sr.sf.00000.dump")
        I = read_dump(f"{a.runs}/si{i}/sr.sf.00000.dump")
        hd, tab = read_modes(f"{a.runs}/sp{i}/sr.sf.00000.modes")
        N = P["phi"].shape[0]
        Tf, Tp = slice_transfer(hd, tab, modes, N)
        cfP, cpP = coeffs(P["phi"], modes), coeffs(P["Pi"], modes)
        cfI, cpI = coeffs(I["phi"], modes), coeffs(I["Pi"], modes)
        xP, eP = solve_xi_eta(cfP, cpP, Tf, Tp)
        xI, eI = solve_xi_eta(cfI, cpI, Tf, Tp)
        rms = np.sqrt(np.mean(np.abs(xP) ** 2))
        d_pair = float(np.max(np.abs(eP - xP)) / rms)
        d_keep = float(np.max(np.abs(xI - xP)) / rms)
        worst_pair, worst_keep = max(worst_pair, d_pair), max(worst_keep, d_keep)
        nfile, bad = files_identical(f"{a.runs}/sp{i}", f"{a.runs}/se{i}")
        # box mean of Pi d_x phi: real space against the mode sum with the realised draws
        wim = (Tf * np.conj(Tp)).imag
        jP, jI = box_pi_dphi(P), box_pi_dphi(I)
        jP_draw = float(-2 * np.sum(kx * wim * np.abs(xP) ** 2))
        jI_draw = float(-2 * np.sum(kx * wim * (xI * np.conj(eI)).real))
        J["pair"].append(jP)
        J["independent"].append(jI)
        Jform = {"mean_pair": float(-2 * np.sum(kx * wim)), "sd_pair": float(np.sqrt(4 * np.sum(kx ** 2 * wim ** 2))),
                 "sd_independent": float(np.sqrt(2 * np.sum(kx ** 2 * wim ** 2)))}
        res["members"][i] = {"pair_eta_minus_xi_max_over_rms": d_pair,
                             "indep_xi_minus_pair_alpha_max_over_rms": d_keep,
                             "indep_eta_minus_xi_rms_over_rms": float(np.sqrt(np.mean(np.abs(eI - xI) ** 2)) / rms),
                             "pair_mean_abs_alpha2": float(np.mean(np.abs(xP) ** 2)),
                             "equal_files": nfile, "equal_files_differing": bad,
                             "J_pair_real": jP, "J_pair_drawsum": jP_draw,
                             "J_ind_real": jI, "J_ind_drawsum": jI_draw}
        xs.append(xI)
        es.append(eI)
        xps.append(xP)
        # coherence per shell (pooled over modes of the shell on H)
        if i == 8:
            res["coherence"] = coherence_table(modes, [coeffs(read_dump(f"{a.runs}/sp{j}/sr.sf.00000.dump")["phi"], modes) for j in range(1, 9)],
                                               [coeffs(read_dump(f"{a.runs}/sp{j}/sr.sf.00000.dump")["Pi"], modes) for j in range(1, 9)],
                                               [coeffs(read_dump(f"{a.runs}/si{j}/sr.sf.00000.dump")["phi"], modes) for j in range(1, 9)],
                                               [coeffs(read_dump(f"{a.runs}/si{j}/sr.sf.00000.dump")["Pi"], modes) for j in range(1, 9)],
                                               Tf=Tf, Tp=Tp)
    xs, es, xps = np.array(xs), np.array(es), np.array(xps)
    n = es.size
    st = {"n": int(n), "mean_abs_eta2": float(np.mean(np.abs(es) ** 2)), "se_abs2": float(1 / np.sqrt(n)),
          "mean_abs_xi2": float(np.mean(np.abs(xs) ** 2)),
          "mean_xi_conj_eta": [float(np.mean(xs * np.conj(es)).real), float(np.mean(xs * np.conj(es)).imag)],
          "mean_eta_eta": [float(np.mean(es * es).real), float(np.mean(es * es).imag)],
          "se_cross_part": float(np.sqrt(0.5 / n)),
          "corr_abs2": float(np.corrcoef(np.abs(xs).ravel() ** 2, np.abs(es).ravel() ** 2)[0, 1]),
          "var_re_eta": float(np.var(es.real)), "var_im_eta": float(np.var(es.imag))}
    from scipy import stats as sst
    st["ks_p_re"] = float(sst.kstest(es.real.ravel() / np.sqrt(0.5), "norm").pvalue)
    st["ks_p_im"] = float(sst.kstest(es.imag.ravel() / np.sqrt(0.5), "norm").pvalue)
    # eta of seed i against xi and eta of seed j != i (largest |corr| of the complex series)
    cc = []
    for i in range(8):
        for j in range(8):
            if i != j:
                cc.append(abs(np.mean(es[i] * np.conj(es[j]))))
                cc.append(abs(np.mean(es[i] * np.conj(xs[j]))))
    st["max_abs_cross_seed_corr"] = float(max(cc))
    st["se_cross_seed"] = float(1 / np.sqrt(es.shape[1]))
    res["eta_statistics"] = st
    res["worst_pair_eta_minus_xi"] = worst_pair
    res["worst_indep_xi_minus_pair_alpha"] = worst_keep
    jp, ji = np.array(J["pair"]), np.array(J["independent"])
    res["J_x"] = {"formula": Jform, "pair": jp.tolist(), "independent": ji.tolist(),
                  "pair_mean": float(jp.mean()), "pair_se_formula": Jform["sd_pair"] / np.sqrt(8),
                  "pair_z_vs_formula": float((jp.mean() - Jform["mean_pair"]) / (Jform["sd_pair"] / np.sqrt(8))),
                  "pair_mean_over_se_from_zero": float(jp.mean() / (Jform["sd_pair"] / np.sqrt(8))),
                  "ind_mean": float(ji.mean()), "ind_z_vs_zero": float(ji.mean() / (Jform["sd_independent"] / np.sqrt(8))),
                  "max_rel_real_vs_drawsum": float(max(abs(m["J_pair_real"] - m["J_pair_drawsum"]) / abs(m["J_pair_drawsum"])
                                                       for m in res["members"].values())),
                  "max_abs_ind_real_minus_drawsum_over_sd": float(max(abs(m["J_ind_real"] - m["J_ind_drawsum"])
                                                                      for m in res["members"].values()) / Jform["sd_independent"])}
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "slice.json"), "w"), indent=1, default=str)
    # figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(12, 3.6))
    rms = np.sqrt(np.mean(np.abs(xps) ** 2))
    ax[0].hist(np.log10(np.abs(xs - xps).ravel() / rms + 1e-30), bins=60, histtype="step", label=r"indep. $\xi$ vs pair $\alpha$")
    ax[0].hist(np.log10(np.abs(es - xs).ravel() / rms + 1e-30), bins=60, histtype="step", label=r"indep. $\eta - \xi$")
    pe = []
    for i in range(1, 9):
        pass
    ax[0].set_xlabel(r"log$_{10}$ |difference| / rms draw")
    ax[0].set_ylabel("modes")
    ax[0].legend(fontsize=7)
    x = np.linspace(-4, 4, 200)
    ax[1].hist(es.real.ravel() / np.sqrt(0.5), bins=60, density=True, histtype="step", label=r"Re $\eta/\sqrt{1/2}$")
    ax[1].hist(es.imag.ravel() / np.sqrt(0.5), bins=60, density=True, histtype="step", label=r"Im $\eta/\sqrt{1/2}$")
    ax[1].plot(x, np.exp(-x ** 2 / 2) / np.sqrt(2 * np.pi), "k--", lw=1)
    ax[1].set_xlabel("second draw recovered from the slice")
    ax[1].legend(fontsize=7)
    sd1 = Jform["sd_pair"]
    ax[2].plot(np.arange(1, 9), jp / sd1, "o", label="pair")
    ax[2].plot(np.arange(1, 9), ji / sd1, "s", label="independent")
    ax[2].axhline(Jform["mean_pair"] / sd1, color="C0", ls=":")
    ax[2].axhline(0, color="k", lw=0.8)
    ax[2].set_xlabel("seed")
    ax[2].set_ylabel(r"$\langle\Pi\,\partial_x\phi\rangle$ / one-draw sd")
    ax[2].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_slice.png"), dpi=150)
    print(json.dumps({k: v for k, v in res.items() if k not in ("members", "coherence")}, indent=1))


def coherence_table(modes, fP, pP, fI, pI, Tf=None, Tp=None, rP=None):
    n2 = (modes ** 2).sum(1)
    out = {}
    for s in np.unique(n2):
        m = n2 == s
        cP = sum(np.sum(f[m] * np.conj(p[m])) for f, p in zip(fP, pP))
        aP = sum(np.sum(np.abs(f[m]) ** 2) for f in fP)
        bP = sum(np.sum(np.abs(p[m]) ** 2) for p in pP)
        cI = sum(np.sum(f[m] * np.conj(p[m])) for f, p in zip(fI, pI))
        aI = sum(np.sum(np.abs(f[m]) ** 2) for f in fI)
        bI = sum(np.sum(np.abs(p[m]) ** 2) for p in pI)
        row = {"modes": int(m.sum()), "coh_pair": float(abs(cP) ** 2 / (aP * bP)),
               "coh_ind": float(abs(cI) ** 2 / (aI * bI)),
               "cos2_from_pair_phase": float(np.cos(np.angle(cP)) ** 2),
               "im_over_abs_pair": float(cP.imag / abs(cP)), "im_over_sqrtab_ind": float(cI.imag / np.sqrt(aI * bI)),
               "powphi_ratio_ind_pair": float(aI / aP), "powpi_ratio_ind_pair": float(bI / bP)}
        if Tf is not None:
            w = Tf[m][0] * np.conj(Tp[m][0])
            row["cos2_from_transfer"] = float(np.cos(np.angle(w)) ** 2)
        out[int(s)] = row
    return out


# ------------------------------------------------------------------ evolved members
def read_con(path):
    rows = [l.split() for l in open(path) if not l.startswith("#") and l.strip()]
    return np.array([[float(x) for x in r] for r in rows])


def do_evolved(a):
    modes = hemi_modes(64)
    n2 = (modes ** 2).sum(1)
    kx = 2 * np.pi / L * modes[:, 0]
    res = {}
    for dn in (1, 2):
        fP, pP, fI, pI, jP, jI, mP, mI = [], [], [], [], [], [], [], []
        for i in range(1, 9):
            for kind, F, Pp, J, M in (("p", fP, pP, jP, mP), ("i", fI, pI, jI, mI)):
                d = read_dump(f"{a.runs}/e{kind}{i}/sr.sf.{dn:05d}.dump")
                F.append(coeffs(d["phi"], modes))
                Pp.append(coeffs(d["Pi"], modes))
                J.append(box_pi_dphi(d))
                con = read_con(f"{a.runs}/e{kind}{i}/sr.sf.con.hst")
                r = np.argmin(np.abs(con[:, 0] - d["time"]))
                M.append((float(con[r, 0]), float(con[r, 21]), float(con[r, 22]), float(con[r, 23])))
        t = float(d["time"])
        coh = coherence_table(modes, fP, pP, fI, pI)
        # ensemble prediction of J_x: |C_s| from the independent members' powers, phase from the pair members
        Ef, sd1, sd2 = 0.0, 0.0, 0.0
        for s, row in coh.items():
            m = n2 == s
            pf = np.mean([np.mean(np.abs(f[m]) ** 2) for f in fI])
            pp = np.mean([np.mean(np.abs(p[m]) ** 2) for p in pI])
            cP = sum(np.sum(f[m] * np.conj(p[m])) for f, p in zip(fP, pP))
            w = np.sqrt(pf * pp) * np.sin(np.angle(cP))
            Ef += -2 * np.sum(kx[m]) * w
            sd1 += 4 * np.sum(kx[m] ** 2) * w ** 2
            sd2 += 2 * np.sum(kx[m] ** 2) * w ** 2
        sd1, sd2 = np.sqrt(sd1), np.sqrt(sd2)
        # mode-sum identity per run (real space against -2 sum_H k_x Im(phi Pi*), band only)
        ident = [abs(j - (-2 * np.sum(kx * (f * np.conj(p)).imag))) / sd1 for j, f, p in zip(jP + jI, fP + fI, pP + pI)]
        jp, ji = np.array(jP), np.array(jI)
        # power per shell: pooled chi-square of the ind/pair ratios (errors from the per-mode scatter)
        chi = []
        for s in coh:
            m = n2 == s
            if m.sum() * 8 < 40:
                continue
            for F1, F2 in ((fP, fI), (pP, pI)):
                v1 = np.concatenate([np.abs(f[m]) ** 2 for f in F1])
                v2 = np.concatenate([np.abs(f[m]) ** 2 for f in F2])
                r = v2.mean() / v1.mean()
                e = r * np.sqrt((v1.std() / v1.mean()) ** 2 / v1.size + (v2.std() / v2.mean()) ** 2 / v2.size)
                chi.append(((r - 1) / e) ** 2)
        cohW = {s: r for s, r in coh.items()}
        res[f"dump{dn}"] = {
            "time": t, "coherence": cohW,
            "power_chi2_per_dof": float(np.mean(chi)), "power_dof": len(chi),
            "J_pair": jp.tolist(), "J_ind": ji.tolist(),
            "J_formula_pair_mean": float(Ef), "J_sd_one_draw": float(sd1), "J_sd_two_draws": float(sd2),
            "J_pair_mean_over_sd1": float(jp.mean() / sd1), "J_pair_formula_over_sd1": float(Ef / sd1),
            "J_pair_z_vs_formula": float((jp.mean() - Ef) / (sd1 / np.sqrt(8))),
            "J_ind_mean_over_sd1": float(ji.mean() / sd1), "J_ind_z_vs_zero": float(ji.mean() / (sd2 / np.sqrt(8))),
            "J_scatter_pair_over_sd1": float(jp.std(ddof=1) / sd1), "J_scatter_ind_over_sd2": float(ji.std(ddof=1) / sd2),
            "max_identity_residual_over_sd1": float(max(ident)),
            "Mx_over_8piJ_pair": [float(mm[1] / (8 * np.pi * j)) for mm, j in zip(mP, jP)],
            "Mx_minus_8piJ_over_8pi_sd1_ind": [float((mm[1] - 8 * np.pi * j) / (8 * np.pi * sd1)) for mm, j in zip(mI, jI)],
            "con_time_offset": float(max(abs(mm[0] - t) for mm in mP + mI)),
            "Mxyz_pair": [list(mm[1:]) for mm in mP], "Mxyz_ind": [list(mm[1:]) for mm in mI],
        }
    nfile, bad = files_identical(f"{a.runs}/ep1", f"{a.runs}/ee1")
    res["equal_control"] = {"files": nfile, "differing": bad}
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "evolved.json"), "w"), indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(1, 4, figsize=(15, 3.6))
    for dn, mk in ((1, "o"), (2, "s")):
        r = res[f"dump{dn}"]
        ss = sorted(r["coherence"])
        sh = np.sqrt(np.array(ss, float))
        ax[0].plot(sh, [r["coherence"][s]["powphi_ratio_ind_pair"] for s in ss], mk, ms=3, label=f"phi t={r['time']:.2f}")
        ax[0].plot(sh, [r["coherence"][s]["powpi_ratio_ind_pair"] for s in ss], mk, ms=3, mfc="none", label=f"Pi t={r['time']:.2f}")
        ax[1].plot(sh, [r["coherence"][s]["coh_pair"] for s in ss], mk, color="C0", ms=3, label=f"pair t={r['time']:.2f}")
        ax[1].plot(sh, [r["coherence"][s]["coh_ind"] for s in ss], mk, color="C1", ms=3, label=f"indep. t={r['time']:.2f}")
        ax[1].plot(sh, [r["coherence"][s]["cos2_from_pair_phase"] for s in ss], "_", color="k", ms=6)
        ax[2].plot(np.arange(1, 9) + (dn - 1.5) * 0.2, np.array(r["J_pair"]) / r["J_sd_one_draw"], mk, color="C0")
        ax[2].plot(np.arange(1, 9) + (dn - 1.5) * 0.2, np.array(r["J_ind"]) / r["J_sd_one_draw"], mk, color="C1")
        ax[2].axhline(r["J_pair_formula_over_sd1"], color="C0", ls=":", lw=1)
        ax[3].plot(np.arange(1, 9), r["Mx_over_8piJ_pair"], mk, label=f"t={r['time']:.2f}")
    ax[0].axhline(1, color="k", lw=0.8)
    ax[0].set_xlabel("|n| of the shell")
    ax[0].set_ylabel("power: independent / pair")
    ax[0].legend(fontsize=6)
    ax[1].set_xlabel("|n| of the shell")
    ax[1].set_ylabel("coherence on H (bars: cos$^2$ of pair phase)")
    ax[1].legend(fontsize=6)
    ax[2].axhline(0, color="k", lw=0.8)
    ax[2].set_xlabel("seed (pair blue, indep. orange)")
    ax[2].set_ylabel(r"$\langle\Pi\partial_x\phi\rangle$ / one-draw sd")
    ax[3].axhline(1, color="k", lw=0.8)
    ax[3].set_xlabel("seed (pair members)")
    ax[3].set_ylabel(r"$\langle M_x\rangle / 8\pi\langle\Pi\partial_x\phi\rangle$")
    ax[3].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_evolved.png"), dpi=150)
    print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != "coherence"} if isinstance(v, dict) else v)
                      for k, v in res.items()}, indent=1))


# ------------------------------------------------------------------ tensor members
def a_dx_g(d):
    comps = [("xx", 1), ("xy", 2), ("xz", 2), ("yy", 1), ("yz", 2), ("zz", 1)]
    return float(sum(w * np.mean(d["A" + c] * dx_spectral(d["g" + c])) for c, w in comps))


def do_tensor(a):
    res = {}
    for dn in (0, 1, 2):
        row = {}
        for kind in ("p", "i"):
            v = [a_dx_g(read_dump(f"{a.runs}/t{kind}{i}/usrt.sf.{dn:05d}.dump")) for i in range(1, 5)]
            row[kind] = v
        row["time"] = read_dump(f"{a.runs}/tp1/usrt.sf.{dn:05d}.dump")["time"]
        sc = np.std(row["p"] + row["i"], ddof=1)
        row["pair_mean_over_se"] = float(np.mean(row["p"]) / (np.std(row["p"], ddof=1) / 2))
        row["ind_mean_over_se"] = float(np.mean(row["i"]) / (np.std(row["i"], ddof=1) / 2))
        res[f"dump{dn}"] = row
    th = {}
    for kind in ("p", "i"):
        for i in range(1, 5):
            h = read_con(f"{a.runs}/t{kind}{i}/usrt.sf.tens.hst")
            th[f"{kind}{i}"] = {"r5_3_first": float(h[0, 4] / h[0, 2]), "r6_4_first": float(h[0, 5] / h[0, 3]),
                                "r5_3_last": float(h[-1, 4] / h[-1, 2]), "r6_4_last": float(h[-1, 5] / h[-1, 3]),
                                "col3_last": float(h[-1, 2]), "col7_last": float(h[-1, 6])}
    res["tens_hst"] = th
    nfile, bad = files_identical(f"{a.runs}/tp1", f"{a.runs}/te1")
    res["equal_control"] = {"files": nfile, "differing": bad}
    os.makedirs(a.out, exist_ok=True)
    json.dump(res, open(os.path.join(a.out, "tensor.json"), "w"), indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
    for dn in (0, 1, 2):
        r = res[f"dump{dn}"]
        ax[0].plot([r["time"] - 0.03] * 4, r["p"], "o", color="C0", label="pair" if dn == 0 else None)
        ax[0].plot([r["time"] + 0.03] * 4, r["i"], "s", color="C1", label="independent" if dn == 0 else None)
    ax[0].axhline(0, color="k", lw=0.8)
    ax[0].set_xlabel("t")
    ax[0].set_ylabel(r"$\langle \tilde A_{ij}\partial_x\tilde\gamma_{ij}\rangle$ per seed")
    ax[0].legend(fontsize=7)
    keys = sorted(th)
    ax[1].plot(range(len(keys)), [th[k]["r5_3_first"] - 1 for k in keys], "o", label="col5/col3 - 1, t=0")
    ax[1].plot(range(len(keys)), [th[k]["r6_4_first"] - 1 for k in keys], "s", label="col6/col4 - 1, t=0")
    ax[1].plot(range(len(keys)), [th[k]["r5_3_last"] - 1 for k in keys], "^", label="col5/col3 - 1, t=1")
    ax[1].plot(range(len(keys)), [th[k]["r6_4_last"] - 1 for k in keys], "v", label="col6/col4 - 1, t=1")
    ax[1].set_xticks(range(len(keys)))
    ax[1].set_xticklabels(keys)
    ax[1].axhline(0, color="k", lw=0.8)
    ax[1].set_ylabel("realisation sum / mesh variance - 1")
    ax[1].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_tensor.png"), dpi=150)
    print(json.dumps(res, indent=1))


# ------------------------------------------------------------------ lead's members: var phi
def deck_value(deck, key):
    for line in open(deck):
        w = line.split("#")[0].split("=")
        if len(w) == 2 and w[0].strip() == key:
            return float(w[1])
    raise KeyError(key)


def do_vzeta(a):
    dn = a.dump
    out = {"dump": dn, "seeds": {}}
    rel = {"phi": [], "Pi": []}
    for i in range(8):
        v = {}
        for ens, root, pre in (("pair", a.pair, "f"), ("ind", a.ind, "i")):
            for sg in ("p", "m"):
                d = read_dump(f"{root}/{pre}{sg}00{i}/usr.sf.{dn:05d}.dump")
                for q in ("phi", "Pi"):
                    v[(ens, sg, q)] = float(np.var(d[q]))
        for q in ("phi", "Pi"):
            vp = 0.5 * (v[("pair", "p", q)] + v[("pair", "m", q)])
            vi = 0.5 * (v[("ind", "p", q)] + v[("ind", "m", q)])
            rel[q].append(vi / vp - 1)
        out["seeds"][i] = {f"{k[0]}_{k[1]}_{k[2]}": val for k, val in v.items()}
        out["time"] = d["time"]
    for q in ("phi", "Pi"):
        r = np.array(rel[q])
        out[f"rel_{q}"] = r.tolist()
        out[f"rel_{q}_mean"] = float(r.mean())
        out[f"rel_{q}_se"] = float(r.std(ddof=1) / np.sqrt(8))
        out[f"rel_{q}_sd_per_seed"] = float(r.std(ddof=1))
    # derived sd of the paired relative difference of var phi from the .modes record (T ~ W R)
    hd, tab = read_modes(f"{a.pair}/fp000/usr.sf.{dn:05d}.modes")
    sharp, sigma, nmax2 = deck_value(a.deck, "noise_sharpness"), deck_value(a.deck, "noise_sigma"), 64
    modes = hemi_modes(nmax2)
    n2 = (modes ** 2).sum(1)
    k = 2 * np.pi / L * np.sqrt(n2)
    W = 0.5 * (1 + np.tanh(sharp * np.log(sigma * hd["a"] * hd["H"] / k)))
    T = W * np.array([tab[int(s)][0] for s in n2])
    s2 = np.sin(np.angle(T)) ** 2
    sd_rel = np.sqrt(8 * np.sum(np.abs(T) ** 4 * s2)) / (2 * np.sum(np.abs(T) ** 2))
    sd_unp = np.sqrt(4 * np.sum(np.abs(T) ** 4)) / (2 * np.sum(np.abs(T) ** 2))
    out["derived_sd_rel_per_seed"] = float(sd_rel)
    out["derived_sd_rel_unpaired_per_seed"] = float(sd_unp)
    out["derived_se_8"] = float(sd_rel / np.sqrt(8))
    out["z_phi_vs_derived"] = float(out["rel_phi_mean"] / (sd_rel / np.sqrt(8)))
    out["weighted_sin2"] = float(np.sum(np.abs(T) ** 4 * s2) / np.sum(np.abs(T) ** 4))
    out["modes_header"] = hd
    # per-shell weights for the figure
    os.makedirs(a.out, exist_ok=True)
    json.dump(out, open(os.path.join(a.out, "vzeta.json"), "w"), indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
    ax[0].plot(np.arange(8), 100 * np.array(rel["phi"]), "o", label="var phi")
    ax[0].plot(np.arange(8), 100 * np.array(rel["Pi"]), "s", mfc="none", label="var Pi")
    ax[0].axhline(0, color="k", lw=0.8)
    ax[0].axhspan(-100 * sd_rel, 100 * sd_rel, color="grey", alpha=0.2, label="derived per-seed sd")
    ax[0].axhline(100 * out["rel_phi_mean"], color="C0", ls=":")
    ax[0].set_xlabel("seed index (lead's members)")
    ax[0].set_ylabel("independent / pair - 1 (per cent)")
    ax[0].legend(fontsize=7)
    sh = np.unique(n2)
    ws = [np.sum(np.abs(T[n2 == s]) ** 4) for s in sh]
    ax[1].plot(np.sqrt(sh), [np.sin(np.angle(T[n2 == s][0])) ** 2 for s in sh], "o", ms=3, label=r"sin$^2\theta$ per shell")
    ax2 = ax[1].twinx()
    ax2.plot(np.sqrt(sh), np.array(ws) / max(ws), "-", color="C1", label=r"weight $\sum|T|^4$")
    ax[1].set_xlabel("|n| of the shell")
    ax[1].set_ylabel(r"sin$^2$ of the phase of $W R$ at the dump")
    ax2.set_ylabel("relative weight")
    ax[1].legend(fontsize=7, loc="upper left")
    ax2.legend(fontsize=7, loc="upper right")
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_vzeta.png"), dpi=150)
    print(json.dumps({k: v for k, v in out.items() if k != "seeds"}, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["slice", "evolved", "tensor", "vzeta"])
    ap.add_argument("--runs")
    ap.add_argument("--pair")
    ap.add_argument("--ind")
    ap.add_argument("--deck")
    ap.add_argument("--dump", type=int, default=4)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    {"slice": do_slice, "evolved": do_evolved, "tensor": do_tensor, "vzeta": do_vzeta}[a.what](a)


if __name__ == "__main__":
    main()
