#!/usr/bin/env python3
"""kick2/family_check: sizes of the terms of the selection argument on the dumps of a mirrored pair (journal entry 2,
predictions P3a-P3d; task item 3).

    fc_terms.py OUT --plus <dir> --minus <dir>

First-order fields are the odd parts (X+ - X-)/2 of the pair (option absent, standard slice, 21 dumps to t = 5.22);
background values are the box means of the even part. Per dump:
  gradient terms that the long-wavelength system drops (assumption D6 of DERIVATION.md, core's A1):
    rG = rms(chi_b lap dphi) / rms(K_b dPi)          Laplacian against the friction term of the field equation
    rH = rms(dR) / rms(16 pi Pi_b dPi)               3-curvature against the matter term of the Hamiltonian constraint
    rHK = rms(dR) / rms((4/3) K_b dK)                3-curvature against the expansion term
  multipliers of sPi in the second-order kick (DERIVATION.md section 3):
    m_pi   = dH/H - dPi/Pi                           member pi, carrier K, eq. (3.4)
    m_N    = dH/H + eps1 dN                          the state part of the equal-e-fold kick (3.3)
    dN     = -(1/2) dchi/chi_b                       its time shift (times d_t sPi / H in (3.3))
    m_P1   = d_N H/H + d_N eps1/(3 - eps1)           extra term of the carrier pi = dphi/dN, eq. (3.5)
    shear  = eps1 H rms(dAt)/(8 pi Pi_b rms(dPi))    estimate of the shear share of member pi's f
  P3c: rms(dK/K_b)/rms(dPi/Pi_b) against eps1/3.
dR from the code's Ricci scalar operator (Track E's k2lib, sixth-order stencils) on the physical metric gt/chi.
Background derivative d_t Pi_b from the dumps' box means (centred differences; one-sided at the ends).
Writes OUT/fc_terms.json and OUT/fig_terms.{png,pdf}.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(TRK, "kick2", "check", "scripts"))
sys.path.insert(0, os.path.abspath(os.path.join(TRK, "..", "..", "python")))
import k2lib as L  # noqa: E402
from nrpic import figstyle as fs  # noqa: E402

PI = np.pi
NAMES = ["phi", "Pi", "chi", "K", "gxx", "gxy", "gxz", "gyy", "gyz", "gzz", "Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz"]


def metric(f, pre):
    g = np.empty((3, 3) + f[pre + "xx"].shape)
    for (a, b), c in zip(L.COMP, ["xx", "xy", "xz", "yy", "yz", "zz"]):
        g[a, b] = g[b, a] = f[pre + c]
    return g


def ricci(f, dx):
    return L.ricci_scalar(metric(f, "g") / f["chi"], dx)


def lap(u, dx):
    return sum(L.D2(u, ax, dx) for ax in range(3))


def rms(x):
    return float(np.sqrt(np.mean(np.asarray(x) ** 2)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--plus", required=True)
    ap.add_argument("--minus", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    files = sorted(glob.glob(os.path.join(a.plus, "usr.sf.*.dump")))
    recs = []
    for fp in files:
        fm = os.path.join(a.minus, os.path.basename(fp))
        tp, _, P = L.read_dump(fp, NAMES)
        tm, _, M = L.read_dump(fm, NAMES)
        assert abs(tp - tm) < 1e-12
        n = P["phi"].shape[0]
        dx = 2.0 * PI / n
        O = {k: 0.5 * (P[k] - M[k]) for k in NAMES}
        B = {k: float(np.mean(0.5 * (P[k] + M[k]))) for k in ("phi", "Pi", "chi", "K")}
        Rp, Rm = ricci(P, dx), ricci(M, dx)
        dR = 0.5 * (Rp - Rm)
        H = -B["K"] / 3.0
        eps1 = 4.0 * PI * B["Pi"] ** 2 / H ** 2
        dPi, dK, dchi, dphi = O["Pi"], O["K"], O["chi"], O["phi"]
        dAt = np.sqrt(sum(O[c] ** 2 * (1 if c in ("Axx", "Ayy", "Azz") else 2) for c in NAMES[10:]))
        rec = dict(t=tp, phi_b=B["phi"], Pi_b=B["Pi"], K_b=B["K"], chi_b=B["chi"], H=H, eps1=eps1,
                   rms_dPi_rel=rms(dPi / B["Pi"]), rms_dK_rel=rms(dK / B["K"]), rms_dN=rms(-0.5 * dchi / B["chi"]),
                   rms_dphi=rms(dphi), rms_dR=rms(dR), rms_lap=rms(B["chi"] * lap(dphi, dx)),
                   rms_fric=rms(B["K"] * dPi), rms_matter=rms(16 * PI * B["Pi"] * dPi),
                   rms_expK=rms((4.0 / 3.0) * B["K"] * dK), rms_dAt=float(np.sqrt(np.mean(dAt ** 2))))
        rec["_fields"] = dict(dPi=dPi / B["Pi"], dH=dK / B["K"], dN=-0.5 * dchi / B["chi"])
        recs.append(rec)
        print(f"t={tp:.3f} eps1={eps1:.3e} rG={rec['rms_lap']/rec['rms_fric']:.3e} "
              f"rH={rec['rms_dR']/rec['rms_matter']:.3e}", flush=True)
    t = np.array([r["t"] for r in recs])
    Pib = np.array([r["Pi_b"] for r in recs])
    Hb = np.array([r["H"] for r in recs])
    e1 = np.array([r["eps1"] for r in recs])
    dPib = np.gradient(Pib, t)
    d = dPib / (Hb * Pib)
    eps2 = 2.0 * (d + e1)
    for i, r in enumerate(recs):
        F = r.pop("_fields")
        dH, dPi, dN = F["dH"], F["dPi"], F["dN"]
        de1 = e1[i] * (2 * dPi - 2 * dH)
        dNH = dH + e1[i] * dN                         # d_N H/H = dH/H - (dN/H) dH/dt / H = dH/H + eps1 dN
        dNe1 = de1 - dN * e1[i] * eps2[i]             # d_N eps1 = d eps1 - (dN/H) d eps1/dt, d eps1/dt = eps1 eps2 H
        m_pi = dH - dPi
        m_N = dH + e1[i] * dN
        m_P1 = dNH + dNe1 / (3.0 - e1[i])
        r.update(eps2=float(eps2[i]), d=float(d[i]), rG=r["rms_lap"] / r["rms_fric"], rH=r["rms_dR"] / r["rms_matter"],
                 rHK=r["rms_dR"] / r["rms_expK"], rms_m_pi=rms(m_pi), rms_m_N=rms(m_N), rms_m_P1=rms(m_P1),
                 ratio_P1_pi=rms(m_P1) / rms(m_pi), corr_P1_pi=float(np.corrcoef(m_P1.ravel(), m_pi.ravel())[0, 1]),
                 P3c=(r["rms_dK_rel"] / r["rms_dPi_rel"]) / (e1[i] / 3.0),
                 P3d=(rms(m_P1) / r["rms_dPi_rel"]) / e1[i],
                 shear=e1[i] * Hb[i] * r["rms_dAt"] / (8 * PI * abs(Pib[i]) * rms(dPi * Pib[i])))
    with open(os.path.join(a.out, "fc_terms.json"), "w") as fp:
        json.dump(dict(plus=a.plus, minus=a.minus, dumps=recs), fp, indent=1)
    for r in recs:
        print(f"t={r['t']:.3f} eps1={r['eps1']:.3e} eps2={r['eps2']:+.3f} rG={r['rG']:.3e} rH={r['rH']:.3e} "
              f"rHK={r['rHK']:.3e} P3c={r['P3c']:.3f} m_pi={r['rms_m_pi']:.3e} m_N={r['rms_m_N']:.3e} "
              f"dN={r['rms_dN']:.3e} m_P1={r['rms_m_P1']:.3e} P1/pi={r['ratio_P1_pi']:.3e} "
              f"corr={r['corr_P1_pi']:+.3f} P3d={r['P3d']:.3f} shear={r['shear']:.3e}")
    figure(recs, a.out)


def figure(recs, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    t = np.array([r["t"] for r in recs])
    fig, ax = plt.subplots(1, 3, figsize=(fs.FULL_WIDTH * 1.25, 3.1))
    ax[0].semilogy(t, [r["rG"] for r in recs], "o-", color=fs.SERIES[0], ms=3,
                   label=r"$\chi\nabla^2\delta\phi\,/\,K\delta\Pi$")
    ax[0].semilogy(t, [r["rH"] for r in recs], "s-", color=fs.SERIES[1], ms=3,
                   label=r"$\delta R\,/\,16\pi\Pi\delta\Pi$")
    ax[0].semilogy(t, [r["rHK"] for r in recs], "^-", color=fs.SERIES[3], ms=3,
                   label=r"$\delta R\,/\,\frac{4}{3}K\delta K$")
    ax[0].axhline(0.1, **fs.GUIDE)
    ax[0].set_xlabel(r"$t$ (code)")
    ax[0].set_ylabel("rms ratio (first order)")
    ax[0].set_title("(a) gradient terms the separate universe drops", fontsize=9)
    ax[0].legend(fontsize=7)
    ax[1].semilogy(t, [r["rms_m_pi"] for r in recs], "o-", color=fs.SERIES[0], ms=3,
                   label=r"$m_\pi=\delta H/H-\delta\Pi/\Pi$ (member pi)")
    ax[1].semilogy(t, [r["rms_m_N"] for r in recs], "s-", color=fs.SERIES[1], ms=3,
                   label=r"$\delta H/H+\epsilon_1\delta N$ (time, state part)")
    ax[1].semilogy(t, [r["rms_dN"] for r in recs], "v-", color=fs.SERIES[2], ms=3, label=r"$\delta N$ (time shift)")
    ax[1].semilogy(t, [r["rms_m_P1"] for r in recs], "^-", color=fs.SERIES[3], ms=3,
                   label=r"$m_{P1}$ (carrier $d\phi/dN$, extra)")
    ax[1].set_xlabel(r"$t$ (code)")
    ax[1].set_ylabel("rms multiplier of $s_\\Pi$")
    ax[1].set_title("(b) second-order kick: multipliers", fontsize=9)
    ax[1].legend(fontsize=6.5)
    ax[2].semilogy(t, [r["ratio_P1_pi"] for r in recs], "o-", color=fs.SERIES[0], ms=3,
                   label=r"rms $m_{P1}$ / rms $m_\pi$")
    ax[2].semilogy(t, [r["eps1"] for r in recs], **fs.GUIDE, label=r"$\epsilon_1$")
    sh = np.array([r["shear"] for r in recs])
    ok = sh > 0                                    # zero at t = 0: the initial slice has At_ij = 0
    ax[2].semilogy(t[ok], sh[ok], "s-", color=fs.SERIES[1], ms=3, label="shear share of pi's $f$ (estimate)")
    ax[2].set_xlabel(r"$t$ (code)")
    ax[2].set_title("(c) carrier and shear against member pi", fontsize=9)
    ax[2].legend(fontsize=7)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_terms"))


if __name__ == "__main__":
    main()
