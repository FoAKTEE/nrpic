"""Track E's own decks and mode files for the check of core's several fields (future/mf_check).

    python3 make_cases.py OUTDIR          writes OUTDIR/<case>.athinput, OUTDIR/<case>_modes.txt, OUTDIR/cases.json

Cases (model units G = 1 with m1 = 1, slow-roll start at phi = (2.2, 2.2[, ...]); converted to code units H(t*) = 1,
a(t*) = 1; Bunch-Davies start of every shell at k = 200 a H; hbar scale Hs = 1e-5, i.e. H* = 1e-5 in G = 1 units):
  S2  two fields, V = (phi1^2 + 81 phi2^2)/2 + 3 phi1 phi2 (bilinear coupling), slice at N* = 35.5 where the trajectory
      turns at 0.53 H (items 1 and 2: the slice on a turning trajectory; a coupled deck for the noise correlation).
  M4  double quadratic V = (phi1^2 + 81 phi2^2)/2 (SPEC_MULTIFIELD M4), slice at N* = 29.5: the last shell of a
      32^3 box with nmax2 = 36 crosses about 2.3 e-folds before the turn's peak (turn rate 1.45 H at N = 34.25).
  T3  three fields, M2 = [[1, 0, 0], [0, 81, 4], [0, 4, 16]] (bilinear g23 = 4), slice at N* = 25.5 (all three rolling,
      turn 0.15 H): item 4, three fields with rolling backgrounds against an independent integration.
  SP  inflaton V = phi1^2/2 with a massless spectator (chi_b = Pi_chi = 0), slice at N* = 10 (SPEC M1-M3, M7); with it the
      single-field twin SP1 (nfields absent; mode file of R in the release's format, R = H u_11/Pi_b,
      R' = (H/Pi_b)(u_11' + (Pi_b eps2/2) R)).
Every option of the deck has core's name (interface multi_field.md section 2; READY of core_multi-field).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mfref as R  # noqa: E402

SEED = 20261201
HS = 1.0e-5

CASES = {
    "S2": dict(M2=[[1, 3], [3, 81]], p0=[2.2, 2.2], Nstar=35.5, nmax2=36, tlim=3.0),
    "M4": dict(M2=[[1, 0], [0, 81]], p0=[2.2, 2.2], Nstar=29.5, nmax2=36, dN_end=7.5),
    "T3": dict(M2=[[1, 0, 0], [0, 81, 4], [0, 4, 16]], p0=[2.2, 1.5, 1.5], Nstar=25.5, nmax2=36, tlim=3.0),
    "SP": dict(M2=[[1, 0], [0, 0]], p0=[3.0, 0.0], Nstar=10.0, nmax2=36, tlim=5.5),
}

DECK = """# Track E mf_check deck {name}: {what}
# Written by tracks/E-stoch-inf/future/mf_check/make_cases.py; mode file {name}_modes.txt (Track E's reference mfref.py,
# Bunch-Davies start at k = 200 a H). Code units: H(t*) = 1, a(t*) = 1, G = 1. Option names of core (multi_field.md).

<comment>
problem        = {what}

<job>
basename       = mfc
rng_seed       = {seed}

<mesh>
nghost    = 4
nx1       = 32
x1min     = 0.0
x1max     = 6.283185307179586
ix1_bc    = periodic
ox1_bc    = periodic
nx2       = 32
x2min     = 0.0
x2max     = 6.283185307179586
ix2_bc    = periodic
ox2_bc    = periodic
nx3       = 32
x3min     = 0.0
x3max     = 6.283185307179586
ix3_bc    = periodic
ox3_bc    = periodic

<meshblock>
nx1       = 32
nx2       = 32
nx3       = 32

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
dump_metric      = true
dump_magnitudes  = false
dump_constraints = true
dump_noise       = true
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
noise_mode_file  = {modefile}
noise_mode_scale = 1.0
nfields          = {n}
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


def write_single_field_twin(out, cc, modes, deck):
    """Single-field twin of SP: the release's mode file (rows n2 Re_R Im_R Re_dR Im_dR, scalar_field_2.md section 2)
    from the inflaton's own mode u_11 (decoupled: u_12 = u_21 = 0), and the deck without the second field."""
    b = R.bg_quantities(cc.M2, cc.phi, cc.pi)
    H, pi1 = b["H"], cc.pi[0]
    with open(os.path.join(out, "SP1_modes.txt"), "w") as fp:
        fp.write("# single-field twin of SP (mf_check/make_cases.py): R = H u_11/Pi_b, dR = (H/Pi_b)(du_11 + Pi_b eps2/2 R)\n")
        fp.write("# n2  Re_R  Im_R  Re_dR  Im_dR\n")
        for n2 in sorted(modes):
            u, du = modes[n2]
            assert abs(u[0, 1]) == 0.0 or abs(u[0, 1]) < 1e-30 * abs(u[0, 0])
            Rq = H * u[0, 0] / pi1
            dR = (H / pi1) * (du[0, 0] + pi1 * b["e2"] / 2 * Rq)
            fp.write(f"{n2} {Rq.real:.17e} {Rq.imag:.17e} {dR.real:.17e} {dR.imag:.17e}\n")
    lines = []
    skip = ("nfields", "potential_2", "mass_2", "phi0_2", "pi0_2")
    for ln in deck.splitlines():
        if ln.strip().startswith(skip):
            continue
        lines.append(ln.replace("SP_modes.txt", "SP1_modes.txt"))
    with open(os.path.join(out, "SP1.athinput"), "w") as fp:
        fp.write("# Single-field twin of SP (nfields absent; release's mode-file format)\n" + "\n".join(lines) + "\n")


def main(out):
    os.makedirs(out, exist_ok=True)
    meta = {}
    for name, c in CASES.items():
        cc = R.CodeCase(c["M2"], c["p0"], c["Nstar"], HS, c["nmax2"])
        n = cc.n
        modes = cc.modes_at_star()
        mf = os.path.join(out, f"{name}_modes.txt")
        R.write_mode_file(mf, modes, [f"case {name}: M2 (model) = {c['M2']}, N* = {c['Nstar']}, Hs = {HS}",
                                      f"code M2 = {cc.M2.tolist()}",
                                      f"phi* = {cc.phi.tolist()}, Pi* = {cc.pi.tolist()}, eps1 = {cc.eps1()}, turn = {cc.turn()}"])
        if "dN_end" in c:
            # code time at N* + dN_end from the model background: t = int dN / H_code
            Ns = np.linspace(0.0, c["dN_end"], 4001)
            Hc = np.array([cc.model.hubble(*cc.state_at(x)) for x in Ns])
            tlim = float(np.trapz(1.0 / Hc, Ns))
        else:
            tlim = c["tlim"]
        fl = []
        for I in range(2, n + 1):
            fl.append(f"potential_{I}      = quadratic")
            fl.append(f"mass_{I}           = {math.sqrt(cc.M2[I-1, I-1]):.17e}")
        offd = [(i, j) for i in range(n) for j in range(i + 1, n) if cc.M2[i, j] != 0.0]
        if offd:
            fl.append("v_int            = bilinear")
            for (i, j) in offd:
                fl.append(f"v_int_g{i+1}{j+1}        = {cc.M2[i, j]:.17e}")
        pl = []
        for I in range(2, n + 1):
            pl.append(f"phi0_{I}         = {cc.phi[I-1]:.17e}")
            pl.append(f"pi0_{I}          = {cc.pi[I-1]:.17e}")
        what = {"S2": "two fields with a bilinear coupling, turning trajectory at the slice",
                "M4": "double quadratic, turn 2-4 e-folds after the last crossing (SPEC M4)",
                "T3": "three rolling fields with a bilinear coupling",
                "SP": "slow-roll inflaton with a massless spectator at rest (SPEC M1-M3, M7)"}[name]
        deck = DECK.format(name=name, what=what, seed=SEED, tlim=tlim, m1=math.sqrt(cc.M2[0, 0]),
                           dump_dt=0.5, nmax2=c["nmax2"], modefile=f"{name}_modes.txt", n=n,
                           fieldlines="\n".join(fl) + "\n", phi1=cc.phi[0], pi1=cc.pi[0], problines="\n".join(pl) + "\n")
        with open(os.path.join(out, f"{name}.athinput"), "w") as fp:
            fp.write(deck)
        if name == "SP":
            write_single_field_twin(out, cc, modes, deck)
        # background history after t* for the record (turn rate, eps1 against code time)
        Ns = np.linspace(-1.0, c.get("dN_end", 4.0), 401)
        hist = []
        tt = 0.0
        prevH = None
        for j, x in enumerate(Ns):
            p, pi = cc.state_at(x)
            H = cc.model.hubble(p, pi)
            hist.append([float(x), H, 4 * math.pi * float(pi @ pi) / H ** 2, R.turn_rate(cc.model, p, pi)])
        meta[name] = dict(M2_code=cc.M2.tolist(), phi=cc.phi.tolist(), pi=cc.pi.tolist(), eps1=cc.eps1(),
                          turn=cc.turn(), Hm=cc.Hm, tlim=tlim, nmax2=c["nmax2"], Hs=HS, seed=SEED,
                          shells=len(modes), history=hist)
        print(f"{name}: n = {n}, eps1 = {cc.eps1():.4f}, turn = {cc.turn():.4f} H, tlim = {tlim:.4f}, "
              f"shells = {len(modes)}, m_code = {np.sqrt(np.diag(cc.M2))}", flush=True)
    with open(os.path.join(out, "cases.json"), "w") as fp:
        json.dump(meta, fp, indent=1)


if __name__ == "__main__":
    main(sys.argv[1])
