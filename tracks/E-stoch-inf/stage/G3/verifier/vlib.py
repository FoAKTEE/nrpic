"""Library of the fresh G3 verifier of Track E (stage/G3/verifier). Written from the format comments of
athenak/src/scalar_field/scalar_field_io.cpp (NRSFDMP1) and scalar_field_diag.cpp (NRSFDMP2), the potential of
scalar_field.hpp, and SCOPE 4d.1/4d.9; it imports nothing of the track's scripts.

    hdr = dump_header(path)                    # layout, names, blocks, time
    f = read_fields(path, ["phi", "Pi"])       # global arrays [k, j, i] (x fastest in memory order of the file)
    pot = Potential(lam, vev); bg = Background(pot, phi0, pi0)
    tab = DNTable(pot, phi_e, phi_cells, v_cells); dn = tab(phi_cells, v_cells)
"""
import os
import re

import numpy as np
from numpy.polynomial import chebyshev as C
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

PI = np.pi
NRSFDMP1_NAMES = ["phi", "Pi", "chi", "K", "alpha", "H", "Mx", "My", "Mz", "E"]


# ----------------------------------------------------------------------------------------------- dump reader
def dump_header(path):
    with open(path, "rb") as fp:
        magic = fp.read(8).decode("ascii")
        if magic not in ("NRSFDMP1", "NRSFDMP2"):
            raise ValueError(f"{path}: magic {magic!r}")
        nmb, nx1, nx2, nx3, nvar, cycle, nnoise = (int(v) for v in np.frombuffer(fp.read(56), "<i8"))
        time = float(np.frombuffer(fp.read(8), "<f8")[0])
        if magic == "NRSFDMP2":
            names = [fp.read(16).split(b"\0")[0].decode("ascii") for _ in range(nvar)]
        else:
            names = NRSFDMP1_NAMES + [f"noise{n}" for n in range(nnoise)]
            if len(names) != nvar:
                raise ValueError(f"{path}: nvar {nvar} vs {len(names)} names")
        off = fp.tell()
    ncell = nx1 * nx2 * nx3
    blocks = []
    with open(path, "rb") as fp:
        for m in range(nmb):
            fp.seek(off)
            loc = np.frombuffer(fp.read(32), "<i8").astype(int)
            ext = np.frombuffer(fp.read(48), "<f8").copy()
            blocks.append(dict(level=loc[0], lx=(loc[1], loc[2], loc[3]), ext=ext, data_offset=off + 80))
            off += 80 + nvar * ncell * 8
    size = os.path.getsize(path)
    if off != size:
        raise ValueError(f"{path}: layout ends at {off}, file has {size} bytes")
    return dict(magic=magic, nmb=nmb, nx=(nx1, nx2, nx3), nvar=nvar, cycle=cycle, nnoise=nnoise, time=time,
                names=names, blocks=blocks)


def read_fields(path, names, hdr=None):
    """Global arrays a[k, j, i] (i along x1) of the named variables, blocks placed by their logical location."""
    hdr = hdr or dump_header(path)
    nx1, nx2, nx3 = hdr["nx"]
    if any(b["level"] != 0 for b in hdr["blocks"]):
        raise ValueError("refined mesh: not handled by this reader")
    nb = [max(b["lx"][d] for b in hdr["blocks"]) + 1 for d in range(3)]
    out = {}
    mm = np.memmap(path, dtype="<f8", mode="r")
    for name in names:
        v = hdr["names"].index(name)
        g = np.empty((nb[2] * nx3, nb[1] * nx2, nb[0] * nx1))
        for b in hdr["blocks"]:
            start = (b["data_offset"] + v * nx1 * nx2 * nx3 * 8) // 8
            arr = np.asarray(mm[start:start + nx1 * nx2 * nx3]).reshape(nx3, nx2, nx1)
            l1, l2, l3 = b["lx"]
            g[l3 * nx3:(l3 + 1) * nx3, l2 * nx2:(l2 + 1) * nx2, l1 * nx1:(l1 + 1) * nx1] = arr
        out[name] = g
    del mm
    return out


def cell_centres(hdr):
    """x1, x2, x3 of the cell centres as global arrays [k, j, i] (uniform mesh)."""
    nx1, nx2, nx3 = hdr["nx"]
    nb = [max(b["lx"][d] for b in hdr["blocks"]) + 1 for d in range(3)]
    X = [np.empty((nb[2] * nx3, nb[1] * nx2, nb[0] * nx1)) for _ in range(3)]
    for b in hdr["blocks"]:
        e = b["ext"]
        c = [e[0] + (np.arange(nx1) + 0.5) * (e[1] - e[0]) / nx1,
             e[2] + (np.arange(nx2) + 0.5) * (e[3] - e[2]) / nx2,
             e[4] + (np.arange(nx3) + 0.5) * (e[5] - e[4]) / nx3]
        Z, Y, Xg = np.meshgrid(c[2], c[1], c[0], indexing="ij")
        l1, l2, l3 = b["lx"]
        sl = (slice(l3 * nx3, (l3 + 1) * nx3), slice(l2 * nx2, (l2 + 1) * nx2), slice(l1 * nx1, (l1 + 1) * nx1))
        X[0][sl], X[1][sl], X[2][sl] = Xg, Y, Z
    return X


# ----------------------------------------------------------------------------------------------- decks and logs
def parse_deck(text):
    """{block: {key: value-string}} of an athinput text."""
    out, blk = {}, None
    for line in text.splitlines():
        s = line.split("#")[0].strip()
        if s.startswith("<") and s.endswith(">"):
            blk = s[1:-1].strip()
            out.setdefault(blk, {})
        elif "=" in s and blk is not None:
            k, v = s.split("=", 1)
            out[blk][k.strip()] = v.strip()
    return out


def member_cmd(logpath):
    """(deck path, {block/key: value}) from the '# cmd:' line of a member log."""
    with open(logpath, errors="replace") as fp:
        for line in fp:
            if line.startswith("# cmd:"):
                toks = line.split()[2:]
                if "-i" not in toks:      # a restart (-r) or another tool: not a G3 member start
                    return None, None
                deck = toks[toks.index("-i") + 1]
                over = {}
                for t in toks:
                    m = re.match(r"^([A-Za-z0-9_]+)/([A-Za-z0-9_]+)=(.*)$", t)
                    if m:
                        over[f"{m.group(1)}/{m.group(2)}"] = m.group(3)
                return deck, over
    return None, None


def log_completed(logpath):
    txt = open(logpath, errors="replace").read()
    return ("Terminating on time limit" in txt) and ("# exit=0" in txt)


# ----------------------------------------------------------------------------------------------- potential, map
class Potential:
    """V = lambda v^4 phi^2 P / (3 Q^2), P = 3 phi^2 + 2 sqrt2 phi v + 6 v^2, Q = 3 phi^2 + 2 v^2 (code units)."""

    def __init__(self, lam, vev):
        self.lam, self.v = float(lam), float(vev)

    def V(self, p):
        v = self.v
        P = 3 * p * p + 2 * np.sqrt(2.0) * p * v + 6 * v * v
        Q = 3 * p * p + 2 * v * v
        return self.lam * v ** 4 * p * p * P / (3.0 * Q * Q)

    def lnV_prime_naive(self, p):
        """d ln V / d phi as 2/p + P'/P - 2 Q'/Q (cancels to 1e-7 of its terms near the inflection point)."""
        v = self.v
        P = 3 * p * p + 2 * np.sqrt(2.0) * p * v + 6 * v * v
        Q = 3 * p * p + 2 * v * v
        return 2.0 / p + (6 * p + 2 * np.sqrt(2.0) * v) / P - 2.0 * (6 * p) / Q

    def lnV_prime(self, p):
        """d ln V / d phi in factored form: 2PQ + pP'Q - 2pPQ' = -6 sqrt2 v (p + sqrt2 v)^2 (p - sqrt2 v), so
        V'/V = -6 sqrt2 v (p + sqrt2 v)^2 (p - sqrt2 v) / (p P Q): no cancellation but that of p + sqrt2 v
        (the double root: the inflection point at phi = -sqrt2 v)."""
        v = self.v
        s2 = np.sqrt(2.0)
        P = 3 * p * p + 2 * s2 * p * v + 6 * v * v
        Q = 3 * p * p + 2 * v * v
        return -6 * s2 * v * (p + s2 * v) ** 2 * (p - s2 * v) / (p * P * Q)

    def dV(self, p):
        return self.V(p) * self.lnV_prime(p)


class Background:
    """Homogeneous universe from the deck's (phi0, pi0) at t = 0, a = 1 (N counted from N*), DOP853 in t."""

    def __init__(self, pot, phi0, pi0, tmax=60.0):
        self.pot = pot

        def rhs(t, y):
            p, q, lna = y
            H = np.sqrt(8 * PI / 3 * (0.5 * q * q + pot.V(p)))
            return [q, -3 * H * q - pot.dV(p), H]
        self.sol = solve_ivp(rhs, (0.0, tmax), [phi0, pi0, 0.0], method="DOP853", rtol=1e-13, atol=1e-18,
                             dense_output=True)

    def at_N(self, N):
        t = brentq(lambda t: self.sol.sol(t)[2] - N, 0.0, self.sol.t[-1], xtol=1e-15, rtol=1e-15)
        p, q, _ = self.sol.sol(t)
        return dict(t=t, phi=p, Pi=q, H=np.sqrt(8 * PI / 3 * (0.5 * q * q + self.pot.V(p))))


def dn_rk4(pot, phi_e, phi, v, pref, h=2.5e-4, nmax=None):
    """e-folds from (phi, v) to phi = phi_e of the homogeneous universe; classical RK4 in N on (u = phi - pref, v),
    all points at once; the crossing by the cubic Hermite polynomial in N between two steps (phi_N = v)."""
    u = np.asarray(phi, float) - pref
    v = np.asarray(v, float).copy()
    ue = phi_e - pref
    sgn = np.sign(ue - u)
    done = np.zeros(u.shape, bool)
    N = np.zeros(u.shape)
    res = np.full(u.shape, np.nan)

    def f(uu, vv):
        eps = 4 * PI * vv * vv
        return vv, -(3.0 - eps) * (vv + pot.lnV_prime(pref + uu) / (8 * PI))
    for n in range(nmax or int(12.0 / h)):
        k1u, k1v = f(u, v)
        k2u, k2v = f(u + 0.5 * h * k1u, v + 0.5 * h * k1v)
        k3u, k3v = f(u + 0.5 * h * k2u, v + 0.5 * h * k2v)
        k4u, k4v = f(u + h * k3u, v + h * k3v)
        un = u + h * (k1u + 2 * k2u + 2 * k3u + k4u) / 6
        vn = v + h * (k1v + 2 * k2v + 2 * k3v + k4v) / 6
        cross = (~done) & (sgn * (un - ue) >= 0)
        if np.any(cross):
            i = np.where(cross)[0]
            # cubic Hermite on [0, h] in s: p(0)=u, p'(0)=v, p(h)=un, p'(h)=vn; root by bisection then Newton
            a0, a1, b0, b1 = u[i], v[i], un[i], vn[i]

            def herm(s):
                t = s / h
                return ((2 * t ** 3 - 3 * t ** 2 + 1) * a0 + (t ** 3 - 2 * t ** 2 + t) * h * a1
                        + (-2 * t ** 3 + 3 * t ** 2) * b0 + (t ** 3 - t ** 2) * h * b1) - ue
            lo, hi = np.zeros(i.size), np.full(i.size, h)
            for _ in range(60):
                mid = 0.5 * (lo + hi)
                s_mid = sgn[i] * herm(mid) >= 0
                hi = np.where(s_mid, mid, hi)
                lo = np.where(s_mid, lo, mid)
            res[i] = N[i] + 0.5 * (lo + hi)
            done[i] = True
        u, v = un, vn
        N = N + h
        if done.all():
            break
    if not done.all():
        raise RuntimeError("dn_rk4: phi_e not reached")
    return res


def dn_dop853(pot, phi_e, phi, v, pref):
    """Independent path: DOP853 in cosmic time on (u, Pi, ln a), H from Friedmann, an event at phi_e."""
    out = []
    for p0, v0 in zip(np.atleast_1d(phi), np.atleast_1d(v)):
        H0 = np.sqrt(8 * PI * pot.V(p0) / (3 - 4 * PI * v0 * v0))
        q0 = v0 * H0

        def rhs(t, y):
            uu, q, lna = y
            p = pref + uu
            H = np.sqrt(8 * PI / 3 * (0.5 * q * q + pot.V(p)))
            return [q, -3 * H * q - pot.dV(p), H]

        def ev(t, y):
            return y[0] - (phi_e - pref)
        ev.terminal = True
        s = solve_ivp(rhs, (0.0, 200.0), [p0 - pref, q0, 0.0], method="DOP853", rtol=1e-12,
                      atol=[1e-20, 1e-20, 1e-13], events=ev)
        out.append(s.y_events[0][0][2])
    return np.array(out)


class DNTable:
    """DN(phi, v) as a 2-D Chebyshev series over the rectangle that holds the given cells (margin 2 per cent),
    node values by dn_rk4."""

    def __init__(self, pot, phi_e, phi, v, n_phi=28, n_v=12, margin=0.02, h=2.5e-4):
        self.pref = float(np.mean(phi))
        plo, phi_hi = float(np.min(phi)), float(np.max(phi))
        vlo, vhi = float(np.min(v)), float(np.max(v))
        dp, dv = (phi_hi - plo) * margin, (vhi - vlo) * margin
        self.pa, self.pb = plo - dp, phi_hi + dp
        self.va, self.vb = vlo - dv, vhi + dv
        xp = np.cos(PI * (np.arange(n_phi) + 0.5) / n_phi)
        xv = np.cos(PI * (np.arange(n_v) + 0.5) / n_v)
        X, Y = np.meshgrid(xp, xv, indexing="ij")
        P = self._from_x(X, self.pa, self.pb)
        Vv = self._from_x(Y, self.va, self.vb)
        F = dn_rk4(pot, phi_e, P.ravel(), Vv.ravel(), self.pref, h=h).reshape(n_phi, n_v)
        self.offset = float(F.mean())
        A = C.chebvander2d(X.ravel(), Y.ravel(), [n_phi - 1, n_v - 1])
        self.coef = np.linalg.solve(A, (F - self.offset).ravel()).reshape(n_phi, n_v)
        self.n = (n_phi, n_v)

    @staticmethod
    def _from_x(x, a, b):
        return 0.5 * (a + b) + 0.5 * (b - a) * x

    def __call__(self, phi, v, chunk=1 << 18):
        phi = np.asarray(phi, float).ravel()
        v = np.asarray(v, float).ravel()
        out = np.empty(phi.size)
        for s in range(0, phi.size, chunk):
            x = (2 * phi[s:s + chunk] - (self.pa + self.pb)) / (self.pb - self.pa)
            y = (2 * v[s:s + chunk] - (self.va + self.vb)) / (self.vb - self.va)
            out[s:s + chunk] = C.chebval2d(x, y, self.coef)
        return out + self.offset


# ----------------------------------------------------------------------------------------------- statistics
NUS = (2.0, 3.0, 4.0, 4.5, 5.0)


def one_point(x, sigma_fixed=None):
    """Moments and two-sided exceedance fractions of a sample (mean removed); thresholds nu times its own s.d.
    and, if given, nu times sigma_fixed."""
    x = np.asarray(x, float).ravel()
    c = x - x.mean()
    var = float(np.mean(c * c))
    sd = np.sqrt(var)
    out = dict(var=var, skew=float(np.mean(c ** 3) / var ** 1.5), exkurt=float(np.mean(c ** 4) / var ** 2 - 3.0))
    for nu in NUS:
        out[f"Fp{nu:g}"] = float(np.mean(c > nu * sd))
        out[f"Fm{nu:g}"] = float(np.mean(c < -nu * sd))
        if sigma_fixed is not None:
            out[f"FpL{nu:g}"] = float(np.mean(c > nu * sigma_fixed))
            out[f"FmL{nu:g}"] = float(np.mean(c < -nu * sigma_fixed))
    return out


def asym(fp, fm):
    return (fp - fm) / (fp + fm)
