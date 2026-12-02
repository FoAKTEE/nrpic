"""F8 decks for release core-v0.12: a flat quantum well between C2 edges (potential = table), the
box's initial slice inside the well, and a free-field control (flat everywhere).

Writes into --out: well_table.txt, flat_table.txt, modes_s<sigma>_n<nmax2>.txt and the decks
f8w32_s0.1.athinput (well, sigma = 0.1), f8l32_s0.1.athinput (free control, sigma = 0.1),
f8w32_s1.athinput (well, sigma = 1), plus deck_params.json.

Units (python/nrpic/sf_inflation.py docstring): Planck (Mpl = 1) for the physics, code units
G = c = 1, time 1/H*, a* = 1: phi_code = phi/sqrt(8 pi), V_code = V/(8 pi H*^2),
Pi_code = (dphi/dN)(H/H*)/sqrt(8 pi), R_k(code) = R_k H*^(3/2).
Potential (Planck): V = V0 [1 + f(x)], x = phi/Dphi (exit at x = 0, wall at x = 1):
  V'/V0 = beta s5(-x/w) + gamma s5((x - 1)/w), s5(u) = 10u^3 - 15u^4 + 6u^5 on [0, 1] (C2),
  so V' = 0 exactly on [0, 1]; the table covers x in [-0.5, 1.5] and the code continues it with
  the tangent (constant slopes beta, gamma) beyond. V0 = 3 H*^2 (eps1 ~ 1e-17 at N*).
Mode functions: massless de Sitter (exact for USR, z ~ a^-2, z''/z = 2/tau^2 [BACKGROUND]) from
sf_inflation.bunch_davies at N* itself (dn_star = 1e-6): the window lets in modes with k up to
sigma a H, all of which have k/aH <= 1 at N*; the Bunch-Davies form is the exact massless mode
at any time [JUDGEMENT: valid if the field was in a flat region while these modes left the
horizon, which is the scenario].
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
WT = os.path.abspath(os.path.join(HERE, "../../../../.."))
sys.path.insert(0, os.path.join(WT, "python"))
from nrpic import sf_inflation as sfi  # noqa: E402
import onepatch as op  # noqa: E402

SQ8PI = np.sqrt(8*np.pi)


def table_rows(hub, mu, beta, gamma, wedge, flat=False, xlo=-0.5, xhi=1.5, nrow=1001, tilt=0.0):
    dphi = mu*hub/(2*np.sqrt(2)*np.pi)
    v0 = 3.0*hub**2
    x = xlo + (xhi - xlo)*np.arange(nrow)/(nrow - 1)
    if flat:
        dvx = np.zeros_like(x)
        vx = np.zeros_like(x)
    else:
        dvx, vx = op.potential_x(x, beta*dphi, gamma*dphi, wedge, tilt*dphi)   # dV/dx/V0, V/V0 - 1
    phi = x*dphi
    v = v0*(1.0 + vx)
    dv = v0*dvx/dphi
    # code units
    pc0 = phi[0]/SQ8PI
    dpc = (phi[-1] - phi[0])/SQ8PI/(nrow - 1)
    pc = pc0 + dpc*np.arange(nrow)
    # the table holds V - V0 and the deck adds V0 with <scalar_field> v_offset: a tilt of
    # relative size 1e-15 per table interval is then not lost to the rounding of V0 ~ 0.12
    # (with V itself in the table, f1 - f0 is quantised to one ulp of V0 = 1.4e-17 and the
    # Hermite slope carries an error of up to 2e-8 code units, 12 per cent of a v = 0.3 tilt)
    voff = v0/(8*np.pi*hub**2)
    vc = (v - v0)/(8*np.pi*hub**2)
    dvc = dv*SQ8PI/(8*np.pi*hub**2)
    return pc, vc, dvc, dict(dphi_planck=dphi, v0_planck=v0, v_offset_code=voff)


def write_table(fname, pc, vc, dvc, header):
    with open(fname, "w") as fp:
        for line in header.splitlines():
            fp.write("# " + line + "\n")
        for a, b, c in zip(pc, vc, dvc):
            fp.write(f"{a:.17e} {b:.17e} {c:.17e}\n")


def model_dict(hub, mu, beta, gamma, wedge, x0, y0, flat=False, tilt=0.0):
    dphi = mu*hub/(2*np.sqrt(2)*np.pi)
    v0 = 3.0*hub**2

    def v(phi):
        if flat:
            return v0 + 0*phi
        return v0*(1.0 + op.potential_x(phi/dphi, beta*dphi, gamma*dphi, wedge, tilt*dphi)[1])

    def dv(phi):
        if flat:
            return 0*phi
        return v0*op.potential_x(phi/dphi, beta*dphi, gamma*dphi, wedge, tilt*dphi)[0]/dphi

    return dict(name="f8_flat" if flat else "f8_well", kind="table", v=v, dv=dv,
                phi0=x0*dphi, dphidn0=-3.0*y0*dphi, dn_star=1e-6, dn_sim=6.0)


DECK = """# F8 feasibility deck (tracks/E-stoch-inf/future/f8, DESIGN.md section 6; JOURNAL entry 3):
# {what}. Release core-v0.12 processor executable. Units: G = c = 1, time 1/H*, a* = 1,
# box 2 pi/sigma; table potential and mode file made by scripts/make_deck.py (parameters in
# deck_params.json). Geodesic slicing, zero shift, no damping, no dissipation, periodic,
# nghost 4, RK4 at Courant {cfl} (dt = {dt:.4f} 1/H*: resolves the window width 1/s = 0.2 and
# the edge curvature m = {m:.1f} H with m dt = {mdt:.2f}), level-0 lockstep.

<comment>
problem   = F8 {tag}

<job>
basename  = f8
rng_seed  = {seed}

<mesh>
nghost    = 4
nx1       = {n}
x1min     = 0.0
x1max     = {box:.15f}
ix1_bc    = periodic
ox1_bc    = periodic
nx2       = {n}
x2min     = 0.0
x2max     = {box:.15f}
ix2_bc    = periodic
ox2_bc    = periodic
nx3       = {n}
x3min     = 0.0
x3max     = {box:.15f}
ix3_bc    = periodic
ox3_bc    = periodic

<meshblock>
nx1       = {n}
nx2       = {n}
nx3       = {n}

<time>
evolution  = dynamic
integrator = rk4
cfl_number = {cfl}
nlim       = -1
tlim       = {tlim}
ndiag      = 50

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
potential        = table
table_file       = {table}
v_offset         = {voff:.17e}
diss             = 0.0
hist_dcycle      = 1
con_dcycle       = 1
con_signed       = true
dump_dt          = {dump_dt}
dump_vars        = phi, Pi, chi, K, H
noise            = mukhanov_sasaki
noise_nmax2      = {nmax2}
noise_sharpness  = 5.0
noise_sigma      = {sigma}
noise_level      = 0
noise_projector  = stencil
noise_kick_pi    = true
noise_kick_k     = true
noise_kick_a     = true
noise_pi_sign    = 1.0
noise_mode_file  = {modes}
noise_mode_scale = 1.0

<problem>
pgen_name      = scalar_field
id             = stochastic
phi0           = {phi0:.17e}
pi0            = {pi0:.17e}
slice_window   = true
slice_k2       = stencil
slice_delta_pi = corrected
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--mu", type=float, default=1.0)
    ap.add_argument("--beta", type=float, default=1e-4)
    ap.add_argument("--gamma", type=float, default=1e-4)
    ap.add_argument("--wedge", type=float, default=0.25)
    ap.add_argument("--x0", type=float, default=1.0)
    ap.add_argument("--y0", type=float, default=1e-3)
    ap.add_argument("--n", type=int, default=32)
    ap.add_argument("--tilt", type=float, default=0.0,
                    help="constant V'/V0 (Mpl^-1) across the well (candidate b); with it the deck "
                         "set is the tilted well only, background on the slow-roll attractor")
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    hub = 1.0e-5
    nmax2 = (args.n//4)**2
    params = dict(vars(args), H_planck=hub, nmax2=nmax2)

    tables = ((False, "well_table.txt"), (True, "flat_table.txt"))
    if args.tilt:
        tables = ((False, "tilt_table.txt"),)
    for flat, name in tables:
        pc, vc, dvc, info = table_rows(hub, args.mu, args.beta, args.gamma, args.wedge, flat=flat,
                                       tilt=args.tilt)
        write_table(os.path.join(args.out, name), pc, vc, dvc,
                    f"F8 {'flat (free control)' if flat else 'well'} table, code units: phi V-V0 dV/dphi (V0 via v_offset)\n"
                    f"mu = {args.mu}, beta = gamma = {args.beta}, {args.gamma} Mpl^-1, wedge = {args.wedge}")
        params.update(info)

    dphi = params["dphi_planck"]
    # curvature of the edges (largest |V''|/H^2 = 3 beta (15/8)/(w Dphi), Mpl = 1)
    m2 = 3*max(args.beta, args.gamma)*1.875/(args.wedge*dphi)
    params["edge_m_over_H"] = float(np.sqrt(m2))

    decks = []
    cases = ((0.1, False, "w"), (0.1, True, "l"), (1.0, False, "w"))
    if args.tilt:
        cases = ((0.1, False, "t"),)
    for sigma, flat, tag in cases:
        model = model_dict(hub, args.mu, args.beta, args.gamma, args.wedge, args.x0, args.y0, flat=flat,
                           tilt=args.tilt)
        bg = sfi.Background(model)
        st = bg.state(bg.n_star)
        hs = st["H"]
        n2 = sfi.shells(nmax2)
        length = 2*np.pi/sigma
        kcode = 2*np.pi*np.sqrt(n2)/length
        r, d = sfi.mode_functions(bg, kcode*hs, [bg.n_star])
        mfile = f"modes_{'flat' if flat else ('tilt' if args.tilt else 'well')}_s{sigma:g}_n{nmax2}.txt"
        sfi.write_mode_file(os.path.join(args.out, mfile), n2, r[0]*hs**1.5, d[0]*hs**1.5,
                            header=f"F8 {'flat' if flat else 'well'}, sigma = {sigma}, H* = {hs:.12e} Mpl, "
                                   f"eps1 = {st['eps1']:.6e}, eps2 = {st['eps2']:.6f} at N*")
        box = length
        dx = box/args.n
        dt_target = 0.0196
        cfl = round(dt_target/dx, 4)
        dt = cfl*dx
        deckname = f"f8{tag}{args.n}_s{sigma:g}.athinput"
        txt = DECK.format(what=("free-field control: the table is flat everywhere" if flat else
                                f"flat well mu = {args.mu} between C2 edges, slice at x = {args.x0}, y = {args.y0}"),
                          cfl=cfl, dt=dt, m=np.sqrt(m2), mdt=np.sqrt(m2)*dt, tag=deckname, seed=20261202,
                          n=args.n, box=box, tlim=5.0,
                          table=os.path.join(args.out, "flat_table.txt" if flat else
                                             ("tilt_table.txt" if args.tilt else "well_table.txt")),
                          dump_dt=0.25, nmax2=nmax2, sigma=sigma, modes=os.path.join(args.out, mfile),
                          voff=params["v_offset_code"],
                          phi0=st["phi"]/SQ8PI, pi0=st["dphidn"]*(hs/hub)/SQ8PI)
        with open(os.path.join(args.out, deckname), "w") as fp:
            fp.write(txt)
        decks.append(dict(deck=deckname, sigma=sigma, flat=flat, cfl=cfl, dt=dt, box=box,
                          eps1_star=float(st["eps1"]), eps2_star=float(st["eps2"]), H_star=float(hs),
                          phi0_code=float(st["phi"]/SQ8PI), pi0_code=float(st["dphidn"]/SQ8PI)))
    params["decks"] = decks
    with open(os.path.join(args.out, "deck_params.json"), "w") as fp:
        json.dump(params, fp, indent=1, default=float)
    print(json.dumps(params, indent=1, default=float))


if __name__ == "__main__":
    main()
