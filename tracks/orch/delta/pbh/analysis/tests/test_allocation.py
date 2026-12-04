"""Allocation study (JOURNAL.md entries 6 onward). Criteria fixed there before the runs."""
import numpy as np
import pytest
from scipy import integrate
from scipy.special import ndtr

import allocation as al
import cases
import weights as wt

NREP = 200


def test_tail_strata_pieces():
    st = al.TailStrata(5.0, 11.0)
    assert st.k == 25 and abs(st.prob.sum() - ndtr(-5.0)) < 1e-20
    rng = np.random.default_rng(1)
    x = st.sample(rng, 3, 20000)
    assert x.min() >= st.edges[3] and x.max() < st.edges[4]
    exact_mean = integrate.quad(lambda v: v * wt.phi(v), st.edges[3], st.edges[4])[0] / st.prob[3]
    assert abs(x.mean() - exact_mean) < 5 * x.std() / np.sqrt(x.size)
    assert st.sample(rng, st.k - 1, 1000).min() >= 11.0
    p = st.pcoll(8.0, 0.2)
    s = 11
    ex = integrate.quad(lambda v: wt.phi(v) * ndtr((v - 8.0) / 0.2), st.edges[s], st.edges[s + 1], epsabs=0, epsrel=1e-12)[0]
    assert abs(p[s] * st.prob[s] / ex - 1.0) < 1e-8
    assert abs(al.oracle(st, 8.0, 0.2)["beta"] / ndtr(-8.0 / np.sqrt(1.04)) - 1.0) < 1e-6
    a = al.neyman(st.prob, p, 300, floor=2)
    assert a.sum() == 300 and a.min() >= 2
    d = al.TailDensity(st, a)
    nu = np.array([4.0, 5.1, 7.9, 12.0])
    assert d.g_over_phi(nu)[0] == 0.0 and np.allclose(d.g_over_phi(nu)[1:], d.c[[0, 11, 24]])


def test_single_patch_identity_and_interval():
    st = al.TailStrata(5.0, 11.0)
    ens = al.run_adaptive(np.random.default_rng(2), st, lambda v: ndtr((v - 8.0) / 0.2), 240)
    assert ens["n_s"].sum() == 240 and ens["n_s"].min() >= 2
    h = al.hybrid(st, ens)
    assert abs(h["wy"].mean() / h["direct"] - 1.0) < 1e-12
    assert 0.0 <= h["model"] < 0.3 * h["direct"]
    iv = al.all_intervals(h["wy"], h["stratum"], h["nstrata"], h["p_prior"], h["scale"])
    assert iv["anchored"][0] < iv["est"] < iv["anchored"][1]
    p = st.pcoll(8.0, 0.2)
    s_lo = al.truncation_index(st, p, 0.05)
    c = st.prob * p
    assert c[:s_lo].sum() <= 0.05 * c.sum() < c[:s_lo + 1].sum()


def test_oracle_factors_recorded():
    r = cases.alloc_oracle()
    for tau in (0.0, 0.05):
        rn = [row[tau]["r"] for row in r["rows"]]
        assert all(np.diff(rn) > 0)                            # the cost rises with the width
    assert all(row[0.05]["r"] < row[0.0]["r"] for row in r["rows"])
    assert all(row[0.05]["tail_share"] <= 0.05 for row in r["rows"])


GRID = [192, 384, 768, 1536]


@pytest.mark.parametrize("wc", [100, 200, 300])
@pytest.mark.parametrize("n_total", GRID)
def test_sigmoid_unbiased(wc, n_total):
    r = cases.alloc_sigmoid(wc, n_total, NREP)
    assert abs(r["mean_ratio"] - 1.0) < 3.0 * r["sem_ratio"] + 0.02, (r["mean_ratio"], r["sem_ratio"])


@pytest.mark.parametrize("wc", [100, 200, 300])
@pytest.mark.parametrize("n_total", GRID)
def test_sigmoid_coverage_anchored_all_counts(wc, n_total):
    r = cases.alloc_sigmoid(wc, n_total, NREP)
    assert r["cover_anchored"] >= 0.95, r["cover_anchored"]


@pytest.mark.parametrize("wc", [100, 200, 300])
def test_sigmoid_precision_at_recommended_count(wc):
    n_rec, need = cases.alloc_recommended(wc / 1000.0)
    if n_rec is None:
        pytest.skip(f"w_c = {wc / 1000}: {need:.0f} members needed, beyond the grid: outside the bound")
    r = cases.alloc_sigmoid(wc, n_rec, NREP)
    assert r["log10_std"] <= 0.15, (n_rec, r["log10_std"])
    assert r["cover_anchored"] >= 0.95


@pytest.mark.parametrize("wc", [100, 200])
def test_lattice_coverage_anchored(wc):
    n_rec, need = cases.alloc_recommended(wc / 1000.0)
    if n_rec is None:
        pytest.skip("beyond the grid")
    r = cases.alloc_lattice(64, wc, n_rec, NREP)
    assert abs(r["mean_ratio"] - 1.0) < 3.0 * r["sem_ratio"] + 0.02, (r["mean_ratio"], r["sem_ratio"])
    assert r["cover_anchored"] >= 0.95, r["cover_anchored"]
    assert abs(np.mean(r["sum_w"]) / r["reach"] - 1.0) < 1.0     # order of magnitude: reach probability (clipped lattice)


@pytest.mark.parametrize("wc", [100, 200])
def test_lattice_support_identity_and_bound(wc):
    """Independent check (checks/CHECK-2.3-2.6-3.3.md; DESIGN 14.2, 14.3): E_q[w N_in] = N_x Q(nu_lo) exactly
    for the open top stratum, and w <= N_x min phi/g. Predicted in JOURNAL entry 8."""
    n_rec, _ = cases.alloc_recommended(wc / 1000.0)
    r = cases.alloc_lattice(64, wc, n_rec, NREP)
    x = r["w_in"]
    assert abs(x.mean() - 1.0) < 3.0 * x.std(ddof=1) / np.sqrt(x.size), (x.mean(), x.std(ddof=1) / np.sqrt(x.size))
    assert r["w_max_over_bound"] <= 1.0 + 1e-12
