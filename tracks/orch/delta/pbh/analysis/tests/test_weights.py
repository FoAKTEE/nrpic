"""I0 (DESIGN.md 3.5, P-0 of 6.2). Criteria and the clauses predicted to fail as written: JOURNAL.md entry 2."""
import numpy as np
import pytest

import cases

MESHES = [64, 128]
NFIELD = 320


@pytest.mark.parametrize("n", [32, 64])
def test_shift_bookkeeping(n):
    r = cases.i0_bookkeeping(n)
    assert r["err_shift"] < 1e-12 and r["err_centre"] < 1e-12 and r["err_target"] < 1e-12
    assert abs(r["kappa0"] - 1.0) < 1e-12 and abs(r["norm"] - 1.0) < 1e-12
    assert "twin_error" not in r, r.get("twin_error")
    assert r["twin_modes_equal"]
    tol = 4.0 / np.sqrt(r["nmodes"])       # restated after the first pass (JOURNAL entry 4): 5 per cent ignored the sample size
    assert abs(r["twin_var_a"] - 1.0) < tol and abs(r["twin_var_b"] - 1.0) < tol and r["twin_corr_ab"] < tol


@pytest.mark.parametrize("n", MESHES)
def test_i0_mixture_unbiased(n):
    r = cases.i0(n, NFIELD)
    for row in r["W"]["rows"]:
        assert abs(row["pull"]) < 3.0, row
    for v in (4, 6, 8):
        assert abs(r[f"F{v}"]["rows"][0]["pull"]) < 3.0, r[f"F{v}"]["rows"][0]


@pytest.mark.parametrize("n", MESHES)
def test_i0_sum_of_weights(n):
    r = cases.i0(n, NFIELD)
    for key in ("W", "F4", "F6", "F8"):
        assert abs(r[key]["sum_w"] - 1.0) < 3.0 * r[key]["sum_w_se"], (key, r[key]["sum_w"], r[key]["sum_w_se"])


@pytest.mark.parametrize("n", MESHES)
def test_i0_brute_force_nu4(n):
    r = cases.i0(n, NFIELD)
    assert abs(r["B"]["rows"][0]["pull"]) < 3.0
    assert abs(r["B"]["var_nu0"] - 1.0) < 0.3


@pytest.mark.parametrize("n", MESHES)
def test_i0_neff_focused(n):
    r = cases.i0(n, NFIELD)
    for v in (4, 6, 8):
        assert r[f"F{v}"]["rows"][0]["neff_over_n"] > 0.2, (v, r[f"F{v}"]["rows"][0]["neff_over_n"])


@pytest.mark.xfail(reason="JOURNAL entry 2: with seven strata the clause n_eff/n > 0.2 of I0 is predicted to fail "
                          "as written (n counts all members)", strict=False)
@pytest.mark.parametrize("n", MESHES)
def test_i0_neff_clause_as_written_wide(n):
    r = cases.i0(n, NFIELD)
    assert all(row["neff_over_n"] > 0.2 for row in r["W"]["rows"])


@pytest.mark.parametrize("n", MESHES)
def test_i0_plain_weight_fails(n):
    """The plain weight must fail visibly at nu = 6 and 8: by its variance (n_eff/n < 0.01) or, as predicted in
    the journal, by an estimate far from the truth."""
    r = cases.i0(n, NFIELD)
    for row in r["W"]["rows"][1:]:
        assert row["plain_neff_over_n"] < 0.01 or abs(row["plain_pull"]) > 3.0 or row["plain_ratio"] < 0.1, row


@pytest.mark.xfail(reason="JOURNAL entry 2: P-0's clause 'the plain weight's n_eff/n is below 0.01' is predicted "
                          "to fail as written: the sample holds none of the rare heavy members", strict=False)
@pytest.mark.parametrize("n", MESHES)
def test_i0_plain_weight_clause_as_written(n):
    r = cases.i0(n, NFIELD)
    assert all(row["plain_neff_over_n"] < 0.01 for row in r["W"]["rows"])


@pytest.mark.parametrize("n", MESHES)
def test_i0_strata_alone(n):
    """Without unconditioned members: still unbiased for thresholds inside the support; the sum of weights is
    the probability that the box reaches the support, not 1."""
    r = cases.i0(n, NFIELD)
    s = r["S"]
    for row in s["rows"]:
        assert abs(row["pull"]) < 3.0, row
    assert s["sum_w"] < 0.5
    ratio = s["sum_w"] / s["npk_gt5_box"]
    assert 0.6 < ratio < 1.05, (s["sum_w"], s["sum_w_se"], s["npk_gt5_box"])


@pytest.mark.parametrize("n", MESHES)
def test_i0_weight_sum_is_reach_probability(n):
    """JOURNAL entry 4: the conditioned members' share of the weight sum is P_p(the box reaches the stratum),
    i.e. the expected number of lattice maxima above its lower edge (Bardeen et al. with the clipping estimate)."""
    r, t = cases.i0(n, NFIELD), cases.i0_reach(n, NFIELD)
    th5 = t["theory5"]["npk_clipped"]
    assert abs(t["sum_w"] - th5) < 3.0 * t["sum_w_se"] + 0.25 * th5, (t["sum_w"], t["sum_w_se"], t["theory5"])
    assert abs(t["row6"]["pull"]) < 3.0
    for v in (6, 8):
        th = t[f"theory{v}"]["npk_clipped"]
        f = r[f"F{v}"]
        assert abs(f["sum_w_cond"] - th) < 3.0 * f["sum_w_cond_se"] + 0.25 * th, (v, f["sum_w_cond"], f["sum_w_cond_se"], th)
