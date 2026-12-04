"""T-a4 (DESIGN.md 7.2, 13.4). Criteria: JOURNAL.md entry 2."""
import numpy as np

import cases


def test_ta4_fourth_order():
    a, b = cases.ta4(64, 4), cases.ta4(128, 4)
    for key in ("err_cr", "err_cw", "err_ricci", "err_ricci_flat"):
        ratio = a[key] / b[key]
        assert 12.0 < ratio < 20.0, (key, a[key], b[key], ratio)
    assert b["err_cr"] < 1e-3 and b["err_cw"] < 1e-3
    assert a["diff_general_flat"] / b["diff_general_flat"] > 12.0          # two discretisations of (2.2)


def test_ta4_tensor_diagnostic_is_finite():
    r = cases.ta4_tensor(64)
    assert np.all(np.isfinite(r["dcr_max"])) and np.all(np.isfinite(r["dcw_max"]))
