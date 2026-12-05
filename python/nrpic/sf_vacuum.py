"""Initial slice of the stochastic-inflation runs with both constraints solved
(<problem> slice_constraints = solved): reference of athenak/src/scalar_field/
scalar_field_slice_solve.cpp.  Nothing here is a simulation: an elliptic solve on one
time slice and closed forms of the stencils.

Derivation: tracks/core/interfaces/vacuum_slice.md.  In short, in the variables of the
code (chi = psi^-4, gt_ij, K = Khat, At_ij; Theta = 0; G = 1; Pi = n.d phi):

  * today's slice (scalar_field_slice.cpp) is the longitudinal-gauge hypersurface at t*,
    conformally flat, At_ij = 0, delta K = 12 pi Pi_b delta phi for every mode: its
    discrete linearised constraints vanish for any (A, B) per mode.  What it leaves is
    second order: H2, M2_i (the momentum density delta Pi d_i delta phi of the modes).
  * the solve keeps the field content (phi, Pi), gt_ij and the first-order part of K
    exactly and changes chi, the homogeneous part K_0 of K, and a longitudinal At_ij:
        H[chi, K_0] = 0     with  delta H_k = -2 q^2 delta chi_k  (k != 0),
                                  delta <H> = (4/3) <K> delta K_0  (k = 0),
        M_i[At]     = 0     with  delta M_i = <chi> D_j delta At_ij,
                                  delta At_ij = D_i W_j + D_j W_i - (2/3) delta_ij D.W,
    q^2 the symbol of the second difference (the Ricci scalar of Z4c::ADMConstraints for
    a conformal factor), D the centred first difference.  The residuals are those of the
    clone of Z4c::ADMConstraints (nrpic.sf_kick2.adm_constraints) with the energy and
    momentum density of ScalarField::AssembleSources, so a converged slice satisfies the
    code's own constraints to rounding, whatever gt_ij and the transverse At_ij hold
    (tensor slice on or off).  The iteration is a defect correction with the operators
    linearised about the homogeneous background; it contracts by about the amplitude.
  * integrability on the torus: the box mean of H is absorbed by K_0 (the mean expansion
    carries the energy of the perturbations; <chi> stays 1, the code's e-fold clock);
    the part of M_i on wave vectors where the first difference vanishes (the box mean,
    which is 8 pi times the net momentum of the realisation, and the seven Nyquist
    corners) cannot be absorbed without changing the field content and is left.

Also here: the symbols of the stencils that decide what the EVOLUTION keeps of the
momentum constraint (mixed_defect), test (a) of JOURNAL-vacuum-slice.md.
"""
import numpy as np

from . import scalar_field as sf
from . import sf_kick2 as k2

PAIRS = k2.PAIRS


# ----------------------------------------------------------------------- stencils
def first_symbol(nroot, h, nghost=4):
    """[3][N, N, N]: D_a exp(i k.x) = i kappa_a exp(i k.x); zero on the Nyquist planes
    (as Kick2Setup of scalar_field_kick2.cpp)."""
    m = np.fft.fftfreq(nroot, d=1.0/nroot)
    k1 = sf.d1_symbol(2.0*np.pi*m/nroot, nghost)/h
    if nroot % 2 == 0:
        k1[nroot//2] = 0.0
    return np.stack(np.meshgrid(k1, k1, k1, indexing="ij"))


def second_symbol(nroot, h, nghost=4):
    """[N, N, N]: (Dxx + Dyy + Dzz) exp(i k.x) = -q^2 exp(i k.x)."""
    m = np.fft.fftfreq(nroot, d=1.0/nroot)
    q1 = sf.d2_symbol(2.0*np.pi*m/nroot, nghost)/(h*h)
    q1[0] = 0.0      # exactly: the rounding of the symbol at k = 0 has either sign
    return q1[:, None, None] + q1[None, :, None] + q1[None, None, :]


def mixed_defect(kh, nghost=4):
    """1 - kappa^2/q^2 of one direction at k h: the relative difference of the product
    of two first differences and the second difference.  The evolution takes the mixed
    second derivatives of the Ricci tensor with the first, the diagonal ones and the
    constraint's Ricci scalar with the second: the linear momentum constraint of a
    wave vector oblique to the mesh is not kept beyond this size."""
    kh = np.asarray(kh, dtype=float)
    return 1.0 - sf.d1_symbol(kh, nghost)**2/sf.d2_symbol(kh, nghost)


# ---------------------------------------------------------------------- residuals
def _inverse(gt):
    g = k2.full(gt)
    det = (g[0, 0]*(g[1, 1]*g[2, 2] - g[1, 2]**2) - g[0, 1]*(g[0, 1]*g[2, 2] - g[1, 2]*g[0, 2])
           + g[0, 2]*(g[0, 1]*g[1, 2] - g[1, 1]*g[0, 2]))
    gu = np.empty_like(g)
    gu[0, 0] = (g[1, 1]*g[2, 2] - g[1, 2]**2)/det
    gu[0, 1] = gu[1, 0] = (g[0, 2]*g[1, 2] - g[0, 1]*g[2, 2])/det
    gu[0, 2] = gu[2, 0] = (g[0, 1]*g[1, 2] - g[0, 2]*g[1, 1])/det
    gu[1, 1] = (g[0, 0]*g[2, 2] - g[0, 2]**2)/det
    gu[1, 2] = gu[2, 1] = (g[0, 1]*g[0, 2] - g[0, 0]*g[1, 2])/det
    gu[2, 2] = (g[0, 0]*g[1, 1] - g[0, 1]**2)/det
    return gu


def sources(st, v, h, nghost=4):
    """E and S_i of ScalarField::AssembleSources (one field): E = Pi^2/2 + chi gt^ab D_a
    phi D_b phi/2 + V, S_i = -Pi D_i phi."""
    dphi = np.stack([k2.d1(st["phi"], a, h, nghost) for a in range(3)])
    gu = _inverse(st["gt"])
    grad2 = st["chi"]*np.einsum("ab...,a...,b...->...", gu, dphi, dphi)
    energy = 0.5*st["Pi"]**2 + 0.5*grad2 + v(st["phi"])
    return energy, -st["Pi"]*dphi


def residuals(st, v, h, nghost=4):
    """H and M_i [3] of Z4c::ADMConstraints for the state st (dict with chi, K, phi, Pi
    as [N, N, N] and gt, at as [6][N, N, N])."""
    energy, s_d = sources(st, v, h, nghost)
    ham, mom, _ = k2.adm_constraints(st["gt"], st["at"], st["chi"], st["K"], energy, s_d,
                                     h, nghost)
    return ham, mom


def state_of_dump(fields):
    """State of a dump of the code (nrpic.scalar_field.read_dump()["fields"]) that holds
    phi, Pi, chi, K, gt_ij, At_ij."""
    return dict(phi=fields["phi"].copy(), Pi=fields["Pi"].copy(), chi=fields["chi"].copy(),
                K=fields["K"].copy(),
                gt=np.stack([fields[n] for n in ("gxx", "gxy", "gxz", "gyy", "gyz", "gzz")]),
                at=np.stack([fields[n] for n in ("Axx", "Axy", "Axz", "Ayy", "Ayz", "Azz")]))


# -------------------------------------------------------------------------- solve
def solve(st, v, h, nghost=4, tol=1.0e-13, maxit=60, momentum=True, verbose=False):
    """The slice with both constraints solved, from a state st that holds today's slice.
    Returns (state, history); history rows: dict(it, rms_h, rms_m, rms_m_null, mean_m,
    k0, err).  Raises RuntimeError when the iteration does not converge.

    Iteration (the order of scalar_field_slice_solve.cpp): residuals of the current
    state; stop when err = max(rms H/((2/3) K_0^2), rms of the solvable part of M/((2/3)
    |K_0|/h)) < tol, or when err stops falling (>= 0.98 of the last one, from the second
    iteration on), or after maxit corrections; otherwise correct chi, K and At_ij.
    momentum = False solves the Hamiltonian constraint alone (a control: the momentum
    constraint then keeps its second-order part)."""
    st = {k: np.array(val, dtype=float, copy=True) for k, val in st.items()}
    n = st["chi"].shape[0]
    ncell = float(n**3)
    kap = first_symbol(n, h, nghost)
    kk = (kap*kap).sum(axis=0)
    q2 = second_symbol(n, h, nghost)
    solv = kk > 0.0
    kks = np.where(solv, kk, 1.0)
    hist = []
    err_last = None
    it = 0
    while True:
        ham, mom = residuals(st, v, h, nghost)
        kbar = float(st["K"].mean())
        cbar = float(st["chi"].mean())
        hk = np.fft.fftn(ham)
        mk = np.stack([np.fft.fftn(c) for c in mom])
        p = (np.abs(mk)**2).sum(axis=0)
        rms_h = float(np.sqrt(np.mean(ham*ham)))
        rms_m = float(np.sqrt(p[solv].sum())/ncell)
        rms_null = float(np.sqrt(p[~solv].sum())/ncell)
        err = max(rms_h/((2.0/3.0)*kbar*kbar),
                  (rms_m/((2.0/3.0)*abs(kbar)/h)) if momentum else 0.0)
        hist.append(dict(it=it, rms_h=rms_h, rms_m=rms_m, rms_m_null=rms_null,
                         mean_m=[float(c.mean()) for c in mom], k0=kbar, err=err))
        if verbose:
            print(f"it {it}: rms H {rms_h:.3e}  rms M (solvable) {rms_m:.3e}  null "
                  f"{rms_null:.3e}  K0 {kbar:.15e}  err {err:.3e}")
        if err < tol or it >= maxit or (it >= 2 and err >= 0.98*err_last):
            break
        err_last = err
        # Hamiltonian: K_0 takes the box mean, chi the rest
        dk0 = -0.75*float(ham.mean())/kbar
        dchi = hk/(2.0*np.where(q2 > 0.0, q2, 1.0))
        dchi[q2 <= 0.0] = 0.0
        st["chi"] = st["chi"] + np.fft.ifftn(dchi).real
        st["K"] = st["K"] + dk0
        # momentum: longitudinal At_ij, <chi> D_j dAt_ij = -M_i
        if momentum:
            rhs = -mk/cbar
            kr = (kap*rhs).sum(axis=0)
            kw = -0.75*kr/kks
            w = -(rhs + kap*kw[None]/3.0)/kks
            w[:, ~solv] = 0.0
            div = (kap*w).sum(axis=0)
            for f, (a, b) in enumerate(PAIRS):
                x = 1j*kap[a]*w[b] + 1j*kap[b]*w[a]
                if a == b:
                    x = x - (2.0/3.0)*1j*div
                st["at"][f] = st["at"][f] + np.fft.ifftn(x).real
            # trace-free with gt_ij (what Z4c keeps)
            gu = _inverse(st["gt"])
            tr = np.einsum("ab...,ab...->...", gu, k2.full(st["at"]))
            st["at"] = st["at"] - (1.0/3.0)*tr*st["gt"]
        it += 1
    e0 = hist[0]["err"]
    if not (err < 1.0e3*tol or err < 1.0e-8*e0):
        raise RuntimeError(f"slice solve did not converge: err {err:.3e} after {it} "
                           f"corrections (first {e0:.3e})")
    return st, hist


def null_part(mom, h, nghost=4):
    """The part of M_i [3][N, N, N] that no longitudinal At_ij can remove: its Fourier
    components where the first difference vanishes (box mean and Nyquist corners)."""
    n = mom.shape[1]
    kap = first_symbol(n, h, nghost)
    solv = (kap*kap).sum(axis=0) > 0.0
    out = []
    for c in mom:
        ck = np.fft.fftn(c)
        ck[solv] = 0.0
        out.append(np.fft.ifftn(ck).real)
    return np.stack(out)
