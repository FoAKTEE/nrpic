#!/usr/bin/env python3
"""Unit tests of the F4.1 reference (scripts/f4ref.py).  Plain asserts; prints one line per test and
exits non-zero on the first failure.  Run: python3 test_f4ref.py"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.abspath(os.path.join(HERE, "../../../../../python")))
import f4ref as F  # noqa: E402


def t1_identity():
    """Paper formula (L748-754) = my matching derivation, where neither cancels (k >= 0.05 k0)."""
    k = np.logspace(np.log10(0.05), 2, 400)
    rel = np.abs(F.p_paper(k)/F.p_matching(k) - 1).max()
    assert rel < 1e-8, rel   # double-precision cancellation of both forms; exact identity: ref_design R1 (mpmath)
    return f"max rel {rel:.2e} for 0.05 <= k/k0 <= 100"


def t2_limits():
    """P/P_IR = 1 - 0.8 (Lambda - 1) k^2 + O(k^4) at small k; -> Lambda^2 at large k."""
    k = 1e-3
    exp1 = 1 - 0.8*(F.LAM - 1)*k*k
    got = F.p_paper(k)
    assert abs(got/exp1 - 1) < 2e-6, (got, exp1)
    big = F.p_paper(1e4)/F.LAM**2 - 1
    assert abs(big) < 1e-3, big
    return f"P(1e-3)/(1 - 0.8 (Lambda-1) k^2) - 1 = {got/exp1 - 1:.1e}; P(1e4)/Lambda^2 - 1 = {big:.1e}"


def t3_extrema():
    """LR49-3 (PLAN section 6, A-B2): maximum 6.41e-3 at 3.14 k0; kb run: dip at 0.038 k0."""
    e = F.p_paper_extrema()
    assert abs(e["pmax"]*F.P_IR - 6.41e-3) < 0.01e-3 and abs(e["kmax"] - 3.14) < 0.01, e
    assert abs(e["kdip"] - 0.038) < 0.001, e
    return f"max {e['pmax']*F.P_IR:.4e} at {e['kmax']:.4f} k0, dip {e['pdip']*F.P_IR:.3e} at {e['kdip']:.5f} k0"


def t4_sigma():
    s = np.sqrt(F.sigma2_continuum(0.0625, 4.0))
    assert abs(s - 0.0685) < 0.0005, s
    return f"sigma_lin(0.0625-4 k0) = {s:.5f}"


def t5_table_twin():
    """The cubic-Hermite twin reproduces the tanh form at the nodes, the exact lines outside the
    table, and within the table V' to 1e-6 of dA."""
    d = 0.01*0.0545357
    pt = F.Potential("table", delta=d)
    pw = F.Potential("tanh", delta=d)
    ps = F.Potential("sharp")
    x = np.linspace(-11.9*d, 11.9*d, 3001)
    dv_err = max(abs(pt.dv(v) - pw.dv(v)) for v in x)/(F.A_P - F.A_M)
    v_err = max(abs(pt.v(v) - pw.v(v)) for v in x)/F.V0
    out_err = max(abs(pt.v(v) - ps.v(v))/F.V0 for v in (-0.0187, -1e-2, 1.93e-2, 0.15))
    # V error: the Hermite remainder h^4 V''''/384 ~ 6e-23 = 2e-13 V0; outside: the tanh tail at 12 delta
    # leaves the end slope 3.8e-11 dA off the line (1e-12 V0 at phi = 0.15)
    assert dv_err < 1e-6 and v_err < 1e-12 and out_err < 1e-11, (dv_err, v_err, out_err)
    return f"V' table-tanh {dv_err:.1e} dA, V {v_err:.1e} V0, outside vs sharp lines {out_err:.1e} V0"


def t6_code_units():
    """Friedmann constraint in code units at N*: H_code(phi0_code, pi0_code) = 1."""
    d = 0.02*0.0545357
    pot = F.Potential("table", delta=d)
    ref = F.MSReference(pot)
    p, v, dv = F.code_table(pot, ref.h_star)
    st = ref.state(ref.n_star)
    phi_c, pi_c = st["phi"]/F.SQ8PI, st["dphidn"]/F.SQ8PI
    vc = pot.v(st["phi"])/(8*np.pi*ref.h_star**2)
    h = np.sqrt((8*np.pi/3)*(0.5*pi_c**2 + vc))
    # table rows in code units: dV_code/dphi_code = V'/(sqrt(8 pi) H*^2)
    i = len(p)//2
    num = (v[i + 1] - v[i - 1])/(p[i + 1] - p[i - 1])
    assert abs(h - 1) < 1e-12 and abs(num/dv[i] - 1) < 1e-4, (h, num, dv[i])
    return f"H_code - 1 = {h - 1:.1e}; table slope consistency {num/dv[i] - 1:.1e}"


def t7_smoothing_limit():
    """The smoothed kink tends to the sharp one as w^2 (at k = k0)."""
    ref = F.MSReference(F.Potential("sharp"))
    k = ref.k_of_kappa(1.0)
    p0 = ref.power(k, ref.n_star + 9.0)
    r = []
    for w in (0.01, 0.005):
        rw = F.MSReference(F.Potential("tanh", delta=w*0.0545357))
        r.append(rw.power(k, rw.n_star + 9.0)/p0 - 1)
    ratio = r[0]/r[1]
    assert 3.5 < ratio < 4.5, r
    return f"P_w/P_sharp - 1 = {r[0]:.3e} (w 0.01), {r[1]:.3e} (w 0.005), ratio {ratio:.2f}"


def t8_counts():
    """Hemisphere counts per shell sum to the code's mode set (nrpic.scalar_field.mode_set)."""
    from nrpic import scalar_field as sf
    for nmax2 in (64, 256, 1024):
        u, c = F.hemisphere_count(nmax2)
        n, n2 = sf.mode_set(nmax2)
        assert c.sum() == n.shape[0] and np.array_equal(u, np.unique(n2)), nmax2
    return "64, 256, 1024: counts equal the mode set"


if __name__ == "__main__":
    for t in (t1_identity, t2_limits, t3_extrema, t4_sigma, t5_table_twin, t6_code_units,
              t7_smoothing_limit, t8_counts):
        print(f"{t.__name__}: PASS  {t()}")
