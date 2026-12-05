"""Unit tests of python/nrpic/sf_tt2_mean.py (JOURNAL-tt2-ensemble.md, entry 2).

    python3 t_mean_unit.py <out directory>

M1 (= R1) one pair of plane waves of a frozen field on de Sitter space against the closed
form of U3; M2 the synthesis X = sum_p m_p Z_p with the draws of a seed against the
per-realisation reference sf_tt2.Reference, wave vector by wave vector (scalar sector;
matter channel; both sectors; aliased pairs with the control sigma = +1; kicks off); M3
(= R3) the gauge maps: Poisson forms against sf_tt2.poisson_terms, flat forms against a
mesh evaluation, the algebra of (F.1) against the literal rule (E.8) with continuum
symbols, an exact time shift of FLRW, the band between the lattice forms; M4 the Wick
mean and the exact variance against 4000 random draws, with the two controls; M5 decks
outside the assumptions about the noise are refused.
Writes mean_unit.json and fig_tt2mean_unit.png; exit status 1 if a test fails.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import sf_tensor as st         # noqa: E402
from nrpic import sf_tt2 as t2            # noqa: E402
from nrpic import sf_tt2_mean as tm       # noqa: E402
from nrpic import figstyle                # noqa: E402

PROB = os.path.join(ROOT, "problems", "scalar")
RES, FAIL, PLOT = {}, [], {}
PAIRS = t2.PAIRS


def check(name, value, bound, lower=False, judged=True):
    """judged = False: a prediction of the journal about a SIZE (not a property of the
    module): recorded with its outcome, not counted in the exit status."""
    ok = bool(value >= bound) if lower else bool(value <= bound)
    RES[name] = dict(value=float(value), bound=float(bound), ok=ok, judged=judged)
    word = ("ok  " if ok else "FAIL") if judged else ("held" if ok else "PREDICTION FAILED")
    print(f"{word} {name}: {value:.3e} ({'>=' if lower else '<='} {bound:.1e})", flush=True)
    if judged and not ok:
        FAIL.append(name)


# ------------------------------------------------------------------ M1 = R1
class Frozen:
    """Two plane waves of a frozen field on de Sitter space (H = 1) as a transfer."""
    dof = "R"

    def __init__(self, nvec, amps, nroot, length, dt):
        self.n = np.asarray(nvec, dtype=np.int64)
        self.q, q2 = t2.symbols(self.n, nroot, length, deriv="continuum")
        self.mh = t2.hessian_symbol(self.q, q2)
        self.ep_m, self.ec_m = st.polarisation(self.q)
        self.dt = dt
        m = self.n.shape[0]
        sc = np.zeros((5, m), dtype=complex)
        sc[0] = amps
        z33 = np.zeros((3, 3, m), dtype=complex)
        self.state = [np.zeros(3), np.zeros(1), np.zeros(1), sc, z33, z33.copy(),
                      np.zeros((3, m), dtype=complex), np.zeros(1), np.zeros(1)]

    def background(self, bg, r, dr):
        a = np.exp(bg[2])
        return dict(a=a, H=1.0, chib=1.0/(a*a), Kb=-3.0, pib=0.0, eps1=0.0)

    def rhs(self, s):
        return [np.array([0.0, 0.0, 1.0])] + [0.0*x for x in s[1:]]


def m1():
    nn, length = 16, 2.0*np.pi
    k1, k2 = np.array([1, 2, 0]), np.array([2, -1, 1])
    a1, a2, p1, p2 = 0.7, 1.3, 0.4, -1.1
    amps = np.array([0.5*a1*np.exp(1j*p1), 0.5*a2*np.exp(1j*p2)])
    qv = np.array([k1 + k2, k1 - k2])
    out = {}
    for dt in (0.02, 0.01):
        mr = tm.MeanReference([Frozen([k1, k2], amps, nn, length, dt)], nn, length, qv,
                              deriv="continuum", rest=False)
        assert mr.i1.size == 2
        ts, errs = [], []
        every = int(round(0.25/dt))
        for c in range(every, int(round(3.0/dt)) + 1, every):
            s = mr.run(cycles=[c])[0]
            x = mr.realise(s["Z"]["matter"], np.ones(4))
            xex = np.zeros_like(x)
            for iq, sg in enumerate((1.0, -1.0)):
                qk = (k1 + sg*k2).astype(float)
                tmat = -0.5*sg*a1*a2*(np.outer(k1, k2) + np.outer(k2, k1))
                ep, ec = st.polarisation(qk[None, :])
                resp = t2.de_sitter_response(np.sqrt(qk @ qk), 1.0, s["time"], 16.0*np.pi)
                ph = 0.5*np.exp(1j*(p1 + sg*p2))
                xex[iq] = resp*ph*0.5*np.array([(ep[0]*tmat).sum(), (ec[0]*tmat).sum()])
            ts.append(s["time"])
            errs.append(np.abs(x - xex).max()/np.abs(xex).max())
        out[dt] = (np.array(ts), np.array(errs))
        dec = np.abs(s["Z"]["dec"] - s["Z"]["matter"]).max()
    check("M1 (R1) frozen pair on de Sitter, step 0.01", out[0.01][1].max(), 1e-7)
    ratio = out[0.02][1].max()/out[0.01][1].max()
    check("M1 (R1) error ratio of steps 0.02 and 0.01, at least 14", ratio, 14.0, lower=True)
    check("M1 (R1) error ratio at most 18", ratio, 18.0)
    check("M1 decoupling channel equals the matter channel without a background field",
          dec, 0.0)
    PLOT["m1"] = out


# ------------------------------------------------------------------ M2, M3
def deck_model(deck, nroot, nmax2, extra=()):
    ov = [f"mesh/nx1={nroot}", f"scalar_field/noise_nmax2={nmax2}",
          "scalar_field/noise_mode_file=" + os.path.join(PROB, deck + "_modes.txt")] \
        + list(extra)
    name = deck + ".athinput"
    if deck == "usr_stochastic_tensor":
        ov[2] = "scalar_field/noise_mode_file=" + os.path.join(PROB,
                                                              "usr_stochastic_modes.txt")
        ov.append("scalar_field/noise_tensor_mode_file="
                  + os.path.join(PROB, "usr_stochastic_tensor_modes.txt"))
    return os.path.join(PROB, name), ov


class NoKick(t2.Reference):
    """The per-realisation reference with the scalar kicks off."""

    def background(self, bg, r, dr):
        b = super().background(bg, r, dr)
        b["src"] = 0.0*b["src"]
        return b


def flat_mesh(g1, a1, u1, a, hub, length, nghost, deriv):
    """Mesh evaluation (transforms) of what the flat-gauge map adds to the Poisson form
    G1, forms F1 and F2, and of the whole flat map by the literal rule (E.8) from the
    code's gauge (added to P[g2])."""
    nn = g1.shape[-1]
    proj = t2.Projector(nn, nghost, "stencil" if deriv == "stencil" else "continuum")
    q, _ = t2.symbols(proj.nvec, nn, length, nghost, deriv)
    q = q.T
    qq = (q*q).sum(axis=0)
    ok = qq > 1e-12*qq.max()
    iqq = np.where(ok, 1.0/np.where(ok, qq, 1.0), 0.0)
    hat = lambda x: (np.fft.fftn(x.reshape(nn, nn, nn))/nn**3).ravel()
    real = lambda xh: np.fft.ifftn(xh.reshape(nn, nn, nn)).real.ravel()*nn**3
    gh = np.stack([hat(g1[p]) for p in PAIRS])
    ah = np.stack([hat(a1[p]) for p in PAIRS])
    w = np.array([1.0 if p[0] == p[1] else 2.0 for p in PAIRS])
    qqp = np.stack([q[p[0]]*q[p[1]] for p in PAIRS])
    eh = -0.75*(w[:, None]*qqp*gh).sum(axis=0)*iqq*iqq
    edh = 1.5*(w[:, None]*qqp*ah).sum(axis=0)*iqq*iqq
    psih = 0.5*hat(u1) - qq*eh/3.0
    bigh = psih + hub*a*a*edh
    grad = lambda xh: np.stack([real(1j*q[c]*xh) for c in range(3)])
    hess = lambda xh: t2.full(np.stack([real(-qqp[p]*xh) for p in range(6)]))
    psi, big = real(psih), real(bigh)
    ch, cdh = proj.coefficients(g1), -2.0*proj.coefficients(a1)
    h = proj.field(ch).reshape(3, 3, -1)
    hd = proj.field(cdh).reshape(3, 3, -1)
    fst = (big/hub)*(2.0*hub*h + hd)
    dbig = grad(bigh)
    out = dict(F1=proj.coefficients(fst - dbig[:, None]*dbig[None, :]/(a*a*hub**2)),
               F2=proj.coefficients(fst + big*hess(bigh)/(a*a*hub**2)))
    # the literal rule: X(flat) - P[g2] = P[-u g + (1/2) bracket], L = -E, T = psi/H
    e2, ed2, de, ded, dpsi = hess(eh), hess(edh), grad(eh), grad(edh), grad(psih)
    hh = proj.tensor_hat(ch)
    dh = np.stack([t2.full(np.stack([real(1j*q[c]*hh[p]) for p in PAIRS]))
                   for c in range(3)])
    e3 = np.stack([t2.full(np.stack([real(-1j*q[c]*qqp[p]*eh) for p in range(6)]))
                   for c in range(3)])
    br = ((psi/hub)*(4.0*hub*e2 + 4.0*hub*h + 2.0*ed2 + 2.0*hd)
          - 2.0*np.einsum("kX,kijX->ijX", de, e3) - 2.0*np.einsum("kX,kijX->ijX", de, dh)
          + 4.0*psi*e2 - 4.0*np.einsum("kiX,kjX->ijX", e2, e2)
          - 2.0*(np.einsum("kiX,kjX->ijX", e2, h) + np.einsum("kjX,kiX->ijX", e2, h))
          - (2.0/(a*a*hub**2))*dpsi[:, None]*dpsi[None, :]
          - (1.0/hub)*(ded[:, None]*dpsi[None, :] + dpsi[:, None]*ded[None, :]))
    out["direct"] = proj.coefficients(-u1.ravel()*g1.reshape(3, 3, -1) + 0.5*br)
    return out


def synth_case(label, deck, nroot, nmax2, ncyc, kicks=True, gauge=False, extra=(),
               n2max=None):
    path, ov = deck_model(deck, nroot, nmax2, extra)
    mr = tm.from_deck(path, ov + ([] if kicks else [f"scalar_field/noise_kick_{k}=false"
                                                    for k in ("pi", "k", "a")]),
                      n2max=n2max or nmax2)
    snap = mr.run(cycles=[ncyc])[0]
    model = t2.model_from_deck(t2.read_deck(path, ov))
    ref = (t2.Reference if kicks else NoKick)(**model)
    rs = ref.run([ncyc])[0]
    idx = np.ravel_multi_index((mr.qvec % nroot).T, (nroot, nroot, nroot))
    a = mr.draws(model["seed"])
    on_mesh = lambda zv: mr.realise(zv, a)*mr.phase_q[:, None]
    xr = rs["X"][:, idx].T
    scale = np.abs(xr).max()
    check(f"M2 {label}: synthesis against sf_tt2.Reference ({mr.i1.size} pairs, "
          f"{mr.aliased} aliased, dofs {''.join(mr.dofs)})",
          np.abs(on_mesh(snap["Z"]["code"]) - xr).max()/scale, 1e-12)
    out = dict(mr=mr, snap=snap, ref=ref, rs=rs, idx=idx, a=a, on_mesh=on_mesh, model=model)
    if gauge:
        fl = ref.mesh_fields()
        nn = nroot
        g1 = fl["g"].reshape(3, 3, nn, nn, nn)
        a1 = fl["a"].reshape(3, 3, nn, nn, nn)
        u1 = fl["u"].reshape(nn, nn, nn)
        args = (g1, a1, u1, rs["a"], rs["H"], model["length"], model["nghost"])
        tot = {}
        for form, name in (("G1", "poisson"), ("91", "poisson91")):
            pt = t2.poisson_terms(*args, deriv="stencil", form=form)["total"][:, idx].T
            mine = on_mesh(snap["Z"][name] - snap["Z"]["code"])
            tot[name] = mine
            check(f"M3 {label}: Poisson form {form} against sf_tt2.poisson_terms",
                  np.abs(mine - pt).max()/np.abs(pt).max(), 1e-12)
        fm = flat_mesh(*args, deriv="stencil")
        for form, name in (("F1", "flat"), ("F2", "flat2")):
            mine = on_mesh(snap["Z"][name] - snap["Z"]["poisson"])
            tot[name] = mine
            ex = fm[form][:, idx].T
            check(f"M3 {label}: flat form {form} against the mesh evaluation",
                  np.abs(mine - ex).max()/np.abs(ex).max(), 1e-12)
        syn = on_mesh(snap["Z"]["syn"] - snap["Z"]["code"])
        ex = t2.Projector(nn, model["nghost"]).coefficients(
            (-u1[None, None]*g1))[:, idx].T
        check(f"M3 {label}: -P[u g] against the mesh evaluation",
              np.abs(syn - ex).max()/max(np.abs(ex).max(), 1e-300), 1e-12)
        rms = lambda x: float(np.sqrt((np.abs(x)**2).mean()))
        out["band"] = dict(
            cells=nroot, X=rms(xr), poisson_terms=rms(tot["poisson"]),
            flat_terms=rms(tot["flat"]),
            poisson_band=rms(tot["poisson"] - tot["poisson91"])/rms(tot["poisson"]),
            flat_band=rms(tot["flat"] - tot["flat2"])/rms(tot["flat"]))
    return out


def m2_m3():
    c = synth_case("scalar sector, 16 cells", "sr_stochastic", 16, 9, 12, gauge=True)
    mr, snap = c["mr"], c["snap"]
    refm = t2.Reference(terms=("matter",), **c["model"])
    xm = refm.run([12])[0]["X"][:, c["idx"]].T
    check("M2 matter channel against Reference(terms = matter)",
          np.abs(c["on_mesh"](snap["Z"]["matter"]) - xm).max()/np.abs(xm).max(), 1e-12)
    bands = [c["band"]]
    c2 = synth_case("both sectors, 16 cells", "usr_stochastic_tensor", 16, 9, 12, gauge=True)
    bands.append(c2["band"])
    c3 = synth_case("both sectors, 32 cells", "usr_stochastic_tensor", 32, 9, 12, gauge=True)
    bands.append(c3["band"])
    # 8 cells, wave vectors up to |q|^2 = 14 (beyond the kick set): pairs k1 + k2 = q -
    # N e that are not collinear with q, so that their TT kernel is not zero
    c4 = synth_case("aliased pairs, 8 cells", "sr_stochastic", 8, 9, 12, n2max=14)
    mr4 = c4["mr"]
    live = (mr4.sig < 0) & (np.abs(c4["snap"]["Z"]["code"]).max(axis=1) > 0)
    check("M2 aliased case has pairs with sigma = -1 and a kernel that is not zero",
          live.sum(), 1, lower=True)
    wrong = mr4.realise(c4["snap"]["Z"]["code"]*mr4.sig[:, None],
                        c4["a"])*mr4.phase_q[:, None]
    xr = c4["rs"]["X"][:, c4["idx"]].T
    check("M2 control: sigma = +1 on the aliased case must differ",
          np.abs(wrong - xr).max()/np.abs(xr).max(), 1e-3, lower=True)
    synth_case("kicks off, 16 cells", "sr_stochastic", 16, 9, 12, kicks=False)
    for b in bands[1:]:
        lo, hi = (3e-3, 1.0) if b["cells"] == 16 else (4e-6, 4e-3)
        for k in ("poisson_band", "flat_band"):
            check(f"M3 band {k} at {b['cells']} cells (both sectors) at least {lo:.0e}",
                  b[k], lo, lower=True, judged=False)
            check(f"M3 band {k} at {b['cells']} cells (both sectors) at most {hi:.0e}",
                  b[k], hi, judged=False)
    RES["bands"] = bands
    for b, lab in zip(bands, ("scalar 16", "both 16", "both 32")):
        print(f"     band {lab}: Poisson terms {b['poisson_terms']:.3e}, band "
              f"{b['poisson_band']:.3e} of them; flat terms {b['flat_terms']:.3e}, band "
              f"{b['flat_band']:.3e} of them; X {b['X']:.3e}")
    # the algebra of (F.1): continuum symbols, random band-limited fields
    rng = np.random.default_rng(7)
    nn, length, a, hub = 16, 2.0*np.pi, 1.7, 0.8

    def band(nmax=3):
        f = np.fft.fftn(rng.standard_normal((nn, nn, nn)))
        m = np.abs(np.fft.fftfreq(nn, d=1.0/nn))
        keep = ((m[:, None, None] <= nmax) & (m[None, :, None] <= nmax)
                & (m[None, None, :] <= nmax))
        keep[0, 0, 0] = False
        return np.fft.ifftn(f*keep).real
    # first-order fields of the code's gauge with a scalar and a tensor part and no
    # vector part (the maps are those of scalar and tensor perturbations): g = 2 (d_i d_j
    # - delta lap/3) E + h, a = -(1/2) d_t g
    pc = t2.Projector(nn, 4, "continuum")
    kc = (2.0*np.pi/length)*pc.nvec.T.astype(float)
    k2c = (kc*kc).sum(axis=0)

    def first_order():
        eh_ = (np.fft.fftn(band())/nn**3).ravel()
        scal = np.stack([np.fft.ifftn((-(kc[i]*kc[j]) + (i == j)*k2c/3.0).reshape(nn, nn, nn)
                                      * eh_.reshape(nn, nn, nn)).real*nn**3
                         for i, j in PAIRS])
        sym = t2.full(np.stack([band() for _ in range(6)]))
        return 2.0*t2.full(scal) + pc.field(pc.coefficients(sym))
    g1, a1, u1 = 1e-2*first_order(), -0.5e-2*first_order(), 1e-2*band()
    args = (g1, a1, u1, a, hub, length, 4)
    p91 = t2.poisson_terms(*args, deriv="continuum", form="91")["total"]
    pg = t2.poisson_terms(*args, deriv="continuum", form="G1")["total"]
    fm = flat_mesh(*args, deriv="continuum")
    den = np.abs(fm["direct"]).max()
    check("M3 continuum symbols: Poisson forms G1 and 91 agree on these fields",
          np.abs(pg - p91).max()/np.abs(pg).max(), 1e-12)
    check("M3 continuum symbols: (G.1) + (F.1) equals the literal rule (E.8)",
          np.abs(pg + fm["F1"] - fm["direct"]).max()/den, 1e-12)
    check("M3 continuum symbols: forms F1 and F2 agree",
          np.abs(fm["F1"] - fm["F2"]).max()/np.abs(fm["F1"]).max(), 1e-12)
    fs = flat_mesh(*args, deriv="stencil")
    check("M3 stencil symbols: forms F1 and F2 differ (the band exists)",
          np.abs(fs["F1"] - fs["F2"]).max()/np.abs(fs["F1"]).max(), 1e-6, lower=True)
    # exact case: FLRW with the time shifted, t = t' + eps T(x); g'_ij = a(t' + eps T)^2
    # delta_ij - eps^2 d_i T d_j T exactly.  Rule (E.8) back to the flat slicing.
    eps, tt = 1e-3, band()
    proj = t2.Projector(nn, 4, "continuum")
    q = (2.0*np.pi/length)*proj.nvec.T.astype(float)
    th = (np.fft.fftn(tt)/nn**3).ravel()
    dt_ = np.stack([np.fft.ifftn((1j*q[c]*th).reshape(nn, nn, nn)).real.ravel()*nn**3
                    for c in range(3)])
    x_old = proj.coefficients(-eps**2*dt_[:, None]*dt_[None, :]/a**2)
    b_old, t_gen = -eps*dt_/a**2, -eps*dt_         # gradients of b' and of T_gen = psi'/H
    x_new = x_old + proj.coefficients(0.5*(b_old[:, None]*t_gen[None, :]
                                           + t_gen[:, None]*b_old[None, :]))
    check("M3 exact time shift of FLRW: X(flat) = 0 by the rule (E.8)",
          np.abs(x_new).max()/np.abs(x_old).max(), 1e-12)
    return c


# ------------------------------------------------------------------ M4
def m4(c):
    mr = c["mr"]
    snap = mr.run(cycles=[24])[0]
    zv = snap["Z"]["code"]
    sh, cnt, mean, sdg = mr.shell_power(zv)
    _, vg, vc = mr.shell_variance(zv)
    rng = np.random.default_rng(11)
    nd = 4000
    est = mr.shell_estimate(mr.realise(zv, mr.random_draws(rng, nd)))
    smean, svar = est.mean(axis=0), est.var(axis=0, ddof=1)
    se = np.sqrt((vg + vc)/nd)
    z = (smean - mean)/se
    check("M4 Wick mean against 4000 draws: largest |z| over the shells", np.abs(z).max(), 4.0)
    ratio = svar/(vg + vc)
    check("M4 exact variance (E.7): smallest sample/formula", ratio.min(), 0.75, lower=True)
    check("M4 exact variance (E.7): largest sample/formula", ratio.max(), 1.33)
    short = (vg < 0.9*svar).mean()
    check("M4 the Gaussian part alone is short by more than 10 per cent on at least half "
          "of the shells", short, 0.5, lower=True)
    check("M4 shell_power's Gaussian sd equals sqrt of the Gaussian variance",
          np.abs(sdg**2/vg - 1.0).max(), 1e-12)
    half = mr.shell_power(zv, control="half")[2]
    zh = (smean - half)/(se*0.5)
    check("M4 control 'half' (one pairing dropped): mean over half", (smean/half).mean(), 1.9,
          lower=True)
    check("M4 control 'half' must fail: smallest |z|", np.abs(zh).min(), 10.0, lower=True)
    coh = mr.shell_power(zv, control="coherent")[2]
    zc = (smean - coh)/se
    check("M4 control 'coherent' (disconnected pairing kept) must fail on at least half of "
          "the shells", (np.abs(zc) > 4.0).mean(), 0.5, lower=True)
    PLOT["m4"] = dict(sh=sh, mean=mean, smean=smean, se=se, vg=vg, vc=vc, svar=svar,
                      half=half, coh=coh, z=z)
    RES["m4_rows"] = dict(shells=sh.tolist(), z=z.tolist(), var_ratio=ratio.tolist(),
                          gauss_share=(vg/(vg + vc)).tolist(),
                          coherent_over_mean=(coh/mean).tolist())


def figure(out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, ax = plt.subplots(1, 3, figsize=(10.5, 3.2))
    for dt, mk in ((0.02, "o-"), (0.01, "s-")):
        ax[0].semilogy(PLOT["m1"][dt][0], PLOT["m1"][dt][1], mk, ms=3, label=f"step {dt}")
    ax[0].set_xlabel("$t$")
    ax[0].set_ylabel("relative error of the pair response")
    ax[0].set_title("R1: frozen pair, de Sitter", fontsize=9)
    ax[0].legend(fontsize=7)
    p = PLOT["m4"]
    x = np.arange(p["sh"].size)
    ax[1].errorbar(x, p["smean"]/p["mean"], yerr=p["se"]/p["mean"], fmt="o", ms=3,
                   label="4000 draws / (E.5)")
    ax[1].plot(x, p["half"]/p["mean"], "v", ms=3, label="control: one pairing dropped")
    ax[1].plot(x, np.minimum(p["coh"]/p["mean"], 3.0), "^", ms=3,
               label="control: disconnected kept (capped at 3)")
    ax[1].axhline(1.0, color="k", lw=0.5)
    ax[1].set_xticks(x)
    ax[1].set_xticklabels(p["sh"], fontsize=6)
    ax[1].set_xlabel("$|n|^2$")
    ax[1].set_ylabel("shell power / mean reference")
    ax[1].legend(fontsize=6)
    ax[2].plot(x, p["svar"]/(p["vg"] + p["vc"]), "o", ms=3, label="sample / exact (E.7)")
    ax[2].plot(x, p["svar"]/p["vg"], "x", ms=4, label="sample / Gaussian part")
    ax[2].axhline(1.0, color="k", lw=0.5)
    ax[2].set_xticks(x)
    ax[2].set_xticklabels(p["sh"], fontsize=6)
    ax[2].set_xlabel("$|n|^2$")
    ax[2].set_ylabel("variance of one realisation's shell power")
    ax[2].legend(fontsize=6)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_tt2mean_unit.png"), dpi=150)


def m5():
    """Decks outside the assumptions about the noise are refused."""
    path, ov = deck_model("sr_stochastic", 16, 9)
    cases = {"noise_level = 1": ["scalar_field/noise_level=1"],
             "noise_level = 2": ["scalar_field/noise_level=2"],
             "one scalar kick off": ["scalar_field/noise_kick_k=false"],
             "two fields": ["scalar_field/nfields=2"],
             "a 1+log lapse": ["z4c/lapse_oplog=2.0"],
             "noise_mode_eq = mesh": ["scalar_field/noise_mode_eq=mesh"],
             "nmax2 above (N/2 - 1)^2": ["scalar_field/noise_nmax2=64"]}
    for lab, extra in cases.items():
        try:
            tm.model_from_deck(t2.read_deck(path, ov + extra))
            refused = 0.0
        except ValueError:
            refused = 1.0
        check(f"M5 refused: {lab}", refused, 1.0, lower=True)
    try:
        tm.model_from_deck(t2.read_deck(path, ov + [f"scalar_field/noise_kick_{k}=false"
                                                    for k in ("pi", "k", "a")]))
        ok = 1.0
    except ValueError:
        ok = 0.0
    check("M5 accepted: the three scalar kicks off", ok, 1.0, lower=True)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    m1()
    c = m2_m3()
    m4(c)
    m5()
    RES["failed"] = FAIL
    with open(os.path.join(out, "mean_unit.json"), "w") as fp:
        json.dump(RES, fp, indent=1)
    figure(out)
    print(f"{len([k for k, v in RES.items() if isinstance(v, dict) and 'ok' in v])} checks, "
          f"{len(FAIL)} failed")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
