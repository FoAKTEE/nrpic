"""Tests and figure of the F9 references (srk_ref.py). Run as a registered analysis:

    python3 tracks/E-stoch-inf/future/plan/f9/test_srk_ref.py OUTDIR

Writes OUTDIR/f9_ref.json and OUTDIR/fig_f9_ref.{png,pdf}; exits 1 if a test fails (every test is
listed with its value in the json, failed or not). Predictions: JOURNAL entry 2 (F9-R1..R4).
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "scripts"))
import srk_ref as S  # noqa: E402


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    res = {"tests": []}

    def check(name, ok, value, want):
        res["tests"].append({"name": name, "pass": bool(ok), "value": value, "want": want})
        print(("PASS " if ok else "FAIL ") + name + f": {value} (want {want})", flush=True)

    # 1. order conditions
    oc = {}
    for nm in ("em", "rk4_held", "cg_printed", "cg_reversed", "rk4_sra"):
        oc[nm] = {k: float(v) for k, v in S.order_conditions(S.tableau(nm)).items()}
    res["order_conditions"] = oc
    C = [f"C{i}" for i in range(1, 10)]
    check("R1 rk4_sra meets C1-C9", all(abs(oc["rk4_sra"][c]) < 1e-14 for c in C),
          {c: oc["rk4_sra"][c] for c in C}, "all 0")
    check("R1 rk4_sra meets D3a-D4d", all(abs(oc["rk4_sra"][c]) < 1e-14 for c in oc["rk4_sra"] if c[0] == "D"),
          {c: oc["rk4_sra"][c] for c in oc["rk4_sra"] if c[0] == "D"}, "all 0")
    bad = [c for c in C if abs(oc["cg_printed"][c]) > 1e-14]
    check("R1 cg_printed fails exactly C7", bad == ["C7"], bad, "['C7']")
    check("R1 cg_reversed meets C1-C9", all(abs(oc["cg_reversed"][c]) < 1e-14 for c in C),
          {c: oc["cg_reversed"][c] for c in C}, "all 0")

    # 2. linear additive noise with time-dependent amplitude, exact reference
    lam, x0, T = 2.0, 1.0, 1.0
    b = lambda t: 0.5*(1 + 0.5*np.sin(2*np.pi*t))
    a = lambda t, x: -lam*x
    ref = S.linear_reference(lam, b, x0, T)
    lin = {}
    for nm in ("em", "rk4_held", "cg_printed", "cg_reversed", "rk4_sra"):
        e = S.strong_errors(nm, a, b, x0, T, npath=4000, nfine=2**12, levels=(2, 3, 4, 5, 6, 7), seed=11,
                            ref=ref)
        lin[nm] = {"h": [x[0] for x in e], "err": [x[1] for x in e], "order": S.fitted_order(e)}
    res["linear"] = lin
    check("R2 linear: em order in [0.8, 1.2]", 0.8 <= lin["em"]["order"] <= 1.2, lin["em"]["order"], "[0.8,1.2]")
    check("R2 linear: rk4_held order in [0.8, 1.2]", 0.8 <= lin["rk4_held"]["order"] <= 1.2,
          lin["rk4_held"]["order"], "[0.8,1.2]")
    check("R2 linear: cg_printed order <= 1.2", lin["cg_printed"]["order"] <= 1.2, lin["cg_printed"]["order"], "<=1.2")
    check("R2 linear: cg_reversed order >= 1.4", lin["cg_reversed"]["order"] >= 1.4, lin["cg_reversed"]["order"], ">=1.4")
    check("R2 linear: rk4_sra order >= 1.4", lin["rk4_sra"]["order"] >= 1.4, lin["rk4_sra"]["order"], ">=1.4")

    # 3. cubic drift, time-dependent drift and noise; reference rk4_sra on the fine grid
    a3 = lambda t, x: -x**3 + 0.5*np.sin(2*np.pi*t)
    cub = {}
    for nm in ("em", "cg_printed", "cg_reversed", "rk4_sra"):
        e = S.strong_errors(nm, a3, b, 0.5, T, npath=4000, nfine=2**12, levels=(2, 3, 4, 5, 6, 7), seed=12)
        cub[nm] = {"h": [x[0] for x in e], "err": [x[1] for x in e], "order": S.fitted_order(e)}
    res["cubic"] = cub
    check("R3 cubic: cg_printed order <= 1.2", cub["cg_printed"]["order"] <= 1.2, cub["cg_printed"]["order"], "<=1.2")
    check("R3 cubic: cg_reversed order >= 1.35", cub["cg_reversed"]["order"] >= 1.35, cub["cg_reversed"]["order"], ">=1.35")
    check("R3 cubic: rk4_sra order >= 1.35", cub["rk4_sra"]["order"] >= 1.35, cub["rk4_sra"]["order"], ">=1.35")

    # 4. deterministic window forcing (frozen draw), X = W R exactly
    t0, t1 = 0.0, math.pi
    nsteps = [64, 128, 256, 512, 1024]
    win = {}
    for s in (5.0, 20.0, 80.0, 320.0):
        P = S.WindowProblem(k=8.0, H=1.0, sigma=1.0, s=s)
        for mode in ("stage", "held"):
            errs = [P.error(t0, t1, n, mode) for n in nsteps]
            hs = [(t1 - t0)/n for n in nsteps]
            orders = [math.log2(errs[i]/errs[i + 1]) if errs[i + 1] > 0 else float("nan")
                      for i in range(len(errs) - 1)]
            win[f"s{int(s)}_{mode}"] = {"s": s, "h": hs, "lam": [s*h for h in hs], "err": errs, "orders": orders}
            print(f"window s={s} {mode}: err {['%.2e' % e for e in errs]} orders {['%.2f' % o for o in orders]}",
                  flush=True)
    res["window"] = win
    o = win["s5_stage"]["orders"]
    check("R4 window s=5 stage: order >= 3.6 in the last three pairs", min(o[1:]) >= 3.6, o, ">=3.6")
    o = win["s5_held"]["orders"]
    check("R4 window s=5 held: order in [1.6, 2.4] in the last two pairs", all(1.6 <= x <= 2.4 for x in o[2:]),
          o, "[1.6,2.4]")
    o = win["s320_stage"]["orders"]
    check("R4 window s=320 stage: no pair at order >= 3 with lambda(coarse) >= 2",
          all(x < 3 for x, lamc in zip(o, win["s320_stage"]["lam"]) if lamc >= 2), o, "<3 where lambda>=2")

    with open(os.path.join(outdir, "f9_ref.json"), "w") as fp:
        json.dump(res, fp, indent=1)

    # figure
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import figstyle
    figstyle.use_style()
    fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.3))
    cols = figstyle.series_colors(5)
    labels = {"em": "Euler-Maruyama", "rk4_held": "RK4, dW held", "cg_printed": "SRK as printed",
              "cg_reversed": r"SRK, $\beta_2$ reversed", "rk4_sra": "RK4-SRA (this spec)"}
    for ax, data, title in ((axs[0], lin, "(a) linear, exact reference"), (axs[1], cub, "(b) cubic drift")):
        for i, nm in enumerate(data):
            d = data[nm]
            ax.loglog(d["h"], d["err"], "o-", color=cols[i], ms=3,
                      label=f"{labels[nm]} ({d['order']:.2f})")
        h = np.array(lin["em"]["h"])
        ax.loglog(h, 0.3*h, "k:", lw=0.8)
        ax.loglog(h, 0.3*h**1.5, "k--", lw=0.8)
        ax.set_xlabel(r"step $h$")
        ax.set_ylabel("strong error at $T=1$")
        ax.set_title(title, fontsize=9)
        ax.legend(fontsize=6, frameon=False)
    ax = axs[2]
    for i, s in enumerate((5, 20, 80, 320)):
        for mode, ls in (("stage", "-"), ("held", "--")):
            d = win[f"s{s}_{mode}"]
            ax.loglog(d["lam"], d["err"], ls, marker="o", ms=3, color=cols[i],
                      label=f"s={s} {mode}" if mode == "stage" else None)
    lam = np.logspace(-2, 1.3, 20)
    ax.loglog(lam, 1e-3*lam**4, "k:", lw=0.8)
    ax.loglog(lam, 1e-3*lam**2, "k--", lw=0.8)
    ax.axvline(5*0.25*2*np.pi/256, color="0.5", lw=0.8)
    ax.text(5*0.25*2*np.pi/256*1.1, 1e-12, "paper B\n(256$^3$, s=5)", fontsize=6)
    ax.set_xlabel(r"$\lambda = s H h$")
    ax.set_ylabel(r"$|X - WR|/|WR|$ at $t=\pi$")
    ax.set_title("(c) window forcing: stage (solid), held (dashed)", fontsize=9)
    ax.legend(fontsize=6, frameon=False)
    fig.tight_layout()
    figstyle.save(fig, os.path.join(outdir, "fig_f9_ref"))
    nfail = sum(1 for t in res["tests"] if not t["pass"])
    print(f"{len(res['tests']) - nfail} of {len(res['tests'])} tests pass")
    return 1 if nfail else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
