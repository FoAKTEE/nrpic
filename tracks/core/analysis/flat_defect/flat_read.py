#!/usr/bin/env python3
"""Reading of the flat-potential defect runs (core batch 64, journal FD-0 to FD-9).

For every case directory <run>/<tag>_<case>/ with an f8.sf.hst, the homogeneous momentum <Pi>
(box mean) and Pi_b (lockstep) are compared step by step with one step of the free decay of the
same integrator: d_t Pi = alpha K Pi with V' = 0, so the RK4 amplification R(z) = 1 + z + z^2/2 +
z^3/6 + z^4/24, z = alpha K dt (K, alpha from the same row; Pi_b uses K = -3 H, H from its own
Friedmann value, equal to <K>/-3 here to 1e-12). The residual r_n = Pi_{n+1} - R(z_n) Pi_n is
what the potential's slope (or anything else) added in step n.

usage: flat_read.py <outdir> <run dir>... [--label <run dir>=<label>]...
Writes <outdir>/flat_read.json and <outdir>/fig_flat_defect.png (.pdf).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / 'python'))
try:
    from nrpic import figstyle  # noqa: E402
    figstyle.use_style()
except Exception:  # figure style is cosmetic
    figstyle = None
import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402


def read_hst(path):
    cols = {}
    rows = []
    for line in Path(path).read_text().splitlines():
        if line.startswith('#'):
            if '[1]=' in line:
                for tok in line[1:].split():
                    if '=' in tok and tok.startswith('['):
                        k, v = tok.split('=', 1)
                        cols[v] = int(k.strip('[]')) - 1
            continue
        p = line.split()
        if p:
            rows.append([float(x) for x in p])
    n = min(len(r) for r in rows) if rows else 0
    return cols, np.array([r[:n] for r in rows]) if rows else np.zeros((0, 0))


def residual(t, pi, kk, al):
    dt = np.diff(t)
    z = 0.5 * (al[:-1] + al[1:]) * 0.5 * (kk[:-1] + kk[1:]) * dt
    amp = 1 + z + z**2 / 2 + z**3 / 6 + z**4 / 24
    return pi[1:] - amp * pi[:-1]


def case_summary(d):
    out = {'dir': str(d)}
    log = (d / 'athena.log').read_text(errors='replace') if (d / 'athena.log').exists() else ''
    out['segfault'] = ('SIGSEGV' in log) or ('Segmentation fault' in log)
    out['guard_stop'] = ('not finite' in log.lower()) and ('z4c_guard' in log or 'guard' in log.lower())
    bt = [ln for ln in log.splitlines() if ln.startswith('#') and ' in ' in ln]
    out['backtrace'] = bt[:12]
    hst = d / 'f8.sf.hst'
    if not hst.exists():
        out['error'] = 'no history'
        return out, None
    cols, a = read_hst(hst)
    t = a[:, cols['time']]
    fin = np.all(np.isfinite(a), axis=1)
    out['t_last'] = float(t[-1])
    out['t_last_finite'] = float(t[fin][-1]) if fin.any() else None
    out['nonfinite_rows'] = int((~fin).sum())
    res = {}
    series = {'t': t}
    for name, key in (('box', '<Pi>'), ('lockstep', 'Pi_b')):
        if key not in cols:
            continue
        pi = a[:, cols[key]]
        kk = a[:, cols['<K>']]
        al = a[:, cols['<alpha>']] if '<alpha>' in cols else np.ones_like(t)
        good = fin.copy()
        idx = np.where(good)[0]
        idx = idx[idx == np.arange(len(idx))]  # the leading finite rows
        tt, pp, kv, av = t[idx], pi[idx], kk[idx], al[idx]
        r = residual(tt, pp, kv, av)
        free = pp[0] * np.exp(np.cumsum(np.concatenate([[0.0], 0.5 * (av[:-1] + av[1:]) * 0.5 * (kv[:-1] + kv[1:]) * np.diff(tt)])))
        sign_change = np.where(np.sign(pp[1:]) != np.sign(pp[:-1]))[0]
        res[name] = {
            'pi0': float(pp[0]),
            'rms_residual': float(np.sqrt(np.mean(r**2))) if len(r) else None,
            'max_residual': float(np.max(np.abs(r))) if len(r) else None,
            'residual_sign_flips': int(np.sum(np.sign(r[1:]) != np.sign(r[:-1]))) if len(r) > 1 else 0,
            'first_sign_change_t': float(tt[sign_change[0] + 1]) if len(sign_change) else None,
            'pi_end_over_free': float(pp[-1] / free[-1]),
            't_end': float(tt[-1]),
            'n_steps': int(len(r)),
        }
        series[name] = (tt, pp, free, r)
    out['pi'] = res
    if '[19]=phi_b' in ' '.join(f'[{v+1}]={k}' for k, v in cols.items()) or 'phi_b' in cols:
        out['phi_b_end'] = float(a[fin][-1, cols['phi_b']]) if fin.any() else None
    if 'rms(phi-<phi>)' in cols:
        out['rms_phi_end'] = float(a[-1, cols['rms(phi-<phi>)']])
    return out, series


def main():
    outdir = Path(sys.argv[1])
    outdir.mkdir(parents=True, exist_ok=True)
    runs = [Path(x) for x in sys.argv[2:] if not x.startswith('--')]
    result = {}
    allser = {}
    for run in runs:
        for d in sorted(run.iterdir()):
            if not d.is_dir() or d.name == 'tables':
                continue
            s, ser = case_summary(d)
            key = f'{run.name}/{d.name}'
            result[key] = s
            if ser is not None:
                allser[key] = ser
    (outdir / 'flat_read.json').write_text(json.dumps(result, indent=1))
    for k, v in result.items():
        p = v.get('pi', {})
        b = p.get('box', {})
        l = p.get('lockstep', {})
        print(f"{k:55s} t_last {v.get('t_last')}  segv {v.get('segfault')}  "
              f"box rms {b.get('rms_residual')} max {b.get('max_residual')} flip {b.get('first_sign_change_t')} end/free {b.get('pi_end_over_free')}  "
              f"lock rms {l.get('rms_residual')}")

    fig, ax = plt.subplots(1, 2, figsize=(10, 3.8))
    for k, ser in allser.items():
        if 'box' not in ser:
            continue
        tt, pp, free, r = ser['box']
        lab = k.split('/')[-1]
        if np.max(np.abs(pp / abs(free[0]))) < 10:   # blown-up runs (kicks on) only in panel (b)
            ax[0].plot(tt, pp / abs(free[0]), lw=1.2, label=lab)
        ax[1].semilogy(tt[1:], np.maximum(np.abs(r), 1e-30), lw=1.0, label=lab)
    tt = np.linspace(0, 1, 200)
    ax[0].plot(tt, -np.exp(-3 * tt), 'k:', lw=1.5, label='free decay')
    ax[0].axhline(0, color='0.6', lw=0.6)
    ax[0].set_xlabel('t (1/H*)')
    ax[0].set_ylabel(r'$\langle\Pi\rangle/|\Pi_0|$')
    ax[0].set_title('(a) homogeneous momentum')
    ax[1].set_xlabel('t (1/H*)')
    ax[1].set_ylabel(r'$|r_n|$ per step (code units)')
    ax[1].set_title('(b) step residual against the free decay')
    ax[1].legend(fontsize=6, ncol=2)
    ax[0].legend(fontsize=6, ncol=2)
    fig.tight_layout()
    fig.savefig(outdir / 'fig_flat_defect.png', dpi=150)
    fig.savefig(outdir / 'fig_flat_defect.pdf')


if __name__ == '__main__':
    main()
