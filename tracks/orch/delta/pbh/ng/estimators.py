"""Power spectrum, bispectrum, f_NL and one-point cumulants on the periodic box (techpaper Secs. 1, 3, 6).

Conventions (techpaper Sec. 1): box of side L, N^3 cells, dx = L/N, k_n = 2 pi n/L,

    zt_n = dx^3 sum_j zeta(x_j) exp(-i k_n.x_j),          <zt_n zt_m^*> = L^3 delta_nm P(k_n),
    <zt_n1 zt_n2 zt_n3> = L^3 delta_{n1+n2+n3,0} B(k1,k2,k3),   B = (6/5) f_NL [P1 P2 + P2 P3 + P3 P1],
    calP(k) = k^3 P(k)/(2 pi^2).

Estimators:
    P^(b)        = sum_{n in b} |zt_n|^2 / (L^3 N_b)                       (shell b; also per distinct |n|^2)
    B^(b1,b2,b3) = sum_{n_i in b_i, n1+n2+n3=0} Re zt_n1 zt_n2 zt_n3 / (L^3 N_tri)
computed with one filtered map per shell, I_b(x) = sum_{n in b} zt_n exp(i k_n.x): sum_x I_b1 I_b2 I_b3 / G^3 is
the sum over closed triangles and the same with zt -> 1 is N_tri (ordered triples, n1 in b1, n2 in b2, n3 in b3).
The maps live on a reduced grid of G >= 3 m + 1 points per side (m = largest |n_i| kept), so that the product of
three maps closes only on n1 + n2 + n3 = 0 and never on a multiple of G (no aliased triangles).

The same sums with zt -> a function of |n|^2 give the EXACT averages over the lattice triangles of a bin of any
separable template: <P1 P2 + perm>, <P1 P2 P3>, the equilateral template. A template given as a function of
(k1, k2, k3) is averaged over the triangles by enumeration (small mode sets) or by sampling pairs.

Gaussian variance of a bin (derivation: ng/JOURNAL.md entry 2): Var B^ = s L^3 <P1 P2 P3> / N_tri, s = 6, 2, 1
for three, two, no equal shells; different bins are uncorrelated.

Nothing here knows about the code: fields are numpy arrays [N, N, N]; the axis order is irrelevant.
"""
import numpy as np

SIX_FIFTHS = 6.0 / 5.0


def good_size(nmin):
    """Smallest integer >= nmin of the form 2^a 3^b 5^c (even)."""
    n = int(nmin)
    while True:
        m = n
        for p in (2, 3, 5):
            while m % p == 0:
                m //= p
        if m == 1 and n % 2 == 0:
            return n
        n += 1


def unit_shell_edges2(nmax2, wide_from=None, wide_edges=()):
    """Bin edges in |n|^2: unit shells [(b - 1/2)^2, (b + 1/2)^2) for b = 1 .. , the last one closed at nmax2.
    With wide_from = b0 the unit shells stop below b0 - 1/2 and `wide_edges` (values of |n|, increasing, the
    first equal to b0 - 1/2) give the wider shells; the last edge is replaced by sqrt(nmax2) (inclusive)."""
    m = int(np.floor(np.sqrt(nmax2) + 1e-9))
    if wide_from is None:
        e = [(b - 0.5) ** 2 for b in range(1, m + 1)]
        # the last unit shell takes everything up to nmax2
        e.append(nmax2 + 0.5)
        return np.array(e)
    e = [(b - 0.5) ** 2 for b in range(1, wide_from)]
    e += [w * w for w in wide_edges[:-1]]
    e.append(nmax2 + 0.5)
    return np.array(e)


class BispecGrid:
    """Mode set, shells and closed-triangle sums of an N^3 box, band |n|^2 <= nmax2."""

    def __init__(self, n, box, nmax2, edges2=None, dtype=np.float64):
        self.n = int(n)
        self.box = float(box)
        self.nmax2 = int(nmax2)
        self.m = int(np.floor(np.sqrt(nmax2) + 1e-9))
        if 4 * self.m > self.n:
            # the square of a band-limited field must be alias-free on the mesh (local f_NL fields)
            pass
        self.g = good_size(3 * self.m + 1)
        self.dtype = dtype
        g = self.g
        f = np.rint(np.fft.fftfreq(g, 1.0 / g)).astype(np.int64)
        self.n2 = f[:, None, None] ** 2 + f[None, :, None] ** 2 + f[None, None, :] ** 2
        self.band = (self.n2 > 0) & (self.n2 <= self.nmax2)
        # do not keep the Nyquist plane of the reduced grid (cannot occur: m < g/2)
        assert self.m < g // 2
        self.edges2 = unit_shell_edges2(nmax2) if edges2 is None else np.asarray(edges2, float)
        self.nb = len(self.edges2) - 1
        b = np.searchsorted(self.edges2, self.n2.astype(float), side="right") - 1
        b[(~self.band) | (b >= self.nb)] = -1
        self.bin_of = b
        self.nmodes = np.array([(b == i).sum() for i in range(self.nb)])
        self.keff = np.array([np.sqrt(self.n2[b == i]).mean() if self.nmodes[i] else np.nan
                              for i in range(self.nb)]) * 2 * np.pi / self.box
        self.neff = self.keff * self.box / (2 * np.pi)
        # extraction indices: reduced-grid frequency -> index in the N grid
        self._src = np.where(f >= 0, f, f + self.n)
        self._keep = np.abs(f) <= self.m
        # multiplicity per |n|^2 (band only)
        self.count_n2 = np.bincount(self.n2[self.band].ravel(), minlength=self.nmax2 + 1).astype(float)
        self._ones = self._maps_of(np.ones((g, g, g)))
        tri, ntri = [], []
        full = self.tri_sums(self._ones, self._ones, self._ones, all_triples=True)
        for (i, j, k), v in full.items():
            if v > 0.5:
                tri.append((i, j, k))
                ntri.append(v)
        self.tri = np.array(tri, dtype=np.int64)
        self.ntri = np.array(ntri)
        i, j, k = self.tri.T
        self.sym = np.where((i == j) & (j == k), 6.0, np.where((i == j) | (j == k), 2.0, 1.0))

    # ------------------------------------------------------------------ modes
    def modes(self, field):
        """zt_n of the convention on the reduced grid (zero outside the band)."""
        field = np.asarray(field, float)
        n = self.n
        assert field.shape == (n, n, n)
        fk = np.fft.fftn(field) * (self.box / n) ** 3
        return self.reduce(fk)

    def reduce(self, fk):
        s = self._src
        out = fk[np.ix_(s, s, s)].copy()
        out[~self.band] = 0.0
        return out

    def power_fine(self, zk):
        """P per distinct |n|^2 (array of length nmax2 + 1; nan where no wave vector exists)."""
        s = np.bincount(self.n2[self.band].ravel(), weights=(np.abs(zk[self.band]) ** 2).ravel(),
                        minlength=self.nmax2 + 1)
        with np.errstate(invalid="ignore", divide="ignore"):
            return s / (self.count_n2 * self.box ** 3)

    def power_shell(self, pfine):
        """Shell average of a per-|n|^2 spectrum (weights: the multiplicities)."""
        out = np.empty(self.nb)
        n2 = np.arange(self.nmax2 + 1)
        b = np.searchsorted(self.edges2, n2.astype(float), side="right") - 1
        ok = self.count_n2 > 0
        for i in range(self.nb):
            sel = ok & (b == i)
            out[i] = np.sum(pfine[sel] * self.count_n2[sel]) / np.sum(self.count_n2[sel])
        return out

    def calp(self, p_shell):
        """Dimensionless spectrum k^3 P/(2 pi^2) at the shells' mean k."""
        return self.keff ** 3 * p_shell / (2 * np.pi ** 2)

    # ------------------------------------------------------------------ maps and triangle sums
    def _maps_of(self, zk):
        """Stack [nb, G^3] of the real maps I_b(x) = sum_{n in b} zk_n exp(i k.x)."""
        g = self.g
        out = np.empty((self.nb, g ** 3), dtype=self.dtype)
        for i in range(self.nb):
            out[i] = (np.fft.ifftn(np.where(self.bin_of == i, zk, 0.0)).real * g ** 3).ravel()
        return out

    def maps(self, zk):
        return self._maps_of(zk)

    def maps_fn(self, fn_n2):
        """Maps of a function of |n|^2 given as an array indexed by |n|^2."""
        v = np.zeros(self.n2.shape)
        v[self.band] = fn_n2[self.n2[self.band]]
        return self._maps_of(v)

    def tri_sums(self, a, b, c, all_triples=False):
        """sum_x a_i b_j c_k / G^3 for the triangles i <= j <= k (array), or for every i <= j <= k (dict)."""
        g3 = float(self.g) ** 3
        if all_triples:
            out = {}
            for i in range(self.nb):
                for j in range(i, self.nb):
                    p = a[i] * b[j]
                    v = c[j:] @ p / g3
                    for k in range(j, self.nb):
                        out[(i, j, k)] = v[k - j]
            return out
        out = np.empty(len(self.tri))
        last = None
        p = None
        for t, (i, j, k) in enumerate(self.tri):
            if (i, j) != last:
                p = a[i] * b[j]
                last = (i, j)
            out[t] = c[k] @ p / g3
        return out

    def bisum(self, zk):
        """S = sum over closed triangles of Re zt zt zt per bin (not normalised)."""
        mp = self._maps_of(zk)
        return self.tri_sums(mp, mp, mp)

    def bispectrum(self, zk):
        return self.bisum(zk) / (self.box ** 3 * self.ntri)

    # ------------------------------------------------------------------ models on the triangles
    def model(self, pfine):
        """Exact triangle averages for a spectrum given per |n|^2: dict with
        pp = <P1 P2 + P2 P3 + P3 P1>, ppp = <P1 P2 P3>, var = Gaussian variance of B^ (one member),
        t_local, t_equil = the templates at f_NL = 1."""
        p = np.nan_to_num(np.asarray(pfine, float))
        one = self._ones
        j = self.maps_fn(p)
        pp = (self.tri_sums(j, j, one) + self.tri_sums(j, one, j) + self.tri_sums(one, j, j)) / self.ntri
        ppp = self.tri_sums(j, j, j) / self.ntri
        a = self.maps_fn(np.cbrt(p))
        b = self.maps_fn(np.cbrt(p) ** 2)
        mix = (self.tri_sums(a, b, j) + self.tri_sums(a, j, b) + self.tri_sums(b, a, j)
               + self.tri_sums(b, j, a) + self.tri_sums(j, a, b) + self.tri_sums(j, b, a)) / self.ntri
        p23 = self.tri_sums(b, b, b) / self.ntri
        var = self.sym * self.box ** 3 * ppp / self.ntri
        return dict(pp=pp, ppp=ppp, var=var, t_local=SIX_FIFTHS * pp,
                    t_equil=3.0 * SIX_FIFTHS * (-pp - 2.0 * p23 + mix))

    def template_average(self, func, pfine=None, max_pairs=6_000_000, seed=1, weight="flat"):
        """Average of func(k1, k2, k3) (arrays, physical wave numbers) over the triangles of every bin, by
        enumeration of the pairs (n1, n2) of the band if there are at most max_pairs of them, else by
        max_pairs sampled pairs. Returns (average per triangle bin, number of triangles used per bin)."""
        idx = np.argwhere(self.band)
        g = self.g
        fr = np.rint(np.fft.fftfreq(g, 1.0 / g)).astype(np.int64)
        vec = fr[idx]                                   # [nmode, 3]
        nm = len(vec)
        bmode = self.bin_of[self.band]
        lut = {}
        for t, (i, j, k) in enumerate(self.tri):
            lut[(i, j, k)] = t
        acc = np.zeros(len(self.tri))
        cnt = np.zeros(len(self.tri))
        kf = 2 * np.pi / self.box
        code = np.full((self.nb + 1,) * 3, -1, dtype=np.int64)
        for (i, j, k), t in lut.items():
            for q in ((i, j, k), (i, k, j), (j, i, k), (j, k, i), (k, i, j), (k, j, i)):
                code[q] = t

        def chunk(i1, i2):
            v3 = -(vec[i1] + vec[i2])
            n2c = (v3 ** 2).sum(1)
            ok = (n2c > 0) & (n2c <= self.nmax2)
            if not ok.any():
                return
            i1, i2, v3, n2c = i1[ok], i2[ok], v3[ok], n2c[ok]
            b3 = np.searchsorted(self.edges2, n2c.astype(float), side="right") - 1
            t = code[bmode[i1], bmode[i2], b3]
            k1 = kf * np.sqrt((vec[i1] ** 2).sum(1))
            k2 = kf * np.sqrt((vec[i2] ** 2).sum(1))
            k3 = kf * np.sqrt(n2c)
            val = func(k1, k2, k3)
            sel = t >= 0
            np.add.at(acc, t[sel], val[sel])
            np.add.at(cnt, t[sel], 1.0)

        if nm * nm <= max_pairs:
            step = max(1, max_pairs // (8 * nm))
            ar = np.arange(nm)
            for s in range(0, nm, step):
                i1 = np.repeat(ar[s:s + step], nm)
                i2 = np.tile(ar, len(ar[s:s + step]))
                chunk(i1, i2)
        else:
            rng = np.random.default_rng(seed)
            done = 0
            while done < max_pairs:
                nn = min(2_000_000, max_pairs - done)
                chunk(rng.integers(0, nm, nn), rng.integers(0, nm, nn))
                done += nn
        with np.errstate(invalid="ignore", divide="ignore"):
            return acc / cnt, cnt

    # ------------------------------------------------------------------ selections of triangles
    def select(self, kind, **kw):
        """Boolean mask over the triangle bins. kind: 'all'; 'equil' (i = j = k); 'folded' (n_k within half a
        shell of n_i + n_j); 'squeezed' (n_j >= ratio * n_i, default ratio 3); 'range' (all three shells with
        lo <= n_eff <= hi)."""
        i, j, k = self.tri.T
        ne = self.neff
        if kind == "all":
            return np.ones(len(self.tri), bool)
        if kind == "equil":
            return (i == j) & (j == k)
        if kind == "folded":
            return np.abs(ne[k] - ne[i] - ne[j]) <= kw.get("tol", 0.5)
        if kind == "squeezed":
            return ne[j] >= kw.get("ratio", 3.0) * ne[i]
        if kind == "range":
            lo, hi = kw["lo"], kw["hi"]
            return (ne[i] >= lo) & (ne[k] <= hi)
        raise ValueError(kind)


# ---------------------------------------------------------------------- amplitudes
def fnl_bins(bhat, model):
    """f_NL per triangle bin through B = (6/5) f_NL <P1 P2 + perm> and its one-member Gaussian error."""
    return bhat / model["t_local"], np.sqrt(model["var"]) / np.abs(model["t_local"])


def template_amplitude(bhat, template, var, mask=None):
    """Inverse-variance amplitude of one template over the bins of `mask` and its one-member Gaussian error.
    bhat may be [members, bins]."""
    if mask is None:
        mask = np.ones(len(template), bool)
    mask = mask & np.isfinite(template) & (var > 0)
    w = template[mask] / var[mask]
    fisher = np.sum(template[mask] * w)
    return np.asarray(bhat)[..., mask] @ w / fisher, 1.0 / np.sqrt(fisher)


def joint_amplitudes(bhat, templates, var, mask=None):
    """Joint inverse-variance fit of several templates [ntemp, bins]; returns (amplitudes, covariance of one
    member)."""
    t = np.asarray(templates)
    if mask is None:
        mask = np.ones(t.shape[1], bool)
    mask = mask & np.all(np.isfinite(t), axis=0) & (var > 0)
    tw = t[:, mask] / var[mask]
    fish = tw @ t[:, mask].T
    cov = np.linalg.inv(fish)
    return (np.asarray(bhat)[..., mask] @ tw.T) @ cov, cov


def fisher_local_unbinned(grid, pfine):
    """Fisher information of f_NL^local of one member from every closed triangle of the band, without binning:
    F = sum_{ordered triples} B_1^2 / (6 L^3 P1 P2 P3), B_1 = (6/5)(P1 P2 + P2 P3 + P3 P1), so that
    B_1^2/(P1 P2 P3) = (36/25) [P1 P2/P3 + P2 P3/P1 + P3 P1/P2 + 2 (P1 + P2 + P3)]."""
    p = np.nan_to_num(np.asarray(pfine, float))
    with np.errstate(divide="ignore"):
        ip = np.where(p > 0, 1.0 / p, 0.0)

    def whole(fn):
        v = np.zeros(grid.n2.shape)
        sel = grid.band & (p[np.minimum(grid.n2, grid.nmax2)] > 0)
        v[sel] = fn[grid.n2[sel]]
        return np.fft.ifftn(v).real * grid.g ** 3

    one = whole(np.ones_like(p))
    j = whole(p)
    r = whole(ip)
    g3 = float(grid.g) ** 3
    s1 = np.sum(j * j * r) / g3
    s2 = np.sum(j * one * one) / g3
    return (36.0 / 25.0) * (3.0 * s1 + 6.0 * s2) / (6.0 * grid.box ** 3)


# ---------------------------------------------------------------------- one-point statistics
def moments(x):
    """Box moments of a map about its box mean: (variance, third, fourth central moment)."""
    d = np.asarray(x, float)
    d = d - d.mean()
    d2 = d * d
    return float(d2.mean()), float((d2 * d).mean()), float((d2 * d2).mean())


def cumulant_ratios(mom):
    """S3 = kappa3/sigma^4 and S4 = kappa4/sigma^6 from moments [members, 3] pooled over members, with the
    delete-one jackknife error over members. Returns dict(sigma2, S3, S4, and errors)."""
    mom = np.atleast_2d(np.asarray(mom, float))

    def ratios(m):
        v, m3, m4 = m
        return np.array([v, m3 / v ** 2, (m4 - 3 * v * v) / v ** 3, m3 / v ** 1.5, m4 / v ** 2 - 3.0])

    nmem = len(mom)
    full = ratios(mom.mean(0))
    out = dict(sigma2=full[0], S3=full[1], S4=full[2], skew=full[3], exkurt=full[4], members=nmem)
    if nmem > 1:
        tot = mom.sum(0)
        jk = np.array([ratios((tot - mom[i]) / (nmem - 1)) for i in range(nmem)])
        err = np.sqrt((nmem - 1) / nmem * ((jk - jk.mean(0)) ** 2).sum(0))
        out.update(sigma2_err=err[0], S3_err=err[1], S4_err=err[2], skew_err=err[3], exkurt_err=err[4])
    return out


def linear_filter_map(field, box, kernel):
    """Map of sum_n zt_n kernel(k_n) exp(i k.x) for a kernel of |k| (e.g. the C_l kernel G(k r))."""
    field = np.asarray(field, float)
    n = field.shape[0]
    f = np.fft.fftfreq(n, 1.0 / n)
    fz = np.fft.rfftfreq(n, 1.0 / n)
    kk = (2 * np.pi / box) * np.sqrt(f[:, None, None] ** 2 + f[None, :, None] ** 2 + fz[None, None, :] ** 2)
    return np.fft.irfftn(np.fft.rfftn(field) * kernel(kk), s=field.shape, axes=(0, 1, 2))
