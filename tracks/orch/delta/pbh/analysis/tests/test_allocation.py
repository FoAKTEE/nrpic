"""Allocation study (JOURNAL.md entries 6 onward). Criteria fixed there before the runs."""
import numpy as np
import pytest
from scipy import integrate
from scipy.special import ndtr

import allocation as al
import cases
import weights as wt

NREP = 200
# members per amplitude judged for each width: fixed in JOURNAL entry 7 after the scan of entry 6
RECOMMENDED = {100: 192, 200: 384, 300: 1536}
LATTICE = {100: 192, 200: 384}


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
    wy, wst = al.single_patch_wy(st, ens)
    direct = np.sum(st.prob * ens["k_s"] / ens["n_s"])
    assert abs(wy.mean() / direct - 1.0) < 1e-12
    iv = al.all_intervals(wy, ens["stratum"], st.k, st.pcoll(*ens["fit"]), wst)
    assert iv["anchored"][0] < iv["est"] < iv["anchored"][1]
    assert iv["jeffreys"][1] > iv["anchored"][1]              # without the model the empty low strata dominate


def test_oracle_factors_recorded():
    r = cases.alloc_oracle()
    rn = [row["r_neyman"] for row in r["rows"]]
    assert all(np.diff(rn) > 0)                                # the cost rises with the width
    assert all(row["r_equal"] > row["r_neyman"] for row in r["rows"])


@pytest.mark.parametrize("wc", [100, 200, 300])
@pytest.mark.parametrize("n_total", [192, 384, 768, 1536])
def test_sigmoid_unbiased(wc, n_total):
    r = cases.alloc_sigmoid(wc, n_total, NREP)
    assert abs(r["mean_ratio"] - 1.0) < 3.0 * r["sem_ratio"] + 0.02, (r["mean_ratio"], r["sem_ratio"])


@pytest.mark.parametrize("wc", [100, 200, 300])
def test_sigmoid_coverage_anchored(wc):
    r = cases.alloc_sigmoid(wc, RECOMMENDED[wc], NREP)
    assert r["cover_anchored"] >= 0.95, r["cover_anchored"]
    assert r["log10_std"] <= 0.15, r["log10_std"]


@pytest.mark.parametrize("wc", [100, 200, 300])
@pytest.mark.parametrize("n_total", [192, 384, 768, 1536])
def test_sigmoid_coverage_anchored_all_counts(wc, n_total):
    r = cases.alloc_sigmoid(wc, n_total, NREP)
    assert r["cover_anchored"] >= 0.95, r["cover_anchored"]


@pytest.mark.parametrize("wc", sorted(LATTICE))
def test_lattice_coverage_anchored(wc):
    r = cases.alloc_lattice(64, wc, LATTICE[wc], NREP)
    assert abs(r["mean_ratio"] - 1.0) < 3.0 * r["sem_ratio"] + 0.02, (r["mean_ratio"], r["sem_ratio"])
    assert r["cover_anchored"] >= 0.95, r["cover_anchored"]
