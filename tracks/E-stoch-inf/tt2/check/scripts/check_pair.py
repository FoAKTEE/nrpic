"""Second-order TT field of a sign pair from the pair itself (tt2/check, Track E).

Route (differs from core's): the first-order fields are the ODD part of the dumped pair;
the quadratic source of DERIVATION.md (Q1..Q13) is built from them at every stage time
(Hermite interpolation in time for f, u, g with their exact time derivatives p, (2/3) kap,
-2 a; four-point Lagrange for a, kap, u2 and the background); equations (3.1)-(3.2) are
integrated per wave vector (RK4) and compared with the EVEN part of the pair:
  global  : from the first dump to the end, one integration;
  restart : over each dump interval from the measured even state at its start
            (increment against the measured increment).
Every term is integrated as its own response (linearity), so the controls are sums.

Usage: python3 check_pair.py OUTDIR --plus DIR --minus DIR --base sr --tag sr32
          [--nsub 8] [--scheme hermite|lagrange] [--pair2 DIRP2 DIRM2]
"""
import argparse
import glob
import json
import os
import sys
import time as _time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt2lib as T  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--plus', required=True)
ap.add_argument('--minus', required=True)
ap.add_argument('--base', required=True)
ap.add_argument('--tag', required=True)
ap.add_argument('--nsub', type=int, default=8)
ap.add_argument('--scheme', default='hermiteWd')
ap.add_argument('--pair2', nargs=2, default=None)
ap.add_argument('--tmax', type=float, default=1e9)
ap.add_argument('--every', type=int, default=1, help='use every n-th dump (cadence test)')
ap.add_argument('--sharp', type=float, default=5.0, help='window sharpness s (scheme hermiteW)')
ap.add_argument('--sigma', type=float, default=1.0, help='window sigma (scheme hermiteW)')
ap.add_argument('--save', default='', help='npz of the global prediction per dump (Q4+Q8)')
ap.add_argument('--leak1', action='store_true',
                help='also integrate the first-order leak equation (4.1) from the odd u and compare with P[odd g]')
args = ap.parse_args()
os.makedirs(args.out, exist_ok=True)
t0wall = _time.time()

files_p = sorted(glob.glob(f'{args.plus}/{args.base}.sf.*.dump'))
files_m = sorted(glob.glob(f'{args.minus}/{args.base}.sf.*.dump'))
assert len(files_p) == len(files_m) and files_p
files_p, files_m = files_p[::args.every], files_m[::args.every]
t, _, d = T.read_dump(files_p[0])
N = d['chi'].shape[0]
G = T.Grid(N)
nsq = G.nsq
sets = {'Q4': (nsq > 0) & (nsq <= 16), 'Q8': (nsq > 16) & (nsq <= 64),
        'Q16': (nsq > 64) & (nsq <= 256)}
mask = (nsq > 0) & (nsq <= 256)
P = T.Projector(G, mask)
setm = {k: v[mask] for k, v in sets.items()}
GN = ['g' + a + b for a, b in ('xx', 'xy', 'xz', 'yy', 'yz', 'zz')]
AN = ['A' + a + b for a, b in ('xx', 'xy', 'xz', 'yy', 'yz', 'zz')]


def tt(fields6):
    return P.apply(T.sym_from6([G.fft(x)[mask] for x in fields6]))


def read_pair(fp, fm):
    tp, cp, dp = T.read_dump(fp)
    tm, cm, dm = T.read_dump(fm)
    assert abs(tp - tm) < 1e-12 and cp == cm
    ev = {k: 0.5 * (dp[k] + dm[k]) for k in dp}
    od = {k: 0.5 * (dp[k] - dm[k]) for k in dp}
    chib = ev['chi'].mean()
    rec = dict(t=tp, chib=chib, Kb=ev['K'].mean())
    rec['f'] = G.fft(od['phi']); rec['p'] = G.fft(od['Pi'])
    rec['u'] = G.fft(od['chi'] / chib); rec['kap'] = G.fft(od['K'])
    rec['g'] = [G.fft(od[n]) for n in GN]; rec['a'] = [G.fft(od[n]) for n in AN]
    rec['u2m'] = G.fft(ev['chi'] / chib)[mask]
    rec['H'] = tt([ev[n] for n in GN])       # delta has no TT part at q != 0
    rec['A'] = tt([ev[n] for n in AN])
    rec['Hsingle'] = tt([dp[n] for n in GN])
    rec['leak'] = tt([od[n] for n in GN])
    rec['leakA'] = tt([od[n] for n in AN])
    rec['odd_rms'] = {k: float(np.std(od[k])) for k in ('phi', 'chi', 'K', 'gxy', 'Axy')}
    return rec


D = []
for fp, fm in zip(files_p, files_m):
    r = read_pair(fp, fm)
    if r['t'] > args.tmax + 1e-9:
        break
    D.append(r)
nd = len(D)
times = np.array([r['t'] for r in D])
print(f'{args.tag}: {nd} dumps, t = {times[0]:.4f} .. {times[-1]:.4f}, N = {N}', flush=True)
lnchi = np.log([r['chib'] for r in D])
Kbs = np.array([r['Kb'] for r in D])


def background(tq, j):
    idx = T.stencil4(j, nd) if nd >= 4 else list(range(nd))
    w = T.lagrange_weights(times[idx], tq)
    return np.exp(sum(wi * lnchi[i] for wi, i in zip(w, idx))), sum(wi * Kbs[i] for wi, i in zip(w, idx))


KN = np.sqrt(G.nsq)
INSET = (G.nsq > 0) & (G.nsq <= 64.5)


def window(tq, j):
    """preconditioner W(k, t) = (1 + tanh(s ln(sigma a H/k)))/2 with a = chi_b^-1/2,
    H = -K_b/3 of the mesh background (only needs to be close to the code's window: it
    is divided out before the interpolation and multiplied back after it)."""
    chib, Kb = background(tq, j)
    aH = chib**-0.5 * (-Kb / 3.0)
    x = args.sharp * np.log(args.sigma * aH / np.where(KN > 0, KN, 1.0))
    W = 0.5 * (1.0 + np.tanh(x))
    return np.where(INSET, np.maximum(W, 1e-8), 1.0)


def dwindow(tq, j, eps=1e-5):
    return (window(tq + eps, j) - window(tq - eps, j)) / (2 * eps)


def first_order_at(tq, j):
    """first-order Fourier fields at time tq inside [t_j, t_j+1]."""
    if args.scheme in ('hermiteW', 'hermiteWd'):
        return first_order_at_W(tq, j)
    r0, r1 = D[j], D[j + 1]
    h = r1['t'] - r0['t']
    s = (tq - r0['t']) / h
    idx = T.stencil4(j, nd) if nd >= 4 else [j, j + 1]
    w = T.lagrange_weights(times[idx], tq)
    lag = lambda key, n=None: sum(wi * (D[i][key] if n is None else D[i][key][n])
                                  for wi, i in zip(w, idx))
    F = {'a': [lag('a', n) for n in range(6)], 'kap': lag('kap')}
    if args.scheme == 'hermite':
        F['f'] = T.hermite(r0['f'], r0['p'], r1['f'], r1['p'], h, s)
        F['u'] = T.hermite(r0['u'], (2 / 3) * r0['kap'], r1['u'], (2 / 3) * r1['kap'], h, s)
        F['g'] = [T.hermite(r0['g'][n], -2 * r0['a'][n], r1['g'][n], -2 * r1['a'][n], h, s)
                  for n in range(6)]
    else:
        F['f'] = lag('f'); F['u'] = lag('u'); F['g'] = [lag('g', n) for n in range(6)]
    u2m = lag('u2m')
    return F, u2m


WCACHE = {}


def wnode(i):
    """window and its time derivative at dump i (evaluated with the interval of i)."""
    if i not in WCACHE:
        jj = min(i, nd - 2)
        WCACHE[i] = (window(times[i], jj), dwindow(times[i], jj))
    return WCACHE[i]


def first_order_at_W(tq, j):
    """as first_order_at, interpolating F/W per wave vector and multiplying W back."""
    r0, r1 = D[j], D[j + 1]
    h = r1['t'] - r0['t']
    s = (tq - r0['t']) / h
    idx = T.stencil4(j, nd) if nd >= 4 else [j, j + 1]
    w = T.lagrange_weights(times[idx], tq)
    Wq = window(tq, j)
    lag = lambda key, n=None: Wq * sum(wi * (D[i][key] if n is None else D[i][key][n]) / wnode(i)[0]
                                       for wi, i in zip(w, idx))
    F = {'a': [lag('a', n) for n in range(6)], 'kap': lag('kap')}
    W0, dW0 = wnode(j)
    W1, dW1 = wnode(j + 1)
    def herm(y0, d0, y1, d1):
        # interpolate y/W with derivative (y/W)' = y'/W - y W'/W^2
        z0, z1 = y0 / W0, y1 / W1
        dz0 = d0 / W0 - y0 * dW0 / W0**2
        dz1 = d1 / W1 - y1 * dW1 / W1**2
        return Wq * T.hermite(z0, dz0, z1, dz1, h, s)
    F['f'] = herm(r0['f'], r0['p'], r1['f'], r1['p'])
    F['u'] = herm(r0['u'], (2 / 3) * r0['kap'], r1['u'], (2 / 3) * r1['kap'])
    F['g'] = [herm(r0['g'][n], -2 * r0['a'][n], r1['g'][n], -2 * r1['a'][n]) for n in range(6)]
    if args.scheme == 'hermiteWd':
        # a = -(1/2) d g/dt and kap = (3/2) d u/dt of the interpolants (exact at the dumps)
        dWq = dwindow(tq, j)
        def hermd(y0, d0, y1, d1):
            z0, z1 = y0 / W0, y1 / W1
            dz0 = d0 / W0 - y0 * dW0 / W0**2
            dz1 = d1 / W1 - y1 * dW1 / W1**2
            return dWq * T.hermite(z0, dz0, z1, dz1, h, s) + Wq * T.hermite_d(z0, dz0, z1, dz1, h, s)
        F['a'] = [-0.5 * hermd(r0['g'][n], -2 * r0['a'][n], r1['g'][n], -2 * r1['a'][n]) for n in range(6)]
        F['kap'] = 1.5 * hermd(r0['u'], (2 / 3) * r0['kap'], r1['u'], (2 / 3) * r1['kap'])
    u2m = sum(wi * D[i]['u2m'] for wi, i in zip(w, idx))
    return F, u2m


GROUPS = T.GROUPS + ['leak']
NG = len(GROUPS)


def sources(tq, j):
    chib, Kb = background(tq, j)
    F, u2m = first_order_at(tq, j)
    Q = T.quadratic_source(G, F, chib)
    S = np.empty((NG, 3, 3, mask.sum()), complex)
    for n, k in enumerate(T.GROUPS):
        S[n] = tt([Q[k][a, b] for (a, b) in T.COMPS])
    S[-1] = -0.5 * chib * P.apply(P.Mm * u2m[None, None, :])
    if args.leak1:
        u1m = F['u'][mask]
        S1 = -0.5 * chib * P.apply(P.Mm * u1m[None, None, :])
        return chib, Kb, S, S1
    return chib, Kb, S


def rhs(Hs, As, chib, Kb, S):
    return -2 * As, 0.5 * chib * P.q2s * Hs + Kb * As + S


def step_interval(j, states, cache):
    """advance every (H, A, with_source) state of the list over [t_j, t_j+1] with RK4."""
    ta, tb = times[j], times[j + 1]
    hs = (tb - ta) / args.nsub
    def src(tq):
        key = round(tq, 12)
        if key not in cache:
            if len(cache) > 4:
                cache.clear()
            cache[key] = sources(tq, j)
        return cache[key]
    for m in range(args.nsub):
        tq = ta + m * hs
        c0, c1, c2 = src(tq), src(tq + 0.5 * hs), src(tq + hs)
        out = []
        for (H_, A_, withS) in states:
            def f(H0, A0, c):
                if withS == 'leak1':
                    return rhs(H0, A0, c[0], c[1], c[3])
                return rhs(H0, A0, c[0], c[1], c[2] if withS else 0.0)
            k1 = f(H_, A_, c0)
            k2 = f(H_ + 0.5 * hs * k1[0], A_ + 0.5 * hs * k1[1], c1)
            k3 = f(H_ + 0.5 * hs * k2[0], A_ + 0.5 * hs * k2[1], c1)
            k4 = f(H_ + hs * k3[0], A_ + hs * k3[1], c2)
            out.append((H_ + hs / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
                        A_ + hs / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]), withS))
        states = out
    return [(H_, A_) for H_, A_, _ in states]


def measures(p, c, sel):
    p, c = p[:, :, sel], c[:, :, sel]
    sp, sc = np.sum(np.abs(p)**2), np.sum(np.abs(c)**2)
    if sp == 0 or sc == 0:
        return dict(rho=np.nan, ratio=np.nan, d=np.nan, rms_c=float(np.sqrt(sc / max(sel.sum(), 1))))
    rho = float(np.real(np.sum(np.conj(p) * c)) / np.sqrt(sp * sc))
    return dict(rho=rho, ratio=float(np.sqrt(sc / sp)), d=float(np.sqrt(np.sum(np.abs(c - p)**2) / sp)),
                rms_c=float(np.sqrt(sc / sel.sum())), rms_p=float(np.sqrt(sp / sel.sum())))


nk = mask.sum()
zero = lambda: np.zeros((NG, 3, 3, nk), complex)
Hs, As = zero(), zero()
Hh, Ah = D[0]['H'].copy(), D[0]['A'].copy()
Hs1, As1 = zero(), zero()
HL, AL = D[0]['leak'].copy(), D[0]['leakA'].copy()
Hh1, Ah1 = D[1]['H'].copy(), D[1]['A'].copy()
ROUND = 3e-16 * N**1.5          # rounding of one Fourier coefficient (unnormalised rfft)
rows = []
cache = {}
sel48 = P.nsq <= 64.5
SAVE = dict(t=[], meas=[], full=[], groups=[], nsq=P.nsq[sel48],
            nvec=np.stack([G.n[a] * np.ones(G.shape) for a in range(3)])[:, mask][:, sel48])
geo = [n for n, k in enumerate(GROUPS) if k not in ('Q13', 'leak')]
for j in range(nd - 1):
    Hr, Ar = zero(), zero()
    Hrh, Arh = D[j]['H'].copy(), D[j]['A'].copy()
    st = [(Hs, As, True), (Hh, Ah, False), (Hr, Ar, True), (Hrh, Arh, False)]
    if args.leak1:
        st += [(HL, AL, 'leak1')]
    if j >= 1:
        st += [(Hs1, As1, True), (Hh1, Ah1, False)]
    res_ = step_interval(j, st, cache)
    (Hs, As), (Hh, Ah), (Hr, Ar), (Hrh, Arh) = res_[:4]
    res_ = res_[4:]
    if args.leak1:
        (HL, AL) = res_[0]; res_ = res_[1:]
    if j >= 1:
        (Hs1, As1), (Hh1, Ah1) = res_
    r = D[j + 1]
    full = Hh + Hs.sum(axis=0)
    row = dict(t=r['t'])
    comb = {
        'full': full,
        'no_leak2': full - Hs[GROUPS.index('leak')],
        'no_matter': full - Hs[GROUPS.index('Q13')],
        'matter_only': Hh + Hs[GROUPS.index('Q13')] + Hs[GROUPS.index('leak')],
    }
    for k in T.GROUPS[:-1]:
        comb['flip_' + k] = full - 2 * Hs[GROUPS.index(k)]
    inc_meas = r['H'] - Hrh
    inc_pred = Hr.sum(axis=0)
    full1 = Hh1 + Hs1.sum(axis=0) if j >= 1 else None
    for sname, sel in setm.items():
        row[sname] = {k: measures(v, r['H'], sel) for k, v in comb.items()}
        row[sname]['single_run'] = measures(full, r['Hsingle'], sel)
        row[sname]['increment'] = measures(inc_pred, inc_meas, sel)
        row[sname]['increment_no_leak2'] = measures(inc_pred - Hr[-1], inc_meas, sel)
        row[sname]['increment_rms_over_rounding'] = float(np.sqrt(np.mean(np.abs(inc_meas[:, :, sel])**2)) / ROUND)
        row[sname]['even_rms_over_rounding'] = float(np.sqrt(np.mean(np.abs(r['H'][:, :, sel])**2)) / ROUND)
        if full1 is not None:
            row[sname]['full_from1'] = measures(full1, r['H'], sel)
            row[sname]['no_matter_from1'] = measures(full1 - Hs1[GROUPS.index('Q13')], r['H'], sel)
            row[sname]['matter_only_from1'] = measures(Hh1 + Hs1[GROUPS.index('Q13')] + Hs1[GROUPS.index('leak')], r['H'], sel)
            row[sname]['no_leak2_from1'] = measures(full1 - Hs1[GROUPS.index('leak')], r['H'], sel)
            for k in T.GROUPS[:-1]:
                row[sname]['flip_' + k + '_from1'] = measures(full1 - 2 * Hs1[GROUPS.index(k)], r['H'], sel)
        row[sname]['geo_share'] = float(np.sqrt(np.sum(np.abs(Hs[geo][:, :, :, sel].sum(axis=0))**2)
                                                / np.sum(np.abs(full[:, :, sel])**2)))
        row[sname]['term_share'] = {k: float(np.sqrt(np.sum(np.abs(Hs[n][:, :, sel])**2)
                                                     / np.sum(np.abs(full[:, :, sel])**2)))
                                    for n, k in enumerate(GROUPS)}
        row[sname]['leak_rms'] = float(np.sqrt(np.mean(np.abs(r['leak'][:, :, sel])**2)))
        row[sname]['even_rms'] = float(np.sqrt(np.mean(np.abs(r['H'][:, :, sel])**2)))
        if args.leak1:
            row[sname]['leak1_pred'] = measures(HL, r['leak'], sel)
    # per shell, global mode
    shells = {}
    for s2 in sorted(set(P.nsq.astype(int))):
        sel = P.nsq == s2
        if s2 <= 16 or s2 >= 56:
            m_ = measures(full, r['H'], sel)
            shells[int(s2)] = [m_['rho'], m_['ratio'], m_['d']]
    row['shells'] = shells
    row['odd_rms'] = r['odd_rms']
    rows.append(row)
    if args.save:
        SAVE['t'].append(r['t']); SAVE['meas'].append(r['H'][:, :, sel48])
        SAVE['full'].append(full[:, :, sel48]); SAVE['groups'].append(Hs[:, :, :, sel48].astype(np.complex64))
    print(f"t={r['t']:.3f} Q4 d1={row['Q4'].get('full_from1', {}).get('d', np.nan):.2e} "
          f"Q4 d={row['Q4']['full']['d']:.2e} rho={row['Q4']['full']['rho']:.7f} "
          f"ratio={row['Q4']['full']['ratio']:.5f} inc_d={row['Q4']['increment']['d']:.2e} "
          f"noM={row['Q4']['no_matter']['d']:.2f} geo={row['Q4']['geo_share']:.3f} "
          f"Q8 d={row['Q8']['full']['d']:.2e} ({_time.time() - t0wall:.0f}s)", flush=True)

result = dict(tag=args.tag, plus=args.plus, minus=args.minus, N=N, nsub=args.nsub,
              scheme=args.scheme, every=args.every, groups=GROUPS, rows=rows,
              H0_rms={k: float(np.sqrt(np.mean(np.abs(D[0]['H'][:, :, sel])**2))) for k, sel in setm.items()})

# leave-one-out test of the time interpolation (first-order fields at interior dumps)
loo = []
for j in range(1, nd - 1):
    r0, r1, rm = D[j - 1], D[j + 1], D[j]
    h = r1['t'] - r0['t']
    s = (rm['t'] - r0['t']) / h
    e = {}
    for key, dkey, fac in (('f', 'p', 1.0), ('u', 'kap', 2 / 3)):
        est = T.hermite(r0[key], fac * r0[dkey], r1[key], fac * r1[dkey], h, s)
        e[key] = float(np.sqrt(np.sum(np.abs(est - rm[key])**2) / np.sum(np.abs(rm[key])**2)))
    est = T.hermite(r0['g'][1], -2 * r0['a'][1], r1['g'][1], -2 * r1['a'][1], h, s)
    e['gxy'] = float(np.sqrt(np.sum(np.abs(est - rm['g'][1])**2) / np.sum(np.abs(rm['g'][1])**2)))
    if 2 <= j <= nd - 3:
        idx = [j - 2, j - 1, j + 1, j + 2]
        w = T.lagrange_weights(times[idx], rm['t'])
        for key in ('kap',):
            est = sum(wi * D[i][key] for wi, i in zip(w, idx))
            e[key + '_lag'] = float(np.sqrt(np.sum(np.abs(est - rm[key])**2) / np.sum(np.abs(rm[key])**2)))
        est = sum(wi * D[i]['a'][1] for wi, i in zip(w, idx))
        e['axy_lag'] = float(np.sqrt(np.sum(np.abs(est - rm['a'][1])**2) / np.sum(np.abs(rm['a'][1])**2)))
    if args.scheme in ('hermiteW', 'hermiteWd'):
        W0, dW0 = wnode(j - 1); W1, dW1 = wnode(j + 1); Wm, dWm = wnode(j)
        for key, dkey, fac, n in (('g', 'a', -2.0, 1), ('u', 'kap', 2 / 3, None)):
            y0 = r0[key][n] if n is not None else r0[key]; y1 = r1[key][n] if n is not None else r1[key]
            d0 = fac * (r0[dkey][n] if n is not None else r0[dkey]); d1 = fac * (r1[dkey][n] if n is not None else r1[dkey])
            ym = rm[dkey][n] if n is not None else rm[dkey]
            z0, z1 = y0 / W0, y1 / W1
            dz0 = d0 / W0 - y0 * dW0 / W0**2; dz1 = d1 / W1 - y1 * dW1 / W1**2
            est = (dWm * T.hermite(z0, dz0, z1, dz1, h, s) + Wm * T.hermite_d(z0, dz0, z1, dz1, h, s)) / fac
            e[dkey + ('xy' if n is not None else '') + '_Wd'] = float(np.sqrt(np.sum(np.abs(est - ym)**2) / np.sum(np.abs(ym)**2)))
        for key, dkey, fac in (('f', 'p', 1.0), ('u', 'kap', 2 / 3)):
            z0 = r0[key] / W0; z1 = r1[key] / W1
            dz0 = fac * r0[dkey] / W0 - r0[key] * dW0 / W0**2
            dz1 = fac * r1[dkey] / W1 - r1[key] * dW1 / W1**2
            est = Wm * T.hermite(z0, dz0, z1, dz1, h, s)
            e[key + '_W'] = float(np.sqrt(np.sum(np.abs(est - rm[key])**2) / np.sum(np.abs(rm[key])**2)))
        if 2 <= j <= nd - 3:
            idx = [j - 2, j - 1, j + 1, j + 2]
            w = T.lagrange_weights(times[idx], rm['t'])
            est = Wm * sum(wi * D[i]['a'][1] / wnode(i)[0] for wi, i in zip(w, idx))
            e['axy_lagW'] = float(np.sqrt(np.sum(np.abs(est - rm['a'][1])**2) / np.sum(np.abs(rm['a'][1])**2)))
            est = Wm * sum(wi * D[i]['kap'] / wnode(i)[0] for wi, i in zip(w, idx))
            e['kap_lagW'] = float(np.sqrt(np.sum(np.abs(est - rm['kap'])**2) / np.sum(np.abs(rm['kap'])**2)))
    loo.append(dict(t=rm['t'], **e))
result['leave_one_out'] = loo

# amplitude pair: even and odd TT parts at scale 2 over scale 1
if args.pair2:
    fp2 = sorted(glob.glob(f'{args.pair2[0]}/{args.base}.sf.*.dump'))[::args.every]
    fm2 = sorted(glob.glob(f'{args.pair2[1]}/{args.base}.sf.*.dump'))[::args.every]
    amp = []
    for j in range(0, min(nd, len(fp2)), max(1, nd // 12)):
        r2 = read_pair(fp2[j], fm2[j])
        e = {}
        for sname, sel in setm.items():
            c1, c2 = D[j]['H'][:, :, sel], r2['H'][:, :, sel]
            o1, o2 = D[j]['leak'][:, :, sel], r2['leak'][:, :, sel]
            e[sname] = dict(even=float(np.sqrt(np.sum(np.abs(c2)**2) / np.sum(np.abs(c1)**2))),
                            even_d4=float(np.sqrt(np.sum(np.abs(c2 - 4 * c1)**2) / np.sum(np.abs(4 * c1)**2))),
                            odd=float(np.sqrt(np.sum(np.abs(o2)**2) / np.sum(np.abs(o1)**2))),
                            single1_over_even1=float(np.sqrt(np.sum(np.abs(o1)**2) / np.sum(np.abs(c1)**2))))
        amp.append(dict(t=D[j]['t'], **e))
    result['amplitude'] = amp

if args.save:
    np.savez_compressed(f'{args.out}/{args.save}', t=np.array(SAVE['t']), meas=np.array(SAVE['meas']),
                        full=np.array(SAVE['full']), groups=np.array(SAVE['groups']), nsq=SAVE['nsq'],
                        nvec=SAVE['nvec'], group_names=np.array(GROUPS))
result['wall_s'] = _time.time() - t0wall
json.dump(result, open(f'{args.out}/{args.tag}.json', 'w'), indent=1)
print('wrote', f'{args.out}/{args.tag}.json', f'{result["wall_s"]:.0f} s')
