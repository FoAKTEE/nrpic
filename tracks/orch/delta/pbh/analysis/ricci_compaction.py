"""Geometric compaction of a 3-metric on the lattice: DESIGN.md (2.2), (2.5) and the surface form of 13.4.

    gamma_ij = e^{2Z} gt_ij    (Z = zeta + const; from a dump: Z = -(1/2) ln chi for chi_psi_power = -4, [TO VERIFY B5])
    R[gamma] = e^{-2Z} ( R[gt] - 4 Dt^2 Z - 2 |Dt Z|^2 );   flat gt:  R = -2 e^{-2Z} (2 lap Z + |grad Z|^2)        (2.2)
    C_R(x_p; r) = (f / 2 R_A(r)) int_0^r <R3>(r') R_A(r')^2 (dR_A/dr') dr'                                         (2.5)
    C_W(x_p; r) = f [ 1 - (1/16 pi) oint H_S^2 dA ]                                                                (13.4)

A(r) = proper area of the coordinate sphere about x_p, R_A = sqrt(A/4 pi), <R3> the area-weighted mean of the
Ricci scalar on it, H_S its mean curvature in gamma. Derivatives are the centred finite differences of the code
(coefficients of python/nrpic/scalar_field.py D1_COEF, D2_COEF; order 2, 4 or 6; default 4 as DESIGN T-a4 states).
The Ricci scalar is computed for a GENERAL gamma_ij from its Christoffel symbols (`ricci_scalar`), and for the
conformally flat case also by the closed form (2.2) (`ricci_scalar_flat`); the two agreeing is a test of (2.2).

Spheres: values at sphere points by periodic spline interpolation (scipy.ndimage.map_coordinates, order 5,
grid-wrap); angular quadrature Gauss-Legendre in cos(theta) x uniform in phi; radial integral of (2.5) by a
Chebyshev interpolant in r of <R3> and R_A^3 (spectral for smooth data): int <R3> R_A^2 dR_A = (1/3) int <R3> d(R_A^3).

Centres in INDEX units, radii in the units of h (as compaction.py).
"""
import numpy as np
from numpy.polynomial import chebyshev as cheb
from scipy import ndimage

F_RAD = 2.0 / 3.0
D1_COEF = {2: [1 / 2], 4: [2 / 3, -1 / 12], 6: [3 / 4, -3 / 20, 1 / 60]}
D2_COEF = {2: [-2.0, 1.0], 4: [-5 / 2, 4 / 3, -1 / 12], 6: [-49 / 18, 3 / 2, -3 / 20, 1 / 90]}
PAIRS = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]


# ------------------------------------------------------------------------------------------- differences
def d1(f, axis, h, order=4):
    out = np.zeros_like(f)
    for m, a in enumerate(D1_COEF[order]):
        out += a * (np.roll(f, -(m + 1), axis) - np.roll(f, m + 1, axis))
    return out / h


def d2(f, axis, h, order=4):
    c = D2_COEF[order]
    out = c[0] * f
    for m, a in enumerate(c[1:]):
        out = out + a * (np.roll(f, -(m + 1), axis) + np.roll(f, m + 1, axis))
    return out / (h * h)


# ------------------------------------------------------------------------------------------- metrics
def metric_from_z(z, gt=None):
    """gamma[i][j] = e^{2Z} gt_ij as a (3, 3, N, N, N) array; gt None = flat, else (3, 3, N, N, N)."""
    e = np.exp(2.0 * z)
    g = np.zeros((3, 3) + z.shape)
    for i in range(3):
        for j in range(3):
            if gt is None:
                if i == j:
                    g[i, j] = e
            else:
                g[i, j] = e * gt[i, j]
    return g


def z_from_chi(chi, chi_psi_power=-4.0):
    """ln a_loc = (2/p) ln chi (DESIGN section 2, conventions): Z = -(1/2) ln chi for p = -4."""
    return (2.0 / chi_psi_power) * np.log(chi)


def inverse_metric(g):
    gi = np.linalg.inv(np.moveaxis(g, (0, 1), (-2, -1)))
    return np.moveaxis(gi, (-2, -1), (0, 1))


def metric_det(g):
    return np.linalg.det(np.moveaxis(g, (0, 1), (-2, -1)))


def ricci_scalar(g, h, order=4):
    """Ricci scalar of a general 3-metric g (3, 3, N, N, N) on a periodic lattice of spacing h:
    R = g^{ij} ( d_k Gamma^k_ij - d_j Gamma^k_ik + Gamma^k_kl Gamma^l_ij - Gamma^k_jl Gamma^l_ik )."""
    gi = inverse_metric(g)
    dg = np.empty((3,) + g.shape)                       # dg[c, a, b] = d_c g_ab
    for c in range(3):
        for a in range(3):
            for b in range(a, 3):
                dg[c, a, b] = d1(g[a, b], c, h, order)
                dg[c, b, a] = dg[c, a, b]
    gam = np.zeros((3, 3, 3) + g.shape[2:])             # gam[k, i, j] = Gamma^k_ij
    for i in range(3):
        for j in range(i, 3):
            low = [0.5 * (dg[i, l, j] + dg[j, l, i] - dg[l, i, j]) for l in range(3)]
            for k in range(3):
                gam[k, i, j] = sum(gi[k, l] * low[l] for l in range(3))
                gam[k, j, i] = gam[k, i, j]
    del dg
    tr = gam[0, 0] + gam[1, 1] + gam[2, 2]              # tr[i] = Gamma^k_ki
    ric = np.zeros(g.shape[2:])
    for i in range(3):
        for j in range(i, 3):
            rij = -d1(tr[i], j, h, order)
            for k in range(3):
                rij = rij + d1(gam[k, i, j], k, h, order) + tr[k] * gam[k, i, j]
                for l in range(3):
                    rij = rij - gam[k, j, l] * gam[l, i, k]
            ric += (1.0 if i == j else 2.0) * gi[i, j] * rij
    return ric


def ricci_scalar_flat(z, h, order=4):
    """(2.2) with flat gt: R = -2 e^{-2Z} (2 lap Z + |grad Z|^2), second differences for the Laplacian."""
    lap = sum(d2(z, a, h, order) for a in range(3))
    g2 = sum(d1(z, a, h, order) ** 2 for a in range(3))
    return -2.0 * np.exp(-2.0 * z) * (2.0 * lap + g2)


# ------------------------------------------------------------------------------------------- spheres
def sphere_rule(ntheta=24, nphi=48):
    """Unit vectors (P, 3) and weights summing to 4 pi."""
    mu, w = np.polynomial.legendre.leggauss(ntheta)
    ph = (np.arange(nphi) + 0.5) * 2.0 * np.pi / nphi
    st = np.sqrt(1.0 - mu * mu)
    nv = np.stack([np.outer(st, np.cos(ph)), np.outer(st, np.sin(ph)), np.outer(mu, np.ones(nphi))], -1)
    wt = np.outer(w, np.full(nphi, 2.0 * np.pi / nphi))
    return nv.reshape(-1, 3), wt.ravel()


def _prefilter(f, order=5):
    return ndimage.spline_filter(f, order=order, mode="grid-wrap")


def _sample(coef, centre, h, radii, nv, order=5):
    """Values (nr, P) of a prefiltered field at centre + r n."""
    c = np.asarray(centre, float)
    pts = c[None, None, :] + (np.asarray(radii)[:, None, None] / h) * nv[None, :, :]
    return ndimage.map_coordinates(coef, np.moveaxis(pts, -1, 0), order=order, mode="grid-wrap", prefilter=False)


def cheb_radii(r_max, nr=48):
    """Chebyshev-Gauss-Lobatto radii on [0, r_max], increasing."""
    return 0.5 * r_max * (1.0 - np.cos(np.pi * np.arange(nr) / (nr - 1)))


def compaction_ricci(g, h, centre, r_max, order=4, ricci=None, nr=48, ntheta=24, nphi=48, interp=5):
    """C_R of (2.5) on the Chebyshev radii of [0, r_max]. Returns dict(r, c_r, area_radius, ricci_mean).
    `ricci`: the Ricci scalar field if already computed."""
    if ricci is None:
        ricci = ricci_scalar(g, h, order)
    gi = inverse_metric(g)
    det = metric_det(g)
    nv, wt = sphere_rule(ntheta, nphi)
    r = cheb_radii(r_max, nr)
    # area element: dA = r^2 sqrt(det g) sqrt(g^{ij} n_i n_j) dOmega
    sq = _sample(_prefilter(np.sqrt(det), interp), centre, h, r, nv, interp)
    gnn = np.zeros_like(sq)
    for (i, j) in PAIRS:
        f = _sample(_prefilter(gi[i, j], interp), centre, h, r, nv, interp)
        gnn += (1.0 if i == j else 2.0) * f * nv[None, :, i] * nv[None, :, j]
    da = sq * np.sqrt(gnn) * wt[None, :]                       # per unit r^2
    rs = _sample(_prefilter(ricci, interp), centre, h, r, nv, interp)
    area = r ** 2 * da.sum(1)
    with np.errstate(invalid="ignore", divide="ignore"):
        rmean = (rs * da).sum(1) / da.sum(1)
    ra = np.sqrt(area / (4.0 * np.pi))
    # (1/3) int <R3> d(R_A^3) with Chebyshev interpolants on [0, r_max]
    dom = [0.0, r_max]
    pr = cheb.Chebyshev.fit(r, rmean, nr - 1, domain=dom)
    p3 = cheb.Chebyshev.fit(r, ra ** 3, nr - 1, domain=dom)
    integ = (pr * p3.deriv()).integ(lbnd=0.0)
    with np.errstate(invalid="ignore", divide="ignore"):
        c_r = F_RAD / (2.0 * ra) * integ(r) / 3.0
    c_r[0] = 0.0
    return dict(r=r, c_r=c_r, area_radius=ra, ricci_mean=rmean)


def compaction_willmore(g, h, centre, radii, order=4, ntheta=24, nphi=48, interp=5):
    """C_W = f [1 - (1/16 pi) oint H^2 dA] on coordinate spheres of the given radii (13.4).

    Unit normal s^i = g^{ij} n_j / N, N = sqrt(g^{kl} n_k n_l), n = (x - x_p)/r. Mean curvature
    H = D_i s^i = d_i s^i + s^i d_i ln sqrt(det g), with d_i n_j = (delta_ij - n_i n_j)/r analytic and the first
    differences of g_ij interpolated to the sphere: only the metric and its first derivatives on the sphere enter."""
    radii = np.atleast_1d(np.asarray(radii, float))
    nv, wt = sphere_rule(ntheta, nphi)
    npt = nv.shape[0]
    gs = np.zeros((3, 3, radii.size, npt))
    dgs = np.zeros((3, 3, 3, radii.size, npt))                 # dgs[c, a, b] = d_c g_ab
    for (a, b) in PAIRS:
        gs[a, b] = gs[b, a] = _sample(_prefilter(g[a, b], interp), centre, h, radii, nv, interp)
        for c in range(3):
            v = _sample(_prefilter(d1(g[a, b], c, h, order), interp), centre, h, radii, nv, interp)
            dgs[c, a, b] = dgs[c, b, a] = v
    gm = np.moveaxis(gs, (0, 1), (-2, -1))                     # (nr, P, 3, 3)
    gi = np.linalg.inv(gm)
    det = np.linalg.det(gm)
    dgm = np.moveaxis(dgs, (0, 1, 2), (-3, -2, -1))            # (nr, P, c, a, b)
    n = np.broadcast_to(nv[None, :, :], gm.shape[:2] + (3,))
    # d_c g^{kl} = - g^{ka} g^{lb} d_c g_ab
    dgi = -np.einsum("rpka,rplb,rpcab->rpckl", gi, gi, dgm)
    un = np.einsum("rpkl,rpl->rpk", gi, n)                     # g^{kl} n_l
    nn2 = np.einsum("rpk,rpk->rp", un, n)
    nn = np.sqrt(nn2)
    # d_c n_l = (delta_cl - n_c n_l)/r
    dn = (np.eye(3)[None, None] - n[..., :, None] * n[..., None, :]) / radii[:, None, None, None]
    dnn = (np.einsum("rpckl,rpk,rpl->rpc", dgi, n, n) + 2.0 * np.einsum("rpk,rpck->rpc", un, dn)) / (2.0 * nn[..., None])
    div = (np.einsum("rpiij,rpj->rp", dgi, n) + np.einsum("rpij,rpij->rp", gi, dn)) / nn \
        - np.einsum("rpi,rpi->rp", un, dnn) / nn2
    dlnsq = 0.5 * np.einsum("rpab,rpcab->rpc", gi, dgm)        # d_c ln sqrt(det g)
    hs = div + np.einsum("rpc,rpc->rp", un, dlnsq) / nn
    da = radii[:, None] ** 2 * np.sqrt(det) * nn * wt[None, :]
    area = da.sum(1)
    c_w = F_RAD * (1.0 - (hs * hs * da).sum(1) / (16.0 * np.pi))
    return dict(r=radii, c_w=c_w, area_radius=np.sqrt(area / (4.0 * np.pi)), h_mean=(hs * da).sum(1) / area)


def tt_plane_wave(n, eps, kvec=(0, 0, 1)):
    """gt_ij = delta_ij + eps cos(2 pi kz z/N) (e_x e_x - e_y e_y): a plus-polarised TT wave along z, as a
    (3, 3, N, N, N) array (det gt = 1 - eps^2 cos^2, not rescaled). Diagnostic input of 13.4."""
    z = np.arange(n)
    wave = eps * np.cos(2.0 * np.pi * kvec[2] * z / n)[None, None, :] * np.ones((n, n, 1))
    gt = np.zeros((3, 3, n, n, n))
    gt[0, 0] = 1.0 + wave
    gt[1, 1] = 1.0 - wave
    gt[2, 2] = 1.0
    return gt
