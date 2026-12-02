"""Cases of the multi-field tests (tracks/core/JOURNAL-multi-field.md): mode files and
decks under problems/scalar/, and cases.json with the numbers the test drivers use.

  python3 make_cases.py <outdir> [--write-problems]

Without --write-problems everything goes to <outdir>; with it the mode files and the two
generated decks are also written into problems/scalar/ (the committed examples).

ds    two free fields in de Sitter space (H = 1), masses 0 and 0.5, exact mode functions
dsm   the same with masses 0.3, 0.6 and the bilinear coupling g12 = 0.15: mode matrix
      U = O V O^T, V the exact functions of the two mass eigenvalues
spec  the slow-roll inflaton of problems/scalar/sr_stochastic.athinput with a massless
      spectator of zero background: u_1^1 = (Pi_b/H) R of the release's mode file,
      u_2^2 from a Bunch-Davies start with the amplitude of the release's file
dq    two quadratic fields, m2 = 5 m1, both rolling, the trajectory turning: background
      from an early slow-roll start, t = 0 twelve e-folds later, H(0) = 1
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "python"))
PROB = os.path.join(REPO, "problems", "scalar")

from nrpic import sf_inflation as inf     # noqa: E402
from nrpic import sf_multi as sm          # noqa: E402

AMP = 9.4869151038e-06/np.sqrt(8.0*np.pi)   # H*/Mpl of the slow-roll deck in G = 1
V0 = 3.0/(8.0*np.pi)
LENGTH = 2.0*np.pi


def f17(x):
    return f"{x:.17e}"


def case_ds(n2):
    k = np.sqrt(n2.astype(float))
    u = np.zeros((len(k), 2, 2), complex)
    du = np.zeros_like(u)
    for f, m in enumerate((0.0, 0.5)):
        u[:, f, f], du[:, f, f] = sm.desitter_mode(k, 1.0, 1.0, m*m)
    return AMP*u, AMP*du


def mix_matrix():
    mm = np.array([[0.3**2, 0.15], [0.15, 0.6**2]])
    w, o = np.linalg.eigh(mm)
    return mm, w, o


def case_dsm(n2):
    k = np.sqrt(n2.astype(float))
    _, w, o = mix_matrix()
    u = np.zeros((len(k), 2, 2), complex)
    du = np.zeros_like(u)
    for e in range(2):
        v, dv = sm.desitter_mode(k, 1.0, 1.0, w[e])
        u += v[:, None, None]*np.outer(o[:, e], o[:, e])[None]
        du += dv[:, None, None]*np.outer(o[:, e], o[:, e])[None]
    return AMP*u, AMP*du


# three fields with bilinear couplings between all pairs, and four free fields
M3 = (0.3, 0.6, 0.9)
G3 = {(1, 2): 0.15, (1, 3): 0.10, (2, 3): -0.20}
M4 = (0.0, 0.5, 0.8, 1.1)


def mass_matrix3():
    mm = np.diag(np.array(M3)**2)
    for (i, j), g in G3.items():
        mm[i-1, j-1] = mm[j-1, i-1] = g
    return mm


def case_ds3(n2):
    k = np.sqrt(n2.astype(float))
    w, o = np.linalg.eigh(mass_matrix3())
    u = np.zeros((len(k), 3, 3), complex)
    du = np.zeros_like(u)
    for e in range(3):
        v, dv = sm.desitter_mode(k, 1.0, 1.0, w[e])
        u += v[:, None, None]*np.outer(o[:, e], o[:, e])[None]
        du += dv[:, None, None]*np.outer(o[:, e], o[:, e])[None]
    return AMP*u, AMP*du, w


def case_ds4(n2):
    k = np.sqrt(n2.astype(float))
    u = np.zeros((len(k), 4, 4), complex)
    du = np.zeros_like(u)
    for f, m in enumerate(M4):
        u[:, f, f], du[:, f, f] = sm.desitter_mode(k, 1.0, 1.0, m*m)
    return AMP*u, AMP*du


def deck_ds(nf):
    """mf_desitter.athinput with nf = 3 (mixed) or 4 (free) fields"""
    out = []
    masses = M3 if nf == 3 else M4
    for line in open(os.path.join(PROB, "mf_desitter.athinput")):
        s = line.rstrip("\n")
        key = s.split("=")[0].strip() if "=" in s and not s.startswith("#") else None
        if s.startswith("#"):
            continue
        if key == "problem":
            s = f"problem   = {nf} spectator fields in de Sitter space with their stochastic sources"
        elif key == "basename":
            s = f"basename  = mfds{nf}"
        elif key == "nfields":
            s = f"nfields          = {nf}"
        elif key == "mass":
            s = f"mass             = {masses[0]}"
        elif key == "mass_2":
            s = f"mass_2           = {masses[1]}"
            for f in range(3, nf + 1):
                s += f"\npotential_{f}      = quadratic\nmass_{f}           = {masses[f-1]}"
        elif key == "v_int" and nf == 3:
            s = "v_int            = bilinear   # sum g_IJ phi_I phi_J"
        elif key == "v_int_g12" and nf == 3:
            s = (f"v_int_g12        = {G3[(1, 2)]}\nv_int_g13        = {G3[(1, 3)]}\n"
                 f"v_int_g23        = {G3[(2, 3)]}")
        elif key == "noise_mode_file":
            s = f"noise_mode_file  = mf_desitter{nf}_modes.txt"
        elif key == "noise_mode_scale_2":
            for f in range(3, nf + 1):
                s += f"\nnoise_mode_scale_{f} = 1.0      # quantum mode {f} (degree of freedom {f+1})"
        elif key == "pi0_2":
            for f in range(3, nf + 1):
                s += f"\nphi0_{f}         = 0.0          # field {f}\npi0_{f}          = 0.0"
        out.append(s)
    head = [f"# {nf} scalar fields with their stochastic sources in de Sitter space (H = 1, zero",
            "# backgrounds): the deck of mf_desitter.athinput with " +
            ("three fields of masses 0.3, 0.6, 0.9" if nf == 3 else
             "four free fields of masses 0, 0.5, 0.8, 1.1"),
            ("# and bilinear couplings g12 = 0.15, g13 = 0.10, g23 = -0.20: mode matrix U = O V O^T"
             if nf == 3 else "# (diagonal mode matrix)") +
            " with exact",
            "# functions (tracks/core/analysis/multi_field/make_cases.py). Test T15 of",
            "# tracks/core/JOURNAL-multi-field.md.", ""]
    return "\n".join(head + out).rstrip("\n") + "\n"


SR = dict(mass=1.82877655899024605e-01, phi0=-2.66679478988261254e+00,
          pi0=2.97300406808996935e-02)


def case_spec(n2):
    n2f, r, dr = inf.read_mode_file(os.path.join(PROB, "sr_stochastic_modes.txt"))
    sel = np.array([int(np.where(n2f == q)[0][0]) for q in n2])
    r, dr = r[sel], dr[sel]
    pot = sm.Potential([("quadratic", dict(mass=SR["mass"])), ("quadratic", dict(mass=0.0))])
    phi0 = np.array([SR["phi0"], 0.0])
    pi0 = np.array([SR["pi0"], 0.0])
    h, e1, e2 = sm.slow_roll(pot, phi0, pi0)
    f = pi0[0]/h
    df = -0.5*pi0[0]*e2
    u = np.zeros((len(n2), 2, 2), complex)
    du = np.zeros_like(u)
    u[:, 0, 0] = f*r
    du[:, 0, 0] = df*r + f*dr
    # Bunch-Davies integration of both fields on the attractor reached from an early
    # slow-roll start (forwards; t = 0 where phi_1 passes the deck's phi0); its inflaton
    # column calibrates the amplitude and checks the release's file against this module
    npre = 12.0
    phi_i = np.array([-np.sqrt(phi0[0]**2 + npre/(2.0*np.pi)), 0.0])
    pi_i = -pot.dv(phi_i)/(3.0*np.sqrt((8.0*np.pi/3.0)*pot.v(phi_i)))
    sol = sm.background(pot, phi_i, pi_i, (0.0, 40.0), dense=True)
    tt = np.linspace(0.0, 40.0, 400001)
    t_ev = float(np.interp(phi0[0], sol.sol(tt)[0], tt))
    for _ in range(40):     # Newton steps on phi_1(t) = phi0
        yy = sol.sol(t_ev)
        t_ev -= (yy[0] - phi0[0])/yy[2]
    p0, q0, ub, dub = sm.code_modes(pot, phi_i, pi_i, -t_ev, n2, LENGTH, kstart=100.0)
    ratio = np.abs(u[:, 0, 0])/np.abs(ub[:, 0, 0])
    amp = float(np.median(ratio))
    u[:, 1, 1] = amp*ub[:, 1, 1]
    du[:, 1, 1] = amp*dub[:, 1, 1]
    # d ln u/dt of the inflaton, file against this module (phase-independent)
    dl = np.abs(du[:, 0, 0]/u[:, 0, 0] - dub[:, 0, 0]/ub[:, 0, 0])
    info = dict(amp=amp, amp_spread=float(ratio.max()/ratio.min() - 1.0),
                dlnu_diff=float(dl.max()), H=h, eps1=e1, eps2=e2,
                pi0_attractor=float(q0[0]), phi0_reached=float(p0[0]))
    return u, du, info


def case_dq(n2):
    ratio, start, npre = 5.0, np.array([2.75, 1.3]), 12.0

    def pot_of(m1):
        return sm.Potential([("quadratic", dict(mass=m1)),
                             ("quadratic", dict(mass=ratio*m1))])

    def slow_start(pot, phi):
        return -pot.dv(phi)/(3.0*np.sqrt((8.0*np.pi/3.0)*pot.v(phi)))
    # first pass with m1 = 1: the time and H after npre e-folds
    p1 = pot_of(1.0)
    sol = sm.background(p1, start, slow_start(p1, start), (0.0, 30.0), dense=True)
    tt = np.linspace(0.0, 30.0, 300001)
    lna = sol.sol(tt)[4]
    t_end = float(np.interp(npre, lna, tt))
    y = sol.sol(t_end)
    h_end = float(sm.hubble(p1, y[:2], y[2:4]))
    # second pass in the units of the code: H(0) = 1
    m1 = 1.0/h_end
    pot = pot_of(m1)
    t_i = -t_end*h_end
    phi0, pi0, u, du = sm.code_modes(pot, start, slow_start(pot, start), t_i, n2, LENGTH,
                                     kstart=100.0, amp=AMP)
    # tensor mode functions on this background: sqrt(16 pi) times the mode function of
    # a massless third field without background (h = sqrt(2) v/a in Planck units)
    pot3 = sm.Potential([("quadratic", dict(mass=m1)), ("quadratic", dict(mass=ratio*m1)),
                         ("quadratic", dict(mass=0.0))])
    s3 = np.append(start, 0.0)
    _, _, u3, du3 = sm.code_modes(pot3, s3, np.append(slow_start(pot, start), 0.0), t_i,
                                  n2, LENGTH, kstart=100.0, amp=AMP)
    case_dq.tensor = (np.sqrt(16.0*np.pi)*u3[:, 2, 2], np.sqrt(16.0*np.pi)*du3[:, 2, 2])
    case_dq.embed = float(np.abs(u3[:, :2, :2] - u).max()/np.abs(u).max())
    h, e1, e2 = sm.slow_roll(pot, phi0, pi0)
    dpi = -3.0*h*pi0 - pot.dv(phi0)
    perp = dpi - pi0*np.dot(pi0, dpi)/np.dot(pi0, pi0)
    info = dict(mass=m1, mass_2=ratio*m1, phi0=phi0.tolist(), pi0=pi0.tolist(), H=h,
                eps1=e1, eps2=e2, t_i=t_i,
                turn_rate=float(np.linalg.norm(perp)/(h*np.linalg.norm(pi0))),
                mass_matrix=sm.mass_matrix(pot, phi0, pi0).tolist())
    return u, du, info


def case_tq(n2):
    """three quadratic fields, all rolling, coupled through gravity only"""
    ratios, start, npre = (1.0, 5.0, 3.0), np.array([2.75, 1.3, 1.0]), 12.0

    def pot_of(m1):
        return sm.Potential([("quadratic", dict(mass=r*m1)) for r in ratios])

    def slow_start(pot, phi):
        return -pot.dv(phi)/(3.0*np.sqrt((8.0*np.pi/3.0)*pot.v(phi)))
    p1 = pot_of(1.0)
    sol = sm.background(p1, start, slow_start(p1, start), (0.0, 60.0), dense=True)
    tt = np.linspace(0.0, 60.0, 600001)
    lna = sol.sol(tt)[6]
    t_end = float(np.interp(npre, lna, tt))
    y = sol.sol(t_end)
    h_end = float(sm.hubble(p1, y[:3], y[3:6]))
    m1 = 1.0/h_end
    pot = pot_of(m1)
    t_i = -t_end*h_end
    phi0, pi0, u, du = sm.code_modes(pot, start, slow_start(pot, start), t_i, n2, LENGTH,
                                     kstart=100.0, amp=AMP)
    h, e1, e2 = sm.slow_roll(pot, phi0, pi0)
    dpi = -3.0*h*pi0 - pot.dv(phi0)
    perp = dpi - pi0*np.dot(pi0, dpi)/np.dot(pi0, pi0)
    info = dict(masses=[r*m1 for r in ratios], phi0=phi0.tolist(), pi0=pi0.tolist(), H=h,
                eps1=e1, eps2=e2, t_i=t_i,
                turn_rate=float(np.linalg.norm(perp)/(h*np.linalg.norm(pi0))),
                mass_matrix=sm.mass_matrix(pot, phi0, pi0).tolist())
    return u, du, info


def deck_from_sr(name, comment, repl, extra_sf, extra_pb):
    """A deck made from problems/scalar/sr_stochastic.athinput: header comment replaced,
    values of keys replaced, lines appended to <scalar_field> and <problem>."""
    out, block, head = [], None, True
    for line in open(os.path.join(PROB, "sr_stochastic.athinput")):
        s = line.rstrip("\n")
        if head:
            if s.startswith("#"):
                continue
            head = False
            out += ["# " + c for c in comment] + [""]
            if s == "":
                continue
        if s.startswith("<") and s.endswith(">"):
            if block == "scalar_field":
                while out and out[-1] == "":
                    out.pop()
                out += extra_sf + [""]
            block = s[1:-1]
        key = s.split("=")[0].strip() if "=" in s else None
        if key in repl:
            com = ("     #" + s.split("#", 1)[1]) if "#" in s else ""
            s = f"{key:<17}= {repl[key]}{com}" if block == "scalar_field" else \
                f"{key:<15}= {repl[key]}{com}"
        out.append(s)
    while out and out[-1] == "":
        out.pop()
    out += extra_pb
    return "\n".join(out) + "\n"


def main():
    outdir = sys.argv[1]
    write = "--write-problems" in sys.argv
    os.makedirs(outdir, exist_ok=True)
    dirs = [outdir] + ([PROB] if write else [])
    n2 = inf.shells(36)
    n2s = inf.shells(64)
    cases = dict(amp=AMP, v_offset=V0, n2=n2.tolist())

    u, du = case_ds(n2)
    for d in dirs:
        sm.write_mode_file(os.path.join(d, "mf_desitter_modes.txt"), n2, u, du,
                           "two free fields in de Sitter space, H = 1, masses 0 and 0.5,\n"
                           "exact mode functions times %.17e (make_cases.py, case ds)" % AMP)
    u, du = case_dsm(n2)
    mm, w, o = mix_matrix()
    cases["dsm"] = dict(mass=0.3, mass_2=0.6, g12=0.15, eigen=w.tolist())
    for d in dirs:
        sm.write_mode_file(os.path.join(d, "mf_desitter_mix_modes.txt"), n2, u, du,
                           "two fields in de Sitter space, H = 1, masses 0.3 and 0.6, "
                           "v_int = bilinear,\ng12 = 0.15: U = O V O^T with the exact "
                           "functions of the eigenvalues (case dsm)")

    u, du, w3 = case_ds3(n2)
    cases["ds3"] = dict(masses=list(M3), g={f"{i}{j}": g for (i, j), g in G3.items()},
                        eigen=w3.tolist())
    cases["ds4"] = dict(masses=list(M4))
    for d in dirs:
        sm.write_mode_file(os.path.join(d, "mf_desitter3_modes.txt"), n2, u, du,
                           "three fields in de Sitter space, H = 1, masses 0.3, 0.6, 0.9, "
                           "bilinear couplings\ng12 = 0.15, g13 = 0.10, g23 = -0.20: U = O V "
                           "O^T (case ds3)")
        open(os.path.join(d, "mf_desitter3.athinput"), "w").write(deck_ds(3))
    u, du = case_ds4(n2)
    for d in dirs:
        sm.write_mode_file(os.path.join(d, "mf_desitter4_modes.txt"), n2, u, du,
                           "four free fields in de Sitter space, H = 1, masses 0, 0.5, 0.8, "
                           "1.1 (case ds4)")
        open(os.path.join(d, "mf_desitter4.athinput"), "w").write(deck_ds(4))

    u, du, info = case_spec(n2s)
    cases["spec"] = dict(SR, **info)
    for d in dirs:
        sm.write_mode_file(os.path.join(d, "mf_spectator_modes.txt"), n2s, u, du,
                           "slow-roll inflaton of sr_stochastic.athinput (u_1^1 = (Pi_b/H) "
                           "R of sr_stochastic_modes.txt)\nand a massless spectator from a "
                           "Bunch-Davies start with the same amplitude (case spec)")
    deck = deck_from_sr(
        "spec",
        ["The slow-roll inflaton of sr_stochastic.athinput with a second field, a massless",
         "spectator of zero background with its own stochastic sources (<scalar_field>",
         "nfields = 2, scalar_field/scalar_field_multi.cpp).  The spectator has Pi_b = 0: it",
         "gives no kick of Khat and At_ij at first order and its mesh field is the windowed",
         "linear field of its realisation; the inflaton sector changes at second order in",
         "the spectator.  Mode file: tracks/core/analysis/multi_field/make_cases.py (case",
         "spec).  Tests: tracks/core/JOURNAL-multi-field.md; interface: tracks/core/",
         "interfaces/multi_field.md.  Run from the directory of this file or give the mode",
         "file with an absolute path."],
        {"problem": "stochastic inflation, slow-roll inflaton with a massless spectator",
         "basename": "mfsp", "noise_mode_file": "mf_spectator_modes.txt"},
        ["nfields          = 2          # field 2: keys with the suffix _2",
         "potential_2      = quadratic",
         "mass_2           = 0.0        # massless spectator",
         "noise_mode_scale_2 = 1.0      # factor on quantum mode 2 (0: no spectator "
         "perturbation)"],
        ["phi0_2         = 0.0          # field 2", "pi0_2          = 0.0"])
    for d in dirs:
        open(os.path.join(d, "mf_spectator.athinput"), "w").write(deck)

    u, du, info = case_dq(n2)
    cases["dq"] = info
    for d in dirs:
        sm.write_mode_file(os.path.join(d, "mf_double_quadratic_modes.txt"), n2, u, du,
                           "two quadratic fields, m2 = 5 m1, turning trajectory, H(0) = 1; "
                           "Bunch-Davies start at k = 100 a H\n(make_cases.py, case dq), "
                           "times %.17e" % AMP)
    info["embed_diff"] = case_dq.embed
    for d in dirs:
        inf.write_mode_file(os.path.join(d, "mf_double_quadratic_tensor_modes.txt"), n2,
                            case_dq.tensor[0], case_dq.tensor[1],
                            "tensor mode functions h, dh/dtau on the background of "
                            "mf_double_quadratic.athinput:\nsqrt(16 pi) times the mode "
                            "function of a massless field (make_cases.py, case dq)")
    deck = deck_from_sr(
        "dq",
        ["Two-field inflation with the stochastic sources of both fields (<scalar_field>",
         "nfields = 2, scalar_field/scalar_field_multi.cpp): V = m1^2 phi_1^2/2 + m2^2",
         "phi_2^2/2 with m2 = 5 m1, both fields rolling, the trajectory turning (turn rate",
         "%.3f H at the start, eps1 = %.4f), so the mode matrix is not diagonal and the"
         % (info["turn_rate"], info["eps1"]),
         "noises of the two fields are correlated.  Initial slice at t = 0 (H = 1, a = 1)",
         "twelve e-folds after a slow-roll start; background and mode file: tracks/core/",
         "analysis/multi_field/make_cases.py (case dq).  Tests: tracks/core/",
         "JOURNAL-multi-field.md; interface: tracks/core/interfaces/multi_field.md.  Run",
         "from the directory of this file or give the mode file with an absolute path."],
        {"problem": "stochastic inflation with two quadratic fields, turning trajectory",
         "basename": "mfdq", "mass": f17(info["mass"]), "noise_nmax2": "36",
         "noise_mode_file": "mf_double_quadratic_modes.txt",
         "phi0": f17(info["phi0"][0]), "pi0": f17(info["pi0"][0]),
         "tlim": "5.0", "dump_dt": "0.5", "hist_dcycle": "4", "con_dcycle": "4"},
        ["nfields          = 2          # field 2: keys with the suffix _2",
         "potential_2      = quadratic",
         "mass_2           = " + f17(info["mass_2"]),
         "noise_mode_scale_2 = 1.0      # factor on quantum mode 2",
         "noise_tensor     = false      # true: the tensor sources beside the two fields",
         "noise_tensor_mode_eq = shells # shells | lattice (read with noise_tensor = true)",
         "noise_tensor_mode_file = mf_double_quadratic_tensor_modes.txt"],
        ["phi0_2         = " + f17(info["phi0"][1]) + "   # field 2",
         "pi0_2          = " + f17(info["pi0"][1])])
    for d in dirs:
        open(os.path.join(d, "mf_double_quadratic.athinput"), "w").write(deck)

    u, du, info = case_tq(n2)
    cases["tq"] = info
    for d in dirs:
        sm.write_mode_file(os.path.join(d, "mf_triple_quadratic_modes.txt"), n2, u, du,
                           "three quadratic fields, m2 = 5 m1, m3 = 3 m1, all rolling, "
                           "H(0) = 1; Bunch-Davies start at k = 100 a H\n(make_cases.py, "
                           "case tq), times %.17e" % AMP)
    deck = deck_from_sr(
        "tq",
        ["Three-field inflation with the stochastic sources of all fields (<scalar_field>",
         "nfields = 3): V = sum m_I^2 phi_I^2/2 with m2 = 5 m1, m3 = 3 m1, all fields",
         "rolling (eps1 = %.4f, turn rate %.3f H at the start), coupled through gravity"
         % (info["eps1"], info["turn_rate"]),
         "only: the 3 x 3 mode matrix is full.  Initial slice at t = 0 (H = 1, a = 1) twelve",
         "e-folds after a slow-roll start; background and mode file: tracks/core/analysis/",
         "multi_field/make_cases.py (case tq).  Test T16 of tracks/core/",
         "JOURNAL-multi-field.md; interface: tracks/core/interfaces/multi_field.md.  Run",
         "from the directory of this file or give the mode file with an absolute path."],
        {"problem": "stochastic inflation with three quadratic fields",
         "basename": "mftq", "mass": f17(info["masses"][0]), "noise_nmax2": "36",
         "noise_mode_file": "mf_triple_quadratic_modes.txt",
         "phi0": f17(info["phi0"][0]), "pi0": f17(info["pi0"][0]),
         "tlim": "5.0", "dump_dt": "0.5", "hist_dcycle": "4", "con_dcycle": "4"},
        ["nfields          = 3          # fields 2 and 3: keys with the suffixes _2, _3",
         "potential_2      = quadratic",
         "mass_2           = " + f17(info["masses"][1]),
         "potential_3      = quadratic",
         "mass_3           = " + f17(info["masses"][2]),
         "noise_mode_scale_2 = 1.0      # factor on quantum mode 2",
         "noise_mode_scale_3 = 1.0      # factor on quantum mode 3"],
        ["phi0_2         = " + f17(info["phi0"][1]) + "   # field 2",
         "pi0_2          = " + f17(info["pi0"][1]),
         "phi0_3         = " + f17(info["phi0"][2]) + "   # field 3",
         "pi0_3          = " + f17(info["pi0"][2])])
    for d in dirs:
        open(os.path.join(d, "mf_triple_quadratic.athinput"), "w").write(deck)

    with open(os.path.join(outdir, "cases.json"), "w") as fp:
        json.dump(cases, fp, indent=1)
    if write:
        with open(os.path.join(HERE, "cases.json"), "w") as fp:
            json.dump(cases, fp, indent=1)
    print(json.dumps({k: v for k, v in cases.items() if k != "n2"}, indent=1))


if __name__ == "__main__":
    main()
