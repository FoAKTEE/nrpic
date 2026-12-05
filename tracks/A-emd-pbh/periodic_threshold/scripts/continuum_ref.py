#!/usr/bin/env python3
"""The continuum reference of the spherical peak (decision 0089 item 4; periodic_threshold JOURNAL 2026-12-05 08:11,
predictions CR1-CR4).

    continuum_ref.py --data DIR_OF_P0_mu0.3 --reader FRESH_READER_JSON [--p0k A2X_JSON] --out DIR

Question: does the continuum central density 1.4763 rho_m remove the box mean of psi_N, and what is 1.4695?
Built exactly as make_peak_ic.py builds the data (zeta of make_peak_ic.zeta_field, delta_N = -(2/5) lap zeta,
psi_N from cosmo/ic/make_field.spectral_fields: k = 0 mode set to zero), then
  - the analytic continuum 1 + delta_N - 2 psi_N at r = 0, with and without the box mean of psi_N;
  - the same on the mesh at the cell centres nearest the peak (n = 64, 128, 256 at fixed L);
  - the value the builder gives the particle at the peak (cubic spline of the mesh fields, make_field.py:117-119);
  - that particle's density recovered from the data file (m of tag 0 over rho_m psi^6 J h^3);
  - the central closed-Friedmann element's crunch (proper time from the slice) for each density and H0;
  - every GR member's lateness against both references.
Writes continuum_ref.json and fig_continuum_ref.png (style python/nrpic/figstyle.py, vendored as scripts/figstyle.py).
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(REPO, "cosmo", "ic"))
import cosmo_id as cid          # noqa: E402
import make_field as mf         # noqa: E402

MU, K, BOXK = 0.3, 1.0, 20.0     # P0: id.json mu, k, boxk


def zeta_field(n, L, k, mu):
    """make_peak_ic.zeta_field with e = p = 0 (P0)."""
    h = L/n
    xc = (np.arange(n) + 0.5)*h - 0.5*L
    X, Y, Z = np.meshgrid(xc, xc, xc, indexing="ij")
    return mu*np.exp(-k*k*(X*X + Y*Y + Z*Z)/6.0)


def mesh_values(n, L):
    tor = cid.Torus(n, L)
    zeta = zeta_field(n, L, K, MU)
    delta = -0.4*tor.lap(zeta)
    psiN, Fk = mf.spectral_fields(tor, delta, 1.0, 1.0)
    c = n//2                                        # cell c-1 and c straddle the peak in each direction
    rem = 1.0 + delta - 2.0*psiN                    # as built (zero-mean psi_N)
    raw = 1.0 + delta + 1.2*zeta                    # psi_N = -(3/5) zeta, mean kept
    out = dict(n=n, h=L/n, r_nearest=float(np.sqrt(3.0)*0.5*L/n),
               mean_zeta=float(zeta.mean()), mean_psiN=float(psiN.mean()),
               max_abs_psiN_plus_0p6zeta=float(np.abs(psiN + 0.6*zeta).max()),
               delta_max=float(delta.max()), max_abs_psiN=float(np.abs(psiN).max()),
               rho_cc_removed=float(rem[c, c, c]), rho_cc_raw=float(raw[c, c, c]),
               rho_max_removed=float(rem.max()), rho_max_raw=float(raw.max()),
               box_mean_removed=float(rem.mean()), box_mean_raw=float(raw.mean()))
    if n == 64:
        # what make_field.build gives the particle at the peak (x = L/2 in its [0, L) frame), lines 117-119
        x0 = np.array([[0.5*L, 0.5*L, 0.5*L]])
        dN = float(cid.interp(delta, x0, L)[0])
        pN = float(cid.interp(psiN, x0, L)[0])
        out["spline_at_peak_removed"] = 1.0 + dN - 2.0*pN
        out["spline_at_peak_dN"] = dN
        out["spline_at_peak_psiN"] = pN
        # Zel'dovich Jacobian at the peak lattice point (staggered lattice of odd ppc: q = (i+1) h)
        q, xi, jac, _ = mf.lattice_fields(tor, Fk, 1, True)     # raveled in the order of meshgrid(ij)
        out["_jac_field"] = jac.reshape((n, n, n))
        out["_all"] = dict(q=q, xi=xi, jac=jac, delta=delta, psiN=psiN)
        out["_line"] = dict(x=((np.arange(n) + 0.5)*L/n - 0.5*L).tolist(), rem=rem[:, c, c].tolist(),
                            raw=raw[:, c, c].tolist(), diag=rem[np.arange(n), np.arange(n), np.arange(n)].tolist())
    return out


def particle_density(data, L, n, jac, allf):
    """rho_p/rho_m of tag 0 from the data file: m = rho_p W psi^6 J h^3 (make_field.py:126), W = 1 at the peak."""
    tr = json.load(open(os.path.join(data, "track.json")))
    t0 = [t for t in tr["tracked"] if t["tag"] == 0][0]
    idj = json.load(open(os.path.join(data, "id.json")))
    with open(os.path.join(data, "fields.bin"), "rb") as f:
        assert f.read(8) == b"NRCOSMO1"
        n1, n2, n3 = np.frombuffer(f.read(24), dtype=np.int64)
        psi = np.fromfile(f, dtype=np.float64, count=n1*n2*n3).reshape((n1, n2, n3), order="F")
    i = t0["index"]
    x0 = np.array([[0.5*L, 0.5*L, 0.5*L]])
    psi_p = float(cid.interp(psi, x0, L)[0])
    J = float(jac[i[0], i[1], i[2]])
    h = L/n
    rho = t0["m"]/(idj["rho_m"]*psi_p**6*J*h**3)
    # every particle: the builder rescales all masses by mtot/m.sum() after each outer iteration (make_field.py:150)
    # and its outer loop stopped at a change of psi of 2.6e-5 (id.json), so m/(rho_m psi_file^6 J h^3) of a particle
    # is its rho_p/rho_m times one common factor; the factor from the whole file:
    with open(os.path.join(data, "particles.nrp"), "rb") as f:
        assert f.read(8) == b"NRPIC001"
        npart = int(np.frombuffer(f.read(8), dtype=np.int64)[0])
        rec = np.fromfile(f, dtype=np.float64, count=7*npart).reshape(npart, 7)
    x = np.mod(allf["q"] + allf["xi"], L)
    assert np.allclose(np.mod(rec[:, 0:3] + 0.5*L, L), x, atol=1e-9)     # same order as the lattice
    dN = cid.interp(allf["delta"], x, L)
    pN = cid.interp(allf["psiN"], x, L)
    rho_p = 1.0 + dN - 2.0*pN
    psi_all = cid.interp(psi, x, L)
    alpha_p = np.sqrt(1.0 + 2.0*pN)
    v2 = psi_all**4*(allf["xi"]**2).sum(axis=1)/alpha_p**2
    W = 1.0/np.sqrt(1.0 - v2)
    ratio = rec[:, 6]/(idj["rho_m"]*rho_p*W*psi_all**6*allf["jac"]*h**3)
    return dict(common_factor_median=float(np.median(ratio)), common_factor_spread=float(ratio.max() - ratio.min()),
                tag0_rescaled=float(rho/np.median(ratio)),
                tag0_ratio=float(ratio[i[0]*n*n + i[1]*n + i[2]]),
                tag0_m=t0["m"], tag0_x0=t0["x0"], tag0_index=i, psi_at_peak=psi_p, jac_at_peak=J,
                rho_over_rho_m=rho, id_json=dict(delta_N_max=idj["delta_N_max"], max_abs_psiN=idj["max_abs_psiN"],
                                                  removed=idj["max_abs_psiN_minus_minus0p6zeta"],
                                                  E_over_rho_m_max=idj["E_over_rho_m_max"]))


def crunch(rho, H0):
    """Proper time from the slice to the crunch of a closed dust Friedmann element (units of the data: rho_m = 3/8pi,
    so Omega = (rho/rho_m)/H0^2)."""
    Om = rho/H0**2
    if Om <= 1.0:
        return np.inf
    B = Om/(2.0*H0*(Om - 1.0)**1.5)
    eta0 = np.arccos(1.0 - 2.0*(Om - 1.0)/Om)
    return 2.0*np.pi*B - B*(eta0 - np.sin(eta0))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", required=True)
    ap.add_argument("--reader", required=True, help="stage/G2/fresh_reader/fresh_reader.json")
    ap.add_argument("--p0k", default=None, help="a2x.json of P0K (probe-tau bracket of its first J <= 0)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    L = BOXK/K
    # continuum at the peak: <zeta> over the box of the Gaussian (box >> width; the face value is 6e-8 of mu)
    mean_zeta_cont = MU*(6.0*np.pi/K**2)**1.5/L**3
    cont = dict(mean_zeta=mean_zeta_cont, at_peak_raw=1.0 + 0.4*MU + 1.2*MU,
                at_peak_removed=1.0 + 0.4*MU + 1.2*MU - 1.2*mean_zeta_cont)
    meshes = [mesh_values(n, L) for n in (64, 128, 256)]
    jac = meshes[0].pop("_jac_field")
    line = meshes[0].pop("_line")
    allf = meshes[0].pop("_all")
    part = particle_density(a.data, L, 64, jac, allf)
    # central element: H0 of the reader (analytic divergence) and of CHECK.md 2.2 (finite-difference divergence)
    rdr = json.load(open(a.reader))
    H_an = rdr["gr_references"]["H_centre"]
    H_fd = 1.1271
    refA, refB = cont["at_peak_removed"], meshes[0]["rho_cc_removed"]
    cr = {f"{lab}_H{H:.5f}": crunch(rho, H) for lab, rho in (("A_peak", refA), ("B_cellcentre", refB),
                                                               ("peak_raw", cont["at_peak_raw"]))
          for H in (H_an, H_fd)}
    tA = (min(crunch(refA, H_an), crunch(refA, H_fd)), max(crunch(refA, H_an), crunch(refA, H_fd)))
    tB = (min(crunch(refB, H_an), crunch(refB, H_fd)), max(crunch(refB, H_an), crunch(refB, H_fd)))
    members = {k: v["bracket_tau_global"] for k, v in rdr["gr"].items()}
    if a.p0k:
        r = json.load(open(a.p0k))["rows"]
        k = [i for i, x in enumerate(r) if x["minJ_fwd"] <= 0][0]
        members["P0K"] = [r[k - 1]["tau_probe"], r[k]["tau_probe"]]
    late = {}
    for m, (lo, hi) in members.items():
        late[m] = dict(tau=[lo, hi],
                       vs_A=[100*(lo/tA[1] - 1), 100*(hi/tA[0] - 1)],
                       vs_B=[100*(lo/tB[1] - 1), 100*(hi/tB[0] - 1)],
                       bracket_both=[100*(lo/max(tA[1], tB[1]) - 1), 100*(hi/min(tA[0], tB[0]) - 1)])
    res = dict(continuum=cont, meshes=meshes, particle_at_peak=part, crunch=cr, ref_A_peak=[refA, *tA],
               ref_B_cell_centre=[refB, *tB], H_analytic=H_an, H_fd=H_fd, lateness_percent=late,
               checks=dict(
                   CR1_A=abs(refA - 1.4763) < 2e-4, CR1_B=abs(refB - 1.4695) < 2e-4,
                   CR1_raw_peak=abs(cont["at_peak_raw"] - 1.4800) < 2e-4,
                   CR1_raw_cc=abs(meshes[0]["rho_cc_raw"] - 1.4732) < 2e-4,
                   CR1_id_json=abs(1 + part["id_json"]["delta_N_max"] + 2*part["id_json"]["max_abs_psiN"] - refB) < 1e-9,
                   CR2_spline=abs(meshes[0]["spline_at_peak_removed"] - refA) < 1e-3,
                   CR2_particle=abs(part["rho_over_rho_m"] - meshes[0]["spline_at_peak_removed"]) < 1e-6,
                   CR2_particle_rescaled=abs(part["tag0_rescaled"] - meshes[0]["spline_at_peak_removed"]) < 1e-5,
                   CR2_nearer_peak=abs(part["rho_over_rho_m"] - refA) < abs(part["rho_over_rho_m"] - refB),
                   CR3_monotone=bool(meshes[0]["rho_cc_removed"] < meshes[1]["rho_cc_removed"] <
                                     meshes[2]["rho_cc_removed"] <= refA + 2e-4),
                   CR4_reader_A=abs(crunch(refA, H_an) - 48.37) < 0.05,
                   CR4_reader_B=abs(crunch(1.4695, H_an) - 50.63) < 0.05,
                   CR4_check_md=abs(crunch(1.4763, H_fd) - 49.05) < 0.05))
    json.dump(res, open(os.path.join(a.out, "continuum_ref.json"), "w"), indent=1, default=float)
    print(json.dumps(dict(continuum=cont, ref_A=res["ref_A_peak"], ref_B=res["ref_B_cell_centre"],
                          meshes=[(m["n"], m["r_nearest"], m["rho_cc_removed"], m["rho_cc_raw"], m["box_mean_removed"],
                                   m["box_mean_raw"]) for m in meshes],
                          spline=meshes[0]["spline_at_peak_removed"], particle=part["rho_over_rho_m"],
                          factor=[part["common_factor_median"], part["common_factor_spread"], part["tag0_ratio"]],
                          particle_rescaled=part["tag0_rescaled"],
                          crunch=cr, checks=res["checks"]), indent=1, default=float))
    for m, v in late.items():
        print(m, "tau", [round(x, 2) for x in v["tau"]], "vs A", [round(x, 1) for x in v["vs_A"]],
              "vs B", [round(x, 1) for x in v["vs_B"]], "both", [round(x, 1) for x in v["bracket_both"]])

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    try:
        import figstyle
        figstyle.use_style()
    except Exception:
        pass
    fig, ax = plt.subplots(1, 3, figsize=(12.0, 3.7))
    # (a) the density along the x axis and the diagonal through the peak, mesh n = 64, and the continuum
    r = np.linspace(0.0, 1.2, 200)
    zc = MU*np.exp(-r*r/6.0)
    dc = 0.4*zc*(1.0 - r*r/9.0)
    ax[0].plot(r, 1 + dc + 1.2*zc - 1.2*mean_zeta_cont, color="C0", lw=1.4, label="continuum, box mean removed")
    ax[0].plot(r, 1 + dc + 1.2*zc, color="C1", lw=1.2, ls="--", label="continuum, mean kept (not built)")
    x = np.array(line["x"])
    rem = np.array(line["rem"])
    dg = np.array(line["diag"])
    ax[0].plot(np.abs(x), rem, "o", ms=3.5, color="C0", mfc="none", label="mesh 64, x axis (cell centres)")
    ax[0].plot(np.sqrt(3.0)*np.abs(x), dg, "s", ms=3.5, color="C2", mfc="none", label="mesh 64, diagonal")
    ax[0].plot([0.0], [part["rho_over_rho_m"]], "*", ms=10, color="C3", label="tag 0 in the data file")
    ax[0].axhline(1.4763, color="0.5", lw=0.7, ls=":")
    ax[0].axhline(1.4695, color="0.5", lw=0.7, ls="-.")
    ax[0].axvline(meshes[0]["r_nearest"], color="0.6", lw=0.7)
    ax[0].set_xlim(0, 1.2)
    ax[0].set_ylim(1.38, 1.49)
    ax[0].set_xlabel("distance from the peak r")
    ax[0].set_ylabel(r"$1+\delta_N-2\psi_N$ (units of $\rho_m$)")
    ax[0].legend(fontsize=6.5, loc="lower left")
    ax[0].set_title("(a) 1.4763 at r = 0; 1.4695 at r = 0.271", fontsize=9)
    # (b) nearest-cell-centre value against h^2
    h2 = np.array([m["h"]**2 for m in meshes])
    ax[1].plot(h2, [m["rho_cc_removed"] for m in meshes], "o-", color="C0", label="box mean removed (as built)")
    ax[1].plot(h2, [m["rho_cc_raw"] for m in meshes], "s--", color="C1", label="mean kept")
    ax[1].axhline(refA, color="C0", lw=0.7, ls=":")
    ax[1].axhline(cont["at_peak_raw"], color="C1", lw=0.7, ls=":")
    ax[1].set_xlim(left=0)
    ax[1].set_xlabel(r"$h^2$ (n = 256, 128, 64 at fixed L = 20)")
    ax[1].set_ylabel("value at the cell centres nearest the peak")
    ax[1].legend(fontsize=7, loc="lower left")
    ax[1].set_title("(b) the mesh value tends to the peak value", fontsize=9)
    # (c) lateness of each member against both references
    names = list(late)
    for i, m in enumerate(names):
        v = late[m]
        ax[2].plot(v["vs_A"], [i + 0.1]*2, "-", lw=5, color="C0", solid_capstyle="butt",
                   label="against A (1.4763, peak)" if i == 0 else None)
        ax[2].plot(v["vs_B"], [i - 0.1]*2, "-", lw=5, color="C1", solid_capstyle="butt",
                   label="against B (1.4695, cell centre)" if i == 0 else None)
    ax[2].set_yticks(range(len(names)))
    ax[2].set_yticklabels(names)
    ax[2].axvline(0, color="k", lw=0.6)
    ax[2].set_xlabel("lateness of the first J <= 0 (per cent)")
    ax[2].legend(fontsize=7, loc="lower right")
    ax[2].set_title(f"(c) crunch A {tA[0]:.2f}-{tA[1]:.2f}, B {tB[0]:.2f}-{tB[1]:.2f}", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_continuum_ref.png"), dpi=150)


if __name__ == "__main__":
    main()
