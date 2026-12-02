"""Track E future/f12: analyses of the release runs with several scalar fields (core-v0.12, processors).

    f12ana.py kicks  OUT --case SPQ --run DIR             M10, M11 (mf_check's cmd_kicks with this package's inputs)
    f12ana.py cross  OUT --case SPQ --run DIR             mesh Q_I against the reference; M12 cross power (cmd_cross)
    f12ana.py step   OUT --case SPQ --run DIR --half DIR  M11 at half the step: lockstep deviation ratio
    f12ana.py spect  OUT --runs D32 D64 --labels 32 64    spectator power per shell (own linear field, expectation with
                                                          sampling error, (H_k/2 pi)^2), chi-R cross-correlation
    f12ana.py twin   OUT --two DIR --one DIR              amended M1 (ii): spectator off against the single-field run
    f12ana.py pair   OUT --p D --m D --z D [--p2 D]       second order: even and odd parts of the delta-N map in the
                                                          spectator's mode scale against the energy-density estimate
    f12ana.py turn   OUT --p D [--m D]                    transfer T_RR, T_RS per shell, mesh against own integration

Track E's own readers and references (mf_check/mfcheck.py, mfref.py; f12ref.py); nothing of core's python/nrpic/.
Decision 0069: every second-order number here is for the first-order kick of the release (option absent); the
first-order formalism does not fix second-order scalar quantities, and the kick option does not run with several
fields.
"""
import argparse
import json
import math
import os
import sys
from types import SimpleNamespace

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, ".."))
INP = os.path.join(PKG, "inputs")
sys.path.insert(0, HERE)
import f12ref as F  # noqa: E402  (puts mf_check on the path)
import mfcheck as MC  # noqa: E402
import mfref as R  # noqa: E402

MC.INP = INP          # mf_check's analyses read this package's cases.json and mode files


def figs():
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    return fs, plt


def cmd_kicks(a):
    MC.cmd_kicks(SimpleNamespace(case=a.case, run=a.run, out=a.out))


def cmd_cross(a):
    MC.cmd_cross(SimpleNamespace(case=a.case, run=a.run, out=a.out))


def lockstep_dev(case, run):
    c = MC.load_case(case)
    n = c["n"]
    recs = [MC.read_modes_record(p, n) for p in MC.modes_files(run)]
    times = [max(h["time"], 1e-12) for h, *_ in recs]
    ref = R.evolve_after(c["M2_code"], c["phi"], c["pi"], c["modes"], times)
    rk = sorted(ref.keys())
    out = []
    for j, (h, U, D, S) in enumerate(recs):
        Ur = ref[rk[j]][3]
        du = max(float(np.max(np.abs(U[q] - Ur[q][0])) / np.max(np.abs(Ur[q][0]))) for q in U)
        dd = max(float(np.max(np.abs(D[q] - Ur[q][1])) / np.max(np.abs(Ur[q][1]))) for q in U)
        out.append(dict(t=h["time"], u=du, du=dd))
    return out


def cmd_step(a):
    full = lockstep_dev(a.case, a.run)
    half = lockstep_dev(a.case, a.half)
    rows = []
    th = {round(r["t"], 6): r for r in half}
    for r in full:
        s = th.get(round(r["t"], 6))
        if s is None or r["t"] < 0.2:
            continue
        rows.append(dict(t=r["t"], u_full=r["u"], u_half=s["u"], ratio_u=r["u"] / s["u"], du_full=r["du"], du_half=s["du"],
                         ratio_du=r["du"] / s["du"]))
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, f"step_{a.case}.json"), "w") as fp:
        json.dump(dict(rows=rows), fp, indent=1)
    for r in rows:
        print(f"t={r['t']:.2f} u {r['u_full']:.2e}/{r['u_half']:.2e} = {r['ratio_u']:.2f}  du ratio {r['ratio_du']:.2f}")
    fs, plt = figs()
    cols = fs.series_colors(4)
    fig, ax = plt.subplots(1, 1, figsize=(4.6, 3.3))
    T = [r["t"] for r in rows]
    ax.semilogy(T, [r["u_full"] for r in rows], "o-", color=cols[0], ms=3, label="$u$, cfl 0.25")
    ax.semilogy(T, [r["u_half"] for r in rows], "s-", color=cols[1], ms=3, label="$u$, cfl 0.125")
    ax.semilogy(T, [r["du_full"] for r in rows], "o--", color=cols[2], ms=3, label="$u'$, cfl 0.25")
    ax.semilogy(T, [r["du_half"] for r in rows], "s--", color=cols[3], ms=3, label="$u'$, cfl 0.125")
    ax.set_xlabel("$t$"); ax.set_ylabel("max over shells, relative to my integration")
    ax.set_title(f"{a.case}: lockstep mode matrices at two steps (M11)", fontsize=8)
    ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, f"fig_step_{a.case}"))


# ------------------------------------------------------------------ spectator spectrum and chi-R cross-correlation
def r_and_chi(path, c, nlist, hdr):
    """Per hemisphere mode: R (comoving curvature, R = H sum Pi Q / P2) and Q_2 (= delta chi + 0 for Pi_b2 = 0)."""
    h, Q, psi = MC.q_from_dump(path, c, nlist, hdr)
    Rm = hdr["H"] * (Q @ hdr["pi_b"]) / float(hdr["pi_b"] @ hdr["pi_b"])
    return h, Rm, Q[:, 1]


def cmd_spect(a):
    from scipy.stats import chi2 as C2
    c = MC.load_case("SPQ")
    nlist = R.hemisphere(c["nmax2"])
    n2 = (nlist * nlist).sum(1)
    k = np.sqrt(n2.astype(float))
    al = R.draws(c["seed"], nlist, 2)
    shells = sorted(set(n2.tolist()))
    out = {}
    for lab, run in zip(a.labels, a.runs):
        ds = MC.dumps(run)
        recs = [MC.read_modes_record(p, 2)[0] for p in MC.modes_files(run)]
        times = [max(h["time"], 1e-12) for h in recs]
        ref = R.evolve_after(c["M2_code"], c["phi"], c["pi"], c["modes"], times)
        rk = sorted(ref.keys())
        lnas = np.array([ref[t][2] for t in rk])
        Hs_ = np.array([R.bg_quantities(c["M2_code"], ref[t][0], ref[t][1])["H"] for t in rk])
        res = dict(M2=[], last={})
        cache = {}

        def at(j):
            if j not in cache:
                h, Rm, X = r_and_chi(ds[j], c, nlist, recs[j])
                phi_r, pi_r, lna_r, Ur = ref[rk[j]]
                b = R.bg_quantities(c["M2_code"], phi_r, pi_r)
                W, _, _ = R.window(k, b["H"], math.exp(lna_r), b["e1"], b["e2"])
                Ua = np.array([Ur[int(x)][0] for x in n2])
                Xr = W * np.einsum("ma,ma->m", Ua[:, 1, :], al)
                Er = W ** 2 * np.sum(np.abs(Ua[:, 1, :]) ** 2, axis=1)          # ensemble <|X_n|^2>
                cache[j] = (h, Rm, X, Xr, Er)
            return cache[j]
        # per shell at N_k + 3 (as SPEC M2)
        for q in shells:
            kq = math.sqrt(q)
            aH = np.exp(lnas) * Hs_
            if aH[-1] < kq:
                continue
            Nk = float(np.interp(math.log(kq), np.log(aH), lnas))
            j = int(np.argmin(np.abs(lnas - (Nk + 3.0))))
            if lnas[j] < Nk + 2.75:
                continue
            h, Rm, X, Xr, Er = at(j)
            m = n2 == q
            Pm = float(np.mean(np.abs(X[m]) ** 2)); Po = float(np.mean(np.abs(Xr[m]) ** 2)); Pe = float(np.mean(Er[m]))
            Hc = float(np.interp(Nk, lnas, Hs_))
            res["M2"].append(dict(n2=int(q), count=int(m.sum()), Nk=Nk, t=h["time"], own_dev=Pm / Po - 1, expect_pull=(Pm - Pe) / (Pe / math.sqrt(m.sum())),
                                  expect_ratio=Pm / Pe, over_Hk2=Pe * kq ** 3 / (2 * math.pi ** 2) / (c["Hs"] * Hc / (2 * math.pi)) ** 2 - 1))
        # last dump: own deviation, expectation chi-square, chi-R correlation chi-square
        j = len(ds) - 1
        h, Rm, X, Xr, Er = at(j)
        rows = []
        for q in shells:
            m = n2 == q
            cnt = int(m.sum())
            Pm = float(np.mean(np.abs(X[m]) ** 2)); Po = float(np.mean(np.abs(Xr[m]) ** 2)); Pe = float(np.mean(Er[m]))
            PR = float(np.mean(np.abs(Rm[m]) ** 2))
            rr = float(np.mean((Rm[m] * np.conj(X[m])).real) / math.sqrt(PR * Pm))
            rows.append(dict(n2=int(q), count=cnt, own_dev=Pm / Po - 1, pull=(Pm - Pe) / (Pe / math.sqrt(cnt)), r_RX=rr, z_RX=rr * math.sqrt(2 * cnt)))
        x2e = float(np.sum([r["pull"] ** 2 for r in rows])); x2c = float(np.sum([r["z_RX"] ** 2 for r in rows]))
        kmax = math.sqrt(c["nmax2"])
        res["last"] = dict(t=h["time"], rows=rows, max_own_dev_low=max(abs(r["own_dev"]) for r in rows if math.sqrt(r["n2"]) <= kmax / 2),
                           max_own_dev_all=max(abs(r["own_dev"]) for r in rows), chi2_expect=x2e, dof=len(rows), p_expect=float(C2.sf(x2e, len(rows))),
                           chi2_RX=x2c, p_RX=float(C2.sf(x2c, len(rows))))
        res["M2_summary"] = dict(judged=len(res["M2"]), max_low=max([abs(r["own_dev"]) for r in res["M2"] if math.sqrt(r["n2"]) <= kmax / 2] or [float("nan")]),
                                 max_all=max([abs(r["own_dev"]) for r in res["M2"]] or [float("nan")]))
        out[lab] = res
        print(lab, "M2", res["M2_summary"], "last", {kk: v for kk, v in res["last"].items() if kk != "rows"}, flush=True)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "spect_SPQ.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    fs, plt = figs()
    cols = fs.series_colors(4)
    fig, axs = plt.subplots(1, 3, figsize=(12.0, 3.4))
    ax = axs[0]
    for i, lab in enumerate(a.labels):
        rr = out[lab]["last"]["rows"]
        ax.semilogy(np.sqrt([r["n2"] for r in rr]), [abs(r["own_dev"]) + 1e-18 for r in rr], "o", color=cols[i], ms=3,
                    label=f"{lab}$^3$, last dump")
        m2 = out[lab]["M2"]
        ax.semilogy(np.sqrt([r["n2"] for r in m2]), [abs(r["own_dev"]) + 1e-18 for r in m2], "x", color=cols[i], ms=4,
                    label=f"{lab}$^3$, at $N_k+3$")
    ax.axhline(1e-3, color="0.5", ls="--", lw=0.7); ax.axhline(5e-3, color="0.5", ls=":", lw=0.7)
    ax.set_xlabel("$|n|$"); ax.set_ylabel(r"$|P_\chi^{\rm mesh}/P_\chi^{\rm own}-1|$")
    ax.set_title("(a) spectator power vs its own linear field", fontsize=8); ax.legend(fontsize=6, frameon=False)
    ax = axs[1]
    lab = a.labels[-1]
    rr = out[lab]["last"]["rows"]
    ax.plot(np.sqrt([r["n2"] for r in rr]), [r["pull"] for r in rr], "o", color=cols[0], ms=3, label=r"$(P^{\rm mesh}-P^{\rm exp})/\sigma_{\rm samp}$")
    ax.axhline(0, color="0.6", lw=0.6); ax.axhline(3, color="0.6", lw=0.6, ls="--"); ax.axhline(-3, color="0.6", lw=0.6, ls="--")
    ax.set_xlabel("$|n|$"); ax.set_title(f"(b) {lab}$^3$: against the expectation, $p$ = {out[lab]['last']['p_expect']:.2f}", fontsize=8)
    ax.legend(fontsize=6, frameon=False)
    ax = axs[2]
    ax.plot(np.sqrt([r["n2"] for r in rr]), [r["r_RX"] for r in rr], "o", color=cols[0], ms=3, label=r"$r(\mathcal{R},\delta\chi)$ per shell")
    ax.plot(np.sqrt([r["n2"] for r in rr]), [3 / math.sqrt(2 * r["count"]) for r in rr], "--", color="0.5", lw=0.7, label=r"$\pm 3/\sqrt{2\,\mathrm{count}}$")
    ax.plot(np.sqrt([r["n2"] for r in rr]), [-3 / math.sqrt(2 * r["count"]) for r in rr], "--", color="0.5", lw=0.7)
    ax.set_xlabel("$|n|$"); ax.set_title(f"(c) {lab}$^3$: curvature-spectator correlation, $p$ = {out[lab]['last']['p_RX']:.2f}", fontsize=8)
    ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_spect_SPQ"))


# ------------------------------------------------------------------ amended M1 (ii): spectator off vs single field
def cmd_twin(a):
    names = ["phi", "Pi", "K", "chi"]
    d2, d1 = MC.dumps(a.two), MC.dumps(a.one)
    rows = []
    for p2, p1 in zip(d2, d1):
        h2, f2 = MC.read_fields(p2, names)
        h1, f1 = MC.read_fields(p1, names)
        assert abs(h2["time"] - h1["time"]) < 1e-9
        rel = {}
        for nm in names:
            pert = f1[nm] - np.mean(f1[nm])
            rel[nm] = float(np.sqrt(np.mean(((f2[nm] - np.mean(f2[nm])) - pert) ** 2)) / max(np.sqrt(np.mean(pert ** 2)), 1e-300))
        rows.append(dict(t=h2["time"], rel=rel, max=max(rel.values())))
        print(f"t={h2['time']:.2f} " + " ".join(f"{k_}={v:.2e}" for k_, v in rel.items()), flush=True)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "twin.json"), "w") as fp:
        json.dump(dict(rows=rows, max=max(r["max"] for r in rows)), fp, indent=1)
    fs, plt = figs()
    cols = fs.series_colors(4)
    fig, ax = plt.subplots(1, 1, figsize=(4.6, 3.3))
    for i, nm in enumerate(names):
        ax.semilogy([r["t"] for r in rows], [max(r["rel"][nm], 1e-18) for r in rows], "o-", color=cols[i], ms=3, label=nm)
    ax.axhline(1e-5, color="0.5", ls="--", lw=0.7, label="amended M1 (ii) bound")
    ax.set_xlabel("$t$"); ax.set_ylabel("rms difference / rms perturbation")
    ax.set_title("two fields (spectator scale 0) vs one field", fontsize=8); ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_twin"))


# ------------------------------------------------------------------ second order: sign pair of the spectator
def zeta_map(f):
    """delta-N map on uniform-phi slices from a geodesic slice: zeta = -(1/2) ln(chi/<chi>) - (H/Pi)(phi - <phi>),
    H = -<K>/3, Pi = <Pi> (box means; zeta = -R in the convention R = H sum Pi Q / P2)."""
    Hb = -float(np.mean(f["K"])) / 3.0
    Pib = float(np.mean(f["Pi"]))
    return -0.5 * np.log(f["chi"] / np.mean(f["chi"])) - (Hb / Pib) * (f["phi"] - np.mean(f["phi"]))


def grad2(f, N):
    """|grad f|^2 with a sixth-order centred first difference on the periodic box (h = 2 pi / N)."""
    h = 2 * math.pi / N
    g = 0.0
    for ax in range(3):
        d = (np.roll(f, -1, ax) - np.roll(f, 1, ax)) * (3 / 4) - (np.roll(f, -2, ax) - np.roll(f, 2, ax)) * (3 / 20) \
            + (np.roll(f, -3, ax) - np.roll(f, 3, ax)) / 60
        g = g + (d / h) ** 2
    return g


def cmd_pair(a):
    """Even part of the delta-N map in the spectator's mode scale. --p is the run at scale s (--s), --m its mirror
    (-s; when absent, the chi -> -chi symmetry of the deck is used: zeta(-s) = zeta(s), odd part 0), --z scale 0,
    --p2 scale 2 s. Every even-part number is divided by s^2 (the value at s = 1 if the part is quadratic)."""
    names = ["phi", "Pi", "chi", "K", "phi2", "Pi2"]
    Dp, Dz = MC.dumps(a.p), MC.dumps(a.z)
    Dm = MC.dumps(a.m) if a.m else Dp
    Dp2 = MC.dumps(a.p2) if a.p2 else None
    sc2 = a.s * a.s          # scale squared (s2 below is the kinetic estimate's rate)
    rows = []
    estE1 = estE2 = None
    tprev = None
    last = None
    for j, (pp, pm, pz) in enumerate(zip(Dp, Dm, Dz)):
        hp, fp_ = MC.read_fields(pp, names)
        _, fm = MC.read_fields(pm, names)
        _, fz = MC.read_fields(pz, names)
        t = hp["time"]
        zp, zm, zz = zeta_map(fp_), zeta_map(fm), zeta_map(fz)
        ze = (0.5 * (zp + zm) - zz) / sc2
        zo = 0.5 * (zp - zm) / a.s
        N = fp_["phi"].shape[0]
        # energy density of the spectator in the run at scale s, divided by s^2: Pi_chi^2/2 + chi |grad chi|^2/2 (gt ~ delta)
        kin = 0.5 * fp_["Pi2"] ** 2 / sc2
        grd = 0.5 * fp_["chi"] * grad2(fp_["phi2"], N) / sc2
        Hb = -float(np.mean(fz["K"])) / 3.0
        rho_b = 3 * Hb ** 2 / (8 * math.pi)
        s1 = (kin + grd - np.mean(kin + grd)) / rho_b * Hb       # d zeta/dt of the estimate (dN = H dt)
        s2 = (kin - np.mean(kin)) / rho_b * Hb
        if estE1 is None:
            estE1, estE2 = np.zeros_like(s1), np.zeros_like(s2)
            prev = (s1, s2)
        else:
            dt = t - tprev
            estE1 = estE1 + 0.5 * dt * (s1 + prev[0])
            estE2 = estE2 + 0.5 * dt * (s2 + prev[1])
            prev = (s1, s2)
        tprev = t
        rz = float(np.sqrt(np.mean(zz ** 2)))
        rec = dict(t=t, rms_zeta=rz, rms_even=float(np.sqrt(np.mean(ze ** 2))), rms_odd=float(np.sqrt(np.mean(zo ** 2))),
                   rms_estE1=float(np.sqrt(np.mean(estE1 ** 2))), rms_estE2=float(np.sqrt(np.mean(estE2 ** 2))),
                   mean_rho_kin=float(np.mean(kin)) / rho_b, mean_rho_grad=float(np.mean(grd)) / rho_b)
        for nm, est in (("E1", estE1), ("E2", estE2), ("G", estE1 - estE2)):
            if np.any(est != 0):
                rec[f"corr_{nm}"] = float(np.corrcoef(ze.ravel(), est.ravel())[0, 1])
                rec[f"slope_{nm}"] = float(np.sum(ze * est) / np.sum(est * est))
        if Dp2 is not None:
            _, f2 = MC.read_fields(Dp2[j], names)
            z2 = zeta_map(f2)
            eraw = sc2 * ze
            pred = zz + 2 * a.s * zo + 4 * eraw
            rec["scale2_residual_over_even"] = float(np.sqrt(np.mean((z2 - pred) ** 2)) / max(np.sqrt(np.mean((4 * eraw) ** 2)), 1e-300))
            rec["even_ratio_2_over_1"] = float(np.sum((z2 - zz - 2 * a.s * zo) * eraw) / max(np.sum(eraw * eraw), 1e-300))
        rows.append(rec)
        last = (ze, zo, zz, estE1, estE2)
        print(f"t={t:.2f} rms zeta {rz:.3e} even {rec['rms_even']:.3e} odd {rec['rms_odd']:.3e} estE1 {rec['rms_estE1']:.3e} "
              f"corrE1 {rec.get('corr_E1', float('nan')):.3f} slopeE1 {rec.get('slope_E1', float('nan')):.3f} "
              f"corrE2 {rec.get('corr_E2', float('nan')):.3f} slopeE2 {rec.get('slope_E2', float('nan')):.3f} "
              + (f"scale2 res {rec['scale2_residual_over_even']:.2e} ratio {rec['even_ratio_2_over_1']:.4f}" if Dp2 else ""), flush=True)
    # band-limited relation at the last dump (Fourier coefficients, |n| bands): separate-universe estimates apply to
    # the long-wavelength part of the even field; E2 kinetic, G = E1 - E2 gradient part
    bands = []
    m = 15
    r_ = np.arange(-m, m + 1)
    g_ = np.stack(np.meshgrid(r_, r_, r_, indexing="ij"), -1).reshape(-1, 3)
    n2_ = (g_ * g_).sum(1)
    hemi = (g_[:, 0] > 0) | ((g_[:, 0] == 0) & (g_[:, 1] > 0)) | ((g_[:, 0] == 0) & (g_[:, 1] == 0) & (g_[:, 2] > 0))
    nl = g_[hemi & (n2_ > 0)]
    nn = np.sqrt((nl * nl).sum(1))
    ce = R.coeffs(last[0], nl)
    for nm, est in (("E1", last[3]), ("E2", last[4]), ("G", last[3] - last[4])):
        cx = R.coeffs(est, nl)
        for lo, hi in ((0, 4), (4, 8), (8, 16)):
            sel = (nn > lo) & (nn <= hi)
            x, y = cx[sel], ce[sel]
            bands.append(dict(est=nm, band=[lo, hi], count=int(sel.sum()),
                              corr=float(np.real(np.vdot(x, y)) / math.sqrt(np.real(np.vdot(x, x)) * np.real(np.vdot(y, y)))),
                              slope=float(np.real(np.vdot(x, y)) / np.real(np.vdot(x, x)))))
    for b in bands:
        print(f"band {b['band']} {b['est']}: corr {b['corr']:+.3f} slope {b['slope']:+.3f} ({b['count']} modes)", flush=True)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, f"pair_{a.label}_bands.json"), "w") as fp:
        json.dump(bands, fp, indent=1)
    np.savez(os.path.join(a.out, f"pair_{a.label}_last.npz"), even=last[0], zeta=last[2], estE1=last[3], estE2=last[4],
             t=rows[-1]["t"], s=a.s)
    with open(os.path.join(a.out, f"pair_{a.label}.json"), "w") as fp:
        json.dump(dict(label=a.label, scale=a.s, rows=rows, caveat="decision 0069: first-order kick (release, option absent); second-order "
                       "scalar quantities depend on the second-order completion of the kicks"), fp, indent=1)
    fs, plt = figs()
    cols = fs.series_colors(5)
    fig, axs = plt.subplots(1, 3, figsize=(12.0, 3.4))
    ax = axs[0]
    T = [r["t"] for r in rows]
    ax.semilogy(T, [r["rms_zeta"] for r in rows], "-", color="k", lw=0.9, label=r"rms $\zeta$ (spectator off)")
    ax.semilogy(T, [max(r["rms_even"], 1e-30) for r in rows], "o-", color=cols[0], ms=3, label=r"rms even part in $s_2$")
    ax.semilogy(T, [max(r["rms_odd"], 1e-30) for r in rows], "s-", color=cols[1], ms=3, label=r"rms odd part in $s_2$")
    ax.semilogy(T, [max(r["rms_estE1"], 1e-30) for r in rows], "--", color=cols[2], label=r"estimate $\int dN\,\delta\rho_\chi/\bar\rho$")
    ax.semilogy(T, [max(r["rms_estE2"], 1e-30) for r in rows], ":", color=cols[3], label="estimate, kinetic part only")
    ax.set_xlabel("$t$"); ax.set_title(f"(a) SPQ{a.label}: second order of the spectator in $\\zeta$", fontsize=8)
    ax.legend(fontsize=5.5, frameon=False)
    ax = axs[1]
    ze, zo, zz, e1, e2 = last
    sel = np.random.default_rng(1).choice(ze.size, size=min(4000, ze.size), replace=False)
    ax.plot(e1.ravel()[sel], ze.ravel()[sel], ".", color=cols[0], ms=1.5, alpha=0.5, label="cells (E1)")
    ax.plot(e2.ravel()[sel], ze.ravel()[sel], ".", color=cols[3], ms=1.5, alpha=0.5, label="cells (E2)")
    lim = float(np.max(np.abs(e1)))
    ax.plot([-lim, lim], [-lim, lim], "-", color="0.5", lw=0.7, label="equality")
    ax.set_xlabel("estimate"); ax.set_ylabel(r"measured even part of $\zeta$")
    ax.set_title(f"(b) cells at $t$ = {T[-1]:.2f}", fontsize=8); ax.legend(fontsize=6, frameon=False)
    ax = axs[2]
    i0 = ze.shape[2] // 2
    im = ax.imshow(ze[:, :, i0].T, origin="lower", cmap="RdBu_r")
    fig.colorbar(im, ax=ax, fraction=0.046)
    ax.set_title(r"(c) even part of $\zeta$, slice $z$ = mid", fontsize=8)
    ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, f"fig_pair_{a.label}"))


def cmd_cmp(a):
    """Compare the even parts (per unit s^2) of two pair analyses (`pair_<label>_last.npz`), possibly on different
    meshes, through their Fourier coefficients at the wave vectors |n_i| <= 15 (cell-centred phases): rms ratio and
    correlation over the coefficients, also per band of |n|."""
    A = np.load(a.a); B = np.load(a.b)
    m = 15
    r = np.arange(-m, m + 1)
    g = np.stack(np.meshgrid(r, r, r, indexing="ij"), -1).reshape(-1, 3)
    n2 = (g * g).sum(1)
    hemi = (g[:, 0] > 0) | ((g[:, 0] == 0) & (g[:, 1] > 0)) | ((g[:, 0] == 0) & (g[:, 1] == 0) & (g[:, 2] > 0))
    nl = g[hemi & (n2 > 0)]
    nn = np.sqrt((nl * nl).sum(1))
    out = {"a": a.a, "b": a.b, "t_a": float(A["t"]), "t_b": float(B["t"]), "bands": []}
    for key in ("even", "estE2"):
        ca = R.coeffs(A[key], nl); cb = R.coeffs(B[key], nl)
        corr = float(np.real(np.vdot(ca, cb)) / math.sqrt(np.real(np.vdot(ca, ca)) * np.real(np.vdot(cb, cb))))
        out[key] = dict(corr=corr, rms_ratio_b_over_a=float(math.sqrt(np.real(np.vdot(cb, cb)) / np.real(np.vdot(ca, ca)))),
                        rel_diff=float(math.sqrt(np.real(np.vdot(cb - ca, cb - ca)) / np.real(np.vdot(ca, ca)))))
        for lo, hi in ((0, 4), (4, 8), (8, 12), (12, 16)):
            sel = (nn > lo) & (nn <= hi)
            if sel.sum() == 0:
                continue
            x, y = ca[sel], cb[sel]
            out["bands"].append(dict(field=key, band=[lo, hi], count=int(sel.sum()),
                                     corr=float(np.real(np.vdot(x, y)) / math.sqrt(np.real(np.vdot(x, x)) * np.real(np.vdot(y, y)))),
                                     rms_ratio_b_over_a=float(math.sqrt(np.real(np.vdot(y, y)) / np.real(np.vdot(x, x))))))
    print(json.dumps(out, indent=1))
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, f"cmp_{a.label}.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    fs, plt = figs()
    cols = fs.series_colors(3)
    fig, ax = plt.subplots(1, 1, figsize=(4.6, 3.3))
    ca = R.coeffs(A["even"], nl); cb = R.coeffs(B["even"], nl)
    ax.loglog(np.abs(ca) + 1e-40, np.abs(cb) + 1e-40, ".", color=cols[0], ms=1.5, alpha=0.5)
    lim = [max(1e-40, float(np.min(np.abs(ca)[np.abs(ca) > 0]))), float(np.max(np.abs(ca)))]
    ax.plot(lim, lim, "-", color="0.5", lw=0.7)
    ax.set_xlabel(f"|even coefficient| ({os.path.basename(os.path.dirname(a.a))})")
    ax.set_ylabel("|even coefficient| (b)")
    ax.set_title(f"{a.label}: even part per unit $s^2$, corr {out['even']['corr']:.3f}", fontsize=8)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, f"fig_cmp_{a.label}"))


def cmd_regress(a):
    """Two-variable fit of the even part (per unit s^2) on the kinetic estimate E2 and the gradient estimate G = E1 - E2:
    even = a E2 + b G, on all cells and on the Fourier band |n| <= 4 (real and imaginary parts stacked)."""
    A = np.load(a.a)
    ev, e2 = A["even"], A["estE2"]
    g = A["estE1"] - A["estE2"]
    out = {"npz": a.a}

    def fit(y, X):
        coef, res, rk, sv = np.linalg.lstsq(X, y, rcond=None)
        r2 = 1 - float(np.sum((y - X @ coef) ** 2) / np.sum((y - y.mean()) ** 2))
        return coef.tolist(), r2
    X = np.vstack([e2.ravel() - e2.mean(), g.ravel() - g.mean()]).T
    out["cells"] = dict(zip(("a_E2", "b_G"), fit(ev.ravel() - ev.mean(), X)[0]), R2=fit(ev.ravel() - ev.mean(), X)[1])
    m = 15
    r_ = np.arange(-m, m + 1)
    g_ = np.stack(np.meshgrid(r_, r_, r_, indexing="ij"), -1).reshape(-1, 3)
    n2_ = (g_ * g_).sum(1)
    hemi = (g_[:, 0] > 0) | ((g_[:, 0] == 0) & (g_[:, 1] > 0)) | ((g_[:, 0] == 0) & (g_[:, 1] == 0) & (g_[:, 2] > 0))
    nl = g_[hemi & (n2_ > 0)]
    nn = np.sqrt((nl * nl).sum(1))
    ce, c2, cg = R.coeffs(ev, nl), R.coeffs(e2, nl), R.coeffs(g, nl)
    for lo, hi in ((0, 4), (4, 8), (8, 16)):
        sel = (nn > lo) & (nn <= hi)
        y = np.concatenate([ce[sel].real, ce[sel].imag])
        Xb = np.vstack([np.concatenate([c2[sel].real, c2[sel].imag]), np.concatenate([cg[sel].real, cg[sel].imag])]).T
        coef, r2 = fit(y, Xb)
        out[f"band_{lo}_{hi}"] = dict(a_E2=coef[0], b_G=coef[1], R2=r2, count=int(sel.sum()))
    print(json.dumps(out, indent=1))
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, f"regress_{a.label}.json"), "w") as fp:
        json.dump(out, fp, indent=1)


# ------------------------------------------------------------------ the turn: transfer per shell
def mesh_RS(path, c, nlist, hdr):
    h, Q, psi = MC.q_from_dump(path, c, nlist, hdr)
    pi = hdr["pi_b"]; H = hdr["H"]
    P2 = float(pi @ pi)
    Rm = H * (Q @ pi) / P2
    Sm = (pi[0] * Q[:, 1] - pi[1] * Q[:, 0]) / math.sqrt(P2)
    return h, Rm, Sm


def cmd_turn(a):
    from scipy.stats import chi2 as C2  # noqa: F401
    c = MC.load_case("TQ")
    M2 = np.array(c["M2_code"])
    nlist = R.hemisphere(c["nmax2"])
    n2 = (nlist * nlist).sum(1)
    k = np.sqrt(n2.astype(float))
    al = R.draws(c["seed"], nlist, 2)
    shells = sorted(set(n2.tolist()))
    ds = MC.dumps(a.p)
    recs = [MC.read_modes_record(p, 2)[0] for p in MC.modes_files(a.p)]
    lnas = np.array([h["lna"] for h in recs])
    j1 = int(np.argmin(np.abs(lnas - a.N1)))
    j2 = len(ds) - 1
    # my own integration in e-folds at the code's ln a of the two dumps
    ev, mod = F.evolve_N(M2, np.array(c["phi"]), np.array(c["pi"]), c["modes"], [lnas[j1], lnas[j2]])
    Ns = sorted(ev)
    h1, R1, S1 = mesh_RS(ds[j1], c, nlist, recs[j1])
    h2, R2, S2 = mesh_RS(ds[j2], c, nlist, recs[j2])
    rows = []
    rng = np.random.default_rng(7)
    for q in shells:
        m = np.where(n2 == q)[0]
        A = np.vstack([R1[m], S1[m]]).T
        sol, res_, _, _ = np.linalg.lstsq(A, R2[m], rcond=None)
        resid = float(np.linalg.norm(A @ sol - R2[m]) / np.linalg.norm(R2[m]))
        # reference transfer from my mode matrices (window W = 1 for every shell at both times: all crossed)
        p1, pi1, H1, U1 = ev[Ns[0]]
        p2, pi2, H2, U2 = ev[Ns[1]]
        r1, s1 = F.RS_of(U1[q][0], p1, pi1, H1)
        r2, _ = F.RS_of(U2[q][0], p2, pi2, H2)
        # the mesh carries W(N) times the modes: the fitted ratio is T W(N2)/W(N1) (W(N1) = 1 - 2e-4 at the top shell)
        kq = math.sqrt(q)
        b1 = R.bg_quantities(M2, p1, pi1); b2 = R.bg_quantities(M2, p2, pi2)
        W1 = float(R.window(np.array([kq]), H1, math.exp(Ns[0]), b1["e1"], b1["e2"])[0][0])
        W2 = float(R.window(np.array([kq]), H2, math.exp(Ns[1]), b2["e1"], b2["e2"])[0][0])
        Tref = F.transfer(r1, s1, r2) * (W2 / W1)
        r1, s1, r2 = r1 * W1, s1 * W1, r2 * W2
        # entropy share of the shell's final power: realisation (mesh) and expectation with its sampling error
        f_mesh = float(np.mean(np.abs(sol[1] * S1[m]) ** 2) / np.mean(np.abs(R2[m]) ** 2))
        f_exp = float(abs(Tref[1]) ** 2 * np.sum(np.abs(s1) ** 2) / np.sum(np.abs(r2) ** 2))
        z = (rng.standard_normal((2000, len(m), 2)) + 1j * rng.standard_normal((2000, len(m), 2))) / math.sqrt(2)
        Ssim = z @ s1; Rsim = z @ r2
        fs_ = np.mean(np.abs(Tref[1] * Ssim) ** 2, axis=1) / np.mean(np.abs(Rsim) ** 2, axis=1)
        rows.append(dict(n2=int(q), count=int(len(m)), T_RR_mesh=[sol[0].real, sol[0].imag], T_RS_mesh=[sol[1].real, sol[1].imag],
                         T_RR_ref=[Tref[0].real, Tref[0].imag], T_RS_ref=[Tref[1].real, Tref[1].imag],
                         dev_T_RS=float(abs(sol[1] - Tref[1]) / abs(Tref[1])), dev_T_RR=float(abs(sol[0] - Tref[0]) / abs(Tref[0])),
                         fit_residual=resid, f_entropy_mesh=f_mesh, f_entropy_exp=f_exp, f_entropy_sd=float(np.std(fs_))))
    out = dict(t1=h1["time"], N1=float(lnas[j1]), t2=h2["time"], N2=float(lnas[j2]), rows=rows,
               max_dev_T_RS=max(r["dev_T_RS"] for r in rows), max_dev_T_RS_n2le9=max(r["dev_T_RS"] for r in rows if r["n2"] <= 9),
               max_fit_residual=max(r["fit_residual"] for r in rows))
    print({kk: v for kk, v in out.items() if kk != "rows"}, flush=True)
    for r in rows[:6] + rows[-3:]:
        print(r["n2"], "T_RS mesh %.5f%+.1ei ref %.5f%+.1ei dev %.2e  T_RR mesh %.4f ref %.4f  f_S mesh %.3f exp %.3f +- %.3f"
              % (r["T_RS_mesh"][0], r["T_RS_mesh"][1], r["T_RS_ref"][0], r["T_RS_ref"][1], r["dev_T_RS"], r["T_RR_mesh"][0], r["T_RR_ref"][0],
                 r["f_entropy_mesh"], r["f_entropy_exp"], r["f_entropy_sd"]), flush=True)
    # the overall sign pair: size of the even part of the linear estimator (second order; decision 0069)
    if a.m:
        dsm = MC.dumps(a.m)
        recm = [MC.read_modes_record(p, 2)[0] for p in MC.modes_files(a.m)]
        ev2 = []
        for j in range(len(ds)):
            _, Rp, _ = mesh_RS(ds[j], c, nlist, recs[j])
            _, Rmm, _ = mesh_RS(dsm[j], c, nlist, recm[j])
            fpp = MC.read_fields(ds[j], ["phi", "Pi", "chi", "K"])[1]
            fmm = MC.read_fields(dsm[j], ["phi", "Pi", "chi", "K"])[1]
            zp, zm = zeta_map(fpp), zeta_map(fmm)
            ev2.append(dict(t=recs[j]["time"], N=float(lnas[j]), rms_even_R_modes=float(np.sqrt(np.mean(np.abs(0.5 * (Rp + Rmm)) ** 2))),
                            rms_odd_R_modes=float(np.sqrt(np.mean(np.abs(0.5 * (Rp - Rmm)) ** 2))),
                            rms_even_zeta_cells=float(np.sqrt(np.mean((0.5 * (zp + zm)) ** 2))),
                            rms_odd_zeta_cells=float(np.sqrt(np.mean((0.5 * (zp - zm)) ** 2)))))
        out["sign_pair"] = ev2
        out["caveat"] = "decision 0069: second-order scalar quantities depend on the second-order completion of the kicks; first-order kick here"
        for r in ev2[::4] + [ev2[-1]]:
            print("pair t=%.2f N=%.2f even/odd modes %.2e cells %.2e" % (r["t"], r["N"], r["rms_even_R_modes"] / r["rms_odd_R_modes"],
                                                                     r["rms_even_zeta_cells"] / r["rms_odd_zeta_cells"]), flush=True)
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "turn_TQ.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    fs, plt = figs()
    cols = fs.series_colors(5)
    ncol = 3 if a.m else 2
    fig, axs = plt.subplots(1, ncol, figsize=(4.0 * ncol, 3.4))
    ax = axs[0]
    x = np.sqrt([r["n2"] for r in rows])
    ax.plot(x, [r["T_RS_ref"][0] for r in rows], "-", color="k", lw=0.9, label="own integration (Re)")
    ax.plot(x, [r["T_RS_mesh"][0] for r in rows], "o", color=cols[0], ms=3, label="mesh, fit over the shell (Re)")
    ax.plot(x, [r["T_RR_ref"][0] for r in rows], "--", color="0.4", lw=0.8, label=r"$T_{\mathcal{RR}}$ own")
    ax.plot(x, [r["T_RR_mesh"][0] for r in rows], "s", color=cols[1], ms=3, mfc="none", label=r"$T_{\mathcal{RR}}$ mesh")
    ax.set_xlabel("$|n|$"); ax.set_ylabel("transfer coefficient")
    ax.set_title(f"(a) TQ: $N={out['N1']:.2f}\\to{out['N2']:.2f}$, $T_{{\\mathcal{{RS}}}}$ and $T_{{\\mathcal{{RR}}}}$", fontsize=8)
    ax.legend(fontsize=6, frameon=False)
    ax = axs[1]
    ax.errorbar(x, [r["f_entropy_exp"] for r in rows], yerr=[r["f_entropy_sd"] for r in rows], fmt="none", ecolor=cols[3], elinewidth=0.8, capsize=1.5,
                label="expectation $\\pm$ sampling sd")
    ax.plot(x, [r["f_entropy_mesh"] for r in rows], "o", color=cols[0], ms=3, label="this realisation (mesh)")
    ax.set_xlabel("$|n|$"); ax.set_ylabel(r"share of final $P_\mathcal{R}$ from $\mathcal{S}(N_1)$")
    ax.set_title("(b) entropy share of the final curvature power", fontsize=8)
    ax.legend(fontsize=6, frameon=False)
    if a.m:
        ax = axs[2]
        ev2 = out["sign_pair"]
        ax.semilogy([r["N"] for r in ev2], [r["rms_even_R_modes"] / r["rms_odd_R_modes"] for r in ev2], "o-", color=cols[0], ms=3,
                    label=r"modes $|n|^2\leq 36$: even/odd of $\mathcal{R}$")
        ax.semilogy([r["N"] for r in ev2], [r["rms_even_zeta_cells"] / r["rms_odd_zeta_cells"] for r in ev2], "s-", color=cols[1], ms=3,
                    label=r"cells: even/odd of $\zeta$ map")
        ax.set_xlabel(r"$N-N_*$"); ax.set_title("(c) overall sign pair (second order; decision 0069)", fontsize=8)
        ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(a.out, "fig_turn_TQ"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd")
    ap.add_argument("out")
    ap.add_argument("--case", default="SPQ")
    ap.add_argument("--run")
    ap.add_argument("--half")
    ap.add_argument("--runs", nargs="+")
    ap.add_argument("--labels", nargs="+")
    ap.add_argument("--two"); ap.add_argument("--one")
    ap.add_argument("--p"); ap.add_argument("--m"); ap.add_argument("--z"); ap.add_argument("--p2")
    ap.add_argument("--label", default="32")
    ap.add_argument("--s", type=float, default=1.0)
    ap.add_argument("--a"); ap.add_argument("--b")
    ap.add_argument("--N1", type=float, default=2.75)
    a = ap.parse_args()
    {"kicks": cmd_kicks, "cross": cmd_cross, "step": cmd_step, "spect": cmd_spect, "twin": cmd_twin, "pair": cmd_pair,
     "turn": cmd_turn, "cmp": cmd_cmp, "regress": cmd_regress}[a.cmd](a)


if __name__ == "__main__":
    main()
