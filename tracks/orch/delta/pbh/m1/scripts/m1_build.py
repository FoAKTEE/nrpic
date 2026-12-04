#!/usr/bin/env python3
"""Model M1 ("Case I" of arXiv:2410.23942 / 2604.03628) made ready for the PBH program
(tracks/orch/delta/pbh/DESIGN.md section 4 and section 10 step 3).

    python3 m1_build.py OUT [--amps 1e-3,2e-3,5e-3,1e-2] [--workers 16]

For each peak tree-level power P_max: the row's Delta N_USR = 2.6 + 0.29 log10 P_max, Track E's
reconstruction (trackE/sigw_model.py: tanh joins of width 0.5, anchor of 2410.23942 at N_CMB = -2,
V rescaled so that the tree-level peak is exactly P_max), then the NEW box of DESIGN section 4:
paper B's convention L k_sigma(N*) = 2 pi (L = 2 pi in code units, a* H* = 1) with the peak at
lattice wave number n_p = 4, i.e. N* fixed by k_p = 4 a(N*) H(N*) (N* = N_cross(k_p) - ln 4 up to
ln[H(N_cross)/H*]).  Written to OUT/p<amp>/: the table (V - V0, v_offset = V0), the mode files for
n_max = 32 and 64, shells.npz (mode functions at N* and the late-time shell factors X_q); to OUT:
the decks pbh_caseI_p<amp>_n<N>.athinput, results.json and figures.  Also the background in the
table against eta(N) (criterion 1e-3) and the linear sigma of zeta, C_l, Cbar_l with the Gaussian
nu_c (m1_gauss.py).
"""
import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "trackE"))
import sigw_model as S  # noqa: E402
import m1_gauss as G  # noqa: E402

TRACK_E_COMMIT = "cd43d9e9d0267a36d8502e830c61795787618d5b"
ROW = "caseI"
W_JOIN = 0.5           # 2410.23942 L178 (Track E, future/sigw_prep/JOURNAL.md entry 1)
D_ANCHOR = 2.0         # anchor at N_CMB = -2 (Track E entry 2)
N_P = 4                # lattice wave number of the peak (DESIGN section 4)
NMAX = {128: 32, 256: 64}
DN_RUN = np.log(64.0) + 3.0      # N_f - N*: last shell of n_max = 64 enters at ln 64, + 3 (DESIGN section 4)
NDUMP = 7              # dump_dt = tlim/NDUMP: the last two dumps are N_f - (about 1) and N_f
SEED = 20261204
TAB_HI = 6.0           # the table ends at N_f + 6 (end surface of the one-patch reference: N* + 12)
REL_INPUTS = "tracks/orch/delta/pbh/m1/inputs"

_BG = {}


def _bg(dn, v_cmb):
    key = (dn, v_cmb)
    if key not in _BG:
        _BG[key] = S.Background(S.Model(ROW, dn, W_JOIN), D_ANCHOR, v_cmb=v_cmb, n_max=16.0)
    return _BG[key]


def w_peak(args):
    dn, v_cmb = args
    return S.peak(_bg(dn, v_cmb))


def w_modes(args):
    dn, v_cmb, kaps, n_out = args
    bg = _bg(dn, v_cmb)
    out = []
    for kap in kaps:
        r, d = S.ms_mode(bg, kap, n_out)
        out.append((r, d))
    return out


def w_spec(args):
    dn, v_cmb, kaps, n_late = args
    bg = _bg(dn, v_cmb)
    return S.power(bg, kaps, n_late)


def COLS(fs):
    return [fs.PAL["blue"], fs.PAL["red"], fs.PAL["green"], fs.PAL["orange"], "k", "grey"]


def tag_of(p):
    m, e = f"{p:.3e}".split("e")
    return f"{m.rstrip('0').rstrip('.')}e{int(e)}"


DECK = """# PBH program, model M1 = "Case I" of arXiv:2410.23942 / 2604.03628 (eta_H = 0 -> 3.5 -> -0.5, tanh joins of
# width 0.5) at tree-level peak power P_max = {pmax:g} (Delta N_USR = {dn:.6f}), {nn}^3, band |n| <= {nmax}.
# Written by tracks/orch/delta/pbh/m1/scripts/m1_build.py (run {run}); potential and mode functions by Track E's
# reconstruction (origin/track/E-stoch-inf {commit}, future/sigw_prep/scripts/sigw_model.py), anchor of
# 2410.23942 at N_CMB = -2, V rescaled by {vfac:.6f} so that the tree-level peak is P_max.
# Box (DESIGN.md section 4): L k_sigma(N*) = 2 pi (L = 2 pi, a* = 1, H* = 1) and the peak k_p = {kp:.6f} k_ref at
# lattice wave number n_p = {n_p}: N* = {n_star:.6f} e-folds after N_in (N_cross(k_p) = {n_cross:.6f}).
# Units: G = c = 1, time 1/H(N*), phi_code = -phi/sqrt(8 pi); H*/Mpl = {h_star:.10e}.
# tlim = t(N_f), N_f = N* + ln 64 + 3 = {n_f:.6f}; dumps every tlim/{ndump} (the last two: N_f - {dlast:.3f} and N_f).
# Two draws per pair of wave vectors (noise_draws = independent), level-0 sources, window sigma = 1, s = 5.
# Run from the repository root (table_file and noise_mode_file are relative to it) or override both.
# Based on problems/scalar/usr_stochastic_draws.athinput. Release core-v0.13.

<comment>
problem   = PBH M1 Case I, P_max = {pmax:g}, {nn}^3

<job>
basename  = pbh
rng_seed  = {seed}

<mesh>
nghost    = 4
nx1       = {nn}
x1min     = 0.0
x1max     = 6.283185307179586
ix1_bc    = periodic
ox1_bc    = periodic
nx2       = {nn}
x2min     = 0.0
x2max     = 6.283185307179586
ix2_bc    = periodic
ox2_bc    = periodic
nx3       = {nn}
x3min     = 0.0
x3max     = 6.283185307179586
ix3_bc    = periodic
ox3_bc    = periodic

<meshblock>
nx1       = 64
nx2       = 64
nx3       = 64

<time>
evolution  = dynamic
integrator = rk4
cfl_number = 0.25
nlim       = -1
tlim       = {tlim:.15f}
ndiag      = 20

<z4c>
lapse_oplog     = 0.0     # geodesic slicing
lapse_harmonic  = 0.0
lapse_kdriver   = 0.0
lapse_advect    = 0.0
shift_Gamma     = 0.0     # zero shift
shift_eta       = 0.0
shift_advect    = 0.0
diss            = 0.0
damp_kappa1     = 0.0
damp_kappa2     = 0.0
excise_chi      = 0.0

<scalar_field>
couple           = true
potential        = table
table_file       = {table}
v_offset         = {v0:.17e}
diss             = 0.0
hist_dcycle      = 4
con_dcycle       = 8          # record of |H|/[H], |M|/[M]: <basename>.sf.con.hst
con_signed       = true
dump_dt          = {ddt:.15f}
dump_metric      = false
dump_vars        = phi Pi chi K
dump_magnitudes  = false
dump_constraints = false
dump_noise       = false
noise            = mukhanov_sasaki
noise_nmax2      = {nmax2}
noise_sharpness  = 5.0
noise_sigma      = 1.0        # k_sigma = sigma a H
noise_level      = 0          # background: Friedmann equations in lockstep
noise_projector  = stencil
noise_kick_pi    = true
noise_kick_k     = true
noise_kick_a     = true
noise_pi_sign    = 1.0
noise_mode_file  = {modes}
noise_mode_scale = 1.0
noise_draws      = independent

<problem>
pgen_name      = scalar_field
id             = stochastic
phi0           = {phi0:.17e}
pi0            = {pi0:.17e}
slice_window   = true
slice_k2       = stencil
slice_delta_pi = corrected
"""


def build_amp(pmax, out, pool, nworkers, run):
    t0 = time.time()
    tag = tag_of(pmax)
    sub = os.path.join(out, "p" + tag)
    os.makedirs(sub, exist_ok=True)
    r = dict(pmax=pmax, tag=tag, row=ROW, w=W_JOIN, D=D_ANCHOR)
    dn = float(S.delta_n_row(ROW, pmax))
    r["delta_n"] = dn
    kp0, p0 = w_peak((dn, S.V_CMB))
    v_cmb = S.V_CMB*pmax/p0
    r["pmax_unrescaled"], r["v_rescale"], r["v_cmb"] = p0, pmax/p0, v_cmb
    bg = _bg(dn, v_cmb)
    kp, pk = S.peak(bg)
    r["peak"] = dict(k_over_kref=kp, pmax=pk, n_late=S.late_n(bg.model))
    n_cross = brentq(lambda n: np.log(bg.kah(kp, n)), -2.0, 6.0, xtol=1e-13)
    n_star = brentq(lambda n: np.log(bg.kah(kp, n)/N_P), -4.0, 6.0, xtol=1e-13)
    n_f = n_star + DN_RUN
    r.update(n_cross=n_cross, n_star=n_star, n_star_formula=n_cross - np.log(N_P), n_f=n_f)
    print(f"[{time.time()-t0:6.1f}s] {tag}: dN = {dn:.4f} V x {pmax/p0:.6f} peak {pk:.6e} at {kp:.5f} k_ref; "
          f"N_cross = {n_cross:.5f} N* = {n_star:.5f} (formula {n_cross-np.log(N_P):.5f}) N_f = {n_f:.4f}", flush=True)
    # ---- code units and table
    cu = S.CodeUnits(bg, n_star, n_lo=n_star - 1.0, n_hi=n_f + TAB_HI + 0.3)
    tl = cu.time_of_n([n_f - 1.0, n_f])
    tlim = float(tl[1])
    n_last = float(brentq(lambda n: cu.time_of_n([n])[0] - tlim*(NDUMP - 1)/NDUMP, n_star, n_f))
    r["code"] = dict(h_star_planck=cu.h_star, eps_star=cu.eps_star, eta_star=float(bg.eta(n_star)), v0=cu.v0,
                     kref=cu.kref, L=2*np.pi, phi0=cu.phi0, pi0=cu.pi0, tlim=tlim, t_nf_minus_1=float(tl[0]),
                     dump_dt=tlim/NDUMP, n_second_last_dump=n_last, h_f_over_h_star=float(bg.H(n_f)/cu.h_star),
                     eps_f=float(bg.eps(n_f)), eps_min=float(bg.eps(np.linspace(n_star, n_f, 4001)).min()))
    h, widths = S.finest_join_h(cu, 20)
    tabs = {}
    hdr = (f"PBH program M1: {ROW} of arXiv:2604.03628, P_tree^max = {pmax:g}, Delta N = {dn:.6f}, joins tanh width "
           f"{W_JOIN}\nanchor of 2410.23942 at N_CMB = -{D_ANCHOR}; V_CMB = {v_cmb:.10e}; code units from N* = "
           f"{n_star:.10f} (H* = {cu.h_star:.10e} Planck); phi_code = -phi/sqrt(8 pi)\n"
           f"Track E sigw_model.py at {TRACK_E_COMMIT}; m1_build.py run {run}")
    for tg, hh in (("h", h), ("2h", 2*h)):
        p = os.path.join(sub, f"table_caseI_p{tag}.txt" if tg == "h" else f"table_caseI_p{tag}_2h.txt")
        info = S.write_table(p, cu, n_star - 0.75, n_f + TAB_HI, hh, header=hdr)
        tabs[tg] = (p, info)
    r["table"] = dict(join_field_widths=widths, h=tabs["h"][1], h2x=tabs["2h"][1],
                      file=os.path.basename(tabs["h"][0]), bytes=os.path.getsize(tabs["h"][0]))
    # ---- background in the table against eta(N) (Track E's criterion 1e-3)
    ng = np.linspace(n_star, n_f, 4001)
    eta_in = bg.model.eta(ng)
    r["bg_table"] = {}
    keep = {}
    for tg, (p_, info) in tabs.items():
        tb = S.TableBackground(S.Table(p_, cu.v0), cu, n_f + 0.5)
        st = tb.state(ng)
        d = st["eta"] - eta_in
        i = int(np.argmax(np.abs(d)))
        r["bg_table"][tg] = dict(max_abs_deta=float(np.abs(d).max()), at_N=float(ng[i]),
                                 max_rel_dphidn=float(np.max(np.abs(st["dphidn"]/(np.sqrt(2*bg.eps(ng))/S.SQ8PI) - 1))),
                                 max_rel_H=float(np.max(np.abs(st["H"]/bg.H(ng) - 1))))
        keep[tg] = (tb, st["eta"])
    os.remove(tabs["2h"][0])          # the 2h table is a check only
    np.savez(os.path.join(sub, "background.npz"), N=ng, eta_in=eta_in, eta_h=keep["h"][1], eta_2h=keep["2h"][1],
             eps=bg.eps(ng), H=bg.H(ng)/cu.h_star, phi_code=cu.phi_code(ng), v_minus_v0=cu.v_minus_v0(ng),
             t_code=np.interp(ng, np.linspace(n_star, n_f, 41), cu.time_of_n(np.linspace(n_star, n_f, 41))))
    print(f"[{time.time()-t0:6.1f}s] {tag}: table {tabs['h'][1]['n']} nodes, max |d eta| "
          f"{r['bg_table']['h']['max_abs_deta']:.2e} (2h: {r['bg_table']['2h']['max_abs_deta']:.2e})", flush=True)
    # ---- continuous spectrum at N_f (figure, continuum integrals)
    kap = np.exp(np.linspace(np.log(0.02), np.log(150.0), 160))
    ch = np.array_split(kap, nworkers)
    spec = np.concatenate(list(pool.map(w_spec, [(dn, v_cmb, c, n_f) for c in ch])))
    lk, lp = np.log(kap), np.log(spec)
    sl = np.gradient(lp, lk)
    r["spectrum"] = dict(kappa=kap.tolist(), P=spec.tolist(), slope=sl.tolist(),
                         uv_slope_2_8kp=float(np.mean(sl[(kap > 2*kp) & (kap < 8*kp)])),
                         ir_slope_max=float(sl[kap < kp/1.5].max()))
    # ---- shells: mode functions at N*, N_f - 1, N_f
    fac = (np.exp(n_star)*cu.h_star)**1.5
    n2, mult = G.shell_counts(64**2)
    kaps = np.sqrt(n2.astype(float))/cu.kref
    ch = np.array_split(np.arange(n2.size), 8*nworkers)
    res = list(pool.map(w_modes, [(dn, v_cmb, kaps[c], [n_star, n_f - 1.0, n_f]) for c in ch]))
    rr = np.array([x[0] for c in res for x in c])*fac        # (nshell, 3)
    dd = np.array([x[1] for c in res for x in c])*fac
    np.savez(os.path.join(sub, "shells.npz"), n2=n2, mult=mult, kappa=kaps, R_star=rr[:, 0], dR_star=dd[:, 0],
             X_fm1=rr[:, 1], X_f=rr[:, 2], dX_f=dd[:, 2])
    r["freeze"] = dict(max_rel_change_last_efold=float(np.max(np.abs(np.abs(rr[:, 2])/np.abs(rr[:, 1]) - 1))),
                       max_rel_change_n_le_32=float(np.max(np.abs(np.abs(rr[n2 <= 1024, 2])/np.abs(rr[n2 <= 1024, 1]) - 1))),
                       max_rel_change_n_le_8=float(np.max(np.abs(np.abs(rr[n2 <= 64, 2])/np.abs(rr[n2 <= 64, 1]) - 1))))
    # table background from N* on for a subset of shells (what the code's lockstep integrates)
    sub_i = np.unique(np.round(np.exp(np.linspace(0, np.log(n2.size - 1), 16))).astype(int))
    tb = keep["h"][0]
    dmax = 0.0
    for i in sub_i:
        r0, d0 = S.ms_mode(bg, kaps[i], [n_star])
        rt, _ = S.ms_mode(tb, kaps[i], [n_f], init=(n_star, r0[0], d0[0]))
        dmax = max(dmax, abs(abs(rt[0]*fac)/abs(rr[i, 2]) - 1))
    r["table_vs_model_shell_factor"] = float(dmax)
    r["mode_files"] = {}
    for nn, nmax in NMAX.items():
        sel = n2 <= nmax*nmax
        fn = os.path.join(sub, f"modes_caseI_p{tag}_n{nmax*nmax}.txt")
        hd = (f"PBH program M1 {ROW}, P_tree^max = {pmax:g}, Delta N = {dn:.6f}; Bunch-Davies at k/aH = 200, "
              f"Mukhanov-Sasaki to N* = {n_star:.10f}\n"
              f"code units: a* = 1, H* = 1; k = |n| (L = 2 pi), k_ref = {cu.kref:.12f}; R in units H*^(3/2), "
              f"dR/dtau = dR/dt_code\nTrack E sigw_model.py at {TRACK_E_COMMIT}; m1_build.py run {run}")
        with open(fn, "w") as fp:
            for line in hd.splitlines():
                fp.write("# " + line + "\n")
            fp.write("# n2  Re_R  Im_R  Re_dR/dtau  Im_dR/dtau\n")
            for a2, b2, c2 in zip(n2[sel], rr[sel, 0], dd[sel, 0]):
                fp.write(f"{int(a2)} {b2.real:.17e} {b2.imag:.17e} {c2.real:.17e} {c2.imag:.17e}\n")
        r["mode_files"][str(nn)] = dict(file=os.path.basename(fn), nmax2=nmax*nmax, nshell=int(sel.sum()),
                                        nvec_hemisphere=int(mult[sel].sum()//2))
    print(f"[{time.time()-t0:6.1f}s] {tag}: {n2.size} shells; freeze (last e-fold) "
          f"{r['freeze']['max_rel_change_last_efold']:.2e}; table/model shell factor {dmax:.2e}", flush=True)
    # ---- linear sigma and Gaussian nu_c per band
    x2 = np.abs(rr[:, 2])**2
    pshell = n2**1.5*x2/(2*np.pi**2)          # P_R at the shells
    r["gauss"] = {}
    rgrid = np.linspace(0.004, np.pi, 1600)
    prof = {}
    for nn, nmax in NMAX.items():
        sel = n2 <= nmax*nmax
        band = G.Band(n2[sel], mult[sel], x2[sel])
        g = dict(nmax=nmax, var_zeta=band.var_zeta())
        lnk = np.log(kap*cu.kref)
        inb = (lnk >= 0) & (lnk <= np.log(nmax))
        g["var_zeta_continuum"] = float(np.trapezoid(spec[inb], lnk[inb]))
        r_sh, v_sh = band.argmax_var(G.k_g, 0.2, 2.0)
        r_av, v_av = band.argmax_var(G.k_gbar, 0.2, 2.0)
        g.update(r_shell=r_sh, sigma_cl=float(np.sqrt(v_sh)), r0_bar=r_av, sigma_cbar=float(np.sqrt(v_av)),
                 r_shell_kp=r_sh*N_P, r0_bar_kp=r_av*N_P,
                 var_cl_over_pmax=v_sh/pmax, var_cbar_over_pmax=v_av/pmax)
        g["nu_c_shell_direct"] = {str(dc): float(G.CLC[dc]/np.sqrt(v_sh)) for dc in (0.4, 0.5, 0.587)}
        g["Q_shell_direct_0.587"] = float(G.qgauss(G.CLC[0.587]/np.sqrt(v_sh)))
        mp = G.nu_c_profile(band, r_av, rgrid)
        g["mean_profile"] = mp
        for key in ("avg", "shell", "shellq"):
            if mp.get("nu_c_" + key) is not None:
                g["Q_profile_" + key] = float(G.qgauss(mp["nu_c_" + key]))
        rr_ = np.linspace(0.15, 2.4, 226)
        prof[nn] = dict(r=rr_, s_cl=np.sqrt(band.var(G.k_g, rr_)), s_cbar=np.sqrt(band.var(G.k_gbar, rr_)))
        sy, c0, cg = G.mean_profile(band, r_av, rgrid)
        prof[nn].update(rgrid=rgrid, c0=c0, cg=cg, sy=sy)
        r["gauss"][str(nn)] = g
        print(f"[{time.time()-t0:6.1f}s] {tag} n_max {nmax}: sigma_zeta {np.sqrt(g['var_zeta']):.5f} sigma_Cl "
              f"{g['sigma_cl']:.5f} at r k_p = {g['r_shell_kp']:.3f}, sigma_Cbar {g['sigma_cbar']:.5f} at "
              f"{g['r0_bar_kp']:.3f}; nu_c shell {g['nu_c_shell_direct']['0.587']:.2f}, profile avg "
              f"{mp.get('nu_c_avg')}, profile shell {mp.get('nu_c_shell')}, shell delta_c(q) {mp.get('nu_c_shellq')}",
              flush=True)
    np.savez(os.path.join(sub, "gauss.npz"), n2=n2, mult=mult, pshell=pshell,
             **{f"{k}_{nn}": v for nn, d in prof.items() for k, v in d.items()})
    # ---- decks
    r["decks"] = {}
    for nn, nmax in NMAX.items():
        mf = r["mode_files"][str(nn)]
        deck = DECK.format(pmax=pmax, dn=dn, nn=nn, nmax=nmax, run=run, commit=TRACK_E_COMMIT[:12],
                           vfac=pmax/p0, kp=kp, n_p=N_P, n_star=n_star, n_cross=n_cross, h_star=cu.h_star,
                           n_f=n_f, ndump=NDUMP, dlast=n_f - n_last, seed=SEED, tlim=tlim, ddt=tlim/NDUMP,
                           table=f"{REL_INPUTS}/p{tag}/{r['table']['file']}", v0=cu.v0, nmax2=mf["nmax2"],
                           modes=f"{REL_INPUTS}/p{tag}/{mf['file']}", phi0=cu.phi0, pi0=cu.pi0)
        fn = os.path.join(out, f"pbh_caseI_p{tag}_n{nn}.athinput")
        with open(fn, "w") as fp:
            fp.write(deck)
        steps = tlim/(0.25*2*np.pi/nn)
        r["decks"][str(nn)] = dict(file=os.path.basename(fn), nmax2=mf["nmax2"], steps=float(steps))
    return r


def figures(res, out, npz_dir=None):
    def npz(tg, name):       # the build's own directory, or the copies in m1/results
        p = os.path.join(out, "p" + tg, name + ".npz")
        return np.load(p if os.path.exists(p) or npz_dir is None else os.path.join(npz_dir, f"{name}_p{tg}.npz"))

    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    tags = sorted(res, key=float)
    cols = COLS(fs)
    # ---- background
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.4))
    fig.subplots_adjust(left=0.06, right=0.98, bottom=0.15, top=0.92, wspace=0.3)
    for tg, c in zip(tags, cols):
        b = npz(tg, "background")
        ns = res[tg]["n_star"]
        axs[0].plot(b["N"], b["eta_in"], color=c, label=f"$P_{{\\max}}$ = {tg}")
        axs[0].plot(b["N"], b["eta_h"], color="k", lw=0.7, ls=":")
        axs[1].semilogy(b["N"], b["eps"], color=c)
        axs[2].semilogy(b["N"], np.abs(b["eta_h"] - b["eta_in"]) + 1e-16, color=c)
        axs[2].semilogy(b["N"], np.abs(b["eta_2h"] - b["eta_in"]) + 1e-16, color=c, ls="--", lw=0.8)
        axs[0].axvline(ns, color=c, lw=0.6, alpha=0.5)
    axs[0].set_ylabel(r"$\eta_H$ (input; dotted: table)")
    axs[1].set_ylabel(r"$\epsilon_H$")
    axs[2].set_ylabel(r"$|\eta_{\rm table}-\eta_{\rm in}|$ (dashed: 2h)")
    axs[2].axhline(1e-3, **fs.GUIDE)
    axs[2].set_ylim(1e-12, 1e-2)
    for ax in axs:
        ax.set_xlabel(r"$N - N_{\rm in}$")
    axs[0].legend(fontsize=8)
    fs.save(fig, os.path.join(out, "fig_background"))
    plt.close(fig)
    # ---- spectra
    fig, axs = plt.subplots(1, 2, figsize=(9, 3.6))
    fig.subplots_adjust(left=0.08, right=0.98, bottom=0.15, top=0.92, wspace=0.25)
    for tg, c in zip(tags, cols):
        r = res[tg]
        s = r["spectrum"]
        kn = np.array(s["kappa"])*r["code"]["kref"]           # lattice wave number
        axs[0].loglog(kn, s["P"], color=c, label=f"{tg}")
        g = npz(tg, "gauss")
        axs[0].loglog(np.sqrt(g["n2"])[::7], g["pshell"][::7], ".", color=c, ms=2)
        axs[1].semilogx(kn, s["slope"], color=c)
    for nmax, cc in ((32, fs.PAL["yellow"]), (64, fs.PAL["green"])):
        axs[0].axvspan(1, nmax, color=cc, alpha=0.08)
    axs[0].axvline(N_P, **fs.MASK_LINE)
    axs[0].set_xlim(0.2, 200)
    axs[0].set_ylim(1e-9, 3e-2)
    axs[0].set_xlabel(r"lattice wave number $|n| = k/(a_*H_*)$")
    axs[0].set_ylabel(r"$\mathcal{P}_\mathcal{R}$ at $N_f$ (line: continuum; dots: shells)")
    axs[0].legend(fontsize=8, title=r"$P_{\max}$")
    axs[1].axhline(-1.0, **fs.GUIDE)
    axs[1].axhline(4.0, color="k", lw=1.0, ls=":")
    axs[1].set_xlim(0.2, 200)
    axs[1].set_ylim(-3, 6)
    axs[1].set_xlabel(r"$|n|$")
    axs[1].set_ylabel(r"d ln $\mathcal{P}$/d ln $k$")
    fs.save(fig, os.path.join(out, "fig_spectra"))
    plt.close(fig)
    # ---- sigma(r) and mean profiles
    fig, axs = plt.subplots(1, 3, figsize=(11, 3.5))
    fig.subplots_adjust(left=0.06, right=0.98, bottom=0.15, top=0.92, wspace=0.28)
    for tg, c in zip(tags, cols):
        g = npz(tg, "gauss")
        pm = res[tg]["pmax"]
        for nn, ls in ((128, "--"), (256, "-")):
            axs[0].plot(g[f"r_{nn}"]*N_P, g[f"s_cl_{nn}"]/np.sqrt(pm), color=c, ls=ls, lw=1.0)
            axs[1].plot(g[f"r_{nn}"]*N_P, g[f"s_cbar_{nn}"]/np.sqrt(pm), color=c, ls=ls, lw=1.0,
                        label=f"{tg}" if nn == 256 else None)
        gg = res[tg]["gauss"]["256"]
        mp = gg["mean_profile"]
        nu = mp.get("nu_c_avg") or mp.get("nu_c_shell")
        if nu:
            p = G.profile_at(nu, g["sy_256"], g["c0_256"], g["cg_256"], g["rgrid_256"])
            axs[2].plot(g["rgrid_256"]*N_P, p["c"], color=c)
            axs[2].plot(g["rgrid_256"]*N_P, p["zeta"], color=c, ls=":")
    axs[0].set_ylabel(r"$\sigma[C_\ell(r)]/\sqrt{P_{\max}}$ (dashed $n_{\max}$ = 32, solid 64)")
    axs[1].set_ylabel(r"$\sigma[\bar C_\ell(r)]/\sqrt{P_{\max}}$")
    axs[1].legend(fontsize=8, title=r"$P_{\max}$")
    axs[2].axhline(2.0/3.0, **fs.GUIDE)
    axs[2].set_xlim(0, 10)
    axs[2].set_ylabel(r"$C(r)$ (solid), $\bar\zeta(r)$ (dotted) at $\nu_c$")
    for ax in axs:
        ax.set_xlabel(r"$r\,k_p$")
    fs.save(fig, os.path.join(out, "fig_sigma"))
    plt.close(fig)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--amps", default="1e-3,2e-3,5e-3,1e-2")
    ap.add_argument("--workers", type=int, default=16)
    ap.add_argument("--figures-only", action="store_true")
    ap.add_argument("--results", default=None, help="with --figures-only: the (merged) results json")
    ap.add_argument("--npz", default=None, help="with --figures-only: directory of <name>_p<tag>.npz")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    run = os.environ.get("NRPIC_RUN_ID", "unregistered")
    rj = os.path.join(a.out, "results.json")
    if a.figures_only:
        figures(json.load(open(a.results or rj)), a.out, a.npz)
        return
    res = {}
    with ProcessPoolExecutor(a.workers) as pool:
        for s in a.amps.split(","):
            pmax = float(s)
            res[tag_of(pmax)] = build_amp(pmax, a.out, pool, a.workers, run)
            with open(rj, "w") as fp:
                json.dump(res, fp, indent=1, default=float)
    figures(res, a.out)
    summ = {t: dict(delta_n=r["delta_n"], n_star=r["n_star"], n_f=r["n_f"], kp=r["peak"]["k_over_kref"],
                    tlim=r["code"]["tlim"], table_nodes=r["table"]["h"]["n"], bg=r["bg_table"],
                    gauss={k: {kk: v[kk] for kk in ("var_zeta", "sigma_cl", "sigma_cbar", "r_shell_kp", "r0_bar_kp",
                                                     "nu_c_shell_direct")} for k, v in r["gauss"].items()})
            for t, r in res.items()}
    print(json.dumps(summ, indent=1, default=float))


if __name__ == "__main__":
    main()
