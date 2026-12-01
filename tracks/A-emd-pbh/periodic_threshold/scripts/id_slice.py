#!/usr/bin/env python3
"""The exact (LTB) evolution of an initial slice of make_peak_ic.py, shell by shell, without any evolution by the code
(batch 49; decision 0061 item 7; CHECK.md section 2.6 test (ii)). Uses the slice part of the independent checker's
reader stage/G2/derivation_check/scripts/p0l_check.py (its functions are imported, not copied), for any data directory
holding fields.bin, particles_track.nrp and track.json (track_select.py), at any mesh and particle lattice.

    id_slice.py --id LABEL=DIR [--id LABEL=DIR ...] --out DIR [--mu 0.3]

Per tracked particle on the +x axis and the (+,+,+) diagonal: areal radius R0, Misner-Sharp mass M, LTB energy E and
the cycloid crunch time from the slice (dust proper time). Central element: closed Friedmann crunch from (a) the
continuum target 1 + delta_N - 2 psi_N at the peak (box mean of zeta removed), (b) the ID solve's deposit at the peak
(CIC of m W / psi^6 on the mesh of fields.bin, two binomial passes, compensation: p0l_check.deposit_id), with
H0 = (-K + div v / alpha)/3 at the origin and div v from the +-x offset-1 particles (finite difference) and from the
analytic -1/8 of the spherical peak at eps_i = 1 (CHECK.md 2.2). Writes id_slice.json and fig_id_slice.{pdf,png}.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
CHK = os.path.join(HERE, "..", "..", "stage", "G2", "derivation_check", "scripts")
sys.path.insert(0, CHK)
import p0l_check as pc  # noqa: E402

sys.path.insert(0, HERE)
import figstyle  # noqa: E402,F401


def slice_of(d, mu):
    fl = pc.read_fields(os.path.join(d, "fields.bin"))
    x, u, m = pc.read_particles(os.path.join(d, "particles_track.nrp"))
    trk = json.load(open(os.path.join(d, "track.json")))
    L = float(trk["L"])
    n_mesh = fl["psi"].shape[0]
    S = {k: pc.Spectral(fl[k], L) for k in ("psi", "K", "alpha")}
    SA = [pc.Spectral(c, L) for c in fl["A"]]
    Aidx = {(0, 0): 0, (0, 1): 1, (0, 2): 2, (1, 1): 3, (1, 2): 4, (2, 2): 5}

    def Ahat(p):
        M = np.zeros((3, 3))
        for (i, j), c in Aidx.items():
            M[i, j] = M[j, i] = SA[c](p)
        return M

    shells = []
    for t in trk["tracked"]:
        if t["label"] not in ("+x", "d+++") or t["offset"] > 12:
            continue
        p = x[t["tag"]]
        r = float(np.linalg.norm(p))
        nh = p / r
        psi = S["psi"](p)
        dpsi = sum(nh[k] * S["psi"](p, deriv=k) for k in range(3))
        K = S["K"](p)
        R = psi ** 2 * r
        drR = psi ** 2 + 2 * r * psi * dpsi
        Ktt = psi ** -6 * (-0.5 * nh @ Ahat(p) @ nh) + K / 3.0
        ndR = -R * Ktt
        M = 0.5 * R * (1.0 - psi ** -4 * drR ** 2 + ndR ** 2)
        ui = u[t["tag"]]
        W = np.sqrt(1.0 + psi ** -4 * ui @ ui)
        dRdtau = W * ndR + psi ** -4 * (ui @ nh) * drR
        E = 0.5 * dRdtau ** 2 - M / R
        rec = dict(label=t["label"], offset=t["offset"], r0=r, R0=R, M=M, E=E)
        if E < 0:
            A_ = M / (-2 * E)
            B_ = M / (-2 * E) ** 1.5
            eta0 = np.arccos(1 - R / A_)
            if dRdtau < 0:
                eta0 = 2 * np.pi - eta0
            rec["tau_crunch_ltb"] = float(B_ * (2 * np.pi - eta0 + np.sin(eta0)))
        shells.append(rec)

    o = np.zeros(3)
    K0, al0 = S["K"](o), S["alpha"](o)
    tpx = [t["tag"] for t in trk["tracked"] if t["label"] == "+x" and t["offset"] == 1][0]
    tmx = [t["tag"] for t in trk["tracked"] if t["label"] == "-x" and t["offset"] == 1][0]

    def vx(tag):
        p = x[tag]
        ps, al = S["psi"](p), S["alpha"](p)
        Wp = np.sqrt(1.0 + ps ** -4 * u[tag] @ u[tag])
        return al * ps ** -4 * u[tag][0] / Wp

    divv_fd = 3.0 * (vx(tpx) - vx(tmx)) / (x[tpx][0] - x[tmx][0])
    zbar = mu * (6 * np.pi) ** 1.5 / L ** 3
    rho_target = 1.0 + 0.4 * mu - 2.0 * (-0.6 * (mu - zbar))
    Edep = pc.deposit_id(x, u, m, S["psi"], fl["psi"], L, n_mesh)
    c = n_mesh // 2
    E_peak = float(Edep[c - 1:c + 1, c - 1:c + 1, c - 1:c + 1].mean()) / pc.RHO_M
    cen = dict(n_mesh=n_mesh, n_lattice=int(trk["n"]), L=L, K0=K0, alpha0=al0, div_v_fd=divv_fd,
               rho_target=rho_target, rho_id_deposit=E_peak, Edep_mesh_max=float(Edep.max() / pc.RHO_M))
    for tag, dv in (("fd", divv_fd), ("analytic", -0.125)):
        h0 = (-K0 + dv / al0) / 3.0
        for which, rho in (("target", rho_target), ("id_deposit", E_peak)):
            tc, om = pc.friedmann_crunch(rho, h0)
            cen[f"crunch_{which}_{tag}"] = float(tc)
            cen[f"Omega_{which}_{tag}"] = float(om)
    xs = (np.arange(n_mesh) + 0.5) * (L / n_mesh) - L / 2
    line = dict(x=xs.tolist(), E=(Edep[:, c - 1:c + 1, c - 1:c + 1].mean(axis=(1, 2)) / pc.RHO_M).tolist())
    return dict(dir=os.path.abspath(d), shells=shells, centre=cen), line


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--id", action="append", required=True, help="LABEL=DIR")
    ap.add_argument("--out", required=True)
    ap.add_argument("--mu", type=float, default=0.3)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res, lines = {}, {}
    for item in a.id:
        lab, d = item.split("=", 1)
        res[lab], lines[lab] = slice_of(d, a.mu)
        cen = res[lab]["centre"]
        print(f"{lab}: mesh {cen['n_mesh']}, lattice {cen['n_lattice']}; E_id at the peak {cen['rho_id_deposit']:.5f} "
              f"(target {cen['rho_target']:.5f}); central crunch target {cen['crunch_target_fd']:.2f} (analytic div v "
              f"{cen['crunch_target_analytic']:.2f}), ID deposit {cen['crunch_id_deposit_fd']:.2f}")
        for s in res[lab]["shells"]:
            if s["offset"] <= 6:
                print(f"   {s['label']:5s} off {s['offset']:2d} r0 {s['r0']:.4f} R0 {s['R0']:.4f} M {s['M']:.5g} "
                      f"E {s['E']:.5g} crunch {s.get('tau_crunch_ltb', float('nan')):.2f}")
    json.dump(res, open(os.path.join(a.out, "id_slice.json"), "w"), indent=1)

    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(9.0, 3.6))
    cols = ["C0", "C1", "C2", "C3"]
    for k, lab in enumerate(res):
        sh = [s for s in res[lab]["shells"] if s["label"] == "+x" and "tau_crunch_ltb" in s]
        ax[0].plot([s["r0"] for s in sh], [s["tau_crunch_ltb"] for s in sh], "o-", color=cols[k % 4], ms=3,
                   label=f"{lab} (mesh {res[lab]['centre']['n_mesh']}, lattice {res[lab]['centre']['n_lattice']})")
        ax[1].plot(lines[lab]["x"], lines[lab]["E"], "-", color=cols[k % 4], lw=1.0, label=lab)
    cen0 = next(iter(res.values()))["centre"]
    ax[0].axhspan(cen0["crunch_target_analytic"], cen0["crunch_target_fd"], color="0.85", label="continuum centre")
    ax[1].axhline(cen0["rho_target"], color="0.5", ls=":", lw=1.0, label="continuum target")
    ax[0].set_xlim(0, 2.0)
    ax[0].set_ylim(45, 110)
    ax[0].set_xlabel(r"$r_0$ of the shell (+x axis)")
    ax[0].set_ylabel(r"LTB crunch from the slice, $\tau$")
    ax[0].legend(frameon=False, fontsize=7)
    ax[1].set_xlim(-2.0, 2.0)
    ax[1].set_xlabel(r"$x$ (line through the peak)")
    ax[1].set_ylabel(r"$E/\rho_m$ of the ID solve's deposit")
    ax[1].legend(frameon=False, fontsize=7)
    fig.suptitle("Initial slices of the spherical peak: exact crunch and deposited density", fontsize=9)
    fig.tight_layout()
    for ext in ("pdf", "png"):
        fig.savefig(os.path.join(a.out, f"fig_id_slice.{ext}"), dpi=150)


if __name__ == "__main__":
    main()
