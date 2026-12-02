"""Track E future/f12: references and decks for the first science decks with several scalar fields (F12, F7).

Extends `../../plan/mf/twofield_ref.py` (its Model class is imported, nothing of it is changed) and uses Track E's
own tools of `../../mf_check/mfref.py` (window, hemisphere, draws of Track E's Philox re-implementation, placement,
mode-file reader/writer). Nothing of core's python/nrpic/ is imported. Units of the code: G = c = 1, time unit 1/H*,
a(t*) = 1, box L = 2 pi.

    python3 f12ref.py make    OUT     mode files and decks (SPQ: paper B's quadratic deck + a massless spectator;
                                      TQ: the double-quadratic turn deck of mf_check, M4), cases.json, check of my
                                      Bunch-Davies inflaton modes against the release's mode file of paper B
    python3 f12ref.py predict OUT     numbers fixed before the runs: spectator power, second-order estimate from the
                                      spectator's energy density, transfer T_RS per shell through the turn (my own
                                      integration in e-folds), delta-N T_RS and f_NL, one-point detectability

Cases
  SPQ  paper B's quadratic case as in Track E's decks (`../../plan/inputs/f9_sr32.athinput`; constants of
       `../../../ladder/scripts/ladder_lib.py` lines 31-35; mode file `../../../ladder/inputs/modes_n64.txt`,
       H*/Mpl = 9.4869151038149e-06 in its header) with a second field chi, V = m^2 phi^2/2 + 0 chi^2/2, chi_b = Pi_chi = 0.
       Mode matrix: u_11 = (Pi_b/H) R of the release's file, u_11' = -(Pi_b eps2/2) R + (Pi_b/H) R' (multi_field.md
       section 4); u_22 my own Bunch-Davies integration of the massless field on the same background; u_12 = u_21 = 0
       exactly (M_12 = V_12 - 8 pi [...] Pi_1 Pi_2 = 0 with Pi_2 = 0).
  TQ   the M4 deck of `../../mf_check/make_cases.py` (double quadratic V = (phi1^2 + 81 phi2^2)/2 in model units, slice
       at N* = 29.5, turn peak 1.45 H about 4.75 e-folds after t*), deck and mode file copied with their provenance.
"""
import json
import math
import os
import shutil
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.abspath(os.path.join(HERE, ".."))
TRK = os.path.abspath(os.path.join(PKG, "..", ".."))
sys.path.insert(0, os.path.join(TRK, "future", "mf_check"))
import mfref as R  # noqa: E402  (also puts plan/mf, noise/ref, ladder/scripts on the path)
import twofield_ref as T  # noqa: E402

# ------------------------------------------------------------------ paper B's quadratic case (ladder_lib.py L31-35)
MASS = 1.82877655899024605e-01
PHI0 = -2.66679478988261254e+00
PI0 = 2.97300406808996935e-02
SEED = 20261115
H_STAR_PLANCK = 9.4869151038149e-06
HS_CODE = H_STAR_PLANCK / math.sqrt(8.0 * math.pi)   # H*/m_Pl: the quantum amplitude scale of the code's G = 1 units
MODES_B = os.path.join(TRK, "ladder", "inputs", "modes_n64.txt")
M4_SRC = os.path.join(TRK, "future", "mf_check", "inputs")


def quad2(m1sq, m2sq):
    M2 = np.diag([m1sq, m2sq])
    return T.Model(lambda p: 0.5 * float(p @ M2 @ p), lambda p: M2 @ p, lambda p: M2.copy(), 2), M2


def history_back(model, p0, pi0, Nmin=-9.0):
    """Background before t* by backward integration in N from (phi*, Pi*) (N relative to N*)."""
    sol = solve_ivp(model.bg_rhs, (0.0, Nmin), np.concatenate([p0, pi0]), method="DOP853", rtol=1e-13, atol=1e-16,
                    dense_output=True)
    return sol


def bd_modes(model, hist, n2list, ratio=1000.0, rtol=1e-11):
    """Bunch-Davies mode matrices (hbar = 1) at t* for each |n|^2, start where k/(aH) = ratio."""
    out = {}
    n = model.n
    for n2 in n2list:
        k = math.sqrt(n2)

        def f(dN):
            y = hist.sol(dN)
            return k / (math.exp(dN) * model.hubble(y[:n], y[n:])) - ratio
        dN0 = brentq(f, -9.0, 0.0)
        st = model.modes(k, hist.sol(dN0), dN0, 0.0, np.array([0.0]), a0=1.0, rtol=rtol)
        out[n2] = (st[-1]["u"], st[-1]["du"])
    return out


def read_release_modes(path):
    rows = np.loadtxt(path, comments="#")
    return {int(r[0]): (complex(r[1], r[2]), complex(r[3], r[4])) for r in rows}


def bgq(M2, phi, pi):
    return R.bg_quantities(M2, np.asarray(phi, float), np.asarray(pi, float))


DECK = """# Track E future/f12 deck {name}: {what}
# Written by tracks/E-stoch-inf/future/f12/scripts/f12ref.py make; mode file {modefile}. Code units: H(t*) = 1, a(t*) = 1,
# G = 1. Option names of core (coord/INTERFACES/multi_field.md section 2); every new key is in the deck (section 2).

<comment>
problem        = {what}

<job>
basename       = mfc
rng_seed       = {seed}

<mesh>
nghost    = 4
nx1       = {N}
x1min     = 0.0
x1max     = 6.283185307179586
ix1_bc    = periodic
ox1_bc    = periodic
nx2       = {N}
x2min     = 0.0
x2max     = 6.283185307179586
ix2_bc    = periodic
ox2_bc    = periodic
nx3       = {N}
x3min     = 0.0
x3max     = 6.283185307179586
ix3_bc    = periodic
ox3_bc    = periodic

<meshblock>
nx1       = {N}
nx2       = {N}
nx3       = {N}

<time>
evolution  = dynamic
integrator = rk4
cfl_number = 0.25
nlim       = -1
tlim       = {tlim:.6f}
ndiag      = 20

<z4c>
lapse_oplog     = 0.0
lapse_harmonic  = 0.0
lapse_advect    = 0.0
shift_Gamma     = 0.0
shift_eta       = 0.0
shift_advect    = 0.0
diss            = 0.0
damp_kappa1     = 0.0
damp_kappa2     = 0.0
excise_chi      = 0.0

<scalar_field>
couple           = true
potential        = quadratic
mass             = {m1:.17e}
diss             = 0.0
hist_dcycle      = 4
con_dcycle       = 4
dump_dt          = {dump_dt}
dump_vars        = {dump_vars}
noise            = mukhanov_sasaki
noise_nmax2      = {nmax2}
noise_sharpness  = 5.0
noise_sigma      = 1.0
noise_level      = 0
noise_projector  = stencil
noise_kick_pi    = true
noise_kick_k     = true
noise_kick_a     = true
noise_pi_sign    = 1.0
noise_mode_file  = {modepath}
noise_mode_scale = 1.0
{fieldlines}
<problem>
pgen_name      = scalar_field
id             = stochastic
phi0           = {phi1:.17e}
pi0            = {pi1:.17e}
slice_window   = true
slice_k2       = stencil
slice_delta_pi = corrected
{problines}"""

LEAN2 = "phi Pi chi K alpha phi2 Pi2 gxx gxy gxz gyy gyz gzz noise0 noise1 noise2 H"
LEAN1 = "phi Pi chi K alpha gxx gxy gxz gyy gyz gzz noise0 H"


def write_deck(path, **kw):
    with open(path, "w") as fp:
        fp.write(DECK.format(**kw))


# ------------------------------------------------------------------ make
def cmd_make(out):
    os.makedirs(out, exist_ok=True)
    res = {}
    # SPQ: background, my Bunch-Davies matrices, the release's inflaton modes
    model, M2 = quad2(MASS ** 2, 0.0)
    p0, pi0 = np.array([PHI0, 0.0]), np.array([PI0, 0.0])
    assert abs(model.hubble(p0, pi0) - 1.0) < 1e-9, model.hubble(p0, pi0)
    hist = history_back(model, p0, pi0)
    rel = read_release_modes(MODES_B)
    shells = sorted(rel)
    mine = bd_modes(model, hist, shells)
    b = bgq(M2, p0, pi0)
    H, e2 = b["H"], b["e2"]
    f = pi0[0] / H
    cmp_rows = []
    modes = {}
    for q in shells:
        Rq, dRq = rel[q]
        u11 = f * Rq
        du11 = -(pi0[0] * e2 / 2.0) * Rq + f * dRq
        u, du = mine[q]
        my11, mydu11 = u[0, 0] * HS_CODE, du[0, 0] * HS_CODE
        # a global phase per shell is a convention (the origin of conformal time in exp(-i k tau)): compare the
        # phase-invariant parts |u|, |du| and du/u as well as the raw complex numbers
        cmp_rows.append(dict(n2=q, rel_u11=abs(my11 / u11 - 1), rel_du11=abs(mydu11 / du11 - 1),
                             rel_mod_u11=abs(abs(my11) / abs(u11) - 1), rel_mod_du11=abs(abs(mydu11) / abs(du11) - 1),
                             rel_ratio=abs((mydu11 / my11) / (du11 / u11) - 1),
                             phase=float(np.angle(my11 / u11)), offdiag=float(np.max(np.abs([u[0, 1], u[1, 0]])))))
        U = np.zeros((2, 2), complex); D = np.zeros((2, 2), complex)
        U[0, 0], D[0, 0] = u11, du11
        U[1, 1], D[1, 1] = u[1, 1] * HS_CODE, du[1, 1] * HS_CODE
        modes[q] = (U, D)
    res["SPQ_check_u11"] = dict(max_rel_u11=max(r["rel_u11"] for r in cmp_rows), max_rel_du11=max(r["rel_du11"] for r in cmp_rows),
                                max_rel_mod_u11=max(r["rel_mod_u11"] for r in cmp_rows),
                                max_rel_mod_du11=max(r["rel_mod_du11"] for r in cmp_rows),
                                max_rel_du_over_u=max(r["rel_ratio"] for r in cmp_rows),
                                max_offdiag_hbar1=max(r["offdiag"] for r in cmp_rows), rows=cmp_rows, HS_CODE=HS_CODE,
                                eps1=b["e1"], eps2=e2, H=H)
    ck = res["SPQ_check_u11"]
    print("SPQ: my BD inflaton modes vs the release's file: max |u/u_rel - 1| = %.2e, |du/du_rel - 1| = %.2e; phase-invariant:"
          " | |u|/|u_rel| - 1 | = %.2e, | |du|/|du_rel| - 1 | = %.2e, |(du/u)/(du/u)_rel - 1| = %.2e"
          % (ck["max_rel_u11"], ck["max_rel_du11"], ck["max_rel_mod_u11"], ck["max_rel_mod_du11"], ck["max_rel_du_over_u"]), flush=True)
    mf = os.path.join(out, "SPQ_modes.txt")
    R.write_mode_file(mf, modes, ["case SPQ: paper B quadratic (m = %.17e, phi* = %.17e, Pi* = %.17e) + massless spectator" % (MASS, PHI0, PI0),
                                  "u_11 = (Pi/H) R of ladder/inputs/modes_n64.txt (release format converted, multi_field.md s.4);"
                                  " u_22: f12ref.py Bunch-Davies at k = 1000 aH, times H*/m_Pl = %.12e" % HS_CODE])
    # decks: two fields at 32 and 64 cells (same mode set nmax2 = 64), and the single-field twin (the paper-B deck)
    tlim = 5.5
    common = dict(seed=SEED, tlim=tlim, m1=MASS, dump_dt=0.25, nmax2=64, phi1=PHI0, pi1=PI0)
    for N in (32, 64):
        for s2, tag in ((1.0, "p"), (-1.0, "m"), (0.0, "z"), (2.0, "p2")):
            fl = "\n".join(["nfields          = 2", "potential_2      = quadratic", "mass_2           = 0.0",
                            "noise_mode_scale_1 = 1.0", f"noise_mode_scale_2 = {s2:.1f}"]) + "\n"
            pl = "phi0_2         = 0.0\npi0_2          = 0.0\n"
            write_deck(os.path.join(out, f"SPQ{N}{tag}.athinput"), name=f"SPQ{N}{tag}", N=N,
                       what=f"paper B quadratic inflaton with a massless spectator, spectator mode scale {s2:+.0f}",
                       modefile="SPQ_modes.txt", modepath=os.path.join(PKG, "inputs", "SPQ_modes.txt"),
                       dump_vars=LEAN2, fieldlines=fl, problines=pl, **common)
    write_deck(os.path.join(out, "SF32.athinput"), name="SF32", N=32,
               what="paper B quadratic inflaton alone (single-field twin of SPQ32z: nfields absent)",
               modefile="modes_n64.txt", modepath=MODES_B, dump_vars=LEAN1, fieldlines="", problines="", **common)
    # TQ: the M4 deck of mf_check with the lean dump and the per-alpha scales in the deck
    shutil.copy(os.path.join(M4_SRC, "M4_modes.txt"), os.path.join(out, "TQ_modes.txt"))
    with open(os.path.join(M4_SRC, "cases.json")) as fp:
        m4 = json.load(fp)["M4"]
    for N in (32,):
        for s, tag in ((1.0, "p"), (-1.0, "m")):
            fl = "\n".join(["nfields          = 2", "potential_2      = quadratic",
                            f"mass_2           = {math.sqrt(m4['M2_code'][1][1]):.17e}",
                            f"noise_mode_scale_1 = {s:.1f}", f"noise_mode_scale_2 = {s:.1f}"]) + "\n"
            pl = f"phi0_2         = {m4['phi'][1]:.17e}\npi0_2          = {m4['pi'][1]:.17e}\n"
            write_deck(os.path.join(out, f"TQ{N}{tag}.athinput"), name=f"TQ{N}{tag}", N=N,
                       what=f"double quadratic m2 = 9 m1, turn 2-4 e-folds after the last crossing (mf_check M4), both mode scales {s:+.0f}",
                       modefile="TQ_modes.txt (copy of mf_check/inputs/M4_modes.txt)", modepath=os.path.join(PKG, "inputs", "TQ_modes.txt"),
                       seed=m4["seed"], tlim=m4["tlim"], m1=math.sqrt(m4["M2_code"][0][0]), dump_dt=0.5, nmax2=m4["nmax2"],
                       dump_vars=LEAN2, fieldlines=fl, phi1=m4["phi"][0], pi1=m4["pi"][0], problines=pl)
    cases = {
        "SPQ": dict(M2_code=M2.tolist(), phi=p0.tolist(), pi=pi0.tolist(), eps1=b["e1"], turn=0.0, tlim=tlim, nmax2=64,
                    Hs=HS_CODE, seed=SEED, shells=len(shells)),
        "TQ": dict(M2_code=m4["M2_code"], phi=m4["phi"], pi=m4["pi"], eps1=m4["eps1"], turn=m4["turn"], tlim=m4["tlim"],
                   nmax2=m4["nmax2"], Hs=m4["Hs"], seed=m4["seed"], shells=m4["shells"], Hm=m4["Hm"]),
    }
    with open(os.path.join(out, "cases.json"), "w") as fp:
        json.dump(cases, fp, indent=1)
    with open(os.path.join(out, "make_check.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    # figure: my inflaton modes against the release's
    sys.path.insert(0, HERE)
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    cols = fs.series_colors(3)
    fig, ax = plt.subplots(1, 1, figsize=(4.6, 3.3))
    x = np.sqrt([r["n2"] for r in cmp_rows])
    ax.semilogy(x, [max(r["rel_u11"], 1e-17) for r in cmp_rows], "o", color=cols[0], ms=3, label=r"$|u_{11}/u_{11}^{\rm rel}-1|$ (raw: phase convention)")
    ax.semilogy(x, [max(r["rel_mod_u11"], 1e-17) for r in cmp_rows], "s", color=cols[1], ms=3, mfc="none", label=r"$||u_{11}|/|u_{11}^{\rm rel}|-1|$")
    ax.semilogy(x, [max(r["rel_mod_du11"], 1e-17) for r in cmp_rows], "^", color=cols[2], ms=3, mfc="none", label=r"$||\dot u_{11}|/|\dot u_{11}^{\rm rel}|-1|$")
    ax.semilogy(x, [max(r["rel_ratio"], 1e-17) for r in cmp_rows], "x", color="k", ms=3, label=r"$|(\dot u/u)/(\dot u/u)^{\rm rel}-1|$")
    ax.set_xlabel("$|n|$"); ax.set_ylabel("relative difference at $t_*$")
    ax.set_title("SPQ: my Bunch-Davies inflaton modes vs the release's file", fontsize=8)
    ax.legend(fontsize=7, frameon=False)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_make_u11"))


# ------------------------------------------------------------------ own integration in e-folds (independent of mfref.evolve_after)
def evolve_N(M2, phi0, pi0, modes, N_out, rtol=1e-11):
    """Background and every shell's mode matrix from t* (N = 0) in N = ln a with DOP853; returns {N: (phi, pi, H,
    {n2: (u, du)})}, du = du/dt (cosmic time)."""
    M2 = np.array(M2, float)
    mod = T.Model(lambda p: 0.5 * float(p @ M2 @ p), lambda p: M2 @ p, lambda p: M2.copy(), M2.shape[0])
    n = mod.n
    shells = sorted(modes)
    S = len(shells)
    k2 = np.array(shells, float)
    U0 = np.array([modes[s][0] for s in shells]); D0 = np.array([modes[s][1] for s in shells])
    nn = S * n * n
    y0 = np.concatenate([phi0, pi0, U0.real.ravel(), U0.imag.ravel(), D0.real.ravel(), D0.imag.ravel()])

    def rhs(N, y):
        p, pi = y[:n], y[n:2 * n]
        H = mod.hubble(p, pi)
        M = mod.mass_matrix(p, pi)
        o = 2 * n
        ur = y[o:o + nn].reshape(S, n, n); ui = y[o + nn:o + 2 * nn].reshape(S, n, n)
        vr = y[o + 2 * nn:o + 3 * nn].reshape(S, n, n); vi = y[o + 3 * nn:o + 4 * nn].reshape(S, n, n)
        ka = (k2 * math.exp(-2 * N))[:, None, None]
        dvr = -3 * H * vr - ka * ur - np.einsum("ij,sjk->sik", M, ur)
        dvi = -3 * H * vi - ka * ui - np.einsum("ij,sjk->sik", M, ui)
        return np.concatenate([pi / H, (-3 * H * pi - mod.dV(p)) / H, (vr / H).ravel(), (vi / H).ravel(),
                               (dvr / H).ravel(), (dvi / H).ravel()])
    N_out = np.atleast_1d(np.array(N_out, float))
    sol = solve_ivp(rhs, (0.0, float(N_out.max())), y0, method="DOP853", rtol=rtol, atol=1e-40, t_eval=N_out)
    res = {}
    for j, N in enumerate(sol.t):
        y = sol.y[:, j]
        o = 2 * n
        Uu = (y[o:o + nn] + 1j * y[o + nn:o + 2 * nn]).reshape(S, n, n)
        Dd = (y[o + 2 * nn:o + 3 * nn] + 1j * y[o + 3 * nn:o + 4 * nn]).reshape(S, n, n)
        p, pi = y[:n].copy(), y[n:2 * n].copy()
        res[float(N)] = (p, pi, mod.hubble(p, pi), {s: (Uu[i], Dd[i]) for i, s in enumerate(shells)})
    return res, mod


def RS_of(u, p, pi, H):
    """Curvature and entropy amplitudes per quantum mode: R^a = H sum_I Pi_I u_I^a / P2, S^a = (Pi_1 u_2^a - Pi_2 u_1^a)/|Pi|."""
    P2 = float(pi @ pi)
    Rv = H * (pi @ u) / P2
    Sv = (pi[0] * u[1] - pi[1] * u[0]) / math.sqrt(P2)
    return Rv, Sv


def transfer(R1, S1, R2):
    """Solve R2^a = T_RR R1^a + T_RS S1^a (a = 1, 2): complex T_RR, T_RS (exact for a 2 x 2 system)."""
    A = np.array([[R1[0], S1[0]], [R1[1], S1[1]]])
    return np.linalg.solve(A, np.array([R2[0], R2[1]]))


# ------------------------------------------------------------------ separate universe (delta N) for the turn
def deltaN_derivs(model, X1, H_end, h=None):
    """N(X) from X = (phi_1, phi_2, Pi_1, Pi_2) at t1 to the surface H = H_end (uniform density); first and second
    derivatives by central differences (the full background equations, no slow roll)."""
    n = model.n

    def Nof(X):
        def ev(N, y):
            return model.hubble(y[:n], y[n:]) - H_end
        ev.terminal = True; ev.direction = -1
        s = solve_ivp(model.bg_rhs, (0.0, 60.0), X, method="DOP853", rtol=1e-13, atol=1e-16, events=ev)
        return float(s.t_events[0][0])
    X1 = np.asarray(X1, float)
    d = len(X1)
    if h is None:
        h = np.array([2e-4 * max(abs(X1[i]), 0.05) for i in range(d)])
    N0 = Nof(X1)
    g = np.zeros(d); Hs = np.zeros((d, d))
    for i in range(d):
        e = np.zeros(d); e[i] = h[i]
        Np, Nm = Nof(X1 + e), Nof(X1 - e)
        g[i] = (Np - Nm) / (2 * h[i])
        Hs[i, i] = (Np - 2 * N0 + Nm) / h[i] ** 2
    for i in range(d):
        for j in range(i + 1, d):
            ei = np.zeros(d); ei[i] = h[i]
            ej = np.zeros(d); ej[j] = h[j]
            v = (Nof(X1 + ei + ej) - Nof(X1 + ei - ej) - Nof(X1 - ei + ej) + Nof(X1 - ei - ej)) / (4 * h[i] * h[j])
            Hs[i, j] = Hs[j, i] = v
    return N0, g, Hs


def cmd_predict(out):
    sys.path.insert(0, HERE)
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    inp = os.path.join(PKG, "inputs")
    with open(os.path.join(inp, "cases.json")) as fp:
        cases = json.load(fp)
    res = {}
    # ---------------- (1) spectator: expected power, box variances, second-order estimate from the energy density
    c = cases["SPQ"]
    M2 = np.array(c["M2_code"])
    modes = R.read_mode_file(os.path.join(inp, "SPQ_modes.txt"), 2)
    nlist = R.hemisphere(c["nmax2"])
    n2 = (nlist * nlist).sum(1)
    k = np.sqrt(n2.astype(float))
    Ns = np.linspace(0.0, 5.4, 109)
    ev, mod = evolve_N(M2, np.array(c["phi"]), np.array(c["pi"]), modes, Ns)
    rows = []
    for N in sorted(ev):
        p, pi, H, U = ev[N]
        b = bgq(M2, p, pi)
        W, Wd, _ = R.window(k, H, math.exp(N), b["e1"], b["e2"])
        u22 = np.array([U[int(q)][0][1, 1] for q in n2]); du22 = np.array([U[int(q)][1][1, 1] for q in n2])
        u11 = np.array([U[int(q)][0][0, 0] for q in n2]); du11 = np.array([U[int(q)][1][0, 0] for q in n2])
        a = math.exp(N)
        # ensemble box averages of the coarse-grained spectator (hemisphere vectors, field = L^-1.5 sum 2 Re[...])
        w = 2.0 / R.L ** 3
        var_chi = float(np.sum(w * W ** 2 * np.abs(u22) ** 2))
        var_pichi = float(np.sum(w * np.abs(Wd * u22 + W * du22) ** 2))
        var_grad = float(np.sum(w * W ** 2 * (k / a) ** 2 * np.abs(u22) ** 2))
        rho_b = 3 * H ** 2 / (8 * math.pi)
        Rv = H * u11 / pi[0]
        var_R = float(np.sum(w * W ** 2 * np.abs(Rv) ** 2))
        rows.append(dict(N=N, H=H, var_chi=var_chi, var_pichi=var_pichi, var_grad=var_grad, rho_b=rho_b, var_R=var_R,
                         eps1=b["e1"], pi1=float(pi[0])))
    # second-order estimate (slow-roll separate universe, uniform-phi slicing): zeta_2 = int dN delta rho_chi / rho_b.
    # For a Gaussian field the rms of the fluctuation of X^2 is sqrt(2) <X^2>; upper bound on the rms (coherent in time).
    for r in rows:
        r["rho_kin"] = 0.5 * r["var_pichi"]; r["rho_grad"] = 0.5 * r["var_grad"]
    Narr = np.array([r["N"] for r in rows])
    e1 = np.array([math.sqrt(2) * (r["rho_kin"] + r["rho_grad"]) / r["rho_b"] for r in rows])
    e2 = np.array([math.sqrt(2) * r["rho_kin"] / r["rho_b"] for r in rows])
    zeta2_E1 = float(np.trapz(e1, Narr)); zeta2_E2 = float(np.trapz(e2, Narr))
    sigR = math.sqrt(rows[-1]["var_R"])
    res["SPQ"] = dict(rows=rows, zeta2_rms_bound_E1=zeta2_E1, zeta2_rms_bound_E2=zeta2_E2, sigma_R_end=sigR,
                      ratio_E1=zeta2_E1 / sigR, ratio_E2=zeta2_E2 / sigR,
                      sigma_chi_end=math.sqrt(rows[-1]["var_chi"]))
    # expected spectator shell power at the end against (H_k/2 pi)^2 (crossing H by interpolation)
    pend, piend, Hend, Uend = ev[sorted(ev)[-1]]
    Hk = []
    for q in sorted(modes):
        kq = math.sqrt(q)
        aH = np.array([math.exp(N) * ev[N][2] for N in sorted(ev)])
        Nk = float(np.interp(math.log(kq), np.log(aH), np.array(sorted(ev))))
        Hc = float(np.interp(Nk, np.array(sorted(ev)), np.array([ev[N][2] for N in sorted(ev)])))
        # field = L^-3/2 sum u a e^{ikx}: <field^2> = sum |u|^2/L^3 -> int dln k k^3 |u|^2/(2 pi^2), so P(k) = k^3 |u|^2/(2 pi^2)
        P = kq ** 3 / (2 * math.pi ** 2) * abs(Uend[q][0][1, 1]) ** 2
        Hk.append(dict(n2=q, Nk=Nk, ratio=P / (HS_CODE * Hc / (2 * math.pi)) ** 2 - 1))
    res["SPQ"]["spectator_power_over_Hk2"] = Hk
    print("SPQ: sigma_R(end) = %.3e, sigma_chi(end) = %.3e, zeta_2 bound E1 = %.3e (%.2e of sigma_R), E2 = %.3e (%.2e)"
          % (sigR, res["SPQ"]["sigma_chi_end"], zeta2_E1, zeta2_E1 / sigR, zeta2_E2, zeta2_E2 / sigR), flush=True)
    print("SPQ: spectator P/(H_k/2pi)^2 - 1 at the end:", ["%d:%.4f" % (h["n2"], h["ratio"]) for h in Hk[:6]], flush=True)
    # ---------------- (2) the turn: transfer per shell (own integration in e-folds) and delta N
    c = cases["TQ"]
    M2 = np.array(c["M2_code"])
    modes = R.read_mode_file(os.path.join(inp, "TQ_modes.txt"), 2)
    Ns = np.linspace(0.0, 7.5, 301)
    ev, mod = evolve_N(M2, np.array(c["phi"]), np.array(c["pi"]), modes, Ns)
    NN = np.array(sorted(ev))
    turn = np.array([R.turn_rate(mod, ev[N][0], ev[N][1]) for N in NN])
    N1 = 2.75                          # after the last crossing (|n|^2 = 36 crosses at N = ln 6 = 1.79), before the turn
    N2 = float(NN[-1])
    j1 = int(np.argmin(np.abs(NN - N1)))
    p1, pi1, H1, U1 = ev[NN[j1]]
    p2, pi2, H2, U2 = ev[N2]
    trow = []
    for q in sorted(modes):
        R1, S1 = RS_of(U1[q][0], p1, pi1, H1)
        R2, _ = RS_of(U2[q][0], p2, pi2, H2)
        Trr, Trs = transfer(R1, S1, R2)
        PR1 = float(np.sum(np.abs(R1) ** 2)); PS1 = float(np.sum(np.abs(S1) ** 2)); PR2 = float(np.sum(np.abs(R2) ** 2))
        trow.append(dict(n2=q, T_RR=[Trr.real, Trr.imag], T_RS=[Trs.real, Trs.imag], growth=PR2 / PR1, PS1_over_PR1=PS1 / PR1,
                         frac_entropy=abs(Trs) ** 2 * PS1 / PR2))
    # delta N from N1 to the uniform-density surface H = H(N2) (full equations), and to the end of inflation (eps = 1)
    X1 = np.concatenate([p1, pi1])
    _, gN, HN = deltaN_derivs(mod, X1, H2)
    P2 = float(pi1 @ pi1)
    epar = pi1 / math.sqrt(P2); eperp = np.array([-pi1[1], pi1[0]]) / math.sqrt(P2)
    # R1 = H sum Pi Q / P2 = (H/|Pi|) dsigma along e_par; S1 = e_perp . Q; with dPi slaved (attractor) the phi part
    # gives T_RR ~ (gN_phi . e_par) |Pi|/H, T_RS ~ gN_phi . e_perp (the Pi derivatives are added through the modes)
    # sign: N counts the e-folds still to come, so zeta = delta N = -R in the convention R = H sum Pi Q / P2
    dn = dict(N_to_surface=float(_), grad=gN.tolist(), hess=HN.tolist(),
              T_RS_phi_only=float(-(gN[:2] @ eperp)), T_RR_phi_only=float(-(gN[:2] @ epar) * math.sqrt(P2) / H1))
    # full delta N with the momentum perturbations of the modes (flat gauge: dPi_I = Q_I' - Pi_I A, A = 4 pi sum Pi_J Q_J / H)
    for row in trow:
        q = row["n2"]
        u, du = U1[q]
        A = 4 * math.pi * (pi1 @ u) / H1
        dPi = du - np.outer(pi1, A)
        X = np.vstack([u, dPi])                 # (4, alpha)
        R2dn = -(gN @ X)                        # R = -zeta = -delta N per quantum mode
        R1v, S1v = RS_of(u, p1, pi1, H1)
        Tdn = transfer(R1v, S1v, R2dn)
        row["T_RR_dN"] = [Tdn[0].real, Tdn[0].imag]; row["T_RS_dN"] = [Tdn[1].real, Tdn[1].imag]
    # slow-roll analytic, end of inflation: N = 2 pi sum phi^2 (G = 1) => R_end = -4 pi phi . dphi, (6/5) f_NL = 1/(2 N_*)
    Nsr = 2 * math.pi * float(p1 @ p1)
    dn["T_RS_slowroll_end"] = float(-4 * math.pi * (p1 @ eperp))
    dn["T_RR_slowroll_end"] = float(-4 * math.pi * (p1 @ epar) * math.sqrt(P2) / H1)
    dn["N_slowroll_to_end"] = Nsr
    dn["fNL_slowroll_end"] = 5.0 / (12.0 * Nsr)
    # f_NL of the surface H = H(N2): (6/5) f = N_ab N_a N_b / (N_c N_c)^2 restricted to the field directions (attractor)
    g2 = gN[:2]; h2 = HN[:2, :2]
    dn["fNL_fields_at_N2"] = float((5.0 / 6.0) * (g2 @ h2 @ g2) / (g2 @ g2) ** 2)
    # one-point estimate for the box at N2 with the lattice modes: <R^3> = 3 N_ab (N C)_a (N C)_b, C from the modes
    nlist = R.hemisphere(c["nmax2"]); n2l = (nlist * nlist).sum(1); kk = np.sqrt(n2l.astype(float))
    b1 = bgq(M2, p1, pi1)
    W1, _, _ = R.window(kk, H1, math.exp(NN[j1]), b1["e1"], b1["e2"])
    C = np.zeros((4, 4))
    for m in range(len(n2l)):
        u, du = U1[int(n2l[m])]
        A = 4 * math.pi * (pi1 @ u) / H1
        X = np.vstack([u, du - np.outer(pi1, A)]) * W1[m]
        C += (2.0 / R.L ** 3) * (X @ X.conj().T).real
    NC = gN @ C
    var = float(gN @ C @ gN)
    m3 = float(3 * NC @ HN @ NC)
    S3 = m3 / var ** 2
    dn["box_sigma_R"] = math.sqrt(var); dn["box_S3"] = S3; dn["box_fNL_1pt"] = (5.0 / 18.0) * S3
    dn["box_skewness_m3_over_sigma3"] = m3 / var ** 1.5
    # sampling scatter of the one-point skewness of a Gaussian field with these lattice modes (Monte Carlo, 32^3)
    rng = np.random.default_rng(20261202)
    zeta_a = np.zeros((len(n2l), 2), complex)          # zeta per mode and quantum mode (linear, delta N sign)
    for m in range(len(n2l)):
        u, du = U1[int(n2l[m])]
        A = 4 * math.pi * (pi1 @ u) / H1
        zeta_a[m] = gN @ (np.vstack([u, du - np.outer(pi1, A)]) * W1[m])
    sk = []
    for _i in range(200):
        z = (rng.standard_normal((len(n2l), 2)) + 1j * rng.standard_normal((len(n2l), 2))) / math.sqrt(2)
        fld = R.place(32, nlist, np.sum(zeta_a * z, axis=1))
        x = fld - fld.mean()
        sk.append(float(np.mean(x ** 3) / np.mean(x ** 2) ** 1.5))
    dn["box_skewness_sampling_sd"] = float(np.std(sk))
    res["TQ"] = dict(N1=float(NN[j1]), N2=N2, turn_max=float(turn.max()), N_turn_max=float(NN[int(np.argmax(turn))]),
                     transfer=trow, deltaN=dn)
    print("TQ: N1 = %.3f N2 = %.3f, turn max %.3f H at N = %.2f" % (NN[j1], N2, turn.max(), NN[int(np.argmax(turn))]), flush=True)
    print("TQ: T_RS (modes, |n|^2 = 1, 36):", trow[0]["T_RS"], trow[-1]["T_RS"], " delta N phi-only:", dn["T_RS_phi_only"],
          " delta N with dPi:", trow[0]["T_RS_dN"], " slow-roll end:", dn["T_RS_slowroll_end"], flush=True)
    print("TQ: f_NL slow-roll end %.4f, fields at N2 %.4f, box one-point f %.4f, skewness %.2e vs sampling sd %.3f"
          % (dn["fNL_slowroll_end"], dn["fNL_fields_at_N2"], dn["box_fNL_1pt"], dn["box_skewness_m3_over_sigma3"], dn["box_skewness_sampling_sd"]), flush=True)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "predict.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    # figures
    fs.use_style()
    cols = fs.series_colors(6)
    fig, axs = plt.subplots(1, 3, figsize=(12.0, 3.4))
    ax = axs[0]
    rr = res["SPQ"]["rows"]
    ax.semilogy([r["N"] for r in rr], [r["rho_kin"] / r["rho_b"] for r in rr], color=cols[0], label=r"$\langle\Pi_\chi^2\rangle/2\bar\rho$")
    ax.semilogy([r["N"] for r in rr], [r["rho_grad"] / r["rho_b"] for r in rr], color=cols[1], label=r"$\langle(\partial\chi)^2\rangle/2a^2\bar\rho$")
    ax.semilogy([r["N"] for r in rr], [math.sqrt(r["var_R"]) for r in rr], color=cols[3], ls="--", label=r"$\sigma_\mathcal{R}$ (lattice sum)")
    ax.set_xlabel(r"$N-N_*$"); ax.set_title("(a) SPQ: spectator energy vs curvature", fontsize=8)
    ax.legend(fontsize=6, frameon=False)
    ax = axs[1]
    x = np.sqrt([t["n2"] for t in trow])
    ax.plot(x, [t["T_RS"][0] for t in trow], "o", color=cols[0], ms=3, label=r"$T_{\mathcal{RS}}$ modes (own, $N$)")
    ax.plot(x, [t["T_RS_dN"][0] for t in trow], "x", color=cols[1], ms=4, label=r"$T_{\mathcal{RS}}$ $\delta N$ (full eqs.)")
    ax.axhline(dn["T_RS_phi_only"], color=cols[2], lw=0.8, ls="--", label=r"$\delta N$, $\phi$ derivatives only")
    ax.axhline(dn["T_RS_slowroll_end"], color=cols[4], lw=0.8, ls=":", label=r"slow-roll $4\pi\phi\cdot e_\perp$ (end)")
    ax.set_xlabel("$|n|$"); ax.set_ylabel(r"Re $T_{\mathcal{RS}}$")
    ax.set_title(f"(b) TQ: transfer $N_1={NN[j1]:.2f}\\to N_2={N2:.2f}$", fontsize=8)
    ax.legend(fontsize=5.5, frameon=False)
    ax = axs[2]
    ax.plot(NN, turn, color=cols[0])
    ax.axvline(NN[j1], color="0.5", ls=":", lw=0.7)
    ax.set_xlabel(r"$N-N_*$"); ax.set_ylabel("turn rate / H")
    ax.set_title("(c) TQ: turn rate of the background", fontsize=8)
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_predict"))


if __name__ == "__main__":
    cmd = sys.argv[1]
    {"make": cmd_make, "predict": cmd_predict}[cmd](sys.argv[2])
