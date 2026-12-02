#!/usr/bin/env python3
"""Reading of the runs of nd_runs.py (JOURNAL-noise-draws.md entry 4, tests T2 to T5).

    nd_read.py <out> <runs directory>[@<ensemble>] [...] [--k 0,4,8]

Per run and dump: the box mean J_a of Pi D_a phi (momentum.py's `measured`), the sum of the
first-order transfer functions with the seed's draws of the Python twin (pair: sum 2 q_a
w |A|^2; independent: sum 2 q_a w Re(A conj B)), the coefficients of delta phi mode by mode
against T^f A or Re(T^f) A + i Im(T^f) B, the power per shell, the box variances, and the
record of the momentum constraint (.sf.con.hst with con_signed: <M_a>, <|M|/[M]>, rms|M|).
Writes nd_read.json, fig_momentum.png, fig_first_order.png, fig_constraint.png.
"""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
sys.path.insert(0, os.path.join(HERE, "..", "tt2_ensemble"))
from nrpic import rng                     # noqa: E402
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_tt2 as t2            # noqa: E402
from nrpic import sf_tt2_mean as tm       # noqa: E402
from nrpic import figstyle                # noqa: E402
import momentum                           # noqa: E402


def transfers(run, cycles):
    """f, p (transfer functions of delta phi and delta Pi per mode) at the dump cycles."""
    deck = t2.read_deck(os.path.join(run["dir"], run["name"] + ".athinput"), run["args"])
    model, kicks = tm.model_from_deck(deck)
    tr = tm.Transfer("R", kicks, **model)
    out = {}
    for c in sorted(cycles):
        while tr.cycle < c:
            tr.step()
        out[c] = (tr.state[3][0].copy(), tr.state[3][1].copy())
    return model, tr, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--k", default="0,4,8")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    ks = [int(k) for k in a.k.split(",")]
    runs = []
    for d in a.runs:
        # "<directory>@<ensemble>": the members of one ensemble only
        d, _, only = d.partition("@")
        runs += [r for r in json.load(open(os.path.join(d, "runs.json")))
                 if not only or r["ensemble"] == only]
    rows, cache = [], {}
    for run in runs:
        dumps = sorted(glob.glob(os.path.join(run["dir"], "*.sf.*.dump")))
        kk = [k for k in ks if k < len(dumps)]
        heads = {k: sf.read_dump(dumps[k]) for k in kk}
        key = run["deck_key"]
        if key not in cache:
            cache[key] = transfers(run, [heads[k]["cycle"] for k in kk])
        model, tr, tf = cache[key]
        n, q = tr.n, tr.q
        shell = tr.shell
        seed = run["seed"]
        al = sf.mode_alpha(seed, 0, 0, n)
        be = (sf.mode_alpha(seed, rng.stochastic_second_draw(0), 0, n)
              if run["ensemble"] == "independent" else al)
        con = np.atleast_2d(np.loadtxt(glob.glob(os.path.join(run["dir"],
                                                             "*.sf.con.hst"))[0]))
        for k in kk:
            d = heads[k]
            cyc, time = d["cycle"], d["time"]
            f, p = tf[cyc]
            _, _, meas = momentum.measured(dumps[k], model["nroot"], model["length"],
                                           model["nghost"])
            w = 2.0*np.imag(p*np.conj(f))
            qw = q*w[:, None]
            wt = np.real(al*np.conj(be))          # |A|^2, or Re(A conj B)
            pred = (wt[:, None]*qw).sum(axis=0)
            sd1 = np.sqrt((qw**2).sum(axis=0))
            mean1 = qw.sum(axis=0)
            phi, pi = d["fields"]["phi"], d["fields"]["Pi"]
            cm, _ = sf.analyse(phi, n)
            cp = f.real*al + 1j*f.imag*be
            pm, _ = sf.analyse(pi, n)
            pp = p.real*al + 1j*p.imag*be
            # local size of the momentum density: sqrt(<dPi^2><|D dphi|^2>/3), linear
            q2 = (q*q).sum(axis=1)
            den = np.sqrt(2.0*(np.abs(p)**2).sum()*2.0*(q2*np.abs(f)**2).sum()/3.0)
            ic = np.nonzero(con[:, 1] == cyc)[0]
            crow = con[ic[0]] if ic.size else None
            rows.append(dict(
                deck=key, ensemble=run["ensemble"], seed=seed, k=k, cycle=int(cyc),
                time=float(time), measured=meas.tolist(), sum_seed=pred.tolist(),
                pair_mean=mean1.tolist(), sd1=sd1.tolist(), local=float(den),
                qwx=qw[:, 0].tolist(),
                coef_err=float(np.abs(cm - cp).max()/np.abs(cp).max()),
                coef_err_pi=float(np.abs(pm - pp).max()/np.abs(pp).max()),
                shell_n2=tr.shell_n2.tolist(),
                shell_ratio=[float((np.abs(cm[shell == s])**2).sum()
                                   / (np.abs(f[shell == s])**2).sum())
                             for s in range(tr.shell_n2.size)],
                shell_modes=[int((shell == s).sum()) for s in range(tr.shell_n2.size)],
                var_phi=float(phi.var()), var_pi=float(pi.var()),
                cov=float(((phi - phi.mean())*(pi - pi.mean())).mean()),
                lin_var_phi=float(2.0*(np.abs(f)**2).sum()),
                lin_var_pi=float(2.0*(np.abs(p)**2).sum()),
                lin_cov=float(2.0*np.real(f*np.conj(p)).sum()),
                mean_m=(crow[21:24].tolist() if crow is not None and crow.size > 23
                        else None),
                m_rel=(float(crow[6]) if crow is not None else None),
                m_rms=(float(crow[14]) if crow is not None else None),
                wall_s=run["wall_s"]))
    with open(os.path.join(a.out, "nd_read.json"), "w") as fp:
        json.dump(rows, fp, indent=1)

    # ---- summary lines
    decks = sorted({r["deck"] for r in rows})
    enss = [e for e in ("absent", "pair", "independent", "equal")
            if any(r["ensemble"] == e for r in rows)]
    for dk in decks:
        for k in ks:
            for e in enss:
                rr = [r for r in rows if r["deck"] == dk and r["k"] == k
                      and r["ensemble"] == e]
                if not rr:
                    continue
                m = np.array([r["measured"] for r in rr])
                s = np.array([r["sum_seed"] for r in rr])
                sd1 = np.array(rr[0]["sd1"])
                mean1 = np.array(rr[0]["pair_mean"])
                ns = len(rr)
                sdx = sd1[0] if e != "independent" else sd1[0]/np.sqrt(2.0)
                exp = mean1[0] if e != "independent" else 0.0
                line = (f"{dk} k={k} t={rr[0]['time']:.2f} {e:11s} n={ns}: J_x/sd1 mean "
                        f"{m[:, 0].mean()/sd1[0]:+.3f} (expected {exp/sd1[0]:+.3f} +- "
                        f"{sdx/sd1[0]/np.sqrt(ns):.3f})")
                if ns > 1:
                    # the sum has few large terms: where the sample scatter and mean of ns
                    # seeds fall in the distribution of the formula itself (Monte Carlo
                    # with the weights q_x w of this dump)
                    g = np.random.default_rng(1)
                    qwx = np.array(rr[0]["qwx"])
                    sh = (20000, ns, qwx.size)
                    za = (g.standard_normal(sh) + 1j*g.standard_normal(sh))/np.sqrt(2.0)
                    if e == "independent":
                        zb = (g.standard_normal(sh) + 1j*g.standard_normal(sh))/np.sqrt(2.0)
                        jj = (np.real(za*np.conj(zb))*qwx).sum(axis=2)
                    else:
                        jj = ((np.abs(za)**2)*qwx).sum(axis=2)
                    sds, mns = jj.std(axis=1, ddof=1), jj.mean(axis=1)
                    obs_sd, obs_mn = m[:, 0].std(ddof=1), m[:, 0].mean()
                    p_sd = float(min((sds >= obs_sd).mean(), (sds <= obs_sd).mean()))
                    p_mn = float(min((mns >= obs_mn).mean(), (mns <= obs_mn).mean()))
                    line += (f" scatter {obs_sd/sd1[0]:.3f} (formula {sdx/sd1[0]:.3f}; "
                             f"one-sided p of the scatter {p_sd:.3f}, of the mean "
                             f"{p_mn:.3f})")
                line += (f"; max |J - sum|/sd1 {np.abs(m - s).max()/sd1[0]:.1e}; J_x/local "
                         f"mean {m[:, 0].mean()/rr[0]['local']:+.4f} (pair formula "
                         f"{mean1[0]/rr[0]['local']:+.4f}); coefficient error phi "
                         f"{max(r['coef_err'] for r in rr):.1e} Pi "
                         f"{max(r['coef_err_pi'] for r in rr):.1e}")
                vp = np.array([r["var_phi"]/r["lin_var_phi"] for r in rr])
                vq = np.array([r["var_pi"]/r["lin_var_pi"] for r in rr])
                cv = np.array([r["cov"]/r["lin_cov"] for r in rr])
                se = (lambda x: x.std(ddof=1)/np.sqrt(len(x)) if len(x) > 1 else 0.0)
                line += (f"; var phi/linear {vp.mean():.3f}+-{se(vp):.3f} var Pi "
                         f"{vq.mean():.3f}+-{se(vq):.3f} cov {cv.mean():.3f}+-{se(cv):.3f}")
                if rr[0]["mean_m"] is not None:
                    mm = np.array([r["mean_m"] for r in rr])
                    ratio = mm[:, 0]/(8.0*np.pi*m[:, 0])
                    line += (f"; <M_x>/(8 pi J_x) {ratio.min():.4f} to {ratio.max():.4f}; "
                             f"<M_x>/sd(8 pi J) mean {mm[:, 0].mean()/(8*np.pi*sd1[0]):+.3f}"
                             f"; <|M|/[M]> {np.mean([r['m_rel'] for r in rr]):.3e} rms|M| "
                             f"{np.mean([r['m_rms'] for r in rr]):.3e}")
                print(line, flush=True)

    # ---- figures
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    col = {"absent": "C0", "pair": "C0", "independent": "C1", "equal": "C2"}
    kshow = [k for k in ks if k > 0] or ks
    fig, ax = plt.subplots(len(decks), len(kshow), figsize=(4.2*len(kshow), 3.0*len(decks)),
                           squeeze=False)
    for i, dk in enumerate(decks):
        for j, k in enumerate(kshow):
            x = ax[i][j]
            for e in enss:
                rr = sorted([r for r in rows if r["deck"] == dk and r["k"] == k
                             and r["ensemble"] == e], key=lambda r: r["seed"])
                if not rr:
                    continue
                sd1 = rr[0]["sd1"][0]
                seeds = [r["seed"] % 100 for r in rr]
                x.plot(seeds, [r["measured"][0]/sd1 for r in rr], "o", ms=5, color=col[e],
                       label=f"run, {e}")
                x.plot(seeds, [r["sum_seed"][0]/sd1 for r in rr], "k+", ms=7,
                       label="sum with the seed's draws" if e == enss[0] else None)
                if e != "independent":
                    x.axhline(rr[0]["pair_mean"][0]/sd1, color=col[e], lw=0.8, ls="--")
            x.axhline(0.0, color="C1", lw=0.8, ls="--")
            x.axhspan(-1/np.sqrt(2), 1/np.sqrt(2), color="C1", alpha=0.12, lw=0)
            rr = [r for r in rows if r["deck"] == dk and r["k"] == k]
            if rr:
                x.set_title(f"{dk}, t = {rr[0]['time']:.2f}", fontsize=8)
            x.set_xlabel("seed (last two digits)")
            x.set_ylabel(r"$\langle\Pi\,D_x\phi\rangle_V$ / one-draw scatter")
    ax[0][0].legend(fontsize=5)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_momentum.png"), dpi=150)

    fig, ax = plt.subplots(1, 3, figsize=(11.5, 3.2))
    for dk, mk in zip(decks, ("o", "s", "^")):
        for e in enss:
            for k in ks:
                rr = [r for r in rows if r["deck"] == dk and r["k"] == k
                      and r["ensemble"] == e]
                if not rr:
                    continue
                ax[0].semilogy([r["time"] for r in rr], [r["coef_err"] for r in rr], mk,
                               ms=4, color=col[e], label=f"{dk} {e}" if k == ks[0] else None)
            k = kshow[0]
            rr = [r for r in rows if r["deck"] == dk and r["k"] == k and r["ensemble"] == e]
            if len(rr) > 1:
                rat = np.array([r["shell_ratio"] for r in rr]).mean(axis=0)
                nm = np.array(rr[0]["shell_modes"])
                n2 = np.array(rr[0]["shell_n2"])
                off = 0.15 if e == "independent" else -0.15
                ax[1].errorbar(n2 + off, rat, yerr=1.0/np.sqrt(len(rr)*nm), fmt=mk, ms=3,
                               color=col[e], lw=0.6, label=f"{dk} {e}")
                vals = [np.mean([r["var_phi"]/r["lin_var_phi"] for r in rr]),
                        np.mean([r["var_pi"]/r["lin_var_pi"] for r in rr]),
                        np.mean([r["cov"]/r["lin_cov"] for r in rr])]
                errs = [np.std([r["var_phi"]/r["lin_var_phi"] for r in rr], ddof=1),
                        np.std([r["var_pi"]/r["lin_var_pi"] for r in rr], ddof=1),
                        np.std([r["cov"]/r["lin_cov"] for r in rr], ddof=1)]
                ax[2].errorbar(np.arange(3) + off + (0.05 if dk == decks[-1] else -0.05),
                               vals, yerr=np.array(errs)/np.sqrt(len(rr)), fmt=mk, ms=4,
                               color=col[e], label=f"{dk} {e}")
    ax[0].set_xlabel("time")
    ax[0].set_ylabel(r"largest $|c_k-c_k^{\rm twin}|$ / largest $|c_k|$ of $\delta\phi$")
    ax[0].legend(fontsize=5)
    ax[1].axhline(1.0, color="k", lw=0.5)
    ax[1].set_xlabel(r"shell $|n|^2$")
    ax[1].set_ylabel(r"power of $\delta\phi$ / linear (seed mean)")
    ax[1].legend(fontsize=5)
    ax[2].axhline(1.0, color="k", lw=0.5)
    ax[2].set_xticks(range(3))
    ax[2].set_xticklabels([r"var $\phi$", r"var $\Pi$", r"cov"])
    ax[2].set_ylabel("box moment / linear expectation (seed mean)")
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_first_order.png"), dpi=150)

    fig, ax = plt.subplots(1, 2, figsize=(8.4, 3.3))
    for dk, mk in zip(decks, ("o", "s", "^")):
        for e in enss:
            rr = [r for r in rows if r["deck"] == dk and r["ensemble"] == e and r["k"] > 0
                  and r["mean_m"] is not None]
            if not rr:
                continue
            sc = np.array([8.0*np.pi*r["sd1"][0] for r in rr])
            ax[0].plot([8.0*np.pi*r["measured"][0]/s for r, s in zip(rr, sc)],
                       [r["mean_m"][0]/s for r, s in zip(rr, sc)], mk, ms=4, color=col[e],
                       label=f"{dk} {e}")
            ax[1].semilogy([r["time"] + (0.03 if e == "independent" else -0.03) for r in rr],
                           [r["m_rel"] for r in rr], mk, ms=4, color=col[e],
                           label=f"{dk} {e}")
    lim = ax[0].get_xlim()
    ax[0].plot(lim, lim, "k-", lw=0.5)
    ax[0].set_xlabel(r"$8\pi\langle\Pi D_x\phi\rangle_V$ / its one-draw scatter")
    ax[0].set_ylabel(r"box mean $\langle M_x\rangle$ of the record, same unit")
    ax[0].legend(fontsize=5)
    ax[1].set_xlabel("time")
    ax[1].set_ylabel(r"local norm $\langle|M|/[M]\rangle$")
    ax[1].legend(fontsize=5)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_constraint.png"), dpi=150)


if __name__ == "__main__":
    main()
