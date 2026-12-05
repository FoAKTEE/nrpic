"""Unit tests of python/nrpic/sf_tt2.py on cases with a closed form.

    python3 t_unit.py <out directory>

U1 projector identities; U2 exactness of the sign-pair separation (through dump files);
U3 the response to one pair of plane-wave scalar modes on de Sitter space against the
closed form; U4 the term-by-term quadratic source against the port of the code's
right-hand side (even part), and the first-order equation of At against its odd part; U5
the first-order leak: where the Hessian's symbol has a TT part; U6 the two forms of the
gauge map agree; U7 a flat space written in synchronous coordinates has no second-order
TT field in the Poisson gauge; U8 order of the time integrator.
Writes unit.json and fig_tt2_unit.png; exit status 1 if a test fails.
"""
import json
import os
import struct
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "python"))
from nrpic import scalar_field as sf      # noqa: E402
from nrpic import sf_tensor as st         # noqa: E402
from nrpic import sf_tt2 as t2            # noqa: E402
from nrpic import figstyle                # noqa: E402

RES, FAIL = {}, []


def check(name, value, bound, lower=False):
    ok = bool(value >= bound) if lower else bool(value <= bound)
    RES[name] = dict(value=float(value), bound=float(bound), ok=ok)
    print(f"{'ok  ' if ok else 'FAIL'} {name}: {value:.3e} ({'>=' if lower else '<='} "
          f"{bound:.1e})")
    if not ok:
        FAIL.append(name)


def rand_sym(rng, n):
    c6 = rng.standard_normal((6, n, n, n))
    return t2.full(c6)


def band_field(rng, nn, nmax):
    """A real random field with wave vectors |n_a| <= nmax."""
    f = np.fft.fftn(rng.standard_normal((nn, nn, nn)))
    m = np.abs(np.fft.fftfreq(nn, d=1.0/nn))
    keep = (m[:, None, None] <= nmax) & (m[None, :, None] <= nmax) & (m[None, None, :] <= nmax)
    return np.fft.ifftn(f*keep).real


def write_dump(fname, time, cycle, fields):
    """One MeshBlock in the layout NRSFDMP2 (scalar_field_diag.cpp)."""
    names = list(fields)
    n = fields[names[0]].shape[0]
    with open(fname, "wb") as fp:
        fp.write(b"NRSFDMP2")
        fp.write(struct.pack("<7q", 1, n, n, n, len(names), cycle, 0))
        fp.write(struct.pack("<d", time))
        for nm in names:
            fp.write(nm.encode().ljust(16, b"\0"))
        fp.write(struct.pack("<4q", 0, 0, 0, 0))
        fp.write(struct.pack("<6d", 0, 1, 0, 1, 0, 1))
        np.stack([fields[nm] for nm in names]).transpose(0, 3, 2, 1).astype("<f8").tofile(fp)


def u1():
    rng = np.random.default_rng(1)
    nn, length = 16, 2.0*np.pi
    pr = t2.Projector(nn)
    x = rand_sym(rng, nn)
    c = pr.coefficients(x)
    xt = pr.field(c)
    check("U1 idempotent", np.abs(pr.coefficients(xt) - c).max()/np.abs(c).max(), 1e-13)
    check("U1 trace-free", np.abs(xt[0, 0] + xt[1, 1] + xt[2, 2]).max()/np.abs(xt).max(),
          1e-13)
    q, q2 = t2.symbols(pr.nvec, nn, length)
    xh = pr.tensor_hat(c)
    div = np.einsum("ai,abi->bi", q.T, xh)
    check("U1 transverse (first difference)", np.abs(div).max()/np.abs(xh).max(), 1e-12)
    f = rng.standard_normal((nn, nn, nn))
    d = np.eye(3)[:, :, None, None, None]*f
    check("U1 TT[delta f]", np.abs(pr.coefficients(d)).max(), 1e-14)
    v = rng.standard_normal((3, nn, nn, nn))
    vh = np.stack([np.fft.fftn(v[a]).ravel() for a in range(3)])
    lh = 1j*(q.T[:, None]*vh[None, :] + q.T[None, :]*vh[:, None])
    lon = np.stack([[np.fft.ifftn(lh[a, b].reshape(nn, nn, nn)).real for b in range(3)]
                    for a in range(3)])
    check("U1 TT[D_i V_j + D_j V_i]", np.abs(pr.coefficients(lon)).max()/np.abs(lon).max(),
          1e-13)
    # agreement with nrpic.sf_tensor.tt_power (per shell)
    c6 = np.stack([x[p] for p in t2.PAIRS])
    ref = st.tt_power(c6, length)
    sh, cnt, dl = pr.shell_power(c, length)
    check("U1 shell power = sf_tensor.tt_power", np.abs(dl/ref["tt"] - 1.0).max(), 1e-12)


def u2(out):
    rng = np.random.default_rng(2)
    nn, length, eps = 16, 2.0*np.pi, 1e-5
    pr = t2.Projector(nn)
    q, q2 = t2.symbols(pr.nvec, nn, length)
    # first order: the code's Hessian of a scalar (leaks), second: a TT field, third: any
    u = band_field(rng, nn, 3)
    uh = np.fft.fftn(u).ravel()
    mh = t2.hessian_symbol(q, q2)
    f1 = np.stack([[np.fft.ifftn((-mh[a, b]*uh).reshape(nn, nn, nn)).real
                    for b in range(3)] for a in range(3)])
    f2 = pr.field(pr.coefficients(rand_sym(rng, nn)))
    f3 = rand_sym(rng, nn)
    names = ("xx", "xy", "xz", "yy", "yz", "zz")

    def member(sg):
        g = np.eye(3)[:, :, None, None, None] + sg*eps*f1 + eps*eps*f2 + sg*eps**3*f3
        d = {"g" + s: g[p] for s, p in zip(names, t2.PAIRS)}
        d.update({"A" + s: sg*eps*f1[p] for s, p in zip(names, t2.PAIRS)})
        return d
    fp_, fm_ = os.path.join(out, "u2p.dump"), os.path.join(out, "u2m.dump")
    write_dump(fp_, 0.5, 7, member(1.0))
    write_dump(fm_, 0.5, 7, member(-1.0))
    r = t2.pair_tt(fp_, fm_, pr)
    want = eps*eps*pr.coefficients(f2)
    leak = eps*pr.coefficients(f1)
    check("U2 the leak is there", np.abs(leak).max()/np.abs(want).max(), 10.0, lower=True)
    # rounding of gt ~ 1: 1e-16 against a second-order field of 1e-10
    check("U2 even TT = second order", np.abs(r["g_even"] - want).max()/np.abs(want).max(),
          1e-5)
    odd = leak + eps**3*pr.coefficients(f3)
    check("U2 odd TT = leak + third order", np.abs(r["g_odd"] - odd).max()/np.abs(odd).max(),
          1e-9)
    check("U2 even At exactly zero", np.abs(r["a_even"]).max(), 0.0)
    os.remove(fp_)
    os.remove(fm_)


def u3():
    """Two plane waves of a frozen scalar field on de Sitter space: X_ij(x, t) in closed
    form against the integrator, continuum symbols."""
    nn, length, hub = 16, 2.0*np.pi, 1.0
    pr = t2.Projector(nn, projector="continuum")
    q, q2 = t2.symbols(pr.nvec, nn, length, deriv="continuum")
    q2s = q2.sum(axis=1)
    k1, k2 = np.array([1.0, 2.0, 0.0]), np.array([2.0, -1.0, 1.0])
    a1, a2, p1, p2 = 0.7, 1.3, 0.4, -1.1
    h = length/nn
    xs = (np.arange(nn) + 0.5)*h
    xx, yy, zz = np.meshgrid(xs, xs, xs, indexing="ij")
    pos = np.stack([xx, yy, zz])
    th1 = np.einsum("a,aijk->ijk", k1, pos) + p1
    th2 = np.einsum("a,aijk->ijk", k2, pos) + p2
    df = (-a1*k1[:, None, None, None]*np.sin(th1) - a2*k2[:, None, None, None]*np.sin(th2))
    zero = np.zeros((nn**3,))
    fl = dict(g=np.zeros((3, 3, nn**3)), dg=np.zeros((3, 3, 3, nn**3)),
              ddg=np.zeros((3, 3, 3, 3, nn**3)), a=np.zeros((3, 3, nn**3)), u=zero,
              du=np.zeros((3, nn**3)), ddu=np.zeros((3, 3, nn**3)), kap=zero,
              dG=np.zeros((3, 3, nn**3)), df=df.reshape(3, -1))
    s_unit = pr.coefficients(t2.quadratic_source(fl, 1.0, ("matter",)))   # chi_b = 1

    def rhs(s):
        t, x, y = s
        chib = np.exp(-2.0*hub*t[0])
        dx, dy = t2.tt_rhs(x, y, chib*s_unit, chib, -3.0*hub, q2s)
        return [np.ones(1), dx, dy]

    out = {}
    for dt in (0.02, 0.01):
        s = [np.zeros(1), np.zeros((2, nn**3), dtype=complex),
             np.zeros((2, nn**3), dtype=complex)]
        ts, errs = [], []
        for cyc in range(int(round(3.0/dt))):
            s = t2.rk4_step(s, rhs, dt)
            if (cyc + 1) % int(round(0.25/dt)) == 0:
                t = s[0][0]
                xnum = pr.field(s[1])
                xex = np.zeros_like(xnum)
                for sg in (1.0, -1.0):
                    qv = k1 + sg*k2
                    tm = -0.5*sg*a1*a2*(np.outer(k1, k2) + np.outer(k2, k1))
                    ep, ec = st.polarisation(qv[None, :])
                    ptm = 0.5*(ep[0]*(ep[0]*tm).sum() + ec[0]*(ec[0]*tm).sum())
                    # X'' + 3 H X' + q^2 X/a^2 = -2 TT[S2] = 16 pi chi_b TT[D f D f]
                    resp = t2.de_sitter_response(np.sqrt(qv @ qv), hub, t, 16.0*np.pi)
                    xex += resp*ptm[:, :, None, None, None]*np.cos(th1 + sg*th2)
                ts.append(t)
                errs.append(np.abs(xnum - xex).max()/np.abs(xex).max())
        out[dt] = (np.array(ts), np.array(errs), xnum, xex)
    check("U3 de Sitter response, dt = 0.01", out[0.01][1].max(), 1e-7)
    check("U3 fourth order in the step", (out[0.02][1].max()/out[0.01][1].max()), 8.0,
          lower=True)
    return out


def make_ref(nroot=16, nmax2=9, second_order=True, **kw):
    deck = t2.read_deck(os.path.join(ROOT, "problems", "scalar", "sr_stochastic.athinput"),
                        [f"mesh/nx1={nroot}", f"scalar_field/noise_nmax2={nmax2}"])
    m = t2.model_from_deck(deck, os.path.join(ROOT, "problems", "scalar",
                                              "sr_stochastic_modes.txt"))
    m.update(kw)
    return t2.Reference(second_order=second_order, **m)


def u4():
    rng = np.random.default_rng(4)
    ref = make_ref()
    m = ref.n.shape[0]
    cplx = lambda *s: rng.standard_normal(s) + 1j*rng.standard_normal(s)
    rows = {}
    for eps in (4e-5, 2e-5, 1e-5):
        rng = np.random.default_rng(4)
        st_ = ref.state
        st_[3] = eps*cplx(5, m)
        for i in (4, 5):
            t6 = t2.full(eps*cplx(6, m))
            t6 -= np.eye(3)[:, :, None]*(t6[0, 0] + t6[1, 1] + t6[2, 2])/3.0
            st_[i] = t6
        st_[6] = eps*cplx(3, m)
        st_[1], st_[2] = 0.0*st_[1], 0.0*st_[2]            # no kicks
        chib, kb = 0.37, -2.6
        fl = ref.mesh_fields(st_)
        tf = lambda x: x - np.eye(3)[:, :, None]*(x[0, 0] + x[1, 1] + x[2, 2])/3.0
        s_cl = tf(t2.clone_source(fl, chib, kb))
        s_fo = tf(t2.quadratic_source(fl, chib))
        rows[eps] = np.abs(s_cl - s_fo).max()/np.abs(s_fo).max()
        if eps == 1e-5:
            parts = {t: np.sqrt((tf(t2.quadratic_source(fl, chib, (t,)))**2).mean())
                     for t in t2.TERMS}
            # odd part of the port against the first-order equation of the reference
            eye = np.eye(3)[:, :, None]
            odd = 0.0
            for sg in (1.0, -1.0):
                odd = odd + 0.5*sg*t2.at_rhs_clone(
                    eye + sg*fl["g"], sg*fl["dg"], sg*fl["ddg"], sg*fl["a"],
                    chib*(1.0 + sg*fl["u"]), sg*chib*fl["du"], sg*chib*fl["ddu"],
                    kb + sg*fl["kap"], sg*fl["dG"], sg*fl["df"])
            # the reference's d_t a at this state with background (chi_b, K_b): rebuild
            q, q2s = ref.q.T, ref.q2s
            sc, g, a, gg = st_[3:7]
            m1 = (0.5*q2s*g + 0.5j*(q[:, None]*gg[None, :] + q[None, :]*gg[:, None])
                  - 0.5*ref.mh*sc[2])
            da = chib*(m1 - eye*(m1[0, 0] + m1[1, 1] + m1[2, 2])/3.0) + kb*a
            lin = t2.full(ref._synth(np.stack([da[p] for p in t2.PAIRS])))
            lin_err = np.abs(odd - lin).max()/np.abs(lin).max()
    check("U4 port (even part) = formula (2.8), eps = 1e-5", rows[1e-5], 1e-6)
    check("U4 remainder is fourth order (ratio of eps 4e-5 to 1e-5)",
          rows[4e-5]/rows[1e-5], 8.0, lower=True)
    check("U4 port (odd part) = first-order equation of At", lin_err, 1e-5)
    check("U4 mesh fields are of order 1e-3 (rms of g)", np.sqrt((fl["g"]**2).mean()), 1e-5,
          lower=True)
    for t, v in parts.items():
        check(f"U4 term '{t}' is not empty", v, 0.0, lower=True)
    return rows


def u5():
    nn, length = 32, 2.0*np.pi
    out = {}
    for name, n in (("axis", (5, 0, 0)), ("diagonal", (4, 4, 4)), ("face", (4, 4, 0)),
                    ("generic", (5, 2, 1))):
        n = np.array([n])
        q, q2 = t2.symbols(n, nn, length)
        mh = t2.hessian_symbol(q, q2)[:, :, 0]
        ep, ec = st.polarisation(st.wave_vector(n, nn))
        out[name] = np.hypot((ep[0]*mh).sum(), (ec[0]*mh).sum())/q2.sum()
    check("U5 no leak on an axis", out["axis"], 1e-14)
    check("U5 no leak on a body diagonal", out["diagonal"], 1e-14)
    check("U5 leak on a face diagonal", out["face"], 1e-4, lower=True)
    check("U5 leak at a generic vector", out["generic"], 1e-5, lower=True)
    # against the cell number at a fixed wave vector: order 6
    r = []
    for nn in (32, 64):
        n = np.array([[5, 2, 1]])
        q, q2 = t2.symbols(n, nn, length)
        mh = t2.hessian_symbol(q, q2)[:, :, 0]
        ep, ec = st.polarisation(st.wave_vector(n, nn))
        r.append(np.hypot((ep[0]*mh).sum(), (ec[0]*mh).sum())/q2.sum())
    check("U5 leak falls as h^6 (ratio 32 to 64 cells)", r[0]/r[1], 50.0, lower=True)
    return out


def u6():
    rng = np.random.default_rng(6)
    nn, length = 16, 2.0*np.pi
    pr = t2.Projector(nn, projector="continuum")
    q, _ = t2.symbols(pr.nvec, nn, length, deriv="continuum")

    def scalar_tensor(e):
        eh = np.fft.fftn(e).ravel()
        qq = (q*q).sum(axis=1)
        return np.stack([[np.fft.ifftn((-2.0*(q[:, a]*q[:, b] - (a == b)*qq/3.0)*eh)
                                       .reshape(nn, nn, nn)).real for b in range(3)]
                         for a in range(3)])

    def tt_field():
        c6 = np.stack([band_field(rng, nn, 3) for _ in range(6)])
        return pr.field(pr.coefficients(t2.full(c6)))

    g1 = scalar_tensor(band_field(rng, nn, 3)) + 0.7*tt_field()
    a1 = scalar_tensor(band_field(rng, nn, 3)) + 0.4*tt_field()
    u = band_field(rng, nn, 3)
    a, hub = 1.7, 0.9
    ga = t2.poisson_terms(g1, a1, u, a, hub, length, deriv="continuum", form="G1")
    gb = t2.poisson_terms(g1, a1, u, a, hub, length, deriv="continuum", form="91")
    sc = np.abs(ga["ss"]).max()
    check("U6 gauge map: form (G.1) = form (9.1)", np.abs(ga["total"] - gb["total"]).max()/sc,
          1e-11)
    # scalar-only: the closed combination of entry 1 (d)
    g1s = scalar_tensor(band_field(rng, nn, 3))
    a1s = scalar_tensor(band_field(rng, nn, 3))
    gs = t2.poisson_terms(g1s, a1s, u, a, hub, length, deriv="continuum", form="G1")
    check("U6 scalar-only: no tensor terms", (np.abs(gs["st"]).max() + np.abs(gs["tt"]).max())
          / np.abs(gs["ss"]).max(), 1e-12)


def u7():
    """Minkowski space in the coordinates x -> x + eps grad L: gamma = (1 + eps ddL)^2,
    a synchronous metric whose Poisson-gauge second-order TT field vanishes."""
    rng = np.random.default_rng(7)
    nn, length = 16, 2.0*np.pi
    pr = t2.Projector(nn, projector="continuum")
    q, _ = t2.symbols(pr.nvec, nn, length, deriv="continuum")
    lh = np.fft.fftn(band_field(rng, nn, 3)).ravel()
    ddl = np.stack([[np.fft.ifftn((-q[:, a]*q[:, b]*lh).reshape(nn, nn, nn)).real
                     for b in range(3)] for a in range(3)])
    ddl /= np.abs(ddl).max()
    res = {}
    for eps in (2e-3, 1e-3):
        mem = {}
        for sg in (1.0, -1.0):
            j = np.eye(3)[:, :, None, None, None] + sg*eps*ddl
            gam = np.einsum("ik...,jk...->ij...", j, j)
            det = np.linalg.det(gam.transpose(2, 3, 4, 0, 1))
            chi = det**(-1.0/3.0)
            mem[sg] = (chi*gam, chi)
        g_even = 0.5*(mem[1.0][0] + mem[-1.0][0])
        g_odd = 0.5*(mem[1.0][0] - mem[-1.0][0])
        chi_even = 0.5*(mem[1.0][1] + mem[-1.0][1])
        u = 0.5*(mem[1.0][1] - mem[-1.0][1])/chi_even
        x_code = pr.coefficients(g_even - np.eye(3)[:, :, None, None, None])
        gt = t2.poisson_terms(g_odd, np.zeros_like(g_odd), u, 1.0, 0.0, length,
                              deriv="continuum")
        res[eps] = np.abs(x_code + gt["total"]).max()/np.abs(x_code).max()
    check("U7 flat space: X(Poisson) = 0, eps = 1e-3", res[1e-3], 1e-5)
    check("U7 remainder is fourth order", res[2e-3]/res[1e-3], 3.5, lower=True)
    return res


def u8():
    errs = []
    for dt in (0.1, 0.05):
        s = [np.ones(1)]
        for _ in range(int(round(1.0/dt))):
            s = t2.rk4_step(s, lambda y: [-y[0]], dt)
        errs.append(abs(s[0][0] - np.exp(-1.0)))
    check("U8 integrator: order 4", np.log2(errs[0]/errs[1]), 3.7, lower=True)


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    u1()
    u2(out)
    r3 = u3()
    r4 = u4()
    r5 = u5()
    u6()
    r7 = u7()
    u8()
    with open(os.path.join(out, "unit.json"), "w") as fp:
        json.dump(RES, fp, indent=1)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.2))
    ts, er, xnum, xex = r3[0.01]
    nn = xnum.shape[-1]
    axs[0].plot(xex[0, 1, :, 3, 5], "k-", label="closed form")
    axs[0].plot(xnum[0, 1, :, 3, 5], "o", ms=3, label="integrator")
    axs[0].set_xlabel("cell index $i$")
    axs[0].set_ylabel(r"$X_{xy}$ at $t=3$")
    axs[0].legend()
    for dt, col in ((0.02, "C1"), (0.01, "C0")):
        axs[1].semilogy(r3[dt][0], r3[dt][1], "o-", color=col, ms=3, label=f"step {dt}")
    axs[1].set_xlabel("$t$")
    axs[1].set_ylabel("relative error of $X_{ij}$")
    axs[1].legend()
    e = np.array(sorted(r4))
    axs[2].loglog(e, [r4[x] for x in e], "o-", label="port $-$ formula")
    axs[2].loglog(e, r4[e[0]]*(e/e[0])**2, "k:", label=r"$\propto\epsilon^2$")
    e7 = np.array(sorted(r7))
    axs[2].loglog(e7, [r7[x] for x in e7], "s-", label="flat space, Poisson")
    axs[2].set_xlabel(r"amplitude $\epsilon$")
    axs[2].set_ylabel("relative remainder")
    axs[2].legend()
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_tt2_unit.png"), dpi=150)
    print("failed:", FAIL if FAIL else "none")
    sys.exit(1 if FAIL else 0)


if __name__ == "__main__":
    main()
