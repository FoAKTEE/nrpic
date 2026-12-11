#!/usr/bin/env python
"""Check of the gauge-agnostic coarse-graining of linear scalar perturbations
(Launay, Rigopoulos, Shellard, arXiv:2401.08530, Sec. IV; thesis arXiv:2610.32592, chap. SIGR),
as used in Sec. "Stochastic inflation in general relativity: the formalism" of the roadmap note.

Y(t) stands for one Fourier mode of the windowed curvature perturbation R^> = W_k R_k. No
Mukhanov-Sasaki equation is imposed on it, so S = Y'' + (3 - eps2) H Y' + k^2 Y / a^2 is the source
S_R. f(t) = delta phi^> is arbitrary and stands for the choice of time slicing. All functions are
truncated Taylor series about one time with random coefficients (exact series arithmetic in 50-digit
floating point), so the identities are tested for arbitrary backgrounds H(t) with eps1 > 0.

Identities tested (sign convention of the sources: eps2 = - d ln eps1 / dN):
   E_field = (phidot/H) S,   E_K = -eps1 S,   E_A = -eps1 a^2 S / k^2,   E_Ham = 0,   E_mom = 0,
and, when the slip is dropped (Psi_B^> := Phi_B^>):  E_Ham = (12 - 4 eps1) H^2 * (eps1 a^2 S / k^2),
E_mom = -3 H * (eps1 a^2 S / k^2), i.e. both constraints are violated at first order.
A second test (run_ic) checks the geodesic-gauge initial data of arXiv:2502.06783.
Run on a compute node:  python cg_sources.py
"""
import random
from mpmath import mp, mpf, sqrt as msqrt, exp as mexp

mp.dps = 50
NORD = 14


class Ser:
    """Truncated Taylor series; the length shrinks by one with each derivative."""
    def __init__(self, c):
        self.c = [mpf(x) for x in c]

    def _n(self, o):
        return min(len(self.c), len(o.c))

    @staticmethod
    def lift(x):
        return x if isinstance(x, Ser) else None

    def __add__(self, o):
        if not isinstance(o, Ser):
            return Ser([self.c[0] + o] + self.c[1:])
        n = self._n(o)
        return Ser([self.c[i] + o.c[i] for i in range(n)])
    __radd__ = __add__

    def __neg__(self):
        return Ser([-x for x in self.c])

    def __sub__(self, o):
        return self + (-o)

    def __rsub__(self, o):
        return (-self) + o

    def __mul__(self, o):
        if not isinstance(o, Ser):
            return Ser([x * o for x in self.c])
        n = self._n(o)
        return Ser([sum(self.c[j] * o.c[i - j] for j in range(i + 1)) for i in range(n)])
    __rmul__ = __mul__

    def inv(self):
        n = len(self.c)
        r = [1 / self.c[0]]
        for i in range(1, n):
            r.append(-sum(self.c[j] * r[i - j] for j in range(1, i + 1)) / self.c[0])
        return Ser(r)

    def __truediv__(self, o):
        if not isinstance(o, Ser):
            return self * (mpf(1) / o)
        return self * o.inv()

    def __rtruediv__(self, o):
        return self.inv() * o

    def sqrt(self):
        n = len(self.c)
        r = [msqrt(self.c[0])]
        for i in range(1, n):
            s = sum(r[j] * r[i - j] for j in range(1, i))
            r.append((self.c[i] - s) / (2 * r[0]))
        return Ser(r)

    def exp(self):
        n = len(self.c)
        r = [mexp(self.c[0])]
        for i in range(1, n):
            r.append(sum(j * self.c[j] * r[i - j] for j in range(1, i + 1)) / i)
        return Ser(r)

    def integ(self):
        return Ser([mpf(0)] + [self.c[i] / (i + 1) for i in range(len(self.c))])

    def d(self):
        return Ser([(i + 1) * self.c[i + 1] for i in range(len(self.c) - 1)])


def run(seed):
    rnd = random.Random(seed)
    r = lambda s=1.0: mpf(rnd.uniform(-s, s))
    k2 = mpf(rnd.uniform(0.5, 9.0))
    M = mpf(1)
    # background: H(t) with Hdot < 0 at the expansion point, otherwise arbitrary
    H = Ser([mpf(rnd.uniform(0.5, 2.0)), -mpf(rnd.uniform(0.05, 0.6))] + [r(0.3) for _ in range(NORD - 2)])
    q2 = (H.integ() * (-2)).exp() * k2                    # k^2 / a^2, with a(t0) = 1
    q2 = Ser(q2.c[:NORD])
    Y = Ser([r() for _ in range(NORD)])
    f = Ser([r() for _ in range(NORD)])
    eps1 = -H.d() / (H * H)
    eps2 = -eps1.d() / (H * eps1)
    phid = (eps1 * 2).sqrt() * H * M
    Vp = -(phid.d() + 3 * H * phid)
    Vpp = Vp.d() / phid
    S = Y.d().d() + (3 - eps2) * H * Y.d() + q2 * Y
    PhiB = -eps1 * H * Y.d() / q2
    PsiB = -eps1 * (H * Y.d() - S) / q2
    Phi = Y - H * f / phid
    chi = (PhiB - Phi) / H

    def eqs(Psi):
        kappa = 3 * (Phi.d() + H * Psi) + q2 * chi
        drho = phid * f.d() + Vp * f - phid * phid * Psi
        dP = phid * f.d() - Vp * f - phid * phid * Psi
        E_K = kappa.d() + 2 * H * kappa + (3 * H.d() - q2) * Psi - (drho + 3 * dP) / (2 * M**2)
        E_A = chi.d() + H * chi - Psi + Phi
        E_f = (f.d().d() + 3 * H * f.d() + q2 * f + Vpp * f
               - phid * (kappa + Psi.d() - 3 * H * Psi) + 2 * Psi * Vp)
        E_H = -4 * q2 * Phi - 4 * H * kappa - 2 * drho / M**2
        E_M = -q2 * chi + kappa - mpf(3) / 2 * phid * f / M**2
        return E_f, E_K, E_A, E_H, E_M

    E_f, E_K, E_A, E_H, E_M = eqs(PsiB + chi.d())
    _, _, _, E_H2, E_M2 = eqs(PhiB + chi.d())
    z = lambda s: s.c[0]
    unit = eps1 * S / q2
    out = {
        'field      E_f/[(phidot/H) S] - 1': z(E_f) / z(phid / H * S) - 1,
        'trace      E_K/[-eps1 S] - 1': z(E_K) / z(-eps1 * S) - 1,
        'traceless  E_A/[-eps1 a^2 S/k^2] - 1': z(E_A) / z(-unit) - 1,
        'Hamiltonian E_H / [eps1 S]': z(E_H) / z(eps1 * S),
        'momentum    E_M / [eps1 S]': z(E_M) / z(eps1 * S),
        'no slip: E_H/[(12-4eps1)H^2 eps1 a^2 S/k^2] - 1': z(E_H2) / z((12 - 4 * eps1) * H * H * unit) - 1,
        'no slip: E_M/[-3H eps1 a^2 S/k^2] - 1': z(E_M2) / z(-3 * H * unit) - 1,
    }
    return z(eps1), z(eps2), out


def run_ic(seed, g):
    """Geodesic-type gauge (Psi = g, B = 0, chi(t*) = E(t*) = 0) initial data built from an on-shell
    mode, as in arXiv:2502.06783 Eq. (eqInitialConditions).  Tests the two linear constraints with
    (a) delta Pi derived here, which contains -H Psi_B, and (b) the printed form, which contains
    -H Psi_G instead.  Expected: (a) both constraints vanish; (b) E_Ham = -4 eps1 H^2 (Psi_B - Psi_G)."""
    rnd = random.Random(1000 + seed)
    r = lambda s=1.0: mpf(rnd.uniform(-s, s))
    k2 = mpf(rnd.uniform(0.5, 9.0)); M = mpf(1)
    H = Ser([mpf(rnd.uniform(0.5, 2.0)), -mpf(rnd.uniform(0.05, 0.6))] + [r(0.3) for _ in range(NORD - 2)])
    q2 = Ser(((H.integ() * (-2)).exp() * k2).c[:NORD])
    eps1 = -H.d() / (H * H)
    eps2 = -eps1.d() / (H * eps1)
    phid = (eps1 * 2).sqrt() * H * M
    Vp = -(phid.d() + 3 * H * phid)
    c = [r() for _ in range(NORD)]
    # put the mode on shell at the expansion point: S(t0) = 0 fixes the second Taylor coefficient
    Y = Ser(c)
    S0 = (Y.d().d() + (3 - eps2) * H * Y.d() + q2 * Y).c[0]
    c[2] -= S0 / 2
    Y = Ser(c)
    S = Y.d().d() + (3 - eps2) * H * Y.d() + q2 * Y
    assert abs(S.c[0]) < mpf(10)**(-40)
    z = lambda s: s.c[0]
    PhiB = -eps1 * H * Y.d() / q2
    PsiB0 = z(PhiB)                                   # on shell
    Phi0 = z(PhiB)                                    # chi(t*) = 0
    Phid0 = z(PhiB.d()) - z(H) * (g - PsiB0)          # d/dt (Phi_B - H chi), chi' = Psi_G - Psi_B
    f0 = z(phid / H) * (z(Y) - Phi0)
    fd0 = z((phid / H).d()) * (z(Y) - Phi0) + z(phid / H) * (z(Y.d()) - Phid0)
    dPi_a = fd0 - z(phid) * g
    dPi_b = z(phid / H) * (-z(H) * g + z(Y.d()) - z(PhiB.d()) - z(eps2) / 2 * z(H) * (z(Y) - Phi0))
    kappa0 = 3 * (Phid0 + z(H) * g)
    out = {}
    for tag, dPi in (('derived here', dPi_a), ('as printed ', dPi_b)):
        E_H = -4 * z(q2) * Phi0 - 4 * z(H) * kappa0 - 2 * (z(phid) * dPi + z(Vp) * f0) / M**2
        out[tag] = E_H / (z(eps1) * z(H)**2 * z(Y))
    E_M = kappa0 - mpf(3) / 2 * z(phid) * f0 / M**2
    expect = -4 * z(eps1) * z(H)**2 * (PsiB0 - g) / (z(eps1) * z(H)**2 * z(Y))
    return out, E_M / (z(eps1) * z(H) * z(Y)), expect


ok = True
for seed in range(1, 4):
    for g in (mpf(0), mpf('0.37')):
        out, em, expect = run_ic(seed, g)
        print(f'IC seed {seed}, Psi_G = {float(g):.2f}: E_Ham/(eps1 H^2 R): derived here {float(abs(out["derived here"])):.1e}, '
              f'as printed {float(out["as printed "]):+.4f} (expected {float(expect):+.4f}); E_mom {float(abs(em)):.1e}')
        ok &= bool(abs(out['derived here']) < mpf(10)**(-35)) and bool(abs(em) < mpf(10)**(-35))
        ok &= bool(abs(out['as printed '] - expect) < mpf(10)**(-35))
for seed in range(1, 7):
    e1, e2, out = run(seed)
    print(f'seed {seed}: eps1 = {float(e1):.3f}, eps2 = {float(e2):+.3f}')
    for label, v in out.items():
        print(f'    {label:50s} {float(abs(v)):.1e}')
        ok &= bool(abs(v) < mpf(10)**(-35))
print('ALL PASS' if ok else 'FAIL')
