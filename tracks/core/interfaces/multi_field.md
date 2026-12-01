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
