#!/usr/bin/env python3
"""Reviewer's own calculations for future/PLAN.md (package future/plan_review, Track E).

Four parts, each a prediction of JOURNAL.md entry 1:
  A  symbol of the discrete trace-free Hessian of AthenaK's sixth-order stencils
     (athenak/src/utils/finite_diff.hpp, NGHOST = 4: Dx, Dxx, Dxy = Dx Dx) and its TT part with
     respect to the exact wave vector: direction classes and the mesh ratio of the leaked power;
  B  sampling floors of criteria of the plan and of SPEC_MULTIFIELD (per-shell power, box variance,
     M3 cross-correlation, M7 variance);
  C  linear sigma_zeta of Starobinsky's linear potential (2405.10692v2 draft_JCAP.tex L748-754)
     over the k range of the plan's F4.1 box, against STOLAS's 0.095 (L760);
  D  arithmetic of the F8 well (entry velocity), of F11's noise interval and of the plan's budget.

Usage: python3 review_calcs.py --out DIR   (writes review_calcs.json and fig_review.{pdf,png})
No input files: everything is computed from formulas stated here. Threads: numpy only, 1 core.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import figstyle  # noqa: E402

# --------------------------------------------------------------------------------------------
# A. Stencil symbols (h = 1; theta = k h)
# --------------------------------------------------------------------------------------------


def d1(t):
    """Symbol of the sixth-order first derivative: Dx e^{i k x} = i d1(kh)/h e^{i k x}."""
    return 2.0 * (0.75 * np.sin(t) - 0.15 * np.sin(2 * t) + np.sin(3 * t) / 60.0)


def d2(t):
    """Symbol of the sixth-order second derivative: Dxx e^{ikx} = -d2(kh)/h^2 e^{ikx}."""
    return 49.0 / 18.0 - 3.0 * np.cos(t) + 0.3 * np.cos(2 * t) - np.cos(3 * t) / 45.0


def lattice(nmax):
    r = np.arange(-nmax, nmax + 1)
    nx, ny, nz = np.meshgrid(r, r, r, indexing="ij")
    n = np.stack([nx.ravel(), ny.ravel(), nz.ravel()], axis=1)
    n2 = (n ** 2).sum(1)
    keep = (n2 >= 1) & (n2 <= nmax * nmax)
    return n[keep], n2[keep]


def direction_class(n):
    a = np.sort(np.abs(n), axis=1)  # a0 <= a1 <= a2
    cls = np.full(len(n), "generic", dtype=object)
    cls[(a[:, 0] == 0) & (a[:, 1] == 0)] = "axis"
    cls[(a[:, 0] == 0) & (a[:, 1] == a[:, 2]) & (a[:, 1] > 0)] = "face_diag"
    cls[(a[:, 0] == a[:, 1]) & (a[:, 1] == a[:, 2])] = "body_diag"
    return cls


def leak_fraction(n, N):
    """Per mode |TT(H_disc)|^2 / |TF(H_disc)|^2, TT with respect to the exact unit vector."""
    th = 2 * np.pi * n / N
    D1 = d1(th)
    H = D1[:, :, None] * D1[:, None, :]
    idx = np.arange(3)
    H[:, idx, idx] = d2(th)
    tr = np.trace(H, axis1=1, axis2=2)
    TF = H - tr[:, None, None] * np.eye(3)[None] / 3.0
    kh = n / np.linalg.norm(n, axis=1)[:, None]
    P = np.eye(3)[None] - kh[:, :, None] * kh[:, None, :]
    PHP = P @ H @ P
    trPH = np.trace(PHP, axis1=1, axis2=2)
    TT = PHP - 0.5 * P * trPH[:, None, None]
    num = (TT ** 2).sum((1, 2))
    den = (TF ** 2).sum((1, 2))
    return num, den


def part_a():
    res = {}
    for N in (32, 64, 128, 256):
        nmax = N // 4
        n, n2 = lattice(nmax)
        num, den = leak_fraction(n, N)
        cls = direction_class(n)
        nab = np.sqrt(n2)
        shells = np.rint(nab).astype(int)
        out = {"nmax": nmax, "shell": [], "kh": [], "frac_all": [], "frac_generic": [],
               "frac_face_diag": []}
        for s in range(1, nmax + 1):
            m = shells == s
            if not m.any():
                continue
            out["shell"].append(s)
            out["kh"].append(2 * np.pi * s / N)
            out["frac_all"].append(float(num[m].sum() / den[m].sum()))
            g = m & (cls == "generic")
            out["frac_generic"].append(float(num[g].sum() / den[g].sum()) if g.any() else None)
            f = m & (cls == "face_diag")
            out["frac_face_diag"].append(float(num[f].sum() / den[f].sum()) if f.any() else None)
        out["max_frac_axis"] = float((num / den)[cls == "axis"].max())
        out["max_frac_body_diag"] = float((num / den)[cls == "body_diag"].max())
        out["min_frac_face_diag"] = float((num / den)[cls == "face_diag"].min())
        res[N] = out
    # mesh ratio at fixed physical k (same shell index n, N -> 2N)
    ratios = {}
    for N in (32, 64, 128):
        a, b = res[N], res[2 * N]
        rr = []
        for s, f in zip(a["shell"], a["frac_all"]):
            j = b["shell"].index(s)
            rr.append([s, 2 * np.pi * s / N, f / b["frac_all"][j]])
        ratios[f"{N}->{2 * N}"] = rr
    # small-theta coefficient of the diagonal mismatch d2 - d1^2 ~ c theta^8
    t = np.array([0.05, 0.1])
    c = (d2(t) - d1(t) ** 2) / t ** 8
    return res, ratios, c.tolist()


# --------------------------------------------------------------------------------------------
# B. Sampling floors
# --------------------------------------------------------------------------------------------


def shell_counts(nmax):
    n, n2 = lattice(nmax)
    s = np.rint(np.sqrt(n2)).astype(int)
    return np.array([np.sum(s == k) for k in range(1, nmax + 1)])


def box_variance_rel_sd(nmax, weight):
    """rel. sd of the box variance of a Gaussian field: sqrt(sum_half P^2)/sum_half P."""
    n, n2 = lattice(nmax)
    P = weight(np.sqrt(n2))
    return float(np.sqrt((P ** 2).sum() / 2.0) / (P.sum() / 2.0))


def m3_false_failure(nmax, rng, trials=4000):
    """SPEC_MULTIFIELD M3: per |n|^2 shell, |r| < 3/sqrt(count) must hold at 99 % of shells.
    Monte Carlo of independent Gaussian fields: probability that the rule fails by chance."""
    n, n2 = lattice(nmax)
    vals, counts = np.unique(n2, return_counts=True)
    pex = []
    for c in counts:
        m = max(c // 2, 1)  # independent complex modes
        a = rng.standard_normal((trials, m)) + 1j * rng.standard_normal((trials, m))
        b = rng.standard_normal((trials, m)) + 1j * rng.standard_normal((trials, m))
        r = np.real((a * np.conj(b)).sum(1)) / np.sqrt((abs(a) ** 2).sum(1) * (abs(b) ** 2).sum(1))
        pex.append(float(np.mean(np.abs(r) > 3.0 / np.sqrt(c))))
    pex = np.array(pex)
    S = len(pex)
    allowed = int(math.floor(0.01 * S))
    # Poisson-binomial tail by Monte Carlo
    draws = rng.random((20000, S)) < pex[None, :]
    pfail = float(np.mean(draws.sum(1) > allowed))
    return {"shells": S, "allowed_exceedances": allowed, "mean_p_exceed": float(pex.mean()),
            "max_p_exceed": float(pex.max()), "p_rule_fails_by_chance": pfail}


def part_b(rng):
    out = {}
    for N, seeds in ((128, (1, 4, 32)), (256, (1, 4))):
        nmax = N // 4
        cnt = shell_counts(nmax)
        M = cnt / 2.0
        sd1 = 1.0 / np.sqrt(M)
        row = {"nmax": nmax, "count": cnt.tolist(), "sd_1seed": sd1.tolist()}
        for S in seeds:
            row[f"sd_{S}seeds"] = (sd1 / np.sqrt(S)).tolist()
        out[N] = row
    # F4-a leg (exact formula, 1 %, n <= nmax/2) at 256^3 with 4 seeds, if NR == exact in expectation
    sd4 = np.array(out[256]["sd_4seeds"][:32])
    p_shell_pass = np.array([math.erf(0.01 / (s * math.sqrt(2))) for s in sd4])
    out["F4a"] = {"shells_tested": 32, "shells_sd_above_1pc": int(np.sum(sd4 > 0.01)),
                  "p_all_pass_if_exact": float(np.prod(p_shell_pass)),
                  "sd4_at_n8": float(sd4[7]), "sd4_at_n32": float(sd4[31])}
    # box variance: flat Delta^2 (P ~ n^-3) and a k^4 rise to a peak at n_p then flat
    flat = lambda x: x ** -3.0
    def peaked(npk):
        return lambda x: np.where(x < npk, (x / npk) ** 4, 1.0) * x ** -3.0
    bv = {}
    for N in (32, 64, 128, 256):
        nmax = N // 4
        bv[N] = {"flat": box_variance_rel_sd(nmax, flat),
                 "k4_peak_at_nmax/4": box_variance_rel_sd(nmax, peaked(nmax / 4))}
    out["box_variance_rel_sd"] = bv
    out["F11a_16seeds_flat_128"] = bv[128]["flat"] / 4.0
    out["F11a_16seeds_peak_128"] = bv[128]["k4_peak_at_nmax/4"] / 4.0
    # M7: claimed tolerance 3/sqrt(independent modes) vs the true sd (flat spectator)
    m7 = {}
    for N in (32, 64):
        nmax = N // 4
        nind = len(lattice(nmax)[0]) / 2.0
        tol = 3.0 / math.sqrt(nind)
        sd = bv[N]["flat"]
        m7[N] = {"independent_modes": nind, "tolerance": tol, "true_rel_sd": sd,
                 "tolerance_in_sd": tol / sd,
                 "p_fail_by_chance": float(math.erfc(tol / sd / math.sqrt(2)))}
    out["M7"] = m7
    out["M3"] = {N: m3_false_failure(N // 4, rng) for N in (32, 64)}
    return out


# --------------------------------------------------------------------------------------------
# C. Starobinsky linear potential, sigma_zeta over the box
# --------------------------------------------------------------------------------------------

LAM, PIR = 1700.0, 8.5e-10  # 2405.10692v2 draft_JCAP.tex L754 (Lambda, P_IR)


def p_staro(k):
    k = np.asarray(k, dtype=float)
    a = 9 * (LAM - 1) ** 2 / k ** 6 * (np.sin(k) - k * np.cos(k)) ** 4
    b = (3 * (LAM - 1) / (2 * k ** 3) * ((k ** 2 - 1) * np.sin(2 * k) + 2 * k * np.cos(2 * k)) + LAM) ** 2
    return PIR * (a + b)


def sigma_cont(k1, k2, n=200000):
    lk = np.linspace(math.log(k1), math.log(k2), n)
    return float(math.sqrt(np.trapezoid(p_staro(np.exp(lk)), lk)))


def part_c():
    kmin = 0.0625  # plan F4.1: 256^3 window covers 0.06 k0 to 4 k0 -> k_min = 4/64 k0
    n, n2 = lattice(64)
    nab = np.sqrt(n2)
    s2 = float(np.sum(p_staro(kmin * nab) / (4 * np.pi * nab ** 3)))
    out = {"lattice_256_box_0.0625_to_4": math.sqrt(s2)}
    for (a, b) in ((0.0625, 4.0), (0.0625, 2.0), (0.0625, 8.0), (0.03125, 4.0), (0.0625, 16.0),
                   (0.0625, 32.0)):
        out[f"cont_{a}_to_{b}"] = sigma_cont(a, b)
    kk = np.exp(np.linspace(math.log(0.0625), math.log(64.0), 400))
    cum = [sigma_cont(0.0625, x, 4000) for x in kk[1:]]
    out["kmax_for_0.095"] = float(kk[1:][np.argmin(np.abs(np.array(cum) - 0.095))])
    out["peak_P"] = float(p_staro(np.linspace(0.5, 6, 20000)).max())
    return out, kk, cum


# --------------------------------------------------------------------------------------------
# D. F8 well, F11 interval, budget
# --------------------------------------------------------------------------------------------


def part_d():
    H = 1e-5  # Mpl = 1 (reduced), as the plan's F8 ("H = 1e-5 Mpl")
    dphi = H / (2 * math.sqrt(2) * math.pi)  # mu = 1, mu = 2 sqrt2 pi dphi / H (2101.05741 L234 per kb)
    rows = []
    for eps in (1e-2, 1e-4, 1e-6, 1e-9, 1e-12):
        pin = math.sqrt(2 * eps)
        rows.append({"eps_in": eps, "coast_over_well": (pin / 3) / dphi,
                     "dN_to_cross_if_no_friction": dphi / pin})
    eps_crit = (3 * dphi) ** 2 / 2
    pz = H ** 2 / (8 * math.pi ** 2 * eps_crit)
    f8 = {"dphi_mu1": dphi, "rows": rows, "eps_crit": eps_crit, "P_zeta_at_eps_crit": pz}
    f11 = {"efolds_box_128": math.log(128 / 4), "efolds_box_256": math.log(256 / 4),
           "paperA_noise_interval": 4.0}
    # budget as printed in PLAN.md section 0 and the items' run lists
    items = {"F1": 2.8 + 0.16 + 1.4, "F2": 0.9, "F3": 0.16, "F4": 2.8 + 0.16,
             "F5": 96 * 0.04 + 2.8 + 1.2, "F6": 5 * 8 * 0.084 + 0.01 + 1.3 + 6 * 0.7 + 6 * 0.04 + 1.2,
             "F8": 64 * 0.04 + 2.8, "F11": 16 * 0.04 + 2 * 0.7, "F12": 0.1 + 2.8}
    tot = sum(items.values())
    disk_gb = {"F1": 4 * 8 * 3.6 + 4 * 8 * 0.45, "F3": 4 * 8 * 0.45, "F4": 4 * 8 * 3.6 + 4 * 8 * 0.45,
               "F5": 96 * 2 * 0.45 + 4 * 8 * 3.6 + 8 * 3.6,
               "F6": 200.0, "F8": 64 * 0.45 + 4 * 8 * 3.6, "F11": 16 * 8 * 0.45 + 2 * 8 * 3.6,
               "F12": 4 * 8 * 3.6 * 1.3}
    budget = {"items": items, "sum": tot, "plan_sum": 37.2, "reserve": 15, "with_reserve": tot + 15,
              "disk_gb_upper": disk_gb, "disk_tb_total_upper": sum(disk_gb.values()) / 1000.0,
              "fs_steps": 7 / (8.1934e-4 * 0.25 * 3000 / 128), "fs_card_h_128": 0.04 * 1460 / 692,
              "sigw_order": (H / (2 * math.pi)) ** 4}
    return f8, f11, budget


# --------------------------------------------------------------------------------------------


def figure(A, ratios, B, Ckk, Ccum, path):
    import matplotlib.pyplot as plt
    figstyle.use_style()
    pal = figstyle.PAL
    fig, axs = plt.subplots(2, 2, figsize=(figstyle.FULL_WIDTH, 6.0))
    fig.subplots_adjust(left=0.09, right=0.92, bottom=0.08, top=0.97, wspace=0.30, hspace=0.30)
    cols = figstyle.series_colors(4)
    ax = axs[0, 0]
    for c, N in zip(cols, (32, 64, 128, 256)):
        a = A[N]
        ax.loglog(a["kh"], a["frac_all"], "-", color=c, label=f"$N={N}$")
        fd = [(k, f) for k, f in zip(a["kh"], a["frac_face_diag"]) if f]
        if fd:
            ax.loglog(*zip(*fd), ":", color=c)
    x = np.array([0.03, 1.6])
    ax.loglog(x, 2e-4 * x ** 12, "--", color="k", lw=0.8, label=r"$\propto (kh)^{12}$")
    ax.set_xlabel(r"$kh$")
    ax.set_ylabel(r"TT power / TF power (shell)")
    ax.legend(frameon=False, fontsize=7, loc="lower right")
    ax.text(0.04, 0.92, "(a) leaked fraction; dotted: (n,n,0)", transform=ax.transAxes, fontsize=8)
    ax = axs[0, 1]
    for c, key in zip(cols, ratios):
        rr = np.array(ratios[key])
        ax.loglog(rr[:, 1], rr[:, 2], "o-", ms=2, color=c, label=key)
    ax.axhline(4096, color=pal["blue"], lw=0.8, ls="--")
    ax.axhline(64, color=pal["red"], lw=0.8, ls="--")
    ax.text(0.3, 4096 * 0.75, r"$2^{12}$", color=pal["blue"], fontsize=8)
    ax.text(0.3, 64 * 1.2, r"$2^{6}$ (plan F1-a)", color=pal["red"], fontsize=8)
    ax.set_ylim(40, 8000)
    ax.set_xlabel(r"$kh$ on the coarser mesh")
    ax.set_ylabel("leaked power, coarse / fine")
    ax.legend(frameon=False, fontsize=7, loc="center left")
    ax.text(0.04, 0.06, "(b) mesh ratio at fixed $k$", transform=ax.transAxes, fontsize=8)
    ax = axs[1, 0]
    b = B[256]
    nn = np.arange(1, b["nmax"] + 1)
    ax.loglog(nn, b["sd_1seed"], "-", color=pal["red"], label="256$^3$, 1 seed")
    ax.loglog(nn, b["sd_4seeds"], "--", color=pal["red"], label="256$^3$, 4 seeds")
    b2 = B[128]
    ax.loglog(np.arange(1, b2["nmax"] + 1), b2["sd_32seeds"], ":", color=pal["yellow"],
              label="128$^3$, 32 seeds")
    ax.axhline(0.01, color=pal["blue"], lw=0.8, ls="--")
    ax.axvline(32, color="0.5", lw=0.6)
    ax.text(1.1, 0.0115, "1 % (F4-a)", color=pal["blue"], fontsize=8)
    ax.set_xlabel(r"shell $|n|$")
    ax.set_ylabel("rel. s.d. of shell power")
    ax.legend(frameon=False, fontsize=7, loc="upper right")
    ax.text(0.04, 0.06, "(c) sampling floor", transform=ax.transAxes, fontsize=8)
    ax = axs[1, 1]
    kk = np.exp(np.linspace(math.log(0.01), math.log(64), 2000))
    ax.loglog(kk, p_staro(kk), "-", color=pal["blue"], label=r"$\mathcal{P}_\zeta$ exact (linear)")
    ax.axvspan(0.0625, 4.0, color="0.85", lw=0)
    ax2 = ax.twinx()
    ax2.semilogx(Ckk[1:], Ccum, "-", color=pal["red"], label=r"$\sigma_\zeta(<k)$ from $0.0625k_0$")
    ax2.axhline(0.095, color=pal["red"], lw=0.8, ls="--")
    ax2.set_ylabel(r"$\sigma_\zeta$", color=pal["red"])
    ax.set_xlabel(r"$k/k_0$")
    ax.set_ylabel(r"$\mathcal{P}_\zeta$")
    ax.text(0.04, 0.92, "(d) F4.1: grey = plan's 256$^3$ box", transform=ax.transAxes, fontsize=8)
    ax.legend(frameon=False, fontsize=7, loc="lower right")
    ax2.legend(frameon=False, fontsize=7, loc="center right")
    return figstyle.save(fig, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    rng = np.random.default_rng(20261201)
    A, ratios, coef = part_a()
    B = part_b(rng)
    C, Ckk, Ccum = part_c()
    D8, D11, budget = part_d()
    res = {"A_leak": {str(k): v for k, v in A.items()}, "A_mesh_ratio": ratios,
           "A_diag_mismatch_coef_theta8": coef,
           "B_sampling": {str(k): v for k, v in B.items()}, "C_starobinsky": C,
           "D_F8": D8, "D_F11": D11, "D_budget": budget}
    with open(os.path.join(args.out, "review_calcs.json"), "w") as f:
        json.dump(res, f, indent=1, default=float)
    files = figure(A, ratios, B, Ckk, Ccum, os.path.join(args.out, "fig_review"))
    # one-screen summary
    print("A: max TT frac axis", {N: A[N]["max_frac_axis"] for N in A},
          "body", {N: A[N]["max_frac_body_diag"] for N in A},
          "min face", {N: A[N]["min_frac_face_diag"] for N in A})
    print("A: diag mismatch coef", coef)
    for key, rr in ratios.items():
        print("A ratio", key, [(r[0], round(r[1], 3), round(r[2], 1)) for r in rr[:: max(1, len(rr) // 6)]])
    print("B F4a", B["F4a"])
    print("B boxvar", B["box_variance_rel_sd"], "F11a16", B["F11a_16seeds_flat_128"],
          B["F11a_16seeds_peak_128"])
    print("B M7", B["M7"])
    print("B M3", B["M3"])
    print("C", C)
    print("D F8", D8)
    print("D F11", D11)
    print("D budget", budget)
    print("files", files)


if __name__ == "__main__":
    main()
