#!/usr/bin/env python3
"""Check 1 of future/vacuum_slice_check (JOURNAL entry 1, C1a-C1d): the cause of the first-order
violation of the momentum constraint in Track E's large-NG F6 sign pairs, read with my own
constraint evaluation (adm_eval.py, order-6 stencils) from the dumps of
E-20261202-192634-7ccfca8 (largeNG_f6_{p,m}, amplitude 1) and E-20261202-194934-2e3d68e
(largeNG_f6_h_{p,m}, amplitude 1/2).

Per dump: M_i of both members; odd part (M_p - M_m)/2 (first and third order in the amplitude),
even part (M_p + M_m)/2; share of the odd part in the pair mean of sum M^2; rms of both parts and
their ratio between the amplitudes; shell power of the odd part (|n| bins) and the fraction above
|n| = 8 (k dx > pi/2 at 32 cells); per shell the ratio r(n) = sqrt(P[M_odd]/P[T_odd]) with T =
8 pi Pi D phi (the matter term of M, its largest first-order term)."""
import argparse
import glob
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import adm_eval as A  # noqa: E402
import figstyle  # noqa: E402

SCR = "/data/haiyangw/nrpic/scratch/E-stoch-inf"
PAIRS = {"1": (f"{SCR}/E-20261202-192634-7ccfca8/largeNG_f6_p", f"{SCR}/E-20261202-192634-7ccfca8/largeNG_f6_m"),
         "1/2": (f"{SCR}/E-20261202-194934-2e3d68e/largeNG_f6_h_p", f"{SCR}/E-20261202-194934-2e3d68e/largeNG_f6_h_m")}


def shell_power(fields, nbins):
    """Sum over components of |FFT|^2 per integer |n| bin; also per n^2."""
    n = fields[0].shape[0]
    f = np.fft.fftfreq(n, d=1.0/n)
    NX, NY, NZ = np.meshgrid(f, f, f, indexing="ij")
    n2 = (NX**2 + NY**2 + NZ**2).astype(np.int64)
    nb = np.rint(np.sqrt(n2)).astype(np.int64)
    P = sum(np.abs(np.fft.fftn(x)/x.size)**2 for x in fields)
    return np.bincount(nb.ravel(), weights=P.ravel(), minlength=nbins)[:nbins], P, n2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--figdir", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    for amp, (dp, dm) in PAIRS.items():
        fp = sorted(glob.glob(os.path.join(dp, "sigw.sf.*.dump")))
        fm = sorted(glob.glob(os.path.join(dm, "sigw.sf.*.dump")))
        rows = []
        for f1, f2 in zip(fp, fm):
            D1, D2 = A.read_dump(f1), A.read_dump(f2)
            n = D1["fields"]["phi"].shape[0]
            L = 3.910211222643392
            h = L/n
            zero = lambda phi: 0.0*phi          # noqa: E731  (V does not enter M)
            _, M1, P1 = A.dump_constraints(D1["fields"], h, zero, parts=True)
            _, M2, P2 = A.dump_constraints(D2["fields"], h, zero, parts=True)
            odd = [0.5*(M1[i] - M2[i]) for i in range(3)]
            even = [0.5*(M1[i] + M2[i]) for i in range(3)]
            T1 = [-P1["S8"][i] for i in range(3)]       # 8 pi Pi D phi
            T2 = [-P2["S8"][i] for i in range(3)]
            Todd = [0.5*(T1[i] - T2[i]) for i in range(3)]
            so = float(sum(np.sum(x**2) for x in odd))
            se = float(sum(np.sum(x**2) for x in even))
            nb = n//2 + 2
            Po, Pfull, n2f = shell_power(odd, nb)
            frac_strict = float(Pfull[n2f > 64].sum()/Pfull.sum())
            Pt, _, _ = shell_power(Todd, nb)
            Pe, _, _ = shell_power(even, nb)
            frac_hi = float(Po[9:].sum()/Po.sum())
            r = np.sqrt(Po/np.maximum(Pt, 1e-300))
            rows.append(dict(time=D1["time"], cycle=D1["cycle"], share_odd=so/(so + se),
                             rms_odd=float(np.sqrt(so/(3*odd[0].size))), rms_even=float(np.sqrt(se/(3*odd[0].size))),
                             rms_Todd=float(np.sqrt(sum(np.sum(x**2) for x in Todd)/(3*odd[0].size))),
                             max_odd=float(max(np.abs(x).max() for x in odd)),
                             max_Todd=float(max(np.abs(x).max() for x in Todd)),
                             frac_odd_above8=frac_hi, frac_odd_n2_gt64=frac_strict, shell_odd=Po.tolist(), shell_even=Pe.tolist(),
                             shell_Todd=Pt.tolist(), r_shell=r.tolist(),
                             r_max_le6=float(np.max(r[1:7])), r_max_le4=float(np.max(r[1:5])),
                             r_min_ge12=float(np.min(r[12:16]))))
            print(amp, f"t={D1['time']:.3f} share_odd={so/(so+se):.5f} rms_odd={rows[-1]['rms_odd']:.3e} "
                  f"rms_even={rows[-1]['rms_even']:.3e} odd/Todd={rows[-1]['rms_odd']/rows[-1]['rms_Todd']:.3e} "
                  f"frac>8={frac_hi:.5f} (n2>64: {frac_strict:.5f}) r(<=6)max={rows[-1]['r_max_le6']:.3e} r(>=12)min={rows[-1]['r_min_ge12']:.3e}",
                  flush=True)
        res[amp] = rows
    scal = []
    for r1, r2 in zip(res["1"], res["1/2"]):
        scal.append(dict(time=r1["time"], odd_ratio=r1["rms_odd"]/r2["rms_odd"], even_ratio=r1["rms_even"]/r2["rms_even"]))
        print(f"t={r1['time']:.3f} odd 1/(1/2) = {scal[-1]['odd_ratio']:.5f}  even = {scal[-1]['even_ratio']:.5f}")
    res["scaling"] = scal
    json.dump(res, open(os.path.join(a.out, "check1.json"), "w"), indent=1)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.2))
    ax = axs[0]
    for amp, mk in (("1", "o-"), ("1/2", "s--")):
        t = [r["time"] for r in res[amp]]
        ax.semilogy(t, [r["rms_odd"] for r in res[amp]], mk, label=f"odd, amp {amp}")
        ax.semilogy(t, [r["rms_even"] for r in res[amp]], mk, alpha=0.5, label=f"even, amp {amp}")
    ax.set_xlabel("t (code units)")
    ax.set_ylabel("rms of M_i part")
    ax.legend(frameon=False, fontsize=7)
    ax.set_title("odd and even parts of M")
    ax = axs[1]
    nb = len(res["1"][0]["shell_odd"])
    nn = np.arange(nb)
    for r in res["1"][1:]:
        ax.semilogy(nn[1:], np.array(r["shell_odd"])[1:], "-", label=f"t={r['time']:.2f}")
    ax.axvline(6, color="k", ls=":", lw=0.8)
    ax.axvline(8, color="k", ls="--", lw=0.8)
    ax.axvline(12, color="k", ls="-.", lw=0.8)
    ax.set_xlabel("shell |n|")
    ax.set_ylabel("power of odd M (amp 1)")
    ax.legend(frameon=False, fontsize=7)
    ax.set_title("where the first-order M lives")
    ax = axs[2]
    for r in res["1"][1:]:
        ax.semilogy(nn[1:], np.array(r["r_shell"])[1:], "-", label=f"t={r['time']:.2f}")
    ax.axvline(6, color="k", ls=":", lw=0.8)
    ax.axvline(8, color="k", ls="--", lw=0.8)
    ax.axhline(1e-2, color="gray", lw=0.6)
    ax.set_xlabel("shell |n|")
    ax.set_ylabel(r"$r(n)=\sqrt{P[M_{odd}]/P[8\pi\Pi D\phi]_{odd}}$")
    ax.set_title("band-limited reading")
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    for d in (a.figdir, a.out):
        fig.savefig(os.path.join(d, "fig_check1_cause.png"), dpi=150)


if __name__ == "__main__":
    main()
