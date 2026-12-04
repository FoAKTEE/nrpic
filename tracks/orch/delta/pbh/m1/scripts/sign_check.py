#!/usr/bin/env python3
"""I2: the sign (and the identity) of the screen twin's linear field against the mesh zeta_1 of a member, and
s of members from the mesh against the strata file (m1/JOURNAL.md entry 15, P-M1-14, P-M1-15).

    sign_check.py OUT sign  MEMBERDIR SEED            (correlations, all alignments)
    sign_check.py OUT s     STRATA_FULL_JSON SIGN SHIFT MEMBERDIR=SEED [MEMBERDIR=SEED ...]

zeta_1 = -(1/2) ln(chi/<chi>) - (H/Pi)(phi - <phi>) of the LAST dump (H = -<K>/3, Pi = <Pi>);
Cbar_l(x; r0) = inverse FFT of 4 j2(|n| r0) zeta_1(n) on the band |n|^2 <= 1024 (L = 2 pi)."""
import glob
import json
import os
import sys

import numpy as np
from scipy.special import spherical_jn

HERE = os.path.dirname(os.path.abspath(__file__))
PBH = os.path.normpath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(PBH, "screen"))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "..", "..", "..", "..", "python")))
from nrpic import scalar_field as sf  # noqa: E402

R0, SIGMA, NMAX2 = 0.7225, 0.105376, 1024
DECK = os.path.join(PBH, "m1", "inputs", "pbh_caseI_p1e-2_n128.athinput")
MODES = os.path.join(PBH, "screen", "inputs", "m1_p1e-2_n128_Nf.modes")


def zeta1(memberdir):
    dumps = sorted(glob.glob(os.path.join(memberdir, "pbh.sf.*.dump")))
    dd = sf.read_dump(dumps[-1])
    f = dd["fields"]
    hub, pi = -np.mean(f["K"])/3.0, np.mean(f["Pi"])
    z = -0.5*np.log(f["chi"]/np.mean(f["chi"])) - (hub/pi)*(f["phi"] - np.mean(f["phi"]))
    return z - z.mean(), float(dd["time"]), os.path.basename(dumps[-1])


def kgrid(n):
    k1 = np.fft.fftfreq(n, 1.0/n)
    return np.meshgrid(k1, k1, k1, indexing="ij")


def band(z, kern=None, shift=0.0, nmax2=NMAX2):
    """Band-limit to |n|^2 <= nmax2, multiply by kern(|n|), translate by `shift` cells along every axis
    (value at x + shift h)."""
    n = z.shape[0]
    kx, ky, kz = kgrid(n)
    k2 = kx*kx + ky*ky + kz*kz
    zk = np.fft.fftn(z)
    zk = np.where((k2 > 0) & (k2 <= nmax2), zk, 0.0)
    if kern is not None:
        zk = zk*kern(np.sqrt(k2))
    if shift:
        zk = zk*np.exp(2j*np.pi*shift*(kx + ky + kz)/n)
    return np.fft.ifftn(zk).real


def gbar(q):
    return 4.0*spherical_jn(2, q*R0)


def rho(a, b):
    return float(np.corrcoef(a.ravel(), b.ravel())[0, 1])


def do_sign(out, memberdir, seed):
    import screen as SC
    z, t, name = zeta1(memberdir)
    res = dict(member=memberdir, seed=seed, dump=name, time=t, sigma_zeta1=float(z.std()))
    S1 = SC.setup(DECK, mode_file=MODES, sign=-1.0, kernel="one")
    S2 = SC.setup(DECK, mode_file=MODES, sign=-1.0, kernel="gbar", r0=R0)
    tw = SC.nu_reference(seed, S1)*S1["sigma_y"]          # the twin's zeta (sign -1 included)
    tn = SC.nu_reference(seed, S2)                        # the twin's nu
    res.update(sigma_twin_zeta=float(tw.std()), sigma_y_one=S1["sigma_y"], sigma_y_gbar=S2["sigma_y"])
    zb = band(z)
    cb = band(z, gbar)/S2["sigma_y"]
    best = None
    table = []
    for order in ("xyz", "zyx"):
        a_z = zb if order == "xyz" else zb.transpose(2, 1, 0)
        a_c = cb if order == "xyz" else cb.transpose(2, 1, 0)
        a_lo = band(a_z, nmax2=64)
        for sh in (0.0, 0.5, -0.5):
            t_z = band(tw, shift=sh)
            t_c = band(tn, shift=sh)
            row = dict(order=order, twin_shift_cells=sh, rho_zeta=rho(a_z, t_z), rho_zeta_n_le_8=rho(a_lo, band(t_z, nmax2=64)),
                       rho_cbar=rho(a_c, t_c), slope_zeta=float(np.sum(a_z*t_z)/np.sum(t_z*t_z)),
                       s_mesh_plus=float(a_c.max()), s_mesh_minus=float((-a_c).max()),
                       s_twin_max=float(t_c.max()), s_twin_min=float((-t_c).max()),
                       cell_mesh_max=[int(v) for v in np.unravel_index(a_c.argmax(), a_c.shape)],
                       cell_twin_max=[int(v) for v in np.unravel_index(t_c.argmax(), t_c.shape)],
                       rms_diff_cbar=float(np.std(a_c - t_c)))
            table.append(row)
            print(row, flush=True)
            if best is None or abs(row["rho_zeta"]) > abs(best["rho_zeta"]):
                best = row
    res["alignments"] = table
    res["best"] = best
    res["sign_of_zeta_against_twin_with_sign_minus_1"] = "+" if best["rho_zeta"] > 0 else "-"
    res["screen_sign_minus_1_correct"] = bool(best["rho_zeta"] > 0.98)
    print("BEST", best)
    print("SCREEN SIGN -1 IS", "CORRECT" if best["rho_zeta"] > 0.98 else ("WRONG" if best["rho_zeta"] < -0.98 else "UNDECIDED"))
    json.dump(res, open(os.path.join(out, "sign_check.json"), "w"), indent=1)
    # figure: a slice of both fields and the scatter
    import figstyle as fs
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fs.use_style()
    a_z = zb if best["order"] == "xyz" else zb.transpose(2, 1, 0)
    t_z = band(tw, shift=best["twin_shift_cells"])
    k0 = int(np.unravel_index(np.abs(a_z).argmax(), a_z.shape)[2])
    fig, axs = plt.subplots(1, 3, figsize=(11.5, 3.6))
    fig.subplots_adjust(left=0.05, right=0.98, bottom=0.14, top=0.9, wspace=0.25)
    vm = float(np.abs(a_z[:, :, k0]).max())
    axs[0].imshow(a_z[:, :, k0].T, origin="lower", cmap="RdBu_r", vmin=-vm, vmax=vm)
    axs[0].set_title(r"mesh $\zeta_1$ (last dump), plane through its extremum", fontsize=8)
    axs[1].imshow(t_z[:, :, k0].T, origin="lower", cmap="RdBu_r", vmin=-vm, vmax=vm)
    axs[1].set_title("screen twin, sign $-1$, same plane", fontsize=8)
    sel = np.random.default_rng(0).choice(a_z.size, 20000, replace=False)
    axs[2].plot(t_z.ravel()[sel], a_z.ravel()[sel], ".", ms=1, color=fs.PAL["blue"], rasterized=True)
    lim = 1.05*float(np.abs(t_z).max())
    axs[2].plot([-lim, lim], [-lim, lim], **fs.THIN)
    axs[2].set_xlabel(r"twin $\zeta$ (sign $-1$)")
    axs[2].set_ylabel(r"mesh $\zeta_1$")
    axs[2].set_title(rf"$\rho$ = {best['rho_zeta']:+.4f}", fontsize=9)
    fs.save(fig, os.path.join(out, "fig_sign_check"))


def do_s(out, strata_json, sign, shift, members):
    j = json.load(open(strata_json))
    rec = {}
    for st in j["strata"]:
        for i, sd in enumerate(st["seeds"]):
            rec[int(sd)] = dict(stratum=st["stratum"], lo=st["lo"], hi=st["hi"], s_proxy=st["s"][i], s_full=st["s_full"][i],
                                cell=st["cell"][i])
    res = {}
    for arg in members:
        d, _, seed = arg.partition("=")
        seed = int(seed)
        z, t, name = zeta1(d)
        c = sign*band(z, gbar, shift=shift)/SIGMA
        i = np.unravel_index(c.argmax(), c.shape)
        r = dict(member=d, dump=name, time=t, s_mesh=float(c.max()), cell_mesh=[int(v) for v in i],
                 s_mesh_other_sign=float((-c).max()), sigma_zeta1=float(z.std()), record=rec.get(seed))
        if seed in rec:
            r["ratio"] = r["s_mesh"]/rec[seed]["s_full"]
        res[str(seed)] = r
        print(seed, r, flush=True)
    json.dump(res, open(os.path.join(out, "s_end_to_end.json"), "w"), indent=1)


def do_slice(out, strata_json, members):
    """Slice with every band mode in it (noise_sigma = 100, nlim = 0): zeta_1 of dump 0 against the twin field
    from the deck's mode file (R at N*), sign -1; and the twin's full s against the strata file."""
    import screen as SC
    j = json.load(open(strata_json))
    rec = {int(sd): (st["stratum"], st["s_full"][i], st["s"][i], st["cell"][i]) for st in j["strata"]
           for i, sd in enumerate(st["seeds"])}
    mf = os.path.join(PBH, "m1", "inputs", "p1e-2", "modes_caseI_p1e-2_n1024.txt")
    S1 = SC.setup(DECK, mode_file=mf, sign=-1.0, kernel="one")
    S2 = SC.setup(DECK, mode_file=MODES, sign=-1.0, kernel="gbar", r0=R0)
    res = {}
    for arg in members:
        d, _, seed = arg.partition("=")
        seed = int(seed)
        z, t, name = zeta1(d)
        zb = band(z)
        r = dict(member=d, dump=name, time=t, sigma_zeta1=float(zb.std()))
        tw = SC.nu_reference(seed, S1)*S1["sigma_y"]
        for sh in (0.5, 0.0, -0.5):
            tz = band(tw, shift=sh)
            r[f"rho_shift{sh:+.1f}"] = rho(zb, tz)
            r[f"slope_shift{sh:+.1f}"] = float(np.sum(zb*tz)/np.sum(tz*tz))
        r["sigma_twin"] = float(tw.std())
        nu = SC.nu_reference(seed, S2)
        r["s_full_twin_reference"] = float(nu.max())
        r["cell_twin"] = int(nu.argmax())
        if seed in rec:
            r["stratum"], r["s_full_file"], r["s_proxy_file"], r["cell_file"] = rec[seed]
            r["s_full_diff"] = r["s_full_twin_reference"] - r["s_full_file"]
        res[str(seed)] = r
        print(seed, r, flush=True)
    json.dump(res, open(os.path.join(out, "slice_check.json"), "w"), indent=1)


def do_terms(out, memberdir, seed):
    """Is the reader's sign convention right? (i) d<phi>/dt against <Pi> between the last two dumps (the
    reader assumes phi_dot = +Pi at unit lapse); (ii) the two terms of zeta_1 separately against the twin;
    (iii) chi against the volume: -(1/2) ln chi is the local ln a (chi = gamma^(-1/3))."""
    import screen as SC
    dumps = sorted(glob.glob(os.path.join(memberdir, "pbh.sf.*.dump")))
    d0, d1 = sf.read_dump(dumps[-2]), sf.read_dump(dumps[-1])
    f0, f1 = d0["fields"], d1["fields"]
    dt = d1["time"] - d0["time"]
    res = dict(member=memberdir, dphi_dt=float((f1["phi"].mean() - f0["phi"].mean())/dt),
               pi_mean=[float(f0["Pi"].mean()), float(f1["Pi"].mean())],
               dlnchi_dt=float((np.log(f1["chi"]).mean() - np.log(f0["chi"]).mean())/dt),
               k_mean=[float(f0["K"].mean()), float(f1["K"].mean())])
    f = f1
    hub, pi = -np.mean(f["K"])/3.0, np.mean(f["Pi"])
    t_chi = -0.5*np.log(f["chi"]/np.mean(f["chi"]))
    t_phi = -(hub/pi)*(f["phi"] - np.mean(f["phi"]))
    S1 = SC.setup(DECK, mode_file=MODES, sign=-1.0, kernel="one")
    tw = band(SC.nu_reference(seed, S1)*S1["sigma_y"], shift=0.5)
    res.update(sigma_chi_term=float(band(t_chi).std()), sigma_phi_term=float(band(t_phi).std()),
               rho_chi_term=rho(band(t_chi), tw), rho_phi_term=rho(band(t_phi), tw),
               rho_sum=rho(band(t_chi + t_phi), tw), rho_wrong_pi_sign=rho(band(t_chi - t_phi), tw),
               slope_wrong_pi_sign=float(np.sum(band(t_chi - t_phi)*tw)/np.sum(tw*tw)))
    print(res)
    json.dump(res, open(os.path.join(out, "sign_terms.json"), "w"), indent=1)


if __name__ == "__main__":
    out, what = sys.argv[1:3]
    os.makedirs(out, exist_ok=True)
    if what == "slice":
        do_slice(out, sys.argv[3], sys.argv[4:])
    elif what == "terms":
        do_terms(out, sys.argv[3], int(sys.argv[4]))
    elif what == "sign":
        do_sign(out, sys.argv[3], int(sys.argv[4]))
    else:
        do_s(out, sys.argv[3], float(sys.argv[4]), float(sys.argv[5]), sys.argv[6:])
