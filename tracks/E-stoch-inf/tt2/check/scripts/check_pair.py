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
ap.add_argument('--scheme', default='hermite')
ap.add_argument('--pair2', nargs=2, default=None)
ap.add_argument('--tmax', type=float, default=1e9)
ap.add_argument('--every', type=int, default=1, help='use every n-th dump (cadence test)')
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


def first_order_at(tq, j):
    """first-order Fourier fields at time tq inside [t_j, t_j+1]."""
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
    return chib, Kb, S


def rhs(Hs, As, chib, Kb, S):
    return -2 * As, 0.5 * chib * P.q2s * Hs + Kb * As + S


def step_interval(j, Hs, As, Hh, Ah, Hr, Ar, Hrh, Arh, cache):
    """advance global (Hs,As per group; Hh,Ah homogeneous) and restart states over [t_j, t_j+1]."""
    ta, tb = times[j], times[j + 1]
    hs = (tb - ta) / args.nsub
    def src(tq):
        key = round(tq, 12)
        if key not in cache:
            cache.clear() if len(cache) > 4 else None
            cache[key] = sources(tq, j)
        return cache[key]
    for m in range(args.nsub):
        tq = ta + m * hs
        c0, c1, c2 = src(tq), src(tq + 0.5 * hs), src(tq + hs)
        out = []
        for (H_, A_, withS) in ((Hs, As, True), (Hh, Ah, False), (Hr, Ar, True), (Hrh, Arh, False)):
            def f(H0, A0, c):
                return rhs(H0, A0, c[0], c[1], c[2] if withS else 0.0)
            k1 = f(H_, A_, c0)
            k2 = f(H_ + 0.5 * hs * k1[0], A_ + 0.5 * hs * k1[1], c1)
            k3 = f(H_ + 0.5 * hs * k2[0], A_ + 0.5 * hs * k2[1], c1)
            k4 = f(H_ + hs * k3[0], A_ + hs * k3[1], c2)
            out.append((H_ + hs / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
                        A_ + hs / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1])))
        (Hs, As), (Hh, Ah), (Hr, Ar), (Hrh, Arh) = out
    return Hs, As, Hh, Ah, Hr, Ar, Hrh, Arh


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
rows = []
cache = {}
geo = [n for n, k in enumerate(GROUPS) if k not in ('Q13', 'leak')]
for j in range(nd - 1):
    Hr, Ar = zero(), zero()
    Hrh, Arh = D[j]['H'].copy(), D[j]['A'].copy()
    Hs, As, Hh, Ah, Hr, Ar, Hrh, Arh = step_interval(j, Hs, As, Hh, Ah, Hr, Ar, Hrh, Arh, cache)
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
    for sname, sel in setm.items():
        row[sname] = {k: measures(v, r['H'], sel) for k, v in comb.items()}
        row[sname]['single_run'] = measures(full, r['Hsingle'], sel)
        row[sname]['increment'] = measures(inc_pred, inc_meas, sel)
        row[sname]['increment_no_leak2'] = measures(inc_pred - Hr[-1], inc_meas, sel)
        row[sname]['geo_share'] = float(np.sqrt(np.sum(np.abs(Hs[geo][:, :, :, sel].sum(axis=0))**2)
                                                / np.sum(np.abs(full[:, :, sel])**2)))
        row[sname]['term_share'] = {k: float(np.sqrt(np.sum(np.abs(Hs[n][:, :, sel])**2)
                                                     / np.sum(np.abs(full[:, :, sel])**2)))
                                    for n, k in enumerate(GROUPS)}
        row[sname]['leak_rms'] = float(np.sqrt(np.mean(np.abs(r['leak'][:, :, sel])**2)))
        row[sname]['even_rms'] = float(np.sqrt(np.mean(np.abs(r['H'][:, :, sel])**2)))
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
    print(f"t={r['t']:.3f} Q4 d={row['Q4']['full']['d']:.2e} rho={row['Q4']['full']['rho']:.7f} "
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

result['wall_s'] = _time.time() - t0wall
json.dump(result, open(f'{args.out}/{args.tag}.json', 'w'), indent=1)
print('wrote', f'{args.out}/{args.tag}.json', f'{result["wall_s"]:.0f} s')
