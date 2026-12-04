"""T-a8 (DESIGN.md 7.2). Criteria: JOURNAL.md entry 2."""
import numpy as np
import pytest

import abundance as ab
import cases


def test_estimator_by_hand():
    # three members, two bins, N_H = 2: beta_b = (1/2)(1/3) sum_i w_i Y_ib
    w = np.array([0.5, 2.0, 1.0])
    masses = [[0.2, 0.25, 1.5], [], [0.3]]
    y = ab.member_bin_sums(masses, [0.1, 1.0, 10.0])
    assert np.allclose(y, [[0.45, 1.5], [0, 0], [0.3, 0]])
    e = ab.estimate(w, y, np.array([0, 0, 1]), n_h=2.0)
    assert np.allclose(e["beta"], [(0.5 * 0.45 + 0.3) / 6.0, 0.75 / 6.0])
    assert list(e["n_events"]) == [2, 1]
    assert abs(ab.n_hubble(8.0, 2.0) - 64.0 / (4.0 * np.pi / 3.0)) < 1e-12
    assert abs(ab.peak_contribution(0.5, 4.0, at="formation") - 1.0) < 1e-15
    t = ab.class_table([0, 0, 1], ["ok", "N", "T"])
    assert list(t["N"]) == [1, 0] and list(t["T"]) == [0, 1] and list(t["ok"]) == [1, 0]


@pytest.mark.parametrize("i", [0, 1, 2])
def test_ta8_sigmoid_one_seed_within_3se(i):
    row = cases.ta8(200)["rows"][i]                       # w_c = 0.1, 0.2, 0.3
    assert abs(row["pull"]) < 3.0, (row["w_c"], row["pull"])


@pytest.mark.parametrize("i", [0, 1, 2])
def test_ta8_sigmoid_unbiased_over_replicas(i):
    row = cases.ta8(200)["rows"][i]
    assert abs(row["rep_mean"] - row["exact"]) < 3.0 * row["rep_sem"], row["w_c"]
    assert abs(row["exact"] / row["exact_full"] - 1.0) < 1e-6                              # the strata cover the integrand


def test_ta8_variant_recorded():
    for per in (16, 64):                                  # measurement (JOURNAL entry 3); only sanity is asserted
        for row in cases.ta8v(200, per)["rows"]:
            assert abs(row["rep_mean"] - row["exact"]) < 4.0 * row["rep_sem"]


def test_ta8_zero_event_bound():
    r = cases.ta8(200)
    row = r["rows"][0]                                    # w_c = 0.1: the lowest stratum [5, 6) has no event
    assert row["events_s"][0] == 0
    assert abs(row["p_upper95_s"][0] - 3.0 / r["per"]) < 1e-15
    for n in (16, 32, 100):                               # coverage of the rule of three
        assert (1.0 - ab.rule_of_three(n)) ** n < 0.05
