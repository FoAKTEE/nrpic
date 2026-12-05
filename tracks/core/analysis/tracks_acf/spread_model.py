#!/usr/bin/env python3
"""One-dimensional model of the spread of a capped cloud onto finer leaf cells (item 14
of tracks/core/NEXT_SOURCE.md; design check of JOURNAL-tracks-acf.md entry 1).

A periodic line of n_lat lattice cells of the cap's spacing h = 1, each divided into r
leaf cells.  Particles of equal mass sit on a lattice of k per lattice cell displaced by a
smooth field xi(q) (a single peak, per-axis compression eps at the centre), so the exact
density is rho(x) = 1/(1 + xi'(q)).  The deposit per leaf cell is computed three ways for
the clouds of two, three and four cells (assignment functions of degree 1, 2, 3):

  uniform   today's rule: the lattice weight W(x_i - x_p) spread evenly over the r leaf
            cells of lattice cell i;
  shape     the candidate: the integral of the cloud SHAPE S (degree nb - 2, W = S * top
            hat) over each leaf cell;
  assign    for comparison: the integral of the assignment function W itself over each
            leaf cell (the shape one degree higher; not conservative per lattice cell).

Reported per variant: the largest relative jump between the two leaf cells either side
of a lattice face, the largest jump between neighbouring leaf cells anywhere, the largest
and the rms deviation from the leaf-cell average of the exact density, the lattice-cell
sums against those of `uniform`, and the total against the particle sum.

Usage: spread_model.py OUTDIR
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "..", "..", "python"))
from nrpic import figstyle as fs  # noqa: E402

N_LAT, R = 32, 16          # lattice cells of the cap, leaf cells per lattice cell
EPS, WIDTH = 0.116, 2.0    # compression at the centre (1.45^(1/3) = 1/(1 - 0.116)), width


def cdf(deg, t):
    """integral from -inf to t of the centred B-spline of degree deg and unit knot
    spacing (deg 0: top hat of width 1; 1: tent of half-width 1; 2: quadratic of width
    3; 3: cubic of width 4)"""
    t = np.asarray(t, dtype=float)
    if deg == 0:
        return np.clip(t + 0.5, 0.0, 1.0)
    if deg == 1:
        f = np.where(t < 0, 0.5*(1 + t)**2, 1 - 0.5*(1 - t)**2)
        return np.where(t <= -1, 0.0, np.where(t >= 1, 1.0, f))
    if deg == 2:
        f = np.where(t < -0.5, (1.5 + t)**3/6,
                     np.where(t <= 0.5, 0.5 + 0.75*t - t**3/3, 1 - (1.5 - t)**3/6))
        return np.where(t <= -1.5, 0.0, np.where(t >= 1.5, 1.0, f))
    if deg == 3:
        a = np.abs(t)
        # cubic B-spline: (4 - 6 a^2 + 3 a^3)/6 for a < 1, (2 - a)^3/6 for 1 <= a < 2
        inner = 0.5 + (4*a - 2*a**3 + 0.75*a**4)/6          # int_0^a plus one half
        outer = 1 - (2 - a)**4/24
        g = np.where(a < 1, inner, np.where(a < 2, outer, 1.0))
        return np.where(t >= 0, g, 1 - g)
    raise ValueError(deg)


def particles(k):
    """positions of k particles per lattice cell on a displaced lattice, and the exact
    density (per unit length, mean one) as a function of position"""
    n = N_LAT*k
    q = (np.arange(n) + 0.5)/k
    L = float(N_LAT)
    c = 0.5*L

    def xi(qq):          # periodic image of a single peak: xi' = -eps exp(-d^2/2w^2)
        from math import erf
        d = qq - c
        return np.array([-EPS*WIDTH*np.sqrt(np.pi/2)*erf(v/(np.sqrt(2)*WIDTH))
                         for v in d])

    def dxi(qq):
        d = qq - c
        return -EPS*np.exp(-0.5*(d/WIDTH)**2)
    x = q + xi(q)
    # fine Lagrangian sampling for the exact leaf-cell averages
    qf = (np.arange(N_LAT*R*64) + 0.5)/(R*64)
    xf = qf + xi(qf)
    edges = np.arange(N_LAT*R + 1)/R
    exact, _ = np.histogram(xf, bins=edges)
    exact = exact/64.0                      # mass per leaf cell in units of 1/R
    return x, np.full(n, 1.0/k), exact


def deposit(x, m, nb, mode):
    """mass per leaf cell (length N_LAT*R); periodic"""
    nl = N_LAT*R
    out = np.zeros(nl)
    lat = np.zeros(N_LAT)
    for xp, mp in zip(x, m):
        if mode == "assign":
            deg, half = nb - 1, 0.5*nb
        else:
            deg, half = nb - 2, 0.5*(nb - 1)
        # lattice weights of today's deposit (degree nb - 1 assignment function)
        i0 = int(np.floor(xp - 0.5*nb))
        for i in range(i0, i0 + nb + 2):
            w = float(cdf(nb - 2, i + 1 - xp) - cdf(nb - 2, i - xp))
            if w != 0.0:
                lat[i % N_LAT] += mp*w
                if mode == "uniform":
                    out[(i % N_LAT)*R:(i % N_LAT)*R + R] += mp*w/R
        if mode == "uniform":
            continue
        s0 = int(np.floor((xp - half)*R)) - 1
        s1 = int(np.ceil((xp + half)*R)) + 1
        e = np.arange(s0, s1 + 1)/R
        f = cdf(deg, e - xp)
        np.add.at(out, np.arange(s0, s1) % nl, mp*(f[1:] - f[:-1]))
    return out*R, lat           # density per unit length, lattice-cell masses


WIN = 8        # lattice cells either side of the peak that the measures use (the
#                displacement is not periodic: the seam at the ends of the line is left out)


def measures(rho, exact, lat_u, lat):
    lo, hi = (N_LAT//2 - WIN)*R, (N_LAT//2 + WIN)*R
    jump = np.abs(np.roll(rho, -1) - rho)/(0.5*(np.roll(rho, -1) + rho))
    face = jump[R - 1::R][N_LAT//2 - WIN:N_LAT//2 + WIN]   # leaf R-1 of a cell against leaf 0
    cells = rho.reshape(N_LAT, R).mean(axis=1)
    cw = slice(N_LAT//2 - WIN, N_LAT//2 + WIN)
    dev = rho[lo:hi]/exact[lo:hi] - 1.0
    return {"max_jump_at_lattice_face": float(face.max()),
            "max_jump_anywhere": float(jump[lo:hi].max()),
            "max_dev_from_exact": float(np.max(np.abs(dev))),
            "rms_dev_from_exact": float(np.sqrt(np.mean(dev**2))),
            "max_lattice_sum_minus_uniform": float(np.max(np.abs(cells[cw] - lat_u[cw]))),
            "total_minus_particles": float(rho.sum()/R - N_LAT),
            "min": float(rho[lo:hi].min())}


def main():
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    res = {"n_lat": N_LAT, "r": R, "eps": EPS, "width": WIDTH, "cases": {}}
    lines = {}
    for k in (1, 2):
        x, m, exact = particles(k)
        for nb, name in ((2, "cic"), (3, "tsc"), (4, "pcs")):
            rho_u, lat_u = deposit(x, m, nb, "uniform")
            for mode in ("uniform", "shape", "assign"):
                rho, _ = deposit(x, m, nb, mode)
                key = "k%d_%s_%s" % (k, name, mode)
                res["cases"][key] = measures(rho, exact, lat_u, lat_u)
                res["cases"][key]["total_minus_particles"] = float(
                    rho.sum()/R - m.sum())
                lines[key] = rho
        lines["k%d_exact" % k] = exact
    with open(os.path.join(out, "summary.json"), "w") as fp:
        json.dump(res, fp, indent=1)
    print("%-22s %9s %9s %9s %9s %9s" % ("case", "face", "any", "maxdev", "rmsdev",
                                        "latsum"))
    for key, v in res["cases"].items():
        print("%-22s %9.2e %9.2e %9.2e %9.2e %9.1e" % (
            key, v["max_jump_at_lattice_face"], v["max_jump_anywhere"],
            v["max_dev_from_exact"], v["rms_dev_from_exact"],
            v["max_lattice_sum_minus_uniform"]))

    fs.use_style()
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(2, 3, figsize=(fs.FULL_WIDTH, 4.6), sharex=True, sharey="row")
    xc = (np.arange(N_LAT*R) + 0.5)/R - 0.5*N_LAT
    sel = np.abs(xc) < 4.0
    for r_, k in enumerate((1, 2)):
        for c_, name in enumerate(("cic", "tsc", "pcs")):
            a = ax[r_, c_]
            a.plot(xc[sel], lines["k%d_exact" % k][sel], color="k", ls="--", lw=1.0,
                   label="exact")
            a.plot(xc[sel], lines["k%d_%s_uniform" % (k, name)][sel],
                   color=fs.PAL["blue"], lw=1.0, label="uniform (today)")
            a.plot(xc[sel], lines["k%d_%s_shape" % (k, name)][sel],
                   color=fs.PAL["red"], lw=1.0, label="shape")
            a.plot(xc[sel], lines["k%d_%s_assign" % (k, name)][sel],
                   color=fs.PAL["green"], lw=0.8, label="assignment function")
            for f in range(-4, 5):
                a.axvline(f, color="0.6", lw=0.4, ls=":")
            a.set_title("%s, %d per lattice cell" % (name.upper(), k), fontsize=9)
            if r_ == 1:
                a.set_xlabel("x (lattice cells of the cap)")
            if c_ == 0:
                a.set_ylabel("density per leaf cell")
            a.set_ylim(0.9, 1.45)
    ax[0, 0].legend(fontsize=6, loc="upper left")
    fig.subplots_adjust(left=0.08, right=0.99, bottom=0.1, top=0.94, wspace=0.05,
                        hspace=0.18)
    fs.save(fig, os.path.join(out, "fig_spread_model"))


if __name__ == "__main__":
    main()
