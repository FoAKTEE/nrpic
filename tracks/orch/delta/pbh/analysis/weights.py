"""The linear collective-variable field of a member's draws and the translation-mixture weight: DESIGN.md (3.3).

    nu_x(z) = sum_H 2 Re[ (a_q A_n + i b_q B_n) e^{i k_n.(x - x_c)} ]       (one inverse FFT; a_q, b_q of make_shift.py)
    w(z)    = [ (1/N_x) sum_x g(nu_x) / phi(nu_x) ]^-1 ,                    E_p[F] = E_{q_0}[w F]                 (3.3)

x runs over the N_x translates of the conditioning centre x_c by whole cells (index j <-> x_c + j h): that is the
orbit under which the lattice problem is invariant. If x_c is a cell corner (the default of S6) these are the
corners, NOT the cell centres. F must be invariant under cell translations (a count or a mass over the whole box).

Checked independently of DESIGN.md (JOURNAL.md entry 1): q_x(z) = p(z) g(nu_x(z))/phi(nu_x(z)) for the
conditional (Hoffman-Ribak) replacement along u_x, so p/q_mix is (3.3); E_{q_0}[wF] = E_p[F 1{q_mix > 0}].
Two consequences that DESIGN.md does not state:
  (i)  E_q[w] = P_p(some x has nu_x in the support of g), which is 1 only if g > 0 everywhere. With strata alone
       the "sum of weights = 1" test of I0 cannot hold; with a share of unconditioned members (g = ... + (n_b/n) phi)
       it holds exactly and the estimator is unbiased for EVERY F, with w <= n/n_b.
  (ii) the plain weight phi(nu_0)/g(nu_0) is unbiased only if g > 0 everywhere, and then its error is carried by
       rare unconditioned members; with strata alone it is biased low (peaks away from the centre are never drawn).

Target density g: deterministic allocation, n_s members with nu_t uniform in [lo_s, lo_s + width] and n_b
unconditioned members: g(nu) = sum_s (n_s/n) U_s(nu) + (n_b/n) phi(nu).
"""
import os
import sys

import numpy as np

SQRT2PI = np.sqrt(2.0 * np.pi)


def phi(nu):
    return np.exp(-0.5 * np.asarray(nu, float) ** 2) / SQRT2PI


# ------------------------------------------------------------------------------------------------ draws
def draws_numpy(rng, nmodes):
    """A_n, B_n: independent unit complex Gaussians, A = (a1 + i a2)/sqrt 2."""
    z = rng.standard_normal((4, nmodes))
    return (z[0] + 1j * z[1]) / np.sqrt(2.0), (z[2] + 1j * z[3]) / np.sqrt(2.0)


def draws_twin(seed, n, repo_python=None):
    """The code's own amplitudes for wave vectors n (M, 3): dof 0 (A) and its second draw, dof 256 (B), epoch 0
    (python/nrpic/scalar_field.py mode_alpha; coord/INTERFACES/noise_draws.md section 4)."""
    if repo_python is None:
        here = os.path.dirname(os.path.abspath(__file__))
        repo_python = os.path.normpath(os.path.join(here, "..", "..", "..", "..", "..", "python"))
    if repo_python not in sys.path:
        sys.path.insert(0, repo_python)
    from nrpic import rng as nrng
    from nrpic import scalar_field as sf
    return sf.mode_alpha(seed, 0, 0, n), sf.mode_alpha(seed, nrng.stochastic_second_draw(0), 0, n)


# ------------------------------------------------------------------------------------------------ the CV field
def _fill(c, n, ngrid):
    if 2 * int(np.abs(n).max()) >= ngrid:
        raise ValueError("the mesh does not resolve the mode set (2 n_max < N required)")
    f = np.zeros((ngrid,) * 3, complex)
    f[n[:, 0] % ngrid, n[:, 1] % ngrid, n[:, 2] % ngrid] = c
    f[(-n[:, 0]) % ngrid, (-n[:, 1]) % ngrid, (-n[:, 2]) % ngrid] = np.conj(c)
    return f


def nu_field(amp_a, amp_b, n, a_n, b_n, ngrid):
    """nu at the N^3 translates x_c + j h of the centre, array [j0, j1, j2]; nu_field[0, 0, 0] is the CV at x_c."""
    return np.fft.ifftn(_fill(a_n * amp_a + 1j * b_n * amp_b, n, ngrid)).real * ngrid ** 3


def nu_centre(amp_a, amp_b, a_n, b_n):
    """nu at x_c without an FFT (the host loop of S6): sum_H 2 Re[a A + i b B]."""
    return float(2.0 * np.sum(a_n * amp_a.real - b_n * amp_b.imag))


def apply_shift(amp_a, amp_b, a_n, b_n, s):
    """(3.2) at x_c = index 0: A += s a_q, B += -i s b_q."""
    return amp_a + s * a_n, amp_b - 1j * s * b_n


def shift_response(n, a_n, b_n, ngrid):
    """kappa(x) = nu field of the unit shift = sum_H 2 (a^2 + b^2) cos(k.x): kappa(0) = 1, and the shifted
    member has nu' = nu + s kappa (the correlation function of the CV)."""
    return np.fft.ifftn(_fill((a_n * a_n + b_n * b_n).astype(complex), n, ngrid)).real * ngrid ** 3


# ------------------------------------------------------------------------------------------------ target density
class TargetDensity:
    def __init__(self, lo, counts, n_bulk=0, width=1.0):
        self.lo = np.asarray(lo, float)
        self.counts = np.asarray(counts, int)
        self.width = float(width)
        self.n_bulk = int(n_bulk)
        self.n = int(self.counts.sum()) + self.n_bulk

    @property
    def has_full_support(self):
        return self.n_bulk > 0

    def g(self, nu):
        nu = np.asarray(nu, float)
        out = np.zeros(nu.shape)
        for lo, c in zip(self.lo, self.counts):
            out += (c / self.n / self.width) * ((nu >= lo) & (nu < lo + self.width))
        return out + (self.n_bulk / self.n) * phi(nu)

    def g_over_phi(self, nu):
        """g/phi without forming phi for the unconditioned part (no underflow at large |nu|)."""
        nu = np.asarray(nu, float)
        out = np.zeros(nu.shape)
        ex = SQRT2PI * np.exp(0.5 * nu * nu)
        for lo, c in zip(self.lo, self.counts):
            sel = (nu >= lo) & (nu < lo + self.width)
            out[sel] += (c / self.n / self.width) * ex[sel]
        return out + self.n_bulk / self.n

    def allocate(self, rng):
        """(stratum, nu_t) for the n members in a fixed order: strata 0.., then the unconditioned ones with
        stratum = len(lo) and nu_t = nan (they keep their own nu)."""
        st, nt = [], []
        for s, (lo, c) in enumerate(zip(self.lo, self.counts)):
            st += [s] * int(c)
            nt += list(lo + self.width * rng.random(int(c)))
        st += [len(self.lo)] * self.n_bulk
        nt += [np.nan] * self.n_bulk
        return np.array(st), np.array(nt)


def mixture_weight(nu, dens):
    """(3.3) for one member from its CV field (any shape)."""
    m = float(np.mean(dens.g_over_phi(nu)))
    return 1.0 / m if m > 0.0 else np.inf


def plain_weight(nu0, dens):
    """The deliberately wrong choice of I0: p/q_0 = phi(nu_0)/g(nu_0) at the conditioning centre alone."""
    r = float(dens.g_over_phi(np.array([nu0]))[0])
    return 1.0 / r if r > 0.0 else np.inf


def conditioned_member(nu_own, kappa, nu_t):
    """CV field of the member after the replacement of its component along u_0: nu' = nu + (nu_t - nu(0)) kappa;
    nu_t nan = unconditioned. Returns (nu', s)."""
    if np.isnan(nu_t):
        return nu_own, 0.0
    s = float(nu_t - nu_own[0, 0, 0])
    return nu_own + s * kappa, s
