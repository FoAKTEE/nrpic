"""Figures and summary table of tt2/check from the battery outputs (json, npz).
Usage: python3 summarize.py OUTDIR --r5 DIR [--r6 DIR] [--r2 DIR]"""
import argparse
import glob
import json
import os
import sys

import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument('out')
ap.add_argument('--r5', required=True)
ap.add_argument('--r6', default='')
ap.add_argument('--r2', default='')
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
sys.path.insert(0, '/data/haiyangw/nrpic/wt/E-stoch-inf/python')
from nrpic import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
figstyle.use_style()


def load(d, tag):
    f = f'{d}/{tag}.json'
    return json.load(open(f)) if os.path.exists(f) else None


def series(r, sname, key, sub='d'):
    t, v = [], []
    for row in r['rows']:
        if key in row[sname]:
            t.append(row['t']); v.append(row[sname][key][sub] if sub else row[sname][key])
    return np.array(t), np.array(v)


R = {tag: load(a.r5, tag) for tag in ('sr32', 'us32', 'sr64', 'us64', 'ut32', 'sr32_seed2', 'us32x2',
                                       'sr32_nsub4', 'sr32_lagr', 'sr32_herm', 'ut32_herm',
                                       'sr32_every2', 'us32_every2', 'ut32_every2')}
summary = {}

# ---- figure 1: the main comparison, per pair
pairs = ['sr32', 'us32', 'sr64', 'us64', 'sr32_seed2', 'ut32']
fig, axs = plt.subplots(2, 3, figsize=(10.5, 5.6), sharex=False)
for ax, tag in zip(axs.ravel(), pairs):
    r = R[tag]
    if r is None:
        ax.set_visible(False); continue
    for sname, col in (('Q4', 'C0'), ('Q8', 'C1')):
        t, d = series(r, sname, 'full_from1')
        ax.semilogy(t, d, '-', color=col, label=f'{sname} own route')
        t, d0 = series(r, sname, 'full')
        ax.semilogy(t, d0, ':', color=col, lw=0.8)
    t, dm = series(r, 'Q4', 'matter_only_from1')
    ax.semilogy(t, dm, '--', color='C3', label='Q4 matter term alone')
    t, dn = series(r, 'Q4', 'no_matter_from1')
    ax.semilogy(t, dn, '-.', color='C2', label='Q4 matter term dropped')
    t, ds = series(r, 'Q4', 'single_run', 'd')
    ax.semilogy(t, ds, '-', color='C7', lw=0.8, label='Q4 + run alone')
    ax.set_title(f'{tag} (N = {r["N"]})', fontsize=8)
    ax.set_xlabel('t [1/H*]'); ax.set_ylabel('d (relative difference)')
    ax.set_ylim(1e-5, 1e3)
    summary[tag] = {}
    for sname in ('Q4', 'Q8'):
        t, d = series(r, sname, 'full_from1')
        late = t >= 1.0
        summary[tag][sname] = dict(d_from1_max_t_ge1=float(d[late].max()) if late.any() else None,
                                   d_from1_end=float(d[-1]), d_from0_end=float(series(r, sname, 'full')[1][-1]),
                                   rho_end=r['rows'][-1][sname]['full_from1']['rho'],
                                   ratio_end=r['rows'][-1][sname]['full_from1']['ratio'])
    summary[tag]['Q4']['matter_only_end'] = float(dm[-1])
    summary[tag]['Q4']['no_matter_end'] = float(dn[-1])
    summary[tag]['Q4']['geo_share_end'] = r['rows'][-1]['Q4']['geo_share']
    summary[tag]['Q4']['single_run_end'] = float(ds[-1])
    summary[tag]['Q8_single_run_end'] = r['rows'][-1]['Q8']['single_run']['d']
    summary[tag]['term_share_end'] = r['rows'][-1]['Q4']['term_share']
axs[0, 0].legend(fontsize=6, loc='upper right')
fig.suptitle('own route (odd part -> source -> integrate) against the even part; dotted: integrated from t = 0', fontsize=8)
fig.tight_layout()
figstyle.save(fig, f'{a.out}/fig_pairs')

# ---- figure 2: sensitivity (cadence, scheme, step)
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.2))
for ax, (base, variants) in zip(axs, (('sr32', ['sr32', 'sr32_every2', 'sr32_herm', 'sr32_lagr', 'sr32_nsub4']),
                                      ('us32', ['us32', 'us32_every2']),
                                      ('ut32', ['ut32', 'ut32_every2', 'ut32_herm']))):
    for v, ls in zip(variants, ['-', '--', '-.', ':', (0, (1, 3))]):
        r = R.get(v)
        if r is None:
            continue
        key = 'full_from1' if 'full_from1' in r['rows'][-1]['Q4'] else 'full'
        t, d = series(r, 'Q4', key)
        ax.semilogy(t, d, linestyle=ls, label=v)
    ax.set_title(f'{base}: Q4, sensitivity', fontsize=8); ax.set_xlabel('t'); ax.set_ylabel('d')
    ax.legend(fontsize=6)
fig.tight_layout()
figstyle.save(fig, f'{a.out}/fig_sensitivity')
summary['sensitivity'] = {}
for v in ('sr32', 'sr32_every2', 'sr32_herm', 'sr32_lagr', 'sr32_nsub4', 'us32', 'us32_every2', 'ut32',
          'ut32_every2', 'ut32_herm'):
    r = R.get(v)
    if r is None:
        continue
    key = 'full_from1' if 'full_from1' in r['rows'][-1]['Q4'] else 'full'
    summary['sensitivity'][v] = {s: r['rows'][-1][s][key]['d'] for s in ('Q4', 'Q8')}
    summary['sensitivity'][v]['t_end'] = r['rows'][-1]['t']
# the same comparison time for the cadence test: t of the last every2 row
for base in ('sr32', 'us32', 'ut32'):
    r1, r2 = R.get(base), R.get(base + '_every2')
    if r1 and r2:
        t2 = r2['rows'][-1]['t']
        row1 = min(r1['rows'], key=lambda x: abs(x['t'] - t2))
        summary['sensitivity'][base + '_cadence_ratio_Q4'] = r2['rows'][-1]['Q4']['full_from1']['d'] / row1['Q4']['full_from1']['d']

# ---- figure 3: per wave vector, measured against predicted (npz)
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.4))
for ax, tag in zip(axs, ('sr32', 'us32', 'ut32')):
    f = f'{a.r5}/{tag}.npz'
    if not os.path.exists(f):
        ax.set_visible(False); continue
    z = np.load(f)
    k = -1
    meas, pred, nsq = z['meas'][k], z['full'][k], z['nsq']
    for sel, col, lab in ((nsq <= 16, 'C0', '|n|^2 <= 16'), ((nsq > 16) & (nsq <= 64), 'C1', '16 < |n|^2 <= 64')):
        x = np.concatenate([pred[:, :, sel].real.ravel(), pred[:, :, sel].imag.ravel()])
        y = np.concatenate([meas[:, :, sel].real.ravel(), meas[:, :, sel].imag.ravel()])
        sc = np.abs(y).max()
        ax.plot(x / sc, (y - x) / sc, '.', ms=1.5, color=col, label=lab)
    ax.set_title(f'{tag}, t = {z["t"][k]:.2f} (from t = 0): measured - predicted', fontsize=7)
    ax.set_xlabel('predicted / max|measured|'); ax.set_ylabel('(measured - predicted) / max|measured|')
    ax.legend(fontsize=6, markerscale=4)
fig.tight_layout()
figstyle.save(fig, f'{a.out}/fig_scatter')

# ---- figure 4: the leak (single run), amplitude scaling, leak equation
fig, axs = plt.subplots(1, 3, figsize=(10.5, 3.2))
for tag, col in (('sr32', 'C0'), ('us32', 'C1'), ('sr64', 'C2')):
    r = R.get(tag)
    if r is None:
        continue
    for sname, ls in (('Q4', '-'), ('Q8', '--')):
        t = np.array([row['t'] for row in r['rows']])
        lr = np.array([row[sname]['leak_rms'] / row[sname]['even_rms'] for row in r['rows']])
        axs[0].semilogy(t, lr, ls, color=col, label=f'{tag} {sname}')
axs[0].set_title('first-order leak / even field (rms)', fontsize=8); axs[0].set_xlabel('t'); axs[0].legend(fontsize=6)
r = R.get('us32')
if r and 'amplitude' in r:
    t = [x['t'] for x in r['amplitude']]
    for sname, col in (('Q4', 'C0'), ('Q8', 'C1')):
        axs[1].plot(t, [x[sname]['even'] for x in r['amplitude']], 'o-', color=col, label=f'even, {sname}')
        axs[1].plot(t, [x[sname]['odd'] for x in r['amplitude']], 's--', color=col, label=f'odd, {sname}')
    axs[1].axhline(4, color='k', lw=0.5); axs[1].axhline(2, color='k', lw=0.5)
    axs[1].set_title('scale-2 pair over scale-1 pair (US32)', fontsize=8); axs[1].set_xlabel('t'); axs[1].legend(fontsize=6)
    summary['amplitude'] = r['amplitude']
if a.r6:
    for tag, col in (('sr32', 'C0'), ('us32', 'C1'), ('sr64', 'C2')):
        r = load(a.r6, tag + '_leak')
        if r is None:
            continue
        for sname, ls in (('Q4', '-'), ('Q8', '--')):
            t, d = series(r, sname, 'leak1_pred')
            axs[2].semilogy(t, d, ls, color=col, label=f'{tag} {sname}')
        summary.setdefault('leak1', {})[tag] = {s: [(row['t'], row[s]['leak1_pred']['d'], row[s]['leak1_pred']['rho'])
                                                    for row in r['rows']] for s in ('Q4', 'Q8')}
    axs[2].set_title('own leak equation (4.1) from odd u vs P[odd g]', fontsize=8)
    axs[2].set_xlabel('t'); axs[2].set_ylabel('d'); axs[2].legend(fontsize=6)
fig.tight_layout()
figstyle.save(fig, f'{a.out}/fig_leak')

# ---- figure 5: single geometric terms flipped (end of run, from dump 1)
fig, axs = plt.subplots(1, 2, figsize=(10.0, 3.2))
for ax, tag in zip(axs, ('us32', 'ut32')):
    r = R.get(tag)
    if r is None:
        continue
    row = r['rows'][-1]['Q4']
    names = [f'Q{i}' for i in range(1, 13)]
    v = [row[f'flip_{n}_from1']['d'] for n in names]
    ax.bar(range(12), v, color='C3', label='term flipped')
    ax.axhline(row['full_from1']['d'], color='C0', label='own route, all terms')
    ax.axhline(3 * row['full_from1']['d'], color='C0', ls='--', lw=0.8, label='3 x own route')
    ax.set_yscale('log'); ax.set_xticks(range(12)); ax.set_xticklabels(names, fontsize=7)
    ax.set_title(f'{tag}, Q4 at t = {r["rows"][-1]["t"]:.2f}: one geometric term with flipped sign', fontsize=8)
    ax.set_ylabel('d'); ax.legend(fontsize=6)
    summary.setdefault('flips', {})[tag] = dict(zip(names, v), own=row['full_from1']['d'])
fig.tight_layout()
figstyle.save(fig, f'{a.out}/fig_flips')

# ---- figure 6: increments per dump interval where they stand above rounding
fig, ax = plt.subplots(figsize=(6.0, 3.2))
for tag, col in (('sr32', 'C0'), ('us32', 'C1'), ('ut32', 'C2'), ('sr64', 'C4')):
    r = R.get(tag)
    if r is None:
        continue
    t = np.array([row['t'] for row in r['rows']])
    d = np.array([row['Q4']['increment']['d'] for row in r['rows']])
    ok = np.array([row['Q4']['increment_rms_over_rounding'] >= 30 for row in r['rows']])
    ax.semilogy(t[ok], d[ok], 'o-', color=col, ms=3, label=f'{tag} (increment >= 30 x rounding)')
    ax.semilogy(t[~ok], d[~ok], 'x', color=col, ms=3)
    summary.setdefault('increments', {})[tag] = [(float(a_), float(b_), bool(c_)) for a_, b_, c_ in zip(t, d, ok)]
ax.set_xlabel('t'); ax.set_ylabel('d of the increment over one dump interval (Q4)')
ax.set_title('per-interval increments, restarted from the measured even state', fontsize=8)
ax.legend(fontsize=6)
fig.tight_layout()
figstyle.save(fig, f'{a.out}/fig_increments')

json.dump(summary, open(f'{a.out}/summary.json', 'w'), indent=1)
print(json.dumps({k: v for k, v in summary.items() if k not in ('amplitude', 'leak1', 'increments')}, indent=1))
