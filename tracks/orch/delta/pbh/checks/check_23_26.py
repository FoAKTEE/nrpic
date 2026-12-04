#!/usr/bin/env python
"""Spot checks for DESIGN.md equations (2.3), (2.4), (2.6).  Independent of analysis/.
Run on a compute node:  python check_23_26.py
"""
import numpy as np
from math import erf, sqrt, pi

np.set_printoptions(precision=6, linewidth=140)

def j0(y):
    y = np.asarray(y, float); out = np.ones_like(y); m = np.abs(y) > 1e-4
    out[m] = np.sin(y[m]) / y[m]; out[~m] = 1 - y[~m]**2 / 6
    return out
def j1(y):
    y = np.asarray(y, float); out = np.empty_like(y); m = np.abs(y) > 1e-2
    ym = y[m]; out[m] = np.sin(ym) / ym**2 - np.cos(ym) / ym
    ys = y[~m]; out[~m] = ys / 3 - ys**3 / 30 + ys**5 / 840
    return out
def j2(y):
    y = np.asarray(y, float); out = np.empty_like(y); m = np.abs(y) > 5e-2
    ym = y[m]; out[m] = (3 / ym**3 - 1 / ym) * np.sin(ym) - 3 * np.cos(ym) / ym**2
    ys = y[~m]; out[~m] = ys**2 / 15 - ys**4 / 210 + ys**6 / 7560
    return out

print("=== (a) (2.3): quadrature of the middle form against the closed forms ===")
# zeta = A exp(-r^2/2s^2), a = 1, f = 2/3.  Integral in r of R3 R^2 dR/dr.
xg, wg = np.polynomial.legendre.leggauss(400)
for A in (0.05, 0.5, 1.2, 2.5):
    s = 1.0
    z  = lambda r: A * np.exp(-r**2 / (2 * s**2))
    z1 = lambda r: -r / s**2 * z(r)
    z2 = lambda r: (r**2 / s**4 - 1 / s**2) * z(r)
    worst = 0.0; rows = []
    for r in (0.5, 1.0, 1.4142, 2.0, 3.0):
        t = 0.5 * r * (xg + 1); w = 0.5 * r * wg
        R3 = -2 * np.exp(-2 * z(t)) * (2 * z2(t) + 4 * z1(t) / t + z1(t)**2)
        Rr = t * np.exp(z(t)); dR = np.exp(z(t)) * (1 + t * z1(t))
        integ = np.sum(w * R3 * Rr**2 * dR)
        f = 2.0 / 3.0
        C_mid = f / (2 * r * np.exp(z(r))) * integ
        C_cl = -f * r * z1(r) * (2 + r * z1(r))
        C_sq = (2.0 / 3.0) * (1 - (1 + r * z1(r))**2)
        Cl = -(4.0 / 3.0) * r * z1(r)
        C_24 = Cl - 0.375 * Cl**2
        worst = max(worst, abs(C_mid - C_cl), abs(C_cl - C_sq), abs(C_cl - C_24))
        rows.append((r, Cl, C_mid, C_cl))
    print(f"A={A}: max |difference among the four forms| = {worst:.2e};  (r, C_l, C_mid, C_closed) at r=sqrt2*s: "
          f"{rows[2][0]:.4f} {rows[2][1]:.6f} {rows[2][2]:.6f} {rows[2][3]:.6f}")
print("   (A=2.5 is type II at r = sqrt2 s: C_l > 4/3, 1 + r zeta' < 0; the identity still holds)")

print("\n=== (b) kernel identities by quadrature ===")
y = np.array([0.3, 1.0, 2.744, 3.342, 7.0, 20.0, 55.5])
# angular mean of exp(i k.x) on the sphere = j0
mu, wm = np.polynomial.legendre.leggauss(200)
ang = np.array([0.5 * np.sum(wm * np.cos(yy * mu)) for yy in y])
print("max |<e^{ik.x}> - j0|          =", np.max(np.abs(ang - j0(y))))
# G = -(4/3) y d j0/dy  (finite difference)
h = 1e-5
G_fd = -(4.0 / 3.0) * y * (j0(y + h) - j0(y - h)) / (2 * h)
print("max |-(4/3) y j0' - (4/3) y j1| =", np.max(np.abs(G_fd - (4.0 / 3.0) * y * j1(y))))
# Gbar = (3/y^3) Int_0^y G(t) t^2 dt
gb = []
for yy in y:
    t = 0.5 * yy * (xg + 1); w = 0.5 * yy * wg
    gb.append(3 / yy**3 * np.sum(w * (4.0 / 3.0) * t * j1(t) * t**2))
print("max |(3/y^3) Int G t^2 - 4 j2|  =", np.max(np.abs(np.array(gb) - 4 * j2(y))))
print("max |4 (3 j1/y - j0) - 4 j2|    =", np.max(np.abs(4 * (3 * j1(y) / y - j0(y)) - 4 * j2(y))), " (Gbar = 4 [W_TH - j0])")
print("max |G - (4/9) y^2 W_TH|        =", np.max(np.abs((4.0/3.0) * y * j1(y) - (4.0 / 9.0) * y**2 * 3 * j1(y) / y)))
yy = np.linspace(1.0, 5.0, 4000001)
print("argmax y j1(y) on [1,5] =", yy[np.argmax(yy * j1(yy))], "  argmax j2(y) on [1,5] =", yy[np.argmax(j2(yy))],
      "  max y j1 =", np.max(yy * j1(yy)), " max 4 j2 =", 4 * np.max(j2(yy)))
yl = np.array([200.0, 1000.3])
print("large y: G/(-(4/3) cos y) =", (4.0/3.0) * yl * j1(yl) / (-(4.0/3.0) * np.cos(yl)), "  y*Gbar/(-4 sin y) =", yl * 4 * j2(yl) / (-4 * np.sin(yl)))

print("\n=== (c) 64^3 periodic lattice: FFT maps against direct evaluation ===")
N = 64; L = 64.0; hcell = L / N
kf = 2 * pi * np.fft.fftfreq(N, d=hcell)
KX, KY, KZ = np.meshgrid(kf, kf, kf, indexing="ij")
K = np.sqrt(KX**2 + KY**2 + KZ**2)
xs = np.arange(N) * hcell
X, Y, Z = np.meshgrid(xs, xs, xs, indexing="ij")

def gauss_field(c, s, A):
    """periodised Gaussian (27 images)"""
    out = np.zeros((N, N, N))
    for ix in (-1, 0, 1):
        for iy in (-1, 0, 1):
            for iz in (-1, 0, 1):
                out += A * np.exp(-((X - c[0] - ix * L)**2 + (Y - c[1] - iy * L)**2 + (Z - c[2] - iz * L)**2) / (2 * s**2))
    return out

def maps(zeta, r, shift=(0, 0, 0)):
    zk = np.fft.fftn(zeta)
    ph = np.exp(1j * (KX * shift[0] + KY * shift[1] + KZ * shift[2]))
    y = K * r
    zb = np.fft.ifftn(zk * ph * j0(y)).real
    cl = np.fft.ifftn(zk * ph * (4.0 / 3.0) * y * j1(y)).real
    cb = np.fft.ifftn(zk * ph * 4 * j2(y)).real
    return zb, cl, cb

A = 0.3; s = 4.0
radii = [3.0, 5.0, 4.0 * sqrt(2), 8.0, 11.3, 16.0]
def analytic_centre(r):
    zb = A * np.exp(-r**2 / (2 * s**2))
    cl = (4.0 / 3.0) * A * r**2 / s**2 * np.exp(-r**2 / (2 * s**2))
    ball = 3 * A / r**3 * (s**3 * sqrt(pi / 2) * erf(r / (sqrt(2) * s)) - s**2 * r * np.exp(-r**2 / (2 * s**2)))
    return zb, cl, 4 * (ball - zb)

# (c1) Gaussian centred on a lattice point, read at that point
c = np.array([20.0, 31.0, 40.0]); zeta = gauss_field(c, s, A); idx = (20, 31, 40)
print("(c1) Gaussian s = 4 cells centred ON a lattice point; value at the centre. columns: r, FFT, analytic, difference")
for r in radii:
    zb, cl, cb = maps(zeta, r); a = analytic_centre(r)
    print(f"  r={r:7.4f}  zeta_bar {zb[idx]:+.10f} {a[0]:+.10f} {zb[idx]-a[0]:+.1e} | C_l {cl[idx]:+.10f} {a[1]:+.10f} {cl[idx]-a[1]:+.1e}"
          f" | Cbar_l {cb[idx]:+.10f} {a[2]:+.10f} {cb[idx]-a[2]:+.1e}")

# (c2) Gaussian centred OFF the lattice, read at its centre through the Fourier phase shift
c2 = np.array([20.37, 31.81, 40.5]); zeta2 = gauss_field(c2, s, A); sh = c2 - np.array([20.0, 31.0, 40.0])
print("(c2) Gaussian centred OFF the lattice (sub-cell offset 0.37, 0.81, 0.5), centre reached by a Fourier phase")
for r in radii:
    zb, cl, cb = maps(zeta2, r, shift=sh); a = analytic_centre(r)
    print(f"  r={r:7.4f}  zeta_bar {zb[idx]-a[0]:+.1e} | C_l {cl[idx]-a[1]:+.1e} | Cbar_l {cb[idx]-a[2]:+.1e}   (FFT - analytic)")

# (c3) centre displaced from the Gaussian: not spherical about x_p.  Direct sphere quadrature of the analytic field.
mu, wm = np.polynomial.legendre.leggauss(64)
nphi = 128; phi = 2 * pi * (np.arange(nphi) + 0.5) / nphi
MU, PH = np.meshgrid(mu, phi, indexing="ij"); ST = np.sqrt(1 - MU**2)
NX, NY, NZ = ST * np.cos(PH), ST * np.sin(PH), MU
WW = np.repeat(wm[:, None], nphi, axis=1) / (2 * nphi)
def zeta_an(px, py, pz, grad=False):
    val = 0.0; gx = gy = gz = 0.0
    for ix in (-1, 0, 1):
        for iy in (-1, 0, 1):
            for iz in (-1, 0, 1):
                dx, dy, dz = px - c[0] - ix * L, py - c[1] - iy * L, pz - c[2] - iz * L
                e = A * np.exp(-(dx**2 + dy**2 + dz**2) / (2 * s**2))
                val = val + e; gx = gx - dx / s**2 * e; gy = gy - dy / s**2 * e; gz = gz - dz / s**2 * e
    return (val, gx, gy, gz) if grad else val
def direct(xp, r):
    v, gx, gy, gz = zeta_an(xp[0] + r * NX, xp[1] + r * NY, xp[2] + r * NZ, grad=True)
    zb = np.sum(WW * v)
    cl = -(4.0 / 3.0) * r * np.sum(WW * (gx * NX + gy * NY + gz * NZ))
    return zb, cl
xr, wr = np.polynomial.legendre.leggauss(48)
def direct_cbar(xp, r):
    t = 0.5 * r * (xr + 1); w = 0.5 * r * wr
    return 3 / r**3 * sum(wi * direct(xp, ti)[1] * ti**2 for ti, wi in zip(t, w))
print("(c3) centre x_p displaced (3,-2,5) cells from the Gaussian: FFT map at x_p against direct quadrature of the definitions")
ip = (23, 29, 45); xp = np.array([23.0, 29.0, 45.0])
for r in radii:
    zb, cl, cb = maps(zeta, r); dz, dc = direct(xp, r); dcb = direct_cbar(xp, r)
    print(f"  r={r:7.4f}  zeta_bar {zb[ip]:+.10f} {dz:+.10f} {zb[ip]-dz:+.1e} | C_l {cl[ip]:+.10f} {dc:+.10f} {cl[ip]-dc:+.1e}"
          f" | Cbar_l {cb[ip]:+.10f} {dcb:+.10f} {cb[ip]-dcb:+.1e}")

# (c4) what breaks: a field that is not band limited on the mesh
print("(c4) NOT band limited: Gaussian of s = 1.0 and 0.7 cells centred off the lattice, value at its centre (FFT - analytic)/max|analytic C_l|")
for s_small in (1.0, 0.7):
    s_keep = s; s = s_small
    zeta3 = gauss_field(c2, s, A)
    amax = (4.0 / 3.0) * A * 2 * np.exp(-1.0)
    for r in (3.0, 5.0):
        zb, cl, cb = maps(zeta3, r, shift=sh); a = analytic_centre(r)
        print(f"  s={s_small} r={r}: zeta_bar {(zb[idx]-a[0])/A:+.2e} (of A) | C_l {(cl[idx]-a[1])/amax:+.2e} | Cbar_l {(cb[idx]-a[2])/amax:+.2e}")
    s = s_keep

# (c5) wrong-convention sensitivities, at the Gaussian centre, r = sqrt2 s (the maximum of C_l)
r = 4.0 * sqrt(2); a = analytic_centre(r); zk = np.fft.fftn(zeta)
Kmod = (2 / hcell) * np.sqrt(np.sin(KX * hcell / 2)**2 + np.sin(KY * hcell / 2)**2 + np.sin(KZ * hcell / 2)**2)
cl_mod = np.fft.ifftn(zk * (4.0 / 3.0) * Kmod * r * j1(Kmod * r)).real[idx]
nint = np.sqrt((KX**2 + KY**2 + KZ**2)) * L / (2 * pi)
cl_n = np.fft.ifftn(zk * (4.0 / 3.0) * nint * r * j1(nint * r)).real[idx]
print(f"(c5) at r = sqrt2 s: analytic C_l = {a[1]:.8f}; with the modified (finite-difference) wavenumber: {cl_mod:.8f}; "
      f"with k = |n| in place of 2 pi |n|/L: {cl_n:.8f}")

# (c6) non-linear C from the angular mean, type I and II amplitudes, on the lattice
print("(c6) non-linear C = C_l - (3/8) C_l^2 from the FFT map at the centre against (2/3)[1-(1+r zeta')^2]")
for Abig in (0.3, 1.5):
    zetaB = gauss_field(c, s, Abig)
    zb, cl, cb = maps(zetaB, r)
    rz1 = -r**2 / s**2 * Abig * np.exp(-r**2 / (2 * s**2))
    print(f"  A={Abig}: C_l={cl[idx]:.8f}  C(FFT)={cl[idx]-0.375*cl[idx]**2:.8f}  C(analytic)={(2/3)*(1-(1+rz1)**2):.8f}  type {'II' if cl[idx] > 4/3 else 'I'}")
