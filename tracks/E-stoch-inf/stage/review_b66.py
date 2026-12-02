#!/usr/bin/env python3
"""Lead of E, batch 66: one number per reviewed package recomputed from its registered outputs with the lead's own lines
(stage/REVIEW-wave3.md part U). Writes OUT/review_b66.json and OUT/fig_review_b66.{png,pdf}.

    review_b66.py OUT

1. future/f7 R1 (run E-20261202-130356-ab71a7a): inverse-variance mean and chi^2 of one constant over the 129 per-
   configuration f_NL of zeta (claimed 0.011074, chi^2 120/128).
2. kick2/dn_pairs (run E-20261202-134629-b109c3c, results/dn_pairs.json): on minus off skewness of zeta at N_f from the
   eight per-seed values (claimed +3.442e-7 +- 0.061e-7, 1.28e-4 of itself).
3. tt2/check R5 (run E-20261202-144010-09dd8cd, sr32.npz): rho, ratio, d of the even TT part against the route's
   prediction on |n|^2 <= 16 at the last dump, integration from t = 0 (claimed 8.5e-4 in parentheses).
4. future/f1_kernel: the flat-spectrum constant Q(1) = Omega_GW/A^2 of the radiation-era kernel by the lead's own
   quadrature written from the standard Kohri-Terada form (claimed 0.8222435635; KT print 0.8222).
5. kick2/family_check (fig/members_summary.json): time minus k per seed and its mean, and the family span
   (pi minus flow) over a_zeta = 6.758e-3 (claimed 3.67e-4 and 2.86 per cent).
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, ".."))
SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
sys.path.insert(0, os.path.join(TRK, "future", "round2", "scripts"))
import figstyle  # noqa: E402


def kt_flat_Q(nt=4000, ns=400, tmax=2.0e4):
    """Omega_GW/A^2 for a scale-invariant P_zeta = A, late radiation era, Kohri-Terada (1804.08577) in the variables
    t = u + v - 1, s = u - v (u = (t + s + 1)/2, v = (t - s + 1)/2, du dv = dt ds/2):
      Omega = (1/6) int dv int du [ (4 v^2 - (1 + v^2 - u^2)^2)/(4 u v) ]^2 x^2 Ibar^2,
      x^2 Ibar^2 = (1/2) [3 (u^2+v^2-3)/(4 u^3 v^3)]^2 { [-4uv + (u^2+v^2-3) ln|(3-(u+v)^2)/(3-(u-v)^2)|]^2
                    + pi^2 (u^2+v^2-3)^2 Theta(u+v-sqrt3) }.
    Gauss-Legendre in s on [-1, 1]; in t on panels graded towards t = sqrt3 - 1 and logarithmic beyond."""
    xs, ws = np.polynomial.legendre.leggauss(ns)
    s = xs
    t0 = np.sqrt(3.0) - 1.0
    edges = np.concatenate([t0 - np.logspace(np.log10(t0), -9, 60), t0 + np.logspace(-9, np.log10(tmax - t0), 140)])
    edges = np.unique(np.clip(edges, 0.0, tmax))
    xg, wg = np.polynomial.legendre.leggauss(24)
    total = 0.0
    for a, b in zip(edges[:-1], edges[1:]):
        t = 0.5 * (b - a) * xg + 0.5 * (b + a)
        wt = 0.5 * (b - a) * wg
        T, S = np.meshgrid(t, s, indexing="ij")
        u = 0.5 * (T + S + 1.0)
        v = 0.5 * (T - S + 1.0)
        geo = ((4 * v * v - (1 + v * v - u * u) ** 2) / (4 * u * v)) ** 2
        w = u * u + v * v - 3.0
        L = np.log(np.abs((3.0 - (u + v) ** 2) / (3.0 - (u - v) ** 2)))
        I2 = 0.5 * (3.0 * w / (4.0 * u ** 3 * v ** 3)) ** 2 * ((-4 * u * v + w * L) ** 2
                                                             + np.pi ** 2 * w ** 2 * (u + v > np.sqrt(3.0)))
        f = geo * I2
        total += np.sum(f * wt[:, None] * ws[None, :]) * 0.5
    return total / 6.0


def main(out):
    os.makedirs(out, exist_ok=True)
    res = {}
    # 1 f7
    r = json.load(open(f"{SCR}/E-20261202-130356-ab71a7a/g3_bispec.json"))
    f = np.array(r["zeta"]["per_cfg_fnl"])
    se = np.array(r["zeta"]["per_cfg_se"])
    w = 1 / se ** 2
    m = float((f * w).sum() / w.sum())
    res["f7"] = dict(wmean=m, se_gauss=float(1 / np.sqrt(w.sum())), chi2=float(((f - m) ** 2 * w).sum()), dof=len(f) - 1,
                     claimed=0.011074, ratio_to_5over3_a=m / (5 / 3 * 0.006647))
    # 2 dn_pairs
    d = json.load(open(os.path.join(TRK, "kick2", "dn_pairs", "results", "dn_pairs.json")))["dumps"][-1]
    on, off = np.array(d["o_z_skew"]["values"]), np.array(d["f_z_skew"]["values"])
    diff = on - off
    res["dn_pairs"] = dict(t=d["t"], dskew=float(diff.mean()), se=float(diff.std(ddof=1) / np.sqrt(len(diff))),
                           rel=float(diff.mean() / off.mean()), claimed=3.442e-7)
    # 3 tt2/check
    z = np.load(f"{SCR}/E-20261202-144010-09dd8cd/sr32.npz")
    sel = z["nsq"] <= 16
    mm, pp = z["meas"][-1][..., sel], z["full"][-1][..., sel]
    res["tt2_check"] = dict(t=float(z["t"][-1]),
                            d=float(np.sqrt(np.sum(np.abs(mm - pp) ** 2) / np.sum(np.abs(pp) ** 2))),
                            rho=float(np.real(np.sum(np.conj(pp) * mm)) / np.sqrt(np.sum(abs(pp) ** 2) * np.sum(abs(mm) ** 2))),
                            ratio=float(np.sqrt(np.sum(abs(mm) ** 2) / np.sum(abs(pp) ** 2))), claimed_d_from_t0=8.5e-4)
    dts = []
    for i in range(len(z["t"])):
        a, b = z["meas"][i][..., sel], z["full"][i][..., sel]
        if np.sum(abs(b) ** 2) > 0:
            dts.append((float(z["t"][i]), float(np.sqrt(np.sum(np.abs(a - b) ** 2) / np.sum(np.abs(b) ** 2)))))
    res["tt2_check"]["d_by_time"] = dts
    # 4 f1_kernel
    q1 = kt_flat_Q()
    q2 = kt_flat_Q(nt=4000, ns=600, tmax=4.0e4)
    res["f1_kernel"] = dict(Q1=q1, Q1_finer=q2, claimed=0.8222435635, KT_printed=0.8222)
    # 5 family_check
    s = json.load(open(os.path.join(TRK, "kick2", "family_check", "fig", "members_summary.json")))["standard"]
    tk = [s["time"]["own"][k] - s["k"]["own"][k] for k in ("0", "1", "2")]
    a_z = 6.758e-3
    res["family_check"] = dict(time_minus_k=tk, mean_over_a=float(np.mean(tk) / a_z),
                               span_over_a=float((s["pi"]["mean"] - s["flow"]["mean"]) / a_z),
                               claimed_sep=3.67e-4, claimed_span=2.86e-2)
    json.dump(res, open(os.path.join(out, "review_b66.json"), "w"), indent=1)
    figstyle.use_style()
    import matplotlib.pyplot as plt
    P = figstyle.PAL
    fig, ax = plt.subplots(1, 2, figsize=(8.0, 3.0))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.17, top=0.92, wspace=0.3)
    ax[0].errorbar(np.arange(len(f)), f, yerr=se, fmt=".", ms=2, color=P["red"], alpha=0.5)
    ax[0].axhline(m, color="k", lw=1.0, label=f"inverse-variance mean {m:.6f}")
    ax[0].axhline(5 / 3 * 0.006647, color=P["blue"], ls="--", lw=1.0, label="(5/3) a_zeta of the gate")
    ax[0].set_ylim(-0.05, 0.08)
    ax[0].set_xlabel("configuration")
    ax[0].set_ylabel("f_NL of zeta (f7 R1)")
    ax[0].legend(frameon=False, fontsize=8)
    tt = np.array(dts)
    ax[1].semilogy(tt[:, 0], tt[:, 1], "o-", ms=3, color=P["red"], label="SR32, |n|^2 <= 16, from t = 0")
    ax[1].set_xlabel("t")
    ax[1].set_ylabel("d (even TT part vs route)")
    ax[1].legend(frameon=False, fontsize=8)
    figstyle.save(fig, os.path.join(out, "fig_review_b66"))
    print(json.dumps(res, indent=1, default=float)[:4000])


if __name__ == "__main__":
    main(sys.argv[1])
