#!/usr/bin/env python3
"""Monte Carlo check of DERIVATION.md (draws/check): one draw per pair (i) against two
independent draws, in the operator form (2.2) and in the form (7.2) with the first draw kept.

numpy only. Writes results/mc_derivation.json and fig/fig_mc_derivation.png into --out
(the run directory) and prints a summary. Every statistic is compared with its formula in
units of its Monte Carlo standard error.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle  # noqa: E402  (vendored copy of python/nrpic/figstyle.py)


def hemisphere(n):
    """Core-like hemisphere: n_x > 0, or n_x == 0 and n_y > 0, or n_x == n_y == 0 and n_z > 0."""
    nx, ny, nz = n[..., 0], n[..., 1], n[..., 2]
    return (nx > 0) | ((nx == 0) & (ny > 0)) | ((nx == 0) & (ny == 0) & (nz > 0))


def cn(rng, shape):
    """Circular complex normal CN(0,1): E|z|^2 = 1."""
    return (rng.standard_normal(shape) + 1j * rng.standard_normal(shape)) / np.sqrt(2.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--nreal", type=int, default=4000)
    ap.add_argument("--nmax", type=float, default=4.0)
    ap.add_argument("--seed", type=int, default=20261203)
    a = ap.parse_args()
    os.makedirs(os.path.join(a.out, "results"), exist_ok=True)
    os.makedirs(os.path.join(a.out, "fig"), exist_ok=True)
    rng = np.random.default_rng(a.seed)

    # modes of the band 1 <= |n| <= nmax in the hemisphere H (no self-conjugate vectors)
    r = np.arange(-int(a.nmax), int(a.nmax) + 1)
    n = np.stack(np.meshgrid(r, r, r, indexing="ij"), -1).reshape(-1, 3)
    nn = np.sqrt((n ** 2).sum(1))
    sel = (nn >= 1) & (nn <= a.nmax) & hemisphere(n)
    nH = n[sel].astype(float)
    kH = 2 * np.pi * nH  # box side 1
    mag = np.sqrt((nH ** 2).sum(1))
    shells = np.unique(np.round(mag ** 2).astype(int))
    # complex (u, p) per |k|^2: random phases and moduli, Im(u p^*) not small
    u_s, p_s = {}, {}
    for s2 in shells:
        u_s[s2] = rng.uniform(0.5, 1.5) * np.exp(1j * rng.uniform(0, 2 * np.pi))
        p_s[s2] = rng.uniform(0.5, 1.5) * np.exp(1j * rng.uniform(0, 2 * np.pi))
    key = np.round(mag ** 2).astype(int)
    u = np.array([u_s[s] for s in key])
    p = np.array([p_s[s] for s in key])
    M = len(u)
    S = a.nreal

    alpha = cn(rng, (S, M))        # the existing draw on H
    alpha_m = cn(rng, (S, M))      # the draw of -k in the operator form (2.2)
    eta = cn(rng, (S, M))          # the new draw of form (7.2)

    ens = {}
    ens["i_pair"] = (u * alpha, p * alpha)
    ens["ii_operator"] = ((u * alpha + np.conj(u) * np.conj(alpha_m)) / np.sqrt(2),
                          (p * alpha + np.conj(p) * np.conj(alpha_m)) / np.sqrt(2))
    ens["ii_first_kept"] = (u.real * alpha + 1j * u.imag * eta,
                            p.real * alpha + 1j * p.imag * eta)

    upc = u * np.conj(p)
    res = {"modes_on_H": int(M), "realisations": S, "nmax": a.nmax, "seed": a.seed, "ensembles": {}}
    worst = 0.0
    for name, (ph, pi) in ens.items():
        out = {}
        # power per mode, field and momentum: ratio to |u|^2, |p|^2 averaged over modes
        pw_phi = (np.abs(ph) ** 2).mean(0) / np.abs(u) ** 2
        pw_pi = (np.abs(pi) ** 2).mean(0) / np.abs(p) ** 2
        out["power_phi_ratio_mean"] = float(pw_phi.mean())
        out["power_pi_ratio_mean"] = float(pw_pi.mean())
        # s.e. of a per-mode mean of an exponential variable: 1/sqrt(S); of the mode average 1/sqrt(S M)
        se_pw = 1 / np.sqrt(S * M)
        z_pw = max(abs(out["power_phi_ratio_mean"] - 1), abs(out["power_pi_ratio_mean"] - 1)) / se_pw
        # per-mode cross-spectrum on H
        cr = (ph * np.conj(pi)).mean(0)
        exp_im = upc.imag if name == "i_pair" else np.zeros(M)
        exp_re = upc.real
        se_c = np.sqrt((np.abs(ph) ** 2 * np.abs(pi) ** 2).mean(0) / 2 / S)
        z_im = np.max(np.abs(cr.imag - exp_im) / se_c)
        z_re = np.max(np.abs(cr.real - exp_re) / se_c)
        out["cross_im_max_z"] = float(z_im)
        out["cross_re_max_z"] = float(z_re)
        out["cross_im_over_im_up_mean"] = float(np.mean(cr.imag / upc.imag))
        # pseudo-power <phi_k phi_k>
        out["pseudo_power_max_abs"] = float(np.max(np.abs((ph * ph).mean(0))) / np.mean(np.abs(u) ** 2))
        # coherence per mode
        coh = np.abs(cr) ** 2 / ((np.abs(ph) ** 2).mean(0) * (np.abs(pi) ** 2).mean(0))
        exp_coh = np.ones(M) if name == "i_pair" else exp_re ** 2 / (np.abs(u) ** 2 * np.abs(p) ** 2)
        out["coherence_mean"] = float(coh.mean())
        out["coherence_formula_mean"] = float(exp_coh.mean())
        out["coherence_max_abs_dev"] = float(np.max(np.abs(coh - exp_coh)))
        # scatter of the cross-power estimator Re(phi_k Pi_k^*)
        vre = (ph * np.conj(pi)).real.var(0)
        exp_vre = exp_re ** 2 if name == "i_pair" else exp_re ** 2 + upc.imag ** 2 / 2
        out["var_re_cross_ratio_mean"] = float(np.mean(vre / exp_vre))
        # same-point covariance <phi Pi>(x) = sum over k and -k = 2 sum_H Re(phi_k Pi_k^*)
        cpt = 2 * (ph * np.conj(pi)).real.sum(1)
        out["samepoint_cov_mean"] = float(cpt.mean())
        out["samepoint_cov_formula"] = float(2 * exp_re.sum())
        out["samepoint_cov_z"] = float((cpt.mean() - 2 * exp_re.sum()) / (cpt.std() / np.sqrt(S)))
        # box mean of Pi d_i phi = -2 sum_H k_i Im(phi_k Pi_k^*), i = x, y, z
        jb = -2 * (kH[None, :, :] * (ph * np.conj(pi)).imag[:, :, None]).sum(1)  # (S, 3)
        if name == "i_pair":
            e_j = -2 * (kH * upc.imag[:, None]).sum(0)
            v_j = 4 * (kH ** 2 * (upc.imag ** 2)[:, None]).sum(0)
        else:
            e_j = np.zeros(3)
            v_j = 2 * (kH ** 2 * (upc.imag ** 2)[:, None]).sum(0)
        out["box_PiDphi_mean"] = jb.mean(0).tolist()
        out["box_PiDphi_mean_formula"] = e_j.tolist()
        out["box_PiDphi_mean_z"] = ((jb.mean(0) - e_j) / np.sqrt(v_j / S)).tolist()
        out["box_PiDphi_var_ratio"] = (jb.var(0) / v_j).tolist()
        out["box_PiDphi_snr_one_realisation"] = (e_j / np.sqrt(v_j)).tolist() if name == "i_pair" else [0, 0, 0]
        res["ensembles"][name] = out
        # fraction of modes beyond 4 s.e. is expected small; take the bulk statistics as the test
        worst = max(worst, z_pw, abs(out["samepoint_cov_z"]), *[abs(z) for z in out["box_PiDphi_mean_z"]])
        out["_jb"] = jb
        out["_crim"] = cr.imag

    # direct real-space check of (5.1) with FFTs on one realisation of (i): 16^3 grid
    N = 16
    ph = np.zeros((N, N, N), complex)
    pi = np.zeros((N, N, N), complex)
    phk, pik = ens["i_pair"][0][0], ens["i_pair"][1][0]
    for m in range(M):
        i, j, k = nH[m].astype(int)
        ph[i % N, j % N, k % N] = phk[m]
        pi[i % N, j % N, k % N] = pik[m]
        ph[-i % N, -j % N, -k % N] = np.conj(phk[m])
        pi[-i % N, -j % N, -k % N] = np.conj(pik[m])
    fx = np.real(np.fft.ifftn(ph)) * N ** 3
    px = np.real(np.fft.ifftn(pi)) * N ** 3
    kk = 2 * np.pi * np.fft.fftfreq(N, 1.0 / N)
    dphx = np.real(np.fft.ifftn(1j * kk[:, None, None] * ph)) * N ** 3
    direct = float(np.mean(px * dphx))
    spectral = float(res["ensembles"]["i_pair"]["_jb"][0, 0])
    res["fft_check_box_PiDxphi"] = {"real_space": direct, "formula_5_1": spectral,
                                    "rel_diff": abs(direct - spectral) / abs(spectral)}
    # paired correlation of (i) and (7.2): E[phi^(i) phi^(ii)*] = u u_r
    pc = (ens["i_pair"][0] * np.conj(ens["ii_first_kept"][0])).mean(0)
    res["paired_corr_vs_u_ur_max_rel"] = float(np.max(np.abs(pc - u * u.real)) / np.mean(np.abs(u) ** 2))
    res["paired_corr_real_part_formula_mean_cos2"] = float(np.mean(u.real ** 2 / np.abs(u) ** 2))
    res["worst_bulk_z"] = float(worst)

    # figure
    figstyle.use_style()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(11, 3.4))
    cols = {"i_pair": "C0", "ii_operator": "C1", "ii_first_kept": "C2"}
    labs = {"i_pair": "(i) one draw per pair", "ii_operator": "(ii) operator form (2.2)",
            "ii_first_kept": "(ii) first draw kept (7.2)"}
    for name in ens:
        ax[0].plot(upc.imag, res["ensembles"][name]["_crim"], ".", ms=3, color=cols[name], label=labs[name])
    xx = np.linspace(upc.imag.min(), upc.imag.max(), 2)
    ax[0].plot(xx, xx, "k-", lw=0.8)
    ax[0].plot(xx, 0 * xx, "k--", lw=0.8)
    ax[0].set_xlabel(r"Im$(u_k p_k^*)$ per mode on $H$")
    ax[0].set_ylabel(r"MC $\langle$Im$\,\phi_k\Pi_k^*\rangle$")
    ax[0].legend(fontsize=7)
    for name in ens:
        jb = res["ensembles"][name]["_jb"][:, 0]
        ax[1].hist(jb, bins=60, histtype="step", color=cols[name], density=True)
        ax[1].axvline(res["ensembles"][name]["box_PiDphi_mean_formula"][0], color=cols[name], ls=":")
    ax[1].set_xlabel(r"box mean of $\Pi\,\partial_x\phi$ per realisation")
    ax[1].set_ylabel("density")
    for name in ens:
        o = res["ensembles"][name]
        ax[2].bar(list(ens).index(name), o["coherence_mean"], color=cols[name], width=0.6)
        ax[2].plot(list(ens).index(name), o["coherence_formula_mean"], "k_", ms=20)
    ax[2].set_xticks(range(3))
    ax[2].set_xticklabels(["(i)", "(ii) op.", "(ii) kept"])
    ax[2].set_ylabel("per-mode coherence (bar MC, line formula)")
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig", "fig_mc_derivation.png"), dpi=150)

    for name in ens:
        res["ensembles"][name].pop("_jb")
        res["ensembles"][name].pop("_crim")
    with open(os.path.join(a.out, "results", "mc_derivation.json"), "w") as f:
        json.dump(res, f, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
