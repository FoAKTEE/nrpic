"""The estimator of the mass fraction and its error: DESIGN.md (2.8), section 2.6, 3.3.

    beta_b = (1/N_H*) (1/n) sum_i w_i Y_ib,      Y_ib = sum over collapsing peaks p of member i with M_p in bin b of M_p/M_H*,
    N_H*   = V k_*^3 / (4 pi/3)                  (comoving Hubble volumes in the box at the reference time).

Members are independent; peaks within a member are not. Error: stratified sample variance of w Y (deterministic
allocation of the strata), var = sum_s n_s var_s(wY) / n^2; reported with n_eff = (sum wY)^2 / sum (wY)^2, the rule
of three for strata without events, and a bootstrap over members within strata for log10 beta.
Members of class N (stopped by the guard or non-finite) stay in n with Y = 0 and are counted; class T (regions
whose homogeneous trajectory never reaches phi_e) is a channel of its own, reported as a weighted number density.

Checked here against DESIGN (2.8) (JOURNAL.md entry 1): (2.8) is the PBH mass over the radiation energy with BOTH
referred to the reference time a_* (PBHs redshift as matter). The usual beta "at formation" of a peak that
re-enters at a_m is larger by a_m/a_* = sqrt(M_H(r_m)/M_H*) (`peak_contribution(..., at="formation")`); the
conversion f_PBH = 3.8e8 beta (M/M_sun)^(-1/2) quoted in DESIGN 2.6 assumes the formation convention [TO VERIFY K7].
"""
import numpy as np
from scipy import optimize
from scipy.special import ndtr, log_ndtr


def n_hubble(volume, k_star):
    return volume * k_star ** 3 / (4.0 * np.pi / 3.0)


def peak_contribution(mass_ratio, mh_ratio=1.0, at="reference"):
    """Contribution of one collapsing peak to Y: M_p/M_H* (`reference`, the convention of (2.8)) or
    (M_p/M_H*) sqrt(M_H(r_m)/M_H*) (`formation`)."""
    if at == "reference":
        return np.asarray(mass_ratio, float)
    if at == "formation":
        return np.asarray(mass_ratio, float) * np.sqrt(np.asarray(mh_ratio, float))
    raise ValueError(at)


def member_bin_sums(mass_lists, edges, contrib_lists=None):
    """Y (n, nbins): per member the sum of contributions of its peaks whose mass falls in [edges_b, edges_b+1)."""
    nb = len(edges) - 1
    y = np.zeros((len(mass_lists), nb))
    for i, m in enumerate(mass_lists):
        m = np.asarray(m, float)
        c = m if contrib_lists is None else np.asarray(contrib_lists[i], float)
        if m.size:
            b = np.searchsorted(edges, m, side="right") - 1
            ok = (b >= 0) & (b < nb)
            np.add.at(y[i], b[ok], c[ok])
    return y


def rule_of_three(n):
    """95 per cent upper bound on a probability after n trials without an event: 3/n ((1 - 3/n)^n -> e^-3 = 0.0498)."""
    return 3.0 / np.asarray(n, float)


def estimate(w, y, stratum, n_h=1.0):
    """w (n,), y (n,) or (n, nbins), stratum (n,) integer labels. Returns a dict of arrays over bins:
    beta, se, n_eff, n_events (members with Y > 0), and per stratum: labels, n_s, events_s (ns, nbins),
    p_upper95_s (rule of three where a stratum has no event, else nan)."""
    w = np.asarray(w, float)
    y = np.asarray(y, float)
    one = y.ndim == 1
    y2 = y[:, None] if one else y
    wy = w[:, None] * y2
    n = w.size
    labels = np.unique(stratum)
    var = np.zeros(y2.shape[1])
    ns, ev = [], []
    gmean = wy.mean(0)
    for s in labels:
        sel = stratum == s
        k = int(sel.sum())
        ns.append(k)
        ev.append((y2[sel] > 0).sum(0))
        if k > 1:
            var += k * wy[sel].var(0, ddof=1)
        else:
            var += ((wy[sel] - gmean) ** 2).sum(0)
    ns, ev = np.array(ns), np.array(ev)
    ssum, ssq = wy.sum(0), (wy ** 2).sum(0)
    with np.errstate(invalid="ignore", divide="ignore"):
        neff = np.where(ssq > 0, ssum ** 2 / ssq, 0.0)
    out = dict(beta=gmean / n_h, se=np.sqrt(var) / n / n_h, n_eff=neff, n=n, n_events=(y2 > 0).sum(0),
               strata=labels, n_s=ns, events_s=ev,
               p_upper95_s=np.where(ev == 0, rule_of_three(ns)[:, None], np.nan))
    if one:
        for k in ("beta", "se", "n_eff", "n_events"):
            out[k] = out[k][0]
        out["events_s"], out["p_upper95_s"] = out["events_s"][:, 0], out["p_upper95_s"][:, 0]
    return out


def beta_upper_zero(w, stratum, y_event, n_h=1.0):
    """Upper bound on beta of a bin WITHOUT any event [JUDGEMENT, conservative]: every stratum's event probability
    at its rule-of-three bound, each event carrying at most max_s(w) y_event:
    sum_s (n_s/n) (3/n_s) max_{i in s} w_i y_event / N_H = (3/n) sum_s max_s(w) y_event / N_H."""
    w = np.asarray(w, float)
    tot = sum(float(w[stratum == s].max()) for s in np.unique(stratum))
    return 3.0 / w.size * tot * y_event / n_h


def bootstrap_log10(w, y, stratum, n_h=1.0, nboot=2000, rng=None, q=(0.16, 0.5, 0.84)):
    """Bootstrap over members within strata of log10 beta (y (n,)). Returns dict(quantiles, frac_zero)."""
    rng = np.random.default_rng(0) if rng is None else rng
    wy = np.asarray(w, float) * np.asarray(y, float)
    n = wy.size
    tot = np.zeros(nboot)
    for s in np.unique(stratum):
        v = wy[stratum == s]
        tot += v[rng.integers(0, v.size, size=(nboot, v.size))].sum(1)
    b = tot / n / n_h
    pos = b > 0
    return dict(quantiles=np.quantile(np.log10(b[pos]), q) if pos.any() else np.full(len(q), np.nan),
                frac_zero=float(1.0 - pos.mean()), q=q)


def class_table(stratum, cls):
    """Counts per stratum of the member classes ('ok', 'N', 'T', ...): dict label -> array over np.unique(stratum).
    Nothing is dropped: N members keep Y = 0 in `estimate`."""
    stratum, cls = np.asarray(stratum), np.asarray(cls)
    labels = np.unique(stratum)
    return dict(strata=labels, **{str(c): np.array([int(np.sum((stratum == s) & (cls == c))) for s in labels])
                                  for c in np.unique(cls)})


def number_density(w, counts, stratum, volume):
    """Weighted number density of regions (class T, or peaks): estimate of E_p[count]/V with its error."""
    e = estimate(w, np.asarray(counts, float), stratum, n_h=volume)
    return e["beta"], e["se"]


# ------------------------------------------------------------------------------------------------ p_coll(nu)
def p_coll_curve(nu_t, collapsed, edges):
    """Fraction of collapsing members per bin of nu_t with the Wilson 68 per cent interval."""
    nu_t, collapsed = np.asarray(nu_t, float), np.asarray(collapsed, bool)
    k = np.array([collapsed[(nu_t >= a) & (nu_t < b)].sum() for a, b in zip(edges[:-1], edges[1:])], float)
    n = np.array([((nu_t >= a) & (nu_t < b)).sum() for a, b in zip(edges[:-1], edges[1:])], float)
    with np.errstate(invalid="ignore", divide="ignore"):
        p = k / n
        z = 1.0
        mid = (k + 0.5 * z * z) / (n + z * z)
        half = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return dict(nu=0.5 * (np.asarray(edges[:-1]) + np.asarray(edges[1:])), p=p, lo=mid - half, hi=mid + half, n=n, k=k)


def fit_probit(nu_t, collapsed, start=None):
    """Maximum-likelihood fit of p_coll(nu) = Phi((nu - nu_c)/w_c). Returns dict(nu_c, w_c, cov (2x2), beta_patch
    = Q(nu_c/sqrt(1 + w_c^2)), the single-patch probability of DESIGN 3.3)."""
    nu_t, c = np.asarray(nu_t, float), np.asarray(collapsed, bool)
    if start is None:
        start = (0.5 * (nu_t[c].min() + nu_t[~c].max()) if c.any() and (~c).any() else np.median(nu_t), np.log(0.3))

    def nll(p):
        t = (nu_t - p[0]) / np.exp(p[1])
        return -(log_ndtr(t[c]).sum() + log_ndtr(-t[~c]).sum())

    res = optimize.minimize(nll, start, method="Nelder-Mead", options=dict(xatol=1e-7, fatol=1e-10, maxiter=4000))
    p = res.x
    # numerical Hessian in (nu_c, ln w_c)
    hmat = np.empty((2, 2))
    d = np.array([1e-3, 1e-3])
    for i in range(2):
        for j in range(2):
            ei, ej = np.eye(2)[i] * d[i], np.eye(2)[j] * d[j]
            hmat[i, j] = (nll(p + ei + ej) - nll(p + ei - ej) - nll(p - ei + ej) + nll(p - ei - ej)) / (4 * d[i] * d[j])
    try:
        cov = np.linalg.inv(hmat)
    except np.linalg.LinAlgError:
        cov = np.full((2, 2), np.nan)
    wc = float(np.exp(p[1]))
    return dict(nu_c=float(p[0]), w_c=wc, cov_nuc_lnwc=cov, beta_patch=float(ndtr(-p[0] / np.sqrt(1 + wc * wc))),
                success=bool(res.success))


def beta_patch_exact(nu_c, w_c):
    """int phi(nu) Phi((nu - nu_c)/w_c) dnu = Q(nu_c / sqrt(1 + w_c^2))."""
    return float(ndtr(-nu_c / np.sqrt(1.0 + w_c * w_c)))
