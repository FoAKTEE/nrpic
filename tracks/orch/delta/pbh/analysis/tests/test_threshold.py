"""T-a7 (DESIGN.md 7.2): only the limits of delta_c(q); every formula is [TO VERIFY K5]."""
import numpy as np

import cases
import threshold as th


def test_ta7_limits():
    r = cases.ta7()
    assert abs(r["lim0"] - 0.4) < 1e-6
    assert abs(r["liminf"] - 2.0 / 3.0) < 1e-6
    assert np.all(np.diff(r["delta_c"]) > 0)
    assert r["delta_c"].min() > 0.4 and r["delta_c"].max() < 2.0 / 3.0
    assert np.max(np.abs(r["series_minus_gamma"])) < 1e-10
    assert np.allclose(r["cl_c"], [0.490, 0.667, 0.872, 0.912], atol=6e-4)


def test_mass_and_horizon():
    assert th.mass_law(0.39, 0.4, 1.0) == 0.0
    assert abs(th.mass_law(0.41, 0.4, 2.0) - 4.0 * 2.0 * 0.01 ** 0.36) < 1e-12
    assert th.mass_law(5.0, 0.4, 1.0) == 1.0                                 # capped at M_H
    assert abs(th.horizon_mass_ratio(2.0, 0.5, np.log(3.0)) - 9.0) < 1e-12   # (2.7)
    assert th.peak_type(1.4) == 2 and th.peak_type(1.3) == 1
    pk1 = dict(type=1, cbar_nl=0.45, r_m=0.5, zbar_rm=0.0, cl_max=1.0)
    c = th.classify(pk1, k_star=2.0)
    assert c["collapse"] and abs(c["mass_ratio"] - min(1.0, 4.0 * 0.05 ** 0.36)) < 1e-12
    pk2 = dict(pk1, type=2)
    assert th.classify(pk2, 2.0)["mass_ratio"] == 1.0 and not th.classify(pk2, 2.0, type2="out")["collapse"]
