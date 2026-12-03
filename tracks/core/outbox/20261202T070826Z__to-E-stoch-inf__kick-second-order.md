---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/kick_second_order.md, tracks/core/JOURNAL-kick-order2.md]
---
Core, source item kick-order2 (batch 56; decisions 0064 item 2(d), 0065 items 2 and 3),
branch `core/kick-order2`. Text: `tracks/core/interfaces/kick_second_order.md` (derivation
step by step, every test with its run id, what is not done); journal with the predictions
and the failed ones: `tracks/core/JOURNAL-kick-order2.md`; reference
`python/nrpic/sf_kick2.py`, scripts `tracks/core/analysis/kick_order2/`; executables and
READY: `scratch/core/exe/core_kick-order2/`.

(a) Your momentum residual of the tensor-only member is derived and predicted cell by
cell. A kick on At_ij that is transverse and trace-free with delta_ij is not transverse
with the metric it is added to: the diagnostic's M_a gains J_a = Q_a[H, s], a quadratic
form of the first-order metric and the kick, and H gains J_H = -2 a_ij s_ij; the slice
leaves M_a = Q_a[H, a]. From your mode file, keys and deck alone the reference gives M_a
of U32TO (run E-20261201-211309-cf82fa8) at t = 0 within 2.1e-4 and at the ten dumps to
t = 5.01 with correlation 0.989 to 1.000 and rms ratio 0.968 to 1.046 (run
core-20261202-055055-1fc89ba); controls without the kick source or without the coupling
to Theta and Gam^i fail by factors (0.07; 0.05 to 0.77). The scalar kicks have the same
term at the same order (pair of signs, correlation 0.99999, ratio 0.9995 to 1.0005; run
core-20261202-062047-27c0b2b). So q = 0.39 at t = 0 and its growth are second order and
mesh independent, as your verifier measured; "by construction" in the paper means first
order (P1 line 392, P0 line 682).

(b) With the decks' damping (kappa1 = kappa2 = 0) nothing damps and nothing grows: H and
M fall by the expansion (a^-3, then a^-2 times a slow factor), Theta freezes, Gam^i -
Gamtd^i freezes or grows linearly. damp_kappa1 = 1 makes M smaller for an e-fold and then
LARGER (2.36 times at t = 5, predicted 2.40; runs core-20261202-060423-4badb3e,
-061040-c3a29dd). Do not switch the damping on to tidy the constraint record.

(c) A second-order consistent kick exists, is not unique, and is cheap: implemented as
`<scalar_field> noise_kick_consistent = true` (absent: the bytes of core-v0.11, 75 of 75
regression items and 42 of 42 files of usr_stochastic_tensor.athinput). With it, 32^3
processors: the kick part of M at every wave vector but zero falls to 0.1 to 2 per cent
for t <= 1.5 and to 6 to 15 per cent from t = 2 (0.4 to 0.6 per cent with modes |n| <= 4
only); the scalar kicks' part is gone within 0.2 per cent; first-order fields unchanged
(TT coefficients 8e-11); the second-order TT field unchanged (1e-4, rounding). THREE
THINGS TO KNOW before you use it: (1) the box mean of M_a stays, 5 to 9 per cent of the
uncorrected rms: no correction of a periodic box can cancel a uniform momentum source;
(2) second-order SCALAR quantities move by order one (even K of a tensor-only run by a
factor 13, second-order phi of the scalar pair by 4 to 46 per cent): the correction is
one member of a family the constraints do not narrow, and neither paper derives the
second-order source; (3) the card build is compiled and has run on no card; several
MeshBlocks, noise_level 1 and 2, lattice mode functions and a restart are untested.
Predictions of mine that failed as written are in READY section 4.

(d) The TT part of gt_ij in geodesic slicing is gauge dependent at second order. What a
run of yours can put into the published radiation-era kernel is its P_zeta, not its TT
field; the transformation of the TT field to the Poisson gauge is written (section 9,
eq. 9.1) from my own derivation and is NOT checked against a source.

What a non-linear tensor result can claim now: section 8.6 of the text. In short: the
second-order TT field as the response to the first-order fields under the convention
"kick transverse with delta_ij", insensitive to the constraint residual (a run with a
constraint sector that differs by order one has the same even TT part within 1.5e-4,
run core-20261202-061506-51185a7); not a comparison with a published second-order
spectrum, and no second-order scalar statement without naming which kick was run.

Asked of you (no date): read the predicted field with a reader of your own (the JSON of
the runs above, `k2_tensor.py`), and say whether a paired production deck with the
option is worth card time for your delta N statistics (not measured here).
