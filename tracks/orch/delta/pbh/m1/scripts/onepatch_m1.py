#!/usr/bin/env python3
"""The one-patch stochastic delta-N reference of model M1 per amplitude and band (DESIGN B8, B9), and the
nu_c of the compaction criteria with the measured local map (m1/JOURNAL.md entries 2 and 4).

    python3 onepatch_m1.py OUT [--amps ...] [--bands 32,64] [--n 400000] [--workers 16]
                           [--results ../results/m1_build.json]

Per case: sigma = 0.01, lattice density of states, tilts nu = 0, 2, 4, 6, 8 combined with the balance
heuristic (analysis/onepatch_table.py); end surface phi_bg(N* + 12). Written: OUT/onepatch_m1.json,
OUT/samples_<tag>_n<nmax>.npz (thinned), figures."""
import argparse
import json
import os
import sys

import numpy as np
from scipy.special import erfc, erfcinv

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "..", "analysis"))
import onepatch_table as OT  # noqa: E402
import m1_gauss as G  # noqa: E402

NUS = [0.0, 2.0, 4.0, 6.0, 8.0]
KICK_AT = "end"      # see analysis/onepatch_table.band_noise; "start" reproduces run orch-20261204-141837-ee45900
LAM = 0.5          # growing exponent of the stage after USR: zeta = -(1/LAM) ln(1 - LAM zeta_G)  (P-M1-7)


def fmap(zg):
    return -np.log1p(-LAM*np.asarray(zg, float))/LAM


def fmap_d(zg):
    return 1.0/(1.0 - LAM*np.asarray(zg, float))


def finv(z):
    return -np.expm1(-LAM*np.asarray(z, float))/LAM


def map_mean(sig):
    """Mean of -(1/LAM) ln(1 - LAM g), g ~ N(0, sig^2), to sig^6: LAM s^2/2 + 3 LAM^3 s^4/4 + 5 LAM^5 s^6/2."""
    return LAM*sig**2/2 + 3*LAM**3*sig**4/4 + 5*LAM**5*sig**6/2


def q_of(nu):
    return 0.5*erfc(np.asarray(nu, float)/np.sqrt(2.0))


def nu_of(p):
    return np.sqrt(2.0)*erfcinv(2.0*np.clip(p, 1e-300, 1.0))


def one_case(results, inputs, tag, nmax, n_per, workers, out):
    c = OT.m1_case(results, tag, inputs)
    case, bg = c["case"], c["bg"]
    st = OT.band_noise(case, bg, nmax, sigma=0.01, lattice=True, dn=2e-3, kick_at=KICK_AT)
    p0, w0 = bg.state(st["n0"])
    r = OT.run_batches(c["table"], case["code"]["v0"], float(p0), float(w0), st, c["phi_end"], NUS, n_per,
                       workers=workers, seed=int(1000*float(tag)*1e3) + nmax, chunk=max(n_per*len(NUS)//(2*workers), 1000))
    z = r["N"] - c["n_e"]
    w, s1 = r["w"], r["S1"]
    trapped = ~np.isfinite(z)
    zz = np.where(trapped, np.inf, z)
    fin = ~trapped
    sig_inj = np.sqrt(st["var_lin"])
    g = case["gauss"][str(4*nmax)]
    sig_lat = np.sqrt(g["var_zeta"])
    res = dict(tag=tag, nmax=nmax, n_per=n_per, nus=NUS, kick_at=KICK_AT, window=[st["n0"], st["n_b"]], n_e=c["n_e"],
               sigma_injected=float(sig_inj), sigma_lattice_sum=float(sig_lat),
               sum_w=OT.wmean(w, np.ones_like(w)), p_trapped=OT.wmean(w, trapped.astype(float)),
               n_trapped=int(trapped.sum()))
    mean = float(np.sum(w[fin]*z[fin])/z.size)
    var = float(np.sum(w[fin]*(z[fin] - mean)**2)/z.size)
    m3 = float(np.sum(w[fin]*(z[fin] - mean)**3)/z.size)
    ub = (r["nu"] == 0.0) & fin
    res.update(mean=mean, var=var, skew=m3/var**1.5, var_over_injected=var/sig_inj**2,
               var_over_lattice_sum=var/sig_lat**2, mean_unbiased=float(z[ub].mean()),
               var_unbiased=float(z[ub].var()), se_var_unbiased=float(z[ub].var()*np.sqrt(2.0/ub.sum())),
               skew_unbiased=float(np.mean((z[ub] - z[ub].mean())**3)/z[ub].var()**1.5),
               pred_mean=float(map_mean(sig_inj)), pred_skew=float(3*LAM*sig_inj))
    # tails in units of the injected linear sigma, zeta measured from its mean
    xs = np.arange(1.0, 10.01, 0.5)
    tail = []
    for x in xs:
        p, se = OT.wmean(w, (zz - mean > x*sig_inj).astype(float))
        zg = finv(x*sig_inj + map_mean(sig_inj))               # the map's zeta_G for this zeta (mean of the map removed)
        tail.append(dict(x=float(x), p=p, se=se, gauss=float(q_of(x)), ratio=p/float(q_of(x)),
                         nu_eff=float(nu_of(p)) if p > 0 else None,
                         map_pred=float(q_of(zg/sig_inj)) if LAM*(x*sig_inj + map_mean(sig_inj)) < 50 else None))
    res["tail"] = tail
    # the map: conditional quantiles of zeta in bins of the linear height S1
    edges = np.arange(-3.0, 11.01, 0.5)
    mp = []
    for a, b in zip(edges[:-1], edges[1:]):
        sel = (s1 >= a) & (s1 < b)
        if sel.sum() < 200:
            continue
        ws, zs = w[sel], zz[sel]
        f_ = np.isfinite(zs)
        if f_.sum() < 100:
            continue
        q16, q50, q84 = OT.wquantile(zs[f_], ws[f_], [0.16, 0.5, 0.84])
        s1m = float(np.sum(ws*s1[sel])/np.sum(ws))
        pred = float(fmap(s1m*sig_inj))
        mp.append(dict(s1=s1m, n=int(sel.sum()), q16=float(q16), q50=float(q50), q84=float(q84), pred=pred,
                       rel=float(q50/pred - 1) if abs(pred) > 1e-12 else None,
                       trapped_frac=float(np.sum(ws[~f_])/np.sum(ws))))
    res["map"] = mp
    hi = [m for m in mp if 1.0 <= m["s1"] <= 8.0]
    res["map_max_abs_rel_1_to_8"] = float(max(abs(m["rel"]) for m in hi)) if hi else None
    keep = np.random.default_rng(1).choice(z.size, size=min(z.size, 200000), replace=False)
    np.savez_compressed(os.path.join(out, f"samples_{tag}_n{nmax}.npz"), zeta=zz[keep], w=w[keep], s1=s1[keep],
                        nu=r["nu"][keep])
    print(f"{tag} n_max {nmax}: sigma_inj {sig_inj:.5f} (lattice sum {sig_lat:.5f}); var/inj {res['var_over_injected']:.4f}"
          f" skew {res['skew']:.4f} (pred {res['pred_skew']:.4f}); sum w {res['sum_w'][0]:.4f}+-{res['sum_w'][1]:.4f};"
          f" trapped {res['p_trapped'][0]:.2e}; map max rel {res['map_max_abs_rel_1_to_8']}", flush=True)
    for t in tail[::2]:
        print(f"    x = {t['x']:4.1f}: P = {t['p']:.3e} +- {t['se']:.1e}  Gauss {t['gauss']:.3e}  map {t['map_pred']}", flush=True)
    return res


def nu_c_with_map(results, tags):
    """nu_c of the criteria on the Gaussian mean profile, with and without the local map."""
    allres = json.load(open(results))
    rdir = os.path.dirname(results)
    out = {}
    rgrid = np.linspace(0.004, np.pi, 1600)
    for tag in tags:
        case = allres[tag]
        sh = np.load(os.path.join(rdir, f"shells_p{tag}.npz"))
        x2 = np.abs(sh["X_f"])**2
        out[tag] = {}
        for nn, nmax in ((128, 32), (256, 64)):
            sel = sh["n2"] <= nmax*nmax
            band = G.Band(sh["n2"][sel], sh["mult"][sel], x2[sel])
            r0 = case["gauss"][str(nn)]["r0_bar"]
            ga = G.nu_c_profile(band, r0, rgrid)
            mp = G.nu_c_profile(band, r0, rgrid, fmap=(fmap, fmap_d))
            out[tag][str(nn)] = dict(gauss=ga, map=mp)
            print(f"nu_c {tag} n_max {nmax}: Gaussian avg {ga.get('nu_c_avg')} shell(q) {ga.get('nu_c_shellq')} "
                  f"shell(0.587) {ga.get('nu_c_shell')} | with map avg {mp.get('nu_c_avg')} shell(q) "
                  f"{mp.get('nu_c_shellq')} shell(0.587) {mp.get('nu_c_shell')}", flush=True)
    return out


def figures(res, out):
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    cols = [fs.PAL["blue"], fs.PAL["red"], fs.PAL["green"], fs.PAL["orange"], "k", "grey"]
    fig, axs = plt.subplots(1, 3, figsize=(11.5, 3.6))
    fig.subplots_adjust(left=0.07, right=0.98, bottom=0.15, top=0.92, wspace=0.3)
    xs = np.linspace(1, 10, 200)
    axs[0].semilogy(xs, q_of(xs), **fs.GUIDE, label="Gaussian")
    tags = sorted({r["tag"] for r in res.values()}, key=float)
    for tag, c in zip(tags, cols):
        for nmax, mk in ((32, "s"), (64, "o")):
            r = res.get(f"{tag}_n{nmax}")
            if r is None:
                continue
            t = [u for u in r["tail"] if u["p"] > 0]
            axs[0].errorbar([u["x"] for u in t], [u["p"] for u in t], yerr=[3*u["se"] for u in t], fmt=mk, ms=3,
                            mfc="none" if nmax == 32 else c, color=c, lw=0.8, label=f"{tag}" if nmax == 64 else None)
            if nmax == 64:
                tp = [u for u in r["tail"] if u["map_pred"]]
                axs[0].semilogy([u["x"] for u in tp], [u["map_pred"] for u in tp], color=c, lw=0.9)
            m = r["map"]
            zg = np.array([u["s1"] for u in m])*r["sigma_injected"]
            axs[1].plot(zg, [u["q50"] for u in m], mk, ms=3, mfc="none" if nmax == 32 else c, color=c)
            sel = [u for u in m if u["s1"] > 0.75]
            axs[2].plot([u["s1"] for u in sel], [u["rel"] for u in sel], mk + "-", ms=3, lw=0.7,
                        mfc="none" if nmax == 32 else c, color=c)
    zz = np.linspace(-0.4, 1.95, 400)
    axs[1].plot(zz, fmap(zz), color="k", lw=1.0, label=r"$-2\ln(1-\zeta_G/2)$")
    axs[1].plot(zz, zz, color="grey", lw=0.8, ls=":", label="linear")
    axs[1].plot(zz[zz < 0.33], -np.log1p(-3*zz[zz < 0.33])/3, color="grey", lw=0.8, ls="--",
                label=r"$-\frac{1}{3}\ln(1-3\zeta_G)$")
    axs[0].set_ylim(1e-24, 1)
    axs[0].set_xlabel(r"$(\zeta-\langle\zeta\rangle)/\sigma_{\rm lin}$")
    axs[0].set_ylabel(r"$P(>)$: points one-patch, lines map")
    axs[0].legend(fontsize=7, title=r"$P_{\max}$ (filled $n_{\max}$=64)")
    axs[1].set_xlabel(r"linear height of the path $\zeta_G = S_1\sigma_{\rm lin}$")
    axs[1].set_ylabel(r"median $\zeta$ of the one-patch paths")
    axs[1].set_ylim(-0.5, 6.0)
    axs[1].legend(fontsize=7)
    axs[2].axhline(0.0, **fs.THIN)
    axs[2].axhspan(-0.02, 0.02, color="grey", alpha=0.2)
    axs[2].set_ylim(-0.1, 0.1)
    axs[2].set_xlabel(r"$S_1 = \zeta_G/\sigma_{\rm lin}$")
    axs[2].set_ylabel(r"median $\zeta$ / map $-$ 1")
    fs.save(fig, os.path.join(out, "fig_onepatch_m1"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--amps", default="1e-3,2e-3,5e-3,1e-2")
    ap.add_argument("--bands", default="32,64")
    ap.add_argument("--n", type=int, default=100000)
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--figures-only", default=None, help="a (merged) onepatch_m1.json: only draw the figure")
    ap.add_argument("--nus", default=None, help="tilts, comma separated (default 0,2,4,6,8)")
    ap.add_argument("--kick-at", default="end", choices=("start", "end"))
    ap.add_argument("--results", default=os.path.join(HERE, "..", "results", "m1_build.json"))
    ap.add_argument("--inputs", default=os.path.join(HERE, "..", "inputs"))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.figures_only:
        res = json.load(open(a.figures_only))
        figures({k: v for k, v in res.items() if k != "nu_c"}, a.out)
        return
    global NUS, KICK_AT
    if a.nus:
        NUS = [float(x) for x in a.nus.split(",")]
    KICK_AT = a.kick_at
    res = {}
    tags = a.amps.split(",")
    for tag in tags:
        for nmax in [int(x) for x in a.bands.split(",")]:
            res[f"{tag}_n{nmax}"] = one_case(a.results, a.inputs, tag, nmax, a.n, a.workers, a.out)
            json.dump(res, open(os.path.join(a.out, "onepatch_m1.json"), "w"), indent=1, default=float)
    res["nu_c"] = nu_c_with_map(a.results, tags)
    json.dump(res, open(os.path.join(a.out, "onepatch_m1.json"), "w"), indent=1, default=float)
    figures({k: v for k, v in res.items() if k != "nu_c"}, a.out)


if __name__ == "__main__":
    main()
