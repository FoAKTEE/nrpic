#!/usr/bin/env python3
"""Independent reader of the P0X statement (decision 0059 item 4): P0L (run A-20261122-235305-4ea0aa5, spherical
peak mu = 0.3, release v0.6) against the exact Lemaitre-Tolman-Bondi evolution of its own initial slice. Written by
the checker; does not import or read the lead's ltbref.py, ltb_reference.py, a2_invariant.py or c_sph.py.

    p0l_check.py --run DIR --id DIR --out DIR

Initial slice (files of --id: fields.bin NRCOSMO1 = psi, K, alpha, Ahat_xx..zz on the 64^3 cell-centred mesh of
[-10, 10)^3; particles_track.nrp NRPIC001 = x, u_i (covariant), m; track.json = which tags lie on the axes and
diagonals). Conventions of cosmo/ic/cosmo_id.py: gamma_ij = psi^4 delta_ij, K_ij = psi^-2 Ahat_ij + psi^4 delta_ij K/3.
Fields are evaluated at the particles by Fourier interpolation (my own sums).
For each tracked particle at r0 = |x| on an axis or a diagonal:
  areal radius R = psi^2 r; d_r R = psi^2 + 2 r psi d_r psi; tangential K^t_t = psi^-6 Ahat_tt + K/3 with
  Ahat_tt = -(n.Ahat.n)/2; normal derivative n.dR = -R K^t_t; Misner-Sharp 2M/R = 1 - psi^-4 (d_r R)^2 + (n.dR)^2;
  4-velocity: W = sqrt(1 + psi^-4 u.u), dR/dtau = W n.dR + psi^-4 (u.n) d_r R; LTB energy E = (dR/dtau)^2/2 - M/R;
  cycloid R = (M/(-2E))(1 - cos eta), tau - tau_B = M (-2E)^(-3/2) (eta - sin eta): crunch time from the slice
  B (2 pi - eta0 + sin eta0) and bang time tau_B (relative to the slice).
Central element (closed Friedmann from rho0 and theta0 = -K + (1/alpha) d_i v^i): rho0 from (a) the continuum target
  of make_field (1 + delta_N - 2 psi_N at the peak, from the particle mass of tag 0 cannot be inverted without J, so
  the target is recomputed from mu: zeta(0) = 0.3, <zeta> removed), (b) my own deposit of the particles as the ID
  solve forms it (CIC of m W / psi^6, two binomial passes, compensation c = 0.5) at the peak, (c) the code's own E
  at t = 0 at the central particle (trajmet). theta0 from K(0) (spectral), alpha(0), and d_x v^x from the +-x
  offset-1 particles (central difference), times 3.
Code (files of --run): peak.nrpic.hst (columns 13 alpha_probe, 14 E_probe, 15 tau_probe, 16 alpha_min), peak.traj.bin
  (time, tag, x^i, u_i) and peak.trajmet.bin (time, tag, alpha, beta^i, gamma_ij, tau, E, S_i) every 16 cycles, the
  tab file of tmunu_E along x at t = 0. Per tracked shell: R_code = r sqrt(t.gamma.t) (t a unit tangent), its own
  proper time tau (trajmet), and the passage through the centre (sign change of x.n). The mass the shell feels,
  M_eff = -R^2 d^2R/dtau^2 (LTB: equal to M, conserved), by finite differences along the trajectory.
  The central cell's forward Jacobian det[x(+x1) - x(0), x(+y1) - x(0), x(+z1) - x(0)] / h^3 from the trajectories.
Writes p0l_check.json, fig_p0l_shells.{pdf,png}, fig_p0l_centre.{pdf,png}.
"""
import argparse
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figstyle  # noqa: E402

RHO_M = 3.0 / (8.0 * np.pi)
TI = 2.0 / 3.0


# --------------------------------------------------------------------------------------------- input files
def read_fields(path):
    with open(path, "rb") as f:
        assert f.read(8) == b"NRCOSMO1"
        n1, n2, n3 = np.frombuffer(f.read(24), dtype="<i8")
        arr = np.frombuffer(f.read(), dtype="<f8")
    nn = n1 * n2 * n3
    out = [arr[i * nn:(i + 1) * nn].reshape((n1, n2, n3), order="F") for i in range(9)]
    return dict(psi=out[0], K=out[1], alpha=out[2], A=out[3:9])


def read_particles(path):
    with open(path, "rb") as f:
        assert f.read(8) == b"NRPIC001"
        n = int(np.frombuffer(f.read(8), dtype="<i8")[0])
        rec = np.frombuffer(f.read(56 * n), dtype="<f8").reshape(n, 7)
    return rec[:, 0:3].copy(), rec[:, 3:6].copy(), rec[:, 6].copy()


class Spectral:
    """Fourier interpolation of a periodic cell-centred field on [-L/2, L/2)^3."""

    def __init__(self, f, L):
        self.n = f.shape[0]
        self.L = L
        self.h = L / self.n
        self.x0 = -L / 2 + 0.5 * self.h
        self.F = np.fft.fftn(f) / self.n ** 3
        self.k = 2 * np.pi * np.fft.fftfreq(self.n, d=self.h)
        self.kd = self.k.copy()
        self.kd[self.n // 2] = 0.0                 # no Nyquist mode in derivatives

    def __call__(self, p, deriv=None):
        e = [np.exp(1j * self.k * (p[d] - self.x0)) for d in range(3)]
        G = self.F
        if deriv is not None:
            sh = [1, 1, 1]
            sh[deriv] = self.n
            G = G * (1j * self.kd).reshape(sh)
        return float(np.real(np.einsum("abc,a,b,c->", G, e[0], e[1], e[2])))


def deposit_id(x, u, m, psi_s, psi_mesh, L, n, npass=2, comp=True):
    """E as the ID solve forms it (my own code): CIC of m W per coordinate volume, divided by psi^6 on the mesh,
    npass binomial passes (1/4, 1/2, 1/4) per direction and one compensation pass (-c, 1 + 2c, -c), c = npass/4."""
    h = L / n
    psip = np.array([psi_s(p) for p in x]) if len(x) < 2000 else None
    if psip is None:
        # cubic interpolation is enough for W (|u| <= 0.04): use the dictionary-level accuracy
        from scipy import ndimage
        c = ((x + L / 2) / h - 0.5).T
        psip = ndimage.map_coordinates(psi_mesh, c, order=3, mode="grid-wrap")
    W = np.sqrt(1.0 + (u * u).sum(axis=1) / psip ** 4)
    xi = (x + L / 2) / h - 0.5
    i0 = np.floor(xi).astype(np.int64)
    s = xi - i0
    out = np.zeros(n ** 3)
    w = m * W
    for cx in (0, 1):
        wx = s[:, 0] if cx else 1 - s[:, 0]
        ix = (i0[:, 0] + cx) % n
        for cy in (0, 1):
            wy = s[:, 1] if cy else 1 - s[:, 1]
            iy = (i0[:, 1] + cy) % n
            for cz in (0, 1):
                wz = s[:, 2] if cz else 1 - s[:, 2]
                iz = (i0[:, 2] + cz) % n
                out += np.bincount((ix * n + iy) * n + iz, weights=w * wx * wy * wz, minlength=n ** 3)
    g = out.reshape(n, n, n) / h ** 3 / psi_mesh ** 6
    passes = [(0.5, 0.25)] * npass
    if comp:
        c = 0.25 * npass
        passes.append((1.0 + 2.0 * c, -c))
    for w0, w1 in passes:
        for ax in range(3):
            g = w0 * g + w1 * (np.roll(g, 1, ax) + np.roll(g, -1, ax))
    return g


def friedmann_crunch(rho, h0):
    """rho in units of rho_m (so (8 pi/3) rho = rho/rho_m with H_i = 1), h0 = theta0/3."""
    om = rho / h0 ** 2
    e = om - 1.0
    b = om / (2.0 * h0 * e ** 1.5)
    eta0 = np.arccos(1.0 - 2.0 * e / om)
    return b * (2.0 * np.pi - eta0 + np.sin(eta0)), om


def cycloid_curve(R0, M, E, sign, n=400):
    A = M / (-2 * E)
    B = M / (-2 * E) ** 1.5
    eta0 = np.arccos(1 - R0 / A)
    if sign < 0:
        eta0 = 2 * np.pi - eta0
    eta = np.linspace(eta0, 2 * np.pi, n)
    return B * ((eta - np.sin(eta)) - (eta0 - np.sin(eta0))), A * (1 - np.cos(eta))


def uniq_hist(a):
    keep, tn = [], np.inf
    for i in range(len(a) - 1, -1, -1):
        if a[i, 0] < tn:
            keep.append(i)
            tn = a[i, 0]
    return a[keep[::-1]]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--run", required=True)
    ap.add_argument("--id", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--mu", type=float, default=0.3)
    ap.add_argument("--newton", default=None, help="run directory of the Newtonian control N-P0 (snapshots)")
    ap.add_argument("--zeta-max", type=float, default=0.2963601516942001, help="id.json zeta_max of P0")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    res = {}
    fl = read_fields(os.path.join(a.id, "fields.bin"))
    x, u, m = read_particles(os.path.join(a.id, "particles_track.nrp"))
    trk = json.load(open(os.path.join(a.id, "track.json")))
    L, n = float(trk["L"]), int(trk["n"])
    hq = float(trk["h"])
    tracked = trk["tracked"]
    S = {k: Spectral(fl[k], L) for k in ("psi", "K", "alpha")}
    SA = [Spectral(c, L) for c in fl["A"]]         # xx, xy, xz, yy, yz, zz
    Aidx = {(0, 0): 0, (0, 1): 1, (0, 2): 2, (1, 1): 3, (1, 2): 4, (2, 2): 5}

    def Ahat(p):
        M = np.zeros((3, 3))
        for (i, j), c in Aidx.items():
            v = SA[c](p)
            M[i, j] = M[j, i] = v
        return M

    # ---------------------------------------------------------------- the initial slice, shell by shell
    shells = []
    for t in tracked:
        if t["label"] == "origin":
            continue
        p = x[t["tag"]]
        r = float(np.linalg.norm(p))
        nh = p / r
        psi = S["psi"](p)
        dpsi = sum(nh[d] * S["psi"](p, deriv=d) for d in range(3))
        K = S["K"](p)
        Ah = Ahat(p)
        R = psi ** 2 * r
        drR = psi ** 2 + 2 * r * psi * dpsi
        Ktt = psi ** -6 * (-0.5 * nh @ Ah @ nh) + K / 3.0
        ndR = -R * Ktt
        twoM_R = 1.0 - psi ** -4 * drR ** 2 + ndR ** 2
        M = 0.5 * R * twoM_R
        ui = u[t["tag"]]
        W = np.sqrt(1.0 + psi ** -4 * ui @ ui)
        dRdtau = W * ndR + psi ** -4 * (ui @ nh) * drR
        E = 0.5 * dRdtau ** 2 - M / R
        rec = dict(tag=t["tag"], label=t["label"], offset=t["offset"], r0=r, R0=R, psi=psi, M=M, E=E,
                   dRdtau=dRdtau, M_over_R3=M / R ** 3, W=W)
        if E < 0:
            A_ = M / (-2 * E)
            B_ = M / (-2 * E) ** 1.5
            eta0 = np.arccos(1 - R / A_)
            if dRdtau < 0:
                eta0 = 2 * np.pi - eta0
            rec["tau_crunch_ltb"] = float(B_ * (2 * np.pi - eta0 + np.sin(eta0)))
            rec["tau_bang_rel_slice"] = float(-B_ * (eta0 - np.sin(eta0)))
        shells.append(rec)

    # ---------------------------------------------------------------- the central element
    o = np.zeros(3)
    K0 = S["K"](o)
    al0 = S["alpha"](o)
    psi0 = S["psi"](o)
    tag_px = [t["tag"] for t in tracked if t["label"] == "+x" and t["offset"] == 1][0]
    tag_mx = [t["tag"] for t in tracked if t["label"] == "-x" and t["offset"] == 1][0]

    def vx(tag):
        p = x[tag]
        ps = S["psi"](p)
        al = S["alpha"](p)
        Wp = np.sqrt(1.0 + ps ** -4 * u[tag] @ u[tag])
        return al * ps ** -4 * u[tag][0] / Wp        # dx/dt = alpha u^x / W, zero shift

    divv = 3.0 * (vx(tag_px) - vx(tag_mx)) / (x[tag_px][0] - x[tag_mx][0])
    h0 = (-K0 + divv / al0) / 3.0
    zbar = a.mu * (6 * np.pi) ** 1.5 / L ** 3
    rho_target = 1.0 + 0.4 * a.mu - 2.0 * (-0.6 * (a.mu - zbar))
    Edep = deposit_id(x, u, m, S["psi"], fl["psi"], L, n)
    E_id_peak = float(Edep[n // 2 - 1:n // 2 + 1, n // 2 - 1:n // 2 + 1, n // 2 - 1:n // 2 + 1].mean()) / RHO_M
    cen = dict(K0=K0, alpha0=al0, psi0=psi0, div_v=divv, H0=h0, rho_target=rho_target, rho_id_deposit=E_id_peak,
               Edep_mesh_max=float(Edep.max() / RHO_M))

    # ---------------------------------------------------------------- the code
    hst = uniq_hist(np.loadtxt(os.path.join(a.run, "peak.nrpic.hst"), comments="#", ndmin=2))
    th, ap_, Ep, tp, amin = hst[:, 0], hst[:, 12], hst[:, 13], hst[:, 14], hst[:, 15]
    int_ap = np.concatenate([[0.0], np.cumsum(0.5 * (ap_[1:] + ap_[:-1]) * np.diff(th))])
    tr = np.fromfile(os.path.join(a.run, "peak.traj.bin"), dtype="<f8").reshape(-1, 8)
    tm = np.fromfile(os.path.join(a.run, "peak.trajmet.bin"), dtype="<f8").reshape(-1, 17)
    assert np.allclose(tr[:, :2], tm[:, :2])

    def series(tag):
        s = tr[:, 1] == tag
        return tr[s], tm[s]

    c_tr, c_tm = series(0)
    cen["E_code_t0"] = float(c_tm[0, 13] / RHO_M)
    for key in ("rho_target", "rho_id_deposit", "E_code_t0"):
        dt_, om = friedmann_crunch(cen[key], h0)
        cen[f"crunch_{key}"] = float(dt_)
        cen[f"Omega_{key}"] = float(om)
    # clocks
    clk = dict()
    for tq in (60.0, 70.0, 80.0, 90.0):
        clk[str(tq)] = dict(tau_probe=float(np.interp(tq, th, tp)), int_alpha_probe=float(np.interp(tq, th, int_ap)),
                            tau_traj_tag0=float(np.interp(tq, c_tm[:, 0], c_tm[:, 12])))
    res["clock"] = clk
    # E profile along x at t = 0 from the code's tab
    tab = np.loadtxt(os.path.join(a.run, "tab", "peak.tmunu_E.00000.tab"), comments="#")
    res["E_tab_t0_near_centre"] = dict(x=tab[np.abs(tab[:, 2]) < 0.7, 2].tolist(),
                                       E_over_rho_m=(tab[np.abs(tab[:, 2]) < 0.7, 3] / RHO_M).tolist())

    # shells in the code: areal radius, own proper time, passage through the centre, felt mass
    for rec in shells:
        s_tr, s_tm = series(rec["tag"])
        p = s_tr[:, 2:5]
        n0 = x[rec["tag"]] / np.linalg.norm(x[rec["tag"]])
        # unit tangent
        tv = np.cross(n0, [0, 0, 1.0]) if abs(n0[2]) < 0.9 else np.cross(n0, [1.0, 0, 0])
        tv /= np.linalg.norm(tv)
        g = s_tm[:, 6:12]
        G = np.zeros((len(g), 3, 3))
        for (i, j), c in Aidx.items():
            G[:, i, j] = G[:, j, i] = g[:, c]
        gtt = np.einsum("i,nij,j->n", tv, G, tv)
        proj = p @ n0
        Rc = np.abs(proj) * np.sqrt(gtt)
        tau = s_tm[:, 12]
        rec["code_R0"] = float(Rc[0])
        # coordinate distance and areal radius at fixed coordinate times: the coordinate Jacobian is not a
        # measure of physical compression (the transverse metric component grows by orders of magnitude)
        for tq in (20.0, 60.0, 80.0, 88.0):
            kq = int(np.argmin(np.abs(s_tr[:, 0] - tq)))
            rec[f"at_t{int(tq)}"] = dict(t=float(s_tr[kq, 0]), coord_over_r0=float(abs(proj[kq]) / np.linalg.norm(x[rec["tag"]])),
                                         R_over_R0=float(Rc[kq] / Rc[0]), g_tt=float(gtt[kq]), tau=float(tau[kq]))
        sgn = np.nonzero(proj <= 0)[0]
        if len(sgn):
            k = int(sgn[0])
            f = proj[k - 1] / (proj[k - 1] - proj[k])
            rec["code_t_passage"] = float(s_tr[k - 1, 0] + f * (s_tr[k, 0] - s_tr[k - 1, 0]))
            rec["code_tau_passage"] = float(tau[k - 1] + f * (tau[k] - tau[k - 1]))
            if "tau_crunch_ltb" in rec:
                rec["late_fraction"] = rec["code_tau_passage"] / rec["tau_crunch_ltb"] - 1.0
        # turnaround and the collapsing branch: code against the LTB cycloid of the same shell
        kmax = int(np.argmax(Rc[: (sgn[0] if len(sgn) else len(Rc))]))
        rec["code_Rmax_over_R0"] = float(Rc[kmax] / Rc[0])
        rec["code_tau_turnaround"] = float(tau[kmax])
        if "tau_crunch_ltb" in rec:
            A_ = rec["M"] / (-2 * rec["E"])
            B_ = rec["M"] / (-2 * rec["E"]) ** 1.5
            eta0 = np.arccos(1 - rec["R0"] / A_)
            rec["ltb_Rmax_over_R0"] = float(2 * A_ / rec["R0"])
            rec["ltb_tau_turnaround"] = float(B_ * (np.pi - eta0 + np.sin(eta0)))
            # R_code / R_LTB at fixed proper time of the particle (expanding phase)
            ct, cR = cycloid_curve(rec["R0"], rec["M"], rec["E"], np.sign(rec["dRdtau"]), n=4000)
            for tq in (5.0, 10.0, 20.0, 30.0):
                if tq < tau[kmax]:
                    rec[f"R_code_over_ltb_tau{int(tq)}"] = float(np.interp(tq, tau, Rc) / np.interp(tq, ct, cR))
            for frac in (1.0, 0.5, 0.2, 0.1):
                # LTB: eta on (pi, 2 pi) with A (1 - cos eta) = frac R0
                eta = 2 * np.pi - np.arccos(1 - frac * rec["R0"] / A_)
                rec[f"ltb_tau_R{frac}"] = float(B_ * ((eta - np.sin(eta)) - (eta0 - np.sin(eta0))))
                br = np.nonzero((np.arange(len(Rc)) > kmax) & (Rc <= frac * Rc[0]))[0]
                if len(br):
                    k = int(br[0])
                    f = (Rc[k - 1] - frac * Rc[0]) / (Rc[k - 1] - Rc[k])
                    rec[f"code_tau_R{frac}"] = float(tau[k - 1] + f * (tau[k] - tau[k - 1]))
        # felt mass by second differences in tau (before the passage, R > 0.05 R0), R smoothed with a
        # Savitzky-Golay filter of 15 samples (about 2.3 time units) before differencing
        from scipy.signal import savgol_filter
        ok = Rc > 0.05 * Rc[0]
        if sgn.size:
            ok[sgn[0]:] = False
        tt, RR = tau[ok], Rc[ok]
        if len(tt) > 31:
            dtu = np.median(np.diff(tt))
            tu = np.arange(tt[0], tt[-1], dtu)
            Ru = np.interp(tu, tt, RR)
            d2 = savgol_filter(Ru, 15, 3, deriv=2, delta=dtu)
            tt, RR = tu, Ru
            Meff = -RR ** 2 * d2
            rec["Meff_tau"] = tt[::10].tolist()
            rec["Meff"] = Meff[::10].tolist()
            rec["Meff_over_M_early"] = float(np.median(Meff[(tt > 2) & (tt < 20)]) / rec["M"])
            rec["Meff_over_M_mid"] = float(np.median(Meff[(tt > 30) & (tt < 50)]) / rec["M"]) if np.any((tt > 30) & (tt < 50)) else None
            rec["Meff_over_M_late"] = float(np.median(Meff[(tt > 50) & (tt < 65)]) / rec["M"]) if np.any((tt > 50) & (tt < 65)) else None
        rec["code_tau"] = tau[::4].tolist()
        rec["code_R"] = Rc[::4].tolist()
    # central cell forward Jacobian from the trajectories
    tags1 = {lab: [t["tag"] for t in tracked if t["label"] == lab and t["offset"] == 1][0] for lab in ("+x", "+y", "+z")}
    # the records of a tag can be missing at some outputs (n of records differs per tag): align on common times
    ser = {lab: series(tags1[lab])[0] for lab in ("+x", "+y", "+z")}
    common = c_tr[:, 0]
    for s_ in ser.values():
        common = np.intersect1d(common, s_[:, 0])
    i0c = np.searchsorted(c_tr[:, 0], common)
    P0 = c_tr[i0c, 2:5]
    vecs = [ser[lab][np.searchsorted(ser[lab][:, 0], common), 2:5] - P0 for lab in ("+x", "+y", "+z")]
    J = np.linalg.det(np.stack(vecs, axis=2)) / hq ** 3
    jn = np.nonzero(J <= 0)[0]
    tau0c = c_tm[i0c, 12]
    res["central_cell"] = dict(J0=float(J[0]), n_common_times=int(len(common)),
                               n_records_per_tag={lab: int(len(s_)) for lab, s_ in ser.items()} | {"origin": int(len(c_tr))},
                               t_first_nonpositive=float(common[jn[0]]) if len(jn) else None,
                               tau_tag0_first_nonpositive=float(tau0c[jn[0]]) if len(jn) else None,
                               t_last_positive=float(common[jn[0] - 1]) if len(jn) else None,
                               tau_tag0_last_positive=float(tau0c[jn[0] - 1]) if len(jn) else None,
                               J_at_t80=float(np.interp(80.0, common, J)))
    # ---------------------------------------------------------------- the Newtonian control (optional)
    if a.newton:
        import glob
        TH = (2.0 / 3.0) * 6.0 ** 1.5

        def snap(path):
            with open(path, "rb") as f:
                f.read(8)
                t_ = float(np.frombuffer(f.read(8), dtype="<f8")[0])
                n_ = int(np.frombuffer(f.read(8), dtype="<i8")[0])
                f.read(8)
                rec_ = np.frombuffer(f.read(56 * n_), dtype="<f8").reshape(n_, 7)
                tag_ = np.frombuffer(f.read(4 * n_), dtype="<i4")
            return t_, rec_, tag_
        want = [0, tags1["+x"], tags1["+y"], tags1["+z"], tag_px, tag_mx]
        rows = []
        for fpath in sorted(glob.glob(os.path.join(a.newton, "peak.part.*.bin"))):
            t_, rec_, tag_ = snap(fpath)
            order = np.argsort(tag_)
            pos = order[np.searchsorted(tag_[order], want)]
            P = rec_[pos, 0:3]
            Jn = np.linalg.det(np.stack([P[1] - P[0], P[2] - P[0], P[3] - P[0]], axis=1)) / hq ** 3
            rows.append((t_, Jn, P[1][0], rec_[pos, 3:6]))
        rows.sort(key=lambda r: r[0])
        tn = np.array([r[0] for r in rows])
        Jn = np.array([r[1] for r in rows])
        k = np.nonzero(Jn <= 0)[0]
        tc = lambda eta: (2.0 / 3.0) * (1.0 + eta / 2.0) ** 3          # conformal time, a = (1 + eta/2)^2
        nt = dict(J0=float(Jn[0]), eta_bracket=[float(tn[k[0] - 1]), float(tn[k[0]])] if len(k) else None)
        if len(k):
            nt["tc_bracket"] = [tc(tn[k[0] - 1]), tc(tn[k[0]])]
            nt["t_over_tH_bracket"] = [tc(tn[k[0] - 1]) / TH, tc(tn[k[0]]) / TH]
        # the Newtonian continuum central element of THESE particles: rho = rho_m / J (equal masses, J of the
        # lattice cell around the centre from the +-x offset-1 particles), H0 = 1 + d_x v^x (v = p at a = 1)
        P0n = rows[0][3]
        xpx, xmx = x[tag_px][0], x[tag_mx][0]
        dvx = (P0n[4][0] - P0n[5][0]) / (xpx - xmx)
        Jc = ((xpx - xmx) / (2 * hq)) ** 3
        rho_n, h_n = 1.0 / Jc, 1.0 + dvx
        dtn, omn = friedmann_crunch(rho_n, h_n)
        nt.update(rho0=rho_n, H0=h_n, crunch_from_slice=float(dtn), tc_crunch=float(TI + dtn),
                  t_over_tH_crunch=float((TI + dtn) / TH))
        if len(k):
            nt["late_fraction_tc"] = [tc(tn[k[0] - 1]) / (TI + dtn) - 1, tc(tn[k[0]]) / (TI + dtn) - 1]
        # GR/Newton lag of the code's spherical pair, first crossing of the central cell on both sides
        cc = res["central_cell"]
        if len(k) and cc["tau_tag0_first_nonpositive"]:
            tg = [TI + cc["tau_tag0_last_positive"], TI + cc["tau_tag0_first_nonpositive"]]
            nt["c_sph_code"] = [float(np.log((tg[0] / nt["tc_bracket"][1]) ** (2 / 3)) / a.zeta_max),
                                float(np.log((tg[1] / nt["tc_bracket"][0]) ** (2 / 3)) / a.zeta_max)]
        nt["J_series"] = [tn.tolist(), Jn.tolist()]
        res["newton"] = nt
    res["centre"] = cen
    res["shells"] = [{k: v for k, v in s.items() if k not in ("code_tau", "code_R", "Meff_tau", "Meff")} for s in shells]
    json.dump(res, open(os.path.join(a.out, "p0l_check.json"), "w"), indent=1)
    print(json.dumps({k: (v if k != "newton" else {kk: vv for kk, vv in v.items() if kk != "J_series"})
                      for k, v in res.items() if k != "E_tab_t0_near_centre"}, indent=1))

    # ------------------------------------------------------------------------------------------ figures
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    figstyle.use_style()
    fig, axs = plt.subplots(1, 2, figsize=(figstyle.FULL_WIDTH, 3.3))
    ax = axs[0]
    cols = figstyle.SERIES
    sel = [s for s in shells if s["label"] == "+x" and s["offset"] in (1, 2, 3, 5)]
    for c, s in zip(cols, sel):
        ax.plot(s["code_tau"], np.array(s["code_R"]) / s["R0"], color=c, lw=1.5,
                label=fr"code, $r_0 = {s['r0']:.2f}$")
        if "tau_crunch_ltb" in s:
            tt, RR = cycloid_curve(s["R0"], s["M"], s["E"], np.sign(s["dRdtau"]))
            ax.plot(tt, RR / s["R0"], color=c, lw=1.0, ls="--")
    ax.plot([], [], color="k", ls="--", lw=1.0, label="LTB of the initial slice")
    ax.set_xlabel(r"proper time of the particle from the slice, $\tau$")
    ax.set_ylabel(r"areal radius $R/R_0$")
    ax.set_xlim(0, 95)
    ax.set_ylim(0, 9)
    ax.legend(frameon=False, fontsize=7, loc="upper left")
    ax = axs[1]
    keep = [s for s in shells if "tau_crunch_ltb" in s and s["r0"] < 1.7]
    rr = [s["r0"] for s in keep]
    tl = [s["tau_crunch_ltb"] for s in keep]
    tc_ = [s.get("code_tau_passage", np.nan) for s in keep]
    ax.plot(rr, [s.get("code_tau_R0.1", np.nan) for s in keep], "^", ms=3, color=figstyle.PAL["yellow"],
            label=r"code: $R = 0.1 R_0$ on the way in")
    ax.plot(rr, tl, "o", ms=3, color=figstyle.PAL["blue"], label="LTB crunch (metric of the slice)")
    ax.plot(rr, tc_, "s", ms=3, color=figstyle.PAL["red"], label="code: passage through the centre")
    for key, c, lab in (("crunch_rho_target", "k", "centre, continuum target"),
                        ("crunch_rho_id_deposit", figstyle.PAL["blue"], "centre, ID deposit"),
                        ("crunch_E_code_t0", figstyle.PAL["red"], "centre, code's E at t = 0")):
        ax.axhline(cen[key], color=c, lw=1.0, ls=":", label=lab)
    ax.set_xlabel(r"initial radius of the shell $r_0$")
    ax.set_ylabel(r"proper time to the crunch")
    ax.set_ylim(40, 125)
    ax.legend(frameon=False, fontsize=6.5, loc="upper left")
    fig.tight_layout()
    figstyle.save(fig, os.path.join(a.out, "fig_p0l_shells"))

    fig, axs = plt.subplots(1, 2, figsize=(figstyle.FULL_WIDTH, 3.3))
    ax = axs[0]
    xs = np.array(res["E_tab_t0_near_centre"]["x"])
    ax.plot(xs, res["E_tab_t0_near_centre"]["E_over_rho_m"], color=figstyle.PAL["red"], lw=1.2,
            label="code, tmunu_E at t = 0 (tab)")
    hm = L / n
    xc = -L / 2 + (np.arange(n) + 0.5) * hm
    ax.plot(xc, Edep[:, n // 2, n // 2] / RHO_M, "o", ms=3, color=figstyle.PAL["blue"],
            label=r"my ID deposit (cells at $y = z = h/2$)")
    ax.axhline(rho_target, color="k", lw=1.0, ls=":", label="continuum target at the peak")
    ax.set_xlim(-0.7, 0.7)
    ax.set_ylim(1.37, 1.50)
    ax.set_xlabel("x")
    ax.set_ylabel(r"$E/\rho_m$")
    ax.legend(frameon=False, fontsize=7, loc="lower center")
    ax = axs[1]
    for c, s in zip(cols, sel):
        if "Meff" in s:
            ax.plot(s["Meff_tau"], np.array(s["Meff"]) / s["M"], color=c, lw=1.2, label=fr"$r_0 = {s['r0']:.2f}$")
    ax.axhline(1.0, **figstyle.GUIDE)
    ax.set_xlabel(r"$\tau$")
    ax.set_ylabel(r"felt mass $-R^2\,\ddot R / M_{\rm slice}$")
    ax.set_ylim(0.5, 1.3)
    ax.set_xlim(0, 70)
    ax.legend(frameon=False, fontsize=7)
    fig.tight_layout()
    figstyle.save(fig, os.path.join(a.out, "fig_p0l_centre"))


if __name__ == "__main__":
    main()
