#!/usr/bin/env python3
"""Test U of tracks/core/JOURNAL-noise-tensor.md: python/nrpic/sf_tensor.py on analytic
fields, no run of the code.

    python3 t_unit.py OUTDIR

U1 identities of the polarisation tensors for every mode of nmax2 = 4096 on 256 cells
   (nghost 2, 3, 4 with the stencil vector, and the continuum vector);
U2 extraction: a synthetic transverse-traceless field (random amplitudes on the mode set
   of nmax2 = 64, 32^3 cells), a field without a TT part (scalar type, pure trace, vector
   type) and their sum: amplitudes recovered, remainders, the sum rule of tt_power and
   its spectra against the input.
Writes OUTDIR/summary.json and OUTDIR/fig_unit.{pdf,png}."""
import os
import sys

import common
from common import np, sf, st


def identities(nmax2, nroot):
    n, _ = sf.mode_set(nmax2)
    out = {"modes": int(n.shape[0])}
    for label, ng, proj in (("nghost2", 2, "stencil"), ("nghost3", 3, "stencil"),
                            ("nghost4", 4, "stencil"), ("continuum", 4, "continuum")):
        kap = st.wave_vector(n, nroot, ng, proj)
        ep, ec = st.polarisation(kap)
        kh = kap/np.linalg.norm(kap, axis=1)[:, None]
        e = {}
        e["symmetry"] = max(np.abs(ep - ep.transpose(0, 2, 1)).max(),
                            np.abs(ec - ec.transpose(0, 2, 1)).max())
        e["trace"] = max(np.abs(np.trace(ep, axis1=1, axis2=2)).max(),
                         np.abs(np.trace(ec, axis1=1, axis2=2)).max())
        e["transverse"] = max(np.abs(np.einsum("mij,mj->mi", ep, kh)).max(),
                              np.abs(np.einsum("mij,mj->mi", ec, kh)).max())
        e["norm"] = max(np.abs(np.einsum("mij,mij->m", ep, ep) - 2.0).max(),
                        np.abs(np.einsum("mij,mij->m", ec, ec) - 2.0).max(),
                        np.abs(np.einsum("mij,mij->m", ep, ec)).max())
        out[label] = {k: float(v) for k, v in e.items()}
    return out


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    summ = {"U1": identities(4096, 256)}

    nroot, nmax2, length = 32, 64, 2.0*np.pi
    n, n2 = sf.mode_set(nmax2)
    m = n.shape[0]
    g = np.random.default_rng(7)

    def cplx(*shape):
        return g.normal(size=shape) + 1j*g.normal(size=shape)
    amp = (n2.astype(float))**-0.75       # a spectrum falling as k^-3 in the power
    cp, cc = cplx(m)*amp, cplx(m)*amp
    tt = st.synthesise(cp, cc, n, nroot)
    r1 = st.tt_modes(tt, n)
    rms = np.sqrt((np.abs(cp)**2 + np.abs(cc)**2).mean())
    u2 = {"tt_amplitude_error": float(max(np.abs(r1["c_plus"] - cp).max(),
                                          np.abs(r1["c_cross"] - cc).max())/rms),
          "tt_rest_over_total": float(np.abs(r1["rest"]).sum()/r1["total"].sum())}
    # a field without a TT part
    kap = st.wave_vector(n, nroot)
    kh = kap/np.linalg.norm(kap, axis=1)[:, None]
    f, tr = cplx(m)*amp, cplx(m)*amp
    v = cplx(m, 3)*amp[:, None]
    v = v - kh*np.einsum("mj,mj->m", v, kh)[:, None]
    eye = np.eye(3)[None, :, :]
    s = f[:, None, None]*(eye/3.0 - kh[:, :, None]*kh[:, None, :]) + tr[:, None, None]*eye \
        + kh[:, :, None]*v[:, None, :] + v[:, :, None]*kh[:, None, :]
    non = np.stack([sf.synthesise(s[:, a, b], n, nroot) for a, b in st.PAIRS])
    r2 = st.tt_modes(non, n)
    u2["nontt_tt_over_total"] = float(r2["tt"].sum()/r2["total"].sum())
    mixed = tt + non
    r3 = st.tt_modes(mixed, n)
    u2["mixed_amplitude_error"] = float(max(np.abs(r3["c_plus"] - cp).max(),
                                            np.abs(r3["c_cross"] - cc).max())/rms)
    u2["mixed_rest_error"] = float(np.abs(r3["rest"] - r2["total"]).max()
                                   / r2["total"].max())
    pw = st.tt_power(mixed, length)
    w = np.array([1.0, 2.0, 2.0, 1.0, 2.0, 1.0])
    var = sum(w[c]*((mixed[c]**2).mean() - mixed[c].mean()**2) for c in range(6))
    u2["sum_rule_total"] = float(abs(pw["var_total"]/var - 1.0))
    u2["sum_rule_tt"] = float(abs(pw["var_tt"]
                                  / (4.0*(np.abs(cp)**2 + np.abs(cc)**2).sum()) - 1.0))
    # spectra against the input, shell by shell (both hemispheres hold the same power)
    sh = np.unique(n2)
    k = 2.0*np.pi*np.sqrt(sh)/length
    cnt = np.array([(n2 == q).sum() for q in sh])
    inp = np.array([(np.abs(cp[n2 == q])**2).sum() for q in sh])/cnt
    inp = k**3/(2.0*np.pi**2)*length**3*inp
    sel = np.isin(pw["n2"], sh)
    u2["spectrum_plus_error"] = float(np.abs(pw["plus"][sel]/inp - 1.0).max())
    summ["U2"] = u2
    lim = {"tt_amplitude_error": 1e-12, "tt_rest_over_total": 1e-24,
           "nontt_tt_over_total": 1e-24, "mixed_amplitude_error": 1e-12,
           "mixed_rest_error": 1e-12, "sum_rule_total": 1e-12, "sum_rule_tt": 1e-12,
           "spectrum_plus_error": 1e-12}
    summ["U2_held"] = {k_: bool(u2[k_] <= v_) for k_, v_ in lim.items()}
    summ["U1_held"] = bool(all(max(v_.values()) < 1e-14 for k_, v_ in summ["U1"].items()
                               if isinstance(v_, dict)))
    common.dump_json(summ, os.path.join(out, "summary.json"))

    fs = common.style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(fs.FULL_WIDTH, 3.2))
    q = np.sqrt(n2.astype(float))
    err = np.maximum(np.abs(r3["c_plus"] - cp), 1e-20)/np.abs(cp)
    ax[0].semilogy(q, err, ".", ms=2, color=fs.PAL["blue"], label="plus")
    err = np.maximum(np.abs(r3["c_cross"] - cc), 1e-20)/np.abs(cc)
    ax[0].semilogy(q, err, ".", ms=2, color=fs.PAL["red"], label="cross")
    ax[0].set_xlabel(r"$|n|$")
    ax[0].set_ylabel("relative error of the recovered amplitude")
    ax[0].legend()
    ax[1].loglog(pw["k"], pw["tt"], color=fs.PAL["blue"], label="TT part")
    ax[1].loglog(pw["k"], pw["rest"], color=fs.PAL["red"], label="remainder")
    ax[1].loglog(k, 4.0*inp, "k.", ms=3, label=r"input, $4\,\Delta_+$")
    ax[1].set_xlim(0.8, 9.0)
    ax[1].set_ylim(1e-3, 1e3)
    ax[1].set_xlabel(r"$k$")
    ax[1].set_ylabel(r"$\Delta(k)$ of the test field")
    ax[1].legend()
    fig.tight_layout()
    fs.save(fig, os.path.join(out, "fig_unit"))
    import json
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
