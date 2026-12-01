"""Reads the verifier's own run V1 (release core-v0.11 processor build, quadratic deck, both sectors, 32^3, nmax2 64,
to t = 8.5; member V1 of run E-20261201-211309-cf82fa8) against the verifier's own linear reference (v1lin.py).

At every dump: TT coefficients of gt - delta per hemisphere mode against y_n beta (lattice reference) and W h_q beta
(continuum), error e = rms|c - ref| / rms|ref|. At the last dump: per shell the mesh TT power over the realisation's
linear power (my modes, its draws), the curvature R^NR per mode (JOURNAL entry 2) against W R_q alpha_n (scalar draws,
dof 0), the mesh ratio r = Delta[h^TT]/Delta[R^NR] over the realisation's linear ratio, and the lockstep ratio (.tmodes,
.modes) and my own r over 16 eps1 at crossing.
Usage: python3 v1read.py RUNDIR OUTDIR
"""
import glob
import json
import os
import sys

import numpy as np
from scipy.integrate import solve_ivp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vlib  # noqa: E402
import v1lin  # noqa: E402
import figstyle  # noqa: E402

SEED = 20261115


def eps1_at_crossing(k):
    ev = lambda t, y: np.log(k) - y[2] - np.log(v1lin.hubble(y[0], y[1]))  # noqa: E731
    ev.terminal = True
    s = solve_ivp(v1lin.bg_rhs, [0, 20], [v1lin.PHI0, v1lin.PI0, 0.0], events=ev, rtol=1e-12, atol=1e-14)
    if len(s.t_events[0]) == 0:
        s = solve_ivp(v1lin.bg_rhs, [0, -20], [v1lin.PHI0, v1lin.PI0, 0.0], events=ev, rtol=1e-12, atol=1e-14)
    y = s.y_events[0][0]
    return float(v1lin.bg_derived(y[0], y[1])[1])


def main(rundir, out):
    files = sorted(glob.glob(rundir + "/sr.sf.*.dump"))
    times = []
    for f in files:
        with open(f, "rb") as fh:
            fh.seek(64)
            times.append(float(np.frombuffer(fh.read(8), "<f8")[0]))
    d0 = vlib.read_dump(files[0])
    N, L = d0["n"][0], d0["L"]
    shells, ymode = v1lin.reference(times, N, L)
    modes = vlib.hemisphere(64)
    # a mode function is fixed up to a constant phase per shell (interface 4): align my Bunch-Davies phase to the
    # mode files' at t* (|h| and h'/h agree within 1e-6, run E-20261201-212203-22d634c); powers do not depend on it
    tm, sm = vlib.read_modefile(v1lin.TMODE), vlib.read_modefile(v1lin.SMODE)
    for n2, r in shells.items():
        pt = tm[n2][0] / r["h_star"]
        pt /= abs(pt)
        ps = sm[n2][0] / r["R_star"]
        ps /= abs(ps)
        r["h"] = r["h"] * pt
        r["hd"] = r["hd"] * pt
        r["R"] = r["R"] * ps
        r["Rd"] = r["Rd"] * ps
        r["phase_t"], r["phase_s"] = pt, ps
    for n in ymode:
        ymode[n] = ymode[n] * shells[n[0] ** 2 + n[1] ** 2 + n[2] ** 2]["phase_t"]
    n2of = lambda n: n[0] ** 2 + n[1] ** 2 + n[2] ** 2  # noqa: E731
    B = {n: (vlib.beta(SEED, n, 1), vlib.beta(SEED, n, 2)) for n in modes}
    Al = {n: vlib.beta(SEED, n, 0) for n in modes}
    rows = []
    for i, f in enumerate(files):
        d = vlib.read_dump(f)
        T = vlib.tensor_from(d["f"], vlib.GNAMES, sub_delta=True)
        tt = vlib.tt_coeffs(T, L, modes, N)
        num_l = den_l = num_c = den_c = 0.0
        for (cp, cx, _, _), n in zip(tt, modes):
            r = shells[n2of(n)]
            Hh, e1, e2 = v1lin.bg_derived(r["phi"][i], r["pi"][i])
            W = v1lin.window(np.sqrt(n2of(n)), r["lna"][i], Hh, e1, e2)[0]
            yl = ymode[n][i]
            yc = W * r["h"][i]
            for s, c in ((0, cp), (1, cx)):
                num_l += abs(c - yl * B[n][s]) ** 2
                den_l += abs(yl * B[n][s]) ** 2
                num_c += abs(c - yc * B[n][s]) ** 2
                den_c += abs(yc * B[n][s]) ** 2
        rows.append(dict(t=d["time"], e_lattice=float(np.sqrt(num_l / den_l)), e_continuum=float(np.sqrt(num_c / den_c))))
    # last dump: shells
    d = vlib.read_dump(files[-1])
    f = d["f"]
    i = len(files) - 1
    T = vlib.tensor_from(f, vlib.GNAMES, sub_delta=True)
    tt = vlib.tt_coeffs(T, L, modes, N)
    chi_m = float(np.mean(f["chi"]))
    Hb = -float(np.mean(f["K"])) / (3 * float(np.mean(f["alpha"])))
    pib = float(np.mean(f["Pi"]))
    Cchi = vlib.coeffs(f["chi"], L)
    Cphi = vlib.coeffs(f["phi"], L)
    Cg = {g: vlib.coeffs(f[g] - (1.0 if g in ("gxx", "gyy", "gzz") else 0.0), L) for g in vlib.GNAMES}
    per = {}
    rmode = []
    for (cp, cx, _, _), n in zip(tt, modes):
        idx = (n[0] % N, n[1] % N, n[2] % N)
        nh = np.asarray(n, float) / np.linalg.norm(n)
        an = sum((1 if a == b else 2) * nh[a] * nh[b] * Cg[g][idx] for (a, b), g in zip(vlib.COMP, vlib.GNAMES))
        R = Cchi[idx] / (2 * chi_m) + (Hb / pib) * Cphi[idx] + 0.25 * an
        r = shells[n2of(n)]
        Rref = r["R"][i] * Al[n]
        rmode.append(abs(R - Rref) / abs(Rref))
        q = per.setdefault(n2of(n), dict(h=0.0, hl=0.0, hc=0.0, R=0.0, Rl=0.0, m=0))
        q["h"] += 2 * (abs(cp) ** 2 + abs(cx) ** 2)
        q["hl"] += 2 * abs(ymode[n][i]) ** 2 * (abs(B[n][0]) ** 2 + abs(B[n][1]) ** 2)
        q["hc"] += 2 * abs(r["h"][i]) ** 2 * (abs(B[n][0]) ** 2 + abs(B[n][1]) ** 2)
        q["R"] += abs(R) ** 2
        q["Rl"] += abs(Rref) ** 2
        q["m"] += 1
    hdr_t, rows_t = vlib.read_tmodes(files[-1].replace(".dump", ".tmodes"))
    srows = np.loadtxt(files[-1].replace(".dump", ".modes"), comments="#", ndmin=2)
    shell_rows = []
    for n2, q in sorted(per.items()):
        k = np.sqrt(n2)
        rt = rows_t[np.argmin(np.abs(rows_t[:, 0] - n2))]
        rs = srows[np.argmin(np.abs(srows[:, 0] - n2))]
        h_lock = abs(rt[1] + 1j * rt[2])
        R_lock = abs(rs[1] + 1j * rs[2])
        e1c = eps1_at_crossing(k)
        r_mine = 4 * abs(shells[n2]["h"][i]) ** 2 / abs(shells[n2]["R"][i]) ** 2
        shell_rows.append(dict(n2=n2, m=q["m"], mesh_over_lat=q["h"] / q["hl"], mesh_over_cont=q["h"] / q["hc"],
                               R_mesh_over_lin=q["R"] / q["Rl"],
                               r_mesh_over_real=(q["h"] / q["R"]) / (q["hl"] / q["Rl"]),
                               r_mesh=q["h"] / q["R"], r_lock=4 * h_lock ** 2 / R_lock ** 2, r_mine=r_mine,
                               eps1_cross=e1c, r_lock_over_16e1=4 * h_lock ** 2 / R_lock ** 2 / (16 * e1c),
                               r_mine_over_16e1=r_mine / (16 * e1c)))
    res = dict(rows=rows, shells=shell_rows, R_mode_rel_median=float(np.median(rmode)),
               R_mode_rel_max_low=float(max(x for x, n in zip(rmode, modes) if n2of(n) <= 16)),
               lock_columns_checked=dict(tmodes_first=list(rows_t[0][:5]), modes_first=list(srows[0][:5])))
    low = [s for s in shell_rows if s["n2"] <= 16]
    res["summary"] = dict(
        e_lattice_max=max(r["e_lattice"] for r in rows), e_lattice_end=rows[-1]["e_lattice"],
        e_continuum_end=rows[-1]["e_continuum"],
        tt_mesh_over_lat_low=(min(s["mesh_over_lat"] for s in low), max(s["mesh_over_lat"] for s in low)),
        tt_mesh_over_lat_all=(min(s["mesh_over_lat"] for s in shell_rows), max(s["mesh_over_lat"] for s in shell_rows)),
        tt_mesh_over_cont_all=(min(s["mesh_over_cont"] for s in shell_rows), max(s["mesh_over_cont"] for s in shell_rows)),
        R_mesh_over_lin_low=(min(s["R_mesh_over_lin"] for s in low), max(s["R_mesh_over_lin"] for s in low)),
        r_mesh_over_real_low=(min(s["r_mesh_over_real"] for s in low), max(s["r_mesh_over_real"] for s in low)),
        r_lock_over_16e1=(min(s["r_lock_over_16e1"] for s in shell_rows), max(s["r_lock_over_16e1"] for s in shell_rows)),
        r_mine_over_16e1=(min(s["r_mine_over_16e1"] for s in shell_rows), max(s["r_mine_over_16e1"] for s in shell_rows)),
        r_lock_over_mine=(min(s["r_lock"] / s["r_mine"] for s in shell_rows),
                          max(s["r_lock"] / s["r_mine"] for s in shell_rows)))
    with open(os.path.join(out, "v1read.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=float)
    figstyle.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.1))
    ax[0].semilogy([r["t"] for r in rows], [r["e_lattice"] for r in rows], "o-", ms=3, label="lattice ref. y_n")
    ax[0].semilogy([r["t"] for r in rows], [r["e_continuum"] for r in rows], "s-", ms=3, label="continuum W h")
    ax[0].set_xlabel("t")
    ax[0].set_ylabel("e (TT coefficients of gt)")
    ax[0].legend(frameon=False, fontsize=7)
    ax[0].set_title("V1: mesh tensor vs own references", fontsize=9)
    k = [np.sqrt(s["n2"]) for s in shell_rows]
    ax[1].plot(k, [s["mesh_over_lat"] - 1 for s in shell_rows], "o", ms=3, label="TT power / lattice ref.")
    ax[1].plot(k, [s["mesh_over_cont"] - 1 for s in shell_rows], "s", ms=3, label="TT power / continuum ref.")
    ax[1].plot(k, [s["R_mesh_over_lin"] - 1 for s in shell_rows], "^", ms=3, label=r"R$^{NR}$ power / linear")
    ax[1].axhline(0, color="k", lw=0.6)
    ax[1].set_xlabel(r"$k = |n|$")
    ax[1].set_ylabel("ratio - 1 (realisation's draws)")
    ax[1].legend(frameon=False, fontsize=6)
    ax[1].set_title("V1 at t = %.2f" % d["time"], fontsize=9)
    ax[2].plot(k, [s["r_mesh"] / (16 * s["eps1_cross"]) for s in shell_rows], "o", ms=3, label="mesh r")
    ax[2].plot(k, [s["r_lock_over_16e1"] for s in shell_rows], "s", ms=3, label="lockstep r")
    ax[2].plot(k, [s["r_mine_over_16e1"] for s in shell_rows], "x", ms=4, label="own reference r")
    ax[2].set_xlabel(r"$k$")
    ax[2].set_ylabel(r"$r / 16\epsilon_1$(crossing)")
    ax[2].legend(frameon=False, fontsize=7)
    ax[2].set_title("tensor-to-scalar ratio, quadratic deck", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_v1read.png"), dpi=150)
    print(json.dumps(res["summary"], indent=1, default=float))
    print("R per mode: median rel", res["R_mode_rel_median"], "max low", res["R_mode_rel_max_low"])


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
