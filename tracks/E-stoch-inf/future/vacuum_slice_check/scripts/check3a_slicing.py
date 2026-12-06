#!/usr/bin/env python3
"""Check 3a of future/vacuum_slice_check (JOURNAL entry 1, derivation D2, C3a): which sign of the
k^2 term in the displacement rule of delta K keeps the linear constraints, tested with my own
evaluator (adm_eval.py) on a linear slice of the F6 background (table potential of the deck).

Slice: zero shear (gt = delta, At = 0), Psi = eps cos(k.x), delta phi = d cos(k.x + 0.3),
delta K = 12 pi Pi_b delta phi, delta Pi from the discrete linear Hamiltonian constraint
(4 Lap2 Psi + (4/3) K_0 delta K - 16 pi (Pi_b delta Pi + V' delta phi) = 0). Displacement of
the slice by T(x) = tau cos(k.x + 1.1) (my convention: T > 0 is later):
    delta phi += Pi_b T, delta Pi += dPi_b/dt T, Psi -= H T,
    delta K += 3 eps1 H^2 T - s nabla^2 T,  At_ij += -s (d_i d_j - delta_ij nabla^2/3) T,
with s = +1 (D2, mine) or s = -1 (the sign printed in core's section 3, delta K -> delta K -
(3 eps1 H^2 - k^2/a^2) T in its T = -T_m, with the shear sign that keeps M). Both keep the linear
M; only the right one keeps H. Also: R_c = Psi + H delta phi/Pi_b before and after (invariant),
and per shell of the F6 mode file the size |Psi|/|A - Psi| of the difference between the
zero-shear and the flat-slicing field (core's estimate eps1 a H/k)."""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adm_eval as A  # noqa: E402
import figstyle  # noqa: E402
import predict_k0 as P  # noqa: E402

EX = "/data/haiyangw/nrpic/scratch/core/exe/core_vacuum-slice/examples"


def build(N, nvec, s, eps=1e-7, d=1e-6, tau=None):
    deck = A.deck_params(os.path.join(EX, "f6_largeNG_n32.athinput"))
    L = float(deck["mesh/x1max"])
    phi0, pi0 = float(deck["problem/phi0"]), float(deck["problem/pi0"])
    voff = float(deck["scalar_field/v_offset"])
    tab = A.read_table(os.path.join(EX, "table_largeNG_h.txt"))
    V = float(A.table_V(phi0, tab, voff))
    V1 = float(A.table_V(phi0, tab, 0.0, deriv=1))
    Hb = np.sqrt(8*np.pi/3*(0.5*pi0**2 + V))
    K0 = -3*Hb
    eps1 = 4*np.pi*pi0**2/Hb**2
    Pidot = -3*Hb*pi0 - V1
    h = L/N
    x = (np.arange(N) + 0.5)*h
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    k = 2*np.pi*np.array(nvec, float)/L
    ph = k[0]*X + k[1]*Y + k[2]*Z
    kap2, q2 = P.symbols(np.array([nvec]), N, L)
    q2 = float(q2[0])
    k2 = float(k @ k)
    Psi = eps*np.cos(ph)
    dphi = d*np.cos(ph + 0.3)
    dK = 12*np.pi*pi0*dphi
    lap2Psi = -q2*Psi
    dPi = (4*lap2Psi + (4/3)*K0*dK - 16*np.pi*V1*dphi)/(16*np.pi*pi0)
    if tau is None:
        tau = eps/Hb
    T = tau*np.cos(ph + 1.1)
    lapT = -k2*T
    ddT = [[-k[i]*k[j]*T for j in range(3)] for i in range(3)]
    if s != 0:
        dphi = dphi + pi0*T
        dPi = dPi + Pidot*T
        Psi = Psi - Hb*T
        dK = dK + 3*eps1*Hb**2*T - s*lapT
        At = [-s*(ddT[i][j] - (lapT/3.0 if i == j else 0.0)) for (i, j) in A.PAIRS]
    else:
        At = [0.0*X for _ in range(6)]
    one, zero = np.ones_like(X), np.zeros_like(X)
    gt = [one, zero, zero, one, zero, one]
    chi = 1 + 2*Psi
    phi = phi0 + dphi
    Pi = pi0 + dPi
    K = K0 + dK
    H, M = A.constraints(chi, gt, K, At, phi, Pi, A.table_V(phi, tab, voff), h)
    Rc = Psi + Hb*dphi/pi0
    return dict(H=H, M=M, Rc=Rc, scale_T=4*Hb*k2*tau, k2=k2, q2=q2, tau=tau, eps1=eps1, Hb=Hb, L=L,
                scale_eps=4*q2*eps)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--fig", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    for N, nvec in ((32, (1, 1, 0)), (64, (1, 1, 0)), (64, (2, 1, 1))):
        row = {}
        base = build(N, nvec, 0)
        for s, name in ((0, "zero_shear"), (+1, "D2_mine"), (-1, "core_sign")):
            r = build(N, nvec, s)
            row[name] = dict(H_max=float(np.abs(r["H"]).max()),
                             M_max=float(max(np.abs(m).max() for m in r["M"])),
                             H_over_Tterm=float(np.abs(r["H"]).max()/r["scale_T"]),
                             Rc_change_max=float(np.abs(r["Rc"] - base["Rc"]).max()),
                             Rc_max=float(np.abs(base["Rc"]).max()))
        row["scale_T"] = base["scale_T"]
        row["k2"], row["q2"] = base["k2"], base["q2"]
        res[f"N{N}_n{nvec}"] = row
        print(N, nvec, json.dumps(row))
    # uniform-K slicing: denominators of both rules over the F6 shells, and core's size estimate
    pr = P.predict(32, 225, 19.282391511112312, os.path.join(EX, "modes_largeNG_n225.txt"),
                   os.path.join(EX, "f6_largeNG_n32.athinput"), realisation=False)
    b = pr["background"]
    L, eps1, Hb = b["L"], b["eps1"], b["H"]
    kmin = 2*np.pi/L
    res["uniform_K"] = dict(k_pole_core=float(np.sqrt(3*eps1)*Hb), k_min=kmin,
                            denominator_mine_min=float(3*eps1*Hb**2 + kmin**2),
                            denominator_core_at_kmin=float(3*eps1*Hb**2 - kmin**2))
    # size of Psi against A - Psi per shell (the flat- vs zero-shear field difference)
    deck = os.path.join(EX, "f6_largeNG_n32.athinput")
    p = A.deck_params(deck)
    s = float(p["scalar_field/noise_sharpness"])
    rows = np.loadtxt(os.path.join(EX, "modes_largeNG_n225.txt"), comments="#")
    tabR = {int(r[0]): (r[1] + 1j*r[2], r[3] + 1j*r[4]) for r in rows}
    n, n2 = P.hemisphere(225)
    R = np.array([tabR[int(v)][0] for v in n2])
    dR = np.array([tabR[int(v)][1] for v in n2])
    k = 2*np.pi*np.sqrt(n2)/L
    xx = s*np.log(19.282391511112312*Hb/k)
    W = 0.5*(1 + np.tanh(xx))
    Wp = 0.5*s/np.cosh(xx)**2*Hb*(1 - eps1)
    Am, Bm = W*R, Wp*R + W*dR
    _, q2 = P.symbols(n, 32, L)
    Psi = -eps1*Hb*Bm/q2
    ratio = np.abs(Psi)/np.abs(Am - Psi)
    sh = np.unique(n2)
    rs = np.array([ratio[n2 == v].mean() for v in sh])
    ks = 2*np.pi*np.sqrt(sh)/L
    res["psi_over_field"] = dict(n2=sh.tolist(), ratio=rs.tolist(), core_estimate=(eps1*Hb/ks).tolist())
    print("uniform K", res["uniform_K"])
    print("Psi/(A-Psi) lowest shell", rs[0], "core eps1 aH/k", eps1*Hb/ks[0], "; at k=sigma:",
          float(np.interp(19.28, ks, rs)), eps1*Hb/19.28)
    json.dump(res, open(os.path.join(a.out, "check3a.json"), "w"), indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, axs = plt.subplots(1, 2, figsize=(8.6, 3.2))
    ax = axs[0]
    labels = list(k for k in res if k.startswith("N"))
    for j, (name, mk) in enumerate((("zero_shear", "ko"), ("D2_mine", "bs"), ("core_sign", "r^"))):
        ax.semilogy(range(len(labels)), [res[l][name]["H_over_Tterm"] for l in labels], mk, label=name)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels([l.replace("_n", "\n") for l in labels], fontsize=7)
    ax.set_ylabel(r"max|H| / $4Hk^2\tau$")
    ax.set_title("displaced linear slice: which sign holds H")
    ax.legend(frameon=False, fontsize=7)
    ax = axs[1]
    ax.loglog(ks, rs, "o", ms=3, label=r"$|\Psi|/|A-\Psi|$ per shell (F6, 32 cells)")
    ax.loglog(ks, eps1*Hb/ks, "k-", label=r"$\epsilon_1 aH/k$")
    ax.axvline(19.28, color="gray", ls=":")
    ax.set_xlabel("k (code units)")
    ax.set_title("zero-shear vs flat-slicing field")
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(a.fig, dpi=150)
    fig.savefig(os.path.join(a.out, os.path.basename(a.fig)), dpi=150)


if __name__ == "__main__":
    main()
