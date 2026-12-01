"""Reference solutions and order tests for F9 (a stochastic integrator of proper order).

Track E package future/plan; specification f9/SPEC_F9.md. Standard library + numpy only. Nothing of
any paper's code is used; the tableau of Cruces and Germani (arXiv:2107.12735v2, Stochastic_PRD.tex
L793-855, as read by kb in SURVEY.md F9) is entered only as a test case.

Three problems, each with an exact (or exactly conditioned) reference:

A. Additive white noise (the Markov limit; AthenaK `noise = power, noise_scheme = markov`):
       dX = a(t, X) dt + b(t) dW,
   one-step methods in the class of explicit additive-noise stochastic Runge-Kutta (SRA) schemes
       Y1 = Y0 + h sum_i alpha_i a(t + c0_i h, H_i) + sum_j (beta1_j dW + beta2_j dZ/h) b(t + c1_j h)
       H_i = Y0 + h sum_{k<i} A0_ik a(t + c0_k h, H_k) + sum_j B0_ij b(t + c1_j h) dZ/h
   with dW = I_(1) and dZ = I_(1,0) = int_t^{t+h} (W(s) - W(t)) ds. Strong order 1.5 needs
   (derived in SPEC_F9.md section 3 from the Ito-Taylor expansion):
       C1 sum alpha = 1             C2 sum alpha c0 = 1/2        C3 sum alpha (A0 1) = 1/2
       C4 sum beta1 = 1             C5 sum beta2 = 0
       C6 sum beta1 c1 = 1          C7 sum beta2 c1 = -1
       C8 sum alpha (B0 1) = 1      C9 sum alpha (B0 1)^2 = 3/2
B. Linear test with exact solution: a = -lam X, b(t) = b0 (1 + eps sin 2 pi t): X(T) is a
   Gaussian functional of the path; the reference integrates it on a fine grid from the fine
   increments (dW_f, dZ_f) with local error O(h_f^2.5).
C. Deterministic window forcing (the frozen-draw production case of the Mukhanov-Sasaki sources):
       R'' + 3 H R' + (k/a)^2 R = 0,  a = exp(H t),
       X'' + 3 H X' + (k/a)^2 X = S(t) = R W'' + (2 R' + 3 H R) W',
       W = (1 + tanh[s ln(sigma a H/k)])/2,
   whose exact solution is X = W R (SPEC_F9.md section 2). Two ways to put S into RK4:
   'stage' (S evaluated at every stage: AthenaK, scalar_field_noise.cpp L769-794) and 'held'
   (the step integral of S divided by h added to every stage: paper B, PRD_v2.tex L494-497,
   L698-711).
"""
import math

import numpy as np

# ------------------------------------------------------------------------------- tableaux


def tableau(name):
    """Return a dict with alpha, c0, A0 (s x s, strictly lower), B0 (s x m), c1 (m), beta1, beta2."""
    if name == "em":   # Euler-Maruyama
        return dict(alpha=[1.0], c0=[0.0], A0=[[0.0]], B0=[[0.0]], c1=[0.0], beta1=[1.0], beta2=[0.0])
    if name == "rk4_held":   # classical RK4, b(t) dW added once (the increment held over the stages)
        return dict(alpha=[1/6, 1/3, 1/3, 1/6], c0=[0, .5, .5, 1],
                    A0=[[0, 0, 0, 0], [.5, 0, 0, 0], [0, .5, 0, 0], [0, 0, 1, 0]],
                    B0=[[0], [0], [0], [0]], c1=[0.0], beta1=[1.0], beta2=[0.0])
    if name == "cg_printed":   # 2107.12735v2 L793-855 as printed (read by kb, SURVEY.md F9)
        return dict(alpha=[1/6, 1/6, 2/3], c0=[0, 1, .5],
                    A0=[[0, 0, 0], [1, 0, 0], [.25, .25, 0]],
                    B0=[[0, 0, 0], [0, 0, 0], [1, .5, 0]], c1=[1, 0, 0],
                    beta1=[1, 0, 0], beta2=[1, -1, 0])
    if name == "cg_reversed":   # the same with beta2 -> -beta2 (meets C7)
        t = tableau("cg_printed")
        t["beta2"] = [-1, 1, 0]
        return t
    if name == "rk4_sra":   # this package: RK4 drift (deterministic order 4) + noise of strong order 1.5
        # noise nodes c1 = (1, 0): b(t + h) and b(t); stage rows B0 sums (0, 3/2, 3/2, 0)
        return dict(alpha=[1/6, 1/3, 1/3, 1/6], c0=[0, .5, .5, 1],
                    A0=[[0, 0, 0, 0], [.5, 0, 0, 0], [0, .5, 0, 0], [0, 0, 1, 0]],
                    B0=[[0, 0], [0, 1.5], [0, 1.5], [0, 0]], c1=[1.0, 0.0],
                    beta1=[1.0, 0.0], beta2=[-1.0, 1.0])
    raise KeyError(name)


def order_conditions(t):
    """Residuals of C1..C9 (zero when met) and, for information, the classical RK4 conditions."""
    al = np.array(t["alpha"], float)
    c0 = np.array(t["c0"], float)
    A0 = np.array(t["A0"], float)
    B0 = np.array(t["B0"], float)
    c1 = np.array(t["c1"], float)
    b1 = np.array(t["beta1"], float)
    b2 = np.array(t["beta2"], float)
    rb = B0.sum(axis=1)
    ra = A0.sum(axis=1)
    res = {
        "C1": al.sum() - 1.0,
        "C2": al @ c0 - 0.5,
        "C3": al @ ra - 0.5,
        "C4": b1.sum() - 1.0,
        "C5": b2.sum(),
        "C6": b1 @ c1 - 1.0,
        "C7": b2 @ c1 + 1.0,
        "C8": al @ rb - 1.0,
        "C9": al @ rb**2 - 1.5,
    }
    # deterministic order 3 and 4 (for information; autonomous form with c0 = A0 1)
    res["D3a"] = al @ c0**2 - 1/3
    res["D3b"] = al @ (A0 @ c0) - 1/6
    res["D4a"] = al @ c0**3 - 1/4
    res["D4b"] = al @ (c0*(A0 @ c0)) - 1/8
    res["D4c"] = al @ (A0 @ c0**2) - 1/12
    res["D4d"] = al @ (A0 @ (A0 @ c0)) - 1/24
    return res


def sra_step(t, a, b, tn, y, h, dW, dZ):
    """One step of an SRA scheme for arrays y (paths), dW, dZ (same shape)."""
    al, c0, A0 = t["alpha"], t["c0"], t["A0"]
    B0, c1, b1, b2 = t["B0"], t["c1"], t["beta1"], t["beta2"]
    s = len(al)
    bj = [b(tn + c1[j]*h) for j in range(len(c1))]
    k = []
    for i in range(s):
        H = y.copy()
        for kk in range(i):
            if A0[i][kk] != 0.0:
                H = H + h*A0[i][kk]*k[kk]
        for j in range(len(c1)):
            if B0[i][j] != 0.0:
                H = H + B0[i][j]*bj[j]*dZ/h
        k.append(a(tn + c0[i]*h, H))
    y1 = y + h*sum(al[i]*k[i] for i in range(s))
    for j in range(len(c1)):
        y1 = y1 + (b1[j]*dW + b2[j]*dZ/h)*bj[j]
    return y1


# ----------------------------------------------------------------------- Brownian increments


def fine_increments(rng, npath, nfine, hf):
    """Exact joint samples of (dW, dZ) on every fine step: dW = sqrt(h) U1,
    dZ = h^(3/2) (U1 + U2/sqrt 3)/2 (Var dZ = h^3/3, Cov = h^2/2)."""
    u1 = rng.standard_normal((nfine, npath))
    u2 = rng.standard_normal((nfine, npath))
    dW = math.sqrt(hf)*u1
    dZ = hf**1.5*0.5*(u1 + u2/math.sqrt(3.0))
    return dW, dZ


def coarsen(dW, dZ, hf, factor):
    """Exact (dW, dZ) of steps made of `factor` fine steps."""
    nf, npath = dW.shape
    nc = nf//factor
    dWr = dW.reshape(nc, factor, npath)
    dZr = dZ.reshape(nc, factor, npath)
    # W(s) - W(t_n) at the start of each fine sub-step
    wstart = np.cumsum(dWr, axis=1) - dWr
    DW = dWr.sum(axis=1)
    DZ = (dZr + wstart*hf).sum(axis=1)
    return DW, DZ


def strong_errors(scheme, a, b, x0, T, npath=2000, nfine=2**12, levels=(2, 3, 4, 5, 6, 7), seed=1,
                  ref=None):
    """Strong error sqrt(E|Y_h(T) - X_ref(T)|^2) for h = T/2^l. ref(dW_f, dZ_f, hf) gives X_ref(T);
    without it the reference is the scheme 'rk4_sra' on the fine grid."""
    rng = np.random.default_rng(seed)
    hf = T/nfine
    dWf, dZf = fine_increments(rng, npath, nfine, hf)
    if ref is None:
        tr = tableau("rk4_sra")
        y = np.full(npath, x0, float)
        for n in range(nfine):
            y = sra_step(tr, a, b, n*hf, y, hf, dWf[n], dZf[n])
        xref = y
    else:
        xref = ref(dWf, dZf, hf)
    tb = tableau(scheme)
    out = []
    for lev in levels:
        nc = 2**lev
        h = T/nc
        DW, DZ = coarsen(dWf, dZf, hf, nfine//nc)
        y = np.full(npath, x0, float)
        for n in range(nc):
            y = sra_step(tb, a, b, n*h, y, h, DW[n], DZ[n])
        err = math.sqrt(np.mean((y - xref)**2))
        out.append((h, err, err/math.sqrt(npath)))
    return out


def fitted_order(errs, last=3):
    h = np.array([e[0] for e in errs])[-last:]
    e = np.array([e[1] for e in errs])[-last:]
    return float(np.polyfit(np.log(h), np.log(e), 1)[0])


def linear_reference(lam, b, x0, T):
    """Exact X(T) for dX = -lam X dt + b(t) dW from fine (dW_f, dZ_f): on each fine step
    int g(s) dW = g(t) dW + g'(t)(h dW - dZ) + O(h^2.5) with g(s) = exp(-lam (T - s)) b(s)."""
    def ref(dWf, dZf, hf):
        nf = dWf.shape[0]
        t = np.arange(nf)*hf
        eps = 1e-6
        g = np.exp(-lam*(T - t))*b(t)
        gp = (np.exp(-lam*(T - t - eps))*b(t + eps) - np.exp(-lam*(T - t + eps))*b(t - eps))/(2*eps)
        return math.exp(-lam*T)*x0 + (g[:, None]*dWf + gp[:, None]*(hf*dWf - dZf)).sum(axis=0)
    return ref


# --------------------------------------------------------------- C: deterministic window forcing


class WindowProblem:
    """R'' + 3H R' + (k/a)^2 R = 0 (real Bunch-Davies-like start), X = W R exactly."""

    def __init__(self, k=8.0, H=1.0, sigma=1.0, s=5.0):
        self.k, self.H, self.sigma, self.s = k, H, sigma, s

    def window(self, t):
        H, s = self.H, self.s
        x = s*np.log(self.sigma*np.exp(H*t)*H/self.k)
        th = np.tanh(x)
        sech2 = 1.0 - th**2
        W = 0.5*(1 + th)
        W1 = 0.5*s*sech2*H
        W2 = -s*s*th*sech2*H*H
        return W, W1, W2

    def rhs(self, t, u):
        """u = (R, R', X, X') with the source evaluated at t."""
        H, k = self.H, self.k
        a = np.exp(H*t)
        R, Rp, X, Xp = u
        W, W1, W2 = self.window(t)
        S = R*W2 + (2*Rp + 3*H*R)*W1
        return np.array([Rp, -3*H*Rp - (k/a)**2*R, Xp, -3*H*Xp - (k/a)**2*X + S])

    def rhs_nosrc(self, t, u):
        f = self.rhs(t, u)
        W, W1, W2 = self.window(t)
        R, Rp = u[0], u[1]
        f[3] -= R*W2 + (2*Rp + 3*self.H*R)*W1
        return f

    def start(self, t0):
        # R(t0), R'(t0) of a sub-horizon mode (any smooth start: the identity X = W R is exact)
        a0 = math.exp(self.H*t0)
        w = self.k/a0
        R0, Rp0 = math.cos(0.3)/a0, -w*math.sin(0.3)/a0
        W, W1, _ = self.window(t0)
        return np.array([R0, Rp0, W*R0, W1*R0 + W*Rp0])

    def integrate(self, t0, t1, nstep, mode="stage", nsub=64):
        h = (t1 - t0)/nstep
        u = self.start(t0)
        for n in range(nstep):
            t = t0 + n*h
            if mode == "stage":
                f = self.rhs
                k1 = f(t, u)
                k2 = f(t + h/2, u + h/2*k1)
                k3 = f(t + h/2, u + h/2*k2)
                k4 = f(t + h, u + h*k3)
            else:   # held: the step mean of S (fine quadrature of S along the RK4 path is not
                # available to the code; we take S on the exact R, as paper B integrates the
                # mode function in lockstep), added to every stage
                ts = t + (np.arange(nsub) + 0.5)*h/nsub
                Rs, Rps = self.exact_R(ts)
                W, W1, W2 = self.window(ts)
                Sbar = np.mean(Rs*W2 + (2*Rps + 3*self.H*Rs)*W1)
                f = self.rhs_nosrc
                add = np.array([0, 0, 0, Sbar])
                k1 = f(t, u) + add
                k2 = f(t + h/2, u + h/2*k1) + add
                k3 = f(t + h/2, u + h/2*k2) + add
                k4 = f(t + h, u + h*k3) + add
            u = u + h/6*(k1 + 2*k2 + 2*k3 + k4)
        return u

    def exact_R(self, ts, t0=None):
        """R on a dense fine RK4 grid from the start (cached), interpolated by cubic Hermite."""
        if not hasattr(self, "_fine"):
            t0f, t1f, nf = self._range
            h = (t1f - t0f)/nf
            u = self.start(t0f)[:2]
            tt = [t0f]
            uu = [u.copy()]
            for n in range(nf):
                t = t0f + n*h
                f = lambda tt_, v: np.array([v[1], -3*self.H*v[1] - (self.k/np.exp(self.H*tt_))**2*v[0]])
                k1 = f(t, u); k2 = f(t + h/2, u + h/2*k1); k3 = f(t + h/2, u + h/2*k2); k4 = f(t + h, u + h*k3)
                u = u + h/6*(k1 + 2*k2 + 2*k3 + k4)
                tt.append(t + h); uu.append(u.copy())
            self._fine = (np.array(tt), np.array(uu), h)
        tt, uu, h = self._fine
        ts = np.atleast_1d(ts)
        i = np.clip(((ts - tt[0])/h).astype(int), 0, len(tt) - 2)
        x = (ts - tt[i])/h
        p0, p1 = uu[i, 0], uu[i + 1, 0]
        m0, m1 = uu[i, 1]*h, uu[i + 1, 1]*h
        h00 = 2*x**3 - 3*x**2 + 1; h10 = x**3 - 2*x**2 + x; h01 = -2*x**3 + 3*x**2; h11 = x**3 - x**2
        R = h00*p0 + h10*m0 + h01*p1 + h11*m1
        dh00 = 6*x**2 - 6*x; dh10 = 3*x**2 - 4*x + 1; dh01 = -6*x**2 + 6*x; dh11 = 3*x**2 - 2*x
        Rp = (dh00*p0 + dh10*m0 + dh01*p1 + dh11*m1)/h
        return R, Rp

    def error(self, t0, t1, nstep, mode, nfine=2**16):
        """|X(t1) - W R(t1)| / |W R(t1)|, R from a fine RK4 run of 2^16 steps (error ~1e-16 relative)."""
        if getattr(self, "_range", None) != (t0, t1, nfine):
            self._range = (t0, t1, nfine)
            if hasattr(self, "_fine"):
                del self._fine
        u = self.integrate(t0, t1, nstep, mode)
        W, _, _ = self.window(t1)
        R = float(self.exact_R(np.array([t1]))[0][0])
        return abs(u[2] - W*R)/abs(W*R)
