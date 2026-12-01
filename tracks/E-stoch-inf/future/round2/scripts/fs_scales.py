#!/usr/bin/env python3
"""future/round2 (Track E): the amplitude of the FS deck's tensor slice, from the mode file alone.

For the slice window of F6 at each resolution (fs_setup.json, window_F6) and the box of the deck, the lattice sums
over the hemisphere H of wave vectors with |n|^2 <= nmax2 (the code's mode set) give
  <h_ij h_ij> = (8/L^3) sum_H |h_n W_n|^2,  sigma_+ = sqrt(<h_ij h_ij>/4)  (one polarisation; eps:eps = 2),
  R_gw = rho_gw/rho_b = (8/L^3) sum_H W_n^2 (|dh_n/dtau|^2 + k^2 |h_n|^2) / 24   (code units, H* = 1),
with h_n, dh_n/dtau the mode file's values at t* (code normalisation h H*^(3/2)). These are the numbers at
noise_tensor_scale = 1; both scale with its square (R_gw) and first power (sigma_+). The scale that puts the slice at
the published sigma_h = A x 1e-5 (arXiv:2412.19731 results.tex L314, L391) is A x 1e-5/sigma_+.
Usage: fs_scales.py <run dir of make_fs.py> <outdir>
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def lattice_sums(n2tab, h, dh, length, nmax2, sigma, sharp):
    nm = int(np.floor(np.sqrt(nmax2)))
    r = np.arange(-nm, nm + 1)
    nx, ny, nz = np.meshgrid(r, r, r, indexing="ij")
    n2 = (nx*nx + ny*ny + nz*nz).ravel()
    # hemisphere H: first nonzero component positive (a half of the nonzero vectors)
    hemi = (nz > 0) | ((nz == 0) & (ny > 0)) | ((nz == 0) & (ny == 0) & (nx > 0))
    sel = hemi.ravel() & (n2 >= 1) & (n2 <= nmax2)
    n2 = n2[sel]
    idx = np.searchsorted(n2tab, n2)
    assert np.all(n2tab[idx] == n2)
    k = 2.0*np.pi*np.sqrt(n2)/length
    w = 0.5*(1.0 + np.tanh(sharp*np.log(sigma/k)))
    hh = np.abs(h[idx])**2
    dd = np.abs(dh[idx])**2
    hij2 = 8.0/length**3*np.sum(hh*w*w)
    rgw = 8.0/length**3*np.sum(w*w*(dd + k*k*hh))/24.0
    # unwindowed super-horizon reference: P_t per ln k times ln range is not used; report the count
    return dict(nmodes=int(n2.size), hij2=float(hij2), sigma_plus=float(np.sqrt(hij2/4.0)), R_gw=float(rgw))


def main():
    rd, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    st = json.load(open(os.path.join(rd, "fs_setup.json")))
    d = np.loadtxt(os.path.join(rd, "modes_tensor_fs_n%d.txt" % st["nmax2_file"]))
    n2tab = d[:, 0].astype(int)
    h = d[:, 1] + 1j*d[:, 2]
    dh = d[:, 3] + 1j*d[:, 4]
    L = st["length_code"]
    res = {}
    for ncell in (32, 64, 128):
        w = st["window_F6"][str(ncell)]
        nmax2 = min((ncell//2)**2, st["nmax2_file"])
        r = lattice_sums(n2tab, h, dh, L, nmax2, w["noise_sigma"], w["noise_sharpness"])
        r.update(nmax2=nmax2, noise_sigma=w["noise_sigma"], noise_sharpness=w["noise_sharpness"])
        r["scale_A"] = {str(a): a*1.0e-5/r["sigma_plus"] for a in (1, 100, 1000)}
        res[str(ncell)] = r
    # F10 (kicks, window at horizon crossing): the super-horizon power the kicks inject, P_t per ln k
    res["P_t_star"] = st["P_T_star"]
    with open(os.path.join(out, "fs_scales.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print(json.dumps(res, indent=1))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle  # noqa: F401
    fig, ax = plt.subplots(figsize=(5.0, 3.4))
    n = np.sqrt(n2tab)
    k = 2.0*np.pi*n/L
    pt = 2.0*k**3*np.abs(h)**2/np.pi**2
    ax.loglog(n, pt, ".", ms=2, label=r"$P_t$ at $t_*$, scale 1")
    for ncell, c in ((32, "C1"), (64, "C2"), (128, "C3")):
        w = st["window_F6"][str(ncell)]
        ww = 0.5*(1.0 + np.tanh(w["noise_sharpness"]*np.log(w["noise_sigma"]/k)))
        ax.loglog(n, pt*ww*ww, "-", color=c, lw=0.8, label=r"F6 slice, $%d^3$" % ncell)
    ax.axhline(st["P_T_star"], ls="--", lw=0.8, color="0.4", label=r"$2H_*^2/(\pi^2M_{\rm Pl}^2)$")
    ax.set_xlabel(r"$|n|$")
    ax.set_ylabel(r"$P_t$ per $\ln k$")
    ax.set_title(r"$\sigma_+(128^3)$ = %.3g, $\rho_{\rm gw}/\rho$ = %.3g at scale 1"
                 % (res["128"]["sigma_plus"], res["128"]["R_gw"]), fontsize=8)
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(out, "fig_fs_scales.png"), dpi=150)


if __name__ == "__main__":
    main()
