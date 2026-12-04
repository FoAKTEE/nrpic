"""Check of test C2 (collapse/JOURNAL.md): the radiation-limit shock tube of dyn_grmhd against the exact
solution of the Riemann problem for p = e/3 (derived in collapse/README.md section 3.6):

  left rarefaction (left state at rest):   artanh v = (sqrt3/4) ln(p_L/p),  x/t = (v - c)/(1 - v c),  c = 1/sqrt3
  right shock into a state at rest:        v = sqrt3 (p - p_R) / sqrt((3 p_R + p)(3 p + p_R)),
                                           V_s^2 = (3 p + p_R) / (3 (3 p_R + p))

    python3 radtube_check.py OUT      (reads OUT/s<tracer>/tab/*.tab and OUT/sod/exit.txt; writes OUT/radtube.png)
"""
import glob
import math
import os
import sys

import numpy as np

C = 1.0 / math.sqrt(3.0)
PL, PR, T, X0 = 1.0, 0.1, 0.4, 0.5


def v_rar(p):
    return math.tanh(0.25 * math.sqrt(3.0) * math.log(PL / p))


def v_shock(p):
    return math.sqrt(3.0) * (p - PR) / math.sqrt((3 * PR + p) * (3 * p + PR))


def star():
    lo, hi = PR, PL
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if v_rar(mid) - v_shock(mid) > 0:
            lo = mid
        else:
            hi = mid
    p = 0.5 * (lo + hi)
    return p, v_rar(p), math.sqrt((3 * p + PR) / (3 * (3 * PR + p)))


def exact(x):
    """p and v (three-velocity) of the exact solution at time T."""
    ps, vs, Vs = star()
    xi = (x - X0) / T
    head, tail = -C, (vs - C) / (1 - vs * C)
    p = np.where(xi < head, PL, np.where(xi > Vs, PR, ps))
    v = np.where((xi < head) | (xi > Vs), 0.0, vs)
    fan = (xi >= head) & (xi <= tail)
    vf = (xi[fan] + C) / (1 + xi[fan] * C)          # inverse of xi = (v - c)/(1 - v c)
    v[fan] = vf
    p[fan] = PL * np.exp(-4.0 / math.sqrt(3.0) * np.arctanh(vf))
    return p, v, (ps, vs, Vs, X0 + head * T, X0 + tail * T, X0 + Vs * T)


def read_tab(d):
    f = sorted(glob.glob(os.path.join(d, "tab", "*.tab")))[-1]
    with open(f) as fh:
        head = [ln for ln in fh if ln.startswith("#")]
    cols = head[-1].replace("#", "").split()
    a = np.loadtxt(f)
    return {c: a[:, i] for i, c in enumerate(cols)}, cols, f


def main(out):
    ps, vs, Vs = star()
    print(f"exact: p* = {ps:.6f}  v* = {vs:.6f}  V_s = {Vs:.6f}  head x = {X0 - C*T:.4f}"
          f"  tail x = {X0 + (vs - C)/(1 - vs*C)*T:.4f}  shock x = {X0 + Vs*T:.4f}")
    for f in sorted(glob.glob(os.path.join(out, "*", "exit.txt"))):
        print(open(f).read().strip())
    res = {}
    for d in sorted(glob.glob(os.path.join(out, "s1e*"))):
        name = os.path.basename(d)
        try:
            dat, cols, f = read_tab(d)
        except Exception as exc:                     # a failed run is an outcome, not an error of the check
            print(f"{name}: no table ({exc})")
            continue
        x = dat[[c for c in cols if c.startswith("x1")][0]]
        ux = dat["velx"]
        pkey = "press" if "press" in cols else ("eint" if "eint" in cols else cols[-1])
        p = dat[pkey]
        v = ux / np.sqrt(1.0 + ux * ux)              # the table holds u^x = W v^x (uy = uz = 0)
        pe, ve, (ps, vs, Vs, xh, xt, xs) = exact(x)
        log = open(os.path.join(d, "log.txt")).read()
        nfail = sum(log.count(w) for w in ("C2P", "c2p", "nan", "NaN"))
        plat = (x > xt + 0.03) & (x < xs - 0.03)
        fan = (x > xh + 0.03) & (x < xt - 0.03)
        smooth = plat | fan | (x < xh - 0.03) | (x > xs + 0.03)
        r = dict(
            finite=bool(np.isfinite(p).all() and np.isfinite(v).all()),
            p_plat=float(p[plat].mean()), v_plat=float(v[plat].mean()),
            dp_plat=float(np.abs(p[plat] / ps - 1).max()), dv_plat=float(np.abs(v[plat] / vs - 1).max()),
            dp_fan=float(np.abs(p[fan] / pe[fan] - 1).max()), dv_fan=float(np.abs(v[fan] - ve[fan]).max()),
            inv_fan=float(np.abs(np.arctanh(v[fan]) - 0.25 * math.sqrt(3) * np.log(PL / p[fan])).max()),
            l1p=float(np.abs(p - pe).mean()), log_hits=nfail, pkey=pkey, n=len(x))
        # shock position: the cell where p crosses the mean of p* and p_R
        i = np.where(p > 0.5 * (ps + PR))[0].max()
        r["x_shock"] = float(x[i]); r["x_shock_exact"] = xs
        res[name] = (r, x, p, v, smooth)
        print(name, " ".join(f"{k}={r[k]:.6g}" if isinstance(r[k], float) else f"{k}={r[k]}" for k in r))
    names = list(res)
    if "s1e-4" in res:
        for other in names:
            if other == "s1e-4":
                continue
            _, x, p, v, sm = res[other]
            _, _, p0, v0, _ = res["s1e-4"]
            print(f"{other} against s1e-4: max |p/p0 - 1| (smooth parts) = {np.abs(p[sm]/p0[sm] - 1).max():.3e}"
                  f"   max |v - v0| = {np.abs(v[sm] - v0[sm]).max():.3e}")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(9, 3.4))
        xe = np.linspace(0, 1, 4001)
        pe, ve, _ = exact(xe)
        ax[0].plot(xe, pe, "k-", lw=0.8, label="exact, p = e/3")
        ax[1].plot(xe, ve, "k-", lw=0.8)
        for name in names:
            _, x, p, v, _ = res[name]
            ax[0].plot(x, p, ".", ms=2, label=f"tracer density {name[1:]}")
            ax[1].plot(x, v, ".", ms=2)
        ax[0].set_xlabel("x"); ax[0].set_ylabel("pressure"); ax[0].legend(fontsize=7)
        ax[1].set_xlabel("x"); ax[1].set_ylabel("velocity")
        fig.suptitle("dyn_grmhd, ideal gas gamma = 4/3 with tracer rest mass, t = 0.4, 400 cells", fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(out, "radtube.png"), dpi=150)
        print("figure:", os.path.join(out, "radtube.png"))
    except Exception as exc:
        print("no figure:", exc)


if __name__ == "__main__":
    main(sys.argv[1])
