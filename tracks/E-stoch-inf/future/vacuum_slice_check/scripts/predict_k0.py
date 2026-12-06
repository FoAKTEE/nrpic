#!/usr/bin/env python3
"""Check 3c of future/vacuum_slice_check (JOURNAL entry 1, derivation D4): the shift of the mean
expansion K_0 that a solve of the box mean of H with K_0 alone must make, predicted from the mode
file and the deck alone (no run): dK_0 = -(3/(4 K_0)) <H_slice>,
    <H_slice> = <R_2> + (2/3) <delta K^2> - 16 pi <E_2>,
    <E_2> = <delta Pi^2>/2 + <kappa^2 delta phi^2>/2 + V'' <delta phi^2>/2,
    <R_2> = -16 <q^2 Psi^2> + 6 <kappa^2 Psi^2>,
with the per-mode slice of coord/INTERFACES/scalar_field_2.md section 2 (A = W R, B = W' R + W R',
Psi = -eps1 H B/q^2, delta phi = (Pi_b/H)(A - Psi), delta K = 12 pi Pi_b delta phi,
delta Pi = (Pi_b/H) B - Pi_b (eps1 + eps2/2)(A - Psi)), q^2 and kappa^2 the symbols of the
order-6 second and first differences, and <X Y> = L^-3 sum over the hemisphere of
2 Re(T^X T^Y*) w_n: w = 1 (expectation over the draws) or |alpha_n|^2 (the realisation of the
deck's seed with one draw per pair; draws from nrpic.scalar_field.mode_alpha, the twin of the
code's counter-based generator)."""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../../../../python")))
import adm_eval as A  # noqa: E402
import figstyle  # noqa: E402

EX = "/data/haiyangw/nrpic/scratch/core/exe/core_vacuum-slice/examples"


def symbols(n, N, L):
    h = L/N
    th = 2*np.pi*n/N                  # k_a h per component
    kap = (1.5*np.sin(th) - 0.3*np.sin(2*th) + np.sin(3*th)/30.0)/h
    q2 = (49.0/18.0 - 3.0*np.cos(th) + 0.3*np.cos(2*th) - np.cos(3*th)/45.0)/h**2   # -symbol of Dxx (h^2)
    return (kap**2).sum(axis=1), q2.sum(axis=1)


def hemisphere(nmax2):
    m = int(np.floor(np.sqrt(nmax2))) + 1
    r = np.arange(-m, m + 1)
    X, Y, Z = np.meshgrid(r, r, r, indexing="ij")
    n = np.stack([X.ravel(), Y.ravel(), Z.ravel()], axis=1)
    n2 = (n**2).sum(axis=1)
    hemi = (n[:, 0] > 0) | ((n[:, 0] == 0) & (n[:, 1] > 0)) | ((n[:, 0] == 0) & (n[:, 1] == 0) & (n[:, 2] > 0))
    keep = hemi & (n2 >= 1) & (n2 <= nmax2)
    return n[keep], n2[keep]


def predict(N, nmax2, sigma, mode_file, deck, realisation=True):
    p = A.deck_params(deck)
    L = float(p["mesh/x1max"])
    phi0, pi0 = float(p["problem/phi0"]), float(p["problem/pi0"])
    s = float(p["scalar_field/noise_sharpness"])
    voff = float(p["scalar_field/v_offset"])
    seed = int(p["job/rng_seed"])
    tab = A.read_table(os.path.join(EX, "table_largeNG_h.txt"))
    V = float(A.table_V(phi0, tab, voff))
    V1 = float(A.table_V(phi0, tab, 0.0, deriv=1))
    V2 = float(A.table_V(phi0, tab, 0.0, deriv=2))
    Hb = np.sqrt(8*np.pi/3*(0.5*pi0**2 + V))
    K0 = -3*Hb
    eps1 = 4*np.pi*pi0**2/Hb**2
    eps2 = 6 + 2*V1/(Hb*pi0) - 2*eps1
    rows = np.loadtxt(mode_file, comments="#")
    tabR = {int(r[0]): (r[1] + 1j*r[2], r[3] + 1j*r[4]) for r in rows}
    n, n2 = hemisphere(nmax2)
    R = np.array([tabR[int(x)][0] for x in n2])
    dR = np.array([tabR[int(x)][1] for x in n2])
    k = 2*np.pi*np.sqrt(n2)/L
    x = s*np.log(sigma*Hb/k)
    W = 0.5*(1 + np.tanh(x))
    Wp = 0.5*s/np.cosh(x)**2*Hb*(1 - eps1)
    Am, Bm = W*R, Wp*R + W*dR
    kap2, q2 = symbols(n, N, L)
    Psi = -eps1*Hb*Bm/q2
    dphi = (pi0/Hb)*(Am - Psi)
    dK = 12*np.pi*pi0*dphi
    dPi = (pi0/Hb)*Bm - pi0*(eps1 + 0.5*eps2)*(Am - Psi)
    out = {}
    weights = {"expectation": np.ones(len(n))}
    if realisation:
        from nrpic import scalar_field as sf
        nn, _ = sf.mode_set(nmax2)
        al = sf.mode_alpha(seed, 0, 0, nn)
        key = {tuple(v): i for i, v in enumerate(nn.tolist())}
        idx = np.array([key[tuple(v)] for v in n.tolist()])
        weights["realisation_pair"] = np.abs(al[idx])**2
    for name, w in weights.items():
        def mean(X, Y, fac=1.0):
            return float(L**-3*np.sum(2*np.real(X*np.conj(Y))*fac*w))
        E2 = 0.5*mean(dPi, dPi) + 0.5*mean(dphi, dphi, kap2) + 0.5*V2*mean(dphi, dphi)
        R2 = -16*mean(Psi, Psi, q2) + 6*mean(Psi, Psi, kap2)
        dK2 = mean(dK, dK)
        H2 = R2 + (2/3)*dK2 - 16*np.pi*E2
        dK0 = -3/(4*K0)*H2
        out[name] = dict(E2=E2, E2_Pi=0.5*mean(dPi, dPi), E2_grad=0.5*mean(dphi, dphi, kap2),
                         E2_mass=0.5*V2*mean(dphi, dphi), R2=R2, K2term=(2/3)*dK2, H2=H2, dK0=dK0,
                         dK0_over_K0=dK0/K0, dK0_matter_only=-3/(4*K0)*(-16*np.pi*E2))
    # spectrum of the energy per shell (expectation) for the figure
    sh = np.rint(np.sqrt(n2)).astype(int)
    e_mode = L**-3*2*(0.5*np.abs(dPi)**2 + 0.5*kap2*np.abs(dphi)**2)
    out["shell_energy"] = np.bincount(sh, weights=e_mode).tolist()
    out["background"] = dict(L=L, H=Hb, K0=K0, eps1=eps1, eps2=eps2, V=V, V1=V1, V2=V2, Pi=pi0,
                             nmodes=int(len(n)), N=N, nmax2=nmax2, sigma=sigma)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--fig", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    deck = os.path.join(EX, "f6_largeNG_n32.athinput")
    res = {"32": predict(32, 225, 19.282391511112312, os.path.join(EX, "modes_largeNG_n225.txt"), deck),
           "64": predict(64, 961, 38.564783022224624, os.path.join(EX, "modes_largeNG_n961.txt"), deck)}
    for N in ("32", "64"):
        b = res[N]["background"]
        print(N, json.dumps(b))
        for w in ("expectation", "realisation_pair"):
            print(N, w, json.dumps(res[N][w]))
    for w in ("expectation", "realisation_pair"):
        print("ratio 64/32", w, res["64"][w]["dK0"]/res["32"][w]["dK0"])
    res["ratio"] = {w: res["64"][w]["dK0"]/res["32"][w]["dK0"] for w in ("expectation", "realisation_pair")}
    json.dump(res, open(os.path.join(a.out, "predict_k0.json"), "w"), indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(figsize=(4.6, 3.2))
    for N, mk in (("32", "o-"), ("64", "s-")):
        e = np.array(res[N]["shell_energy"])
        ax.semilogy(np.arange(len(e))[1:], e[1:], mk, ms=3, label=f"{N} cells")
    ax.set_xlabel("shell |n|")
    ax.set_ylabel(r"$\langle E_2\rangle$ per shell (expectation)")
    ax.set_title("zero-point energy of the populated modes")
    ax.legend(frameon=False)
    fig.tight_layout()
    fig.savefig(a.fig, dpi=150)
    fig.savefig(os.path.join(a.out, os.path.basename(a.fig)), dpi=150)


if __name__ == "__main__":
    main()
