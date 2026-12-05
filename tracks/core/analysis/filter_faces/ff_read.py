#!/usr/bin/env python3
"""Reading of FF (core batch 64): relative difference of the filtered and the unfiltered proper-volume
integral of E (dep.nrpic.hst columns 24 and 9) per cycle, one level (U) against two static levels (S).
usage: ff_read.py <outdir> <run dir of run_ff.sh>"""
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

out, run = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
res = {}
fig, ax = plt.subplots(figsize=(4.6, 3.4))
for c, mk in (('U', 'o'), ('S', 's')):
    a = np.loadtxt(run / c / 'dep.nrpic.hst', comments='#')
    rel = (a[:, 23] - a[:, 8]) / a[:, 8]
    res[c] = {'cycle': a[:, 1].tolist(), 'rel_filtered_minus_unfiltered': rel.tolist(),
              'max_abs': float(np.max(np.abs(rel)))}
    ax.semilogy(a[:, 1], np.abs(rel), marker=mk, label={'U': 'one level', 'S': 'two static levels'}[c])
ax.set_xlabel('cycle')
ax.set_ylabel(r'$|\int E_{\rm filt} - \int E|/\int E$')
ax.set_title('source filter (2 binomial + compensation), flat space')
ax.legend()
fig.tight_layout()
fig.savefig(out / 'fig_filter_faces.png', dpi=150)
(out / 'ff_read.json').write_text(json.dumps(res, indent=1))
print({k: v['max_abs'] for k, v in res.items()})
