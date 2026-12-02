#!/usr/bin/env python3
"""Registered reconstruction and background checks of future/sigw_prep (JOURNAL entry 1, predictions P1-P7).

    python3 reconstruct.py OUT [--models caseI,largeNG] [--workers 4] [--meshes 32,64,128,256]

For each model (amplitude 1e-3 of its table row): the normalisation D = N_in - N_CMB (entry 1.3), the row check at
other amplitudes (P4), the spectrum and its slopes (P5), the join width (P7), an alternative normalisation (D = 40,
V rescaled), the code units, the tables (spacing h from 20 nodes per narrowest join, and h/2, 2h), the background
in the table and in the exact potential against eta(N) (P1, P2), the peak in the table background for the three
spacings (P6), the mode files of the meshes. Writes OUT/<model>/*.txt (tables, mode files), OUT/results.json and the
figures OUT/fig_*.png|pdf."""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.integrate import solve_ivp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sigw_model as S  # noqa: E402

N_STAR = -2.0          # U:L480
N_STOP = 5.0           # U:L480 "end around N = 5"
TARGET = 1e-3
KMIN = 0.22            # U:L478
D_ANCHOR = 2.0         # entry 2: N_CMB = N* = -2
ROWS_FIT_W = {"largeNG": True}   # entry 3: join width fitted to the row (not printed for large NG)
EPS_ANCHOR = S.EPS_CMB           # eps at the anchor; --package sets the published package's value
# --package (lead batch 70, decision 0080 item 3; JOURNAL entry 7): the joins and anchor of the published data package
# of arXiv:2604.03628 as read by the knowledge base (origin/kb/main:tracks/kb/lead_b69/PACKAGE.md section 3, run
# kb-20261202-203720-367fd47): three tanh joins of width 0.200, Delta N = 0.5978 (third join one e-fold later),
# anchor phi = 3.5, dphi/dN = -0.113137 (eps = 0.0064) 7.000 e-folds before N_in, V(3.5) = 3.17675e-9; no width fit,
# no rescaling of V.
PKG = {"largeNG": dict(w=0.200, dn=0.5978, D=7.0, eps=0.0064, v=3.17675e-9)}
USE_PKG = False


def shells(nmax2):
    nmax = int(np.floor(np.sqrt(nmax2) + 1e-9))
    r = np.arange(0, nmax + 1)
    n2 = (r[:, None, None]**2 + r[None, :, None]**2 + r[None, None, :]**2).ravel()
    return np.unique(n2[(n2 >= 1) & (n2 <= nmax2)])


# ---------------------------------------------------------------- worker functions (picklable)
_BG = {}


def _bg(name, dn, D, w=0.5, v_cmb=S.V_CMB):
    key = (name, dn, D, w, v_cmb)
    if key not in _BG:
        _BG[key] = S.Background(S.Model(name, dn, w), D, v_cmb=v_cmb, eps_cmb=EPS_ANCHOR)
    return _BG[key]


def w_peak(args):
    name, dn, D, w, v_cmb = args
    try:
        bg = _bg(name, dn, D, w, v_cmb)
        if bg.n_max < S.late_n(bg.model):
            return (float("nan"), float("nan"))     # inflation ends before the modes freeze (large D)
        return S.peak(bg)
    except RuntimeError:
        return (float("nan"), float("nan"))


def w_power(args):
    name, dn, D, w, v_cmb, kap = args
    bg = _bg(name, dn, D, w, v_cmb)
    return float(S.power(bg, kap, S.late_n(bg.model))[0])


def w_modes(args):
    name, dn, D, w, v_cmb, kaps, fac = args
    bg = _bg(name, dn, D, w, v_cmb)
    out = []
    for kap in kaps:
        r, d = S.ms_mode(bg, kap, [N_STAR])
        out.append((r[0]*fac, d[0]*fac))
    return out


def solve_w(name, dn, pool):
    """Join width w (all joins) such that the tree-level peak at the row's Delta N equals TARGET with the anchor at
    N* (D = D_ANCHOR, V_CMB as printed): the large-NG row (entry 3), whose widths are not printed."""
    from scipy.optimize import brentq
    grid = [0.02, 0.04, 0.06, 0.09, 0.13, 0.18, 0.25, 0.35, 0.5]
    pk = list(pool.map(w_peak, [(name, dn, D_ANCHOR, w, S.V_CMB) for w in grid]))
    f = np.log10(np.array([p[1] for p in pk])/TARGET)
    rec = dict(grid=grid, log10_pmax_over_target=f.tolist(), kpeak=[p[0] for p in pk])
    fin = np.isfinite(f)
    idx = np.nonzero((np.sign(f[:-1]) != np.sign(f[1:])) & fin[:-1] & fin[1:])[0]
    if idx.size == 0:
        return None, rec
    a, b = grid[idx[0]], grid[idx[0] + 1]
    w = brentq(lambda x: np.log10(w_peak((name, dn, D_ANCHOR, x, S.V_CMB))[1]/TARGET), a, b, xtol=1e-7)
    return w, rec


def solve_D(name, dn, pool, w=0.5):
    """Bisection on D in [0.5, 80] of log10 P_max(D) = log10 TARGET, peaks evaluated in parallel on a bracket grid
    first."""
    grid = [0.5, 1, 2, 3, 5, 8, 12, 20, 30, 45, 60, 80]
    pk = list(pool.map(w_peak, [(name, dn, float(d), w, S.V_CMB) for d in grid]))
    f = np.log10(np.array([p[1] for p in pk])/TARGET)
    rec = dict(grid=grid, log10_pmax_over_target=f.tolist(), kpeak=[p[0] for p in pk])
    fin = np.isfinite(f)
    idx = np.nonzero((np.sign(f[:-1]) != np.sign(f[1:])) & fin[:-1] & fin[1:])[0]
    if idx.size == 0:
        return None, rec
    from scipy.optimize import brentq
    a, b = grid[idx[0]], grid[idx[0] + 1]
    d = brentq(lambda m: np.log10(w_peak((name, dn, m, w, S.V_CMB))[1]/TARGET), a, b, xtol=1e-6)
    return d, rec


def exact_background(cu, n_end):
    """KG in N in the EXACT reconstructed potential (V'/V at N(phi) from the trajectory, no table): P1."""
    def vprime_over_v(p):
        n = cu.n_of_phi(np.atleast_1d(p))
        return float(cu.dv_code(n)[0]/(cu.v0 + cu.v_minus_v0(n)[0]))

    def rhs(n, y):
        p, q = y
        e = 4.0*np.pi*q*q
        return [q, -(3.0 - e)*(q + vprime_over_v(p)/(8.0*np.pi))]

    sol = solve_ivp(rhs, (cu.n_star, n_end), [cu.phi0, cu.dphidn0], method="DOP853", rtol=1e-11, atol=1e-15,
                    dense_output=True, max_step=0.01)
    return sol, vprime_over_v


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--models", default="caseI,largeNG")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--meshes", default="32,64,128,256")
    ap.add_argument("--figures-only", default="", help="remake the figures from RUNDIR (results.json, npz) into out")
    ap.add_argument("--package", action="store_true", help="joins and anchor of the published data package (large NG)")
    a = ap.parse_args()
    global EPS_ANCHOR, USE_PKG
    if a.package:
        assert a.models == "largeNG", "--package holds the large-NG row only"
        USE_PKG = True
        EPS_ANCHOR = PKG["largeNG"]["eps"]
    os.makedirs(a.out, exist_ok=True)
    if a.figures_only:
        res, src = {}, {}
        for d in a.figures_only.split(","):
            rr = json.load(open(os.path.join(d, "results.json")))
            for k, v in rr.items():
                if k in a.models.split(","):
                    res[k], src[k] = v, d
        figures(res, a.out, src=src)
        with open(os.path.join(a.out, "results_merged.json"), "w") as fp:
            json.dump(res, fp, indent=1, default=float)
        return
    res = {}
    t0 = time.time()
    with ProcessPoolExecutor(a.workers) as pool:
        for name in a.models.split(","):
            r = {}
            dn = float(S.delta_n_row(name, TARGET))
            pkg = PKG.get(name) if USE_PKG else None
            if pkg:
                r["delta_n_row_formula"] = dn
                dn = pkg["dn"]
                r["package"] = dict(pkg, source="origin/kb/main:tracks/kb/lead_b69/PACKAGE.md section 3")
            r["delta_n"] = dn
            # ---- join width: U:L178 for the mild rows; fitted to the row's peak for large NG (entry 3)
            if pkg:
                w = pkg["w"]
                r["w_note"] = "package: joins of width 0.200 (kb lead_b69 PACKAGE.md)"
            elif ROWS_FIT_W.get(name):
                w, wrec = solve_w(name, dn, pool)
                r["solve_w"] = wrec
                if w is None:
                    w = 0.5
                    r["w_note"] = "no width in [0.02, 0.5] gives the row's peak; 0.5 kept"
                else:
                    r["w_note"] = "fitted: peak at the row's Delta N(1e-3) = 1e-3 with the anchor at N*, V_CMB printed"
            else:
                w = 0.5
                r["w_note"] = "U:L178"
            r["w"] = float(w)
            # ---- normalisation (P3)
            if pkg:
                r["solve_D"], r["D_root"] = None, None
                D = pkg["D"]
                pk = w_peak((name, dn, D, w, pkg["v"]))
                v_cmb = pkg["v"]
                r["normalisation"] = (f"package anchor: phi = 3.5, eps = {pkg['eps']}, V = {pkg['v']:.6e} at "
                                      f"N_in - {D:g}; V not rescaled (tree-level peak {pk[1]:.6e})")
            else:
                Dfit, rec = solve_D(name, dn, pool, w)
                r["solve_D"] = rec
                r["D_root"] = Dfit
                # entry 2: the anchor of U at the start of U's lattice, N_CMB = N* = -2 (D = 2), V rescaled to the target
                D = D_ANCHOR
                pk = w_peak((name, dn, D, w, S.V_CMB))
                v_cmb = S.V_CMB*TARGET/pk[1]
                r["normalisation"] = (f"D = {D_ANCHOR} (anchor of U:L260-264 at N* = -2, the start of U's lattice, "
                                      f"U:L480); V_CMB rescaled by {TARGET/pk[1]:.6f} to put the tree-level peak at "
                                      f"{TARGET:g}")
            r["pmax_unrescaled"] = pk[1]
            r["D"], r["v_cmb"] = float(D), float(v_cmb)
            bg = _bg(name, dn, D, w, v_cmb)
            kp, pmax = S.peak(bg)
            r["peak"] = dict(k_over_kref=kp, pmax=pmax)
            print(f"[{time.time()-t0:7.1f}s] {name}: dN = {dn:.4f} D = {D:.5f} peak {pmax:.6e} at {kp:.4f}",
                  flush=True)
            # ---- row check at the other amplitudes (P4)
            amps = [1e-4, 1e-3, 1e-2, 1e-1, 1.0]
            dns = [float(S.delta_n_row(name, p)) for p in amps]
            pk = list(pool.map(w_peak, [(name, x, D, w, v_cmb) for x in dns]))
            pm = np.array([p[1] for p in pk])
            slope = np.polyfit(np.log10(pm[:4]), dns[:4], 1)
            r["row_check"] = dict(amps=amps, delta_n=dns, pmax=pm.tolist(), kpeak=[p[0] for p in pk],
                                  log10_ratio=np.log10(pm/np.array(amps)).tolist(),
                                  fitted_slope_1e4_1e1=float(slope[0]), fitted_intercept=float(slope[1]),
                                  growth_law_slope=float(np.log(10.0)/(2.0*(2.0*S.ROWS[name]["etas"][1] - 3.0))))
            # ---- join width (P7)
            pw = list(pool.map(w_peak, [(name, dn, D, ww, v_cmb) for ww in (0.5*w, 2.0*w)]))
            r["join_width"] = dict(w=[0.5*w, w, 2.0*w], pmax=[pw[0][1], pmax, pw[1][1]],
                                   kpeak=[pw[0][0], kp, pw[1][0]])
            # ---- spectrum (P5) and alternative normalisation D = 40
            kap = np.exp(np.linspace(np.log(0.04), np.log(120.0), 140))
            spec = np.array(list(pool.map(w_power, [(name, dn, D, w, v_cmb, k) for k in kap])))
            if pkg:                  # the alternative normalisation is not part of the package rebuild
                v40 = float("nan")
                spec40 = np.full_like(spec, np.nan)
            else:
                pk40 = w_peak((name, dn, 40.0, w, S.V_CMB))
                v40 = S.V_CMB*TARGET/pk40[1]
                spec40 = np.array(list(pool.map(w_power, [(name, dn, 40.0, w, v40, k) for k in kap])))
            lk, lp = np.log(kap), np.log(spec)
            slope_k = np.gradient(lp, lk)
            r["spectrum"] = dict(kappa=kap.tolist(), P=spec.tolist(), P_D40=spec40.tolist(), slope=slope_k.tolist(),
                                 v_cmb_D40=float(v40))
            ip = int(np.argmax(spec))
            above = (kap > 2*kp) & (kap < 20*kp)
            kdip = float(kap[:ip][np.argmin(spec[:ip])])
            grow = (kap > 3*kdip) & (kap < kp/1.5)
            r["slopes"] = dict(uv_mean_2_20kpeak=float(np.mean(slope_k[above])) if above.any() else None,
                               uv_min=float(slope_k[ip:].min()),
                               ir_max_after_dip=float(slope_k[grow].max()) if grow.any() else None,
                               k_ir_max=float(kap[grow][np.argmax(slope_k[grow])]) if grow.any() else None,
                               ir_max_including_dip=float(slope_k[:ip].max()),
                               dip_k=kdip, dip_P=float(spec[:ip].min()))
            if name == "largeNG":
                late = kap > 30*kp
                r["slopes"]["plateau_mean_slope_above_30kpeak"] = float(np.mean(slope_k[late])) if late.any() else None
                r["slopes"]["steep_mean_slope_1p5_4kpeak"] = float(np.mean(slope_k[(kap > 1.5*kp) & (kap < 4*kp)]))
            r["shape_D40_over_D"] = dict(max_abs_rel=float(np.max(np.abs(spec40/spec - 1.0))))
            print(f"[{time.time()-t0:7.1f}s] {name}: row, joins, spectrum done", flush=True)
            # ---- code units
            cu = S.CodeUnits(bg, N_STAR, n_lo=N_STAR - 1.0, n_hi=N_STOP + 2.0)
            L = cu.length(KMIN)
            tl = cu.time_of_n([0.0, dn] + [float(x) for x in bg.model.joins[2:]] + [N_STOP])
            r["code"] = dict(n_star=N_STAR, h_star_planck=cu.h_star, eps_star=cu.eps_star, v0=cu.v0, kref=cu.kref,
                             L=L, phi0=cu.phi0, pi0=cu.pi0, t_of_n=dict(zip(
                                 ["N_in", "N_end"] + [f"N_j{i}" for i in range(2, bg.model.joins.size)] + ["N_stop"],
                                 tl.tolist())), tlim=float(tl[-1]))
            # ---- tables
            h, widths = S.finest_join_h(cu, 20)
            r["table"] = dict(join_field_widths=widths, h=h)
            sub = os.path.join(a.out, name)
            os.makedirs(sub, exist_ok=True)
            tabs = {}
            for tag, hh in (("h", h), ("h2", h/2), ("2h", 2*h)):
                p = os.path.join(sub, f"table_{name}_{tag}.txt")
                hdr = (f"future/sigw_prep: {name} of arXiv:2604.03628 (row P:L398-429), P_tree^max = {TARGET:g}, "
                       f"Delta N = {dn:.6f}, joins tanh width {w:.6f} ({r['w_note']})\n"
                       f"anchor {'of the data package (kb lead_b69)' if pkg else 'U:L260-264'} at N_CMB = -{D:.6f}; "
                       f"eps_CMB = {EPS_ANCHOR}; V_CMB = {v_cmb:.10e}; code units from N* = {N_STAR} "
                       f"(H* = {cu.h_star:.10e} Planck); phi_code = -phi/sqrt(8 pi)")
                info = S.write_table(p, cu, N_STAR - 0.5, N_STOP + 1.5, hh, header=hdr)
                tabs[tag] = (p, info)
                r["table"][tag] = info
            # ---- backgrounds (P1, P2)
            ng = np.linspace(N_STAR, N_STOP, 3501)
            eta_in = bg.model.eta(ng)
            ex, _ = exact_background(cu, N_STOP)
            p, q = ex.sol(ng)
            e = 4*np.pi*q*q
            vov = np.array([_ for _ in (cu.dv_code(cu.n_of_phi(p))/(cu.v0 + cu.v_minus_v0(cu.n_of_phi(p))))])
            eta_ex = e + (3 - e)*(1 + vov/(8*np.pi*q))
            r["P1_exact"] = dict(max_abs_deta=float(np.max(np.abs(eta_ex - eta_in))),
                                 max_rel_dphidn=float(np.max(np.abs(q/(np.sqrt(2*bg.eps(ng))/S.SQ8PI) - 1))))
            bgt = {}
            r["P2_table"] = {}
            for tag, (p_, info) in tabs.items():
                tb = S.TableBackground(S.Table(p_, cu.v0), cu, N_STOP + 0.5)
                bgt[tag] = tb
                st = tb.state(ng)
                d = st["eta"] - eta_in
                i = int(np.argmax(np.abs(d)))
                r["P2_table"][tag] = dict(max_abs_deta=float(np.abs(d).max()), at_N=float(ng[i]),
                                          max_rel_dphidn=float(np.max(np.abs(
                                              st["dphidn"]/(np.sqrt(2*bg.eps(ng))/S.SQ8PI) - 1))),
                                          max_rel_H=float(np.max(np.abs(st["H"]/bg.H(ng) - 1))))
            np.savez(os.path.join(sub, "background.npz"), N=ng, eta_in=eta_in, eta_exact=eta_ex,
                     eta_h=bgt["h"].state(ng)["eta"], eta_h2=bgt["h2"].state(ng)["eta"],
                     eta_2h=bgt["2h"].state(ng)["eta"], eps=bg.eps(ng), H=bg.H(ng), phi_code=cu.phi_code(ng),
                     v_minus_v0=cu.v_minus_v0(ng), dv=cu.dv_code(ng))
            print(f"[{time.time()-t0:7.1f}s] {name}: tables and backgrounds done", flush=True)
            # ---- peak in the table backgrounds (P6)
            r["P6_table_peak"] = {}
            for tag, tb in bgt.items():
                pf = (lambda kk, tb=tb: S.power_table(bg, tb, kk, S.late_n(bg.model) if
                                                      S.late_n(bg.model) < N_STOP + 0.5 else N_STOP + 0.5))
                kq, pq = S.peak(bg, pfun=pf, iters=16)
                r["P6_table_peak"][tag] = dict(k=kq, pmax=pq)
            # model background evaluated at the same late time as the table ones (N_STOP + 0.5)
            pf0 = lambda kk: S.power(bg, kk, min(S.late_n(bg.model), N_STOP + 0.5))
            kq0, pq0 = S.peak(bg, pfun=pf0, iters=16)
            r["P6_table_peak"]["model_same_time"] = dict(k=kq0, pmax=pq0)
            print(f"[{time.time()-t0:7.1f}s] {name}: table peaks done", flush=True)
            # ---- mode files
            fac = (np.exp(N_STAR)*cu.h_star)**1.5
            r["mode_files"] = {}
            for nn in [int(x) for x in a.meshes.split(",")]:
                nmax2 = (nn//2 - 1)**2
                sh = shells(nmax2)
                kaps = KMIN*np.sqrt(sh.astype(float))
                chunks = np.array_split(kaps, max(1, min(len(kaps)//8, 4*a.workers)))
                res_ = list(pool.map(w_modes, [(name, dn, D, w, v_cmb, c, fac) for c in chunks]))
                rr = np.array([x[0] for c in res_ for x in c])
                dd = np.array([x[1] for c in res_ for x in c])
                fn = os.path.join(sub, f"modes_{name}_n{nmax2}.txt")
                hdr = (f"future/sigw_prep {name}, P_tree^max = {TARGET:g}, Delta N = {dn:.6f}, D = {D:.6f}; "
                       f"Bunch-Davies at k/aH = 200, Mukhanov-Sasaki to N* = {N_STAR}\n"
                       f"code units: a* = 1, H* = 1; k = |n| 2 pi/L, L = {L:.15f}, k_ref = {cu.kref:.12f}; "
                       f"R in units H*^(3/2), dR/dtau = dR/dt_code")
                with open(fn, "w") as fp:
                    for line in hdr.splitlines():
                        fp.write("# " + line + "\n")
                    fp.write("# n2  Re_R  Im_R  Re_dR/dtau  Im_dR/dtau\n")
                    for a2, b2, c2 in zip(sh, rr, dd):
                        fp.write(f"{int(a2)} {b2.real:.17e} {b2.imag:.17e} {c2.real:.17e} {c2.imag:.17e}\n")
                r["mode_files"][nn] = dict(file=os.path.basename(fn), nmax2=nmax2, nshell=int(sh.size))
                print(f"[{time.time()-t0:7.1f}s] {name}: modes n{nn} ({sh.size} shells)", flush=True)
            res[name] = r
            with open(os.path.join(a.out, "results.json"), "w") as fp:
                json.dump(res, fp, indent=1, default=float)
    figures(res, a.out)
    print(json.dumps({k: {kk: v[kk] for kk in ("delta_n", "D", "peak", "P1_exact", "P2_table", "P6_table_peak",
                                                "slopes", "row_check", "join_width")} for k, v in res.items()},
                     indent=1, default=float))


def figures(res, out, src=None):
    src = {k: out for k in res} if src is None else src
    import figstyle as fs
    import matplotlib.pyplot as plt
    fs.use_style()
    names = list(res)
    # spectra and slopes
    fig, axs = plt.subplots(2, len(names), figsize=(8, 5.6), squeeze=False)
    fig.subplots_adjust(left=0.1, right=0.98, bottom=0.09, top=0.95, hspace=0.25, wspace=0.28)
    for j, name in enumerate(names):
        r = res[name]
        s = r["spectrum"]
        k = np.array(s["kappa"])
        ax = axs[0, j]
        ax.loglog(k, s["P"], color=fs.PAL["red"], label="reconstruction, anchor at N* (D = 2)")
        ax.loglog(k, s["P_D40"], color=fs.PAL["blue"], ls="--", label="D = 40, V rescaled")
        ax.axhline(1e-3, **fs.GUIDE)
        L = r["code"]["L"]
        for nn, c in ((32, "yellow"), (64, "green"), (256, "orange")):
            ax.axvspan(KMIN, KMIN*(nn//2 - 1), color=fs.PAL.get(c, "grey"), alpha=0.08)
            ax.text(KMIN*(nn//2 - 1), 2e-12 if nn == 32 else (2e-11 if nn == 64 else 2e-10), f"{nn}$^3$",
                    fontsize=8, ha="right")
        ax.set_ylim(1e-12, 3e-3)
        ax.set_title(f"{name}: $\\Delta N$ = {r['delta_n']:.3f}, D = {r['D']:.3f}")
        ax.set_ylabel(r"$\mathcal{P}_\mathcal{R}$ (tree)")
        ax.legend(loc="lower right", fontsize=8)
        ax = axs[1, j]
        ax.semilogx(k, s["slope"], color=fs.PAL["red"])
        for v in ((-1.0,) if name == "caseI" else (-10.0, 0.0)):
            ax.axhline(v, **fs.GUIDE)
        ax.axhline(4.0, color="k", lw=1.0, ls=":")
        ax.set_ylim(-14, 6)
        ax.set_xlabel(r"$k/k_{\rm ref}$")
        ax.set_ylabel(r"d ln $\mathcal{P}$/d ln $k$")
    fs.save(fig, os.path.join(out, "fig_spectra"))
    plt.close(fig)
    # backgrounds: eta in, table, residuals
    fig, axs = plt.subplots(2, len(names), figsize=(8, 5.6), squeeze=False)
    fig.subplots_adjust(left=0.1, right=0.98, bottom=0.09, top=0.95, hspace=0.25, wspace=0.3)
    for j, name in enumerate(names):
        b = np.load(os.path.join(src[name], name, "background.npz"))
        ax = axs[0, j]
        ax.plot(b["N"], b["eta_in"], color=fs.PAL["blue"], label=r"input $\eta_H(N)$")
        ax.plot(b["N"], b["eta_h"], color=fs.PAL["red"], ls="--", label="table background")
        ax2 = ax.twinx()
        ax2.semilogy(b["N"], b["eps"], color="grey", lw=1.0)
        ax2.set_ylabel(r"$\epsilon_H$ (grey)")
        ax.set_title(name)
        ax.set_ylabel(r"$\eta_H$")
        ax.legend(loc="upper right", fontsize=8)
        ax = axs[1, j]
        for key, c, lab in (("eta_exact", "green", "exact V"), ("eta_2h", "yellow", "table 2h"),
                            ("eta_h", "red", "table h"), ("eta_h2", "blue", "table h/2")):
            ax.semilogy(b["N"], np.abs(b[key] - b["eta_in"]) + 1e-16, color=fs.PAL[c], label=lab)
        ax.axhline(1e-3, **fs.GUIDE)
        ax.set_xlabel(r"$N - N_{\rm in}$")
        ax.set_ylabel(r"$|\eta - \eta_{\rm in}|$")
        ax.set_ylim(1e-14, 1e0)
        ax.legend(loc="upper left", fontsize=8, ncol=2)
    fs.save(fig, os.path.join(out, "fig_background"))
    plt.close(fig)
    # row check and potential
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.4))
    fig.subplots_adjust(left=0.09, right=0.98, bottom=0.15, top=0.92, wspace=0.28)
    ax = axs[0]
    for name, c in zip(names, ("red", "blue")):
        rc = res[name]["row_check"]
        x = np.log10(rc["amps"])
        ax.plot(x, rc["delta_n"], color=fs.PAL[c], ls="--", label=f"{name}: table row")
        ax.plot(np.log10(rc["pmax"]), rc["delta_n"], "o", color=fs.PAL[c], label=f"{name}: our peak")
    ax.set_xlabel(r"log$_{10}\,\mathcal{P}^{\max}_{\rm tree}$")
    ax.set_ylabel(r"$\Delta N$")
    ax.legend(fontsize=8)
    ax = axs[1]
    for name, c in zip(names, ("red", "blue")):
        b = np.load(os.path.join(src[name], name, "background.npz"))
        ax.plot(b["phi_code"] - b["phi_code"][0], b["v_minus_v0"]/res[name]["code"]["v0"], color=fs.PAL[c],
                label=name)
    ax.set_xlabel(r"$\phi_{\rm code} - \phi_*$")
    ax.set_ylabel(r"$(V - V_0)/V_0$")
    ax.legend(fontsize=8)
    fs.save(fig, os.path.join(out, "fig_row_potential"))
    plt.close(fig)


if __name__ == "__main__":
    main()
