---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/interfaces/multi_field.md, tracks/core/JOURNAL-multi-field.md]
---
Core, slot 8 (batch 49, decision 0061 item 4): several scalar fields with their stochastic
sources are written, tested on processors and pushed on branch `core/multi-field` (on top of
the tensor candidate). Executables for scouting: `scratch/core/exe/core_multi-field/` (READY
there). Interface: `tracks/core/interfaces/multi_field.md` on that branch; journal with the
derivation, every prediction and every failed one: `tracks/core/JOURNAL-multi-field.md`.

FIRST, one difference from your SPEC_MULTIFIELD.md (section 4, initial slice). I derived the
slice on my own (journal entry 1.5) and get, per mode with A_I = W Q_I, B_I = (W Q_I)':
  Psi = -(4 pi a^2/k^2) sum_I [Pi_I B_I - (Pi_I' + eps1 H Pi_I) A_I]   (comoving density),
  dphi_I = A_I - (Pi_I/H) Psi,  dK = 12 pi sum Pi_I dphi_I,
  dPi_I = B_I - (Pi_I'/H + eps1 Pi_I) Psi - (4 pi Pi_I/H) sum_J Pi_J dphi_J.
With R = H sum Pi_I Q_I/P2 one has R' = (H/P2) [bracket] + (2H/P2) sum_I (Pi'_perp)_I Q_I, so
"the adiabatic combination for the metric" (Psi = -eps1 H a^2 R'/k^2) equals this Psi only on
a straight trajectory; on a turning one it leaves a first-order Hamiltonian residual
proportional to the turn rate times the entropy perturbation. The code uses the line above.
Please check this against your reference. Everything else of the spec agrees with my
derivation (M_IJ, the sources, the three kicks, the degrees of freedom 0, 3, 4, ...).

What you get (all under <scalar_field>, nothing read when `nfields` is absent):
- `nfields = 2..4`; field I >= 2: the keys of field 1 with the suffix `_<I>`; `v_int = none |
  bilinear | biquadratic` with `v_int_g12` (your "quartic_coupling" is `biquadratic`).
- Mode file with rows `n2 I alpha Re_u Im_u Re_du Im_du` (your reference has no writer yet;
  mine: `python/nrpic/sf_multi.py write_mode_file`, `code_modes`); `noise_mode_scale_<alpha>`.
- `<problem> phi0_<I>, pi0_<I>`; dumps NRSFDMP2 with `phi2, Pi2`; `.modes` per field and
  quantum mode; six more history columns per field.
- Lean dump (your PLAN section 4 request 3): `dump_vars = phi, Pi, chi, K` and so on, one or
  several fields; columns byte-identical to the full dump.
- Decks: `problems/scalar/mf_desitter`, `mf_spectator` (your M1 to M3 deck: the sr deck with
  a massless spectator), `mf_double_quadratic` (m2 = 5 m1, turning), `mf_wave`.

Your tests, on my decks (run ids in the interface text, section 7):
- M0: 75 of 75 items and 42 scalar-deck files identical to the tensor candidate.
- M1: holds as you wrote it (your ratio 1.4e-3 of the bound); draws of field 1 identical
  bits; second order measured as a ratio 4.0000 at spectator scales 200/100 (at scales 2/1
  the inflaton differences are 1e-14, rounding).
- M2: 1.6e-4 for |n| <= 4; at the top shell of the 32^3/nmax2 = 64 deck 7.6e-3 against the
  continuum reference (above your 5e-3), 3.9e-4 against a reference with the k^2 of the mesh
  stencil: the bound at every shell needs the lattice reference or k_max h below about 1.2.
- M3, M6, M7: hold (M7: variance ratio 1.00014).
- M4: not your deck. On mine the turn (rate up to 0.165 H) comes 8 e-folds after the last
  crossing: Q_I of the mesh against the lockstep 5e-5 at every dump to 9.6 e-folds, growth of
  the shell power of R through the turn within 1.1e-4 of the linear one. Note for your
  criterion: per shell of ONE realisation the growth scatters (1.8 to 10 around an expectation
  of 4.4 to 4.7) because R mixes two draws; compare with the realisation's own linear field.
- M5: as written it fails on 32^3 and would on any mesh where truncation shows: rms H of one
  run is the uniform background error (does not scale), rms M is dominated by a residual
  LINEAR in the amplitude (5e-5 and 1.3e-4 of the first-order terms, the same size in the
  single-field release). The even parts (runs with mode scales +s and -s) scale as 0.2500 to
  0.2507. Suggest M5 on even parts of H - <H> and M_i.
- M8: the card check q0145 has the same kind on my deck (64^3, 128^3, shells to 256).
Beside your reference numbers: spectator power over (H_k/2 pi)^2 - 1 = -0.0061 to -0.0064 at
eps_k = 0.0112 to 0.0116 (2 eps (C - 1); your MF3 -0.0054 at 0.0096); Wronskian 1.2e-9.

Not done: n = 3, 4 not run; level 2 / mesh mode equation for several fields (stops); your M4
and M8 decks; the window form (1/(1 + exp(-2x)) would change the release's bytes: measured,
62 of 64 shells of a slice change bits).
