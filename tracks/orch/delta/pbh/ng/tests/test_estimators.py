"""Fast checks of ng/estimators.py on small boxes (pytest; processor lane)."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import estimators as E  # noqa: E402
import synthetic as S  # noqa: E402


def brute_triangles(grid):
    """Count ordered closed triples per bin by enumeration."""
    g = grid.g
    fr = np.rint(np.fft.fftfreq(g, 1.0 / g)).astype(int)
    idx = np.argwhere(grid.band)
    vec = fr[idx]
    b = grid.bin_of[grid.band]
    cnt = {}
    look = {tuple(v): bb for v, bb in zip(map(tuple, vec), b)}
    for a in range(len(vec)):
        v3 = -(vec[a][None, :] + vec)
        for c in range(len(vec)):
            t = look.get(tuple(v3[c]))
            if t is None:
                continue
            key = (b[a], b[c], t)
            if key[0] <= key[1] <= key[2]:
                cnt[key] = cnt.get(key, 0) + 1
    return cnt


def test_triangle_counts_against_enumeration():
    grid = E.BispecGrid(16, 2 * np.pi, 9)
    cnt = brute_triangles(grid)
    assert len(cnt) == len(grid.tri)
    for (i, j, k), v in zip(map(tuple, grid.tri), grid.ntri):
        assert abs(cnt[(i, j, k)] - v) < 1e-6 * max(1.0, v), ((i, j, k), cnt[(i, j, k)], v)


def test_bisum_against_enumeration():
    rng = np.random.default_rng(3)
    grid = E.BispecGrid(16, 2 * np.pi, 9)
    f = rng.standard_normal((16, 16, 16))
    zk = grid.modes(f)
    s = grid.bisum(zk)
    g = grid.g
    fr = np.rint(np.fft.fftfreq(g, 1.0 / g)).astype(int)
    idx = np.argwhere(grid.band)
    vec = fr[idx]
    b = grid.bin_of[grid.band]
    val = zk[grid.band]
    look = {tuple(v): c for c, v in enumerate(map(tuple, vec))}
    ref = {}
    for a in range(len(vec)):
        for c in range(len(vec)):
            t = look.get(tuple(-(vec[a] + vec[c])))
            if t is None:
                continue
            key = (b[a], b[c], b[t])
            if key[0] <= key[1] <= key[2]:
                ref[key] = ref.get(key, 0.0) + (val[a] * val[c] * val[t]).real
    for (i, j, k), v in zip(map(tuple, grid.tri), s):
        assert abs(ref[(i, j, k)] - v) < 1e-9 * (abs(v) + 1e-12 + abs(ref[(i, j, k)])), (i, j, k)


def test_parseval_and_power_normalisation():
    rng = np.random.default_rng(5)
    n, box = 16, 3.0
    grid = E.BispecGrid(n, box, 16)
    pfine = np.full(17, 0.7)
    acc = 0
    for _ in range(40):
        acc = acc + grid.power_fine(grid.modes(S.gaussian_field(n, box, pfine, rng)))
    ok = grid.count_n2 > 0
    mean = np.sum((acc / 40)[ok] * grid.count_n2[ok]) / grid.count_n2[ok].sum()
    nind = 40 * grid.count_n2[ok].sum() / 2
    assert abs(mean / 0.7 - 1) < 4 / np.sqrt(nind)


def test_model_averages_flat_spectrum():
    grid = E.BispecGrid(16, 2 * np.pi, 9)
    m = grid.model(np.full(10, 2.0))
    assert np.allclose(m["pp"], 12.0) and np.allclose(m["ppp"], 8.0)
    assert np.allclose(m["t_equil"], 3.6 * 4.0)          # equals the local template for a flat spectrum
    f = lambda k1, k2, k3: k1 * k2 * k3
    avg, cnt = grid.template_average(f)
    assert np.allclose(cnt, grid.ntri * 6.0 / grid.sym)      # every ordering of the three shells is visited


def test_template_average_matches_separable():
    grid = E.BispecGrid(16, 2 * np.pi, 9)
    p = 1.0 / (1.0 + np.arange(10.0)) ** 1.5
    m = grid.model(p)
    kf = 2 * np.pi / grid.box
    pk = lambda k: 1.0 / (1.0 + (k / kf) ** 2) ** 1.5
    avg, _ = grid.template_average(lambda a, b, c: 1.2 * (pk(a) * pk(b) + pk(b) * pk(c) + pk(c) * pk(a)))
    assert np.allclose(avg, m["t_local"], rtol=1e-10)


def test_fisher_binned_below_unbinned():
    grid = E.BispecGrid(16, 2 * np.pi, 9)
    p = 1.0 / (1.0 + np.arange(10.0)) ** 1.5
    m = grid.model(p)
    fb = np.sum(m["t_local"] ** 2 / m["var"])
    fu = E.fisher_local_unbinned(grid, p)
    assert fb <= fu * (1 + 1e-9) and fb > 0.8 * fu


def test_local_onepoint_exact():
    rng = np.random.default_rng(11)
    g = 0.2 * rng.standard_normal(4_000_000)
    x = S.local_map(g, 2.5)
    var, s3, s4 = S.local_onepoint_exact(0.04, 2.5)
    v, m3, m4 = E.moments(x)
    assert abs(v / var - 1) < 0.01 and abs(m3 / v ** 2 / s3 - 1) < 0.03 and abs((m4 - 3 * v * v) / v ** 3 / s4 - 1) < 0.1
