"""Two readings for the claims list (tt2/check item 7):
(1) the map to the Poisson gauge on run data: core's sf_tt2.poisson_terms in the two forms
    (G.1) and (9.1)+item 1 on the odd parts of the last dump of SR32, US32 and UT32; size of
    the gauge terms against the even TT field, and the lattice form ambiguity, per set;
(2) power per shell |n|^2 = 1, 2 of the even TT field of UT32 over that of US32 at the same
    time (same scalar modes and seed: checked by the odd phi).
Usage: python3 extras.py OUTDIR"""
import glob
import json
import os
import subprocess
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt2lib as T  # noqa: E402

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
WT = '/data/haiyangw/nrpic/wt/E-stoch-inf'
commit = subprocess.check_output(['git', '-C', WT, 'rev-parse', 'origin/core/tt-second-order'], text=True).strip()
pkg = f'{OUT}/core_pkg'
os.makedirs(pkg, exist_ok=True)
subprocess.run(['tar', '-x', '-C', pkg], input=subprocess.check_output(
    ['git', '-C', WT, 'archive', commit, 'python/nrpic']), check=True)
sys.path.insert(0, f'{pkg}/python')
from nrpic import sf_tt2  # noqa: E402

S = '/data/haiyangw/nrpic/scratch/core'
RUNS = {'sr32': (f'{S}/core-20261202-125400-767e4c2/SR32P', f'{S}/core-20261202-125400-767e4c2/SR32M', 'sr'),
        'us32': (f'{S}/core-20261202-125400-767e4c2/US32P', f'{S}/core-20261202-125400-767e4c2/US32M', 'usr'),
        'ut32': (f'{S}/core-20261202-135213-51a76ea/UT32P', f'{S}/core-20261202-135213-51a76ea/UT32M', 'usrt')}
GN = ['g' + a + b for a, b in ('xx', 'xy', 'xz', 'yy', 'yz', 'zz')]
AN = ['A' + a + b for a, b in ('xx', 'xy', 'xz', 'yy', 'yz', 'zz')]
res = {'core_commit': commit}


def pair(tag, idx):
    p, m, base = RUNS[tag]
    fp = sorted(glob.glob(f'{p}/{base}.sf.*.dump'))[idx]
    fm = sorted(glob.glob(f'{m}/{base}.sf.*.dump'))[idx]
    t, _, dp = T.read_dump(fp)
    t2, _, dm = T.read_dump(fm)
    assert abs(t - t2) < 1e-12
    return t, dp, dm


for tag in ('sr32', 'us32', 'ut32'):
    # the dump at t = 5.89 (index 24) for all three
    t, dp, dm = pair(tag, 24)
    ev = {k: 0.5 * (dp[k] + dm[k]) for k in dp}
    od = {k: 0.5 * (dp[k] - dm[k]) for k in dp}
    chib = ev['chi'].mean(); Kb = ev['K'].mean()
    g1 = T.sym_from6([od[n] for n in GN]); a1 = T.sym_from6([od[n] for n in AN])
    u1 = od['chi'] / chib
    N = g1.shape[-1]
    proj = sf_tt2.Projector(N)
    n2 = proj.n2
    X = proj.coefficients(T.sym_from6([ev[n] for n in GN]))
    out = {}
    pt = sf_tt2.poisson_terms(g1, a1, u1, chib**-0.5, -Kb / 3.0, 2 * np.pi)
    p91 = sf_tt2.poisson_terms(g1, a1, u1, chib**-0.5, -Kb / 3.0, 2 * np.pi, form='91')
    for sname, sel in (('Q4', (n2 > 0) & (n2 <= 16)), ('Q8', (n2 > 16) & (n2 <= 64))):
        nx = np.sqrt(np.sum(np.abs(X[:, sel])**2))
        out[sname] = dict(gauge_total_over_X=float(np.sqrt(np.sum(np.abs(pt['total'][:, sel])**2)) / nx),
                          form_G1_minus_91_over_X=float(np.sqrt(np.sum(np.abs(pt['total'][:, sel] - p91['total'][:, sel])**2)) / nx),
                          groups_over_X={g: float(np.sqrt(np.sum(np.abs(pt[g][:, sel])**2)) / nx)
                                         for g in ('log', 'ss', 'st', 'tt')},
                          X_rms_per_mode=float(np.sqrt(np.mean(np.abs(X[:, sel])**2) * 2)))
    shells = {}
    for s2 in (1, 2, 3, 4):
        sel = n2 == s2
        shells[s2] = float(np.mean(np.sum(np.abs(X[:, sel])**2, axis=0)))
    out['shell_power'] = shells
    out['t'] = t
    out['odd_phi_rms'] = float(np.std(od['phi']))
    res[tag] = out
# same scalar realisation? compare odd phi of US32 and UT32 at t = 5.89
_, up, um = pair('us32', 24)
_, tp, tm = pair('ut32', 24)
dphi = 0.5 * (up['phi'] - um['phi']) - 0.5 * (tp['phi'] - tm['phi'])
res['us_vs_ut_odd_phi_reldiff'] = float(np.std(dphi) / np.std(0.5 * (up['phi'] - um['phi'])))
res['ut_over_us_shell_power'] = {s: res['ut32']['shell_power'][s] / res['us32']['shell_power'][s] for s in (1, 2, 3, 4)}
json.dump(res, open(f'{OUT}/extras.json', 'w'), indent=1)
print(json.dumps(res, indent=1))

sys.path.insert(0, f'{WT}/python')
from nrpic import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
figstyle.use_style()
fig, axs = plt.subplots(1, 2, figsize=(9.0, 3.2))
labs, v1, v2 = [], [], []
for tag in ('sr32', 'us32', 'ut32'):
    for s in ('Q4', 'Q8'):
        labs.append(f'{tag} {s}'); v1.append(res[tag][s]['gauge_total_over_X']); v2.append(res[tag][s]['form_G1_minus_91_over_X'])
x = np.arange(len(labs))
axs[0].bar(x - 0.2, v1, 0.4, label='Poisson-gauge terms (G.1) / X'); axs[0].bar(x + 0.2, v2, 0.4, label='(G.1) - (9.1) / X')
axs[0].set_yscale('log'); axs[0].set_xticks(x); axs[0].set_xticklabels(labs, rotation=45, fontsize=7); axs[0].legend(fontsize=6)
axs[0].set_title('gauge map on the dumps at t = 5.89 (core tool, two forms)', fontsize=8)
axs[1].bar([1, 2, 3, 4], [res['ut_over_us_shell_power'][s] for s in (1, 2, 3, 4)])
axs[1].set_xlabel('|n|^2'); axs[1].set_ylabel('power UT32 / US32')
axs[1].set_title('even TT power per shell, both sectors over scalar alone, t = 5.89', fontsize=8)
fig.tight_layout()
figstyle.save(fig, f'{OUT}/fig_extras')
