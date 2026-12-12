#!/usr/bin/env python3
"""Probe of bench/JOURNAL.md entry 1.2 (run unregistered on the processor lane, 2026-12-11 18:45 CST): is the
high-k tail of the q = 1 zeta(r) real or the spline's? Kept here for provenance; the scratch copy was deleted."""
import sys, numpy as np
sys.path.insert(0, "/work/hdd/bfvt/hwang57/nrpic/wt/pbh-bench/tracks/orch/delta/pbh/collapse")
import qfamily as qf
from scipy.interpolate import CubicSpline
from scipy.integrate import solve_ivp
from scipy.special import spherical_jn
dm = 0.49774
t = qf.table(1.0, dm)
spl = CubicSpline(t["r"], t["zeta"])
# smooth route: zeta and r as functions of ln R by ODE, then FT in R with dr = r'(R) dR (no spline in r)
def rhs(l, y):
    s = np.exp(l); c = dm*s*s*np.exp(1 - s*s)
    return [-(1/np.sqrt(1 - 1.5*c) - 1)]
sol = solve_ivp(rhs, [np.log(8.0), -14], [0.0], rtol=1e-12, atol=1e-14, dense_output=True)
rm = float(t["R"][0]/t["r"][0]*0 + 1)  # placeholder
L = np.linspace(-14, np.log(8.0), 200001)
z = sol.sol(L)[0]; s = np.exp(L); rr = s*np.exp(-z)
rmv = np.interp(1.0, s, rr)       # zeta-coordinate radius of the maximum (R/R_m = 1)
r = rr/rmv
for k in (2.0, 5.0, 10.0, 15.0, 20.0, 25.0):
    # smooth: integrate zeta r^2 j0(k r) dr over ln R
    drdl = np.gradient(r, L)
    a = 4*np.pi*np.trapezoid(z*r*r*spherical_jn(0, k*r)*drdl, L)
    x = np.linspace(0, 8, 32001)
    b = 4*np.pi*np.trapezoid(spl(x)*x*x*spherical_jn(0, k*x), x)
    print("k=%5.1f  smooth %.6e  spline %.6e" % (k, a, b))
# check3d-style sampling: zeta on a line of 96 points over 9.2 r_m vs smooth
xs = np.arange(48)*9.2/96
print("max |spline - smooth| on the 96-mesh points:", np.max(np.abs(spl(xs) - np.interp(xs, r, z))))
