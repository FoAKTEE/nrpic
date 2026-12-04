#!/usr/bin/env python3
"""Tests of analysis/onepatch_table.py (criteria fixed in m1/JOURNAL.md entry 2 before the run).

    python3 test_onepatch_table.py --out DIR [--workers 16] [--results m1/results/m1_build.json] [--quick]

T1  flat well, exact tail: a flat table, de Sitter noise (H/2 pi)^2 in phi, reflecting wall at x = 1,
    start at the wall, exit at x = 0, mu = 1 (E:future/f8/scripts/onepatch.py flat_survival, flat_moments;
    tail rate pi^2/(4 mu^2)); four tilts nu x (the drift that conditions on staying in the well) combined with the balance heuristic, survival down to 1e-10.
T2  linear spectrum, deterministic: the flat-gauge mode equations of the one-patch package in the TABLE
    model (with the table's V'') from the mode file's data at N* to N_f, against the Mukhanov-Sasaki shell
    factors X_q of m1_build.py, per amplitude (criterion 0.5 per cent in |R|).
T3  linear spectrum, Monte Carlo (P_max = 1e-3, band n_max = 64, sigma = 0.01): variance of delta N of the
    one-patch Langevin system against the band integral of P_R at N_f (criterion 0.5 per cent, continuum
    density of states, full amplitude and amplitude x 0.01); with the lattice density of states against
    the lattice sum (reported).
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))
import onepatch_table as OT  # noqa: E402
import onepatch as F8  # noqa: E402  (Track E, through OT's path)

M1 = os.path.join(HERE, "..", "..", "m1")
sys.path.insert(0, os.path.join(M1, "scripts"))


def t1_flat(out, workers, quick):
    mu, hub = 1.0, 1.0e-5
    dphi = mu*hub/(2*np.sqrt(2)*np.pi)                     # well width (Planck = reduced)
    x = np.linspace(-0.5, 1.5, 21)*dphi/OT.SQ8PI           # flat table in code units
    rows = np.column_stack([x, 0*x, 0*x])
    v0 = 3.0/(8*np.pi)                                     # H = 1
    dn, n_cap = 1e-3, 11.0
    m = int(round(n_cap/dn))
    cs = np.zeros((m, 2, 2))
    cs[:, 0, 0] = (hub/(2*np.pi))**2
    steps = OT.steps_from_cov(cs, dn, direction=-1.0, zrate=np.ones(m))
    steps["ghat"] = np.ones(m)                             # tilt nu = shift of z per sqrt(e-fold)
    steps["n0"] = 0.0
    nus = [0.0, 0.5, 0.8, 1.0]
    n_per = 40000 if quick else 400000
    r = OT.run_batches(None, v0, dphi, 0.0, steps, 0.0, nus, n_per, workers=workers, seed=20261204,
                       chunk=25000, rows=rows, wall=dphi, bridge=True, deterministic_after=False,
                       tilt_fn="flat_well_ground_state")
    t, w = r["N"], r["w"]
    t = np.where(np.isfinite(t), t, np.inf)                # censored at n_cap
    res = dict(mu=mu, dn=dn, n_cap=n_cap, nus=nus, n_per=n_per)
    res["sum_w"] = OT.wmean(w, np.ones_like(w))
    levels = np.arange(0.5, 10.01, 0.5)
    sx = F8.flat_survival(levels, mu, 1.0)
    est = [OT.wmean(w, (t > lv).astype(float)) for lv in levels]
    se_ = np.array([e[1] for e in est])
    es_ = np.array([e[0] for e in est])
    res["survival"] = dict(N=levels.tolist(), exact=sx.tolist(), est=es_.tolist(), se=se_.tolist(),
                           ratio=(es_/sx).tolist(), z=((es_ - sx)/se_).tolist())
    # unbiased batch alone (where it has counts)
    ub = r["nu"] == 0.0
    res["survival_unbiased"] = [float(np.mean(t[ub] > lv)) for lv in levels]
    # tail rate: weighted least squares of ln S on [4, 10]
    sel = (levels >= 4.0)
    a = np.vstack([np.ones(sel.sum()), levels[sel]]).T
    wt = es_[sel]/se_[sel]
    coef, *_ = np.linalg.lstsq(a*wt[:, None], np.log(es_[sel])*wt, rcond=None)
    cov = np.linalg.inv((a*wt[:, None]).T @ (a*wt[:, None]))
    res["tail_rate"] = dict(fit=float(-coef[1]), err=float(np.sqrt(cov[1, 1])), exact=float(np.pi**2/(4*mu**2)),
                            rel=float(-coef[1]/(np.pi**2/(4*mu**2)) - 1))
    me, ve = F8.flat_moments(mu, 1.0)
    res["moments"] = dict(mean_exact=me, var_exact=ve, mean_unbiased=float(np.mean(t[ub])),
                          var_unbiased=float(np.var(t[ub])),
                          se_mean_unbiased=float(np.std(t[ub])/np.sqrt(ub.sum())))
    ok_s = np.all((np.abs(res["survival"]["z"]) <= 3.0) | (np.abs(np.array(res["survival"]["ratio"]) - 1) <= 0.05))
    res["passed"] = dict(survival=bool(ok_s), tail_rate=bool(abs(res["tail_rate"]["rel"]) <= 0.02),
                         sum_w=bool(abs(res["sum_w"][0] - 1) <= 3*res["sum_w"][1]),
                         mean=bool(abs(res["moments"]["mean_unbiased"] - me) <= 3*res["moments"]["se_mean_unbiased"]
                                   or abs(res["moments"]["mean_unbiased"]/me - 1) < 0.01))
    np.savez(os.path.join(out, "t1_flat.npz"), levels=levels, exact=sx, est=es_, se=se_)
    return res


def t2_linear(out, results, inputs):
    res = {}
    allres = json.load(open(results))
    curves = {}
    for tag, case in allres.items():
        c = OT.m1_case(results, tag, inputs)
        bg, ns, nf = c["bg"], case["n_star"], case["n_f"]
        sh = np.load(os.path.join(os.path.dirname(results), "shells_p" + tag + ".npz"))
        n2 = sh["n2"]
        idx = np.unique(np.round(np.exp(np.linspace(0, np.log(n2.size - 1), 36))).astype(int))
        idx = np.concatenate([[0], idx])
        q0, p0 = OT.qp_from_r(bg, ns, sh["R_star"][idx], sh["dR_star"][idx])
        q, _ = OT.flat_gauge_mode(bg, np.sqrt(n2[idx]), ns, q0, p0, [nf], ns)
        rel = np.abs(q[:, 0])/abs(bg.dphidn(nf))/np.abs(sh["X_f"][idx]) - 1.0
        rel = np.array(rel)
        res[tag] = dict(n2=n2[idx].tolist(), rel=rel.tolist(), max_abs_rel=float(np.abs(rel).max()),
                        passed=bool(np.abs(rel).max() <= 5e-3))
        curves[tag] = (np.sqrt(n2[idx]), rel)
        print(f"T2 {tag}: max |R_flat-gauge/X_q - 1| = {np.abs(rel).max():.3e}", flush=True)
    return res, curves


def t3_mc(out, results, inputs, workers, quick):
    tag, nmax = "1e-3", 64
    c = OT.m1_case(results, tag, inputs)
    case, bg = c["case"], c["bg"]
    g = case["gauss"]["256"]
    n_per = 160000 if quick else 1000000
    res = dict(tag=tag, nmax=nmax, n=n_per, var_continuum=g["var_zeta_continuum"], var_lattice_sum=g["var_zeta"])
    samples = {}
    for name, latt, scale in (("continuum", False, 1.0), ("continuum_x0.01", False, 0.01), ("lattice", True, 1.0)):
        st = OT.band_noise(case, bg, nmax, sigma=0.01, lattice=latt, dn=2e-3, scale=scale)
        p0, w0 = bg.state(st["n0"])
        r = OT.run_batches(c["table"], case["code"]["v0"], float(p0), float(w0), st, c["phi_end"], [0.0], n_per,
                           workers=workers, seed={"continuum": 11, "continuum_x0.01": 12, "lattice": 13}[name],
                           chunk=max(n_per//workers, 1000))
        z = r["N"] - c["n_e"]
        ok = np.isfinite(z)
        z = z[ok]/scale
        bs = np.array_split(z, 20)
        var = float(np.var(z))
        se = float(np.std([np.var(b) for b in bs], ddof=1)/np.sqrt(20))
        ref = g["var_zeta"] if latt else g["var_zeta_continuum"]
        cz = z - z.mean()
        res[name] = dict(n_nan=int((~ok).sum()), mean=float(z.mean()), var=var, se_var=se, var_injected=st["var_lin"]/scale**2,
                         ref=ref, var_over_ref=var/ref, se_ratio=se/ref, var_over_injected=var/(st["var_lin"]/scale**2),
                         skew=float(np.mean(cz**3)/var**1.5), window=[st["n0"], st["n_b"]],
                         s1_mean=float(r["S1"].mean()), s1_var=float(r["S1"].var()),
                         corr_zeta_s1=float(np.corrcoef(z, r["S1"][ok])[0, 1]))
        samples[name] = z[:200000]
        print("T3", name, res[name], flush=True)
    res["passed"] = dict(continuum=bool(abs(res["continuum"]["var_over_ref"] - 1) <= 5e-3),
                         continuum_linear=bool(abs(res["continuum_x0.01"]["var_over_ref"] - 1) <= 5e-3))
    return res, samples


def t4_step(out, results, inputs, workers, quick):
    """Linear response of the one-patch system against the injected sigma, as a function of the step and of
    where the kick's covariance is evaluated (amplitude x 0.01, P_max = 1e-3, n_max = 64, continuum): the
    slope b of zeta on the linear height S1 in units of sigma_injected (the correlation is 1 - 1e-8, so b
    has a relative error of about 1e-6)."""
    tag, nmax, scale = "1e-3", 64, 0.01
    c = OT.m1_case(results, tag, inputs)
    case, bg = c["case"], c["bg"]
    n_per = 16000 if quick else 48000
    res = {}
    for kick in ("start", "end"):
        for dn in ((4e-3, 2e-3) if quick else (4e-3, 2e-3, 1e-3, 5e-4)):
            st = OT.band_noise(case, bg, nmax, sigma=0.01, lattice=False, dn=dn, scale=scale, kick_at=kick)
            p0, w0 = bg.state(st["n0"])
            r = OT.run_batches(c["table"], case["code"]["v0"], float(p0), float(w0), st, c["phi_end"], [0.0], n_per,
                               workers=workers, seed=41, chunk=max(n_per//workers, 1000))
            z = r["N"] - c["n_e"]
            s1 = r["S1"]
            b = float(np.cov(z, s1)[0, 1]/np.var(s1, ddof=1)/np.sqrt(st["var_lin"]))
            rho = float(np.corrcoef(z, s1)[0, 1])
            res[f"{kick}_dn{dn:g}"] = dict(kick_at=kick, dn=dn, n=int(z.size), slope_over_sigma_inj=b, b_minus_1=b - 1.0,
                                           pred_start=float(np.exp(-0.5*dn) - 1.0), corr=rho,
                                           b_err=float(np.sqrt(max(1 - rho*rho, 0.0)/z.size)))
            print("T4", kick, dn, res[f"{kick}_dn{dn:g}"], flush=True)
    res["passed"] = dict(start_follows_half_dn=bool(all(abs(v["b_minus_1"] - v["pred_start"]) <= 1.5e-4 for k, v in res.items()
                                                        if k.startswith("start"))),
                         end_unbiased=bool(all(abs(v["b_minus_1"]) <= 1.5e-4 for k, v in res.items()
                                               if k.startswith("end") and v["dn"] <= 2e-3)))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--results", default=os.path.join(M1, "results", "m1_build.json"))
    ap.add_argument("--inputs", default=os.path.join(M1, "inputs"))
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--only", default="t1,t2,t3")
    ap.add_argument("--figure-from", default=None, help="an onepatch_tests.json: draw its figure again, run nothing")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    only = a.only.split(",")
    curves, samples = {}, {}
    if a.figure_from:
        res = json.load(open(a.figure_from))
        curves = {tag: (np.sqrt(np.array(v["n2"])), np.array(v["rel"])) for tag, v in res.get("T2", {}).items()}
        only = []
    if "t1" in only:
        res["T1"] = t1_flat(a.out, a.workers, a.quick)
        print("T1", json.dumps({k: res["T1"][k] for k in ("sum_w", "tail_rate", "moments", "passed")}, default=float))
        print("T1 survival ratio", np.round(res["T1"]["survival"]["ratio"], 4).tolist())
        print("T1 survival z", np.round(res["T1"]["survival"]["z"], 2).tolist(), flush=True)
    if "t2" in only:
        res["T2"], curves = t2_linear(a.out, a.results, a.inputs)
    if "t3" in only:
        res["T3"], samples = t3_mc(a.out, a.results, a.inputs, a.workers, a.quick)
    if "t4" in only:
        res["T4"] = t4_step(a.out, a.results, a.inputs, a.workers, a.quick)
    if not a.figure_from:
        json.dump(res, open(os.path.join(a.out, "onepatch_tests.json" if "t1" in only else "onepatch_tests_" + "_".join(only) + ".json"), "w"),
                  indent=1, default=float)
    # ---- figure
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(11.5, 3.5))
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.15, top=0.92, wspace=0.3)
    if "T1" in res:
        s = res["T1"]["survival"]
        lv = np.array(s["N"])
        axs[0].semilogy(np.linspace(0.05, 10, 300), F8.flat_survival(np.linspace(0.05, 10, 300), 1.0, 1.0), **fs.GUIDE,
                        label="exact (flat well)")
        axs[0].errorbar(lv, s["est"], yerr=3*np.array(s["se"]), fmt="o", ms=3, color=fs.PAL["red"],
                        label="one-patch, 4 tilts (3 s.e.)")
        ub = np.array(res["T1"]["survival_unbiased"])
        axs[0].semilogy(lv[ub > 0], ub[ub > 0], "s", ms=3, mfc="none", color=fs.PAL["blue"], label="untilted batch")
        axs[0].set_xlabel(r"$\mathcal{N}$")
        axs[0].set_ylabel(r"$P(\mathcal{N}_{\rm exit} > \mathcal{N})$")
        axs[0].legend(fontsize=8)
    cols = [fs.PAL["blue"], fs.PAL["red"], fs.PAL["green"], fs.PAL["orange"], "k", "grey"]
    for (tag, (kk, rel)), c in zip(curves.items(), cols):
        axs[1].semilogx(kk, rel, "o-", ms=2.5, lw=0.8, color=c, label=tag)
    axs[1].axhline(5e-3, **fs.GUIDE)
    axs[1].axhline(-5e-3, **fs.GUIDE)
    axs[1].set_ylim(-8e-3, 8e-3)
    axs[1].set_xlabel(r"$|n|$")
    axs[1].set_ylabel(r"$|R|_{\rm flat\ gauge,\ table}/|X_q| - 1$ at $N_f$")
    if curves:
        axs[1].legend(fontsize=8, title=r"$P_{\max}$")
    if "T3" in res:
        names = ["continuum", "continuum_x0.01", "lattice"]
        for i, nm in enumerate(names):
            r = res["T3"][nm]
            axs[2].errorbar(i, r["var_over_ref"], yerr=3*r["se_ratio"], fmt="o", color=fs.PAL["blue"])
            axs[2].plot(i + 0.15, r["var_over_injected"], "s", color=fs.PAL["red"], ms=4)
        axs[2].axhspan(0.995, 1.005, color="grey", alpha=0.2)
        axs[2].axhline(1.0, **fs.THIN)
        axs[2].set_xticks(range(3))
        axs[2].set_xticklabels(["continuum", "continuum\namplitude x0.01", "lattice DOS\n(vs lattice sum)"], fontsize=8)
        axs[2].set_ylabel(r"var($\delta N$)/linear variance")
        axs[2].set_title("circle: late-time band; square: injected", fontsize=8)
    fs.save(fig, os.path.join(a.out, "fig_onepatch_tests"))
    flat = [v for t in res.values() for v in (t.get("passed", {}).values() if isinstance(t.get("passed"), dict)
                                              else [x["passed"] for x in t.values() if isinstance(x, dict) and "passed" in x])]
    print("ALL PASSED" if all(flat) else "SOME FAILED", flat)


if __name__ == "__main__":
    main()
