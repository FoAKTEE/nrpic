#!/usr/bin/env python3
"""Numerical check of the draw prefactor of arXiv:2502.06783 app. "Randomness with a power
spectrum" (main_V2PRD.tex lines 870-881), the method paper B (arXiv:2512.14649, PRD_v2.tex:486)
cites for its real-space draws.

A Gaussian random field with the dimensionless spectrum Delta(k) = k^3 |f_k|^2/(2 pi^2)
(paper B's captions) is drawn on an N^3 periodic lattice of side L as

    f(x) = A * IRFFTN{ f_k s_k },  s_k = N^{-3/2} RFFTN{white noise},

with IRFFTN unnormalised (RFFTN{IRFFTN} = N^3). Three prefactors:
    A_correct = (dk/2pi)^{3/2} = L^{-3/2}        (this package's derivation, JOURNAL entry 1)
    A_881     = (dk/sqrt(2pi))^{3/2}              (2502.06783 line 881, printed final line)
    A_880     = (dk/2pi)^3 (dk/2pi)^{-3/2} (2pi)^{3/2} = dk^{3/2}   (line 880 as written)

Measured: real-space variance against sigma^2 = (dk/2pi)^3 sum_k |f_k|^2 (the lattice form of
int d^3k/(2pi)^3 |f_k|^2), and the binned spectrum with two estimators:
    'fixed'      |f_k|^2_est = L^3 |N^{-3} RFFTN{f}|^2   (continuum definition, independent of A)
    'round-trip' |f_k|^2_est = |RFFTN{f}|^2 / (N^6 A^2)   (inverse of the generator with its A)

Writes results.json and a figure into the output directory. Standard numpy only.
"""
import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))


def prefactors(dk):
    tp = 2.0 * math.pi
    return {
        "correct": (dk / tp) ** 1.5,
        "881": (dk / math.sqrt(tp)) ** 1.5,
        "880": (dk / tp) ** 3 * (dk / tp) ** (-1.5) * tp ** 1.5,
    }


def kgrid(N, dk):
    kx = np.fft.fftfreq(N, d=1.0 / N) * dk
    kz = np.fft.rfftfreq(N, d=1.0 / N) * dk
    KX, KY, KZ = np.meshgrid(kx, kx, kz, indexing="ij")
    return np.sqrt(KX ** 2 + KY ** 2 + KZ ** 2)


def herm_weight(N):
    """Multiplicity of each rfft entry in the full lattice sum (1 on kz=0 and Nyquist planes, else 2)."""
    w = np.full(N // 2 + 1, 2.0)
    w[0] = 1.0
    if N % 2 == 0:
        w[-1] = 1.0
    return w[None, None, :]


def run(N, dk, delta0, seeds, kmax_frac=0.25):
    k = kgrid(N, dk)
    kmax = kmax_frac * N * dk
    mask = (k > 0) & (k <= kmax * (1 + 1e-12))
    fk2 = np.zeros_like(k)
    fk2[mask] = 2.0 * math.pi ** 2 * delta0 / k[mask] ** 3
    fk = np.sqrt(fk2)
    w = herm_weight(N)
    sigma2 = (dk / (2 * math.pi)) ** 3 * float(np.sum(w * fk2))
    L = 2 * math.pi / dk
    A = prefactors(dk)
    # bins: integer shells of |k|/dk
    shell = np.rint(k / dk).astype(int)
    nb = int(kmax / dk) + 1
    out = {"N": N, "dk": dk, "L": L, "delta0": delta0, "sigma2_target": sigma2,
           "prefactors": A, "draws": {}}
    for name, a in A.items():
        var = []
        spec_fixed = np.zeros(nb)
        spec_rt = np.zeros(nb)
        spec_ref = np.zeros(nb)
        cnt = np.zeros(nb)
        for s in seeds:
            rng = np.random.default_rng(1000 + s)
            white = rng.standard_normal((N, N, N))
            sk = np.fft.rfftn(white) / N ** 1.5
            # unnormalised IRFFTN = numpy irfftn * N^3
            f = a * np.fft.irfftn(fk * sk, s=(N, N, N), axes=(0, 1, 2)) * N ** 3
            var.append(float(np.mean(f ** 2) - np.mean(f) ** 2))
            F = np.fft.rfftn(f)
            est_fixed = L ** 3 * np.abs(F / N ** 3) ** 2
            est_rt = np.abs(F) ** 2 / (N ** 6 * a ** 2)
            for b in range(1, nb):
                sel = mask & (shell == b)
                ww = np.broadcast_to(w, k.shape)[sel]
                spec_fixed[b] += np.sum(ww * est_fixed[sel] / fk2[sel])
                spec_rt[b] += np.sum(ww * est_rt[sel] / fk2[sel])
                cnt[b] += np.sum(ww)
        var = np.array(var)
        good = cnt > 0
        out["draws"][name] = {
            "A": a, "A_over_correct": a / A["correct"],
            "var_over_target_mean": float(np.mean(var) / sigma2),
            "var_over_target_sem": float(np.std(var, ddof=1) / np.sqrt(len(var)) / sigma2),
            "rms_over_target": float(math.sqrt(np.mean(var) / sigma2)),
            "spec_fixed_over_input": (spec_fixed[good] / cnt[good]).tolist(),
            "spec_roundtrip_over_input": (spec_rt[good] / cnt[good]).tolist(),
            "bins": np.arange(nb)[good].tolist(),
        }
    return out


def figure(results, path):
    import matplotlib
    matplotlib.use("Agg")
    from nrpic import figstyle
    figstyle.use_style()
    import matplotlib.pyplot as plt
    PAL = figstyle.PAL
    fig = plt.figure(figsize=(8, 3.4))
    ax1 = fig.add_axes([0.08, 0.15, 0.38, 0.78])
    ax2 = fig.add_axes([0.58, 0.15, 0.38, 0.78])
    cols = {"correct": PAL["blue"], "881": PAL["red"], "880": PAL["yellow"]}
    labels = {"correct": r"$A=(dk/2\pi)^{3/2}$", "881": r"$A$ of line 881",
              "880": r"$A$ of line 880"}
    xs = []
    for i, r in enumerate(results):
        x = r["N"] * (1 + 0.15 * (r["dk"] != results[0]["dk"]))
        xs.append(x)
        for name, d in r["draws"].items():
            ax1.errorbar([x], [d["var_over_target_mean"]], yerr=[3 * d["var_over_target_sem"]],
                         fmt="o", color=cols[name], ms=5,
                         label=labels[name] if i == 0 else None)
    for val in (1.0, (2 * math.pi) ** 1.5, (2 * math.pi) ** 3):
        ax1.axhline(val, **figstyle.GUIDE)
    ax1.set_xscale("log")
    ax1.set_yscale("log")
    ax1.set_xlabel(r"$N$ (offset points: second box size)")
    ax1.set_ylabel(r"$\langle f^2\rangle/\sigma^2_{\rm target}$")
    ax1.legend(loc="center right", frameon=False)
    r = results[-1]
    for name, d in r["draws"].items():
        b = np.array(d["bins"])
        ax2.plot(b, d["spec_fixed_over_input"], color=cols[name], ls="-",
                 label=labels[name] + " fixed est.")
        ax2.plot(b, d["spec_roundtrip_over_input"], color=cols[name], ls=":",
                 label="round-trip est.")
    ax2.set_yscale("log")
    ax2.axhline(1.0, **figstyle.GUIDE)
    ax2.set_xlabel(r"$|k|/dk$ (N=%d)" % r["N"])
    ax2.set_ylabel(r"$\hat\Delta(k)/\Delta_{\rm input}(k)$")
    ax2.legend(loc="center right", frameon=False, fontsize=7, ncol=1)
    figstyle.save(fig, path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--seeds", type=int, default=8)
    args = ap.parse_args()
    os.makedirs(args.out, exist_ok=True)
    seeds = list(range(args.seeds))
    results = []
    for N, dk in ((32, 1.0e-3), (64, 1.0e-3), (128, 1.0e-3), (64, 0.37)):
        r = run(N, dk, 2.1e-9, seeds)
        results.append(r)
        for name, d in r["draws"].items():
            print("N=%3d dk=%.3g %-8s A/A_corr=%.4f var/target=%.4f +- %.4f  fixed-est mean=%.4f"
                  "  roundtrip mean=%.4f" % (N, dk, name, d["A_over_correct"],
                                             d["var_over_target_mean"], d["var_over_target_sem"],
                                             np.mean(d["spec_fixed_over_input"]),
                                             np.mean(d["spec_roundtrip_over_input"])))
    with open(os.path.join(args.out, "results.json"), "w") as fh:
        json.dump({"results": results, "two_pi_3_4": (2 * math.pi) ** 0.75,
                   "two_pi_3_2": (2 * math.pi) ** 1.5}, fh, indent=1)
    figure(results, os.path.join(args.out, "norm_check"))


if __name__ == "__main__":
    main()
