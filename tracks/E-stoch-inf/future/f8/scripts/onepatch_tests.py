"""Tests of the F8 one-patch reference against the exact first-passage results (JOURNAL entry 2).

T1 closed forms self-consistent (normalisation, moments from the PDF series);
T2 white-noise Monte Carlo, flat well mu = 1 from x = 1: mean, variance, PDF, tail rate (F8-a);
T3 entry velocity y_in = 0.5: tail rate unchanged (P21 L641);
T4 tilted well v = 0.5: tail rate against tan k0 = -2 D k0/v, mean against the closed form;
T5 linear variance of the box's lattice noise: R2 (exact lattice) against the continuum, R1/R2;
T6 box-like patches (R1, sigma = 0.1, s = 5, nmax2 = 1024, deck potential) against the exact
   white-noise survival inside the noise interval.
Usage: python3 onepatch_tests.py --out DIR [--patches N]
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import onepatch as op  # noqa: E402


def tail_rate(times, s_hi=1e-2, s_lo=1e-4):
    """Slope of -ln S(N) fitted where the empirical survival lies in [s_lo, s_hi]; error from
    a least-squares fit with binomial weights."""
    t = np.sort(times[np.isfinite(times)])
    n = times.size
    surv = 1.0 - np.arange(1, t.size + 1)/n
    sel = (surv <= s_hi) & (surv >= s_lo)
    tt, ss = t[sel], surv[sel]
    # thin to ~200 points
    if tt.size > 200:
        ii = np.linspace(0, tt.size - 1, 200).astype(int)
        tt, ss = tt[ii], ss[ii]
    w = n*ss/(1 - ss)                   # 1/var of ln S ~ n S/(1-S)
    a = np.vstack([np.ones_like(tt), tt]).T
    wa = a*np.sqrt(w)[:, None]
    coef, *_ = np.linalg.lstsq(wa, np.log(ss)*np.sqrt(w), rcond=None)
    cov = np.linalg.inv(wa.T @ wa)
    # points are not independent (cumulative); inflate by sqrt(#points) as a conservative error
    err = np.sqrt(cov[1, 1]*tt.size)
    return -coef[1], err, (tt, ss)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--patches", type=int, default=400000)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    res = {}
    mu = 1.0
    lam0 = np.pi**2/(4*mu**2)

    # T1
    nn = np.linspace(0.01, 40, 400001)
    out1 = {}
    for x in (1.0, 0.5):
        p = op.flat_pdf(nn, mu, x)
        # mass before N = 0.01 from the survival series (the PDF series converges slowly there)
        norm = np.trapezoid(p, nn) + 1.0 - op.flat_survival(0.01, mu, x, nterms=4000)[0]
        m1 = np.trapezoid(nn*p, nn)
        m2 = np.trapezoid(nn**2*p, nn) - m1**2
        mean, var = op.flat_moments(mu, x)
        out1[f"x{x}"] = dict(norm=norm, mean_series=m1, mean_closed=mean, var_series=m2,
                             var_closed=var)
    res["T1"] = out1

    # T2 white, flat, x = 1
    fp = op.white(mu, args.patches, x0=1.0, dn=1e-3, seed=11)
    ok = np.isfinite(fp)
    mean, var = op.flat_moments(mu, 1.0)
    rate, rerr, fit2 = tail_rate(fp)
    hist_edges = np.linspace(0, 4, 81)
    h, _ = np.histogram(fp[ok], bins=hist_edges)
    centers = 0.5*(hist_edges[1:] + hist_edges[:-1])
    expct = args.patches*np.diff(op.flat_survival(hist_edges, mu, 1.0)*-1)
    sel = expct > 20
    chi2 = float(np.sum((h[sel] - expct[sel])**2/expct[sel]))
    res["T2"] = dict(n=args.patches, finite=int(ok.sum()), mean=float(fp[ok].mean()),
                     mean_se=float(fp[ok].std()/np.sqrt(ok.sum())), mean_exact=mean,
                     var=float(fp[ok].var()), var_exact=var,
                     tail_rate=float(rate), tail_rate_err=float(rerr), tail_rate_exact=lam0,
                     tail_rel=float(rate/lam0 - 1), chi2=chi2, dof=int(sel.sum()))

    # T3 entry velocity
    fp3 = op.white(mu, args.patches, x0=1.0, y0=0.5, dn=1e-3, seed=12)
    r3, e3, fit3 = tail_rate(fp3)
    res["T3"] = dict(y_in=0.5, tail_rate=float(r3), tail_rate_err=float(e3), tail_rel=float(r3/lam0 - 1),
                     mean=float(fp3[np.isfinite(fp3)].mean()))

    # T4 tilt
    v = 0.5
    fp4 = op.white(mu, args.patches, x0=1.0, v=v, dn=1e-3, seed=13)
    r4, e4, fit4 = tail_rate(fp4)
    lam_t = op.tilted_rate(mu, v)
    d = 1/mu**2
    mean_t = 1.0/v - (d/v**2)*np.exp(-v/d)*(np.exp(v/d) - 1.0)
    res["T4"] = dict(v=v, tail_rate=float(r4), tail_rate_err=float(e4), tail_rate_exact=lam_t,
                     tail_rel=float(r4/lam_t - 1), mean=float(fp4.mean()), mean_exact=mean_t)

    # T5 linear variance of the lattice noise
    grid = np.linspace(0, 5.5, 2201)
    t5 = {}
    curves = {}
    for sig in (1.0, 0.1):
        v2, v1 = op.linear_variances(mu, 1024, sig, 5.0, grid)
        i_end = np.searchsorted(grid, np.log(32) + 1.0)
        t5[f"sigma{sig}"] = dict(var_R2_end=float(v2[-1]), var_R1_end=float(v1[-1]),
                                 continuum=float(2/mu**2*np.log(32)),
                                 R2_over_continuum=float(v2[-1]/(2/mu**2*np.log(32))),
                                 R1_over_R2=float(v1[-1]/v2[-1]),
                                 R1_over_R2_mid=float(v1[i_end//2]/v2[i_end//2]))
        curves[sig] = (v2, v1)
    res["T5"] = t5

    # T6 box-like R1 against exact white survival (deck potential, sigma = 0.1)
    npat6 = 40000
    b6 = op.box_like(mu, 1024, 0.1, 5.0, npat6, beta=1e-4, gamma=1e-4, wedge=0.25, x0=1.0,
                     n_end=4.0, dn=2e-3, seed=21, variant="R1", chunk=5000)
    f6 = b6["first"]
    tgrid = np.linspace(0, 4, 81)
    s_emp = np.array([(f6 > t).mean() for t in tgrid])
    s_ex = op.flat_survival(tgrid, mu, 1.0)
    med = float(np.median(f6))
    # exact median
    tt = np.linspace(0.01, 5, 5000)
    med_ex = float(tt[np.argmin(np.abs(op.flat_survival(tt, mu, 1.0) - 0.5))])
    sel6 = (s_ex > 1e-2) & (tgrid < np.log(32) - 0.5)
    res["T6"] = dict(patches=npat6, median=med, median_exact_white=med_ex,
                     median_rel=med/med_ex - 1,
                     max_rel_S=float(np.max(np.abs(s_emp[sel6]/s_ex[sel6] - 1))),
                     S_end_noise=float((f6 > np.log(32)).mean()))

    # T7 window sharpness: s = 5 (paper B), 20, 100 at sigma = 0.1, same draws
    t7 = {}
    surv7 = {}
    for sh in (5.0, 20.0, 100.0):
        dn7, np7 = (2e-3, 8000) if sh < 50 else (1e-3, 4000)
        b7 = op.box_like(mu, 1024, 0.1, sh, np7, beta=1e-4, gamma=1e-4, wedge=0.25, x0=1.0,
                         n_end=4.0, dn=dn7, seed=21, variant="R1", chunk=2000)
        f7 = b7["first"]
        s7 = np.array([(f7 > t).mean() for t in tgrid])
        surv7[sh] = s7
        # late decay rate between N = 1.5 and 3.0 (inside the noise interval)
        i1, i2 = np.searchsorted(tgrid, 1.5), np.searchsorted(tgrid, 3.0)
        rate7 = float(np.log(s7[i1]/s7[i2])/(tgrid[i2] - tgrid[i1])) if s7[i2] > 0 else float("nan")
        t7[f"s{sh:g}"] = dict(median=float(np.median(f7)), S_1=float(s7[np.searchsorted(tgrid, 1.0)]),
                              S_3=float(s7[i2]), late_rate_1p5_3=rate7, rate_white=lam0)
    res["T7"] = t7

    with open(os.path.join(args.out, "onepatch_tests.json"), "w") as fp_:
        json.dump(res, fp_, indent=1, default=float)

    # figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle
    figstyle.use_style()
    fig, ax = plt.subplots(2, 2, figsize=(7.0, 5.2))
    a = ax[0, 0]
    dens = h/(args.patches*np.diff(hist_edges))
    a.semilogy(centers, dens, "o", ms=2, label="Langevin, white noise")
    a.semilogy(centers, op.flat_pdf(centers, mu, 1.0), "k-", lw=0.8, label="exact (P17)")
    a.set_xlabel(r"$\mathcal{N}$ (e-folds)")
    a.set_ylabel("PDF")
    a.set_title(r"T2: flat well, $\mu=1$, $x=1$", fontsize=8)
    a.legend(fontsize=6)
    a = ax[0, 1]
    for (tt_, ss_), lab, lamx in ((fit2, "T2 flat", lam0), (fit3, r"T3 $y_{\rm in}=0.5$", lam0),
                                   (fit4, r"T4 tilt $v=0.5$", lam_t)):
        line, = a.semilogy(tt_, ss_, ".", ms=2, label=lab)
        a.semilogy(tt_, ss_[0]*np.exp(-lamx*(tt_ - tt_[0])), "-", color=line.get_color(), lw=0.6)
    a.set_xlabel(r"$\mathcal{N}$")
    a.set_ylabel(r"$P(\mathcal{N}>N)$ in the fit range")
    a.set_title("tail rates (lines: exact rates)", fontsize=8)
    a.legend(fontsize=6)
    a = ax[1, 0]
    for sig, ls in ((1.0, "-"), (0.1, "--")):
        v2, v1 = curves[sig]
        a.plot(grid, v2, ls, color="C0", label=rf"R2 lattice, $\sigma={sig}$")
        a.plot(grid, v1, ls, color="C1", label=rf"R1 no gradients, $\sigma={sig}$")
    a.plot(grid, 2/mu**2*np.clip(grid, 0, np.log(32)), "k:", lw=0.8, label=r"$2N/\mu^2$ (continuum)")
    a.set_xlabel(r"$N-N_*$")
    a.set_ylabel(r"Var $x$ (free field)")
    a.set_title(r"T5: $n_{\max}^2=1024$, $s=5$", fontsize=8)
    a.legend(fontsize=5.5)
    a = ax[1, 1]
    a.semilogy(tgrid, s_emp, "o", ms=2, label=r"box-like R1, $\sigma=0.1$, $s=5$")
    for sh, ls in ((20.0, "--"), (100.0, ":")):
        a.semilogy(tgrid, surv7[sh], ls, lw=0.9, label=rf"box-like R1, $s={sh:g}$")
    a.semilogy(tgrid, s_ex, "k-", lw=0.8, label="exact white noise")
    a.axvline(np.log(32), color="0.6", ls="--", lw=0.6)
    a.set_xlabel(r"$N-N_*$")
    a.set_ylabel(r"$P(\mathcal{N}>N)$")
    a.set_title("T6/T7: deck potential, 128$^3$ mode set", fontsize=8)
    a.legend(fontsize=6)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(args.out, f"fig_onepatch_tests.{ext}"), dpi=200)
    print(json.dumps(res, indent=1, default=float))


if __name__ == "__main__":
    main()
