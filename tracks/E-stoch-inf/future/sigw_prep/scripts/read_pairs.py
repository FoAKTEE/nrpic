#!/usr/bin/env python3
"""Reading of the 32^3 processor sign pairs of future/sigw_prep (JOURNAL entry 3) and of the homogeneous background
runs (entry 2).

    python3 read_pairs.py --run RUNDIR --inputs INPUTS --out OUT [--pairs caseI_f6,...] [--bg caseI_bg_v12,...]

Per pair (members <pair>_p and <pair>_m, noise_mode_scale = +1 and -1, same seed):
- first order = odd part (X_p - X_m)/2; R^NR per injected wave vector by the linear extraction of the track
  (repro/figs dumppass.py, as future/f4/scripts/f4_read.py): R = c[chi]/(2<chi>) + (1/4) nhat_i nhat_j c[gt_ij]
  + (H_b/Pi_b) c[phi], H_b = -<K>/3 (geodesic slicing), means from the even part;
- the realisation's own linear field from the code's lockstep mode functions (.modes next to each dump) and the
  draws of nrpic.scalar_field.mode_alpha (seed, dof 0, epoch 0):
    kick form: c_lin = L^-3/2 W(t) R_k(t) alpha_n (the frozen-window picture, as f4_read);
    f6 form:   c_lin = L^-3/2 (c1 R_k(t) + c2 R_k*(t)) alpha_n with (c1, c2) from the slice at t = 0,
               A = W0 R0, B = W0' R0 + W0 R0' (the slice of scalar_field_2.md section 2; kicks off);
- per shell the paired ratio sum|c_NR|^2/sum|c_lin|^2 (sampling-free) and Delta_NR, Delta_lin;
- the constraint records (<basename>.sf.con.hst of each member: <|H|/[H]>, <|M|/[M]>);
- the even transverse-traceless part of gt_ij - delta_ij and At_ij (nrpic.sf_tensor.tt_power): shell powers per
  dump, finite or not (no reference: recorded, not judged), and the TT part of the odd part (first order of a
  scalar run has none but the stencil leak).
Background runs: <phi>, <Pi>, K, ln a of sf.hst against the Python background integrated in the same table, and
eta = 3 + V'(phi)/(H Pi) from the run's state against the input eta(N)."""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../../../../python")))
import sigw_model as S  # noqa: E402
from nrpic import scalar_field as sf  # noqa: E402
from nrpic import sf_tensor as st  # noqa: E402

GP = (("gxx", 0, 0, 1.0), ("gyy", 1, 1, 1.0), ("gzz", 2, 2, 1.0),
      ("gxy", 0, 1, 2.0), ("gxz", 0, 2, 2.0), ("gyz", 1, 2, 2.0))
TNAMES = ("gxx", "gxy", "gxz", "gyy", "gyz", "gzz")
ANAMES = ("Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz")


def deck_params(path):
    """The <section> key = value pairs of an athinput file (flat dict of 'section/key')."""
    out, sec = {}, None
    for line in open(path):
        line = line.split("#")[0].strip()
        if not line:
            continue
        if line.startswith("<"):
            sec = line.strip("<>")
            continue
        if "=" in line:
            k, v = [x.strip() for x in line.split("=", 1)]
            out[f"{sec}/{k}"] = v
    return out


def window(k, a, hub, eps1, sigma, s):
    x = s*np.log(sigma*a*hub/np.asarray(k, float))
    return 0.5*(1.0 + np.tanh(x)), 0.5*s*hub*(1.0 - eps1)/np.cosh(x)**2


def read_pair(dp, dm, deck, form, scale=1.0):
    pr = deck_params(deck)
    L = float(pr["mesh/x1max"])
    nmax2 = int(pr["scalar_field/noise_nmax2"])
    sigma = float(pr["scalar_field/noise_sigma"])
    sharp = float(pr["scalar_field/noise_sharpness"])
    seed = int(pr["job/rng_seed"])
    n, n2 = sf.mode_set(nmax2)
    alpha = sf.mode_alpha(seed, 0, 0, n)
    nhat = n/np.sqrt(n2)[:, None]
    shells, inv = np.unique(n2, return_inverse=True)
    cnt = np.bincount(inv)
    kq = 2*np.pi*np.sqrt(n2.astype(float))/L
    ks = 2*np.pi*np.sqrt(shells.astype(float))/L
    fp = sorted(glob.glob(os.path.join(dp, "sigw.sf.*.dump")))
    fm = sorted(glob.glob(os.path.join(dm, "sigw.sf.*.dump")))
    out = []
    c12 = None
    for a_, b_ in zip(fp, fm):
        dpf, dmf = sf.read_dump(a_), sf.read_dump(b_)
        Fp, Fm = dpf["fields"], dmf["fields"]
        odd = {k: 0.5*(Fp[k] - Fm[k]) for k in Fp}
        even = {k: 0.5*(Fp[k] + Fm[k]) for k in Fp}
        m = {v: float(even[v].mean()) for v in ("chi", "K", "Pi", "phi")}
        hb = -m["K"]/3.0
        c_chi, _ = sf.analyse(odd["chi"], n)
        c_phi, _ = sf.analyse(odd["phi"], n)
        cr = c_chi/(2.0*m["chi"]) + (hb/m["Pi"])*c_phi
        for name, i, j, w in GP:
            cg, _ = sf.analyse(odd[name], n)
            cr = cr + 0.25*w*nhat[:, i]*nhat[:, j]*cg
        hdr, md = sf.read_modes(a_[:-len(".dump")] + ".modes")
        mn2 = md[:, 0].astype(np.int64)
        idx = np.searchsorted(mn2, n2)
        R = (md[:, 1] + 1j*md[:, 2])[idx]
        dR = (md[:, 3] + 1j*md[:, 4])[idx]
        if form == "kick":
            wk, _ = window(kq, hdr["a"], hdr["H"], hdr.get("eps1", 0.0), sigma, sharp)
            clin = scale*L**-1.5*wk*R*alpha
        else:
            if c12 is None:          # first dump is t = 0: the slice
                w0, w0p = window(kq, hdr["a"], hdr["H"], hdr.get("eps1", 0.0), sigma, sharp)
                A, B = w0*R, w0p*R + w0*dR
                # c1 R + c2 R* = A, c1 R' + c2 R*' = B
                det = R*np.conj(dR) - np.conj(R)*dR
                c1 = (A*np.conj(dR) - np.conj(R)*B)/det
                c2 = (R*B - A*dR)/det
                c12 = (c1, c2)
            clin = scale*L**-1.5*(c12[0]*R + c12[1]*np.conj(R))*alpha
        pnr = np.bincount(inv, weights=np.abs(cr)**2)
        plin = np.bincount(inv, weights=np.abs(clin)**2)
        dnr = ks**3*L**3*(pnr/cnt)/(2*np.pi**2)
        dlin = ks**3*L**3*(plin/cnt)/(2*np.pi**2)
        # per-mode relative difference of the complex amplitude (first order against the realisation)
        dif = np.bincount(inv, weights=np.abs(cr - clin)**2)/np.maximum(plin, 1e-300)
        ge = [even[x] - (1.0 if x in ("gxx", "gyy", "gzz") else 0.0) for x in TNAMES]
        ae = [even[x] for x in ANAMES]
        go = [odd[x] for x in TNAMES]
        tg, ta, tgo = st.tt_power(ge, L), st.tt_power(ae, L), st.tt_power(go, L)
        out.append(dict(time=float(dpf["time"]), cycle=int(dpf["cycle"]), a=float(hdr["a"]), H=float(hdr["H"]),
                        lnA=float(np.log(hdr["a"])), mean_even=m, shells=shells.tolist(), count=cnt.tolist(),
                        k=ks.tolist(), paired=(pnr/plin).tolist(), amp_rel=np.sqrt(dif).tolist(),
                        delta_nr=dnr.tolist(), delta_lin=dlin.tolist(),
                        tt_g_even=tg["tt"].tolist(), tt_A_even=ta["tt"].tolist(), tt_g_odd=tgo["tt"].tolist(),
                        tt_k=tg["k"].tolist(), tt_n2=tg["n2"].tolist(),
                        finite=bool(np.all([np.isfinite(Fp[x]).all() and np.isfinite(Fm[x]).all() for x in Fp])),
                        tt_finite=bool(np.isfinite(tg["tt"]).all() and np.isfinite(ta["tt"]).all())))
    con = {}
    for tag, d in (("p", dp), ("m", dm)):
        f = os.path.join(d, "sigw.sf.con.hst")
        if os.path.exists(f):
            c = sf.read_con_history(f)
            con[tag] = dict(time=c["time"].tolist(), H_ratio=c["H_ratio"].tolist(), M_ratio=c["M_ratio"].tolist(),
                            H_rms=c["H_rms"].tolist())
    return dict(L=L, nmax2=nmax2, sigma=sigma, sharpness=sharp, scale=scale, dumps=out, con=con)


def read_bg(d, deck, model_res, table_path):
    """Homogeneous run against the Python background in the same table and the input eta(N)."""
    pr = deck_params(deck)
    h = sf.read_history(os.path.join(d, "sigw.sf.hst"))
    v0 = float(pr["scalar_field/v_offset"])
    tab = S.Table(table_path, v0)
    phi, pi, K, chi = h["phi"], h["Pi"], h["K"], h["chi"]
    H = -K/3.0
    lna = -0.5*np.log(chi)
    ng = model_res["code"]["n_star"] + lna
    _, dv = tab.eval(phi)
    eta_run = 3.0 + dv/(H*pi)
    model = S.Model(model_res["name"], model_res["delta_n"], model_res.get("w", 0.5))
    eta_in = model.eta(ng)
    return dict(time=h["time"].tolist(), N=ng.tolist(), eta_run=eta_run.tolist(), eta_in=eta_in.tolist(),
                phi=phi.tolist(), Pi=pi.tolist(), H=H.tolist(), max_abs_deta=float(np.max(np.abs(eta_run - eta_in))),
                at_N=float(ng[int(np.argmax(np.abs(eta_run - eta_in)))]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--inputs", required=True)
    ap.add_argument("--recon", required=True, help="results.json of the reconstruction")
    ap.add_argument("--out", required=True)
    ap.add_argument("--pairs", default="")
    ap.add_argument("--bg", default="")
    ap.add_argument("--scales", default="", help="pair=amplitude,... (default 1; the linear reference is scaled)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rec = json.load(open(a.recon))
    res = dict(pairs={}, bg={})
    runs = a.run.split(",")
    scales = {x.split("=")[0]: float(x.split("=")[1]) for x in a.scales.split(",") if x}

    def find(member):
        for r in runs:
            if os.path.isdir(os.path.join(r, member)):
                return os.path.join(r, member)
        raise FileNotFoundError(member)
    for p in [x for x in a.pairs.split(",") if x]:
        model, form = p.split("_")[:2]
        deck = os.path.join(a.inputs, f"sigw_{model}_{form}_n32.athinput")
        res["pairs"][p] = read_pair(find(p + "_p"), find(p + "_m"), deck, form, scales.get(p, 1.0))
        print(p, "read", flush=True)
    for b in [x for x in a.bg.split(",") if x]:
        model = b.split("_")[0]
        mr = dict(rec[model], name=model)
        deck = os.path.join(a.inputs, f"sigw_{model}_f6_n32.athinput")
        res["bg"][b] = read_bg(find(b), deck, mr,
                               os.path.join(a.inputs, model, f"table_{model}_h.txt"))
        print(b, "max |d eta|", res["bg"][b]["max_abs_deta"], "at N", res["bg"][b]["at_N"], flush=True)
    # release against repaired executable on the same deck
    for model in rec:
        x, y = f"{model}_bg_v12", f"{model}_bg_defects"
        if x in res["bg"] and y in res["bg"]:
            px, py = np.array(res["bg"][x]["Pi"]), np.array(res["bg"][y]["Pi"])
            fx, fy = np.array(res["bg"][x]["phi"]), np.array(res["bg"][y]["phi"])
            nmin = min(px.size, py.size)
            res["bg"][f"{model}_release_vs_defects"] = dict(
                max_rel_Pi=float(np.max(np.abs(px[:nmin]/py[:nmin] - 1))),
                max_abs_phi=float(np.max(np.abs(fx[:nmin] - fy[:nmin]))), n=int(nmin))
    # even-part box mean of Pi against the homogeneous member of the same row at the dump times
    for p, r in res["pairs"].items():
        b = res["bg"].get(p.split("_")[0] + "_bg_v12")
        if b:
            for d in r["dumps"]:
                pib = float(np.interp(d["time"], b["time"], b["Pi"]))
                d["Pi_even_rel_bg"] = d["mean_even"]["Pi"]/pib - 1.0
    summary(res)
    with open(os.path.join(a.out, "read_pairs.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=float)
    figures(res, a.out)


def summary(res):
    for p, r in res["pairs"].items():
        print(f"== {p}")
        for d in r["dumps"]:
            sh = np.array(d["shells"])
            pr = np.array(d["paired"])
            ar = np.array(d["amp_rel"])
            q = sh <= r["nmax2"]//4
            off = float(np.mean(pr[q] - 1))
            d["offset_q"] = off
            print(f"  t={d['time']:.3f} N={d['lnA'] - 2:.3f} paired-1: max(|n|^2<=nmax2/4) {np.max(np.abs(pr[q]-1)):.3e}"
                  f" all {np.max(np.abs(pr-1)):.3e}; amp rel max {np.max(ar[q]):.3e}/{np.max(ar):.3e};"
                  f" TT even g max {np.max(d['tt_g_even']):.3e} A {np.max(d['tt_A_even']):.3e};"
                  f" TT odd g {np.max(d['tt_g_odd']):.3e}; finite {d['finite']} {d['tt_finite']}")
            print(f"    signed mean(ratio - 1) over |n|^2<=nmax2/4 {off:.4e}; |n|<=4 max {np.max(np.abs(pr[sh <= 16] - 1)):.3e};"
                  f" <Pi>_even/Pi_bg - 1 {d.get('Pi_even_rel_bg', float('nan')):.3e}")
        for tag, c in r["con"].items():
            im = int(np.argmax(c['M_ratio']))
            print(f"  con {tag}: max <|H|/[H]> {np.max(c['H_ratio']):.3e} max <|M|/[M]> {np.max(c['M_ratio']):.3e}"
                  f" at t = {c['time'][im]:.3f}; last {c['M_ratio'][-1]:.3e}")
        d = r["dumps"][-1]
        n2 = np.array(d["tt_n2"])
        lo = n2 <= n2.max()/4
        ev, od = np.array(d["tt_g_even"])[lo], np.array(d["tt_g_odd"])[lo]
        print(f"  Q3 last dump: even TT of gt above 10 x odd TT on {np.mean(ev > 10*od):.3f} of the lower-half shells"
              f" (median even/odd {np.median(ev/np.maximum(od, 1e-300)):.3e}); even finite {d['tt_finite']}")
        r["Q3_last"] = dict(frac_even_gt_10odd=float(np.mean(ev > 10*od)),
                            median_ratio=float(np.median(ev/np.maximum(od, 1e-300))))
    for b, r in res["bg"].items():
        print(b, {k: v for k, v in r.items() if not isinstance(v, list)})


def figures(res, out):
    import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    pairs = list(res["pairs"])
    if pairs:
        fig, axs = plt.subplots(3, len(pairs), figsize=(max(8.0, 2.1*len(pairs)), 7.5), squeeze=False)
        fig.subplots_adjust(left=0.1, right=0.98, bottom=0.07, top=0.96, hspace=0.32, wspace=0.35)
        for j, p in enumerate(pairs):
            r = res["pairs"][p]
            cols = fs.series_colors(len(r["dumps"]))
            ax = axs[0, j]
            for d, c in zip(r["dumps"], cols):
                k = np.array(d["k"])
                ax.loglog(k, d["delta_lin"], color=c, ls="--", lw=1.0)
                ax.loglog(k, d["delta_nr"], "o", color=c, ms=2.5, label=f"t = {d['time']:.2f}")
            ax.set_title(p, fontsize=10)
            ax.set_ylabel(r"$\Delta_\mathcal{R}$ (odd part; dashed: linear)")
            ax.legend(fontsize=7, ncol=2)
            ax = axs[1, j]
            for d, c in zip(r["dumps"][1:], cols[1:]):
                ax.semilogx(d["k"], np.array(d["paired"]) - 1, "o-", color=c, ms=2, lw=0.8)
            ax.axhline(0, **fs.GUIDE)
            ax.set_ylabel("paired ratio - 1")
            ax = axs[2, j]
            for d, c in zip(r["dumps"], cols):
                ax.loglog(d["tt_k"], np.array(d["tt_g_even"]) + 1e-40, color=c, lw=1.0)
                ax.loglog(d["tt_k"], np.array(d["tt_g_odd"]) + 1e-40, color=c, lw=0.8, ls=":")
            ax.set_xlabel(r"$k$ (code units)")
            ax.set_ylabel(r"TT power of $\tilde\gamma_{ij}$: even (solid), odd (dotted)")
        fs.save(fig, os.path.join(out, "fig_pairs"))
        plt.close(fig)
        fig, axs = plt.subplots(1, 2, figsize=(8, 3.2))
        fig.subplots_adjust(left=0.1, right=0.98, bottom=0.15, top=0.92, wspace=0.3)
        for p, c in zip(pairs, fs.series_colors(len(pairs))):
            for tag, ls in (("p", "-"), ("m", "--")):
                cc = res["pairs"][p]["con"].get(tag)
                if cc:
                    axs[0].semilogy(cc["time"], cc["H_ratio"], color=c, ls=ls, label=f"{p} {tag}")
                    axs[1].semilogy(cc["time"], cc["M_ratio"], color=c, ls=ls)
        axs[0].set_ylabel(r"$\langle|H|/[H]\rangle$")
        axs[1].set_ylabel(r"$\langle|M|/[M]\rangle$")
        for ax in axs:
            ax.set_xlabel("t (code)")
        axs[0].legend(fontsize=7, ncol=2)
        fs.save(fig, os.path.join(out, "fig_constraints"))
        plt.close(fig)
    bgs = [b for b in res["bg"] if "vs" not in b]
    if bgs:
        fig, axs = plt.subplots(2, 1, figsize=(6, 5), sharex=True)
        fig.subplots_adjust(left=0.13, right=0.97, bottom=0.1, top=0.96, hspace=0.08)
        for b, c in zip(bgs, fs.series_colors(len(bgs))):
            r = res["bg"][b]
            axs[0].plot(r["N"], r["eta_run"], color=c, label=b)
            axs[0].plot(r["N"], r["eta_in"], color="k", lw=0.8, ls="--")
            axs[1].semilogy(r["N"], np.abs(np.array(r["eta_run"]) - np.array(r["eta_in"])) + 1e-16, color=c)
        axs[0].set_ylabel(r"$\eta_H$ (run; dashed input)")
        axs[1].set_ylabel(r"$|\eta_{\rm run} - \eta_{\rm in}|$")
        axs[1].set_xlabel(r"$N - N_{\rm in}$")
        axs[0].legend(fontsize=7)
        fs.save(fig, os.path.join(out, "fig_bg_runs"))
        plt.close(fig)


if __name__ == "__main__":
    main()
