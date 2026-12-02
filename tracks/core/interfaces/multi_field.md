# Several scalar fields with their stochastic sources (`<scalar_field> nfields`)

Branch `core/multi-field` (on top of the tensor candidate `core/noise-tensor`), batch 49,
2026-12-01. Source: `athenak/src/scalar_field/scalar_field_multi.cpp` and hooks (section
8). Decisions 0058 (items F7, F12) and 0061 item 4. Specification of Track E:
`track/E-stoch-inf:tracks/E-stoch-inf/future/plan/mf/SPEC_MULTIFIELD.md`. Derivation,
predictions and outcomes: `tracks/core/JOURNAL-multi-field.md`. Executables:
`scratch/core/exe/core_multi-field/` (READY there).

Labels: [VERIFIED] by a registered run named at the statement; [JUDGEMENT]; [TO VERIFY].

## 1. What it is

n = 2 to 4 minimally coupled real scalar fields phi_I with a common potential, evolved
with Z4c and sourcing it, and the stochastic sources of `noise = mukhanov_sasaki` for all
of them: one n x n complex mode matrix per shell in lockstep with the fields, one draw
per wave vector and quantum mode, kicks of Pi_I, Khat and At_ij, and the initial slice
of `<problem> id = stochastic`. The tensor sources (`noise_tensor`) run beside them
unchanged. Uniform periodic cubic mesh, one MPI rank, processors and cards.

With `nfields` absent or 1 nothing of the new code runs and no new parameter is read:
every output has the bytes of the tensor candidate (section 7, T0).

## 2. Options

All under `<scalar_field>` unless a block is named. Field 1 keeps the existing keys;
field I >= 2 has the same keys with the suffix `_<I>`.

| Option | Default | Effect |
|---|---|---|
| `nfields` | absent = 1 | number of fields, 1 to 4 (`kSfMaxFields`) |
| `potential_<I>`, `mass_<I>`, `lambda_<I>`, `v0_<I>`, `mu_<I>`, `vev_<I>`, `v_offset_<I>`, `table_file_<I>` | as field 1's defaults | V_I(phi_I) of field I: any of `quadratic`, `quartic`, `plateau`, `inflection`, `table` |
| `v_int` | `none` | `bilinear`: V_int = sum_{I<J} g_IJ phi_I phi_J; `biquadratic`: V_int = sum_{I<J} (g_IJ/2) phi_I^2 phi_J^2 |
| `v_int_g<I><J>` (I < J, e.g. `v_int_g12`) | 0 | the coupling g_IJ |
| `noise_mode_file` | required with the sources | mode matrices at the start: rows `n2 I alpha Re_u Im_u Re_du Im_du`, every (I, alpha) of every shell (section 4) |
| `noise_mode_scale` | 1 | factor on all mode functions (existing key) |
| `noise_mode_scale_<alpha>` | 1 | factor on quantum mode alpha (column alpha of the matrix); 0 removes the perturbations that its draws carry |
| `<problem> phi0_<I>`, `pi0_<I>` | 0 | homogeneous values of field I (`id = flrw`, `stochastic`, `wave`) |
| `<problem> amp_<I>`, `omega_<I>` | 0, sqrt(k^2 + V_II) | `id = wave`: plane wave of field I with the wave vector of field 1 |

Existing keys that act on all fields: `couple`, `diss`, `noise_sigma`, `noise_sharpness`,
`noise_level` (0 Friedmann lockstep of all fields, 1 box means of all fields),
`noise_projector`, `noise_kick_pi`, `noise_kick_k`, `noise_kick_a`, `noise_pi_sign`,
`<problem> slice_window`, `slice_k2`; the tensor keys of `noise_tensor.md`.

**New keys must be in the deck on a fresh start** (added 2026-12-02, release core-v0.12, at
Track E's request): `noise_mode_scale_<alpha>`, the per-field keys `_<I>`, `v_int_g<I><J>`,
`dump_vars` and the `<problem>` keys of this table must be written into the input file when a
run starts fresh. Given only on the command line, a name the deck does not hold is refused as an
unknown name and the run does not start (Track E's first f1m stopped so, run
E-20261201-193018-b602f35; `CHECK.md` section 6 request 1). Only a run continued with `-r` takes
from the command line parameters its restart file does not hold (core-v0.9,
`restart_parameters.md`).

A run stops with a message for: `nfields` outside 1 to 4; a refined mesh; a non-periodic
face; `noise = power`; `noise_mode_eq = mesh` or `noise_level = 2`;
`noise_background_eq = evolved`; `<problem> id = plane`; `slice_delta_pi = printed`; a
missing row of the mode file; several MPI ranks (the single field's stop).

Separate small option, for one or several fields (section 6): `dump_vars`.

## 3. Equations in the variables of the code

G = c = 1, K = -3H, Pi_I = n^mu d_mu phi_I, a prime the proper time of the background.

Fields and matter (`MultiCalcRHST`, `MultiAssembleSourcesT`):

    d_t phi_I = beta^i d_i phi_I + alpha Pi_I
    d_t Pi_I  = beta^i d_i Pi_I + alpha (D^i D_i phi_I + K Pi_I - dV/dphi_I) + gamma^ij d_i alpha d_j phi_I
    E    = sum_I (Pi_I^2/2 + gamma^ij d_i phi_I d_j phi_I/2) + V
    S_i  = -sum_I Pi_I d_i phi_I
    S_ij = sum_I d_i phi_I d_j phi_I + gamma_ij (sum_I (Pi_I^2 - gamma^kl d_k phi_I d_l phi_I)/2 - V)

Background (`MultiBackground`; level 0 integrates it in lockstep, level 1 takes the box
means of phi_I, Pi_I, K, chi):

    phi_I' = Pi_I,  Pi_I' = -3 H Pi_I - V_I,  H^2 = (8 pi/3)(P2/2 + V),  P2 = sum_I Pi_I^2,
    eps1 = 4 pi P2/H^2,  eps2 = 6 + 2 sum_I V_I Pi_I/(H P2) - 2 eps1.

Mode matrix per shell (`MultiModeRHS`), u_I^alpha with I the field and alpha the
quantum mode, continuum k = 2 pi |n|/L:

    u_I'' + 3 H u_I' + (k^2/a^2) u_I + sum_J M_IJ u_J = 0   (every alpha),
    M_IJ = V_IJ + 8 pi [(3 - eps1) Pi_I Pi_J + (V_I Pi_J + Pi_I V_J)/H].

Draws: a_n^alpha = (z1 + i z2)/sqrt(2) per wave vector of the hemisphere, stream
`StochasticModeStream(StochasticFieldDof(alpha - 1))`: degree of freedom 0 for alpha = 1
(the draws of the single field), 1 + alpha for alpha >= 2 (3, 4, 5); the tensor
polarisations keep 1 and 2. Entity and step as for the single field (epoch 0).

Sources, with the window W = (1 + tanh[s ln(sigma a H/k)])/2 of the single field:

    S_I^alpha = u_I^alpha W'' + (2 u_I^alpha' + 3 H u_I^alpha) W'
    I_I(x)  = L^(-3/2) sum_{n in H} 2 Re[ sum_alpha S_I^alpha a_n^alpha e^(i k.(x - x0)) ]
    J       = sum_I Pi_b,I I_I,     T^J_ij = J with the factor qh_i qh_j/qh^2
    d_t Pi_I  += noise_pi_sign alpha_b I_I
    d_t Khat  += -(4 pi alpha_b/H) J
    d_t At_ij += (4 pi alpha_b/H) (delta_ij J/3 - T^J_ij)

The noise of field I and of its momentum per wave vector are W' sum_alpha u_I^alpha
a^alpha and W' sum_alpha u_I^alpha' a^alpha; their covariances are W'^2 sum_alpha u_I u_J*
and so on, off-diagonal whenever M couples the fields. The code never draws a noise per
field: it contracts the draws with the mode matrix, which keeps both the correlation
between the fields and the coherence in time of the frozen draws. A field with Pi_b,I =
0 gives no kick of Khat and At_ij at first order. For n = 1, Q = (Pi_b/H) R and these are
the sources of the single field (journal entry 1.2 to 1.4).

Initial slice (`MultiInitialSlice`), per mode with A_I = W Q_I, B_I = (W Q_I)':

    Psi         = -(4 pi a^2/k^2) sum_I [Pi_I B_I - (Pi_I' + eps1 H Pi_I) A_I]
    delta phi_I = A_I - (Pi_I/H) Psi
    delta K     = 12 pi sum_I Pi_I delta phi_I
    delta Pi_I  = B_I - (Pi_I'/H + eps1 Pi_I) Psi - (4 pi Pi_I/H) sum_J Pi_J delta phi_J
    chi         = chi_b (1 - (p/2) Psi),   gt_ij = delta_ij,  At_ij = 0,  alpha = 1

with k^2 the symbol of the second difference of the mesh (`slice_k2 = stencil`) or the
continuum one. Psi is the potential of the comoving density perturbation. It equals
-eps1 H a^2 R'/k^2 of the adiabatic curvature perturbation R = H sum_I Pi_I Q_I/P2 only
on a straight trajectory: R' contains (2H/P2) sum_I (Pi'_perp)_I Q_I in addition, so
E's SPEC section 4 ("the adiabatic combination for the metric") would leave a first-order
Hamiltonian residual proportional to the turn rate. The code uses the line above.

## 4. Files

Mode file (`noise_mode_file` with `nfields > 1`): text, `#` comments, rows

    |n|^2  I  alpha  Re u  Im u  Re du/dtau  Im du/dtau

for every shell of the mode set and every I, alpha = 1..n, in the normalisation in which
the field is L^(-3/2) sum u a e^(ik.x). Writer and Bunch-Davies integration:
`python/nrpic/sf_multi.py` (`code_modes`, `write_mode_file`, `desitter_mode`); cases of
the tests: `tracks/core/analysis/multi_field/make_cases.py`. The single-field file
(rows `n2 Re_R Im_R Re_dR Im_dR`) is for `nfields` absent or 1 only: u_1^1 = (Pi_b/H) R,
u_1^1' = -(Pi_b eps2/2) R + (Pi_b/H) R'.

Record `<basename>.sf.NNNNN.modes` with `nfields > 1`: header lines (time, lockstep
time, nfields; ln a and phi_b, Pi_b of every field; H, a, eps1, eps2; the three kick
factors), then rows `n2 I alpha Re_u Im_u Re_du Im_du Re_src Im_src` (src = S_I^alpha
L^(-3/2)). Reader: `sf_multi.read_modes`.

Dumps: always layout NRSFDMP2 with `nfields > 1`; variables `phi2, Pi2, ...` follow
`alpha`; the stochastic fields are `noise0 .. noise<n-1>` = I_1..I_n, `noise<n>` = J,
`noise<n+1> .. noise<n+5>` = T^J_xx, xy, xz, yy, yz.

History `<basename>.sf.hst`: columns 1 to 21 as before (field 1); per further field six
more: <phi_I>, <Pi_I>, rms(phi_I - <phi_I>), rms(Pi_I - <Pi_I>), phi_I,b, Pi_I,b of the
lockstep. The constraint record and the tensor record are unchanged.

Restart `<rst>.sf`: same layout; u0 has 2n components and the lockstep block is
(t, phi_b1, Pi_b1, ln a, phi_b2, Pi_b2, ..., 4 n^2 numbers per shell, tensor data). A
file written with another `nfields` is refused (extents).

Mesh outputs of `<output> variable = sf` write field 1 only (`sf_phi`, `sf_Pi`).

## 5. Examples

| Deck (`problems/scalar/`) | What |
|---|---|
| `mf_desitter.athinput` (+ `mf_desitter_modes.txt`, `mf_desitter_mix_modes.txt`) | two spectators in de Sitter space, exact mode functions; with `v_int = bilinear` the mixed case |
| `mf_spectator.athinput` (+ `mf_spectator_modes.txt`) | the slow-roll inflaton of `sr_stochastic` with a massless spectator |
| `mf_double_quadratic.athinput` (+ `mf_double_quadratic_modes.txt`, `mf_double_quadratic_tensor_modes.txt`) | two rolling quadratic fields, m2 = 5 m1, turning trajectory; `noise_tensor = true` adds the tensor sector |
| `mf_wave.athinput` | plane waves or homogeneous oscillations of two test fields in flat space (potentials) |

    athena -i mf_double_quadratic.athinput scalar_field/noise_tensor=true

## 6. Lean dump (`dump_vars`), for one or several fields

`<scalar_field> dump_vars = name, name, ...` (commas or blanks) writes exactly the named
variables in that order, layout NRSFDMP2, whatever `dump_metric`, `dump_magnitudes`,
`dump_constraints`, `dump_noise`, `dump_tensor` say. Names: `phi Pi chi K alpha`,
`phi2 Pi2 ...`, `H Mx My Mz E`, `gxx gxy gxz gyy gyz gzz`, `Axx .. Azz`, `Hmag Mmag MBx
MBy MBz`, `noise<k>`, `Thxx Thxy Thxz Thyy Thyz` (when the tensor sources are on). An
unknown name stops the run at the first dump and lists the names. Absent: the dumps of
the release, byte for byte. A 256^3 dump of `phi, Pi, chi, K` is 0.54 GB against 3.6 GB
with the metric. `python/nrpic/scalar_field.read_dump` reads it as any NRSFDMP2 dump.

The window W of the slice and of the `.tmodes` record stays (1 + tanh x)/2: the form
1/(1 + exp(-2x)) changes bits of W at the arguments of the release decks (section 7, W),
hence the t = 0 fields of every stochastic deck, and NEXT_SOURCE item 13 allowed the
change only without that.

## 7. What is tested [VERIFIED by the runs named]

Processor build, 32^3, nghost = 4, cfl 0.25 unless said. Simulation cases: runs
core-20261201-174305-7cadfe5 (built from 7cadfe5), core-20261201-175558-5d06426,
core-20261201-180859-999a768, core-20261201-181055-3ec7207, core-20261201-182918-cde81c1
(T15), core-20261201-183752-cec4046 (T16) and core-20261201-184349-ac20107 (T17), the last
five with the final build. Readings and figures (`fig_t*.png` in the run directories, each
looked at): core-20261201-175955-df49c9e, -180603-fbefb2a, -181346-5337ddf, -182321-7f2cfdb,
-181426-6e72bf2 (bytes), -181353-fa55d9e, -183341-1798b4e (T15), -184214-84f31ba (T16).
Scripts: `tracks/core/analysis/multi_field/`. Predictions and what failed of them:
`tracks/core/JOURNAL-multi-field.md`, entries 2 to 15.

| Test | Result |
|---|---|
| T0 bytes (E's M0, core's N0) | options absent, final build against the tensor candidate: 75 of 75 items of `regress_v04.py` identical (verdict PASS); 42 output files of 11 scalar decks identical (two more decks stop at start in both builds for input files that are not in the tree); `nfields = 1` in the deck: 4 of 4 files identical |
| B builds | 16 output files of two multi-field decks identical between the build the tests ran with (7cadfe5) and the final build (the lean-dump commit and the stop of `id = plane` lie between) |
| T1 wave of two test fields | sixth-order stencil: errors fall by 58.3 and 59.4 from 8^3 to 16^3 (orders 5.86, 5.89); field 1 identical bits to the single-field run |
| T2 two free fields in de Sitter space | lockstep against the exact Hankel functions 1.11e-4; mesh amplitude of every wave vector against the lattice response contracted with the Python twin of the draws 2.7e-5 and 2.9e-5 (5e-16 at t = 0); shell power against the continuum field 1.3e-5 (|n| <= 3), 5.0e-4 (every shell); massless power (H/2 pi)^2 (1 + (k/aH)^2) to 1e-6; correlation of the two fields inside 3/sqrt(count) at all 22 shells with at least 12 modes; J and T^J_ij zero in every cell |
| T3 bilinear coupling | lockstep against U = O V O^T 1.12e-4 (my SciPy integration against it 7e-12); mesh against lattice response 3.1e-5; expected correlation -0.51 to -0.35 at t = 4.5 and the mesh cross power within 3.1e-4 of the realisation's own |
| T4 spectator beside the inflaton (E's M1, M2, M3, M7) | two fields with the spectator off against the single-field code path: 5.6e-7 (phi), 1.7e-6 (Pi) of the rms perturbation; u_1^1, I_1, J identical bits with spectator scales 0, 1, 2; inflaton sector changes at second order: ratio 4.0000 for phi, Pi, K, chi at scales 200/100 (at scales 2/1 the differences of phi and Pi are 1e-14, rounding); E's M1 number 1.4e-3 of its bound; spectator power against the continuum field 1.6e-4 (|n| <= 4) and 7.6e-3 at the top shell of this deck (k h = pi/2), against the lattice response 3.9e-4 at every shell; correlation with the inflaton inside 3/sqrt(count) at all 46 shells; one-point variance over the sum of its linear modes 1.00014 |
| T5 two rolling fields coupled through gravity | Q_I = dphi_I + (Pi_b,I/H) psi of every wave vector of the mesh against L^(-3/2) W sum_alpha u_I^alpha a_n^alpha of the lockstep: 5.1e-5, 5.2e-5 at every dump (9e-11, 2e-11 at t = 0); the bare field perturbations differ by up to 6.6 and 32 per cent; lockstep against my SciPy integration 1.11e-4, against the same with M_12 = 0: 13 per cent |
| T13 through the turn (kind of E's M4) | the same deck to t = 13 (9.6 e-folds, turn rate up to 0.165 H): Q_I 5.2e-5, 5.3e-5 at every dump; shell power of R = H sum Pi_I Q_I/P2, mesh over linear, within 5.3e-4; growth of the shell power from t = 3.5 to 13 equal to the linear one within 1.1e-4 (expectation 4.4 to 4.7; shells of this realisation 1.8 to 10) |
| T6 constraints (E's M5) | odd parts at t = 0: 6.1e-9 (H), 2.3e-9 (M) of the first-order terms (1.1e-7 for H with `slice_k2 = continuum`); during the run up to 4.6e-5 and 1.3e-4, against 0.19 and 0.49 without the kick of Khat and 5.9e-5 and 1.27e-4 for the single-field release on its own deck; even parts of H - <H> and M_i at half scale: 0.2500 to 0.2507 and 0.2500 to 0.2504 of those at full scale. The rms of H and M of one run does not show the second order on this mesh (uniform background error in H, linear truncation residual in M) |
| T7 step | orders 4.03 to 4.09 for phi_I, Pi_I, K, chi (cfl 0.25, 0.125, 0.0625) |
| T8 restart (E's M6) | two fields with the tensor sector: dumps, `.modes`, `.tmodes` and the later records of the three histories identical bytes |
| T9 tensor sector beside two fields (core's N2) | tensor only on the two-field background: gtTF variance against the realisation's linear sum 6.7e-5, At_ij variance 7.8e-4 with `shells` and 6.1e-5 (1.3e-6 at the end) with `lattice`; `.tmodes` independent of the scalar scale and scalar `.modes` independent of the tensor: identical bytes; phi_I moves by 3.5e-7 of its perturbation |
| T10 potentials | homogeneous test fields against an independent integration: 6.8e-8 (none), 7.0e-8 (bilinear), 7.2e-8 (biquadratic), 6.8e-8 (table); table against closed form 6.8e-15 |
| T11 level 1 | against level 0 at most 4.2e-5 of the rms perturbation |
| T12, T17 stops | non-periodic face, `noise_level = 2`, `noise = power`, `id = plane`, a statically refined mesh: exit status 1 and a message naming the reason, no output file |
| T15 three and four fields, V_IJ only | de Sitter space, zero backgrounds, decks `mf_desitter3` (masses 0.3, 0.6, 0.9, bilinear couplings between all pairs, U = O V O^T) and `mf_desitter4` (four free fields): lockstep against exact 1.13e-4; mesh amplitude of every wave vector against the lattice response contracted with the Python twin of the draws on the degrees of freedom 0, 3, 4, 5: 2.7e-5 to 3.2e-5 (three fields), 2.7e-5 to 4.3e-5 (four), 5e-16 at t = 0; cross power of every pair within 3.5e-4 and 4.2e-4 of the realisation's own; expected correlations -0.55 to -0.35 (pairs 12, 13) and +0.52 to +0.76 (pair 23); J and T^J_ij zero with four free fields |
| T16 three rolling fields coupled through gravity | deck `mf_triple_quadratic` (m2 = 5 m1, m3 = 3 m1, eps1 = 0.045, off-diagonal elements of M -0.034, -0.014, -0.092 at the slice), mode scales +1 and -1: Q_I of the mesh against the lockstep 5.4e-5, 5.5e-5, 6.8e-5 at every dump to t = 4.5 (9e-11, 2e-11, 3e-11 at t = 0) while the bare dphi_I differ by 2.1, 11 and 6.9 per cent; lockstep against my SciPy integration 1.11e-4, against the same with a diagonal mass matrix 0.9 per cent at t = 0.5 rising to 12.9; odd parts of the constraints 1.1e-8 (H), 3.9e-9 (M) at t = 0 and at most 5.0e-5, 1.3e-4 later |
| L lean dump | 9 of 38 and 5 of 37 variables: every column byte-identical to the full dump's at 3 dumps each; file 2.36 MB against 9.96 MB; `read_dump` reads it |
| W window | (1 + tanh x)/2 and 1/(1 + exp(-2x)) differ in bits at 17879 of 41984 arguments of the release decks, at 62 of the 64 shells of a slice at a = 1: the form is not changed |
| Numbers beside E's reference | massless spectator on the slow-roll background: P/(H_k/2 pi)^2 - 1 = -0.0061 to -0.0064 at eps_k = 0.0112 to 0.0116, slow-roll value 2 eps_k (C - 1) within 7.5e-5 (E's MF3: -0.0054 at eps_k = 0.0096); Wronskian of the two-field mode matrices conserved to 1.2e-9 (E's MF1: 6e-10); mass matrix M_IJ identical in form to E's SPEC section 2 |

Card build: compiled, not run. Card check queued as ONE entry, q0145 (`core-mf-card`,
priority 2, 0.4 card-hours asked), list `tracks/core/analysis/multi_field/card.list`,
predictions K1 to K5 in journal entry 6, reader `mf_card.py`.

## 8. Lines touched in shared files

Listed for the merge in `tracks/core/interfaces/CHANGELOG-multi-field-draft.md` (last
paragraph). The single-field functions are not edited beyond branches `if (nfields > 1)`
and the line end of the history record; the new code is in
`athenak/src/scalar_field/scalar_field_multi.cpp`.

## 9. Not done

- Four fields with rolling backgrounds: T15 has four fields with V_IJ only (no kick of
  the metric), T16 three rolling fields; the gravitational coupling of a fourth field is
  the same loops and has no run of its own. [TO VERIFY]
- Sources and slice with local coefficients (`noise_level = 2`, `noise_mode_eq = mesh`)
  and `noise_background_eq = evolved` for several fields: stop with a message.
- Refined meshes, several MPI ranks, non-periodic boxes: stop with a message (the stop on
  several ranks is the module's own, at the top of the constructor, and is not exercised
  by a run here: no MPI build of this branch was made).
- A curved field-space metric; more kinds of V_int (one case each in two functions).
- `<output> variable = sf` mesh outputs of fields 2..n.
- Track E's decks M4 (turn 2 to 4 e-folds after the last crossing) and M8 (128^3): E's to
  run; T13 and the card cases K3, K4 are the same kind on core's deck.
- The window as 1/(1 + exp(-2x)): changes the bytes of the release (W).
- Profile of one cycle (NEXT_SOURCE item 13, second part): not done; observed only that
  13 cycles with `hist_dcycle = con_dcycle = 1` cost 34 s and cycles with records every
  fourth cycle about 1.1 s on one core of the serial build.
