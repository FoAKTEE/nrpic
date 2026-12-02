#!/usr/bin/env python3
"""Sizing of a 128^3 paired production set (option on/off) from the 32^3 scouting set (JOURNAL.md entry 1, D8).

    sizing.py OUT --dn <dn_pairs.json of dn_read.py>

Effect at 128^3 (two translations, both assumptions, neither measured at 128^3):
  T1  the same fractional change of the state's coefficient: Delta a_zeta(128) = -(Delta a_R / a_R)_32 * a_R(128);
  T2  the same absolute Delta a_zeta as at 32^3 (the coefficient is amplitude-independent at second order).
Delta skew(zeta) = 6 sigma_lin(128) Delta a_zeta (the G3 decomposition, GATE_REVIEW R2).
Scatter per seed of Delta a_zeta at 128^3: S1 the 32^3 scatter (if the few lowest modes, kicked while eps is
largest, carry it: their number does not grow with the mesh); S2 the 32^3 scatter / 8 (if it falls with the number
of independent modes in the band, (32/8)^3 = 64 times more).
Seeds needed for s.e. = 0.1 |Delta|: n = (sd / (0.1 |Delta|))^2, at least 3. Card-hours: 0.06 a 128^3 member
without the option (g3/inputs/base00.list header; G3P-1), +7.5 per cent with it (measured here on processors at
32^3; core: 6-8 per cent at 32^3, 12 at 64^3; the card build is untimed), four members a seed (A: on and off on one
build) or two (B: on only, the off members taken from G3's 128 pairs, release card build core-v0.7).
Disk a member: 1.5 GB as G3 wrote it (two full dumps of 285 MB and two restart files; du of G3 member m126 of
E-20261128-112653-f7f60b8), 0.37 GB lean (no restart output, dump_vars = the 11 fields R^NR and zeta need, two dumps).
G3 numbers (locators in JOURNAL.md entry 0): a_zeta 6.647e-3, a_R 3.009e-4, sigma_lin 0.493987, skew(zeta) 0.019713
+- 7.4e-6 (128 pairs), reach of (T) on the state 0.0026.
"""
import argparse
import json
import os

import numpy as np

G3 = dict(a_zeta=6.647e-3, a_R=3.009e-4, sigma_lin=0.493987333145, skew=0.019712905519859027, skew_se=7.378239751755319e-06,
          reach_state=0.0026, var_excess=0.003027234232213738, var_excess_se=0.0006006880995519232)
CARD_OFF = 0.06
CARD_ON = 0.06 * 1.075


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("--dn", required=True)
    a = ap.parse_args()
    S = json.load(open(a.dn))
    D = S["dumps"][-1]
    da_z, sd_z = D["d_z_da"]["mean"], D["d_z_da"]["sd"]
    da_R, aR = D["d_R_da"]["mean"], D["f_R_a"]["mean"]
    rel_R = da_R / aR
    sl32 = D["sigma_lin"]["mean"]
    res = dict(n_seeds_32=S["n_seeds"], da_zeta_32=da_z, da_zeta_sd_32=sd_z, da_zeta_se_32=D["d_z_da"]["se"],
               da_R_rel_32=rel_R, sigma_lin_32=sl32, dskew_32=D["d_z_dskew"]["mean"], dskew_se_32=D["d_z_dskew"]["se"],
               rel_se_32=D["d_z_da"]["se"] / abs(da_z), cases={})
    for tname, da128 in (("T1", -rel_R * G3["a_R"]), ("T2", da_z)):
        dsk = 6.0 * G3["sigma_lin"] * da128
        for sname, sd128 in (("S1", sd_z), ("S2", sd_z / 8.0)):
            n = max(3, int(np.ceil((sd128 / (0.1 * abs(da128))) ** 2)))
            res["cases"][f"{tname}{sname}"] = dict(
                da_zeta_128=da128, dskew_128=dsk, dskew_over_skew=dsk / G3["skew"], dskew_over_reach=dsk / G3["reach_state"],
                dskew_over_g3_skew_se=dsk / G3["skew_se"], sd_da_128=sd128, n_seeds=n,
                card_h_A=n * 2 * (CARD_OFF + CARD_ON), card_h_B=n * 2 * CARD_ON,
                disk_GB_A_g3style=n * 4 * 1.5, disk_GB_A_lean=n * 4 * 2 * 11 * 8 * 128 ** 3 / 1e9)
    # the 32^3 set itself: seeds for a tenth
    res["n_seeds_32_for_tenth"] = max(3, int(np.ceil((sd_z / (0.1 * abs(da_z))) ** 2)))
    res["dvar_rel_32"] = D["d_z_dvar_rel"]["mean"]
    res["dvar_rel_se_32"] = D["d_z_dvar_rel"]["se"]
    res["dvar_over_V_excess"] = D["d_z_dvar_rel"]["mean"] / G3["var_excess"]
    os.makedirs(a.out, exist_ok=True)
    with open(os.path.join(a.out, "sizing.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
