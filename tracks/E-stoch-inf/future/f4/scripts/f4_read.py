#!/usr/bin/env python3
"""Reading of the F4.1 processor runs (JOURNAL entry 2, predictions P1-P8) against the references.

For each run directory <RUN>/<name>/ (outputs of scripts/run_list.sh) and its deck json in inputs/:
- R^NR per injected mode at every dump: the linear extraction of repro/figs dumppass.py,
  R = c[chi]/(2<chi>) + (1/4) nhat_i nhat_j c[gt_ij] + (H_b/Pi_b) c[phi], H_b = -<K>/(3<alpha>)
  (coefficients by nrpic.scalar_field.analyse at the cell centres);
- the realisation's own linear field c_lin = L^-3/2 W R_k alpha_n from the dump's `.modes`
  (lockstep) and the draws of nrpic.scalar_field.mode_alpha (seed of the deck, dof 0, epoch 0);
- per shell: Delta_NR = k^3 L^3 <|c_NR|^2>/(2 pi^2) and the paired ratio sum|c_NR|^2/sum|c_lin|^2;
- the lockstep R_k against f4ref.MSReference with the deck's table (same potential) at the dump's
  ln a, and the sharp-kink reference and the exact formula (late time);
- the background (H, eps1 of the `.modes` header against f4ref), the constraint records.

    python3 f4_read.py --run RUNDIR --names S32_w02_c10,... --out OUTDIR [--workers 4]

Writes OUTDIR/f4_read.json and the figures fig_f4_paired, fig_f4_step, fig_f4_ref, fig_f4_con."""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../../../../python")))
import f4ref as F  # noqa: E402
from nrpic import scalar_field as sf  # noqa: E402

L = 2.0*np.pi
GP = (("gxx", 0, 0, 1.0), ("gyy", 1, 1, 1.0), ("gzz", 2, 2, 1.0),
      ("gxy", 0, 1, 2.0), ("gxz", 0, 2, 2.0), ("gyz", 1, 2, 2.0))



def run_dir(runs, name):
    """The directory <run>/<name> among the comma-separated run directories."""
    for r in runs.split(","):
        d = os.path.join(r, name)
        if os.path.isdir(d):
            return d
    raise FileNotFoundError(name)

def read_modes(path):
    hdr = {}
    with open(path) as fp:
        for line in fp:
            if not line.startswith("#"):
                break
            w = line[1:].split()
            for i in range(len(w) - 1):
                try:
                    hdr.setdefault(w[i], float(w[i + 1]))
                except ValueError:
                    pass
    d = np.atleast_2d(np.loadtxt(path))
    return hdr, d[:, 0].astype(np.int64), d[:, 1] + 1j*d[:, 2], d[:, 3] + 1j*d[:, 4]


def window(k, a, hub):
    return 0.5*(1.0 + np.tanh(5.0*np.log(a*hub/np.asarray(k, float))))


def read_run(rundir, case, seed):
    n, n2 = sf.mode_set(case["nmax2"])
    alpha = sf.mode_alpha(seed, 0, 0, n)
    nhat = n/np.sqrt(n2)[:, None]
    shells, inv = np.unique(n2, return_inverse=True)
    out = []
    for dpath in sorted(glob.glob(os.path.join(rundir, "f4.sf.*.dump"))):
        d = sf.read_dump(dpath)
        f = d["fields"]
        m = {v: float(f[v].mean()) for v in ("chi", "K", "alpha", "Pi", "phi")}
        hb = -m["K"]/(3.0*m["alpha"])
        c_chi, _ = sf.analyse(f["chi"], n)
        c_phi, _ = sf.analyse(f["phi"], n)
        cr = c_chi/(2.0*m["chi"]) + (hb/m["Pi"])*c_phi
        for name, i, j, w in GP:
            cg, _ = sf.analyse(f[name], n)
            cr = cr + 0.25*w*nhat[:, i]*nhat[:, j]*cg
        hdr, mn2, mr, mdr = read_modes(dpath[:-len(".dump")] + ".modes")
        idx = np.searchsorted(mn2, n2)
        k = np.sqrt(n2.astype(float))
        wk = window(k, hdr["a"], hdr["H"])
        clin = L**-1.5*wk*mr[idx]*alpha
        pnr = np.bincount(inv, weights=np.abs(cr)**2)
        plin = np.bincount(inv, weights=np.abs(clin)**2)
        cnt = np.bincount(inv)
        ks = np.sqrt(shells.astype(float))
        delta_nr = ks**3*L**3*(pnr/cnt)/(2*np.pi**2)
        delta_lock = ks**3*np.abs(mr[np.searchsorted(mn2, shells)])**2/(2*np.pi**2)
        con = None
        out.append(dict(time=d["time"], cycle=d["cycle"], a=hdr["a"], H=hdr["H"], eps1=hdr["eps1"],
                        eps2=hdr["eps2"], mean_phi=m["phi"], mean_Pi=m["Pi"], phi_b=hdr.get("phi_b"),
                        shells=shells.tolist(), count=cnt.tolist(), paired=(pnr/plin).tolist(),
                        delta_nr=delta_nr.tolist(), delta_lock=delta_lock.tolist(),
                        mean_abs_alpha2=(np.bincount(inv, weights=np.abs(alpha)**2)/cnt).tolist(),
                        W=window(ks, hdr["a"], hdr["H"]).tolist(), con=con))
    conf = os.path.join(rundir, "f4.sf.con.hst")
    con = np.atleast_2d(np.loadtxt(conf)) if os.path.exists(conf) else None
    return out, con


def reference_at(case, n2_shells, dn_list, kind):
    """Delta_R per shell from f4ref at e-folds N* + dn (code-unit wave numbers |n|)."""
    if kind == "table":
        pot = F.Potential("table", delta=case["delta_planck"])
    else:
        pot = F.Potential("sharp")
    ref = F.MSReference(pot, phi_star=case["phi_star_planck"])
    ks = np.sqrt(np.asarray(n2_shells, float))
    res = {}
    for dn in dn_list:
        vals = []
        for k in ks:
            r, _ = ref.mode(k, [ref.n_star + dn])
            vals.append((k*ref.h_star)**3*abs(r[0])**2/(2*np.pi**2))
        res[dn] = np.array(vals)
    st = {dn: ref.state(ref.n_star + dn) for dn in dn_list}
    return res, st, ref


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--names", required=True)
    ap.add_argument("--inputs", default=os.path.join(HERE, "..", "inputs"))
    ap.add_argument("--decks", default="")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    names = a.names.split(",")
    decks = dict(x.split(":") for x in a.decks.split(",")) if a.decks else {}
    res = {}
    for name in names:
        case = json.load(open(os.path.join(a.inputs, decks.get(name, name) + ".json")))
        dumps, con = read_run(run_dir(a.run, name), case, case["seed"])
        if not dumps:
            res[name] = dict(error="no dumps")
            continue
        dn_list = [float(np.log(dd["a"])) for dd in dumps]
        ref_t, st_t, ref = reference_at(case, dumps[-1]["shells"], dn_list, "table")
        ref_s, _, refs = reference_at(case, dumps[-1]["shells"], [dn_list[-1], 9.0], "sharp")
        k0 = case["k0_code"]
        kap = np.sqrt(np.asarray(dumps[-1]["shells"], float))/k0
        rr = dict(case=case, dumps=[])
        for dd, dn in zip(dumps, dn_list):
            lock = np.array(dd["delta_lock"])
            reft = ref_t[dn]
            e = dict(time=dd["time"], dn=dn, paired=dd["paired"],
                     lock_over_ref_minus1=(lock/reft - 1).tolist(),
                     H_rel=float(dd["H"]/(st_t[dn]["H"]/ref.h_star) - 1),
                     eps1_rel=float(dd["eps1"]/st_t[dn]["eps1"] - 1),
                     phi_rel=float(dd["mean_phi"]/(st_t[dn]["phi"]/F.SQ8PI) - 1),
                     phib_rel=float(dd["phi_b"]/(st_t[dn]["phi"]/F.SQ8PI) - 1) if dd["phi_b"] else None,
                     nr_over_ref_table=(np.array(dd["delta_nr"])/reft).tolist(),
                     mean_abs_alpha2=dd["mean_abs_alpha2"], count=dd["count"], W=dd["W"])
            rr["dumps"].append(e)
        last = dumps[-1]
        cnt = np.array(last["count"], float)
        a2 = np.array(last["mean_abs_alpha2"])
        nr = np.array(last["delta_nr"])
        rr["last"] = dict(kap=kap.tolist(), shells=last["shells"], count=last["count"],
                          delta_nr=last["delta_nr"], ref_table=ref_t[dn_list[-1]].tolist(),
                          ref_sharp=ref_s[dn_list[-1]].tolist(), ref_sharp_late=ref_s[9.0].tolist(),
                          exact=(F.P_IR*F.p_paper(kap)).tolist(),
                          nr_over_ref_sharp=(nr/ref_s[dn_list[-1]]).tolist(),
                          nr_over_ref_sharp_over_alpha2=(nr/ref_s[dn_list[-1]]/a2).tolist(),
                          tol_exact_leg=(0.01 + 3/np.sqrt(cnt)).tolist(),
                          chi2_half=float(np.sum(((nr/ref_s[dn_list[-1]] - 1)**2*cnt)[
                              np.asarray(last["shells"]) <= case["nmax2"]//4])),
                          ndof_half=int(np.sum(np.asarray(last["shells"]) <= case["nmax2"]//4)))
        if con is not None:
            rr["con"] = dict(time=con[:, 0].tolist(), H_rel=con[:, 3].tolist(), M_rel=con[:, 6].tolist(),
                             H_rms=con[:, 13].tolist(), M_rms=con[:, 14].tolist())
        res[name] = rr
    with open(os.path.join(a.out, "f4_read.json"), "w") as fp:
        json.dump(res, fp, indent=1, default=float)
    summary(res)
    ladder(res, a.out)
    figures(res, a.out)


def ladder(res, out):
    """Per-shell changes of the NR power (last dump) between members of the same box and seed:
    the cfl ladder at w = 0.02 and the smoothing pair at cfl 0.025."""
    pairs = [("S32_w02_c10", "S32_w02_c05"), ("S32_w02_c05", "S32_w02_c025"),
             ("S32_w02_c10", "S32_w02_c025"), ("S32_w01_c025", "S32_w02_c025"),
             ("R32b_w02_c05", "R32b_w02_c025"), ("S64_w02_c05", "S32_w02_c025")]
    lad = {}
    for a, b in pairs:
        if a in res and b in res and "error" not in res[a] and "error" not in res[b]:
            # common shells (a mesh pair has more shells on the finer mesh)
            sa, sb = np.array(res[a]["last"]["shells"]), np.array(res[b]["last"]["shells"])
            sh = np.intersect1d(sa, sb)
            ia, ib = np.searchsorted(sa, sh), np.searchsorted(sb, sh)
            va = np.array(res[a]["last"]["delta_nr"])[ia]
            vb = np.array(res[b]["last"]["delta_nr"])[ib]
            ra = np.array(res[a]["last"]["ref_table"])[ia]
            rb = np.array(res[b]["last"]["ref_table"])[ib]
            lad[f"{a}/{b}"] = dict(shells=sh.tolist(), max_abs=float(np.abs(va/vb - 1).max()),
                                   per_shell=(va/vb - 1).tolist(),
                                   ref_ratio_minus1=(ra/rb - 1).tolist(),
                                   nr_minus_ref_change_max=float(np.abs(va/vb - ra/rb).max()))
            print(f"ladder {a}/{b}: max |P_a/P_b - 1| = {lad[f'{a}/{b}']['max_abs']:.3e}; "
                  f"against the reference's own ratio: {lad[f'{a}/{b}']['nr_minus_ref_change_max']:.3e}")
    with open(os.path.join(out, "f4_ladder.json"), "w") as fp:
        json.dump(lad, fp, indent=1)


def summary(res):
    for name, rr in res.items():
        if "error" in rr:
            print(name, rr["error"])
            continue
        last = rr["dumps"][-1]
        p = np.array(last["paired"])
        sh = np.array(rr["last"]["shells"])
        nm2 = rr["case"]["nmax2"]
        lk = np.array(last["lock_over_ref_minus1"])
        print(f"{name}: t={last['time']:.3f} dn={last['dn']:.4f} paired max|r-1|={np.abs(p-1).max():.3e} "
              f"(|n|^2<={nm2//4}: {np.abs(p-1)[sh <= nm2//4].max():.3e}) lock/ref-1 max={np.abs(lk).max():.3e} "
              f"H_rel={last['H_rel']:.2e} eps1_rel={last['eps1_rel']:.2e} phi_rel={last['phi_rel']:.2e} "
              f"chi2_half={rr['last']['chi2_half']:.2f}/{rr['last']['ndof_half']}")


def figures(res, out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle as fs
    fs.use_style()
    # one style per member: colour by step and smoothing (box S), yellow for box R; the first box R run (on box
    # S's table, JOURNAL entry 6) in grey
    sty = {"S32_w02_c10": dict(color=fs.PAL["red"], marker="o", ls="-"),
           "S32_w02_c05": dict(color=fs.PAL["blue"], marker="o", ls="-"),
           "S32_w02_c025": dict(color=fs.PAL["green"], marker="o", ls="-"),
           "S32_w01_c025": dict(color=fs.PAL["orange"], marker="o", ls="-"),
           "R32_w02_c05": dict(color="0.6", marker="x", ls=":"),
           "R32b_w02_c05": dict(color=fs.PAL["yellow"], marker="o", ls="-"),
           "R32b_w02_c025": dict(color=fs.PAL["yellow"], marker="s", ls="--", mfc="none"),
           "S64_w02_c05": dict(color="k", marker="d", ls="-")}

    def st(name):
        return sty.get(name, dict(color="k", marker="o", ls="-"))

    def lab(name):
        return name + (" (box S table)" if name == "R32_w02_c05" else "")

    # paired leg and lockstep against reference, last dump
    fig = plt.figure(figsize=(fs.FULL_WIDTH, 5.8))
    ax1 = fig.add_axes([0.10, 0.50, 0.86, 0.38])
    ax2 = fig.add_axes([0.10, 0.08, 0.86, 0.34])
    for name, rr in res.items():
        if "error" in rr:
            continue
        last = rr["dumps"][-1]
        kap = rr["last"]["kap"]
        ax1.semilogx(kap, np.abs(np.array(last["paired"]) - 1) + 1e-12, ms=3, label=lab(name), **st(name))
        ax2.semilogx(kap, np.abs(np.array(last["lock_over_ref_minus1"])) + 1e-16, ms=3, **st(name))
    for ax in (ax1, ax2):
        ax.set_yscale("log")
    ax1.axhline(0.02, **fs.GUIDE)
    ax1.axhline(0.01, **fs.THIN)
    ax1.set_ylabel(r"$|P_{\rm NR}/P_{\rm lin,own} - 1|$")
    fig.legend(*ax1.get_legend_handles_labels(), loc="upper center", ncol=4, frameon=False, fontsize=7.5)
    ax2.set_ylabel(r"$|\,|R_k^{\rm lock}|^2/|R_k^{\rm ref}|^2 - 1|$")
    ax2.set_xlabel(r"$k/k_0$")
    ax2.axhline(1e-3, **fs.GUIDE)
    fs.save(fig, os.path.join(out, "fig_f4_paired"))
    plt.close(fig)
    # spectra against references, last dump
    fig = plt.figure(figsize=(fs.FULL_WIDTH, 5.4))
    ax1 = fig.add_axes([0.10, 0.56, 0.86, 0.40])
    ax2 = fig.add_axes([0.10, 0.09, 0.86, 0.38])
    kk = np.logspace(-2, np.log10(30), 800)
    ax1.loglog(kk, F.P_IR*F.p_paper(kk), color=fs.PAL["blue"], label="exact formula")
    for name, rr in res.items():
        if "error" in rr:
            continue
        lr = rr["last"]
        c = st(name)["color"]
        mk = st(name)["marker"]
        ax1.loglog(lr["kap"], lr["delta_nr"], mk, ms=3, color=c, mfc=st(name).get("mfc", c),
                   label=f"{lab(name)} (NR, t = {rr['dumps'][-1]['time']:.1f})")
        ax1.loglog(lr["kap"], lr["ref_sharp"], "+", ms=4, color=c, alpha=0.6)
        r = np.array(lr["nr_over_ref_sharp"]) - 1
        tol = np.array(lr["tol_exact_leg"])
        ax2.semilogx(lr["kap"], r, mk, ms=3, color=c, mfc=st(name).get("mfc", c))
        ax2.semilogx(lr["kap"], tol, "-", lw=1, color=c, alpha=0.5)
        ax2.semilogx(lr["kap"], -tol, "-", lw=1, color=c, alpha=0.5)
    ax1.set_ylabel(r"$\Delta_\mathcal{R}$")
    ax1.legend(loc="lower right", frameon=False, fontsize=8)
    ax2.axhline(0, **fs.THIN)
    ax2.set_ylim(-1.5, 1.5)
    ax2.set_xlabel(r"$k/k_0$")
    ax2.set_ylabel(r"$P_{\rm NR}/P_{\rm ref} - 1$ (one seed)")
    fs.save(fig, os.path.join(out, "fig_f4_ref"))
    plt.close(fig)
    # step ladder and smoothing pairs: NR power changes between members of one seed, with the reference's own
    # change (lines without markers) where the members differ in w
    fig = plt.figure(figsize=(fs.FULL_WIDTH, 3.6))
    ax = fig.add_axes([0.09, 0.14, 0.88, 0.70])
    pairs = [("S32_w02_c10", "S32_w02_c025"), ("S32_w02_c05", "S32_w02_c025"), ("S32_w01_c025", "S32_w02_c025"),
             ("R32b_w02_c05", "R32b_w02_c025"), ("S64_w02_c05", "S32_w02_c025")]
    for a, b in pairs:
        if a not in res or b not in res or "error" in res[a] or "error" in res[b]:
            continue
        sa, sb = np.array(res[a]["last"]["shells"]), np.array(res[b]["last"]["shells"])
        sh = np.intersect1d(sa, sb)
        ia, ib = np.searchsorted(sa, sh), np.searchsorted(sb, sh)
        va = np.array(res[a]["last"]["delta_nr"])[ia]
        vb = np.array(res[b]["last"]["delta_nr"])[ib]
        kap = np.array(res[a]["last"]["kap"])[ia]
        ax.loglog(kap, np.abs(va/vb - 1) + 1e-16, ms=3, label=f"{a} / {b} - 1", **st(a))
        if res[a]["case"]["w"] != res[b]["case"]["w"]:
            ra = np.array(res[a]["last"]["ref_table"])[ia]
            rb = np.array(res[b]["last"]["ref_table"])[ib]
            ax.loglog(kap, np.abs(ra/rb - 1) + 1e-16, "-", lw=2.5, color=st(a)["color"], alpha=0.35,
                      label="reference (route 3): same pair")
    ax.set_xlabel(r"$k/k_0$")
    ax.set_ylabel("relative change of shell power")
    fig.legend(*ax.get_legend_handles_labels(), loc="upper center", ncol=3, frameon=False, fontsize=7.5)
    fs.save(fig, os.path.join(out, "fig_f4_step"))
    plt.close(fig)
    # constraints
    fig = plt.figure(figsize=(fs.FULL_WIDTH, 3.4))
    ax1 = fig.add_axes([0.08, 0.14, 0.40, 0.68])
    ax2 = fig.add_axes([0.57, 0.14, 0.40, 0.68])
    kinks = set()
    for name, rr in res.items():
        if "con" not in rr:
            continue
        s_ = dict(st(name))
        s_.pop("marker", None)
        s_.pop("mfc", None)
        ax1.semilogy(rr["con"]["time"], rr["con"]["H_rel"], label=lab(name), **s_)
        ax2.semilogy(rr["con"]["time"], rr["con"]["M_rel"], **s_)
        kinks.add(round(rr["case"]["dn_kink"], 3))
    for kk_ in kinks:
        ax1.axvline(kk_, **fs.MASK_LINE)
        ax2.axvline(kk_, **fs.MASK_LINE)
    fig.legend(*ax1.get_legend_handles_labels(), loc="upper center", ncol=4, frameon=False, fontsize=7.5)
    ax1.set_xlabel("t (code, about N - N*)")
    ax1.set_ylabel(r"$\langle |H|/[H] \rangle$")
    ax2.set_xlabel("t (code, about N - N*)")
    ax2.set_ylabel(r"$\langle |M|/[M] \rangle$")
    fs.save(fig, os.path.join(out, "fig_f4_con"))
    plt.close(fig)


if __name__ == "__main__":
    main()
