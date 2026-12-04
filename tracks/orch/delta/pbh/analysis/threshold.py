"""Collapse criteria, type flags, mass law and horizon mass: DESIGN.md section 2.5, (2.7).

EVERYTHING here that comes from the collapse literature is written from memory in DESIGN.md and is labelled
[TO VERIFY K5] (thresholds) or [TO VERIFY K6] (type II) until the knowledge base on anta supplies the source
lines. What IS checked here (test T-a7, by arithmetic only): the limits delta_c(q -> 0) = 2/5 and
delta_c(q -> infinity) = 2/3 of the formula as written, and that the two forms below are the same function.

    delta_c(q) = (4/15) e^{-1/q} q^{1 - 5/(2q)} / [Gamma(5/2q) - Gamma(5/2q, 1/q)]                 [TO VERIFY K5]
               = (4/15) / sum_{n>=0} prod_{m=0..n} (5/2 + m q)^-1                                  (derived here)

The second line follows from the series of the lower incomplete gamma function,
gamma(a, x) = x^a e^{-x} sum_n x^n / (a (a+1) ... (a+n)), with a = 5/(2q), x = 1/q: the powers of q cancel term
by term. It has no cancellation or overflow for any q > 0. q -> 0: the sum is the geometric series
(2/5)/(1 - 2/5) = 2/3, so delta_c = 2/5; q -> infinity: only n = 0 survives, 2/5, so delta_c = 2/3.
"""
import numpy as np
from scipy.special import gammainc, gammaln

DELTA_AVG = 0.4              # averaged criterion: Cbar(r_m) >= 2/5                                 [TO VERIFY K5]
GAMMA_CRIT = 0.36            # critical exponent in radiation                                        [TO VERIFY K5]
K_MASS = 4.0                 # prefactor, 3 to 6 by profile                                          [TO VERIFY K5]
CL_TYPE2 = 4.0 / 3.0


def delta_c(q, tol=1e-16, nmax=100000):
    """Shell threshold delta_c(q) by the series form. [TO VERIFY K5]"""
    q = np.atleast_1d(np.asarray(q, float))
    out = np.empty_like(q)
    for i, qq in enumerate(q):
        term, tot = 1.0, 0.0
        for n in range(nmax):
            term /= (2.5 + n * qq)
            tot += term
            if term < tol * tot:
                break
        out[i] = (4.0 / 15.0) / tot
    return out if out.size > 1 else float(out[0])


def delta_c_gamma(q):
    """The same threshold by the formula as printed in DESIGN 2.5 (incomplete gamma functions, in logarithms).
    Usable while P(a, x) does not underflow (q above about 0.01). [TO VERIFY K5]"""
    q = np.asarray(q, float)
    a, x = 2.5 / q, 1.0 / q
    logden = np.log(gammainc(a, x)) + gammaln(a)            # ln[Gamma(a) - Gamma(a, x)]
    return (4.0 / 15.0) * np.exp(-x + (1.0 - a) * np.log(q) - logden)


def cl_critical(dc):
    """Threshold in the linear variable: C_l,c = (4/3) [1 - sqrt(1 - (3/2) delta_c)] (inverse of (2.4))."""
    return (4.0 / 3.0) * (1.0 - np.sqrt(1.0 - 1.5 * np.asarray(dc, float)))


def peak_type(cl_max):
    """1 or 2: type II iff C_l exceeds 4/3 somewhere inside r_m (1 + r zeta' < 0)."""
    return np.where(np.asarray(cl_max) > CL_TYPE2, 2, 1)


def collapses_averaged(cbar_nl, cl_max):
    """Primary criterion, type I only: Cbar(r_m) >= 2/5. Type II is reported in its own column. [TO VERIFY K5]"""
    return (np.asarray(cbar_nl) >= DELTA_AVG) & (peak_type(cl_max) == 1)


def collapses_shell(cl_shell, q):
    """Secondary criterion, applied to the linear variable (monotonic in amplitude): C_l(r_m) >= C_l,c(q).
    Type II (C_l > 4/3) is above every type-I threshold and is flagged by peak_type. [TO VERIFY K5]"""
    return np.asarray(cl_shell) >= cl_critical(delta_c(q))


def horizon_mass_ratio(k_star, r_m, zbar_rm):
    """(2.7): M_H(r_m)/M_H* = (k_* r_m e^{zeta_bar(r_m)})^2 (re-entry in radiation of the areal radius)."""
    return (k_star * np.asarray(r_m) * np.exp(np.asarray(zbar_rm))) ** 2


def mass_law(x, x_c, m_h, k_mass=K_MASS, gamma=GAMMA_CRIT, cap=True):
    """M = K M_H (X - X_c)^gamma for X >= X_c, else 0; capped at M_H far above threshold. [TO VERIFY K5]"""
    x = np.asarray(x, float)
    m = np.where(x >= x_c, k_mass * np.asarray(m_h, float) * np.clip(x - x_c, 0.0, None) ** gamma, 0.0)
    return np.minimum(m, m_h) if cap else m


def classify(peak, k_star, criterion="averaged", type2="horizon"):
    """One peak of peaks.characterise -> dict(collapse, type, mass_ratio = M/M_H*, x, x_c).
    averaged: X = Cbar_nl at r_m of the peak finder, X_c = 2/5; shell: X = C_l at r_m,shell, X_c = C_l,c(q).
    Type II: counted as collapsing with M = M_H(r_m) (`type2="horizon"`, [JUDGEMENT of DESIGN 2.5, TO VERIFY K6])
    or not at all (`type2="out"`)."""
    typ = int(peak["type"])
    if criterion == "averaged":
        x, xc, rm, zb = peak["cbar_nl"], DELTA_AVG, peak["r_m"], peak["zbar_rm"]
    else:
        if peak.get("r_shell") is None:
            return dict(collapse=False, type=typ, mass_ratio=0.0, x=np.nan, x_c=np.nan)
        x, xc, rm, zb = peak["cl_shell"], float(cl_critical(delta_c(peak["q"]))), peak["r_shell"], peak["zbar_shell"]
    mh = float(horizon_mass_ratio(k_star, rm, zb))
    if typ == 2:
        hit = type2 == "horizon"
        return dict(collapse=hit, type=2, mass_ratio=mh if hit else 0.0, x=x, x_c=xc)
    m = float(mass_law(x, xc, mh))
    return dict(collapse=m > 0.0, type=1, mass_ratio=m, x=x, x_c=xc)
