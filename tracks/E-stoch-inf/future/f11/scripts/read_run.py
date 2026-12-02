#!/usr/bin/env python3
"""Apply the uniform-field slice reader (ufslice.py) to the dumps of one lattice member.

    read_run.py OUT --member DIR --scenario paperA|inflection [--deck DECK] [--base pa]
                [--tstar 1,2,3,4] [--length L] [--label NAME] [--linear-check]

For every slice phi* = phi_b(t*) of the member's own homogeneous background (integrated here
from the deck's phi0, pi0 at t = 0, a = 1; G = 1): per cell dN = N(t_x) - N_b(phi*) with
N = -(1/2) ln chi (cubic Hermite, tangents -K/3), psi = dN - (1/4) Lap^-1 d_i d_j (gt_ij -
delta_ij), alpha = Pi_b(t*)/Pi(t_x) (Hermite, tangents from the field equation, pi_dot), the
flags, and the moments (mean, std, skewness, excess kurtosis) of dN, psi and alpha - 1; the
gradient form R_zeta at the dump nearest t* with its curl fraction and its correlation with
psi; the separate-universe map from the last dump before t* (ufslice.su_map) and its
difference from the interpolated dN.  With --linear-check also -R^NR of the dump nearest t*
(c[chi]/(2<chi>) + (1/4) n n c[gt] + (H_b/Pi_b) c[phi], ladder/scripts/ladder_lib.py) against
psi, cell by cell.  Writes OUT/<label>.json, OUT/<label>.npz (per-cell dN, psi, alpha, t_x,
flags on every slice, for paired.py) and OUT/fig_<label>.png (.pdf).
"""
import argparse
import glob
import json
import os
import sys

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

HERE = os.path.dirname(os.path.abspath(__file__))
TRK = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(TRK, "ladder", "scripts"))
sys.path.insert(0, os.path.abspath(os.path.join(TRK, "..", "..", "python")))
import ufslice as U  # noqa: E402
import paperA as P  # noqa: E402
import ladder_lib as LL  # noqa: E402
from nrpic import figstyle  # noqa: E402
from nrpic import scalar_field as SF  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--member", required=True)
ap.add_argument("--scenario", required=True, choices=["paperA", "inflection"])
ap.add_argument("--deck", default=None)
ap.add_argument("--base", default="pa")
ap.add_argument("--tstar", default="1,2,3,4")
ap.add_argument("--length", type=float, default=None)
ap.add_argument("--label", default="member")
ap.add_argument("--linear-check", action="store_true")
ap.add_argument("--max-dumps", type=int, default=0)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
PI8_3 = 8.0 * np.pi / 3.0


def deck_value(path, block, key):
    blk = None
    for line in open(path):
        s = line.split("#")[0].strip()
        if s.startswith("<"):
            blk = s.strip("<>")
        elif "=" in s and blk == block and s.split("=")[0].strip() == key:
            return s.split("=", 1)[1].strip()
    raise KeyError(key)


deck = a.deck or sorted(glob.glob(os.path.join(a.member, "*.athinput")))[0]
if a.scenario == "paperA":
    CU = P.CodeUnits()
    V, dV = CU.V, CU.dV
    phi0, pi0 = CU.phi0, CU.pi0
else:
    lam = float(deck_value(deck, "scalar_field", "lambda"))
    vev = float(deck_value(deck, "scalar_field", "vev"))
    V, dV = SF.potential("inflection", lam=lam, vev=vev)
    phi0 = float(deck_value(deck, "problem", "phi0"))
    pi0 = float(deck_value(deck, "problem", "pi0"))
length = a.length or float(deck_value(deck, "mesh", "x1max"))

files = sorted(glob.glob(os.path.join(a.member, f"{a.base}.sf.*.dump")))
if a.max_dumps:
    files = files[:a.max_dumps]
names_needed = ["phi", "Pi", "chi", "K"]
hdr0 = LL.read_header(files[0])
have_gt = all(n in hdr0["names"] for n in ("gxx", "gxy", "gxz", "gyy", "gyz", "gzz"))
gnames = ["gxx", "gxy", "gxz", "gyy", "gyz", "gzz"] if have_gt else []
tt, ser, gts, dpis, g2s, alph = [], {k: [] for k in names_needed}, [], [], [], []
for f in files:
    h, d = LL.read_dump(f, names_needed + gnames + (["alpha"] if "alpha" in hdr0["names"] else []))
    tt.append(h["time"])
    for k in names_needed:
        ser[k].append(d[k].ravel())
    pd, g2 = U.pi_dot(d, dV, length)
    dpis.append(pd.ravel())
    g2s.append(g2.ravel())
    if have_gt:
        gts.append({k: d[k] for k in gnames})
    if "alpha" in d:
        alph.append(float(np.max(np.abs(d["alpha"] - 1.0))))
tt = np.array(tt)
ser = {k: np.array(v) for k, v in ser.items()}
dpis, g2s = np.array(dpis), np.array(g2s)
nside = int(round(ser["phi"].shape[1] ** (1 / 3)))


def bg_rhs(t, y):
    p, q, la = y
    H = np.sqrt(PI8_3 * (0.5 * q * q + V(p)))
    return [q, -3 * H * q - dV(p), H]


BG = solve_ivp(bg_rhs, (0.0, tt[-1] + 2.0), [phi0, pi0, 0.0], method="DOP853", rtol=1e-12, atol=1e-16,
               dense_output=True, max_step=0.01)


def moments(x):
    x = x[np.isfinite(x)]
    c = x - x.mean()
    s = c.std()
    return dict(mean=float(x.mean()), std=float(s), skew=float(np.mean(c ** 3) / s ** 3) if s > 0 else 0.0,
                exkurt=float(np.mean(c ** 4) / s ** 4 - 3.0) if s > 0 else 0.0, n=int(x.size))


res = dict(member=a.member, deck=deck, scenario=a.scenario, length=length, n_dumps=len(files),
           t_dumps=[float(tt[0]), float(tt[-1])], dump_step=float(np.median(np.diff(tt))),
           max_abs_alpha_minus_1_geodesic=float(max(alph)) if alph else None, have_gt=have_gt, slices={})
store = {}
for ts in [float(x) for x in a.tstar.split(",")]:
    pb, qb, lb = BG.sol(ts)
    sl = U.read_slice(tt, ser, pb, lb, qb, length=length, gt=gts if have_gt else None, grad_phi2=g2s, dpi=dpis)
    kd = int(np.argmin(np.abs(tt - ts)))
    d = {k: ser[k][kd].reshape(nside, nside, nside) for k in ser}
    rz, curl = U.gradient_form(d, length)
    ok = ~sl["none"]
    row = dict(t_star=ts, phi_star=float(pb), N_b=float(lb), counts=sl["counts"],
               dN=moments(sl["dN"][ok]), alpha_m1=moments(sl["alpha"][ok] - 1.0),
               alpha_grad_max=float(np.nanmax(np.abs(sl["alpha_grad"][ok]))) if ok.any() else None,
               t_x_minus_tstar=moments(sl["t_x"][ok] - ts), dump_nearest=float(tt[kd]), grad_form_curl=curl)
    if have_gt:
        row["psi"] = moments(sl["psi"][ok])
        row["E3_rms"] = float(np.nanstd(sl["E3"][ok]))
        pc = sl["psi"] - np.nanmean(sl["psi"][ok])
        rzc = rz.ravel() - rz.mean()
        row["grad_form_vs_psi"] = dict(corr=float(np.corrcoef(rzc[ok], pc[ok])[0, 1]),
                                       rel=float(np.std(rzc[ok] - pc[ok]) / np.std(pc[ok])))
    # separate-universe map from the last dump before the slice
    kb = int(np.searchsorted(tt, ts) - 1)
    if kb >= 0:
        H = -ser["K"][kb] / 3.0
        v = ser["Pi"][kb] / H
        below = (ser["phi"][kb] < pb) & (v > 0)
        if below.any():
            dn, _ = U.su_map(ser["phi"][kb][below], v[below], pb, V, dV, nsteps=400)
            nmap = -0.5 * np.log(ser["chi"][kb][below]) + dn - lb
            both = ok[below]
            diff = (nmap - sl["dN"][below])[both]
            row["su_map_from_dump"] = dict(t_dump=float(tt[kb]), cells=int(both.sum()),
                                           rms_diff=float(np.std(diff)), mean_diff=float(np.mean(diff)),
                                           rel_rms=float(np.std(diff) / max(np.std(sl["dN"][ok]), 1e-300)))
    if a.linear_check and have_gt:
        hb = -np.mean(d["K"]) / 3.0
        pib = np.mean(d["Pi"])
        Nn = -0.5 * np.log(d["chi"])
        e3 = U.scalar_E_part({k: gts[kd][k] for k in gnames}, length)
        rnr = -(Nn - Nn.mean()) + e3 + (hb / pib) * (d["phi"] - d["phi"].mean())
        rnr = rnr.ravel()
        pc = sl["psi"] - np.nanmean(sl["psi"][ok])
        row["linear_check"] = dict(rel=float(np.std((pc + rnr)[ok]) / np.std(rnr[ok])),
                                   corr=float(np.corrcoef(pc[ok], -rnr[ok])[0, 1]),
                                   std_psi=float(np.std(pc[ok])), std_rnr=float(np.std(rnr[ok])))
        store[("rnr", ts)] = rnr
    res["slices"][str(ts)] = row
    store[ts] = sl
json.dump(res, open(os.path.join(a.out, f"{a.label}.json"), "w"), indent=1)
npz = {}
for ts in [float(x) for x in a.tstar.split(",")]:
    sl = store[ts]
    for key in ("dN", "alpha", "t_x"):
        npz[f"{key}_{ts:g}"] = sl[key]
    if "psi" in sl:
        npz[f"psi_{ts:g}"] = sl["psi"]
    npz[f"none_{ts:g}"] = sl["none"]
    npz[f"backward_{ts:g}"] = sl["backward"]
    if ("rnr", ts) in store:
        npz[f"rnr_{ts:g}"] = store[("rnr", ts)]
np.savez_compressed(os.path.join(a.out, f"{a.label}.npz"), **npz)

figstyle.use_style()
fig = plt.figure(figsize=(8, 3.3))
ax1 = fig.add_axes([0.08, 0.15, 0.25, 0.75])
ax2 = fig.add_axes([0.41, 0.15, 0.25, 0.75])
ax3 = fig.add_axes([0.74, 0.15, 0.24, 0.75])
ts_list = [float(x) for x in a.tstar.split(",")]
cols = figstyle.series_colors(len(ts_list))
for i, ts in enumerate(ts_list):
    sl = store[ts]
    ok = ~sl["none"]
    x = sl["dN"][ok] - np.mean(sl["dN"][ok])
    if x.std() > 0:
        ax1.hist(x / x.std(), bins=60, density=True, histtype="step", color=cols[i],
                 label=f"$N_b$={res['slices'][str(ts)]['N_b'] + (2 if a.scenario == 'paperA' else 0):.2f}")
    al = sl["alpha"][ok] - 1
    ax2.hist(al, bins=60, density=True, histtype="step", color=cols[i])
zz = np.linspace(-4, 4, 200)
ax1.plot(zz, np.exp(-zz ** 2 / 2) / np.sqrt(2 * np.pi), "k--", lw=1)
ax1.set_yscale("log")
ax1.set_ylim(1e-4, 1)
ax1.set_xlabel(r"$(\Delta N-\langle\Delta N\rangle)/\sigma$")
ax1.set_ylabel("PDF over cells")
ax1.legend(fontsize=7)
ax2.set_yscale("log")
ax2.set_xlabel(r"$\alpha-1$ on the slice")
std_dN = [res["slices"][str(ts)]["dN"]["std"] for ts in ts_list]
skw = [res["slices"][str(ts)]["dN"]["skew"] for ts in ts_list]
nb = [res["slices"][str(ts)]["N_b"] for ts in ts_list]
ax3.plot(nb, std_dN, "o-", color=figstyle.PAL["red"], label=r"std $\Delta N$")
ax3.plot(nb, np.abs(skw), "s--", color=figstyle.PAL["blue"], label=r"|skew $\Delta N$|")
ax3.set_yscale("log")
ax3.set_xlabel(r"$\ln a_b$ of the slice (code)")
ax3.legend(fontsize=7)
if a.linear_check and have_gt:
    ts = ts_list[-1]
    sl = store[ts]
    ok = ~sl["none"]
    pc = sl["psi"] - np.nanmean(sl["psi"][ok])
    ins = fig.add_axes([0.85, 0.62, 0.12, 0.25])
    ins.plot(-store[("rnr", ts)][ok], pc[ok], ".", ms=1, color=figstyle.PAL["red"])
    ins.set_xlabel(r"$-R^{NR}$", fontsize=7, labelpad=0)
    ins.set_ylabel(r"$\psi$", fontsize=7, labelpad=0)
    ins.tick_params(labelsize=6)
fig.suptitle(a.label, fontsize=10)
figstyle.save(fig, os.path.join(a.out, f"fig_{a.label}"))
print(json.dumps({k: {kk: (vv if not isinstance(vv, dict) else {q: w for q, w in vv.items() if q in ('std', 'skew', 'exkurt', 'rel', 'corr', 'rms_diff', 'rel_rms')}) for kk, vv in v.items() if kk in ('counts', 'dN', 'psi', 'alpha_m1', 'linear_check', 'su_map_from_dump', 'grad_form_vs_psi')} for k, v in res['slices'].items()}, indent=1))
