"""Item (5) of tt2/check: the Poisson-gauge second-order TT terms of plane waves in closed
form, from the general rule (G.1) of the knowledge base's check
(origin/kb/main:tracks/kb/gauge_tt2/GAUGE.md, verdict 1), against core's
nrpic.sf_tt2.poisson_terms (branch core/tt-second-order).

Closed form: every first-order field is a finite sum of exponentials exp(i n.x); a
product of two fields is the double sum over their components; the TT projection per
wave vector uses my own projector (tt2lib).  No FFT of a mesh field enters the closed form.
Fields: two scalar plane waves (E, E', u) and one tensor plane wave (h, h'), random
amplitudes and phases, on an N = 16 mesh, every derivative the first-difference symbol
(as core's tool takes it).  Cases: (A) one scalar wave alone; (B) two scalar waves;
(C) two scalar waves and the tensor wave.  Usage: python3 gauge_check.py OUTDIR"""
import hashlib
import json
import os
import subprocess
import sys
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt2lib as T  # noqa: E402

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
WT = '/data/haiyangw/nrpic/wt/E-stoch-inf'
BR = 'origin/core/tt-second-order'
commit = subprocess.check_output(['git', '-C', WT, 'rev-parse', BR], text=True).strip()
pkg = f'{OUT}/core_pkg'
os.makedirs(pkg, exist_ok=True)
arc = subprocess.check_output(['git', '-C', WT, 'archive', commit, 'python/nrpic'])
subprocess.run(['tar', '-x', '-C', pkg], input=arc, check=True)
src = open(f'{pkg}/python/nrpic/sf_tt2.py', 'rb').read()
sys.path.insert(0, f'{pkg}/python')
from nrpic import sf_tt2  # noqa: E402

N, L = 16, 2 * np.pi
SYM = 'stencil'
G = T.Grid(N, L)
rng = np.random.default_rng(20261202)
a_s, hub = 1.7, 0.95


def qvec(n):
    idx = tuple(int(x) % N for x in n)
    # my Grid holds the half spectrum in z; use the symbol function directly
    h = L / N
    th = 2 * np.pi * np.asarray(n, float) / N
    if SYM == 'continuum':
        return th / h
    q = 2 * (0.75 * np.sin(th) - 0.15 * np.sin(2 * th) + np.sin(3 * th) / 60.0) / h
    q = np.where(np.abs(np.asarray(n)) == N // 2, 0.0, q)
    return q


def wrap(n):
    return tuple(((int(x) + N // 2) % N) - N // 2 for x in n)


def tt_at(n, X):
    """my TT projection of the 3x3 coefficient X at wave vector n."""
    q = qvec(n)
    qq = q @ q
    if qq == 0:
        return np.zeros((3, 3), complex)
    qh = q / np.sqrt(qq)
    P = np.eye(3) - np.outer(qh, qh)
    return P @ X @ P - 0.5 * P * np.trace(P @ X)


def plane(n, amp, phase):
    """real field amp cos(n.x + phase) as exponential components."""
    c = 0.5 * amp * np.exp(1j * phase)
    return [(tuple(n), c), (tuple(-x for x in n), np.conj(c))]


def mesh(comps, shape=()):
    x = np.arange(N) * L / N
    X, Y, Z = np.meshgrid(x, x, x, indexing='ij')
    out = np.zeros(shape + (N, N, N), complex)
    for n, c in comps:
        ph = np.exp(1j * (n[0] * X + n[1] * Y + n[2] * Z))
        out += np.multiply.outer(c, ph) if shape else c * ph
    return out.real


def product(F, Gc, fn):
    """sum over component pairs of fn(nF, cF, nG, cG) at wave vector nF + nG."""
    acc = defaultdict(lambda: np.zeros((3, 3), complex))
    for nf, cf in F:
        for ng, cg in Gc:
            acc[wrap(np.add(nf, ng))] += fn(nf, cf, ng, cg)
    return acc


def S_of(n):
    q = qvec(n)
    return -np.outer(q, q) + np.eye(3) * (q @ q) / 3.0


def case(scalars, tensors):
    E, Ed, U, H, Hd = [], [], [], [], []
    for (n, e, ed, u, ph) in scalars:
        E += plane(n, e, ph); Ed += plane(n, ed, ph); U += plane(n, u, ph + 0.3)
    for (n, hp, hx, hdp, hdx, ph) in tensors:
        q = qvec(n); qh = q / np.linalg.norm(q)
        e1 = np.cross(qh, [0.3, 0.1, 1.0]); e1 /= np.linalg.norm(e1); e2 = np.cross(qh, e1)
        ep = np.outer(e1, e1) - np.outer(e2, e2); ex = np.outer(e1, e2) + np.outer(e2, e1)
        H += [(nn, c * (hp * ep + hx * ex)) for nn, c in plane(n, 1.0, ph)]
        Hd += [(nn, c * (hdp * ep + hdx * ex)) for nn, c in plane(n, 1.0, ph)]
    # first-order exponential components of the code's fields
    Gs = [(n, 2 * S_of(n) * c) for n, c in E] + H                 # gt1
    As = [(n, -S_of(n) * c) for n, c in Ed] + [(n, -0.5 * c) for n, c in Hd]   # At1
    Psi = [(n, 0.5 * c) for n, c in U] + [(n, -(qvec(n) @ qvec(n)) * c / 3.0) for n, c in E]
    # closed form of (G.1), group by group
    groups = {}
    groups['log'] = product(Gs, Gs, lambda n1, c1, n2, c2: -0.5 * (c1 @ c2))
    ss1 = product(Ed, Ed, lambda n1, c1, n2, c2: a_s**2 * c1 * c2 * np.outer(1j * qvec(n1), 1j * qvec(n2)))
    # d_i d_k E d_j d_k E = sum_k (-q1_i q1_k)(-q2_j q2_k) c1 c2 = (q1.q2) q1_i q2_j c1 c2
    ss2 = product(E, E, lambda n1, c1, n2, c2: c1 * c2 * (qvec(n1) @ qvec(n2)) * np.outer(qvec(n1), qvec(n2)))
    groups['ss'] = {k: ss1.get(k, 0) + ss2.get(k, 0) for k in set(ss1) | set(ss2)}
    st1 = product(Psi, H, lambda n1, c1, n2, c2: -2 * c1 * c2)
    st2 = product(Ed, H, lambda n1, c1, n2, c2: -c1 * a_s**2 * 2 * hub * c2)
    st3 = product(Ed, Hd, lambda n1, c1, n2, c2: -c1 * a_s**2 * c2)
    st4 = product(E, H, lambda n1, c1, n2, c2: -(1j * qvec(n1)) @ (1j * qvec(n2)) * c1 * c2)
    keys = set(st1) | set(st2) | set(st3) | set(st4)
    groups['st'] = {k: st1.get(k, 0) + st2.get(k, 0) + st3.get(k, 0) + st4.get(k, 0) for k in keys}
    groups['tt'] = product(H, H, lambda n1, c1, n2, c2: 0.5 * (c1 @ c2))
    mine = {g: {k: tt_at(k, v) for k, v in d.items() if any(k)} for g, d in groups.items()}
    allk = set().union(*[set(d) for d in mine.values()])
    mine['total'] = {k: sum(mine[g].get(k, 0) for g in ('log', 'ss', 'st', 'tt')) for k in allk}
    # core's tool on the mesh fields
    g1 = mesh(Gs, (3, 3)); a1 = mesh(As, (3, 3)); u1 = mesh(U)
    res = sf_tt2.poisson_terms(g1, a1, u1, a_s, hub, L, deriv=SYM)
    proj = sf_tt2.Projector(N, projector=SYM)
    nvec = [tuple(v) for v in proj.nvec]
    index = {v: i for i, v in enumerate(nvec)}
    out = {}
    for g in ('log', 'ss', 'st', 'tt', 'total'):
        Xc = proj.tensor_hat(res[g])
        num = den = 0.0
        worst = 0.0
        for k in allk:
            xm = mine[g].get(k, np.zeros((3, 3)))
            xc = Xc[:, :, index[wrap(k)]]
            num += np.sum(np.abs(xc - xm)**2); den += np.sum(np.abs(xm)**2)
        # everything core returns away from the closed form's wave vectors must vanish
        rest = [i for i, v in enumerate(nvec) if v not in allk]
        stray = float(np.sqrt(np.sum(np.abs(Xc[:, :, rest])**2)))
        out[g] = dict(rel=float(np.sqrt(num / den)) if den > 0 else None,
                      norm_mine=float(np.sqrt(den)), stray=stray, abs_diff=float(np.sqrt(num)))
    tot = out['total']['norm_mine']
    for g in ('log', 'ss', 'st', 'tt', 'total'):
        out[g]['diff_over_total'] = out[g]['abs_diff'] / tot if tot > 0 else None
    # (9.1) with item 1 (form = '91') against (G.1): equal in total?
    r91 = sf_tt2.poisson_terms(g1, a1, u1, a_s, hub, L, deriv=SYM, form='91')
    d91 = proj.tensor_hat(r91['total']) - proj.tensor_hat(res['total'])
    out['form91_vs_G1_total'] = float(np.sqrt(np.sum(np.abs(d91)**2)
                                              / np.sum(np.abs(proj.tensor_hat(res['total']))**2)))

    out['wave_vectors'] = sorted(str(k) for k in allk)
    return out, mine


ph = rng.uniform(0, 2 * np.pi, 4)
s1 = ((1, 2, 0), 1.3e-3, -0.7e-3, 0.4e-3, ph[0])
s2 = ((0, -1, 3), 0.8e-3, 1.1e-3, -0.9e-3, ph[1])
t1 = ((2, -1, 1), 0.6e-3, -0.4e-3, 0.5e-3, 0.2e-3, ph[2])
results = {'core_commit': commit, 'sf_tt2_sha256': hashlib.sha256(src).hexdigest(),
           'a': a_s, 'hub': hub, 'N': N}
results['A_one_scalar_wave'], mA = case([s1], [])
results['B_two_scalar_waves'], mB = case([s1, s2], [])
results['C_two_scalar_one_tensor'], mC = case([s1, s2], [t1])
# continuum symbols for the fields, the closed form and the tool (Leibniz rule exact)
SYM = 'continuum'
results['C_continuum'], _ = case([s1, s2], [t1])
SYM = 'stencil'
for Nn in (32, 64):
    N = Nn; G = T.Grid(N, L)
    r_, _ = case([s1, s2], [t1])
    results[f'C_N{Nn}'] = {k: r_[k] for k in ('total', 'tt', 'form91_vs_G1_total')}
N = 16
json.dump(results, open(f'{OUT}/gauge_check.json', 'w'), indent=1)
print(json.dumps(results, indent=1))

sys.path.insert(0, f'{WT}/python')
from nrpic import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
figstyle.use_style()
fig, ax = plt.subplots(figsize=(7.5, 3.2))
labs, vals, cols = [], [], []
for cn, key in (('A', 'A_one_scalar_wave'), ('B', 'B_two_scalar_waves'), ('C', 'C_two_scalar_one_tensor')):
    for g in ('log', 'ss', 'st', 'tt', 'total'):
        r = results[key][g]
        labs.append(f'{cn} {g}'); vals.append(max(r['diff_over_total'], 1e-18)); cols.append('C0')
        labs.append(f'{cn} {g} stray'); vals.append(max(r['stray'] / max(results[key]['total']['norm_mine'], 1e-300), 1e-18)); cols.append('C7')
ax.bar(range(len(vals)), vals, color=cols)
ax.set_yscale('log'); ax.set_xticks(range(len(vals))); ax.set_xticklabels(labs, rotation=75, fontsize=6)
for key, lab in (('C_continuum', 'C cont'), ('C_N32', 'C N=32'), ('C_N64', 'C N=64')):
    labs.append(lab + ' total'); vals.append(max(results[key]['total']['diff_over_total'], 1e-18)); cols.append('C0')
for key, lab in (('B_two_scalar_waves', 'B N=16'), ('C_two_scalar_one_tensor', 'C N=16'),
                 ('C_N32', 'C N=32'), ('C_N64', 'C N=64'), ('C_continuum', 'C cont')):
    labs.append(lab + ' (9.1) vs (G.1)'); vals.append(max(results[key]['form91_vs_G1_total'], 1e-18)); cols.append('C3')
ax.set_ylabel('|difference| / |closed-form total|')
ax.set_title('closed form of (G.1) on plane waves vs sf_tt2.poisson_terms', fontsize=8)
figstyle.save(fig, f'{OUT}/fig_gauge_check')
