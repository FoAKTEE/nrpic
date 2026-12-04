#!/usr/bin/env python3
"""Reading of F4-K (core batch 64): <|M|/[M]> and <|H|/[H]> of Track E's box S (32^3) with the consistent kick
off and on (f4.sf.con.hst columns 7 and 4), and the off run against E's release run row by row.
usage: f4k_read.py <outdir> <OFF run dir> <ON run dir> <E's v12 case dir>"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'python'))
from nrpic import figstyle  # noqa: E402
figstyle.use_style()
import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402

out, off, on, ref = (Path(x) for x in sys.argv[1:5])
out.mkdir(parents=True, exist_ok=True)
load = lambda d: np.loadtxt(d / 'f4.sf.con.hst', comments='#')
a_off, a_on, a_ref = load(off), load(on), load(ref)
n = min(len(a_off), len(a_ref))
same_rows = int(np.sum(np.all(a_off[:n] == a_ref[:n], axis=1)))
res = {'rows_off': len(a_off), 'rows_ref_compared': n, 'rows_identical_off_vs_v12': same_rows,
       'max_absdiff_off_vs_v12': float(np.max(np.abs(a_off[:n] - a_ref[:n])))}
for lab, a in (('off', a_off), ('on', a_on)):
    t = a[:, 0]
    for tt in (1.0, 2.0, 3.0):
        i = int(np.argmin(np.abs(t - tt)))
        res[f'{lab}_t{tt:g}'] = {'t': float(t[i]), 'M_rel': float(a[i, 6]), 'H_rel': float(a[i, 3]),
                                'rmsM': float(a[i, 14])}
    res[f'{lab}_max_M_rel'] = float(np.max(a[:, 6]))
for tt in (1.0, 2.0, 3.0):
    res[f'ratio_off_over_on_M_t{tt:g}'] = res[f'off_t{tt:g}']['M_rel'] / res[f'on_t{tt:g}']['M_rel']
fig, ax = plt.subplots(1, 2, figsize=(9, 3.5))
for lab, a, st in (('option absent', a_off, '-'), ('noise_kick_consistent', a_on, '--')):
    ax[0].semilogy(a[:, 0], a[:, 6], st, label=lab)
    ax[1].semilogy(a[:, 0], a[:, 3], st, label=lab)
ax[0].set_xlabel('t'); ax[0].set_ylabel(r'$\langle|M|/[M]\rangle$'); ax[0].set_title('(a) momentum constraint')
ax[1].set_xlabel('t'); ax[1].set_ylabel(r'$\langle|H|/[H]\rangle$'); ax[1].set_title('(b) Hamiltonian constraint')
ax[0].legend(fontsize=7)
fig.tight_layout()
fig.savefig(out / 'fig_f4k.png', dpi=150)
(out / 'f4k_read.json').write_text(json.dumps(res, indent=1))
print(json.dumps(res, indent=1))
