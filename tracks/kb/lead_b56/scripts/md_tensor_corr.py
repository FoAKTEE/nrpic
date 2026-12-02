#!/usr/bin/env python3
"""kb lead batch 56, answer to Track B (request g3-r5-relativistic-correction-locator).

Size of the horizon-scale (relativistic) correction to the scalar-induced tensor amplitude in a
matter era, from the closed matter-era kernel of Kohri and Terada, arXiv:1804.08577v2
2ndOrderGW_rev.tex L406 (f_MD = 6/5, constant source) and L411:
    I_MD(x) = 6 (x^3 + 3 x cos x - 3 sin x) / (5 x^3),   x = k eta,
whose late-time (quasi-static, Newtonian-gauge) value is 6/5. The relative correction is
    delta(x) = I_MD/(6/5) - 1 = 3 (x cos x - sin x) / x^3,  envelope 3/x^2 (leading),
and in a matter era aH = 2/eta, so x = 2 k/(aH).

Track B's box (its request): L = 8 initial Hubble radii, a = (1 + t/2)^2 in code time with
a = 1 and aH = 1 at t = 0 (so eta = t + 2 = 2 sqrt(a)), modes k = n k_f, k_f = 2 pi/L,
n = 1..8, read at a = 16 to 66. Outputs: table.tsv, results.json, fig_md_corr.{png,pdf}.
"""
import argparse, json, math, os, sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "note", "scripts"))
import figstyle  # noqa: E402  (byte copy of harness/style/figstyle.py)
import matplotlib.pyplot as plt  # noqa: E402


def delta(x):
    return 3.0 * (x * np.cos(x) - np.sin(x)) / x**3


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    ap.add_argument("--L", type=float, default=8.0)
    o = ap.parse_args()
    os.makedirs(o.out, exist_ok=True)
    kf = 2 * math.pi / o.L
    rows, res = [], {"L": o.L, "k_f": kf, "rows": []}
    for n in range(1, 9):
        for a in (16.0, 25.0, 36.0, 49.0, 66.0):
            x = n * kf * 2 * math.sqrt(a)
            d = float(delta(x))
            env = 3.0 / x**2
            rows.append((n, a, x, n * kf * math.sqrt(a), d, env, 2 * env))
            res["rows"].append({"n": n, "a": a, "x": x, "k_over_aH": n * kf * math.sqrt(a),
                                "delta_amp": d, "envelope_amp": env, "envelope_power": 2 * env})
    with open(os.path.join(o.out, "table.tsv"), "w") as f:
        f.write("n\ta\tx=k*eta\tk/(aH)\tdelta_amp\tenvelope_amp_3/x^2\tenvelope_power_6/x^2\n")
        for r in rows:
            f.write("%d\t%.0f\t%.4f\t%.4f\t%.4e\t%.4e\t%.4e\n" % r)
    json.dump(res, open(os.path.join(o.out, "results.json"), "w"), indent=1)

    figstyle.use_style()
    fig, ax = plt.subplots(figsize=(4.2, 3.4))
    a = np.linspace(16, 66, 400)
    for n, c in zip((1, 2, 4, 8), ("C0", "C1", "C2", "C3")):
        x = n * kf * 2 * np.sqrt(a)
        ax.plot(a, np.abs(delta(x)), color=c, lw=1.0, label=f"$n={n}$, $|\\delta|$")
        ax.plot(a, 3 / x**2, color=c, lw=0.8, ls="--")
    ax.set_yscale("log")
    ax.set_xlabel("$a$")
    ax.set_ylabel("$|I_{\\rm MD}/I_\\infty - 1|$ (amplitude)")
    ax.legend(frameon=False, fontsize=7)
    ax.set_title("dashed: envelope $3/x^2$, $x = 2k/(aH)$", fontsize=8)
    fig.tight_layout()
    for ext in ("png", "pdf"):
        fig.savefig(os.path.join(o.out, f"fig_md_corr.{ext}"), dpi=160)
    for n in (1, 2, 8):
        sel = [r for r in res["rows"] if r["n"] == n and r["a"] in (16.0, 66.0)]
        print(n, [(r["a"], round(r["x"], 3), "%.3e" % r["envelope_amp"], "%.3e" % r["delta_amp"]) for r in sel])


if __name__ == "__main__":
    main()
