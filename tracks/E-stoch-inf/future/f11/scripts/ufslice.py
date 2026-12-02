"""Uniform-field slice reader of F11 (Track E, future/f11; decision 0058 item F11).

From the dumps of a run in geodesic slicing (alpha = 1, beta = 0: coordinate time = proper
time of every cell, d_t phi = Pi, d_t N = -K/3 with N = -(1/2) ln chi = (1/6) ln det gamma)
it builds, per cell, the quantities of arXiv:2401.08530 section V on the surface phi = phi*:

  t_x(phi*)    first time at which phi(t, x) = phi* (cubic Hermite in t between two dumps,
               nodes phi_k, tangents Pi_k; first passage, flagged when not monotonic);
  N_x(phi*)    N at t_x (cubic Hermite with tangents -K_k/3);
  dN(x)        N_x(phi*) - N_b(phi*), the e-folds on the uniform-field slice minus those of
               the background (paper A's "e-folds difference to background", L847);
  alpha_x      paper A's lapse of the uniform-field gauge with background clock,
               alpha = phidot_b(T*) / sqrt(Pi(t_x)^2 - gamma^ij d_i phi d_j phi), where
               phi_b(T*) = phi* (L812-814: Z = phidot_b/alpha is the local field speed);
               the gradient term is returned separately (gradient-suppressed, 2nd order);
  psi_x        dN minus the scalar part of the trace-free metric, (1/4) Lap^-1 d_i d_j
               (gt_ij - delta_ij) at t_x (linear in time between dumps): the curvature of
               the slice without the threading-dependent k^2 E/3 (COMPARE.md section 2);
  zeta_i       the gradient form of paper A L789-790 on a geodesic slice,
               zeta_i = d_i N - (d_0 N / d_0 phi) d_i phi with d_0 N = -K/3, d_0 phi = Pi,
               integrated as R_zeta = Lap^-1 d_i zeta_i (spectral) with its curl fraction.

Also the separate-universe map from one dump to phi* (the track's table map of G3, written
for any potential): dN/dphi = 1/v, dv/dphi = -(3 - 4 pi v^2)(v + V'/(8 pi V))/v, v = Pi/H,
H = -K/3, in code units (G = 1).

No simulation: an analysis of AthenaK output (decision 0010).  Every function is tested on
an analytic field in test_reader.py before it is used on a run.
"""
import numpy as np

PI4, PI8 = 4.0 * np.pi, 8.0 * np.pi


# ------------------------------------------------------------------ Hermite pieces
def _hermite(f0, f1, d0, d1, h, s):
    s2, s3 = s * s, s * s * s
    return ((2 * s3 - 3 * s2 + 1) * f0 + (s3 - 2 * s2 + s) * h * d0
            + (-2 * s3 + 3 * s2) * f1 + (s3 - s2) * h * d1)


def _hermite_ds(f0, f1, d0, d1, h, s):
    """d/dt of the Hermite cubic (per unit time)."""
    s2 = s * s
    return ((6 * s2 - 6 * s) * f0 + (3 * s2 - 4 * s + 1) * h * d0
            + (-6 * s2 + 6 * s) * f1 + (3 * s2 - 2 * s) * h * d1) / h


def crossing(t, phi, pi, phistar, niter=80):
    """First passage of phi* per cell.

    t: (m,) dump times; phi, pi: (m, ncell) values at the dumps (pi = d_t phi).
    Returns dict with k (interval index, -1 if none), s in [0, 1] (position in the interval),
    tx (time), and flags: 'none' (no sign change of phi - phi* at or between dumps),
    'backward' (Pi <= 0 at a dump before the crossing interval ends, or the Hermite slope
    changes sign inside it), 'recross' (phi - phi* changes sign again at a later dump).
    The field rises (Pi > 0 on the background) in every deck of this package; for a field
    that falls, pass -phi, -pi, -phistar.
    """
    m, nc = phi.shape
    f = phi - phistar
    sgn = np.sign(f)
    # first interval with f_k < 0 <= f_{k+1}
    up = (f[:-1] < 0.0) & (f[1:] >= 0.0)
    has = up.any(axis=0)
    k = np.where(has, np.argmax(up, axis=0), -1)
    kk = np.clip(k, 0, m - 2)
    cols = np.arange(nc)
    t0, t1 = t[kk], t[kk + 1]
    h = t1 - t0
    f0, f1 = f[kk, cols], f[kk + 1, cols]
    d0, d1 = pi[kk, cols], pi[kk + 1, cols]
    lo, hi = np.zeros(nc), np.ones(nc)
    for _ in range(niter):                      # bisection on the Hermite cubic (robust)
        mid = 0.5 * (lo + hi)
        val = _hermite(f0, f1, d0, d1, h, mid)
        neg = val < 0.0
        lo = np.where(neg, mid, lo)
        hi = np.where(neg, hi, mid)
    s = 0.5 * (lo + hi)
    tx = t0 + s * h
    # flags
    idx = np.arange(m)[:, None]
    before = idx <= (kk + 1)[None, :]
    backward = np.any((pi <= 0.0) & before, axis=0)
    ss = np.linspace(0.0, 1.0, 9)[:, None]
    slope = _hermite_ds(f0, f1, d0, d1, h, ss)
    backward |= np.any(slope <= 0.0, axis=0)
    after = idx > (kk + 1)[None, :]
    recross = np.any((sgn < 0) & after, axis=0)
    none = ~has
    return dict(k=np.where(has, kk, -1), s=s, tx=np.where(has, tx, np.nan),
                none=none, backward=backward & has, recross=recross & has)


def hermite_at(t, val, dval, cr):
    """Value at the crossing of a quantity with nodes val and tangents dval at the dumps."""
    kk = np.clip(cr["k"], 0, len(t) - 2)
    cols = np.arange(val.shape[1])
    h = t[kk + 1] - t[kk]
    out = _hermite(val[kk, cols], val[kk + 1, cols], dval[kk, cols], dval[kk + 1, cols], h, cr["s"])
    return np.where(cr["k"] >= 0, out, np.nan)


def catmull_at(t, val, cr):
    """Value at the crossing of a quantity known only at the dumps (cubic Hermite with
    finite-difference tangents, one-sided at the ends): used for Pi."""
    m = len(t)
    d = np.empty_like(val)
    d[1:-1] = (val[2:] - val[:-2]) / (t[2:] - t[:-2])[:, None]
    d[0] = (val[1] - val[0]) / (t[1] - t[0])
    d[-1] = (val[-1] - val[-2]) / (t[-1] - t[-2])
    return hermite_at(t, val, d, cr)


def linear_at(t, val, cr):
    kk = np.clip(cr["k"], 0, len(t) - 2)
    cols = np.arange(val.shape[1])
    out = (1 - cr["s"]) * val[kk, cols] + cr["s"] * val[kk + 1, cols]
    return np.where(cr["k"] >= 0, out, np.nan)


# ------------------------------------------------------------------ spectral tools
def kgrid(n, length):
    k1 = 2 * np.pi * np.fft.fftfreq(n, d=length / n)
    kz, ky, kx = np.meshgrid(k1, k1, k1, indexing="ij")      # arrays [z, y, x]
    return kx, ky, kz


def grad(f, length):
    n = f.shape[0]
    kx, ky, kz = kgrid(n, length)
    fh = np.fft.fftn(f)
    return [np.real(np.fft.ifftn(1j * kk * fh)) for kk in (kx, ky, kz)]


def inv_div(vec, length):
    """R = Lap^-1 d_i v_i (mean zero) and the curl fraction ||v - grad R|| / ||v||."""
    n = vec[0].shape[0]
    kx, ky, kz = kgrid(n, length)
    k2 = kx * kx + ky * ky + kz * kz
    k2[0, 0, 0] = 1.0
    div = sum(1j * kk * np.fft.fftn(v) for kk, v in zip((kx, ky, kz), vec))
    rh = -div / k2
    rh[0, 0, 0] = 0.0
    r = np.real(np.fft.ifftn(rh))
    g = [np.real(np.fft.ifftn(1j * kk * rh)) for kk in (kx, ky, kz)]
    num = sum(np.sum((v - gg) ** 2) for v, gg in zip(vec, g))
    den = sum(np.sum(v ** 2) for v in vec)
    return r, float(np.sqrt(num / den)) if den > 0 else 0.0


def scalar_E_part(gt, length):
    """(1/4) Lap^-1 d_i d_j (gt_ij - delta_ij) = (1/3) Lap E for gt_ij - delta_ij =
    2 (d_i d_j - delta_ij Lap/3) E + transverse parts; gt = dict gxx..gzz arrays [z, y, x]."""
    n = gt["gxx"].shape[0]
    kx, ky, kz = kgrid(n, length)
    k2 = kx * kx + ky * ky + kz * kz
    k2[0, 0, 0] = 1.0
    comp = {"gxx": (kx, kx, 1.0), "gyy": (ky, ky, 1.0), "gzz": (kz, kz, 1.0),
            "gxy": (kx, ky, 2.0), "gxz": (kx, kz, 2.0), "gyz": (ky, kz, 2.0)}
    acc = 0.0
    for name, (ka, kb, w) in comp.items():
        g = gt[name] - (1.0 if name in ("gxx", "gyy", "gzz") else 0.0)
        acc = acc + w * ka * kb * np.fft.fftn(g)
    h = 0.25 * acc / k2            # (1/4) k_i k_j h_ij / k^2 = (1/4) Lap^-1 d_i d_j h_ij
    h[0, 0, 0] = 0.0
    return np.real(np.fft.ifftn(h))


def gradient_form(d, length):
    """zeta_i = d_i N - (dN/dt / Pi) d_i phi on a geodesic dump d (phi, Pi, chi, K arrays)."""
    N = -0.5 * np.log(d["chi"])
    gN = grad(N, length)
    gp = grad(d["phi"], length)
    ratio = (-d["K"] / 3.0) / d["Pi"]
    zeta = [a - ratio * b for a, b in zip(gN, gp)]
    r, curl = inv_div(zeta, length)
    return r, curl


# ------------------------------------------------------------------ separate-universe map
def su_map(phi, v, phistar, V, dV, nsteps=400):
    """e-folds from (phi, v = dphi/dN) to phistar along a homogeneous universe (RK4 in phi;
    code units G = 1; v must keep its sign on the way).  Returns (dN, v at phistar)."""
    phi = np.asarray(phi, float)
    v = np.asarray(v, float)
    hstep = (phistar - phi) / nsteps

    def f(p, w):
        return 1.0 / w, -(3.0 - PI4 * w * w) * (w + dV(p) / (PI8 * V(p))) / w

    n = np.zeros_like(phi)
    p, w = phi.copy(), v.copy()
    for _ in range(nsteps):
        a1, b1 = f(p, w)
        a2, b2 = f(p + 0.5 * hstep, w + 0.5 * hstep * b1)
        a3, b3 = f(p + 0.5 * hstep, w + 0.5 * hstep * b2)
        a4, b4 = f(p + hstep, w + hstep * b3)
        n += hstep * (a1 + 2 * a2 + 2 * a3 + a4) / 6.0
        w += hstep * (b1 + 2 * b2 + 2 * b3 + b4) / 6.0
        p += hstep
    return n, w


def pi_dot(d, dV, length):
    """d_t Pi of the field equation in geodesic slicing (alpha = 1, beta = 0):
    K Pi - V'(phi) + D^i D_i phi, with D^i D_i phi = chi Lap phi - (1/2) d chi . d phi
    (conformal metric taken flat: its departures are second order and, in the trace-free
    part, suppressed by eps1); d holds phi, Pi, chi, K as arrays [z, y, x]."""
    n = d["phi"].shape[0]
    kx, ky, kz = kgrid(n, length)
    ph = np.fft.fftn(d["phi"])
    lap = np.real(np.fft.ifftn(-(kx * kx + ky * ky + kz * kz) * ph))
    gp = [np.real(np.fft.ifftn(1j * kk * ph)) for kk in (kx, ky, kz)]
    gc = grad(d["chi"], length)
    dd = d["chi"] * lap - 0.5 * sum(a * b for a, b in zip(gc, gp))
    return d["K"] * d["Pi"] - dV(d["phi"]) + dd, d["chi"] * sum(a * a for a in gp)


# ------------------------------------------------------------------ the slice
def read_slice(t, fields, phistar, Nb_star, phidot_b_star, length=None, gt=None, grad_phi2=None,
               dpi=None):
    """Fields on the surface phi = phistar from dump series.

    t: (m,) times; fields: dict of (m, ncell) arrays phi, Pi, chi, K; Nb_star = N_b(phistar)
    and phidot_b_star = dphi_b/dt there (background clock of paper A, alpha_b = 1);
    gt: optional (m,) list of dicts of the conformal metric (arrays [z,y,x]) for psi;
    grad_phi2: optional (m, ncell) gamma^ij d_i phi d_j phi at the dumps;
    dpi: optional (m, ncell) d_t Pi at the dumps (from the field equation, pi_dot()); with it
    Pi at the crossing is a cubic Hermite with exact tangents, without it the tangents are
    finite differences between dumps (third order, COMPARE.md section 3).
    Returns dict with t_x, N, dN, alpha, alpha_grad (relative gradient correction), psi
    (if gt), flags and counts."""
    phi, pi, chi, kk = fields["phi"], fields["Pi"], fields["chi"], fields["K"]
    N = -0.5 * np.log(chi)
    dN = -kk / 3.0
    cr = crossing(t, phi, pi, phistar)
    Nx = hermite_at(t, N, dN, cr)
    pix = catmull_at(t, pi, cr) if dpi is None else hermite_at(t, pi, dpi, cr)
    out = dict(t_x=cr["tx"], N=Nx, dN=Nx - Nb_star, Pi=pix, alpha=phidot_b_star / pix,
               none=cr["none"], backward=cr["backward"], recross=cr["recross"],
               counts=dict(cells=int(phi.shape[1]), none=int(cr["none"].sum()),
                           backward=int(cr["backward"].sum()), recross=int(cr["recross"].sum())))
    if grad_phi2 is not None:
        g2 = linear_at(t, grad_phi2, cr)
        out["alpha_grad"] = 1.0 / np.sqrt(1.0 - g2 / pix ** 2) - 1.0
    if gt is not None and length is not None:
        e = np.stack([scalar_E_part(g, length).ravel() for g in gt])
        ex = linear_at(t, e, cr)
        out["E3"] = ex
        out["psi"] = out["dN"] - ex
    return out
