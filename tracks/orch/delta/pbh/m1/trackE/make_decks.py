#!/usr/bin/env python3
"""Decks of future/sigw_prep from the registered reconstruction (results.json of reconstruct.py) and the tables and
mode files copied from its run directory into inputs/<model>/.

    python3 make_decks.py RESULTS_JSON INPUTS_DIR [--meshes 32,64,256]

Two forms per model and mesh (JOURNAL entry 2):
  f6    every lattice mode |n| <= N/2 - 1 in its vacuum state on the initial slice (Mukhanov-Sasaki from Bunch-Davies
        at k/aH = 200 to N* = -2), slice window at 3/4 k_Nyq with sharpness 10 (the F6 form of future/round2), kicks off;
  kick  the stochastic twin: slice window and kicks at horizon crossing, sigma = 1, sharpness 5 (paper B's values,
        the F10 form of round 2), same mode file.
Everything else as the track's sign-pair decks (future/round1/inputs/usr256_pair.athinput): geodesic slicing, zero
shift, no damping or dissipation, sixth-order stencils, RK4 at Courant 0.25, level-0 sources; the table potential
tabulated as V - V0 with v_offset = V0 (decision 0075 item 5); lean dump of 16 variables (phi Pi chi K gt_ij At_ij).
Sign pairs: scalar_field/noise_mode_scale = +1 and -1 on the command line (same seed)."""
import argparse
import json
import os

import numpy as np

DECK = """# future/sigw_prep (Track E helper, batch 67, 2026-12-02): {model} of arXiv:2604.03628 (table row P:L398-429) at
# P_tree^max = 1e-3, Delta N = {dn:.6f}, form {form} ({form_text}), {nn}^3.
# Written by scripts/make_decks.py from the reconstruction run {run} (results.json). Potential: the exact
# Hamilton-Jacobi reconstruction from eta_H(N) (JOURNAL entry 1), tanh joins of width {w:.6f} ({wnote}), anchor
# of 2410.23942 L260-264 at N_CMB = N_in - {D:.6f}; tabulated as V - V0, v_offset = V0 (decision 0075 item 5).
# Units: G = c = 1, time 1/H(N*), a = 1 at N* = -2 e-folds before N_in (2410.23942 L480), phi_code = -phi/sqrt(8 pi);
# k_ref = {kref:.10f} a*H*; box 2 pi/L = 0.22 k_ref (2410.23942 L478); band |n| <= {nmax} (k <= {kmax:.3f} k_ref).
# tlim = t(N = 5) (end of the published runs, 2410.23942 L480); 5 dumps (dump_dt = tlim/4).
# Sign pairs: scalar_field/noise_mode_scale=1.0 and -1.0. Release processor build: .work/build_cpu_v12/src/athena.

<comment>
problem   = sigw_prep {model} {form} {nn}^3

<job>
basename  = sigw
rng_seed  = 20261202

<mesh>
nghost    = 4
nx1       = {nn}
x1min     = 0.0
x1max     = {L:.15f}
ix1_bc    = periodic
ox1_bc    = periodic
nx2       = {nn}
x2min     = 0.0
x2max     = {L:.15f}
ix2_bc    = periodic
ox2_bc    = periodic
nx3       = {nn}
x3min     = 0.0
x3max     = {L:.15f}
ix3_bc    = periodic
ox3_bc    = periodic

<meshblock>
nx1       = {nn}
nx2       = {nn}
nx3       = {nn}

<time>
evolution  = dynamic
integrator = rk4
cfl_number = 0.25
nlim       = -1
tlim       = {tlim:.15f}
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
potential        = table
table_file       = {table}
v_offset         = {v0:.17e}
diss             = 0.0
hist_dcycle      = 1
con_dcycle       = {con}
con_signed       = true
dump_dt          = {ddt:.15f}
dump_metric      = true
dump_vars        = phi Pi chi K gxx gxy gxz gyy gyz gzz Axx Axy Axz Ayy Ayz Azz
dump_magnitudes  = false
dump_constraints = true
dump_noise       = false
noise            = mukhanov_sasaki
noise_nmax2      = {nmax2}
noise_sharpness  = {sharp:.15f}
noise_sigma      = {sigma:.15f}
noise_level      = 0
noise_projector  = stencil
noise_kick_pi    = {kick}
noise_kick_k     = {kick}
noise_kick_a     = {kick}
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

<output1>
file_type  = rst
dt         = 100.0
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("inputs")
    ap.add_argument("--meshes", default="32,64,256")
    ap.add_argument("--run", default="(see README)")
    ap.add_argument("--suffix", default="", help="directory and deck names <model><suffix> (lead batch 70: _pkg)")
    a = ap.parse_args()
    res = json.load(open(a.results))
    inp = os.path.abspath(a.inputs)
    out = {}
    for model, r in res.items():
        c = r["code"]
        for nn in [int(x) for x in a.meshes.split(",")]:
            mf = r["mode_files"][str(nn)]
            nmax = nn//2 - 1
            for form in ("f6", "kick"):
                if form == "f6":
                    sigma = 0.75*np.pi*nn/c["L"]
                    sharp, kick = 10.0, "false"
                    txt = "every mode in its vacuum state on the slice, window at 3/4 k_Nyq, kicks off"
                else:
                    sigma, sharp, kick = 1.0, 5.0, "true"
                    txt = "stochastic twin: window and kicks at horizon crossing"
                deck = DECK.format(model=model, dn=r["delta_n"], form=form, form_text=txt, nn=nn, run=a.run,
                                   D=r["D"], w=r.get("w", 0.5), wnote=r.get("w_note", "2410.23942 L178"),
                                   kref=c["kref"], nmax=nmax, kmax=0.22*nmax, L=c["L"],
                                   tlim=c["tlim"], ddt=c["tlim"]/4.0,
                                   table=os.path.join(inp, model + a.suffix, f"table_{model}_h.txt"), v0=c["v0"],
                                   con=1 if nn <= 64 else 5, nmax2=mf["nmax2"], sharp=sharp, sigma=sigma, kick=kick,
                                   modes=os.path.join(inp, model + a.suffix, mf["file"]), phi0=c["phi0"], pi0=c["pi0"])
                fn = os.path.join(inp, f"sigw_{model}{a.suffix}_{form}_n{nn}.athinput")
                with open(fn, "w") as fp:
                    fp.write(deck)
                out[os.path.basename(fn)] = dict(sigma=sigma, sharpness=sharp, kicks=kick, nmax2=mf["nmax2"],
                                                 L=c["L"], tlim=c["tlim"])
    json.dump(out, open(os.path.join(inp, f"decks{a.suffix}.json"), "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
