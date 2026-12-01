#!/usr/bin/env python3
"""Writes the tensor mode file of a test case of arXiv:2512.14649 in the units of the
code (python/nrpic/sf_tensor.py: Friedmann background in e-folds from the Bunch-Davies
time, spin-2 mode equation per shell from Bunch-Davies data at k/(aH) = kstart).

    python3 make_modes.py --out DIR [--cases quadratic,inflection] [--nmax2 64]
                          [--kstart 200] [--compare FILE_OF_TRACK_E ...]

Also: the dependence of the result on kstart (100, 200, 400), the exact de Sitter check
of the integrator, the ratio 4 |h|^2/|R|^2 against 16 eps1 at crossing, and, with
--compare, the difference to a mode file computed independently (Track E's)."""
import argparse
import os

import common
from common import inf, np, st


def de_sitter_check():
    """integrate the mode equation on an exact de Sitter background and compare with the
    closed form; returns the largest relative error of h over 8 e-folds"""
    class DS:
        n_star = 0.0

        def state(self, n):
            z = np.zeros_like(np.asarray(n, dtype=float))
            return dict(H=1.0e-5 + z, eps1=z, eps2=z)

        def a_h(self, n):
            return np.exp(n)*1.0e-5
    bg = DS()
    k = np.array([1.0, 8.0, 64.0])*1.0e-5
    n_out = np.linspace(0.0, 8.0, 33)
    h, d = st.mode_functions(bg, k, n_out, kstart=200.0)
    ex = st.de_sitter_mode(k[None, :], np.exp(n_out)[:, None], 1.0e-5)
    return float(np.max(np.abs(h - ex)/np.abs(ex)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--cases", default="quadratic,inflection")
    ap.add_argument("--nmax2", type=int, default=64)
    ap.add_argument("--kstart", type=float, default=200.0)
    ap.add_argument("--compare", nargs="*", default=[])
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    summ = {"de_sitter_max_rel_error": de_sitter_check(), "cases": {}}
    cmp_files = {os.path.basename(f): f for f in a.compare}
    for name in a.cases.split(","):
        model = inf.quadratic_model() if name == "quadratic" else inf.inflection_model()
        tag = "sr" if name == "quadratic" else "usr"
        c = st.code_modes(model, a.nmax2, kstart=a.kstart)
        bg = c["background"]
        hs = c["h_star_planck"]
        fname = os.path.join(a.out, f"{tag}_stochastic_tensor_modes.txt")
        st.write_mode_file(fname, c["n2"], c["h"], c["dh"],
                           header=f"{name} case, tensor mode functions h and dh/dtau, "
                                  f"code units (G = 1, time unit 1/H*), H*/Mpl = "
                                  f"{hs:.10e}, kstart = {a.kstart:g}")
        row = {"file": fname, "nshell": int(c["n2"].size), "h_star_planck": hs,
               "abs_h_first": float(abs(c["h"][0])),
               "sqrt2_Hstar_over_Mpl": float(np.sqrt(2.0)*hs)}
        # dependence on the start
        k = 2.0*np.pi*np.sqrt(c["n2"])/c["length"]
        for ks in (100.0, 400.0):
            c2 = st.code_modes(model, a.nmax2, kstart=ks, background=bg)
            row[f"max_rel_change_kstart_{ks:g}"] = float(
                np.max(np.abs(np.abs(c2["h"]) - np.abs(c["h"]))/np.abs(c["h"])))
        # tensor-to-scalar ratio of the frozen mode functions against slow roll: both
        # mode functions at the end of the run, eps1 at the crossing k = a H
        n_end = bg.n_star + model["dn_sim"]
        sel = np.unique(np.linspace(0, c["n2"].size - 1, 12).astype(int))
        kk = k[sel]*hs
        hh, _ = st.mode_functions(bg, kk, [bg.n_star, n_end], kstart=a.kstart)
        rr, _ = inf.mode_functions(bg, kk, [bg.n_star, n_end], kstart=a.kstart)
        from scipy.optimize import brentq
        ncross = np.array([brentq(lambda n: q/bg.a_h(n) - 1.0, 0.0, n_end) for q in kk])
        e1 = bg.state(ncross)["eps1"]
        ratio = 4.0*np.abs(hh[1])**2/np.abs(rr[1])**2
        row["ratio_shells_n2"] = c["n2"][sel]
        row["r_end"] = ratio
        row["r_over_16eps1_cross"] = ratio/(16.0*e1)
        row["P_t_end_over_2H2_pi2_cross"] = (
            (2.0*kk**3/np.pi**2)*np.abs(hh[1])**2/(2.0*bg.state(ncross)["H"]**2/np.pi**2))
        cf = cmp_files.get(f"modes_tensor_{tag}_n{a.nmax2}.txt")
        if cf:
            n2e, he, dhe = inf.read_mode_file(cf)
            assert np.array_equal(n2e, c["n2"])
            row["compare_file"] = cf
            # a mode function is defined up to a constant phase per shell (the
            # amplitude beta has a uniform phase): compare |h| and h'/h
            row["compare_max_rel_abs_h"] = float(np.max(np.abs(np.abs(he)/np.abs(c["h"])
                                                               - 1.0)))
            row["compare_max_rel_dh_over_h"] = float(np.max(
                np.abs((dhe/he)/(c["dh"]/c["h"]) - 1.0)))
            row["compare_phase_range_rad"] = [float(np.angle(he/c["h"]).min()),
                                              float(np.angle(he/c["h"]).max())]
        summ["cases"][name] = row
    common.dump_json(summ, os.path.join(a.out, "summary.json"))
    import json
    print(json.dumps(summ, indent=1, default=lambda o: o.tolist() if hasattr(o, "tolist")
                     else float(o)))


if __name__ == "__main__":
    main()
