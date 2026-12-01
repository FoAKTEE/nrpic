#!/usr/bin/env python3
"""future/round2 (Track E): the set-up of the published lattice run of tensor modes through horizon crossing
(Florio and Shellard, arXiv:2412.19731, "FS") in the units of the code, for F6 (all tensor modes in the initial
slice, no later kicks) and F10 (the same box and background, tensor modes injected at horizon crossing).

FS parameters [VERIFIED by reading kb-data/raw/arxiv/2412.19731/v1/src]: V = m^2 phi^2/2 with m = 1e-4 m_pl,
phi_0 = 4 m_pl, slow-roll start 3 H0 phidot0 = -m^2 phi0 with H0 ~ 8.1934e-4 m_pl, phidot0 ~ -1.6273e-5 m_pl^2
(numerical-methods.tex L39-45); G = m_pl^-2 (intro.tex L51); horizon-crossing run L = 3000 m_pl^-1, N = 128,
window W = (1 - tanh(Delta_k (k - k*)))/2 with k* = 3/4 k_Nyq ~ 0.101 m_pl and Delta_k = L/30 = 100 m_pl^-1
(numerical-methods.tex L146-151, results.tex L150-155); 7 e-folds (results.tex L188-194).

Code units (python/nrpic/sf_inflation.py): G = 1 (so phi_code = phi/m_pl), time unit 1/H*. The background is
started one e-fold before t* on the slow-roll attractor and shot so that phi(N*) = -4 m_pl (the track's sign
convention: the field rolls towards positive phi; V is even, the tensor sector does not see the sign).

Writes into <outdir>: modes_fs_n<nmax2>.txt (scalar mode file; multiplied by noise_mode_scale = 0 in every run of
round 2, required by the code), modes_tensor_fs_n<nmax2>.txt, fs_setup.json (the numbers of the deck), and the
figure fig_fs_setup.png (tensor power at t* with the two windows).
Usage: make_fs.py <outdir> [nmax2]
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "..", "..", "..", "..", "..", "python")))
from nrpic import sf_inflation as inf   # noqa: E402
from nrpic import sf_tensor as sft      # noqa: E402

SQ8PI = np.sqrt(8.0*np.pi)


def fs_model(phi_star_mpl=-4.0, m_mpl=1.0e-4, dn_star=1.0, dn_sim=7.5):
    m = m_mpl*SQ8PI                  # reduced Planck units (Mpl = 1)
    lam = 0.5*m*m

    def v(x):
        return lam*x*x

    def dv(x):
        return 2.0*lam*x

    def attractor(phi):
        x = -dv(phi)/(3.0*v(phi))*3.0     # dphi/dN = -V'/(3H^2), H^2 = V/(3 - x^2/2): fixed point
        for _ in range(50):
            x = -dv(phi)/v(phi)*(1.0 - x*x/6.0)
        return x

    target = phi_star_mpl*SQ8PI
    from scipy.optimize import brentq

    def miss(phi0):
        mdl = dict(name="fs", kind="quadratic", lam=lam, m=m, v=v, dv=dv, phi0=phi0,
                   dphidn0=attractor(phi0), dn_star=dn_star, dn_sim=dn_sim)
        return inf.Background(mdl, n_end=dn_star + 0.01).state(dn_star)["phi"] - target

    x0 = attractor(target)
    phi0 = brentq(miss, target - 2.0*abs(x0)*dn_star, target, xtol=1e-14)
    return dict(name="fs", kind="quadratic", lam=lam, m=m, v=v, dv=dv, phi0=phi0,
                dphidn0=attractor(phi0), dn_star=dn_star, dn_sim=dn_sim), attractor(target)


def main():
    outdir = sys.argv[1]
    nmax2 = int(sys.argv[2]) if len(sys.argv) > 2 else 4096
    os.makedirs(outdir, exist_ok=True)
    model, x_sr = fs_model()
    bg = inf.Background(model)
    st = bg.state(bg.n_star)
    hs = st["H"]                              # H* in reduced Planck units
    hs_mpl = hs/SQ8PI                         # in m_pl
    length_code = 3000.0*hs_mpl               # L H*
    sigma_box = 2.0*np.pi/length_code
    case = inf.code_case(model, nmax2, sigma=sigma_box, kstart=200.0)
    tm = sft.code_modes(model, nmax2, sigma=sigma_box, kstart=200.0, background=bg)
    # time of N* + 7 in code units: t = int dN / (H/H*)
    nn = np.linspace(bg.n_star, bg.n_star + 7.0, 7001)
    hh = bg.state(nn)["H"]/hs
    tl = float(np.trapz(1.0/hh, nn))
    dk_code = 2.0*np.pi/length_code
    dk_phys = 2.0*np.pi/3000.0
    out = dict(
        source="arXiv:2412.19731 v1 numerical-methods.tex L39-45, L146-151; results.tex L150-155, L188-194",
        H_star_mpl=hs_mpl, H_star_reduced=hs, fs_H0_mpl=8.1934e-4,
        phidot_star_mpl2=float(st["dphidn"]*hs)/(SQ8PI*SQ8PI), fs_phidot0_mpl2=-1.6273e-5,
        eps1_star=float(st["eps1"]), eps2_star=float(st["eps2"]),
        x_slowroll_formula=x_sr, x_attractor=float(st["dphidn"]),
        mass_code=float(case["mass"]), phi0_code=float(case["phi0"]), pi0_code=float(case["pi0"]),
        length_code=length_code, sigma_box=sigma_box, dk_code=dk_code,
        tlim_7efolds=tl, nmax2_file=nmax2,
        window_F6={str(n): dict(noise_sigma=0.75*(n//2)*dk_code, noise_sharpness=100.0*0.75*(n//2)*dk_phys,
                                kstar_mpl=0.75*(n//2)*dk_phys) for n in (32, 64, 128, 256)},
        P_T_star=float(2.0*hs*hs/np.pi**2),
    )
    hdr = (f"FS set-up of future/round2 (Track E), arXiv:2412.19731: L = 3000 m_pl^-1, m = 1e-4 m_pl, "
           f"phi* = -4 m_pl\nH*/Mpl = {hs:.10e} (reduced; {hs_mpl:.10e} m_pl)  box L H* = {length_code:.12f}  "
           f"Bunch-Davies at k/(aH) = 200 or N* - 1")
    inf.write_mode_file(os.path.join(outdir, f"modes_fs_n{nmax2}.txt"), case["n2"], case["R"], case["dR"],
                        header="scalar " + hdr)
    sft.write_mode_file(os.path.join(outdir, f"modes_tensor_fs_n{nmax2}.txt"), tm["n2"], tm["h"], tm["dh"],
                        header="tensor (one polarisation, eps:eps = 2) " + hdr)
    with open(os.path.join(outdir, "fs_setup.json"), "w") as fp:
        json.dump(out, fp, indent=1)
    # figure: tensor power per shell at t* (P_t = 2 k^3 |h|^2 / pi^2 in units of H*^... code) with the windows
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle
    figstyle.use() if hasattr(figstyle, "use") else None
    n = np.sqrt(tm["n2"])
    k = n*dk_code
    # P_t = 2 k^3 |h_k|^2/pi^2 = 2 k_code^3 |h_code|^2/pi^2 (h_code = h_k H*^(3/2), k_code = k/H*). Corrected
    # 2026-12-01 14:33: the first run (E-20261201-222015-dac98ab) divided by H* once more (y axis 1/H* = 244 too high).
    pt = 2.0*k**3*np.abs(tm["h"])**2/np.pi**2
    fig, ax = plt.subplots(figsize=(5.0, 3.6))
    ax.loglog(n, pt, ".", ms=2, label=r"$P_t(k)$ at $t_*$ (mode file)")
    ax.axhline(2.0*hs*hs/np.pi**2, ls="--", lw=0.8, label=r"$2H_*^2/(\pi^2 M_{\rm Pl}^2)$")
    w6 = out["window_F6"]["128"]
    x = w6["noise_sharpness"]*np.log(w6["noise_sigma"]/k)
    ax.loglog(n, pt*(0.5*(1+np.tanh(x)))**2, lw=0.8, label="F6 slice window (128$^3$)")
    ax.axvline(48, color="0.5", lw=0.6)
    ax.set_xlabel(r"$|n|$ (box modes)")
    ax.set_ylabel(r"tensor power")
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, "fig_fs_setup.png"), dpi=150)
    print(json.dumps({k_: v_ for k_, v_ in out.items() if k_ != "window_F6"}, indent=1))
    print(json.dumps(out["window_F6"], indent=1))


if __name__ == "__main__":
    main()
