#!/usr/bin/env python3
"""Writes the inputs of an F4.1 deck (Starobinsky's linear potential, 2405.10692v2:L683-692, L745)
for release core-v0.12: the potential table (`<scalar_field> potential = table`), the mode file
(R_k, dR_k/dtau at N* per shell, from f4ref.MSReference with the same smoothed potential) and the
input file.  Code units as in python/nrpic/sf_inflation.py: G = c = 1, time unit 1/H*, a* = 1,
box 2 pi/sigma with sigma = 1, so the fundamental mode crosses the horizon at N*.

Boxes (where N* lies):
  S  N* at STOLAS's initial condition phi = 1.93e-2 Mpl (L745): the fundamental is STOLAS's n = 1
     (a(0) H L = 2 pi, L518) and the kink mode is k0 = exp(N_kink - N*) = 1.42 fundamentals.
  R  N* placed 2.77 e-folds before the kink (phi* = phi0 + 0.151 Mpl), so that k0 = 16 fundamentals:
     the box of PLAN.md F4.1 (0.0625 k0 to 4 k0 at 256^3).

    make_deck.py --box S --nx 32 --nmax2 64 --w 0.01 --cfl 0.0125 --tlim 7.0 --name S32 --out DIR

The table covers phi0 +- 12 delta (delta = w |dphi/dN| at the kink, Planck units) with 25 rows per
delta; beyond it the code continues the end tangents, i.e. the two exact lines."""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import f4ref as F  # noqa: E402

DPHIDN_KINK = 0.0545357    # |dphi/dN| at the kink, sharp reference (JOURNAL entry 2)

DECK = """# F4.1 deck {name}: Starobinsky's linear potential with a kink smoothed over w = {w} e-folds (tanh in V',
# tabulated), box {box}, {nx}^3, noise_nmax2 = {nmax2}; written by tracks/E-stoch-inf/future/f4/scripts/make_deck.py.
# Scenario 2405.10692v2:L683-692, L745-756 (H0 = 1e-5 Mpl, A_- = A_+/1700, phi0 = 0 [TO VERIFY]); code units
# G = c = 1, time unit 1/H*, a* = 1, box 2 pi (sigma = 1). N* - N0(attractor start) = {dn_pre}, kink at
# N* + {dn_kink:.6f}, k0 = {k0:.6f} fundamentals. Paper-B design otherwise (repro/scope/inputs/sr_paper.athinput):
# geodesic slicing, zero shift, no damping, no dissipation, sixth-order stencils, RK4, level-0 sources.

<comment>
problem   = stochastic inflation, Starobinsky linear potential with a kink (Track E future/f4)

<job>
basename  = f4
rng_seed  = {seed}

<mesh>
nghost    = 4
nx1       = {nx}
x1min     = 0.0
x1max     = 6.283185307179586
ix1_bc    = periodic
ox1_bc    = periodic
nx2       = {nx}
x2min     = 0.0
x2max     = 6.283185307179586
ix2_bc    = periodic
ox2_bc    = periodic
nx3       = {nx}
x3min     = 0.0
x3max     = 6.283185307179586
ix3_bc    = periodic
ox3_bc    = periodic

<meshblock>
nx1       = {nx}
nx2       = {nx}
nx3       = {nx}

<time>
evolution  = dynamic
integrator = rk4
cfl_number = {cfl}
nlim       = -1
tlim       = {tlim}
ndiag      = 100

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
diss             = 0.0
hist_dcycle      = {hist}
con_dcycle       = {hist}
dump_dt          = {dump_dt}
dump_vars        = phi, Pi, chi, K, alpha, gxx, gxy, gxz, gyy, gyz, gzz, H, Mx, My, Mz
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


def phi_star_of_box(box):
    if box == "S":
        return F.PHI_I
    if box == "R":
        return F.PHI0 + np.log(16.0)*DPHIDN_KINK*1.0   # refined by the background below
    raise ValueError(box)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--box", default="S", choices=["S", "R"])
    ap.add_argument("--nx", type=int, default=32)
    ap.add_argument("--nmax2", type=int, default=64)
    ap.add_argument("--w", type=float, default=0.01)
    ap.add_argument("--cfl", type=float, default=0.0125)
    ap.add_argument("--tlim", type=float, default=7.0)
    ap.add_argument("--dump-dt", type=float, default=1.0)
    ap.add_argument("--hist", type=int, default=8)
    ap.add_argument("--seed", type=int, default=20261202)
    ap.add_argument("--name", required=True)
    ap.add_argument("--out", required=True, help="directory of the inputs (worktree path)")
    ap.add_argument("--kstart", type=float, default=100.0)
    ap.add_argument("--rst-dt", type=float, default=0.0, help="restart output interval (0: none)")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    delta = a.w*DPHIDN_KINK
    pot = F.Potential("table", delta=delta)
    phis = phi_star_of_box(a.box)
    ref = F.MSReference(pot, phi_star=phis)
    if a.box == "R":
        # place N* so that k0 = 16 fundamentals exactly: N_kink - N* = ln(16 H*/H_kink)
        from scipy.optimize import brentq

        def gap(ps):
            r = F.MSReference(pot, phi_star=ps)
            return r.k_of_kappa(1.0) - 16.0
        phis = brentq(gap, 0.9*phis, 1.1*phis, xtol=1e-12)
        ref = F.MSReference(pot, phi_star=phis)
    wtag = f"w{a.w:g}".replace(".", "p")
    # The table is in code units, V/(8 pi H*^2): it depends on the box through H*. Before 2026-12-02 11 UTC the
    # name carried w only, and R32_w02_c05 reused box S's table (H* 0.36 per cent off; JOURNAL entry 6). The name
    # now carries the box, and an existing table is reused only if its header holds this deck's H*.
    table = os.path.abspath(os.path.join(a.out, f"table_{a.box}_{wtag}.txt"))
    modes = os.path.abspath(os.path.join(a.out, f"modes_{a.box}_{wtag}_n{a.nmax2}.txt"))
    hdr = (f"F4.1 potential table, tanh-smoothed kink, w = {a.w} e-folds, delta = {delta:.10e} Mpl, "
           f"H* = {ref.h_star:.12e} Mpl (box {a.box}); rows phi_code V_code dV_code/dphi_code; "
           f"scripts/make_deck.py")
    if not os.path.exists(table):
        F.write_table(table, pot, ref.h_star, header=hdr)
    else:
        with open(table) as fp:
            line = fp.readline()
        hs = float(line.split("H* = ")[1].split()[0])
        if abs(hs/ref.h_star - 1) > 1e-9:
            raise SystemExit(f"{table}: header H* = {hs:.12e}, this deck needs {ref.h_star:.12e}")
    n2 = F.shells(a.nmax2)
    if not os.path.exists(modes):
        rr, dd = [], []
        for q in n2:
            r, d = ref.mode(np.sqrt(q), [ref.n_star], kstart=a.kstart)
            rr.append(r[0]*ref.h_star**1.5)
            dd.append(d[0]*ref.h_star**1.5)
        with open(modes, "w") as fp:
            fp.write(f"# F4.1 box {a.box}, w = {a.w}: R_k, dR_k/dtau at N* (code units), Bunch-Davies at "
                     f"k/(aH) = {a.kstart}; H*/Mpl = {ref.h_star:.12e}; f4ref.MSReference\n")
            fp.write("# n2  Re_R  Im_R  Re_dR/dtau  Im_dR/dtau\n")
            for q, r, d in zip(n2, rr, dd):
                fp.write(f"{int(q)} {r.real:.17e} {r.imag:.17e} {d.real:.17e} {d.imag:.17e}\n")
    st = ref.state(ref.n_star)
    case = dict(name=a.name, box=a.box, nx=a.nx, nmax2=a.nmax2, w=a.w, delta_planck=delta,
                cfl=a.cfl, tlim=a.tlim, seed=a.seed, phi_star_planck=float(phis),
                dphidn_star=float(st["dphidn"]), h_star=float(ref.h_star), eps1_star=float(st["eps1"]),
                dn_kink=float(ref.n_kink - ref.n_star), k0_code=float(ref.k_of_kappa(1.0)),
                phi0_code=float(phis/F.SQ8PI), pi0_code=float(st["dphidn"]/F.SQ8PI),
                table=table, modes=modes)
    deck = os.path.join(a.out, f"{a.name}.athinput")
    with open(deck, "w") as fp:
        fp.write(DECK.format(name=a.name, w=a.w, box=a.box, nx=a.nx, nmax2=a.nmax2, dn_pre=12.0,
                             dn_kink=case["dn_kink"], k0=case["k0_code"], seed=a.seed, cfl=a.cfl,
                             tlim=a.tlim, table=table, hist=a.hist, dump_dt=a.dump_dt, modes=modes,
                             phi0=case["phi0_code"], pi0=case["pi0_code"]))
        if a.rst_dt > 0:
            fp.write(f"\n<output1>\nfile_type  = rst\ndt         = {a.rst_dt}\n")
    with open(os.path.join(a.out, f"{a.name}.json"), "w") as fp:
        json.dump(case, fp, indent=1)
    print(json.dumps(case, indent=1))


if __name__ == "__main__":
    main()
