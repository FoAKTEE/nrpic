"""Debug checks of crit_lib (not a registered result): analytic Gaussian bump on a lattice."""
import sys, os, time
import numpy as np
from scipy import integrate
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crit_lib as cl

n = 96
h = cl.TWO_PI / n
mu, s = 0.9, 0.42
cen = np.array([40.3, 51.7, 44.25])
ax = np.arange(n)
d = [((ax - cen[k] + 0.5 * n) % n - 0.5 * n) * h for k in range(3)]
r2 = d[0][:, None, None] ** 2 + d[1][None, :, None] ** 2 + d[2][None, None, :] ** 2
z = mu * np.exp(-0.5 * r2 / s ** 2)
fld = cl.Field(z - z.mean())
# analytic
zb = lambda r: mu * np.exp(-0.5 * r * r / s ** 2)
uu = lambda r: -mu * r * r / s ** 2 * np.exp(-0.5 * r * r / s ** 2)
clf = lambda r: -(4 / 3) * uu(r)
cbl = lambda r: 3 / r ** 3 * integrate.quad(lambda t: clf(t) * t * t, 0, r, epsabs=1e-13, epsrel=1e-13)[0]
C = lambda r: (2 / 3) * (1 - (1 + uu(r)) ** 2)
R = lambda r: r * np.exp(zb(r))
dR = lambda r: np.exp(zb(r)) * (1 + uu(r))
ar = lambda r: 3 / R(r) ** 3 * integrate.quad(lambda t: C(t) * R(t) ** 2 * dR(t), 0, r, epsabs=1e-13, epsrel=1e-13)[0]
# maximum of Cbar_l over r for the analytic bump
from scipy.optimize import minimize_scalar
rb = minimize_scalar(lambda r: -cbl(r), bounds=(0.3 * s, 4 * s), method="bounded", options=dict(xatol=1e-12)).x
t0 = time.time()
lad = rb * 1.07 * 1.1 ** np.arange(-4, 5)
val, idx, j = fld.global_start(lad)
pk = fld.maximise(np.array(idx, float), lad[j])
print("start", idx, j, val, "newton", pk, "time", time.time() - t0)
print("centre error (cells)", pk["x"] - cen, "r error", pk["r"] / rb - 1, "value error", pk["value"] - cbl(rb))
mm, ss = fld.shell_sums(pk["x"])
rr = np.linspace(0, 1.6 * pk["r"], 9)[1:]
p = cl.profile(mm, ss, rr)
zoff = z.mean()
print("max |zbar - exact|", np.abs(p["zbar"] + zoff - zb(rr)).max(), " |cl|", np.abs(p["cl"] - clf(rr)).max(),
      " |cbl|", np.abs(p["cbl"] - np.array([cbl(x) for x in rr])).max())
eps = 1e-5
dnum = (clf(rr + eps) - clf(rr - eps)) / (2 * eps)
d2num = (clf(rr + eps) - 2 * clf(rr) + clf(rr - eps)) / eps ** 2
print("max |dcl|", np.abs(p["dcl"] - dnum).max(), " |d2cl|", np.abs(p["d2cl"] - d2num).max())
a = cl.analyse_profile(mm, ss, pk["r"], h=fld.h)
print("A_rbar", a["A_rbar"], "exact", ar(pk["r"]), " A_rsh", a["A_rsh"], "exact", ar(a["rsh"]), "rsh", a["rsh"],
      "exact sqrt2 s", np.sqrt(2) * s, "clm", a["clm"], "exact", clf(np.sqrt(2) * s))
print("qlin", a["qlin"], "exact", -2 * s * s * d2num.mean() * 0 + (-(np.sqrt(2) * s) ** 2 * ((clf(np.sqrt(2) * s + eps) - 2 * clf(np.sqrt(2) * s) + clf(np.sqrt(2) * s - eps)) / eps ** 2) / (4 * clf(np.sqrt(2) * s))))
# scaled family
for lam in (0.6, 1.0, 1.3):
    zb2 = lambda r: lam * zb(r)
    u2 = lambda r: lam * uu(r)
    C2 = lambda r: (2 / 3) * (1 - (1 + u2(r)) ** 2)
    R2 = lambda r: r * np.exp(zb2(r))
    ex = 3 / R2(pk["r"]) ** 3 * integrate.quad(lambda t: C2(t) * R2(t) ** 2 * np.exp(zb2(t)) * (1 + u2(t)), 0, pk["r"], epsabs=1e-13, epsrel=1e-13)[0]
    rg = pk["r"] * np.arange(481) / 480
    pp = cl.profile(mm, ss, rg)
    print("lam", lam, "areal", cl.areal_cum(rg, pp["zbar"], pp["u"], lam)[-1], "exact", ex, "type II at", cl.CL2 / a["clm"])
print("lamA_bar", a["lamA_bar_0.4"], a["crossA_bar_0.4"], "gmax", a["gmax_bar"], a["lam_gmax_bar"], "lamB", a["lamB"], a["q_at_lamB"])
print("delta_c", [round(cl.delta_c(q), 6) for q in (1e-3, 0.5, 1, 3, 6, 20, 1e3)], "q=1 expected 0.4/0.8177=", 0.4 / 0.8177)
# real-space route
rg = pk["r"] * np.arange(121) / 120
zs = cl.sphere_profile(z - z.mean(), pk["x"], rg, fld.h)
ars, us = cl.areal_from_samples(rg, zs)
print("sphere route: max |zbar - exact|", np.abs(zs + zoff - zb(rg)).max(), "areal", ars[-1], "exact", ar(pk["r"]))
# fixed-r maximisation
p0 = fld.maximise(np.array(idx, float), rb, fix_r=True)
print("fix_r", p0["x"] - cen, p0["value"] - cbl(rb), p0["converged"], p0["iters"])
