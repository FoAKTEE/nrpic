#!/usr/bin/env python3
"""Test of adm_eval.constraints on two slices whose H and M_i are known in closed form
(JOURNAL entry 1, C2a), on a periodic box of side 2 pi at N = 16, 32, 64:

A  conformally flat, psi = 1 + 0.1 sin x + 0.05 cos(y + z), gt = delta, At = 0,
   K = -3 + 0.1 sin(x + z), phi and Pi smooth:
   H = -8 psi^-5 Lap psi + (2/3) K^2 - 16 pi (Pi^2/2 + psi^-4 |d phi|^2/2 + V),
   M_i = -(2/3) d_i K + 8 pi Pi d_i phi.
B  flat space in periodic curvilinear coordinates y^a = x^a + f^a(x): gamma_ij = J^a_i J^a_j,
   K_ij = (K0/3) gamma_ij + lam J^a_i J^b_j C_ab with C constant and traceless (covariantly
   constant), phi = phi(y): R = 0, D_k K_ij = 0, so
   H = (2/3) K0^2 - lam^2 C:C - 16 pi (Pi^2/2 + |grad_y phi|^2/2 + V),  M_i = 8 pi Pi d_i phi.
B exercises every mixed second derivative, the Christoffel terms and At_ij.
Expected: the error of the order-6 differences falls by 2^6 per doubling; the spectral one is
at rounding for these smooth fields."""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adm_eval as A  # noqa: E402
import figstyle  # noqa: E402

M2 = 0.3


def V_of(phi):
    return 0.1 + 0.5*M2*phi**2


def slice_A(n):
    L = 2*np.pi
    h = L/n
    x = (np.arange(n) + 0.5)*h
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    psi = 1 + 0.1*np.sin(X) + 0.05*np.cos(Y + Z)
    lap = -0.1*np.sin(X) - 0.1*np.cos(Y + Z)
    chi = psi**-4
    one, zero = np.ones_like(X), np.zeros_like(X)
    gt = [one, zero, zero, one, zero, one]
    At = [zero]*6
    K = -3 + 0.1*np.sin(X + Z)
    dK = [0.1*np.cos(X + Z), zero, 0.1*np.cos(X + Z)]
    phi = 0.3 + 0.01*np.sin(Y) + 0.02*np.cos(X - Z)
    dphi = [-0.02*np.sin(X - Z), 0.01*np.cos(Y), 0.02*np.sin(X - Z)]
    Pi = 0.02 + 0.01*np.cos(X + Y)
    E = 0.5*Pi**2 + 0.5*psi**-4*sum(d**2 for d in dphi) + V_of(phi)
    H = -8*psi**-5*lap + (2/3)*K**2 - 16*np.pi*E
    M = [-(2/3)*dK[i] + 8*np.pi*Pi*dphi[i] for i in range(3)]
    return dict(h=h, chi=chi, gt=gt, At=At, K=K, phi=phi, Pi=Pi, H=H, M=M, scale=6.0)


def slice_B(n):
    L = 2*np.pi
    h = L/n
    x = (np.arange(n) + 0.5)*h
    X, Y, Z = np.meshgrid(x, x, x, indexing="ij")
    e1, e2, e3 = 0.1, 0.1, 0.05
    # y1 = x + e1 sin(y + z), y2 = y + e2 sin z cos x, y3 = z + e3 sin(x + 2y)
    y = [X + e1*np.sin(Y + Z), Y + e2*np.sin(Z)*np.cos(X), Z + e3*np.sin(X + 2*Y)]
    J = [[None]*3 for _ in range(3)]       # J[a][i] = d y^a/d x^i
    J[0] = [1 + 0*X, e1*np.cos(Y + Z), e1*np.cos(Y + Z)]
    J[1] = [-e2*np.sin(Z)*np.sin(X), 1 + 0*X, e2*np.cos(Z)*np.cos(X)]
    J[2] = [e3*np.cos(X + 2*Y), 2*e3*np.cos(X + 2*Y), 1 + 0*X]
    gam = [sum(J[a][i]*J[a][j] for a in range(3)) for (i, j) in A.PAIRS]
    C = np.array([[0.3, 0.1, -0.2], [0.1, -0.5, 0.05], [-0.2, 0.05, 0.2]])
    lam, K0 = 0.4, -3.0
    Kt = [lam*sum(J[a][i]*J[b][j]*C[a, b] for a in range(3) for b in range(3)) for (i, j) in A.PAIRS]
    _, det = A.inv3(gam)
    chi = det**(-1.0/3.0)
    gt = [chi*g for g in gam]
    At = [chi*k for k in Kt]
    K = K0 + 0*X
    phi = 0.3 + 0.01*np.sin(y[0])*np.cos(y[1]) + 0.02*np.sin(y[2])
    dphy = [0.01*np.cos(y[0])*np.cos(y[1]), -0.01*np.sin(y[0])*np.sin(y[1]), 0.02*np.cos(y[2])]
    dphi = [sum(J[a][i]*dphy[a] for a in range(3)) for i in range(3)]
    Pi = 0.02 + 0.01*np.cos(X + Z)
    E = 0.5*Pi**2 + 0.5*sum(d**2 for d in dphy) + V_of(phi)
    H = (2/3)*K0**2 - lam**2*np.sum(C*C) - 16*np.pi*E
    M = [8*np.pi*Pi*dphi[i] for i in range(3)]
    return dict(h=h, chi=chi, gt=gt, At=At, K=K, phi=phi, Pi=Pi, H=H, M=M, scale=6.0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--fig", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    for name, make in (("A", slice_A), ("B", slice_B)):
        res[name] = {}
        for op in ("fd6", "spectral"):
            rows = []
            for n in (16, 32, 64):
                s = make(n)
                H, M = A.constraints(s["chi"], s["gt"], s["K"], s["At"], s["phi"], s["Pi"], V_of(s["phi"]),
                                     s["h"], op=op)
                eH = float(np.max(np.abs(H - s["H"])))
                eM = float(max(np.max(np.abs(M[i] - s["M"][i])) for i in range(3)))
                rows.append(dict(n=n, errH=eH, errM=eM, maxH=float(np.max(np.abs(s["H"]))),
                                 maxM=float(max(np.max(np.abs(m)) for m in s["M"]))))
            for r0, r1 in zip(rows[:-1], rows[1:]):
                r1["ratioH"] = r0["errH"]/r1["errH"]
                r1["ratioM"] = r0["errM"]/r1["errM"]
            res[name][op] = rows
            print(name, op, json.dumps(rows))
    json.dump(res, open(os.path.join(a.out, "closed_form.json"), "w"), indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, axs = plt.subplots(1, 2, figsize=(7.0, 3.0), sharey=True)
    for ax, name in zip(axs, ("A", "B")):
        for op, mk in (("fd6", "o"), ("spectral", "s")):
            ns = [r["n"] for r in res[name][op]]
            ax.loglog(ns, [r["errH"] for r in res[name][op]], mk + "-", label=f"H, {op}")
            ax.loglog(ns, [r["errM"] for r in res[name][op]], mk + "--", label=f"M, {op}")
        e0 = res[name]["fd6"][0]["errH"]
        ns = np.array([16, 32, 64])
        ax.loglog(ns, e0*(ns/16.0)**-6, "k:", label=r"$N^{-6}$")
        ax.set_xlabel("cells per side $N$")
        ax.set_title(f"slice {name}")
    axs[0].set_ylabel("max |evaluated - closed form|")
    axs[1].legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(a.fig, dpi=150)
    fig.savefig(os.path.join(a.out, os.path.basename(a.fig)), dpi=150)


if __name__ == "__main__":
    main()
