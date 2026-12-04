"""T-a5, T-a6 (DESIGN.md 7.2). Criteria: JOURNAL.md entry 2."""
import numpy as np
import pytest

import cases
import peaks as pk


@pytest.mark.parametrize("n", [64, 128])
def test_ta5_planted_peaks(n):
    r = cases.ta5(n)
    assert r["n_found"] == 2
    for row in r["rows"]:
        f = row["fit"]
        assert f is not None
        assert f["dx_cells"] < 0.1
        assert abs(f["rm_rel"]) < 0.01
        assert abs(f["rshell_over_s"] - np.sqrt(2.0)) < 1e-4
        assert abs(f["q"] / row["q_exact"] - 1.0) < 1e-3
        assert f["type"] == 1
        p = row["polish"]
        assert p["dx_cells"] < 0.01 and abs(p["rm_rel"]) < 1e-3
        assert abs(p["cbl"] / row["cbl_exact"] - 1.0) < 1e-6
    assert abs(r["q_small_amplitude"] - 1.0) < 1e-3


def test_bbks_total_consistency():
    for gamma in (0.3, 0.6, 0.85):
        tot = pk.bbks_cumulative(-12.0, gamma, 1.0, nu_hi=14.0)
        assert abs(tot / pk.bbks_total(1.0) - 1.0) < 1e-6


def test_ta6_peak_density_fine_mesh():
    r = cases.ta6(128, 16, 48)
    sel = np.isin(r["nus"], [1.0, 2.0, 3.0])
    assert np.all(np.abs(r["pull"][sel]) < 3.0), (r["mean"], r["theory"], r["se"])
    assert abs(r["var_mean"] - 1.0) < 0.05


def test_ta6_coarse_mesh_recorded():
    r = cases.ta6(64, 16, 48)                       # measurement of the lattice bias; no criterion beyond sanity
    assert np.all(r["mean"][2:] / r["theory"][2:] > 0.8) and np.all(r["mean"][2:] / r["theory"][2:] < 1.1)
