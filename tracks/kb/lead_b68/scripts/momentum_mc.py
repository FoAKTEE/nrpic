#!/usr/bin/env python3
"""Mean momentum density of a classical realisation of vacuum noise under three draw readings.

kb lead batch 68, decision 0078 item 2. Own code, numpy only (no project module, no source
from the raw store). A massless field in de Sitter, H = 1, exact mode function
    u(k, tau) = H / sqrt(2 k^3) (1 + i k tau) exp(-i k tau),   a = -1/(H tau),
    udot = du/dt = (1/a) du/dtau = -(H^2 / sqrt(2 k^3)) k^2 tau^2 exp(-i k tau).
Lattice of N^3 cells, box 2 pi (k in units of k_min), wave vectors n in FFT order.
Hemisphere of core's mode set (scalar_field.mode_set): n_x > 0, or n_x = 0 and n_y > 0, or
n_x = n_y = 0 and n_z > 0.

Readings (field phi and momentum Pi = d phi/dt; Fourier convention phi(x) = sum_k phi_k e^{ikx}):
  R1 one complex draw a_k per pair, complex mode function:  phi_k = u a_k, Pi_k = udot a_k on the
     hemisphere, conjugates on the opposite one (paper B L121, L308; recipe L852-856).
  R2 two independent draws (operator form a -> alpha over all k, paper A L452):
     phi_k = (u a_k + u^* conj(a_{-k})) / sqrt 2, Pi_k likewise with udot.
  R3 one draw per pair with the moduli: phi_k = |u| a_k, Pi_k = s |udot| a_k, s = sign Re(u udot^*).
Statistic per realisation, in real space on the lattice (inverse FFT, spectral derivative):
  J_a = - < Pi d_a phi >_V   (momentum density of paper B L356, box mean),
  m_a = J_a / sqrt(<Pi^2>_V <|grad phi|^2>_V / 3), and mt_a = J_a / sqrt(E<Pi^2> E<|grad phi|^2>/3)
  (the second with the expected denominator: an unbiased linear statistic compared with the formula).
Formula for R1: E[J_a] = 2 sum_H k_a Im(u udot^*) (E|a|^2 = 1); zero for R2 and R3.
Cases: S  one shell |n| in [n0 - 1/2, n0 + 1/2), every mode at its own crossing k = sigma a H;
       C  all shells 0 < |n| <= nmax, each crossed at sigma, read when the last one crosses.
"""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle  # noqa: E402

import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

H = 1.0


def mode(k, tau):
    """u and du/dt of the massless de Sitter mode at conformal time tau (arrays)."""
    pref = H / np.sqrt(2.0 * k ** 3)
    ph = np.exp(-1j * k * tau)
    u = pref * (1.0 + 1j * k * tau) * ph
    udot = -H * pref * k ** 2 * tau ** 2 * ph
    return u, udot


def lattice(N):
    f = np.fft.fftfreq(N) * N
    nx, ny, nz = np.meshgrid(f, f, f, indexing="ij")
    nn = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    hemi = (nx > 0) | ((nx == 0) & (ny > 0)) | ((nx == 0) & (ny == 0) & (nz > 0))
    # opposite index of every cell
    idx = (-np.arange(N)) % N
    return nx, ny, nz, nn, hemi, idx


def mode_values(case, nn, sel, sigma, n0, nmax):
    """u, udot on the selected cells (zero elsewhere)."""
    k = np.where(sel, nn, 1.0)
    if case == "S":
        tau = -sigma / k                      # each mode at its own crossing
    else:
        tau = -sigma / float(nmax) * np.ones_like(k)  # all read when |n| = nmax crosses
    u, ud = mode(k, tau)
    u = np.where(sel, u, 0.0)
    ud = np.where(sel, ud, 0.0)
    return u, ud


def realise(reading, u, ud, hemi_sel, full_sel, idx, rng, B):
    """Fourier coefficients phi_k, Pi_k for B realisations, shape (B, N, N, N)."""
    N = u.shape[0]
    a = (rng.standard_normal((B, N, N, N)) + 1j * rng.standard_normal((B, N, N, N))) / np.sqrt(2.0)
    if reading == "R1" or reading == "R3":
        if reading == "R1":
            fu, fd = u, ud
        else:
            s = np.sign(np.real(u * np.conj(ud)))
            fu, fd = np.abs(u), s * np.abs(ud)
        ah = np.where(hemi_sel, a, 0.0)
        phi = fu * ah
        pi = fd * ah
        # opposite wave vectors: conjugates
        phi = phi + np.conj(phi[:, idx][:, :, idx][:, :, :, idx])
        pi = pi + np.conj(pi[:, idx][:, :, idx][:, :, :, idx])
    elif reading == "R2":
        am = a[:, idx][:, :, idx][:, :, :, idx]          # a_{-k}
        phi = np.where(full_sel, (u * a + np.conj(u) * np.conj(am)) / np.sqrt(2.0), 0.0)
        pi = np.where(full_sel, (ud * a + np.conj(ud) * np.conj(am)) / np.sqrt(2.0), 0.0)
    else:
        raise ValueError(reading)
    return phi, pi


def stats(phi_k, pi_k, nx, ny, nz):
    """Real-space box means on the lattice (inverse FFT with phi(x) = sum_k phi_k e^{ikx})."""
    N = phi_k.shape[1]
    scale = N ** 3
    ax = (1, 2, 3)
    phi = np.fft.ifftn(phi_k, axes=ax) * scale
    pi = np.fft.ifftn(pi_k, axes=ax) * scale
    imag = max(np.abs(phi.imag).max(), np.abs(pi.imag).max())
    phi, pi = phi.real, pi.real
    grads = [np.fft.ifftn(1j * kk * phi_k, axes=ax).real * scale for kk in (nx, ny, nz)]
    J = np.stack([-(pi * g).mean(axis=ax) for g in grads], axis=1)       # (B, 3)
    pi2 = (pi ** 2).mean(axis=ax)
    gr2 = sum((g ** 2).mean(axis=ax) for g in grads)
    phi2 = (phi ** 2).mean(axis=ax)
    phipi = (phi * pi).mean(axis=ax)
    # Parseval cross-check of J (exact identity): -sum_k conj(Pi_k) i k_a phi_k
    Jp = np.stack([-np.sum(np.conj(pi_k) * 1j * kk * phi_k, axis=ax).real
                   for kk in (nx, ny, nz)], axis=1)
    return dict(J=J, Jp=Jp, pi2=pi2, gr2=gr2, phi2=phi2, phipi=phipi, imag=imag)


def formula(u, ud, hemi_sel, nx, ny, nz):
    im = np.imag(u * np.conj(ud))
    EJ = np.array([2.0 * np.sum(np.where(hemi_sel, kk * im, 0.0)) for kk in (nx, ny, nz)])
    Epi2 = 2.0 * np.sum(np.where(hemi_sel, np.abs(ud) ** 2, 0.0))
    Egr2 = 2.0 * np.sum(np.where(hemi_sel, (nx ** 2 + ny ** 2 + nz ** 2) * np.abs(u) ** 2, 0.0))
    den = np.sqrt(Epi2 * Egr2 / 3.0)
    re = np.real(u * np.conj(ud))
    return dict(EJ=EJ, den=den, m=EJ / den, Epi2=Epi2, Egr2=Egr2,
                Ephipi_R12=2.0 * np.sum(np.where(hemi_sel, re, 0.0)),
                Ephipi_R3=2.0 * np.sum(np.where(hemi_sel, np.sign(re) * np.abs(u) * np.abs(ud), 0.0)),
                Ephi2=2.0 * np.sum(np.where(hemi_sel, np.abs(u) ** 2, 0.0)))


def run_case(case, sigma, n0, nmax, N, R, B, seed):
    nx, ny, nz, nn, hemi, idx = lattice(N)
    if case == "S":
        full = (nn >= n0 - 0.5) & (nn < n0 + 0.5)
    else:
        full = (nn > 0) & (nn <= nmax + 1e-12)
    hemi_sel = full & hemi
    u, ud = mode_values(case, nn, full, sigma, n0, nmax)
    F = formula(u, ud, hemi_sel, nx, ny, nz)
    out = dict(case=case, sigma=sigma, n_modes=int(full.sum()), n_hemi=int(hemi_sel.sum()),
               formula=dict(m_R1=F["m"].tolist(), EJ_R1=F["EJ"].tolist(), den=F["den"],
                            Ephipi_R12=F["Ephipi_R12"], Ephipi_R3=F["Ephipi_R3"],
                            Ephi2=F["Ephi2"], Epi2=F["Epi2"]),
               readings={})
    rng = np.random.default_rng(seed)
    samples = {}
    for reading in ("R1", "R2", "R3"):
        acc = {k: [] for k in ("J", "Jp", "pi2", "gr2", "phi2", "phipi")}
        imag = 0.0
        for _ in range(R // B):
            phi_k, pi_k = realise(reading, u, ud, hemi_sel, full, idx, rng, B)
            s = stats(phi_k, pi_k, nx, ny, nz)
            imag = max(imag, s["imag"])
            for k in acc:
                acc[k].append(s[k])
        A = {k: np.concatenate(v) for k, v in acc.items()}
        m = A["J"] / np.sqrt(A["pi2"] * A["gr2"] / 3.0)[:, None]
        mt = A["J"] / F["den"]
        n = len(mt)
        res = dict(
            mean_mt=mt.mean(axis=0).tolist(), se_mt=(mt.std(axis=0, ddof=1) / np.sqrt(n)).tolist(),
            mean_m=m.mean(axis=0).tolist(), sd_m=m.std(axis=0, ddof=1).tolist(),
            max_abs_m=float(np.abs(m).max()),
            parseval_maxdiff=float(np.abs(A["J"] - A["Jp"]).max() / max(np.abs(A["J"]).max(), 1e-300)),
            max_imag_part=float(imag),
            phi2=[float(A["phi2"].mean()), float(A["phi2"].std(ddof=1) / np.sqrt(n))],
            pi2=[float(A["pi2"].mean()), float(A["pi2"].std(ddof=1) / np.sqrt(n))],
            phipi=[float(A["phipi"].mean()), float(A["phipi"].std(ddof=1) / np.sqrt(n))],
            n_real=n)
        out["readings"][reading] = res
        samples[reading] = m
    return out, samples


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--N", type=int, default=16)
    p.add_argument("--n0", type=int, default=3)
    p.add_argument("--nmax", type=float, default=4.0)
    p.add_argument("--R", type=int, default=4000)
    p.add_argument("--B", type=int, default=200)
    p.add_argument("--seed", type=int, default=20261202)
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)

    results = {"N": a.N, "n0": a.n0, "nmax": a.nmax, "R": a.R, "seed": a.seed, "cases": []}
    sampS, sampC = None, None
    for case, sigma in (("S", 1.0), ("C", 1.0)):
        o, smp = run_case(case, sigma, a.n0, a.nmax, a.N, a.R, a.B, a.seed + (0 if case == "S" else 1))
        results["cases"].append(o)
        if case == "S":
            sampS = smp
        else:
            sampC = smp
    # sigma scan: formula curve (case S) and Monte Carlo points at four sigmas (R1, R2)
    scan_sig = np.geomspace(0.05, 20.0, 80)
    scan_m = []
    for sg in scan_sig:
        nx, ny, nz, nn, hemi, idx = lattice(a.N)
        full = (nn >= a.n0 - 0.5) & (nn < a.n0 + 0.5)
        u, ud = mode_values("S", nn, full, sg, a.n0, a.nmax)
        scan_m.append(formula(u, ud, full & hemi, nx, ny, nz)["m"])
    scan_m = np.array(scan_m)
    mc_pts = []
    for i, sg in enumerate((0.1, 1.0, 4.0, 2 * np.pi)):
        o, _ = run_case("S", sg, a.n0, a.nmax, a.N, 1000, a.B, a.seed + 10 + i)
        mc_pts.append(o)
    results["sigma_scan_mc"] = mc_pts
    results["sigma_scan_formula"] = {"sigma": scan_sig.tolist(), "m_R1": scan_m.tolist()}

    with open(os.path.join(a.out, "momentum_mc.json"), "w") as f:
        json.dump(results, f, indent=1)

    # figure
    figstyle.use_style()
    C = figstyle.PAL
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.0))
    ax = axs[0]
    ax.semilogx(scan_sig, scan_m[:, 0], color=C["blue"], lw=1.4, label=r"R1 formula, $x$")
    ax.semilogx(scan_sig, scan_m[:, 1], color=C["blue"], lw=1.0, ls="--", label=r"R1 formula, $y$")
    ax.semilogx(scan_sig, scan_m[:, 2], color=C["blue"], lw=1.0, ls=":", label=r"R1 formula, $z$")
    for o in mc_pts:
        r1, r2 = o["readings"]["R1"], o["readings"]["R2"]
        ax.errorbar(o["sigma"], r1["mean_mt"][0], yerr=3 * r1["se_mt"][0], fmt="o", ms=3.5,
                    color=C["red"], capsize=2)
        ax.errorbar(o["sigma"], r2["mean_mt"][0], yerr=3 * r2["se_mt"][0], fmt="s", ms=3.5,
                    color="0.35", capsize=2)
    ax.plot([], [], "o", color=C["red"], ms=3.5, label=r"R1 Monte Carlo, $x$")
    ax.plot([], [], "s", color="0.35", ms=3.5, label=r"R2 Monte Carlo, $x$")
    for sg, lab in ((1.0, "B"), (4.0, "recipe"), (2 * np.pi, "IE")):
        ax.axvline(sg, color="0.6", lw=0.6, ls=":")
        ax.text(sg * 1.06, 0.02, lab, fontsize=6.5, rotation=90, color="0.35")
    ax.axhline(0.0, color="0.3", lw=0.6)
    ax.set_xlabel(r"$\sigma = k/(aH)$ at crossing")
    ax.set_ylabel(r"$\langle J_a\rangle / [J]$")
    ax.set_title(fr"shell $|n|={a.n0}$, $N={a.N}^3$", fontsize=9)
    ax.legend(fontsize=6, loc="upper left", frameon=False)

    for ax, smp, title in ((axs[1], sampS, fr"case S: shell $|n|={a.n0}$, $\sigma=1$"),
                           (axs[2], sampC, fr"case C: $|n|\leq{a.nmax:g}$, $\sigma=1$")):
        bins = np.linspace(-1.0, 1.0, 81)
        ax.hist(smp["R1"][:, 0], bins=bins, color=C["red"], alpha=0.55, label="R1 one draw, complex $u$")
        ax.hist(smp["R2"][:, 0], bins=bins, color="0.45", alpha=0.55, label="R2 two draws")
        ax.hist(smp["R3"][:, 0], bins=bins, histtype="step", color=C["blue"], lw=1.2,
                label=r"R3 one draw, $|u|$")
        ax.axvline(0.0, color="0.3", lw=0.6)
        ax.set_xlabel(r"$m_x = J_x/\sqrt{\langle\Pi^2\rangle\langle|\nabla\phi|^2\rangle/3}$")
        ax.set_ylabel("realisations")
        ax.set_title(title, fontsize=9)
        ax.legend(fontsize=6, loc="upper left", frameon=False)
    fig.tight_layout()
    figstyle.save(fig, os.path.join(a.out, "fig_momentum"))

    # short printout
    for o in results["cases"]:
        print(o["case"], "sigma", o["sigma"], "modes", o["n_modes"], "formula m_R1", np.round(o["formula"]["m_R1"], 4))
        for r, v in o["readings"].items():
            print("  ", r, "mean mt", np.round(v["mean_mt"], 4), "se", np.round(v["se_mt"], 4),
                  "sd m", np.round(v["sd_m"], 3), "max|m|", f"{v['max_abs_m']:.3g}",
                  "parseval", f"{v['parseval_maxdiff']:.2g}", "imag", f"{v['max_imag_part']:.2g}",
                  "phipi", v["phipi"], "phi2", v["phi2"], "pi2", v["pi2"])
    for o in mc_pts:
        print("scan sigma", round(o["sigma"], 3), "formula x", round(o["formula"]["m_R1"][0], 4),
              "R1", round(o["readings"]["R1"]["mean_mt"][0], 4), "+-", round(o["readings"]["R1"]["se_mt"][0], 4),
              "R2", round(o["readings"]["R2"]["mean_mt"][0], 4), "+-", round(o["readings"]["R2"]["se_mt"][0], 4))


if __name__ == "__main__":
    main()
