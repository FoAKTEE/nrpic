#!/usr/bin/env python3
"""Processor tests of the tensor stochastic sources (tracks/core/JOURNAL-noise-tensor.md,
entry 2: T0b, T1 to T10, G, L, B).

    python3 t_runs.py OUTDIR [--exe ATHENA] [--workers 5] [--analyse-only] [--with64]

Runs the decks problems/scalar/{sr,usr}_stochastic_tensor.athinput (32^3, nmax2 = 64)
and their scalar-only twins with the options of each test, then reads the dumps with
python/nrpic (own polarisation rule and draws of sf_tensor, transverse-traceless
projection) and compares with the lockstep records of the runs and with SciPy
references.  Writes OUTDIR/summary.json and the figures OUTDIR/fig_*.{pdf,png}."""
import argparse
import filecmp
import glob
import os
import shutil

import common
from common import np, sf, inf, st

N = 32
NMAX2 = 64
LEN = 2.0*np.pi
SR0 = os.path.join(common.PROB, "sr_stochastic.athinput")
USR0 = os.path.join(common.PROB, "usr_stochastic.athinput")
TEND = 6.0


def a(**kw):
    """command-line options from keyword arguments block__name=value"""
    return [f"{k.replace('__', '/')}={v}" for k, v in kw.items()]


TONLY = ["scalar_field/noise_mode_scale=0"]


def run_list(out, exe, skip64):
    """name -> (exe, rundir, deck, args)"""
    sr, usr = common.DECK["sr"], common.DECK["usr"]
    fa, fu = common.file_args("sr"), common.file_args("usr")
    scal = [fa[0]]
    runs = {}

    def add(name, deck, args):
        runs[name] = (exe, os.path.join(out, "runs", name), deck, list(args))
    long_ = a(time__tlim=TEND)
    # T0b, T5: scalar only, scale 0, scalar + tensor at +1 and -1
    add("a0", SR0, scal + long_ + a(scalar_field__dump_noise="true"))
    add("a1", sr, fa + long_ + a(scalar_field__dump_noise="true", job__basename="sr",
                                 scalar_field__noise_tensor_scale=0))
    add("eB", sr, fa + long_ + a(scalar_field__dump_noise="true"))
    add("eC", sr, fa + long_ + a(scalar_field__dump_noise="true",
                                 scalar_field__noise_tensor_scale=-1))
    # T1
    add("b1", sr, fa + TONLY + a(time__nlim=1, scalar_field__dump_tensor="true"))
    # T2, T10
    half = a(scalar_field__dump_dt=0.5)
    add("c_sh25", sr, fa + TONLY + long_ + half)
    add("c_sh12", sr, fa + TONLY + long_ + half + a(time__cfl_number=0.125))
    lat = a(scalar_field__noise_tensor_mode_eq="lattice",
            scalar_field__noise_tensor_modes_dump="true")
    add("c_la25", sr, fa + TONLY + long_ + half + lat)
    add("c_la12", sr, fa + TONLY + long_ + half + lat + a(time__cfl_number=0.125))
    # T3, T4
    t4 = a(time__tlim=4.0) + half
    for name, s in (("d_m1", -1), ("d_ph", 0.5), ("d_mh", -0.5), ("d_0", 0)):
        add(name, sr, fa + TONLY + t4 + a(scalar_field__noise_tensor_scale=s))
    cont = a(scalar_field__noise_projector="continuum")
    add("d_cp", sr, fa + TONLY + t4 + cont)
    add("d_cm", sr, fa + TONLY + t4 + cont + a(scalar_field__noise_tensor_scale=-1))
    # T6
    for name, c in (("f_25", 0.25), ("f_12", 0.125), ("f_06", 0.0625)):
        add(name, sr, fa + a(time__tlim=4.0, scalar_field__dump_dt=4.0,
                             time__cfl_number=c))
    # T9
    add("iA", USR0, [fu[0]] + a(time__tlim=10.43))
    add("iB", usr, fu + a(time__tlim=10.43))
    # G
    add("j", sr, fa + TONLY + lat + a(time__tlim=2.6, z4c__lapse_harmonic=0.05) + half)
    # L
    add("l1", sr, fa + lat + a(scalar_field__noise_level=1) + half)
    add("l2", sr, fa + lat + a(scalar_field__noise_level=2) + half)
    # B
    add("m1", sr, fa + TONLY)
    add("m8", sr, fa + TONLY + common.mesh_args(N, 16))
    # T8
    if not skip64:
        d64 = os.path.join(out, "case64")
        add("h64", sr, [f"scalar_field/noise_mode_file={d64}/sr_modes_n256.txt",
                        f"scalar_field/noise_tensor_mode_file={d64}/sr_tmodes_n256.txt"]
            + common.mesh_args(64) + long_
            + a(scalar_field__noise_nmax2=256, scalar_field__dump_dt=2.11))
    return runs


def case64(out):
    """mode files of the quadratic deck for nmax2 = 256"""
    d64 = os.path.join(out, "case64")
    if os.path.exists(os.path.join(d64, "sr_tmodes_n256.txt")):
        return
    os.makedirs(d64, exist_ok=True)
    model = inf.quadratic_model()
    case = inf.code_case(model, 256)
    inf.write_mode_file(os.path.join(d64, "sr_modes_n256.txt"), case["n2"], case["R"],
                        case["dR"], header="quadratic case, nmax2 = 256")
    c = st.code_modes(model, 256, background=case["background"])
    st.write_mode_file(os.path.join(d64, "sr_tmodes_n256.txt"), c["n2"], c["h"], c["dh"],
                       header="quadratic case, tensor, nmax2 = 256")


# ------------------------------------------------------------------------- readers
def dumps(rundir, base):
    return sorted(glob.glob(os.path.join(rundir, f"{base}.sf.?????.dump")))


def record(tmfile, n2, lattice):
    """per mode: W h, -(1/2)(W h)' and the source factor (with L^(-3/2)) of a record"""
    _, tab = st.read_tmodes(tmfile)
    c0 = 3 if lattice else 1
    if lattice:
        idx = np.arange(tab.shape[0])
    else:
        idx = np.searchsorted(tab[:, 0].astype(int), n2)
    h = (tab[:, c0] + 1j*tab[:, c0+1])[idx]
    dh = (tab[:, c0+2] + 1j*tab[:, c0+3])[idx]
    src = (tab[:, c0+4] + 1j*tab[:, c0+5])[idx]
    w, w1 = tab[:, c0+6][idx], tab[:, c0+7][idx]
    nrm = LEN**-1.5
    return dict(h=nrm*w*h, a=-0.5*nrm*(w1*h + w*dh), src=src, w=w, raw=h)


def tensor_error(rundir, base, n, n2, bp, bc, lattice, low2=16):
    rows = []
    low = n2 <= low2
    for f in dumps(rundir, base):
        d = sf.read_dump(f)
        g, at = st.dump_tensors(d)
        tm, ta = st.tt_modes(g, n), st.tt_modes(at, n)
        r = record(f.replace(".dump", ".tmodes"), n2, lattice)
        num = np.abs(tm["c_plus"] - r["h"]*bp)**2 + np.abs(tm["c_cross"] - r["h"]*bc)**2
        den = np.abs(r["h"]*bp)**2 + np.abs(r["h"]*bc)**2
        numa = np.abs(ta["c_plus"] - r["a"]*bp)**2 + np.abs(ta["c_cross"] - r["a"]*bc)**2
        dena = np.abs(r["a"]*bp)**2 + np.abs(r["a"]*bc)**2
        rows.append(dict(time=float(d["time"]), e=float(np.sqrt(num.sum()/den.sum())),
                         e_low=float(np.sqrt(num[low].sum()/den[low].sum())),
                         e_A=float(np.sqrt(numa.sum()/dena.sum())),
                         rest=float(np.abs(tm["rest"]).sum()/tm["total"].sum()),
                         amp=float(np.sqrt(den.sum()))))
    return rows


def rms(x):
    return float(np.sqrt(np.mean(np.asarray(x)**2)))


def con(f):
    d = sf.read_dump(f)
    fl = d["fields"]
    g, at = st.dump_tensors(d)
    return dict(time=d["time"], H=fl["H"], M=np.stack([fl["Mx"], fl["My"], fl["Mz"]]),
                g=g, A=at, chi=fl["chi"], fl=fl)


def rnr(fl, n, n2):
    """curvature perturbation per mode from a dump (formula of scalar2/t8_rnr.py)"""
    sym = (("gxx", 0, 0), ("gxy", 0, 1), ("gxz", 0, 2), ("gyy", 1, 1), ("gyz", 1, 2),
           ("gzz", 2, 2))
    chib = fl["chi"].mean()
    hub = -fl["K"].mean()/3.0
    pib = fl["Pi"].mean()
    psi, _ = sf.analyse(0.5*(fl["chi"]/chib - 1.0), n)
    nn = n.astype(float)
    for name, i, j in sym:
        c, _ = sf.analyse(fl[name] - (1.0 if i == j else 0.0), n)
        psi = psi + 0.25*(1.0 if i == j else 2.0)*nn[:, i]*nn[:, j]*c/n2
    dphi, _ = sf.analyse(fl["phi"] - fl["phi"].mean(), n)
    return psi + (hub/pib)*dphi


# --------------------------------------------------------------------------- tests
def t0b(R):
    ra, rb = R["a0"][1], R["a1"][1]
    names = sorted(os.path.basename(f) for f in glob.glob(os.path.join(ra, "sr.sf.*")))
    diff = [f for f in names if not (os.path.exists(os.path.join(rb, f)) and
            filecmp.cmp(os.path.join(ra, f), os.path.join(rb, f), shallow=False))]
    extra = sorted(set(os.path.basename(f) for f in glob.glob(os.path.join(rb, "sr.sf.*")))
                   - set(names))
    return dict(files_compared=len(names), differing=diff, only_with_option=len(extra),
                only_with_option_kinds=sorted(set(e.split(".")[-1] for e in extra)),
                held=(len(diff) == 0 and len(names) >= 10))


def t1(R, n, n2, bp, bc):
    f = dumps(R["b1"][1], "srt")[0]
    d = sf.read_dump(f)
    g, at = st.dump_tensors(d)
    r = record(f.replace(".dump", ".tmodes"), n2, False)
    hh = st.synthesise(r["h"]*bp, r["h"]*bc, n, N)
    bb = st.synthesise(r["a"]*bp, r["a"]*bc, n, N)
    th = st.synthesise(r["src"]*bp, r["src"]*bc, n, N)
    # the code's second-order completion: unit determinant, trace-free with gt
    gm = np.zeros((N, N, N, 3, 3))
    bm = np.zeros_like(gm)
    for c, (i, j) in enumerate(st.PAIRS):
        gm[..., i, j] = gm[..., j, i] = hh[c] + (1.0 if i == j else 0.0)
        bm[..., i, j] = bm[..., j, i] = bb[c]
    gm = gm*np.linalg.det(gm)[..., None, None]**(-1.0/3.0)
    tr = np.einsum("...ij,...ij->...", np.linalg.inv(gm), bm)
    bm = bm - tr[..., None, None]*gm/3.0
    eg = max(np.abs(g[c] - (gm[..., i, j] - (1.0 if i == j else 0.0))).max()
             for c, (i, j) in enumerate(st.PAIRS))/rms(hh)
    ea = max(np.abs(at[c] - bm[..., i, j]).max() for c, (i, j) in enumerate(st.PAIRS)) \
        / rms(bb)
    names = ("Thxx", "Thxy", "Thxz", "Thyy", "Thyz")
    et = max(np.abs(d["fields"][nm] - th[c]).max() for c, nm in enumerate(names))/rms(th)
    return dict(gt_max_over_rms=float(eg), At_max_over_rms=float(ea),
                Th_max_over_rms=float(et), rms_h=rms(hh), rms_At=rms(bb), rms_Th=rms(th),
                gt_max_abs=float(eg*rms(hh)),
                # gt is a number near one: its difference is judged in units of rounding
                held=bool(eg*rms(hh) < 1e-15 and max(ea, et) < 1e-11))


def t2(R, n, n2, bp, bc, out, fs, plt):
    res = {}
    for name, lat in (("c_sh25", False), ("c_sh12", False), ("c_la25", True),
                      ("c_la12", True)):
        res[name] = tensor_error(R[name][1], "srt", n, n2, bp, bc, lat)
    last = {k: v[-1] for k, v in res.items()}
    s = dict(lattice_e_max=max(r["e"] for r in res["c_la25"][1:]),
             lattice_eA_max=max(r["e_A"] for r in res["c_la25"][1:]),
             lattice_ratio_end=last["c_la25"]["e"]/last["c_la12"]["e"],
             shells_e_end=last["c_sh25"]["e"], shells_e_low_end=last["c_sh25"]["e_low"],
             shells_e_end_half_step=last["c_sh12"]["e"],
             rest_max=max(r["rest"] for r in res["c_la25"][1:]))
    # lockstep against an independent integration (shells, both steps)
    v, dv = sf.potential("quadratic", mass=1.82877655899024605e-01)
    sh, h0, dh0 = inf.read_mode_file(os.path.join(common.PROB,
                                                  "sr_stochastic_tensor_modes.txt"))
    k = 2.0*np.pi*np.sqrt(sh)/LEN
    lock = {}
    for name in ("c_sh25", "c_sh12"):
        fl = dumps(R[name][1], "srt")
        tt = np.array([sf.read_dump(f)["time"] for f in fl])
        ref = st.reference(v, dv, -2.66679478988261254e+00, 2.97300406808996935e-02,
                           k*k, k, h0, dh0, tt[1:])
        err = []
        for i, f in enumerate(fl[1:]):
            _, tab = st.read_tmodes(f.replace(".dump", ".tmodes"))
            hc = tab[:, 1] + 1j*tab[:, 2]
            err.append(np.sqrt(np.mean(np.abs(hc - ref["h"][i])**2/np.abs(ref["h"][i])**2)))
        lock[name] = (tt[1:], np.array(err))
    s["lockstep_rms_end_cfl025"] = float(lock["c_sh25"][1][-1])
    s["lockstep_rms_max_cfl025"] = float(lock["c_sh25"][1].max())
    s["lockstep_ratio_end"] = float(lock["c_sh25"][1][-1]/lock["c_sh12"][1][-1])
    # entry 5: at scale 1 the lattice difference ends on a floor of second order in the
    # amplitude (test F, t_floor.py); the fall with the step is judged before t = 2
    early = [x["e"]/y["e"] for x, y in zip(res["c_la25"], res["c_la12"]) if 0.1 < x["time"] < 2.2]
    s["lattice_ratio_early"] = [float(min(early)), float(max(early))]
    s["lattice_e_end"] = last["c_la25"]["e"]
    s["held"] = bool(s["lattice_e_max"] <= 5e-5 and s["lattice_e_end"] <= 5e-6
                     and 8 <= s["lattice_ratio_early"][0]
                     and 1e-4 <= s["shells_e_end"] <= 1e-2
                     and s["shells_e_low_end"] <= 2e-4
                     and s["lockstep_rms_max_cfl025"] <= 5e-3
                     and 8 <= s["lockstep_ratio_end"] <= 24)
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.2))
    lab = {"c_sh25": "shells, Courant 0.25", "c_sh12": "shells, 0.125",
           "c_la25": "lattice, 0.25", "c_la12": "lattice, 0.125"}
    for i, name in enumerate(lab):
        t = [r["time"] for r in res[name]][1:]
        ax[0].semilogy(t, [r["e"] for r in res[name]][1:], color=fs.SERIES[i//2],
                       ls="-" if i % 2 == 0 else "--", label=lab[name])
    t = [r["time"] for r in res["c_sh25"]][1:]
    ax[0].semilogy(t, [r["e_low"] for r in res["c_sh25"]][1:], color=fs.PAL["yellow"],
                   label=r"shells, 0.25, $|n|^2\leq16$")
    ax[0].set_xlabel(r"$t\,H_*$")
    ax[0].set_ylabel("rms difference of mesh and lockstep, relative")
    ax[0].legend(fontsize=7)
    ax[1].semilogy(*lock["c_sh25"], color=fs.PAL["blue"], label="Courant 0.25")
    ax[1].semilogy(*lock["c_sh12"], color=fs.PAL["blue"], ls="--", label="0.125")
    ax[1].set_xlabel(r"$t\,H_*$")
    ax[1].set_ylabel("lockstep $h_q$ against SciPy, rms relative")
    ax[1].legend()
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_t2_linear"))
    plt.close(fig)
    s["series"] = {k_: [(r["time"], r["e"], r["e_low"], r["e_A"]) for r in v_]
                   for k_, v_ in res.items()}
    return s


def t34(R, out, fs, plt):
    dx = LEN/N
    m = np.fft.fftfreq(N, d=1.0/N)
    kh = 2.0*np.pi*m/N
    dsym = (sf.d1_symbol(kh)**2 - sf.d2_symbol(kh))/dx**2     # kappa^2 - qq^2 per axis
    ax3 = (dsym[:, None, None], dsym[None, :, None], dsym[None, None, :])
    fp, fm = dumps(R["c_sh25"][1], "srt"), dumps(R["d_m1"][1], "srt")
    fph, fmh, f0 = (dumps(R[k][1], "srt") for k in ("d_ph", "d_mh", "d_0"))
    fcp, fcm = dumps(R["d_cp"][1], "srt"), dumps(R["d_cm"][1], "srt")
    rows = []
    for i in range(len(fm)):
        p, q, ph, mh, z = con(fp[i]), con(fm[i]), con(fph[i]), con(fmh[i]), con(f0[i])
        cp, cm = con(fcp[i]), con(fcm[i])
        om = 0.5*(p["M"] - q["M"])
        oh = 0.5*(p["H"] - q["H"])
        godd = 0.5*(p["g"] - q["g"])
        pred = 0.0
        for c, s3 in zip((0, 3, 5), ax3):
            pred = pred + np.fft.ifftn(np.fft.fftn(godd[c])*s3).real
        pred = pred*p["chi"].mean()
        e1h = 0.5*(p["H"] + q["H"]) - z["H"]
        e2h = 0.5*(ph["H"] + mh["H"]) - z["H"]
        e1m = 0.5*(p["M"] + q["M"]) - z["M"]
        e2m = 0.5*(ph["M"] + mh["M"]) - z["M"]
        gm = np.zeros((N, N, N, 3, 3))
        am = np.zeros_like(gm)
        for c, (a_, b_) in enumerate(st.PAIRS):
            gm[..., a_, b_] = gm[..., b_, a_] = p["g"][c] + (1.0 if a_ == b_ else 0.0)
            am[..., a_, b_] = am[..., b_, a_] = p["A"][c]
        pw = st.tt_power(godd, LEN)
        rows.append(dict(
            time=float(p["time"]), time_minus=float(q["time"]),
            oddM=rms(om)/(rms(p["A"])/dx),
            oddM_continuum=rms(0.5*(cp["M"] - cm["M"]))/(rms(cp["A"])/dx),
            oddH_rms=rms(oh), oddH_vs_pred=rms(oh - pred)/rms(oh),
            oddH_vs_minus_pred=rms(oh + pred)/rms(oh),
            evenH_quarter=rms(e2h)/rms(e1h), evenM_quarter=rms(e2m)/rms(e1m),
            evenH_rms=rms(e1h), evenM_rms=rms(e1m), H0_rms=rms(z["H"]),
            det_minus_1=float(np.abs(np.linalg.det(gm) - 1.0).max()),
            trace_over_maxA=float(np.abs(np.einsum("...ij,...ij->...", np.linalg.inv(gm),
                                                   am)).max()/np.abs(am).max()),
            odd_gt_rest=float(pw["var_rest"]/pw["var_total"])))
    # only dumps taken at the same time in both runs (the last step of the shorter runs is
    # cut to their end time)
    rows_all = rows
    rows = [r for r in rows if abs(r["time"] - r["time_minus"]) < 1e-9]
    late = [r for r in rows if r["time"] >= 0.99]
    s = dict(oddM_max=max(r["oddM"] for r in rows),
             oddM_continuum_min=min(r["oddM_continuum"] for r in late),
             oddH_vs_pred_max=max(r["oddH_vs_pred"] for r in late),
             evenH_quarter=[min(r["evenH_quarter"] for r in late),
                            max(r["evenH_quarter"] for r in late)],
             evenM_quarter=[min(r["evenM_quarter"] for r in late),
                            max(r["evenM_quarter"] for r in late)],
             det_minus_1_max=max(r["det_minus_1"] for r in rows),
             trace_over_maxA_max=max(r["trace_over_maxA"] for r in rows),
             odd_gt_rest_max=max(r["odd_gt_rest"] for r in rows), rows=rows_all)
    s["held_T3"] = bool(s["oddM_max"] < 1e-7 and s["oddM_continuum_min"] > 1e-6
                        and s["oddH_vs_pred_max"] < 1e-3
                        and 0.24 <= s["evenH_quarter"][0] and s["evenH_quarter"][1] <= 0.26
                        and 0.24 <= s["evenM_quarter"][0]
                        and s["evenM_quarter"][1] <= 0.26)
    s["held_T4"] = bool(s["det_minus_1_max"] < 1e-13 and s["trace_over_maxA_max"] < 1e-13
                        and s["odd_gt_rest_max"] < 1e-10)
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.2))
    t = [r["time"] for r in rows]
    ax[0].semilogy(t, [max(r["oddM"], 1e-18) for r in rows], color=fs.PAL["blue"],
                   label=r"odd $M_i$, stencil vector")
    ax[0].semilogy(t, [r["oddM_continuum"] for r in rows], color=fs.PAL["red"],
                   label=r"odd $M_i$, continuum vector")
    ax[0].semilogy(t, [r["oddH_vs_pred"] for r in rows], color=fs.PAL["yellow"],
                   label=r"odd $H$ minus stencil term, relative")
    ax[0].set_xlabel(r"$t\,H_*$")
    ax[0].set_ylabel("first-order parts (see legend)")
    ax[0].legend(fontsize=7)
    ax[1].plot(t, [r["evenH_quarter"] for r in rows], color=fs.PAL["blue"], label="$H$")
    ax[1].plot(t, [r["evenM_quarter"] for r in rows], color=fs.PAL["red"], label="$M_i$")
    ax[1].axhline(0.25, **fs.GUIDE)
    ax[1].set_ylim(0.2, 0.3)
    ax[1].set_xlabel(r"$t\,H_*$")
    ax[1].set_ylabel("even part at half amplitude over full")
    ax[1].legend()
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_t3_constraints"))
    plt.close(fig)
    return s


def t5(R, n, n2):
    fa, fb, fc = (dumps(R[k][1], b) for k, b in (("a0", "sr"), ("eB", "srt"),
                                                  ("eC", "srt")))
    da, db = sf.read_dump(fa[0])["fields"], sf.read_dump(fb[0])["fields"]
    same0 = {k: bool(np.array_equal(da[k], db[k])) for k in ("phi", "Pi", "chi", "K")}
    noise_same = True
    for x, y in zip(fa, fb):
        u, w = sf.read_dump(x)["fields"], sf.read_dump(y)["fields"]
        noise_same = noise_same and all(np.array_equal(u[f"noise{i}"], w[f"noise{i}"])
                                        for i in range(6))
    modes_same = all(filecmp.cmp(x.replace(".dump", ".modes"),
                                 y.replace(".dump", ".modes"), shallow=False)
                     for x, y in zip(fa, fb))
    ea, eb, ec = (sf.read_dump(f[-1])["fields"] for f in (fa, fb, fc))
    sc = rms(ea["phi"] - ea["phi"].mean())
    ra, rb, rc = rnr(ea, n, n2), rnr(eb, n, n2), rnr(ec, n, n2)
    s = dict(t0_identical=same0, scalar_noise_fields_identical=bool(noise_same),
             scalar_mode_records_identical=bool(modes_same), dumps=len(fa),
             dphi_rel=rms(eb["phi"] - ea["phi"])/sc,
             dphi_even_rel=rms(0.5*(eb["phi"] + ec["phi"]) - ea["phi"])/sc,
             dR_rel=float(np.sqrt(np.sum(np.abs(rb - ra)**2)/np.sum(np.abs(ra)**2))),
             dR_even_rel=float(np.sqrt(np.sum(np.abs(0.5*(rb + rc) - ra)**2)
                                       / np.sum(np.abs(ra)**2))))
    s["held"] = bool(all(same0.values()) and noise_same and s["dphi_rel"] < 1e-4
                     and s["dphi_even_rel"] < 1e-6 and s["dR_rel"] < 1e-4)
    return s


def t6(R, n):
    c = []
    for k in ("f_25", "f_12", "f_06"):
        d = sf.read_dump(dumps(R[k][1], "srt")[-1])
        g, _ = st.dump_tensors(d)
        tm = st.tt_modes(g, n)
        c.append((d["time"], np.concatenate([tm["c_plus"], tm["c_cross"]])))
    d1, d2 = rms(np.abs(c[0][1] - c[1][1])), rms(np.abs(c[1][1] - c[2][1]))
    ratio = d1/d2
    return dict(times=[x[0] for x in c], diff_025_0125=d1, diff_0125_00625=d2,
                amp=rms(np.abs(c[2][1])), ratio=ratio, order=float(np.log2(ratio)),
                held=bool(10 <= ratio <= 22))


def t7(R):
    ra, rb = R["g"][1], R["g_restart"][1]
    names = sorted(os.path.basename(f) for f in glob.glob(os.path.join(rb, "srt.sf.*")))
    diff, comp = [], 0
    for f in names:
        x, y = os.path.join(ra, f), os.path.join(rb, f)
        if f.endswith(".hst"):
            la = [ln for ln in open(x) if not ln.startswith("#")]
            lb = [ln for ln in open(y) if not ln.startswith("#")]
            # the continued run appends to a copy of nothing: its records are the tail
            ok = len(lb) > 0 and la[-len(lb):] == lb
        else:
            ok = os.path.exists(x) and filecmp.cmp(x, y, shallow=False)
        comp += 1
        if not ok:
            diff.append(f)
    return dict(files_compared=comp, differing=diff,
                kinds=sorted(set(f.split(".")[-1] for f in names)),
                held=bool(comp > 10 and not diff))


def t8(R, out, fs, plt, name="eB", nmax2=NMAX2, low2=16, tag=""):
    rd = R[name][1]
    n, n2 = sf.mode_set(nmax2)
    bp, bc = st.amplitudes(common.SEED, n)
    al = sf.mode_alpha(common.SEED, 0, 0, n)
    f = dumps(rd, "srt")[-1]
    d = sf.read_dump(f)
    g, _ = st.dump_tensors(d)
    tm = st.tt_modes(g, n, )
    rr = rnr(d["fields"], n, n2)
    r = record(f.replace(".dump", ".tmodes"), n2, False)
    _, tab = sf.read_modes(f.replace(".dump", ".modes"))
    head, _ = sf.read_modes(f.replace(".dump", ".modes"))
    idx = np.searchsorted(tab[:, 0].astype(int), n2)
    rq = (tab[:, 1] + 1j*tab[:, 2])[idx]
    w, _ = inf.window(n2, LEN, head["a"], head["H"], head["eps1"])
    rlin = LEN**-1.5*w*rq
    sh = np.unique(n2)
    num_m, den_m, num_l, den_l, r_ens, cnt = [], [], [], [], [], []
    for q in sh:
        s = n2 == q
        num_m.append(2.0*(np.abs(tm["c_plus"][s])**2 + np.abs(tm["c_cross"][s])**2).sum())
        den_m.append((np.abs(rr[s])**2).sum())
        num_l.append(2.0*(np.abs(r["h"][s]*bp[s])**2 + np.abs(r["h"][s]*bc[s])**2).sum())
        den_l.append((np.abs(rlin[s]*al[s])**2).sum())
        r_ens.append(4.0*np.abs(r["h"][s][0])**2/np.abs(rlin[s][0])**2)
        cnt.append(int(s.sum()))
    r_mesh = np.array(num_m)/np.array(den_m)
    r_real = np.array(num_l)/np.array(den_l)
    r_ens = np.array(r_ens)
    # 16 eps1 at the crossing k = a H of every shell (background of the reference)
    from scipy.optimize import brentq
    bg = inf.Background(inf.quadratic_model())
    hs = bg.h_star
    kk = 2.0*np.pi*np.sqrt(sh)/LEN*hs
    ncr = np.array([brentq(lambda x: q/bg.a_h(x) - 1.0, 0.0, bg.n_star + 8.0)
                    for q in kk])
    sr16 = 16.0*bg.state(ncr)["eps1"]
    low = sh <= low2
    s = dict(time=float(d["time"]), shells=int(sh.size), low_shells_n2_max=low2,
             mesh_over_realisation_low=[float((r_mesh/r_real)[low].min()),
                                        float((r_mesh/r_real)[low].max())],
             mesh_over_realisation_all=[float((r_mesh/r_real).min()),
                                        float((r_mesh/r_real).max())],
             r_linear_over_16eps1=[float((r_ens/sr16).min()), float((r_ens/sr16).max())],
             r_linear=[float(r_ens.min()), float(r_ens.max())],
             r_mesh_median=float(np.median(r_mesh)))
    s["held"] = bool(abs(s["mesh_over_realisation_low"][0] - 1) < 0.01
                     and abs(s["mesh_over_realisation_low"][1] - 1) < 0.01
                     and 0.975 <= s["r_linear_over_16eps1"][0]
                     and s["r_linear_over_16eps1"][1] <= 0.99)
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.2))
    q = np.sqrt(sh)
    ax[0].loglog(q, r_mesh, ".", ms=3, color=fs.PAL["blue"], label="mesh")
    ax[0].loglog(q, r_real, ".", ms=2, color=fs.PAL["red"], label="realisation, linear")
    ax[0].loglog(q, r_ens, color="k", lw=1.0, label="mode functions")
    ax[0].loglog(q, sr16, **fs.GUIDE, label=r"$16\,\varepsilon_1$ at crossing")
    ax[0].set_xlabel(r"$|n|$")
    ax[0].set_ylabel(r"$r=\Delta[h^{TT}_{ij}]/\Delta[\mathcal{R}]$")
    ax[0].legend(fontsize=7)
    ax[1].semilogx(q, r_mesh/r_real - 1.0, ".", ms=3, color=fs.PAL["blue"])
    ax[1].axhline(0.0, **fs.THIN)
    ax[1].set_xlabel(r"$|n|$")
    ax[1].set_ylabel("mesh ratio over linear ratio, minus 1")
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_t8_ratio" + tag))
    plt.close(fig)
    return s


def t9(R, n, n2, out, fs, plt, low2=16, tag=""):
    n_, n2_ = n, n2
    bp, bc = st.amplitudes(common.SEED, n_)
    err = tensor_error(R["iB"][1], "usrt", n_, n2_, bp, bc, False, low2)
    fa, fb = dumps(R["iA"][1], "usr"), dumps(R["iB"][1], "usrt")
    rows = []
    for x, y in zip(fa, fb):
        u, w = sf.read_dump(x), sf.read_dump(y)
        pu, pw = u["fields"]["phi"], w["fields"]["phi"]
        rows.append((u["time"], rms(pw - pu)/rms(pu - pu.mean()),
                     rms(pu - pu.mean())/abs(pu.mean())))
    ca = np.loadtxt(os.path.join(R["iA"][1], "usr.sf.con.hst"))
    cb = np.loadtxt(os.path.join(R["iB"][1], "usrt.sf.con.hst"))
    s = dict(dumps=len(fb), end_time=float(sf.read_dump(fb[-1])["time"]),
             tensor_e_end=err[-1]["e"], tensor_e_low_end=err[-1]["e_low"],
             dphi_rel_max=max(r[1] for r in rows), dphi_rel_end=rows[-1][1],
             contrast_end=rows[-1][2])
    s["held"] = bool(len(fb) == len(fa) and s["end_time"] > 9.9
                     and s["tensor_e_end"] < 1e-2 and s["dphi_rel_max"] < 1e-3)
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.2))
    ax[0].semilogy([r["time"] for r in err][1:], [r["e"] for r in err][1:],
                   color=fs.PAL["blue"], label="tensor, mesh against lockstep")
    ax[0].semilogy([r[0] for r in rows][1:], [r[1] for r in rows][1:],
                   color=fs.PAL["red"], label=r"$\phi$: with tensors against without")
    ax[0].set_xlabel(r"$t\,H_*$")
    ax[0].set_ylabel("relative rms difference")
    ax[0].legend(fontsize=7)
    # record columns 4 and 7: <|H|/[H]>, <|M|/[M]>
    for col, c, lab in ((3, "blue", r"$\langle|H|/[H]\rangle$"),
                        (6, "red", r"$\langle|M|/[M]\rangle$")):
        ax[1].semilogy(ca[:, 0], ca[:, col], color=fs.PAL[c], label=lab + ", scalar only")
        ax[1].semilogy(cb[:, 0], cb[:, col], color=fs.PAL[c], ls="--",
                       label=lab + ", with tensors")
    m = min(len(ca), len(cb))
    late = ca[:m, 0] > 0.5
    for col, key in ((3, "H_ratio"), (6, "M_ratio")):
        q = cb[:m, col][late]/ca[:m, col][late]
        s[key] = [float(q.min()), float(q.max())]
    ax[1].set_ylabel("constraint record")
    ax[1].legend(fontsize=6)
    ax[1].set_xlabel(r"$t\,H_*$")
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_t9_usr" + tag))
    plt.close(fig)
    return s


def t10(R, out, fs, plt):
    s = {}
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.2))
    for i, (name, lab) in enumerate((("c_sh25", "shells"), ("c_la25", "lattice"))):
        h = np.loadtxt(os.path.join(R[name][1], "srt.sf.tens.hst"))
        late = h[:, 0] >= 1.0
        s[lab] = dict(mesh_over_realisation=[float((h[late, 2]/h[late, 4]).min()),
                                             float((h[late, 2]/h[late, 4]).max())],
                      At_mesh_over_realisation=[float((h[late, 3]/h[late, 5]).min()),
                                                float((h[late, 3]/h[late, 5]).max())],
                      end=dict(mesh=float(h[-1, 2]), realisation=float(h[-1, 4]),
                               expectation=float(h[-1, 6]), P_t=h[-1, 8:12].tolist()))
        ax[0].semilogy(h[:, 0], h[:, 2], color=fs.SERIES[i], label=f"mesh, {lab}")
        ax[1].semilogy(h[1:, 0], np.abs(h[1:, 2]/h[1:, 4] - 1.0) + 1e-17,
                       color=fs.SERIES[i], label=lab)
    ax[0].semilogy(h[:, 0], h[:, 4], "k:", label="realisation, linear")
    ax[0].semilogy(h[:, 0], h[:, 6], **fs.GUIDE, label="expectation")
    ax[0].set_xlabel(r"$t\,H_*$")
    ax[0].set_ylabel(r"$\langle h_{ij}h_{ij}\rangle$")
    ax[0].legend(fontsize=7)
    ax[1].set_xlabel(r"$t\,H_*$")
    ax[1].set_ylabel("mesh over realisation, minus 1")
    ax[1].legend()
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_t10_variance"))
    plt.close(fig)
    # sampling: weights of the realisation sum at the end (lattice record)
    n, n2 = sf.mode_set(NMAX2)
    bp, bc = st.amplitudes(common.SEED, n)
    f = dumps(R["c_la25"][1], "srt")[-1]
    r = record(f.replace(".dump", ".tmodes"), n2, True)
    wgt = 4.0*np.abs(r["h"])**2
    real = (wgt*(np.abs(bp)**2 + np.abs(bc)**2)).sum()
    s["sampling"] = dict(realisation=float(real), expectation=float(2.0*wgt.sum()),
                         sd=float(np.sqrt(2.0*(wgt**2).sum())),
                         z=float((real - 2.0*wgt.sum())/np.sqrt(2.0*(wgt**2).sum())))
    la, shl = s["lattice"]["mesh_over_realisation"], s["shells"]["mesh_over_realisation"]
    s["held"] = bool(abs(la[0] - 1) < 1e-4 and abs(la[1] - 1) < 1e-4
                     and abs(shl[0] - 1) < 1e-2 and abs(shl[1] - 1) < 1e-2
                     and abs(s["sampling"]["z"]) < 3)
    return s


def tg(R, n, n2, bp, bc):
    err = tensor_error(R["j"][1], "srt", n, n2, bp, bc, True)
    h = np.loadtxt(os.path.join(R["j"][1], "srt.sf.hst"))
    s = dict(e_max=max(r["e"] for r in err[1:]), eA_max=max(r["e_A"] for r in err[1:]),
             alpha_end=float(h[-1, 6]), dumps=len(err))
    s["held"] = bool(s["e_max"] <= 1e-5 and s["alpha_end"] > 1.05)
    return s


def tl(R, n, n2, bp, bc):
    s = {}
    for name in ("l1", "l2"):
        err = tensor_error(R[name][1], "srt", n, n2, bp, bc, True)
        s[name] = dict(e_max=max(r["e"] for r in err[1:]), dumps=len(err),
                       end_time=err[-1]["time"])
    s["held"] = bool(all(s[k]["e_max"] < 1e-3 and s[k]["end_time"] > 1.99
                         for k in ("l1", "l2")))
    return s


def tb(R):
    fa, fb = dumps(R["m1"][1], "srt"), dumps(R["m8"][1], "srt")
    s = {}
    for lab, i in (("t0", 0), ("end", -1)):
        ga, aa = st.dump_tensors(sf.read_dump(fa[i]))
        gb, ab = st.dump_tensors(sf.read_dump(fb[i]))
        s[lab] = dict(gt_identical=bool(np.array_equal(ga, gb)),
                      At_identical=bool(np.array_equal(aa, ab)),
                      gt_rel=float(np.abs(ga - gb).max()/rms(ga)),
                      At_rel=float(np.abs(aa - ab).max()/rms(aa)))
    s["held"] = bool(s["t0"]["gt_identical"] and s["t0"]["At_identical"]
                     and s["end"]["gt_rel"] < 1e-12 and s["end"]["At_rel"] < 1e-12)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--exe", default=common.EXE_NEW)
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--analyse-only", action="store_true")
    ap.add_argument("--with64", action="store_true")
    a_ = ap.parse_args()
    a_.skip64 = not a_.with64
    out = os.path.abspath(a_.out)
    os.makedirs(out, exist_ok=True)
    R = run_list(out, a_.exe, a_.skip64)
    wall = {}
    if not a_.analyse_only:
        if not a_.skip64:
            case64(out)
        names = list(R)
        times = common.run_many([R[k] for k in names], workers=a_.workers)
        wall = dict(zip(names, times))
        # T7: the same deck with a restart output, straight and continued
        gdir = os.path.join(out, "runs", "g")
        os.makedirs(gdir, exist_ok=True)
        deck = os.path.join(out, "restart.athinput")
        with open(common.DECK["sr"]) as fp:
            txt = fp.read()
        with open(deck, "w") as fp:
            fp.write(txt + "\n<output9>\nfile_type = rst\ndcycle    = 30\n")
        args = common.file_args("sr") + a(time__tlim=3.0, scalar_field__dump_dt=0.5)
        wall["g"] = common.run_case(a_.exe, gdir, deck, args)
        rst = sorted(glob.glob(os.path.join(gdir, "rst", "*.00001.rst")))[0]
        rdir = os.path.join(out, "runs", "g_restart")
        if os.path.isdir(rdir):
            shutil.rmtree(rdir)
        wall["g_restart"] = common.run_case(a_.exe, rdir, rst, [])
    R["g"] = (a_.exe, os.path.join(out, "runs", "g"), "", [])
    R["g_restart"] = (a_.exe, os.path.join(out, "runs", "g_restart"), "", [])

    fs = common.style()
    import matplotlib.pyplot as plt
    n, n2 = sf.mode_set(NMAX2)
    bp, bc = st.amplitudes(common.SEED, n)
    summ = {"exe": a_.exe, "exe_sha256": common.sha256(a_.exe), "wall": wall}

    def do(name, fn, *args):
        try:
            summ[name] = fn(*args)
        except Exception as exc:        # one failing reader must not hide the others
            import traceback
            summ[name] = {"held": False, "error": repr(exc),
                          "trace": traceback.format_exc()}
        common.dump_json(summ, os.path.join(out, "summary.json"))
        s = summ[name]
        print(name, "held" if s.get("held", s.get("held_T3")) else "NOT HELD",
              {k: v for k, v in s.items() if k not in ("rows", "series", "trace")},
              flush=True)

    do("T0b", t0b, R)
    do("T1", t1, R, n, n2, bp, bc)
    do("T2", t2, R, n, n2, bp, bc, out, fs, plt)
    do("T3_T4", t34, R, out, fs, plt)
    do("T5", t5, R, n, n2)
    do("T6", t6, R, n)
    do("T7", t7, R)
    do("T9", t9, R, n, n2, out, fs, plt)
    do("T10", t10, R, out, fs, plt)
    do("G", tg, R, n, n2, bp, bc)
    do("L", tl, R, n, n2, bp, bc)
    do("B", tb, R)
    do("T8", t8, R, out, fs, plt)
    if not a_.skip64:
        do("T8_64", t8, R, out, fs, plt, "h64", 256, 64, "_64")


if __name__ == "__main__":
    main()
