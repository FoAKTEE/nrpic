#!/usr/bin/env python3
"""FD-9 reading: per deck, max over rows of |Pi_b(release) - Pi_b(no contraction)| / max|Pi_b| and the same for
<Pi> (f*.sf.hst), plus the deck's Pi_b range. usage: fd9_read.py <outdir> <release run dir> <nofma run dir>"""
import json, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'python'))
from nrpic import figstyle  # noqa: E402
figstyle.use_style()
import matplotlib; matplotlib.use('Agg')  # noqa: E401,E702
import matplotlib.pyplot as plt  # noqa: E402

def cols(path):
    for line in open(path):
        if line.startswith('#') and '[1]=' in line:
            return {tok.split('=', 1)[1]: int(tok.split('=', 1)[0].strip('[]')) - 1
                    for tok in line[1:].split() if tok.startswith('[') and '=' in tok}

out, rel, nof = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
out.mkdir(parents=True, exist_ok=True)
res = {}
fig, ax = plt.subplots(figsize=(5.2, 3.6))
for name in ('usr32', 'sr32', 'f11', 'f4R'):
    fa = sorted((rel / f'v12_{name}').glob('*.sf.hst'))
    fb = sorted((nof / f'nofma_{name}').glob('*.sf.hst'))
    if not fa or not fb:
        res[name] = 'missing'; continue
    c = cols(fa[0]); a = np.loadtxt(fa[0], comments='#'); b = np.loadtxt(fb[0], comments='#')
    n = min(len(a), len(b))
    r = {}
    for key in ('Pi_b', '<Pi>'):
        x, y = a[:n, c[key]], b[:n, c[key]]
        d = np.abs(x - y) / np.max(np.abs(x))
        r[key] = {'max_rel_diff': float(np.max(d)), 'min_abs': float(np.min(np.abs(x))),
                  'max_abs': float(np.max(np.abs(x))), 't_end': float(a[n - 1, c['time']])}
        if key == 'Pi_b':
            ax.semilogy(a[:n, c['time']], np.maximum(d, 1e-20), label=name)
    res[name] = r
ax.set_xlabel('t'); ax.set_ylabel(r'$|\Pi_b^{\rm release}-\Pi_b^{\rm no\,fma}|/\max|\Pi_b|$')
ax.set_title('FD-9: contraction of dV/dphi in Track E decks'); ax.legend(fontsize=7)
fig.tight_layout(); fig.savefig(out / 'fig_fd9.png', dpi=150)
(out / 'fd9_read.json').write_text(json.dumps(res, indent=1)); print(json.dumps(res, indent=1))
