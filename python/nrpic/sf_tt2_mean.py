"""Ensemble mean over realisations of the second-order transverse-traceless (TT) power of
a stochastic-inflation run, per wave vector and per shell of the mesh, with its variance:
the expectation of a RUN on that mesh (stencil symbols, step and scheme of the code), no
realisation drawn.

Nothing here is a simulation code: perturbation theory about the Friedmann background of
the lockstep data, built on nrpic.sf_tt2 (the per-realisation reference, whose quadratic
source and first-order system are used unchanged).  Derivation:
tracks/core/JOURNAL-tt2-ensemble.md entry 1; interface: tracks/core/interfaces/
tt_second_order_mean.md.

Setting (a deck outside it is refused): geodesic slicing, zero shift, no damping, chi =
psi^-4, periodic cubic mesh, <scalar_field> noise = mukhanov_sasaki at noise_level = 0,
scalar sector alone or with the tensor sources (noise_tensor_mode_eq = shells); the three
scalar kicks all on, or all off with the slice holding the modes (the "F6" form).

    first order   F_k = sum_mu a^mu_k T^mu_k(t)      (k in K = +- kick set, mu a stochastic
                  degree of freedom: R, and +, x with the tensor sources), a complex
                  Gaussian draws, a_(-k) = conj(a_k), <a conj(a)> = 1
    second order  X^s_q = sum over unordered pairs p = {(k1, mu), (k2, nu)}, k1 + k2 = q
                  mod N, of a^mu_k1 a^nu_k2 Z^s_p(t)
    d_t Z = -2 W,  d_t W = K_b W + (chi_b/2) q2s(q) Z + c_p sigma_p eps^s_ij B_ij(T1, T2)/2
    mean          <X^s_q conj(X^s'_q)> = sum_p w_p Z^s_p conj(Z^s'_p)       (connected part;
                  the disconnected part lives at q = 0 only)

B the symmetric bilinear form of sf_tt2.quadratic_source (TSO (2.8)), c_p = 2 (1 for a
pair of one mode with itself), w_p = 1 (2), sigma_p the sign of an aliased pair.  Other
gauges add one instantaneous bilinear term per pair (gauge_forms).  X^s_q is the
coefficient of exp(i q.(x - x0)); the transform of a mesh field divided by N^3, as
sf_tt2.Projector.coefficients returns it, is exp(i pi sum(q)/N) times it (phase_q).

What a mean of this module is the mean OF: the ensemble the code draws, in which a mode
of the hemisphere is a_k T_k exp(i k.x) + c.c. with ONE complex draw, a travelling wave
while T_k rotates.  That ensemble is not isotropic on the lattice and has a net momentum
(interface text, section 7a); it is not the vacuum state of the quantum field.
"""
import numpy as np

from . import rng
from . import scalar_field as sf
from . import sf_tensor as st
from . import sf_tt2 as t2

REST = ("ricci", "chi", "extrinsic")
SOURCE_KEYS = ("g", "dg", "ddg", "a", "u", "du", "ddu", "kap", "dG")
GAUGE_KEYS = ("g", "u", "psi", "dpsi", "de", "ded", "dde", "ed", "h", "hd", "dh", "Psi",
              "dPsi", "ddPsi")
CHANNELS = ("matter", "rest", "dec")
GAUGES = ("syn", "poisson", "poisson91", "flat", "flat2")
VARIANTS = ("code", "syn", "poisson", "poisson91", "flat", "flat2", "matter", "rest",
            "dec", "flat_metric")
DOF = {"R": 0, "+": st.DOF_TENSOR_PLUS, "x": st.DOF_TENSOR_CROSS}
# <scalar_field> noise_draws = independent: every degree of freedom splits in two with
# independent draws, "<dof>:re" (the real part of its mode function, the draw of the
# degree of freedom itself) and "<dof>:im" (i times the imaginary part, the second draw)
for _d in ("R", "+", "x"):
    DOF[_d + ":re"] = DOF[_d]
    DOF[_d + ":im"] = rng.stochastic_second_draw(DOF[_d])


# ------------------------------------------------------------------------------ the deck
def model_from_deck(deck, mode_file=None, tensor_mode_file=None):
    """(keyword arguments of sf_tt2.Reference, kicks) from a deck dict of
    sf_tt2.read_deck.  kicks = False for a deck with the three scalar kicks off (the slice
    holds the modes); a deck with some of them off, and every deck sf_tt2.model_from_deck
    refuses (noise_level != 0, a lapse, a shift, damping, several fields, ...), is
    refused."""
    d = dict(deck)
    keys = [("scalar_field", k) for k in ("noise_kick_pi", "noise_kick_k", "noise_kick_a")]
    flags = [d.get(k, "true") for k in keys]
    if all(f == "false" for f in flags):
        kicks = False
        for k in keys:
            d.pop(k, None)
    elif all(f == "true" for f in flags):
        kicks = True
    else:
        raise ValueError("the scalar kicks noise_kick_pi, noise_kick_k, noise_kick_a must "
                         "be all on or all off")
    m = t2.model_from_deck(d, mode_file, tensor_mode_file)
    if m["nmax2"] > (m["nroot"]//2 - 1)**2:
        raise ValueError("noise_nmax2 above (N/2 - 1)^2")
    return m, kicks


class Transfer(t2.Reference):
    """The first-order system of sf_tt2.Reference for a unit draw of one stochastic
    degree of freedom dof ("R": alpha_n = 1; "+", "x": beta^s_n = 1) and no other:
    state[3:7] are then the transfer functions T^dof_k of the hemisphere modes."""

    def __init__(self, dof, kicks=True, **model):
        self.kicks = kicks
        model = dict(model, second_order=False, draws="pair")
        # "<dof>:re", "<dof>:im": the transfer of one part of the mode function (the
        # system is real-linear: the two transfers add up to that of the whole)
        base, _, part = dof.partition(":")
        if part:
            if part not in ("re", "im"):
                raise ValueError("part of a degree of freedom: re or im")
            cut = ((lambda x: np.asarray(x).real.astype(complex)) if part == "re"
                   else (lambda x: 1j*np.asarray(x).imag))
            if base == "R":
                model = dict(model, mode_r=cut(model["mode_r"]),
                             mode_dr=cut(model["mode_dr"]))
            elif model.get("tensor") is not None:
                model = dict(model, tensor=dict(model["tensor"],
                                                h=cut(model["tensor"]["h"]),
                                                dh=cut(model["tensor"]["dh"])))
        super().__init__(**model)
        m = self.n.shape[0]
        if base == "R":
            self.alpha = np.ones(m, dtype=complex)
            self.tpol = None
        else:
            if self.tensor is None:
                raise ValueError("no tensor sector in this model")
            self.alpha = np.zeros(m, dtype=complex)
            kap = st.wave_vector(self.n, model["nroot"], model.get("nghost", 4),
                                 model.get("projector", "stencil"))
            ep, ec = st.polarisation(kap)
            self.tpol = (ep if base == "+" else ec).transpose(1, 2, 0).astype(complex)
        self.dof = dof
        self.state = self.initial(model["phi0"], model["pi0"],
                                  model.get("slice_window", True))

    def background(self, bg, r, dr):
        b = super().background(bg, r, dr)
        if not self.kicks:
            b["src"] = 0.0*b["src"]
        return b


def transfers_of(model, kicks=True):
    """The Transfer objects of a model: "R" unless the scalar scale is zero, "+" and "x"
    with the tensor sources."""
    out = []
    # noise_draws = independent: two parts per degree of freedom, each with its own draw
    parts = (":re", ":im") if model.get("draws", "pair") == "independent" else ("",)
    if model.get("mode_scale", 1.0) != 0.0:
        out += [Transfer("R" + p, kicks, **model) for p in parts]
    if model.get("tensor") is not None:
        out += [Transfer(d + p, kicks, **model) for d in ("+", "x") for p in parts]
    if not out:
        raise ValueError("no stochastic sector")
    return out


# ------------------------------------------------------------------- wave-vector sets
def shell_vectors(n2max, n2min=1, which="hemisphere"):
    """Wave vectors q with n2min <= |q|^2 <= n2max and their multiplicities in the shell
    sums.  which = "hemisphere": one of each pair +-q (multiplicity 2; needed for the
    exact variance); "orbit": one per orbit of the 48 lattice symmetries, q_x >= q_y >=
    q_z >= 0 (multiplicity = size of the orbit).  AN APPROXIMATION: the ensemble of the
    code is not invariant under the lattice symmetries (one draw per pair +-k with a
    complex mode function is a wave travelling into the hemisphere of the mode set; only
    q -> -q is exact).  Measured error of a shell mean at 32 cells: below 1 per cent in
    the kick decks from t = 2, up to 5 per cent at t = 0.5; the axes of shell 1 of the F6
    form differ by 11 per cent (tt_second_order_mean.md section 7a)."""
    n, n2 = sf.mode_set(n2max)
    keep = n2 >= n2min
    n = n[keep]
    if which == "hemisphere":
        return n, 2.0*np.ones(n.shape[0])
    a = np.sort(np.abs(n), axis=1)[:, ::-1]
    rep, cnt = np.unique(a, axis=0, return_counts=True)
    return rep.astype(np.int64), 2.0*cnt


# ----------------------------------------------------------------------- bilinear forms
def gauge_forms(fl, a2, hub):
    """The quadratic forms [3, 3, X] that the gauge maps add to P[g2], from first-order
    fields fl (dict over the cells or pairs X): g, u, psi, dpsi[c], de[c] = D_c E, ded[c]
    = D_c E', dde[i, j] = D_i D_j E, ed = E', h, hd = h', dh[c, i, j], Psi = psi + H a^2
    E', dPsi[c], ddPsi[i, j] = D_i D_j Psi; a2 the square of the scale factor.

    syn: -u g (TT of the second-order part of gamma_ij/a^2 in the code's gauge);
    poisson: form (G.1); poisson91: form (9.1) with its item 1; flat: (G.1) plus (F.1)
    with -D_i Psi D_j Psi/(a H)^2 (the definition on the mesh); flat2: the same with +Psi
    D_i D_j Psi/(a H)^2 (equal in the continuum)."""
    g, u, psi, h, hd = fl["g"], fl["u"], fl["psi"], fl["h"], fl["hd"]
    de, ded, dde, ed = fl["de"], fl["ded"], fl["dde"], fl["ed"]
    out = {"syn": -u*g}
    dedh = np.einsum("kX,kijX->ijX", de, fl["dh"])
    hdot = ed*a2*(2.0*hub*h + hd)
    out["poisson"] = (-0.5*np.einsum("ikX,kjX->ijX", g, g)
                      + a2*ded[:, None]*ded[None, :] + np.einsum("ikX,jkX->ijX", dde, dde)
                      - 2.0*psi*h - hdot - dedh + 0.5*np.einsum("ikX,kjX->ijX", h, h))
    dpsi = fl["dpsi"]
    out["poisson91"] = (-u*g + a2*ded[:, None]*ded[None, :]
                        - 2.0*(dpsi[:, None]*de[None, :] + de[:, None]*dpsi[None, :])
                        - np.einsum("ikX,jkX->ijX", dde, dde) - hdot - dedh
                        - (np.einsum("kiX,jkX->ijX", h, dde)
                           + np.einsum("kjX,ikX->ijX", h, dde)))
    fst = (fl["Psi"]/hub)*(2.0*hub*h + hd)
    out["flat"] = out["poisson"] + fst - fl["dPsi"][:, None]*fl["dPsi"][None, :]/(a2*hub**2)
    out["flat2"] = out["poisson"] + fst + fl["Psi"]*fl["ddPsi"]/(a2*hub**2)
    return out


def mode_amplitudes(tr, state, b, gauge=False):
    """Amplitudes of the fields of the bilinear forms for the modes of the full set K =
    (K+, -K+) of a transfer (or of sf_tt2.Reference) at a state: dict of [.., 2 M], the
    second half the complex conjugate.  b: tr.background of the state.  gauge = False:
    the fields of sf_tt2.quadratic_source and dQ (the gradient of the flat-gauge field
    perturbation Q = f + (Pi_b/H) psi); gauge = True: the fields of gauge_forms."""
    sc, g, a, gg = state[3:7]
    q = tr.q.T                                              # [3, M]
    iq = 1j*q
    qq = (q*q).sum(axis=0)
    e = -0.75*np.einsum("am,bm,abm->m", q, q, g)/qq**2       # E = (3/4) lap^-2 dd g
    psi = 0.5*sc[2] - qq*e/3.0
    if not gauge:
        o = dict(g=g, a=a, u=sc[2], kap=sc[3] + 2.0*sc[4])
        o["dg"] = iq[:, None, None, :]*g[None]
        o["ddg"] = -tr.mh[:, :, None, None, :]*g[None, None]
        o["du"] = iq*sc[2]
        o["ddu"] = -tr.mh*sc[2]
        o["dG"] = iq[:, None, :]*gg[None]
        o["df"] = iq*sc[0]
        o["dQ"] = iq*(sc[0] + (b["pib"]/b["H"])*psi)
    else:
        ed = 1.5*np.einsum("am,bm,abm->m", q, q, a)/qq**2    # E' = -(3/2) lap^-2 dd a
        ep, ec = tr.ep_m.transpose(1, 2, 0), tr.ec_m.transpose(1, 2, 0)   # [3, 3, M]
        h = (ep*0.5*np.einsum("abm,abm->m", ep, g) + ec*0.5*np.einsum("abm,abm->m", ec, g))
        hd = -2.0*(ep*0.5*np.einsum("abm,abm->m", ep, a)
                   + ec*0.5*np.einsum("abm,abm->m", ec, a))
        big = psi + b["H"]*b["a"]**2*ed
        qqm = q[:, None, :]*q[None, :, :]
        o = dict(g=g, u=sc[2], psi=psi, dpsi=iq*psi, de=iq*e, ded=iq*ed, dde=-qqm*e, ed=ed,
                 h=h, hd=hd, dh=iq[:, None, None, :]*h[None], Psi=big, dPsi=iq*big,
                 ddPsi=-qqm*big)
    return {k: np.concatenate([v, np.conj(v)], axis=-1) for k, v in o.items()}


# ------------------------------------------------------------------------ the reference
class MeanReference:
    """Pair responses Z_p of the wave vectors qvec and what follows from them.

    transfers: list of Transfer (one per stochastic degree of freedom; they share the
    lockstep background), or objects with the same attributes n, q, mh, ep_m, ec_m, dt,
    state, rhs, background (tests).  qvec (nq, 3) integer wave vectors of the mesh, none
    zero mod N; mult: their multiplicities in shell sums (shell_vectors).  rest = False
    leaves the geometric terms of (2.8) out (the matter term and the decoupling part
    only: cheap).  State: Z, W of shape (3 channels, pairs, 2 polarisations), channels
    "matter" (-8 pi chi_b D f D f), "rest" (the other terms of (2.8)), "dec" (-8 pi chi_b
    D Q D Q, Q the field perturbation of the flat gauge)."""

    def __init__(self, transfers, nroot, length, qvec, mult=None, nghost=4,
                 deriv="stencil", rest=True, rest_n2max=None, chunk=20000):
        self.tr = list(transfers)
        self.nd = len(self.tr)
        self.dofs = [getattr(t, "dof", "R") for t in self.tr]
        self.nroot, self.length, self.nghost = nroot, length, nghost
        self.n = self.tr[0].n
        self.m = self.n.shape[0]
        self.dt = self.tr[0].dt
        self.rest, self.chunk = rest, chunk
        self.qvec = np.atleast_2d(np.asarray(qvec, dtype=np.int64))
        nq = self.qvec.shape[0]
        self.mult = 2.0*np.ones(nq) if mult is None else np.asarray(mult, dtype=float)
        self.n2 = (self.qvec*self.qvec).sum(axis=1)
        qs, q2 = t2.symbols(self.qvec, nroot, length, nghost, deriv)
        self.q2s = q2.sum(axis=1)
        kap = st.wave_vector(self.qvec, nroot, nghost,
                             "stencil" if deriv == "stencil" else "continuum")
        if deriv == "stencil":
            kap = np.where(2*np.abs(self.qvec) == nroot, 0.0, kap)
        ep, ec = st.polarisation(kap)
        self.pol = np.stack([ep, ec], axis=1)                      # (nq, 2, 3, 3)
        # symbol of the stencil leak of u2: d_t W += -(chi_b/2) lam^s_q u2_q
        self.lam = 0.5*np.einsum("qsaa,qa->qs", self.pol, q2 - qs*qs)
        self.phase_q = np.exp(1j*np.pi*self.qvec.sum(axis=1)/nroot)
        self._build_pairs()
        npair = self.i1.size
        # the geometric terms ("rest") on a cut of the product set: pairs with both
        # |k|^2 <= rest_n2max (None: every pair)
        self.rest_idx = None
        if rest and rest_n2max is not None:
            k2 = np.tile((np.concatenate([self.n, -self.n])**2).sum(axis=1), self.nd)
            self.rest_idx = np.nonzero(np.maximum(k2[self.i1], k2[self.i2])
                                       <= rest_n2max)[0]
        self.z = np.zeros((3, npair, 2), dtype=complex)
        self.w = np.zeros((3, npair, 2), dtype=complex)
        self.ns = len(self.tr[0].state)
        self.cycle, self.time = 0, 0.0
        self.history = [self._bg_row()]

    @classmethod
    def from_tables(cls, d, nroot, length, dofs, nghost=4, deriv="stencil", history=None):
        """A reference without transfers, from the pair tables of a saved one (d: qvec,
        mult, i1, i2, iq, sig, cp, wp, n): moments, variances and realisations of stored
        pair responses Z.  history: rows (t, a, H, eps1, chi_b) for leak_response
        (background_history)."""
        o = cls.__new__(cls)
        o.nroot, o.length, o.nghost = int(nroot), float(length), nghost
        o.dofs, o.nd = list(dofs), len(dofs)
        o.n = np.asarray(d["n"])
        o.m = o.n.shape[0]
        o.qvec, o.mult = np.asarray(d["qvec"]), np.asarray(d["mult"])
        o.n2 = (o.qvec*o.qvec).sum(axis=1)
        for k in ("i1", "i2", "iq", "sig", "cp", "wp"):
            setattr(o, k, np.asarray(d[k]))
        qs, q2 = t2.symbols(o.qvec, o.nroot, o.length, nghost, deriv)
        o.q2s = q2.sum(axis=1)
        kap = st.wave_vector(o.qvec, o.nroot, nghost,
                             "stencil" if deriv == "stencil" else "continuum")
        ep, ec = st.polarisation(kap)
        o.pol = np.stack([ep, ec], axis=1)
        o.lam = 0.5*np.einsum("qsaa,qa->qs", o.pol, q2 - qs*qs)
        o.phase_q = np.exp(1j*np.pi*o.qvec.sum(axis=1)/o.nroot)
        o.aliased = int((o.sig < 0).sum())
        o.history = [] if history is None else [tuple(r) for r in history]
        return o

    # ---- pairs
    def _build_pairs(self):
        nn, m, nd = self.nroot, self.m, self.nd
        full = np.concatenate([self.n, -self.n])
        lut = -np.ones((nn, nn, nn), dtype=np.int64)
        lut[full[:, 0] % nn, full[:, 1] % nn, full[:, 2] % nn] = np.arange(2*m)
        idx = np.arange(2*m)
        i1s, i2s, iqs, sgs = [], [], [], []
        for iq, q in enumerate(self.qvec):
            if not np.any(q % nn):
                raise ValueError("q = 0 mod N has no TT part")
            k2 = q[None, :] - full
            j = lut[k2[:, 0] % nn, k2[:, 1] % nn, k2[:, 2] % nn]
            ok = j >= 0
            i, j = idx[ok], j[ok]
            e = (full[i] + full[j] - q[None, :])//nn             # exact: a multiple of N
            sg = 1.0 - 2.0*(np.abs(e).sum(axis=1) % 2)
            for mu in range(nd):
                for nu in range(nd):
                    a1, a2 = mu*2*m + i, nu*2*m + j
                    keep = a1 <= a2
                    i1s.append(a1[keep])
                    i2s.append(a2[keep])
                    sgs.append(sg[keep])
                    iqs.append(np.full(int(keep.sum()), iq, dtype=np.int64))
        self.i1, self.i2 = np.concatenate(i1s), np.concatenate(i2s)
        self.iq, self.sig = np.concatenate(iqs), np.concatenate(sgs)
        same = self.i1 == self.i2
        self.cp = np.where(same, 1.0, 2.0)        # the two orders of the double sum
        self.wp = np.where(same, 2.0, 1.0)        # <|a1 a2|^2>: 1, or <|a|^4> = 2
        self.aliased = int((self.sig < 0).sum())
        self.npq = np.bincount(self.iq, minlength=self.qvec.shape[0])

    def bar(self, i):
        """The label of the conjugate mode: (k, mu) -> (-k, mu)."""
        m = self.m
        d, r = np.divmod(i, 2*m)
        return d*2*m + np.where(r < m, r + m, r - m)

    # ---- time integration
    def _bg_row(self):
        s = self.tr[0].state
        b = self.tr[0].background(s[0], s[1], s[2])
        return (self.time, b["a"], b["H"], b["eps1"], b["chib"])

    def _amps(self, states, gauge=False):
        parts, b = [], None
        for tr, s in zip(self.tr, states):
            b = tr.background(s[0], s[1], s[2])
            parts.append(mode_amplitudes(tr, s, b, gauge))
        return {k: np.concatenate([p[k] for p in parts], axis=-1) for k in parts[0]}, b

    def _project(self, sl, bij):
        """c_p sigma_p eps^s_ij(q) B_ij/2 of the pairs sl: (X, 2)."""
        fac = (self.cp[sl]*self.sig[sl])[:, None]
        return 0.5*np.einsum("xsij,ijx->xs", self.pol[self.iq[sl]], bij)*fac

    def _source(self, fl, chib):
        src = np.zeros_like(self.z)
        for s0 in range(0, self.i1.size, self.chunk):
            sl = slice(s0, s0 + self.chunk)
            i1, i2 = self.i1[sl], self.i2[sl]
            for c, key in ((0, "df"), (2, "dQ")):
                d1, d2 = fl[key][:, i1], fl[key][:, i2]
                src[c, sl] = self._project(sl, -4.0*np.pi*chib*(d1[:, None]*d2[None, :]
                                                                + d2[:, None]*d1[None, :]))
        if self.rest:
            sel = np.arange(self.i1.size) if self.rest_idx is None else self.rest_idx
            for s0 in range(0, sel.size, self.chunk):
                ix = sel[s0:s0 + self.chunk]
                f1 = {k: fl[k][..., self.i1[ix]] for k in SOURCE_KEYS}
                f2 = {k: fl[k][..., self.i2[ix]] for k in SOURCE_KEYS}
                sp = t2.quadratic_source({k: f1[k] + f2[k] for k in SOURCE_KEYS}, chib, REST)
                sm = t2.quadratic_source({k: f1[k] - f2[k] for k in SOURCE_KEYS}, chib, REST)
                src[1, ix] = self._project(ix, 0.25*(sp - sm))
        return src

    def _rhs(self, state):
        ns = self.ns
        states = [state[c*ns:(c + 1)*ns] for c in range(self.nd)]
        out = []
        for tr, s in zip(self.tr, states):
            out += tr.rhs(s)
        fl, b = self._amps(states)
        z, w = state[-2], state[-1]
        dw = (b["Kb"]*w + 0.5*b["chib"]*self.q2s[self.iq][None, :, None]*z
              + self._source(fl, b["chib"]))
        return out + [-2.0*w, dw]

    def step(self):
        state = []
        for tr in self.tr:
            state += list(tr.state)
        new = t2.rk4_step(state + [self.z, self.w], self._rhs, self.dt)
        for c, tr in enumerate(self.tr):
            tr.state = new[c*self.ns:(c + 1)*self.ns]
        self.z, self.w = new[-2], new[-1]
        self.cycle += 1
        self.time = self.cycle*self.dt
        self.history.append(self._bg_row())

    def gauge_kernels(self):
        """The gauge terms per pair at the present state: dict name -> (pairs, 2)."""
        fl, b = self._amps([tr.state for tr in self.tr], gauge=True)
        a2, hub = b["a"]**2, b["H"]
        out = {k: np.zeros((self.i1.size, 2), dtype=complex) for k in GAUGES}
        for s0 in range(0, self.i1.size, self.chunk):
            sl = slice(s0, s0 + self.chunk)
            f1 = {k: fl[k][..., self.i1[sl]] for k in GAUGE_KEYS}
            f2 = {k: fl[k][..., self.i2[sl]] for k in GAUGE_KEYS}
            gp = gauge_forms({k: f1[k] + f2[k] for k in GAUGE_KEYS}, a2, hub)
            gm = gauge_forms({k: f1[k] - f2[k] for k in GAUGE_KEYS}, a2, hub)
            for k in GAUGES:
                out[k][sl] = self._project(sl, 0.25*(gp[k] - gm[k]))
        return out

    def snapshot(self):
        """Pair responses of every variant at the present time: dict(time, cycle, a, H,
        eps1, Z = {variant: (pairs, 2)}).  Variants: code (P[g2]), syn, poisson,
        poisson91, flat, flat2, matter, rest, dec, flat_metric = flat - dec."""
        t, a, hub, e1, _ = self._bg_row()
        gk = self.gauge_kernels()
        zz = {"matter": self.z[0].copy(), "rest": self.z[1].copy(), "dec": self.z[2].copy()}
        zz["code"] = zz["matter"] + zz["rest"]
        for k in GAUGES:
            zz[k] = zz["code"] + gk[k]
        zz["flat_metric"] = zz["flat"] - zz["dec"]
        return dict(time=self.time, cycle=self.cycle, a=a, H=hub, eps1=e1, Z=zz)

    def run(self, times=None, cycles=None):
        """Snapshots at the cycles given, or at the cycles nearest to the times."""
        if cycles is None:
            cycles = [int(round(t/self.dt)) for t in times]
        out = []
        for c in cycles:
            while self.cycle < c:
                self.step()
            out.append(self.snapshot())
        return out

    # ---- moments
    def moments(self, zv):
        """m^ss'_q = sum_p w_p Z^s_p conj(Z^s'_p): (nq, 2, 2), Hermitian."""
        nq = self.qvec.shape[0]
        m = np.zeros((nq, 2, 2), dtype=complex)
        for s in range(2):
            for s2 in range(2):
                v = self.wp*zv[:, s]*np.conj(zv[:, s2])
                m[:, s, s2] = (np.bincount(self.iq, v.real, nq)
                               + 1j*np.bincount(self.iq, v.imag, nq))
        return m

    def coherent(self, zv):
        """|sum_p Z^s_p|^2 summed over s per q: what the disconnected pairing would add
        if it were kept for every pair (a control that must fail)."""
        nq = self.qvec.shape[0]
        out = np.zeros(nq)
        for s in range(2):
            c = np.bincount(self.iq, zv[:, s].real, nq) + 1j*np.bincount(self.iq,
                                                                         zv[:, s].imag, nq)
            out += np.abs(c)**2
        return out

    def shells(self):
        return np.unique(self.n2)

    def shell_power(self, zv, control=None):
        """Per shell of qvec: (n2, count, <Delta_tt>, sd), <Delta_tt> = k^3 L^3/(2 pi^2)
        times the shell mean of 2 (m^++ + m^xx) (the expectation of sf_tt2.Projector.
        shell_power) and sd the standard deviation of one realisation's Delta_tt in the
        Gaussian approximation of X (entry 1, (E.7)): sqrt((4/n_h^2) sum_q ||m_q||_F^2)
        over the hemisphere.  control = "half": one Wick pairing dropped; "coherent": the
        disconnected pairing kept for every pair."""
        m = self.moments(zv)
        p = 2.0*(m[:, 0, 0] + m[:, 1, 1]).real
        if control == "half":
            p = 0.5*p
        elif control == "coherent":
            p = p + 2.0*self.coherent(zv)
        fro = (np.abs(m)**2).sum(axis=(1, 2))
        sh = self.shells()
        k = 2.0*np.pi*np.sqrt(sh)/self.length
        norm = k**3/(2.0*np.pi**2)*self.length**3
        cnt = np.array([self.mult[self.n2 == s].sum() for s in sh])
        mean = np.array([(self.mult*p)[self.n2 == s].sum() for s in sh])/cnt
        var = np.array([(0.5*self.mult*fro)[self.n2 == s].sum() for s in sh])*4.0/(0.5*cnt)**2
        return sh, cnt, norm*mean, norm*np.sqrt(var)

    def leak_factor(self):
        """Per shell: rms over the shell of sqrt(sum_s lam^s_q^2)/q2s(q), the symbol
        factor of the stencil leak of the second-order conformal factor u2 (the term of
        TSO (2.9) no reference here holds); zero on axes and body diagonals."""
        f = (self.lam**2).sum(axis=1)/self.q2s**2
        sh = self.shells()
        return sh, np.array([np.sqrt((self.mult*f)[self.n2 == s].sum()
                                     / self.mult[self.n2 == s].sum()) for s in sh])

    # ---- realisations from the same kernels
    def draws(self, seed):
        """The draws of the code for a seed, on the labels I = (dof, K): (nd 2 M,)."""
        out = []
        for d in self.dofs:
            al = sf.mode_alpha(seed, DOF[d], 0, self.n)
            out += [al, np.conj(al)]
        return np.concatenate(out)

    def random_draws(self, rng, ndraw):
        """ndraw sets of draws with the statistics of the code: (ndraw, nd 2 M)."""
        sh = (ndraw, self.nd, self.m)
        al = (rng.standard_normal(sh) + 1j*rng.standard_normal(sh))/np.sqrt(2.0)
        return np.concatenate([al, np.conj(al)], axis=2).reshape(ndraw, -1)

    def realise(self, zv, a):
        """X^s_q = sum_p a_i1 a_i2 Z^s_p for draws a (.., nd 2 M): (.., nq, 2), the
        coefficient of exp(i q.(x - x0)) (times phase_q: that of the mesh transform)."""
        a = np.asarray(a)
        nq = self.qvec.shape[0]
        lead = a.shape[:-1]
        a2 = a.reshape(-1, a.shape[-1])
        out = np.zeros((a2.shape[0], nq, 2), dtype=complex)
        for r in range(a2.shape[0]):
            mono = a2[r, self.i1]*a2[r, self.i2]
            for s in range(2):
                v = mono*zv[:, s]
                out[r, :, s] = (np.bincount(self.iq, v.real, nq)
                                + 1j*np.bincount(self.iq, v.imag, nq))
        return out.reshape(lead + (nq, 2))

    def shell_estimate(self, x):
        """Delta_tt per shell of realisations x (.., nq, 2): (.., nshell), the estimator
        whose mean and variance shell_power and shell_variance give."""
        p = 2.0*(np.abs(x)**2).sum(axis=-1)
        sh = self.shells()
        k = 2.0*np.pi*np.sqrt(sh)/self.length
        norm = k**3/(2.0*np.pi**2)*self.length**3
        cols = [((self.mult*p)[..., self.n2 == s]).sum(axis=-1)/self.mult[self.n2 == s].sum()
                for s in sh]
        return norm*np.stack(cols, axis=-1)

    # ---- exact variance
    def _ops(self, zv, iq, s):
        """Sparse A = Zm C and Ab = Zb C of (q, s) (entry 1, 1.5)."""
        from scipy import sparse
        sel = np.nonzero(self.iq == iq)[0]
        i1, i2 = self.i1[sel], self.i2[sel]
        zm = np.where(i1 == i2, 1.0, 0.5)*zv[sel, s]
        off = i1 != i2
        rows = np.concatenate([i1, i2[off]])
        cols = np.concatenate([i2, i1[off]])
        vals = np.concatenate([zm, zm[off]])
        ni = self.nd*2*self.m
        a = sparse.csr_matrix((vals, (rows, self.bar(cols))), shape=(ni, ni))
        ab = sparse.csr_matrix((np.conj(vals), (self.bar(rows), cols)), shape=(ni, ni))
        return a, ab

    def shell_variance(self, zv, shells=None):
        """Exact variance of one realisation's Delta_tt per shell, (E.6) and (E.7): (n2,
        var_gauss, var_connected), the variance their sum.  qvec must hold the hemisphere
        of each shell (multiplicity 2)."""
        if np.any(self.mult != 2.0):
            raise ValueError("the exact variance needs the hemisphere of each shell")
        m = self.moments(zv)
        fro = (np.abs(m)**2).sum(axis=(1, 2))
        sh = self.shells() if shells is None else np.asarray(shells)
        k = 2.0*np.pi*np.sqrt(sh)/self.length
        norm = k**3/(2.0*np.pi**2)*self.length**3
        vg, vc = [], []
        for n2 in sh:
            qs = np.nonzero(self.n2 == n2)[0]
            ops = [self._ops(zv, iq, s) for iq in qs for s in range(2)]
            paa = [a @ ab for a, ab in ops]
            pba = [ab @ a for a, ab in ops]
            tot = 0.0
            for x, (a, ab) in enumerate(ops):
                for y, (a2, ab2) in enumerate(ops):
                    t1 = paa[x].multiply(paa[y].T).sum()
                    t2_ = paa[x].multiply(pba[y].T).sum()
                    t3 = (a @ a2).multiply((ab @ ab2).T).sum()
                    tot += 16.0*(t1 + t2_ + t3).real
            nh = qs.size
            vg.append(4.0*fro[qs].sum()/nh**2)
            vc.append(4.0*tot/nh**2)
        return sh, norm**2*np.array(vg), norm**2*np.array(vc)

    # ---- the leak of a supplied u2
    def leak_response(self, times, u2):
        """TT coefficients (ntimes, nq, 2) of the response to the stencil leak of a
        SUPPLIED second-order conformal factor: d_t Z = -2 W, d_t W = K_b W + (chi_b/2)
        q2s Z - (chi_b/2) lam^s_q u2_q(t), integrated over the history of this object
        with the trapezoidal rule on its steps.  times (nt,) increasing from 0 and u2 (nt,
        nq) complex: samples of u2_q (coefficient of exp(i q.(x - x0))), interpolated
        linearly in time; the output is at these times (they must lie inside the
        history)."""
        hist = np.array(self.history)
        tg, hub, chib = hist[:, 0], hist[:, 2], hist[:, 4]
        u2 = np.asarray(u2)
        ug = np.stack([np.interp(tg, times, u2[:, q].real) + 1j*np.interp(tg, times,
                                                                         u2[:, q].imag)
                       for q in range(u2.shape[1])], axis=1)        # (nsteps + 1, nq)
        z = np.zeros((self.qvec.shape[0], 2), dtype=complex)
        w = np.zeros_like(z)
        out, it = [], 0
        f = lambda i, z, w: (-2.0*w, -3.0*hub[i]*w + 0.5*chib[i]*self.q2s[:, None]*z
                             - 0.5*chib[i]*self.lam*ug[i][:, None])
        for i in range(tg.size):
            while it < len(times) and times[it] <= tg[i] + 1e-12:
                out.append(z.copy())
                it += 1
            if i + 1 == tg.size:
                break
            dt = tg[i + 1] - tg[i]
            # Heun (second order), the supplied u2 is piecewise linear anyway
            dz0, dw0 = f(i, z, w)
            dz1, dw1 = f(i + 1, z + dt*dz0, w + dt*dw0)
            z, w = z + 0.5*dt*(dz0 + dz1), w + 0.5*dt*(dw0 + dw1)
        return np.array(out)


def pair_count(nroot, nmax2, qvec):
    """Number of unordered pairs {k1, k2} of the full kick set with k1 + k2 = q mod N,
    per wave vector q of qvec, for one stochastic degree of freedom (with nd of them:
    about nd^2 times as many), and the number of modes of the full set."""
    n, _ = sf.mode_set(nmax2)
    full = np.concatenate([n, -n])
    lut = -np.ones((nroot,)*3, dtype=np.int64)
    lut[full[:, 0] % nroot, full[:, 1] % nroot, full[:, 2] % nroot] = np.arange(full.shape[0])
    idx = np.arange(full.shape[0])
    out = []
    for q in np.atleast_2d(qvec):
        k2 = q[None, :] - full
        j = lut[k2[:, 0] % nroot, k2[:, 1] % nroot, k2[:, 2] % nroot]
        out.append(int(((j >= 0) & (idx <= j)).sum()))
    return np.array(out), full.shape[0]


def background_history(transfer, ncyc):
    """Rows (t, a, H, eps1, chi_b) of the lockstep background at the cycles 0 .. ncyc
    of a Transfer (it is stepped): the history leak_response integrates over."""
    rows = []
    for c in range(ncyc + 1):
        s = transfer.state
        b = transfer.background(s[0], s[1], s[2])
        rows.append((c*transfer.dt, b["a"], b["H"], b["eps1"], b["chib"]))
        if c < ncyc:
            transfer.step()
    return np.array(rows)


def from_deck(path, overrides=(), mode_file=None, tensor_mode_file=None, n2max=16,
              n2min=1, which="hemisphere", qvec=None, mult=None, **kw):
    """MeanReference of a deck (sf_tt2.read_deck with overrides "block/key=value") for
    the shells n2min <= |q|^2 <= n2max (shell_vectors) or the wave vectors qvec.  The
    seed of the deck plays no part."""
    deck = t2.read_deck(path, overrides)
    model, kicks = model_from_deck(deck, mode_file, tensor_mode_file)
    if qvec is None:
        qvec, mult = shell_vectors(n2max, n2min, which)
    ref = MeanReference(transfers_of(model, kicks), model["nroot"], model["length"], qvec,
                        mult, nghost=model["nghost"], **kw)
    ref.model, ref.kicks = model, kicks
    return ref
