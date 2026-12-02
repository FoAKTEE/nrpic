"""Unit tests of the own tools (tt2/check): reader against the history file, stencil
symbols against the stencil coefficients, projector identities and a planted TT field,
and the algebra test of DERIVATION.md section 6 (quadratic source against the even part
of a port of the code's full At right-hand side).  Usage: python3 t_unit.py OUTDIR"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tt2lib as T  # noqa: E402

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
RUN = '/data/haiyangw/nrpic/scratch/core/core-20261202-125400-767e4c2/SR32P'
res = {}

# U1 reader against the history (box means written by another code path)
t, cyc, d = T.read_dump(f'{RUN}/sr.sf.00002.dump')
hst = np.loadtxt(f'{RUN}/sr.sf.hst')
row = hst[np.argmin(np.abs(hst[:, 0] - t))]
res['U1_names'] = list(d.keys())
res['U1_time_cycle'] = [t, cyc, float(row[0]), int(row[1])]
dev = {nm: abs(d[nm].mean() - row[col]) / abs(row[col]) for nm, col in
       (('phi', 2), ('Pi', 3), ('K', 4), ('chi', 5))}
res['U1_mean_reldev'] = dev
# the hst rms of phi about its mean, column 8
res['U1_rms_phi'] = [float(d['phi'].std()), float(row[7])]
ok1 = max(dev.values()) < 1e-12 and abs(d['phi'].std() / row[7] - 1) < 1e-10

# U2 symbols against the stencils applied in real space
N = 32
G = T.Grid(N)
rng = np.random.default_rng(1)
x = rng.standard_normal((N, N, N))
h = 2 * np.pi / N
c1 = {1: 0.75, 2: -0.15, 3: 1 / 60}
c2 = {0: -49 / 18, 1: 1.5, 2: -0.15, 3: 1 / 90}
def Dx_real(f, ax):
    return sum(c * (np.roll(f, -s, ax) - np.roll(f, s, ax)) for s, c in c1.items()) / h
def Dxx_real(f, ax):
    return (c2[0] * f + sum(c * (np.roll(f, -s, ax) + np.roll(f, s, ax))
                             for s, c in c2.items() if s > 0)) / h**2
xh = G.fft(x)
e2 = []
for a in range(3):
    e2.append(np.abs(G.D(a, xh) - Dx_real(x, a)).max() / np.abs(Dx_real(x, a)).max())
    e2.append(np.abs(G.DD(a, a, xh) - Dxx_real(x, a)).max() / np.abs(Dxx_real(x, a)).max())
for a, b in ((0, 1), (0, 2), (1, 2)):
    ref = Dx_real(Dx_real(x, a), b)
    e2.append(np.abs(G.DD(a, b, xh) - ref).max() / np.abs(ref).max())
res['U2_symbol_maxrel'] = float(max(e2))
ok2 = max(e2) < 1e-13

# U3 projector identities and a planted TT field
mask = (G.nsq > 0) & (G.nsq <= 256)
P = T.Projector(G, mask)
nk = mask.sum()
X = rng.standard_normal((3, 3, nk)) + 1j * rng.standard_normal((3, 3, nk))
X = 0.5 * (X + X.transpose(1, 0, 2))
PX = P.apply(X)
qv = np.stack([G.q[a][mask] for a in range(3)])
idem = np.abs(P.apply(PX) - PX).max() / np.abs(PX).max()
trace = np.abs(np.einsum('aan->n', PX)).max() / np.abs(PX).max()
transv = np.abs(np.einsum('abn,bn->an', PX, qv)).max() / (np.abs(PX).max() * np.abs(qv).max())
dl = np.abs(P.apply(np.eye(3)[:, :, None] * (1 + 0j) * np.ones(nk))).max()
V = rng.standard_normal((3, nk))
long_ = np.abs(P.apply(qv[:, None] * V[None, :] + qv[None, :] * V[:, None])).max() / np.abs(qv).max()
res['U3'] = dict(idempotent=float(idem), traceless=float(trace), transverse=float(transv),
                 delta=float(dl), longitudinal=float(long_))
# planted: a real field gt = delta + eps * Re(e_ab exp(i k.x)) with e TT w.r.t. q(k)
n0 = (2, 1, 0)
k = G.Grid if False else None
ii = np.arange(N) * h
XX, YY, ZZ = np.meshgrid(ii, ii, ii, indexing='ij')
phase = np.exp(1j * (n0[0] * XX + n0[1] * YY + n0[2] * ZZ))
idx = tuple(n0[a] % N for a in range(3))
qn = np.array([G.q[a][idx] for a in range(3)])
qhat = qn / np.linalg.norm(qn)
e1 = np.cross(qhat, [0, 0, 1.0]); e1 /= np.linalg.norm(e1)
e2v = np.cross(qhat, e1)
ep = np.outer(e1, e1) - np.outer(e2v, e2v)
field = [np.real(ep[a, b] * phase) for (a, b) in T.COMPS]
F6 = np.array([G.fft(f)[mask] for f in field])
Xp = P.apply(T.sym_from6(F6))
sel = (np.stack([G.n[a] * np.ones(G.shape) for a in range(3)])[:, mask].T == n0).all(axis=1)
got = Xp[:, :, sel][:, :, 0] / (N**3 / 2)
res['U3_planted'] = float(np.abs(got - ep).max())
ok3 = max(res['U3'].values()) < 1e-13 and res['U3_planted'] < 1e-13

# U4 algebra: quadratic source against the even part of the full right-hand side
def bandlimited(nmax, amp):
    h_ = rng.standard_normal(G.shape) + 1j * rng.standard_normal(G.shape)
    h_ *= (G.nsq <= nmax**2) * (G.nsq > 0)
    return amp * G.ifft(h_) / np.abs(G.ifft(h_)).max()
chib, Kb, phib, Pib = 0.37, -2.98, -2.6, 0.03
m2 = 0.1829**2
Vf = lambda p: 0.5 * m2 * p**2
g1 = [bandlimited(6, 1.0) for _ in range(6)]
tr = (g1[0] + g1[3] + g1[5]) / 3
g1[0] -= tr; g1[3] -= tr; g1[5] -= tr
a1 = [bandlimited(6, 1.0) for _ in range(6)]
tr = (a1[0] + a1[3] + a1[5]) / 3
a1[0] -= tr; a1[3] -= tr; a1[5] -= tr
u1, k1, f1, p1 = (bandlimited(6, 1.0) for _ in range(4))
F = dict(g=[G.fft(x) for x in g1], a=[G.fft(x) for x in a1], u=G.fft(u1), kap=G.fft(k1),
         f=G.fft(f1))
trh = F['g'][0] + F['g'][3] + F['g'][5]
Gam1 = np.array([G.ifft(sum(1j * G.q[d] * F['g'][T.CIDX[(c, d)]] for d in range(3))
                         - 0.5j * G.q[c] * trh) for c in range(3)])
Qs = T.quadratic_source(G, F, chib)
Qtot = sum(Qs.values())
def state(eps):
    return dict(g=np.eye(3)[:, :, None, None, None] + eps * T.sym_from6(g1),
                A=eps * T.sym_from6(a1), chi=chib * (1 + eps * u1), K=Kb + eps * k1,
                phi=phib + eps * f1, Pi=Pib + eps * p1, Gam=eps * Gam1)
def tt_of(Xr):
    return P.apply(T.sym_from6([G.fft(Xr[a, b])[mask] for (a, b) in T.COMPS]))
ref = tt_of(Qtot)
u4 = []
for eps in (1e-3, 5e-4, 2.5e-4):
    even = 0.5 * (T.at_rhs_full(G, state(eps), Vf) + T.at_rhs_full(G, state(-eps), Vf)) \
        - T.at_rhs_full(G, state(0.0), Vf)
    tt = tt_of(even / eps**2)
    u4.append(float(np.sqrt(np.sum(np.abs(tt - ref)**2) / np.sum(np.abs(ref)**2))))
res['U4_rel_diff'] = u4
res['U4_ratios'] = [u4[0] / u4[1], u4[1] / u4[2]]
# per term shares of the source (for the record)
res['U4_term_rms'] = {k_: float(np.sqrt(np.sum(np.abs(tt_of(v))**2))) for k_, v in Qs.items()}
# a control that must fail: one sign flipped (Q4)
Qbad = Qtot - 2 * Qs['Q4']
res['U4_control_Q4_flipped'] = float(np.sqrt(np.sum(np.abs(tt_of(Qbad) - ref)**2) / np.sum(np.abs(ref)**2)))
ok4 = u4[0] < 1e-4 and 3.5 < res['U4_ratios'][0] < 4.5 and res['U4_control_Q4_flipped'] > 1e-2

res['pass'] = dict(U1=bool(ok1), U2=bool(ok2), U3=bool(ok3), U4=bool(ok4))
json.dump(res, open(f'{OUT}/t_unit.json', 'w'), indent=1)
print(json.dumps(res, indent=1))

# figure
sys.path.insert(0, '/data/haiyangw/nrpic/wt/E-stoch-inf/python')
from nrpic import figstyle  # noqa: E402
import matplotlib  # noqa: E402
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
figstyle.use_style()
fig, ax = plt.subplots(1, 2, figsize=(7.0, 2.8))
lab = ['U1 means', 'U2 symbols', 'U3 idem', 'U3 transv', 'U3 planted', 'U4 eps=1e-3',
       'U4 Q4 flipped']
val = [max(dev.values()), res['U2_symbol_maxrel'], res['U3']['idempotent'],
       res['U3']['transverse'], res['U3_planted'], u4[0], res['U4_control_Q4_flipped']]
ax[0].bar(range(len(val)), np.maximum(val, 1e-18), color=['C0'] * 6 + ['C3'])
ax[0].set_yscale('log'); ax[0].set_xticks(range(len(val))); ax[0].set_xticklabels(lab, rotation=60, ha='right', fontsize=7)
ax[0].set_ylabel('relative residual')
ax[0].set_title('own tools: residuals (red: control must fail)', fontsize=8)
ax[1].loglog([1e-3, 5e-4, 2.5e-4], u4, 'o-', label='Q (DERIVATION) vs even part of full RHS')
ax[1].loglog([1e-3, 2.5e-4], [u4[0], u4[0] / 16], 'k--', label='slope 2')
ax[1].set_xlabel('amplitude eps'); ax[1].set_ylabel('relative TT difference')
ax[1].legend(fontsize=7)
figstyle.save(fig, f'{OUT}/fig_unit')
