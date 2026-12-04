#!/usr/bin/env python3
"""Fresh reader (batch 76): central elements as closed Friedmann models, and the level cap of the peak in time.

    central.py --out DIR

(1) Newtonian continuum central collapse. From the t = 0 snapshot of a Newtonian control (Zel'dovich data at a = 1,
    p = a dx/deta = psi): the displacement and momentum derivatives at the lattice site of the peak by 4th-order
    central differences along each axis (the profile is smooth on the lattice scale), local density 1/J and local
    expansion H_c = 1 + u'/(1 + psi') per axis, then the exact top-hat (closed Friedmann) crunch, in t/t_H with
    t_bg = (2/3) a^1.5 and t_H = t_bg(a = 6). Also the linear criterion a_c = 1.68647 / delta_L, delta_L = -div psi.
(2) GR central element of each initial slice: rest-mass density at the centre = deposited E there (V = 0 by symmetry),
    theta = -K + d_i V^i with V^i = chi u_i (conformally flat slice, W = 1 at the centre), H = theta/3,
    Omega = (8 pi/3) rho / H^2, proper-time crunch B (2 pi - eta_i + sin eta_i). K, chi from the code's z4c tab at
    t = 0, E from the code's tmunu_E tab at t = 0 (what the evolution starts from) and from slices.npz (the
    deposit the initial-data solve used); d_i u_i from the t = 0 snapshot. The continuum density is estimated by
    Richardson extrapolation of the initial-data deposits at h (P0) and h/2 (ID2).
(3) Level cap of the peak (nrpic.cpp NrpicDepositSources): level = floor(log2(h_root / cbrt(ppc m W / nc))) clipped to
    >= 0, nc = sqrt(gamma) E = chi^-1.5 E at the centre from the tabs (every 2 code units), m the central particle's
    rest mass, W = 1, ppc = 2.
"""
import argparse
import glob
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from jreader import read_snap, Lattice  # noqa: E402  (this package's own reader)

S = "/data/haiyangw/nrpic/scratch/A-emd-pbh"
RHO_M = 3.0 / (8.0 * math.pi)
T_H = (2.0 / 3.0) * 6.0 ** 1.5


def friedmann_crunch(H, Om):
    """Proper time from a = 1 (rate H, Omega) to the crunch of a closed dust Friedmann model; also its bang time."""
    if Om <= 1.0:
        return float("inf"), float("nan")
    sk = H * math.sqrt(Om - 1.0)
    A = Om / (2.0 * (Om - 1.0))
    B = A / sk
    eta_i = math.acos(1.0 - 1.0 / A)
    t_age = B * (eta_i - math.sin(eta_i))
    return B * (2.0 * math.pi - eta_i + math.sin(eta_i)), t_age


def d1_4th(f, i, n):
    """4th-order central first difference in lattice units at index i of a periodic 1-D array."""
    return (-f[(i + 2) % n] + 8 * f[(i + 1) % n] - 8 * f[(i - 1) % n] + f[(i - 2) % n]) / 12.0


def lattice_fields(run_t0, box):
    s = read_snap(run_t0)
    lat = Lattice(s, box)
    n, h = lat.n, lat.h
    X = lat.grid(s)
    U = np.full((n ** 3, 3), np.nan)
    M = np.full(n ** 3, np.nan)
    lin = lat.tag2lin[s["tag"]]
    U[lin] = s["u"]
    M[lin] = s["m"]
    U = U.reshape(n, n, n, 3, order="F")
    M = M.reshape(n, n, n, order="F")
    c = lat.c
    dxdq, dudq = [], []
    for d in range(3):
        sl = [c[0], c[1], c[2]]
        line_x, line_u = [], []
        for k in range(n):
            sl[d] = k
            line_x.append(X[tuple(sl)][d])
            line_u.append(U[tuple(sl)][d])
        line_x = np.unwrap(np.array(line_x), period=box)
        # the lattice line as positions relative to their site: x(q) smooth across the box
        dxdq.append(d1_4th(line_x, c[d], n) / h)
        dudq.append(d1_4th(np.array(line_u), c[d], n) / h)
    return dict(lat=lat, dxdq=np.array(dxdq), dudq=np.array(dudq), m_centre=float(M[c[0], c[1], c[2]]),
                m_mean=float(np.nanmean(M)), x_centre=X[c[0], c[1], c[2]].tolist(), u_centre=U[c[0], c[1], c[2]].tolist())


def newton_central(name, run_t0, box):
    f = lattice_fields(run_t0, box)
    J = float(np.prod(f["dxdq"]))
    Hc = float(np.mean(1.0 + f["dudq"] / f["dxdq"]))
    rho = 1.0 / J
    Om = rho / Hc ** 2
    dtau, age = friedmann_crunch(Hc, Om)
    t_c = (2.0 / 3.0) + dtau
    dL = -float(np.sum(f["dxdq"] - 1.0))
    a_lin = 1.68647 / dL
    return dict(name=name, file=run_t0, h=f["lat"].h, dxdq=f["dxdq"].tolist(), dudq=f["dudq"].tolist(), J_centre=J,
                rho_over_mean=rho, H_centre=Hc, Omega=Om, element_age_at_start=age, background_age_at_start=2.0 / 3.0,
                t_crunch_over_tH=t_c / T_H, delta_L=dL, linear_t_over_tH=(a_lin / 6.0) ** 1.5)


def tab_centre(path, col):
    rows = []
    with open(path) as fh:
        head = fh.readline()
        t = float(head.split("time=")[1].split()[0])
        for line in fh:
            if line.startswith("#"):
                continue
            v = line.split()
            rows.append((float(v[2]), float(v[col])))
    a = np.array(rows)
    i = np.argsort(np.abs(a[:, 0]))[:2]          # the two cells nearest x = 0 (symmetric)
    return t, float(a[i, 1].mean()), float(np.abs(a[i, 0]).mean())


def gr_central(name, rundir, run_t0, slices=None, box=20.0):
    f = lattice_fields(run_t0, box)
    t, chi, _ = tab_centre(os.path.join(rundir, "tab", "peak.z4c.00000.tab"), 3)
    _, khat, _ = tab_centre(os.path.join(rundir, "tab", "peak.z4c.00000.tab"), 10)
    _, theta_z4c, _ = tab_centre(os.path.join(rundir, "tab", "peak.z4c.00000.tab"), 20)
    _, alpha, _ = tab_centre(os.path.join(rundir, "tab", "peak.z4c.00000.tab"), 21)
    _, E_code, xE = tab_centre(os.path.join(rundir, "tab", "peak.tmunu_E.00000.tab"), 3)
    assert abs(t) < 1e-12
    K = khat + 2.0 * theta_z4c
    # d_i V^i at the centre, V^i = chi u_i (W = 1); Eulerian derivative du/dx = (du/dq)/(dx/dq)
    divV = chi * float(np.sum(f["dudq"] / f["dxdq"]))
    theta = -K + divV
    H = theta / 3.0
    out = dict(name=name, rundir=rundir, chi_c=chi, psi_c=chi ** -0.25, K_c=K, alpha_c=alpha, divV=divV, H=H,
               m_centre=f["m_centre"], m_mean=f["m_mean"], dens={})
    dens = {"code_t0_deposit": E_code}
    if slices is not None:
        z = np.load(slices)
        dens["id_solve_deposit_max"] = float(z["E"].max())
    for k, E in dens.items():
        Om = (8.0 * math.pi / 3.0) * E / H ** 2
        dtau, age = friedmann_crunch(H, Om)
        out["dens"][k] = dict(E=E, rho_over_rho_m=E / RHO_M, Omega=Om, crunch_proper_time=dtau, element_age=age)
    return out


def cap_series(name, rundirs, m_c, ppc=2.0, h_root=0.3125):
    rows = {}
    for d in rundirs:
        for p in sorted(glob.glob(os.path.join(d, "tab", "peak.tmunu_E.*.tab"))):
            pz = p.replace("tmunu_E", "z4c")
            if not os.path.exists(pz):
                continue
            t, E, _ = tab_centre(p, 3)
            _, chi, _ = tab_centre(pz, 3)
            nc = chi ** -1.5 * E
            dmin = (ppc * m_c / nc) ** (1.0 / 3.0)
            lev = max(0, int(math.floor(math.log2(h_root / dmin))))
            rows[round(t, 6)] = dict(t=t, E=E, chi=chi, nc=nc, nc_over_rho_m=nc / RHO_M, level=lev,
                                     nc_needed_level1=8 * ppc * m_c / h_root ** 3)
    rr = [rows[k] for k in sorted(rows)]
    first = next((r["t"] for r in rr if r["level"] >= 1), None)
    first2 = next((r["t"] for r in rr if r["level"] >= 2), None)
    return dict(name=name, m_centre=m_c, rows=rr, first_t_level_ge1=first, first_t_level_ge2=first2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    # (1) Newtonian continuum from the controls' t = 0 data (N-P0: P0's displacements at h; N2: at h/2)
    res["newton"] = [newton_central("N-P0", f"{S}/A-20261201-125233-f505653/N-P0/peak.part.00000.bin", 20.0),
                     newton_central("N2", f"{S}/A-20261201-182112-b4bcbab/N2/peak.part.00000.bin", 20.0),
                     newton_central("NB", f"{S}/A-20261201-172403-ac06e1b/NB/peak.part.00000.bin", 40.0)]
    for r in res["newton"]:
        print("NEWTON", r["name"], "h", r["h"], "delta_L", round(r["delta_L"], 6), "rho", round(r["rho_over_mean"], 6),
              "H", round(r["H_centre"], 6), "Om", round(r["Omega"], 6), "t_c/t_H", round(r["t_crunch_over_tH"], 4),
              "linear", round(r["linear_t_over_tH"], 4))
    # (2) GR central elements
    P0L = f"{S}/A-20261122-235305-4ea0aa5"
    P2p = f"{S}/A-20261202-125122-f42448f"
    P0C = f"{S}/A-20261202-220619-cbbdd1b/P0C"
    P0S = f"{S}/A-20261202-220619-cbbdd1b/P0S"
    sl = {"P0": f"{S}/A-20261120-223123-f436c39/P0_mu0.3/slices.npz",
          "P2p": f"{S}/A-20261201-172832-0d02a5e/P2p_mu0.3/slices.npz",
          "ID2": f"{S}/A-20261201-172359-61173d5/ID2_mu0.3/slices.npz"}
    res["gr"] = [gr_central("P0L", P0L, f"{P0L}/peak.part.00000.bin", sl["P0"]),
                 gr_central("P2p", P2p, f"{P2p}/peak.part.00000.bin", sl["P2p"]),
                 gr_central("P0C", P0C, f"{P0C}/peak.part.00000.bin", sl["P0"]),
                 gr_central("P0S", P0S, f"{P0S}/peak.part.00000.bin", sl["P0"])]
    for g in res["gr"]:
        print("GR", g["name"], "chi", g["chi_c"], "K", g["K_c"], "divV", round(g["divV"], 5), "H", round(g["H"], 5))
        for k, v in g["dens"].items():
            print("    ", k, "rho/rho_m", round(v["rho_over_rho_m"], 5), "Om", round(v["Omega"], 5),
                  "crunch", round(v["crunch_proper_time"], 3))
    # continuum estimate: ID-solve deposits at h (P0, 64^3) and h/2 (ID2, 128^3), Richardson with error ~ h^2
    E_h = float(np.load(sl["P0"])["E"].max())
    E_h2 = float(np.load(sl["ID2"])["E"].max())
    E_cont = E_h2 + (E_h2 - E_h) / 3.0
    H0 = res["gr"][0]["H"]
    cont = {}
    for lab, E in [("ID2_deposit_h/2", E_h2), ("Richardson_h2", E_cont)]:
        Om = (8.0 * math.pi / 3.0) * E / H0 ** 2
        cont[lab] = dict(E=E, rho_over_rho_m=E / RHO_M, Omega=Om, crunch_proper_time=friedmann_crunch(H0, Om)[0])
    # sensitivity: d crunch / d (rho/rho_m)
    eps = 1e-4
    c0 = friedmann_crunch(H0, (8 * math.pi / 3) * E_cont / H0 ** 2)[0]
    c1 = friedmann_crunch(H0, (8 * math.pi / 3) * (E_cont + eps * RHO_M) / H0 ** 2)[0]
    cont["dcrunch_per_0.01_rho_m"] = (c1 - c0) / eps * 0.01
    res["continuum"] = cont
    print("CONTINUUM", json.dumps(cont, indent=1))
    # (3) cap of the peak in time
    res["cap"] = [cap_series("P0L", [P0L], res["gr"][0]["m_centre"]),
                  cap_series("P2p", [P2p], res["gr"][1]["m_centre"]),
                  cap_series("P0C", [P0C, f"{S}/A-20261203-181313-c67390c/P0C_cont"], res["gr"][2]["m_centre"]),
                  cap_series("P0S", [P0S, f"{S}/A-20261204-012854-2a002f8/P0S_cont"], res["gr"][3]["m_centre"])]
    for c in res["cap"]:
        print("CAP", c["name"], "m_c", c["m_centre"], "first level>=1 at t", c["first_t_level_ge1"],
              "level>=2 at", c["first_t_level_ge2"])
    json.dump(res, open(os.path.join(a.out, "central.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
