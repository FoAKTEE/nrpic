"""T-a1, T-a2, T-a3 (DESIGN.md 7.2). Criteria: JOURNAL.md entry 2, fixed before the first run."""
import numpy as np
import pytest

import cases
import compaction as cp


@pytest.mark.parametrize("n,s_cells", [(64, 4), (64, 2), (128, 8)])
def test_ta1_gaussian_profile(n, s_cells):
    r = cases.ta1(n, s_cells, 500)
    assert r["err_c"] < 1e-6
    assert r["err_cl"] < 1e-6 and r["err_cbl"] < 1e-6 and r["err_dzbar"] < 1e-6
    assert r["err_cbar_nl"] < 1e-6
    assert r["err_map"] < 1e-6


def test_ta1_identity_2_4():
    cl = np.linspace(-1.0, 2.5, 50)
    rdz = -0.75 * cl
    assert np.allclose(cp.c_from_cl(cl), (2.0 / 3.0) * (1.0 - (1.0 + rdz) ** 2), rtol=0, atol=1e-15)
    assert abs(cp.c_from_cl(4.0 / 3.0) - 2.0 / 3.0) < 1e-15
    c = np.linspace(0.0, 0.66, 20)
    assert np.allclose(cp.c_from_cl(cp.cl_from_c(c)), c, atol=1e-14)


def test_ta2_type_two_scan():
    r = cases.ta2(64, 4)
    far = np.abs(r["mu"] - np.e / 2) > 1e-6
    assert np.array_equal(r["type2"][far], r["type2_exact"][far])
    assert np.array_equal(r["type2_geom"][far], r["type2_exact"][far])      # 1 + r zeta' < 0 somewhere
    assert np.max(np.abs(r["cl"] - r["cl_exact"])) < 1e-9
    assert np.max(np.abs(r["rs_over_s"] - np.sqrt(2.0))) < 1e-8
    t2 = r["type2_exact"]
    assert np.all(np.diff(r["c"][t2]) < 0)                                  # C decreases with amplitude in type II
    assert np.all(np.diff(r["c"][~t2]) > 0)
    assert np.all(np.diff(r["cl"]) > 0)                                     # C_l stays monotonic
    assert np.max(r["c"]) <= 2.0 / 3.0 + 1e-12


@pytest.mark.parametrize("n", [32, 64])
def test_ta3_plane_wave_kernels(n):
    r = cases.ta3(n)
    for k in ("zbar", "cl", "cbl"):
        assert r["err_map"][k] < 1e-12
        assert r["err_prof"][k] < 1e-12
    assert r["err_prof"]["dcl"] < 1e-11 and r["err_prof"]["d2cl"] < 1e-10
    assert r["quad"]["j0"] < 1e-12 and r["quad"]["gbar"] < 1e-12
    assert r["quad"]["g"] < 1e-8                                            # finite-difference derivative in r


def test_design_arithmetic():
    d = cases.design_numbers()
    assert abs(d["y_g"] - 2.744) < 1e-3 and abs(d["max_yj1"] - 1.0631) < 1e-4
    assert abs(d["var_factor"] - 2.009) < 2e-3
    assert abs(d["y_gbar"] - 3.342) < 1e-3
    assert abs(d["patches_np4"] - 183) < 1.0
