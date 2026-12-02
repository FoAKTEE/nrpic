#!/usr/bin/env python3
"""Paper A's Langevin equations driven, at every cell of a box, by that box's own noise (F11).

    langevin_box.py OUT --deck DECK --nmesh N --nmax2 Q --modefile F [--scale S] [--seed SEED]
                    [--label NAME] [--tstar 1,2,3,4] [--tend 4] [--dt 0.005] [--no-npz]

--no-npz writes only OUT/<label>.json (moments; for the seed ensembles of JOURNAL entry 10).

The paired separate-universe reference of COMPARE.md section 5 (reference code outside the
source tree, decision 0058 F11 "Needs"; no gradients, no constraints but paper A's
long-wavelength Hamiltonian constraint): for every cell x of the member,

    dD/dN_b    = sqrt(1 + (alpha^2 - 1)(1 - eps1/3)) - 1                         (A L806)
    dalpha/dN_b = 3 alpha (sqrt(..) - 1) + (-3 + eps1 + eps2/2) alpha (alpha^2 - 1)
                  + m(alpha) S(x, N_b)                                            (A L825-826)

with S = S_R/H^2 (A L1035), S_R(x, t) = L^(-3/2) sum_n 2 Re[S_R,q(t) alpha_n e^{ik.x}] the
box's own source (same modes, window, amplitudes alpha_n of the run's seed: Track E's Philox
re-implementation noise/ref/philox_ref.py, dof 0, epoch 0), S_R,q = R W'' + [2 R' + (3 - eps2)
H R] W' (scalar_field.md 7.3), background eps1, eps2 of the deck's homogeneous solution. The
noise is smooth in time (frozen draws, smooth window), so the equations are ordinary
differential equations per cell: no Ito term (paper A's alpha^3 <S^2> belongs to white noise).
Initial values at t = 0: D = X(x) = L^(-3/2) sum 2 Re[W R_q alpha_n e^{ik.x}] and
alpha = 1 + X'(x)/(H (1 - eps1/3)), X' the time derivative of the same sum (the box's
initial slice, first order).  Variants: m = alpha^3 (paper A), m = 1 (A L875), and the
linearised system.  Time: code time t with dN_b = H dt (H = 1 within 1e-5).  Per cell
|alpha| > 50 or non-finite stops the cell (counted, as repro/langevin).

Sign: the code's mode R (scalar_field.md 7.3, kick d_t Pi += (Pi_b/H) I_R) is +H delta phi/Pi_b in
flat gauge, so the uniform-field e-folds are dN = -R at first order; the lattice confirms it cell by
cell (member P32L: corr(psi, sum W R) = -0.99999999, JOURNAL entry 3).  All synthesised fields are
therefore multiplied by SIGN = -1 (D, its initial rate and the noise S), so that D is dN of the same
box, not of its mirror image (the first version, run E-20261202-094046-5df468c, used +1: its per-cell
values belong to the mirrored box; its ensemble statistics are unaffected by the global sign).

Variant a3tau (the separate-universe limit of the lattice in paper A's variables): in geodesic
slicing a cell is kicked at its proper time tau with the coefficients of the background at tau,
d_tau Pi += (Pi_b/H)(tau) I_R(x, tau); mapped to the uniform-field label T (phi = phi_b(T), alpha =
d tau/dT) this is paper A's lapse equation with alpha^3 and the noise
    S_tau = [Pi_b(tau)/Pi_b(T)] xi(x, tau)/(H(tau) H(T)),   d tau/dT = alpha,
instead of xi(x, T)/H(T)^2.  So lattice - a3tau isolates the long-wavelength approximation, and a3tau -
a3 is the clock of the noise (a second-order completion term).
Writes OUT/<label>.json, OUT/<label>.npz, OUT/fig_<label>.png (.pdf).
"""
import argparse
import json
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(TRK, "noise", "ref"))
sys.path.insert(0, os.path.abspath(os.path.join(TRK, "..", "..", "python")))
import paperA as P  # noqa: E402
from philox_ref import mode_alpha  # noqa: E402
from nrpic import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--deck", required=True)
ap.add_argument("--nmesh", type=int, required=True)
ap.add_argument("--nmax2", type=int, required=True)
ap.add_argument("--modefile", required=True)
ap.add_argument("--scale", type=float, default=1.0)
ap.add_argument("--seed", type=int, default=None)
ap.add_argument("--label", default="lgv")
ap.add_argument("--tend", type=float, default=4.0)
ap.add_argument("--dt", type=float, default=0.005)
ap.add_argument("--tstar", default="1,2,3,4")
ap.add_argument("--no-npz", action="store_true")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
T0 = time.time()


def deck_value(path, block, key):
    blk = None
    for line in open(path):
        s = line.split("#")[0].strip()
        if s.startswith("<"):
            blk = s.strip("<>")
        elif "=" in s and blk == block and s.split("=")[0].strip() == key:
            return s.split("=", 1)[1].strip()
    raise KeyError(key)


SIGMA = float(deck_value(a.deck, "scalar_field", "noise_sigma"))
SHARP = float(deck_value(a.deck, "scalar_field", "noise_sharpness"))
SEED = a.seed if a.seed is not None else int(deck_value(a.deck, "job", "rng_seed"))
L = float(deck_value(a.deck, "mesh", "x1max"))
N = a.nmesh
CU = P.CodeUnits()
CU.background(a.tend + 1.0)

# ------------------------------------------------------------------ modes of the box
nmax = int(np.floor(np.sqrt(a.nmax2)))
r = np.arange(-nmax, nmax + 1)
nz, ny, nx = np.meshgrid(r, r, r, indexing="ij")
nv = np.stack([nx.ravel(), ny.ravel(), nz.ravel()], axis=1)
n2 = (nv * nv).sum(1)
hemi = (nv[:, 0] > 0) | ((nv[:, 0] == 0) & (nv[:, 1] > 0)) | ((nv[:, 0] == 0) & (nv[:, 1] == 0) & (nv[:, 2] > 0))
keep = hemi & (n2 >= 1) & (n2 <= a.nmax2)
nv, n2 = nv[keep], n2[keep]
alpha_n = mode_alpha(SEED, 0, 0, nv)
mf = np.loadtxt(a.modefile)
row = {int(q): i for i, q in enumerate(mf[:, 0])}
shells = np.unique(n2)
R = np.array([mf[row[q], 1] + 1j * mf[row[q], 2] for q in shells]) * a.scale
dR = np.array([mf[row[q], 3] + 1j * mf[row[q], 4] for q in shells]) * a.scale
kq = 2 * np.pi * np.sqrt(shells.astype(float)) / L
sidx = np.searchsorted(shells, n2)
# synthesis on cell centres x_j = (j + 1/2) L/N: phase e^{i n . 2 pi (j + 1/2)/N}
shift = np.exp(1j * np.pi * nv.sum(1) / N)
iz, iy, ix = nv[:, 2] % N, nv[:, 1] % N, nv[:, 0] % N


SIGN = -1.0


def synth(shell_vals):
    """SIGN L^(-3/2) sum_hemi 2 Re[c_q alpha_n e^{ik.x}] on the grid, as a flat array [z, y, x]."""
    C = np.zeros((N, N, N), complex)
    np.add.at(C, (iz, iy, ix), shell_vals[sidx] * alpha_n * shift)
    f = np.fft.ifftn(C) * N ** 3
    return SIGN * (2.0 * np.real(f) / L ** 1.5).ravel()


def bgq(t):
    p, q, la = CU.bg_at(t)[:, 0]
    H = float(CU.hubble(p, q))
    e1 = 4 * np.pi * q * q / H ** 2
    e2 = 6.0 + 2.0 * float(CU.dV(p)) / (H * q) - 2.0 * e1
    return H, e1, e2, float(np.exp(la))


def window(t):
    H, e1, e2, aa = bgq(t)
    x = SHARP * np.log(SIGMA * aa * H / kq)
    th = np.tanh(x)
    s2 = 1 - th * th
    W = 0.5 * (1 + th)
    W1 = 0.5 * SHARP * s2 * H * (1 - e1)
    W2 = 0.5 * SHARP * s2 * (H * H * e1 * (e2 - 1 + e1) - 2 * SHARP * th * H * H * (1 - e1) ** 2)
    return W, W1, W2, H, e1, e2, aa


def mode_rhs(t, R, dR):
    H, e1, e2, aa = bgq(t)
    return dR, -(3 - e2) * H * dR - (kq / aa) ** 2 * R


def source(t, R, dR):
    W, W1, W2, H, e1, e2, aa = window(t)
    return R * W2 + (2 * dR + (3 - e2) * H * R) * W1


# ------------------------------------------------------------------ Langevin per cell
def drift(al, e1, e2):
    x = (al * al - 1) * (1 - e1 / 3)
    s = x / (np.sqrt(1 + x) + 1)
    return 3 * al * s + (-3 + e1 + 0.5 * e2) * al * (al * al - 1), s


W0, W10, _, H0, e10, _, _ = window(0.0)
X0 = synth(W0 * R)
X0d = synth(W10 * R + W0 * dR)
variants = {"a3": dict(D=X0.copy(), al=1 + X0d / (H0 * (1 - e10 / 3))),
            "m1": dict(D=X0.copy(), al=1 + X0d / (H0 * (1 - e10 / 3))),
            "lin": dict(D=X0.copy(), al=X0d / (H0 * (1 - e10 / 3)))}
dead = {k: np.zeros(X0.size, bool) for k in variants}
tst = [float(x) for x in a.tstar.split(",")]
rec = {k: {} for k in variants}
rec_lin_field = {}
nst = int(round(a.tend / a.dt))
t = 0.0
Rm, dRm = R.copy(), dR.copy()
xi_now = synth(source(0.0, Rm, dRm))
XI = np.zeros((2 * nst + 1, X0.size), np.float32)      # noise on the grid t = j dt/2, for a3tau
XI[0] = xi_now


def lgv_rhs(name, D, al, S, e1, e2, H):
    if name == "lin":
        return (1 - e1 / 3) * al / 1.0, ((-3 + e1 + e2) * al + S)
    f, s = drift(al, e1, e2)
    m = al ** 3 if name == "a3" else 1.0
    return s, f + m * S


for i in range(nst + 1):
    for ts in tst:
        if abs(t - ts) < 0.5 * a.dt:
            for k, v in variants.items():
                rec[k][ts] = dict(D=np.where(dead[k], np.nan, v["D"]), al=np.where(dead[k], np.nan, v["al"]))
            W, _, _, _, _, _, _ = window(t)
            rec_lin_field[ts] = synth(W * Rm)
    if i == nst:
        break
    # modes: RK4 step; noise at t, t + dt/2, t + dt
    k1 = mode_rhs(t, Rm, dRm)
    Rh, dRh = Rm + 0.5 * a.dt * k1[0], dRm + 0.5 * a.dt * k1[1]
    k2 = mode_rhs(t + 0.5 * a.dt, Rh, dRh)
    Rh2, dRh2 = Rm + 0.5 * a.dt * k2[0], dRm + 0.5 * a.dt * k2[1]
    k3 = mode_rhs(t + 0.5 * a.dt, Rh2, dRh2)
    Rf, dRf = Rm + a.dt * k3[0], dRm + a.dt * k3[1]
    k4 = mode_rhs(t + a.dt, Rf, dRf)
    Rn = Rm + a.dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0])
    dRn = dRm + a.dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])
    xi_half = synth(source(t + 0.5 * a.dt, 0.5 * (Rm + Rn), 0.5 * (dRm + dRn)))
    xi_next = synth(source(t + a.dt, Rn, dRn))
    XI[2 * i + 1] = xi_half
    XI[2 * i + 2] = xi_next
    for k, v in variants.items():
        # RK4 in N_b with dN_b = H dt, S = xi/H^2 (per e-fold)
        def f(tt, D, al, xi):
            H, e1, e2, aa = bgq(tt)
            dD, dal = lgv_rhs(k, D, al, xi / H ** 2, e1, e2, H)
            return H * dD, H * dal
        D, al = v["D"], v["al"]
        a1 = f(t, D, al, xi_now)
        a2 = f(t + 0.5 * a.dt, D + 0.5 * a.dt * a1[0], al + 0.5 * a.dt * a1[1], xi_half)
        a3 = f(t + 0.5 * a.dt, D + 0.5 * a.dt * a2[0], al + 0.5 * a.dt * a2[1], xi_half)
        a4 = f(t + a.dt, D + a.dt * a3[0], al + a.dt * a3[1], xi_next)
        v["D"] = D + a.dt / 6 * (a1[0] + 2 * a2[0] + 2 * a3[0] + a4[0])
        v["al"] = al + a.dt / 6 * (a1[1] + 2 * a2[1] + 2 * a3[1] + a4[1])
        if k != "lin":
            bad = ~np.isfinite(v["al"]) | (np.abs(v["al"]) > 50)
            dead[k] |= bad
            v["al"] = np.where(dead[k], 1.0, v["al"])
            v["D"] = np.where(dead[k], 0.0, v["D"])
    Rm, dRm = Rn, dRn
    xi_now = xi_next
    t += a.dt


# ------------------------------------------------------------------ variant a3tau (second pass)
tgrid = 0.5 * a.dt * np.arange(2 * nst + 1)
BGG = np.array([bgq(tt) for tt in tgrid])           # H, eps1, eps2, a on the half-step grid
PIB = np.array([CU.bg_at(tt)[1, 0] for tt in tgrid])


def interp_grid(arr, tau):
    """Linear interpolation of a grid quantity (1-d over time, or 2-d time x cell) at per-cell times."""
    u = np.clip(tau / (0.5 * a.dt), 0.0, tgrid.size - 1.000001)
    j = u.astype(int)
    fr = u - j
    if arr.ndim == 1:
        return (1 - fr) * arr[j] + fr * arr[j + 1]
    cells = np.arange(arr.shape[1])
    return (1 - fr) * arr[j, cells] + fr * arr[j + 1, cells]


D, al, tau = X0.copy(), 1 + X0d / (H0 * (1 - e10 / 3)), np.zeros(X0.size)
dead_t = np.zeros(X0.size, bool)
rec_t = {}
t = 0.0
for i in range(nst + 1):
    for ts in tst:
        if abs(t - ts) < 0.5 * a.dt:
            rec_t[ts] = dict(D=np.where(dead_t, np.nan, D), al=np.where(dead_t, np.nan, al))
    if i == nst:
        break

    def ft(jT, D_, al_, tau_):
        H, e1, e2 = BGG[jT, 0], BGG[jT, 1], BGG[jT, 2]
        Ht = interp_grid(BGG[:, 0], tau_)
        S = interp_grid(PIB, tau_) / PIB[jT] * interp_grid(XI, tau_) / (Ht * H)
        fa, s_ = drift(al_, e1, e2)
        return H * s_, H * (fa + al_ ** 3 * S), al_
    j0 = 2 * i
    b1 = ft(j0, D, al, tau)
    b2 = ft(j0 + 1, D + 0.5 * a.dt * b1[0], al + 0.5 * a.dt * b1[1], tau + 0.5 * a.dt * b1[2])
    b3 = ft(j0 + 1, D + 0.5 * a.dt * b2[0], al + 0.5 * a.dt * b2[1], tau + 0.5 * a.dt * b2[2])
    b4 = ft(j0 + 2, D + a.dt * b3[0], al + a.dt * b3[1], tau + a.dt * b3[2])
    D = D + a.dt / 6 * (b1[0] + 2 * b2[0] + 2 * b3[0] + b4[0])
    al = al + a.dt / 6 * (b1[1] + 2 * b2[1] + 2 * b3[1] + b4[1])
    tau = tau + a.dt / 6 * (b1[2] + 2 * b2[2] + 2 * b3[2] + b4[2])
    bad = ~np.isfinite(al) | (np.abs(al) > 50)
    dead_t |= bad
    al = np.where(dead_t, 1.0, al)
    D = np.where(dead_t, 0.0, D)
    t += a.dt
rec["a3tau"] = rec_t
variants["a3tau"] = None
dead["a3tau"] = dead_t
del XI


def moments(x):
    x = x[np.isfinite(x)]
    c = x - x.mean()
    s = c.std()
    return dict(mean=float(x.mean()), std=float(s), skew=float(np.mean(c ** 3) / s ** 3),
                exkurt=float(np.mean(c ** 4) / s ** 4 - 3), n=int(x.size))


res = dict(deck=a.deck, nmesh=N, nmax2=a.nmax2, sigma=SIGMA, seed=SEED, scale=a.scale, L=L, dt=a.dt,
           modes=int(nv.shape[0]), shells=int(shells.size), dead={k: int(v.sum()) for k, v in dead.items()},
           slices={})
npz = {}
for ts in tst:
    row_ = {}
    for k in variants:
        row_[k] = dict(D=moments(rec[k][ts]["D"]),
                       alpha_m1=moments(rec[k][ts]["al"] - (0.0 if k == "lin" else 1.0)))
        npz[f"{k}_D_{ts:g}"] = rec[k][ts]["D"]
        npz[f"{k}_al_{ts:g}"] = rec[k][ts]["al"]
    lf = rec_lin_field[ts]
    row_["WR_field"] = moments(lf)
    row_["lin_minus_WR_rel"] = float(np.std(rec["lin"][ts]["D"] - lf) / np.std(lf))
    npz[f"WR_{ts:g}"] = lf
    res["slices"][f"{ts:g}"] = row_
res["wall_s"] = time.time() - T0
json.dump(res, open(os.path.join(a.out, f"{a.label}.json"), "w"), indent=1)
if a.no_npz:
    print(a.label, "dead", res["dead"], "wall", res["wall_s"], flush=True)
    sys.exit(0)
np.savez_compressed(os.path.join(a.out, f"{a.label}.npz"), **npz)

figstyle.use_style()
fig = plt.figure(figsize=(8, 3.0))
ax1 = fig.add_axes([0.08, 0.17, 0.4, 0.7])
ax2 = fig.add_axes([0.58, 0.17, 0.4, 0.7])
cols = {"a3": figstyle.PAL["red"], "m1": figstyle.PAL["blue"], "lin": "k", "a3tau": figstyle.PAL["orange"] if "orange" in figstyle.PAL else "orange"}
nb = [2 + ts for ts in tst]
for k in variants:
    ax1.plot(nb, [res["slices"][f"{ts:g}"][k]["D"]["std"] for ts in tst], "o-", color=cols[k], label=k)
    ax2.plot(nb, [res["slices"][f"{ts:g}"][k]["D"]["skew"] for ts in tst], "o-", color=cols[k], label=k)
ax1.plot(nb, [res["slices"][f"{ts:g}"]["WR_field"]["std"] for ts in tst], "s--", color="grey", label="W R (lattice, 1st order)")
ax1.set_yscale("log")
ax1.set_xlabel(r"$N_b$")
ax1.set_ylabel(r"std $\Delta N$ over the box's cells")
ax1.legend(fontsize=7)
ax2.axhline(0, color="k", lw=0.8)
ax2.set_xlabel(r"$N_b$")
ax2.set_ylabel(r"skewness of $\Delta N$")
fig.suptitle(a.label, fontsize=10)
figstyle.save(fig, os.path.join(a.out, f"fig_{a.label}"))
print(json.dumps({k: {kk: (vv["D"] if isinstance(vv, dict) and "D" in vv else vv) for kk, vv in v.items()} for k, v in res["slices"].items()}, indent=1)[:3000])
print("dead", res["dead"], "wall", res["wall_s"])
