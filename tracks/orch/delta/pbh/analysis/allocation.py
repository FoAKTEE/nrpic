"""Member allocation with honest error bars for the importance-sampled abundance (study ordered after phase A;
JOURNAL.md entries 6 onward; orchestrator's journal entry 22).

Why phase A's layout failed (T-a8): members uniform in nu inside unit strata carry weights phi/g that fall by
e^-nu across a stratum, the strata were filled equally, and the estimate hung on rare collapses of heavy members
that the sample variance cannot see. The scheme here removes each cause:

1. **Tail strata.** Narrow strata [e_s, e_s+1) (width 0.25) plus an open last one [e_K, inf); INSIDE a stratum the
   target nu_t is drawn from the Gaussian tail itself (phi restricted to the stratum). Then g/phi is constant on a
   stratum, c_s = (n_s/n)/P_s with P_s = Q(e_s) - Q(e_s+1): a single patch has ONE weight per stratum and the
   estimator is a sum of binomials, beta = sum_s P_s k_s/n_s. On the lattice the mixture weight (3.3) becomes
   w = N_x / sum_x c_{s(nu_x)}, which varies only with the number of cells in the top occupied stratum.
2. **Neyman allocation on a fitted sigmoid.** n_s proportional to P_s sqrt(p_s (1 - p_s)), with p_s from a probit
   fit p_coll = Phi((nu - nu_c)/w_c) of the members so far, refitted every batch.
2b. **Direct above, model below (revision of JOURNAL entry 7).** The strata that together hold at most the share
   tau (5 per cent) of the fitted sum are NOT sampled beyond scouting: there P_s is 1e3 to 1e7 times beta and a
   member collapses with probability 1e-4 or less, so a direct sum is carried by single giant events. Their
   share is taken from the fitted sigmoid and quoted; the rest is the direct sum. tau = 0 is the model-free
   estimator, tau = 1 the pure fit.
3. **Anchored interval.** Per stratum the event probability gets the posterior Beta(k + m0 p0, n - k + m0 (1 - p0))
   with ONE pseudo-observation (m0 = 1) at the fitted probability p0 of the stratum; the event sizes (w Y of the
   members with Y > 0) are resampled; a stratum without events borrows the size of the nearest stratum with
   events, scaled by the mean weights. The interval is the central 99.73 per cent range of
   sum_s (n_s/n) p_s m_s ("3 sigma equivalent"). For a single patch this is sum_s P_s Beta_s. A stratum with no
   event then still carries an upper bound, which is what the plain standard error lacks.

Everything is [JUDGEMENT] of this study, tested on the synthetic sigmoid and on the I0 lattice set-up
(cases.alloc_*), not on a run.
"""
import numpy as np
from scipy import optimize
from scipy.special import log_ndtr, ndtr, ndtri

NSIG3 = (0.00134989803163, 0.99865010196837)        # central 99.73 per cent


# ------------------------------------------------------------------------------------------------ tail strata
class TailStrata:
    """Edges e_0 < ... < e_K; strata s = 0..K-1 are [e_s, e_s+1), stratum K is [e_K, inf)."""

    def __init__(self, lo, hi, width=0.25):
        self.edges = np.arange(lo, hi + 1e-9, width)
        self.q = ndtr(-self.edges)                              # Q(e_s)
        self.prob = np.concatenate([self.q[:-1] - self.q[1:], [self.q[-1]]])
        self.k = self.edges.size

    def stratum_of(self, nu):
        """Index of the stratum of nu, -1 below the first edge."""
        return np.searchsorted(self.edges, np.asarray(nu, float), side="right") - 1

    def sample(self, rng, s, size):
        """nu_t from phi restricted to stratum s (inverse survival function; exact in the far tail)."""
        qhi = self.q[s + 1] if s + 1 < self.k else 0.0
        u = rng.random(size)
        return -ndtri(qhi + u * (self.q[s] - qhi))

    def pcoll(self, nu_c, w_c, nquad=24):
        """Mean of Phi((nu - nu_c)/w_c) over each stratum under phi (Gauss-Legendre in the survival variable)."""
        x, wq = np.polynomial.legendre.leggauss(nquad)
        u = 0.5 * (x + 1.0)
        out = np.empty(self.k)
        for s in range(self.k):
            qhi = self.q[s + 1] if s + 1 < self.k else 0.0
            nu = -ndtri(qhi + u * (self.q[s] - qhi))
            out[s] = 0.5 * np.sum(wq * ndtr((nu - nu_c) / w_c))
        return out


def neyman(prob, p, n, floor=0):
    """Integer allocation of n members proportional to P_s sqrt(p_s (1 - p_s)) (largest remainders), at least
    `floor` each."""
    score = prob * np.sqrt(np.clip(p * (1.0 - p), 0.0, None))
    base = np.full(prob.size, floor)
    rest = n - base.sum()
    if rest < 0:
        raise ValueError("fewer members than the floor needs")
    if score.sum() <= 0:
        score = np.ones_like(score)
    x = rest * score / score.sum()
    add = np.floor(x).astype(int)
    rem = rest - add.sum()
    if rem > 0:
        add[np.argsort(-(x - add))[:rem]] += 1
    return base + add


def truncation_index(strata, p, tau):
    """Largest s_lo such that the strata below it hold at most the share tau of sum_s P_s p_s."""
    c = strata.prob * p
    below = np.concatenate([[0.0], np.cumsum(c)[:-1]])
    return int(np.max(np.nonzero(below <= tau * c.sum())[0]))


def oracle(strata, nu_c, w_c, tau=0.0):
    """With the true sigmoid known: beta inside the strata, the Neyman variance factor R of the DIRECT part
    (strata from s_lo(tau) up; relative variance of the estimate = R/n, relative to the whole beta), the share
    left to the model below s_lo, and the equal-allocation factor for comparison."""
    p = strata.pcoll(nu_c, w_c)
    beta = float(np.sum(strata.prob * p))
    s_lo = truncation_index(strata, p, tau)
    sd = (strata.prob * np.sqrt(p * (1.0 - p)))[s_lo:]
    return dict(p=p, beta=beta, r_neyman=float(sd.sum() ** 2 / beta ** 2),
                r_equal=float(sd.size * np.sum(sd ** 2) / beta ** 2), s_lo=s_lo, nu_lo=float(strata.edges[s_lo]),
                tail_share=float(np.sum((strata.prob * p)[:s_lo]) / beta), p_lo=float(p[s_lo]),
                nu_star=float(strata.edges[int(np.argmax(strata.prob * p))]))


# ------------------------------------------------------------------------------------------------ probit fit
def fit_probit_map(nu, hit, ln_w0=np.log(0.2), ln_w_sd=1.0):
    """Probit fit p = Phi((nu - nu_c)/w) with a weak normal prior on ln w (keeps w finite when the two classes
    separate completely). Returns (nu_c, w)."""
    nu, hit = np.asarray(nu, float), np.asarray(hit, bool)
    if not hit.any() or hit.all():
        return (float(nu.max() + 0.5), 0.3) if not hit.any() else (float(nu.min() - 0.5), 0.3)
    start = np.array([0.5 * (nu[hit].min() + nu[~hit].max()), ln_w0])

    def nll(par):
        t = (nu - par[0]) / np.exp(par[1])
        return -(log_ndtr(t[hit]).sum() + log_ndtr(-t[~hit]).sum()) + 0.5 * ((par[1] - ln_w0) / ln_w_sd) ** 2

    res = optimize.minimize(nll, start, method="Nelder-Mead", options=dict(xatol=1e-5, fatol=1e-8, maxiter=2000))
    return float(res.x[0]), float(np.exp(res.x[1]))


# ------------------------------------------------------------------------------------------------ intervals
def anchored_interval(wy, stratum, nstrata, p_prior, scale=None, m0=1.0, ndraw=20000, rng=None, q=NSIG3):
    """Interval for (1/n) sum_i w_i Y_i from stratified members.

    wy (n,): w_i Y_i; stratum (n,): index 0..nstrata-1; p_prior (nstrata,): anchor of the event probability per
    stratum; scale (nstrata,): mean weight per stratum (to lend an event size to strata without events; default:
    the size itself is lent unscaled). Returns dict(lo, hi, median, draws_mean)."""
    rng = np.random.default_rng(0) if rng is None else rng
    wy = np.asarray(wy, float)
    n = wy.size
    tot = np.zeros(ndraw)
    ev = [wy[(stratum == s) & (wy > 0)] for s in range(nstrata)]
    ns = np.array([int(np.sum(stratum == s)) for s in range(nstrata)])
    have = [s for s in range(nstrata) if ev[s].size]
    for s in range(nstrata):
        if ns[s] == 0:
            continue
        k = ev[s].size
        p = rng.beta(k + m0 * p_prior[s] + 1e-300, ns[s] - k + m0 * (1.0 - p_prior[s]) + 1e-300, size=ndraw)
        if k:
            if np.ptp(ev[s]) == 0.0:
                m = np.full(ndraw, ev[s][0])
            else:
                m = ev[s][rng.integers(0, k, size=(ndraw, k))].mean(1)
        elif have:
            above = [t for t in have if t > s]
            t = min(above) if above else max(have)
            fac = 1.0 if scale is None else scale[s] / scale[t]
            m = np.full(ndraw, ev[t].mean() * fac)
        else:
            m = np.zeros(ndraw)
        tot += (ns[s] / n) * p * m
    lo, med, hi = np.quantile(tot, [q[0], 0.5, q[1]])
    return dict(lo=float(lo), hi=float(hi), median=float(med), mean=float(tot.mean()))


def stratified(wy, stratum, nstrata):
    """Direct estimate and its plain stratified standard error."""
    wy = np.asarray(wy, float)
    n = wy.size
    var = 0.0
    for s in range(nstrata):
        v = wy[stratum == s]
        if v.size > 1:
            var += v.size * v.var(ddof=1)
    return float(wy.mean()), float(np.sqrt(var) / n)


def all_intervals(wy, stratum, nstrata, p_prior, scale=None, rng=None):
    """The four intervals compared in the study, each as (lo, hi): plain +-3 s.e.; log-normal exp(+-3 s.e./est);
    Jeffreys (anchor 1/2 with one pseudo-observation, no model); anchored (the fitted sigmoid as anchor)."""
    est, se = stratified(wy, stratum, nstrata)
    out = dict(est=est, se=se, plain=(est - 3 * se, est + 3 * se))
    out["lognormal"] = (est * np.exp(-3 * se / est), est * np.exp(3 * se / est)) if est > 0 else (0.0, 0.0)
    j = anchored_interval(wy, stratum, nstrata, np.full(nstrata, 0.5), scale, rng=rng)
    a = anchored_interval(wy, stratum, nstrata, p_prior, scale, rng=rng)
    out["jeffreys"], out["anchored"] = (j["lo"], j["hi"]), (a["lo"], a["hi"])
    out["anchored_median"] = a["median"]
    return out


# ------------------------------------------------------------------------------------------------ the procedure
def run_adaptive(rng, strata, truth, n_total, scout=2, batch=48, inflate=1.0, w_floor=0.05, tau=0.05):
    """One synthetic ensemble in the single-patch picture. `truth(nu)` = collapse probability.
    Scouting: `scout` members in every stratum. Then batches: probit fit of all members so far; s_lo = the
    truncation index of the fit for the share tau; Neyman target on the strata from s_lo up for the enlarged
    direct ensemble (width max(inflate * w_fit, w_floor)); new members to the strata furthest below target.
    Returns dict(n_s, k_s, nu, hit, stratum, fit=(nu_c, w), s_lo)."""
    k = strata.k
    n_s = np.zeros(k, int)
    nu_all, hit_all, st_all = [], [], []

    def draw(add):
        for s in np.nonzero(add)[0]:
            nu = strata.sample(rng, s, int(add[s]))
            hit = rng.random(nu.size) < truth(nu)
            nu_all.append(nu); hit_all.append(hit); st_all.append(np.full(nu.size, s))
        return add

    n_s += draw(np.full(k, scout))
    while n_s.sum() < n_total:
        fit = fit_probit_map(np.concatenate(nu_all), np.concatenate(hit_all))
        p_fit = strata.pcoll(fit[0], max(inflate * fit[1], w_floor))
        s_lo = truncation_index(strata, p_fit, tau)
        b = min(batch, n_total - n_s.sum())
        mask = (np.arange(k) >= s_lo).astype(float)
        target = neyman(strata.prob * mask, p_fit, int(n_s[s_lo:].sum()) + b)
        deficit = np.clip(target - n_s, 0, None) * mask
        if deficit.sum() <= 0:
            deficit = mask
        add = neyman(deficit, np.full(k, 0.5), b)                 # proportional to the deficits
        n_s += draw(add)
    nu, hit, st = np.concatenate(nu_all), np.concatenate(hit_all), np.concatenate(st_all)
    fit = fit_probit_map(nu, hit)
    p_fit = strata.pcoll(fit[0], max(fit[1], w_floor))
    return dict(n_s=n_s, k_s=np.bincount(st[hit], minlength=k), nu=nu, hit=hit, stratum=st, fit=fit, p_fit=p_fit,
                s_lo=truncation_index(strata, p_fit, tau))


def hybrid(strata, ens):
    """The estimate of the scheme: direct sum over the strata from s_lo up, the fitted sigmoid below.
    Returns dict(direct, model, wy, stratum (re-indexed from 0 at s_lo), nstrata, p_prior, scale) where
    mean(wy) = direct; the intervals are built on (wy, stratum) and shifted by `model`."""
    s_lo = ens["s_lo"]
    sel = ens["stratum"] >= s_lo
    nd = int(sel.sum())
    wst = strata.prob * nd / np.maximum(ens["n_s"], 1)
    wy = wst[ens["stratum"][sel]] * ens["hit"][sel]
    return dict(direct=float(np.sum((strata.prob * ens["k_s"] / np.maximum(ens["n_s"], 1))[s_lo:])),
                model=float(np.sum((strata.prob * ens["p_fit"])[:s_lo])), wy=wy, stratum=ens["stratum"][sel] - s_lo,
                nstrata=strata.k - s_lo, p_prior=ens["p_fit"][s_lo:], scale=wst[s_lo:], n_direct=nd)


# ------------------------------------------------------------------------------------------------ lattice density
class TailDensity:
    """Target density of the tail strata for weights.mixture_weight: g/phi = (n_s/n)/P_s on stratum s, 0 below the
    first edge. No unconditioned share: the estimator covers E_p[F; the box reaches e_0] (orchestrator's ruling,
    journal entry 22: the weight sum is the reach probability)."""

    def __init__(self, strata, counts):
        self.strata = strata
        self.counts = np.asarray(counts, int)
        self.n = int(self.counts.sum())
        self.c = self.counts / self.n / strata.prob

    def g_over_phi(self, nu):
        s = self.strata.stratum_of(nu)
        return np.where(s >= 0, self.c[np.clip(s, 0, None)], 0.0)

    def allocate(self, rng):
        st, nt = [], []
        for s, c in enumerate(self.counts):
            if c:
                st += [s] * int(c)
                nt += list(self.strata.sample(rng, s, int(c)))
        return np.array(st), np.array(nt)
