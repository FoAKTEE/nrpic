#!/usr/bin/env python3
"""Inputs of F11: paper A's scenario as a table potential on the release executable.

    make_deck.py OUTDIR     (writes the table, the mode files and two decks into OUTDIR)

Scenario: paperA.py (tuned background, code units from N_b = 2, field flipped).
Box: L = 2 pi/sigma (code units, a H = 1 at t = 0), so that the fundamental mode crosses the
window centre k = sigma a H at t = 0 (as paper B's decks, B L503-519), and k_max = N k_min/4:
a box of N cells holds ln(N/4) e-folds of modes, the same rule as A-B4 of PLAN.md section 6.
Windows: sigma = 1 (paper B's choice), sigma = 0.1 (paper A's noise is derived for sigma << 1,
A L1040-1065) and sigma = 0.5 (the sigma^2 scaling of the gradient part, JOURNAL entry 9); sharpness s = 5
(B L509-512).

Mode functions at t = 0 [JUDGEMENT]: paper A gives no state before N_b = 0 and its background is
kinetic-dominated there (eps1 = 2.0), so a Bunch-Davies start deep inside the horizon on its
own background does not exist for the box's modes.  We take the exact mode function of an
ultra-slow-roll stage (eps2 = 6, H constant, eps1 ~ a^-6), the form paper A uses for its
amplitude (A L1057-1059: R = H (1 + i k tau) e^{-i k tau}/sqrt(4 eps1 k^3)), with H and eps1
of the background at N_b = 2 (eps2 = 5.99992 there): in code units (a = H = 1 at t = 0,
tau = -1/(a H)) R_k(0) = A (1 - i k) e^{i k}/k^1.5, dR/dt(0) = A e^{i k} (3 - 3 i k - k^2)/k^1.5,
A = (H_u/M_Pl)/sqrt(4 eps1(0)), H_u/M_Pl = 5.7260e-6 (paper A's H* = 1e-5 at N_b = 0 scaled
by its background).  Normalisation of the code's mode file: the field is L^(-3/2) sum R alpha
e^{ik.x} (scalar_field.md section 7.3), R in units with H_u^(3/2) absorbed as in
usr/scripts/usr_reference.py L31.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import paperA as P  # noqa: E402

OUT = os.path.abspath(sys.argv[1])
os.makedirs(OUT, exist_ok=True)
CU = P.CodeUnits()
CU.background(8.0)
H0 = float(CU.hubble(CU.phi0, CU.pi0))
EPS1 = float(4 * np.pi * CU.pi0 ** 2 / H0 ** 2)
AMP = CU.H_u / np.sqrt(4.0 * EPS1)


def mode_rows(sigma, nmax2):
    rows = []
    for n2 in range(1, nmax2 + 1):
        # only shells that exist on the integer lattice
        found = False
        m = int(np.sqrt(n2)) + 1
        for a in range(0, m + 1):
            for b in range(0, m + 1):
                c2 = n2 - a * a - b * b
                if c2 >= 0 and int(round(np.sqrt(c2))) ** 2 == c2:
                    found = True
                    break
            if found:
                break
        if not found:
            continue
        k = sigma * np.sqrt(n2)
        r = AMP * (1 - 1j * k) * np.exp(1j * k) / k ** 1.5
        dr = AMP * np.exp(1j * k) * (3 - 3j * k - k * k) / k ** 1.5
        rows.append((n2, r, dr))
    return rows


def write_modes(path, sigma, nmax2):
    rows = mode_rows(sigma, nmax2)
    with open(path, "w") as fp:
        fp.write(f"# F11 paper A scenario (arXiv:2401.08530 L847, tuned background), sigma = {sigma}, nmax2 = {nmax2}\n")
        fp.write(f"# exact USR mode function at N_b = 2 (t = 0): H_u/M_Pl = {CU.H_u:.10e}, eps1(0) = {EPS1:.10e}, box 2 pi/sigma\n")
        fp.write("# n2  Re_R  Im_R  Re_dR/dtau  Im_dR/dtau\n")
        for n2, r, dr in rows:
            fp.write(f"{n2} {r.real:.17e} {r.imag:.17e} {dr.real:.17e} {dr.imag:.17e}\n")
    return len(rows)


DECK = """# F11 (Track E, future/f11): paper A's plateau + cubic (arXiv:2401.08530 L842, L847) on the release
# executable as a table potential, geodesic slicing, the sources of paper B (mukhanov_sasaki, level 0).
# Written by scripts/make_deck.py; COMPARE.md section 4 says what is compared. Units: G = c = 1, time unit
# 1/H(N_b = 2), a = 1 at t = 0 (N_b = 2), field flipped (phi_code = -phi_A/sqrt(8 pi)), box 2 pi/sigma.
# Variants on the command line: mesh and meshblock nx (32, 64), noise_nmax2 (64, 256) with its mode file,
# noise_mode_scale (linear test), time/cfl_number.

<comment>
problem   = F11 paper A scenario (plateau + cubic), sigma = {sigma}

<job>
basename  = pa
rng_seed  = 20261202

<mesh>
nghost    = 4
nx1       = 32
x1min     = 0.0
x1max     = {L:.15f}
ix1_bc    = periodic
ox1_bc    = periodic
nx2       = 32
x2min     = 0.0
x2max     = {L:.15f}
ix2_bc    = periodic
ox2_bc    = periodic
nx3       = 32
x3min     = 0.0
x3max     = {L:.15f}
ix3_bc    = periodic
ox3_bc    = periodic

<meshblock>
nx1       = 32
nx2       = 32
nx3       = 32

<time>
evolution  = dynamic
integrator = rk4
cfl_number = {cfl}
nlim       = -1
tlim       = 6.0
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
diss             = 0.0
hist_dcycle      = 1
con_dcycle       = 5
con_signed       = true
dump_dt          = 0.1
dump_vars        = phi Pi chi K alpha gxx gxy gxz gyy gyz gzz
noise            = mukhanov_sasaki
noise_nmax2      = 64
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

<output1>
file_type  = rst
dt         = 3.0
"""

info = dict(H_u=CU.H_u, phi0=CU.phi0, pi0=CU.pi0, phic=CU.phic, H0=H0, eps1_0=EPS1, amp=AMP,
            N_cross_A=CU.bgA["N_cross"])
tab = os.path.join(OUT, "paperA_table.txt")
info["table"] = CU.write_table(tab)
files = {}
for sig, tag in ((1.0, "s1"), (0.1, "s01"), (0.5, "s05")):
    for nmax2 in (64, 256, 1024):
        fn = os.path.join(OUT, f"modes_pa_{tag}_n{nmax2}.txt")
        files[fn] = write_modes(fn, sig, nmax2)
    L = 2 * np.pi / sig
    # time step about 0.049 (32 cells) for sigma = 1 at cfl 0.25; for sigma = 0.1 the same
    # step (window resolution, F9: lambda = s H dt <= 0.25) needs cfl 0.025
    cfl = {1.0: 0.25, 0.1: 0.025, 0.5: 0.25}[sig]
    deck = DECK.format(sigma=sig, L=L, cfl=cfl, table=tab, modes=os.path.join(OUT, f"modes_pa_{tag}_n64.txt"),
                       phi0=CU.phi0, pi0=CU.pi0)
    with open(os.path.join(OUT, f"pa_{tag}.athinput"), "w") as fp:
        fp.write(deck)
    if tag == "s1":
        # the dump settings proposed for the card entries (CARDS.md): cadence 0.2, lean dump (JOURNAL entry 13)
        with open(os.path.join(OUT, "pa_s1_lean.athinput"), "w") as fp:
            fp.write(deck.replace("dump_dt          = 0.1", "dump_dt          = 0.2").replace(
                "dump_vars        = phi Pi chi K alpha gxx gxy gxz gyy gyz gzz", "dump_vars        = phi Pi chi K"))
    if tag == "s01":
        # level-2 noise (local coefficients) needs noise_mode_eq in the deck: a fresh start refuses a
        # command-line key the deck does not hold (member P32N, JOURNAL entry 11)
        with open(os.path.join(OUT, "pa_s01_l2.athinput"), "w") as fp:
            fp.write(deck.replace("noise_level      = 0", "noise_level      = 2\nnoise_mode_eq    = mesh"))
info["mode_files"] = {os.path.basename(k): v for k, v in files.items()}
# background landmarks in code time (for the readers): t of N_b = 3, 4, 5, 6 is t = N_b - 2 within 1e-5
tl = np.linspace(0, 8, 801)
bg = CU.bg_at(tl)
info["landmarks"] = dict(t_cross_phic=float(np.interp(CU.phic, bg[0], tl)),
                         lna_at_t=[[float(t), float(v)] for t, v in zip(tl[::100], bg[2][::100])])
json.dump(info, open(os.path.join(OUT, "deck_info.json"), "w"), indent=1)
print(json.dumps(info, indent=1)[:2000])
