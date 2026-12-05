# `<scalar_field> noise_draws = pair | independent`: one or two draws per pair of opposite wave vectors

Branch `core/noise-draws` (on the trial merge `core/union-v13`, release core-v0.12 plus five
branches), 2026-12-02, decision 0079 item 2(c). Source: `athenak/src/scalar_field/
scalar_field_draws.cpp` (new), `utils/rng_mesh.hpp`; Python `python/nrpic/{rng,sf_tensor,
sf_tt2,sf_tt2_mean}.py`. Journal with the derivation, every prediction and outcome:
`tracks/core/JOURNAL-noise-draws.md`. Labels as in the brief.

Release state: RELEASED in core-v0.13 (batch 73, 2026-12-02; decision 0083). The card check of
this branch, q0171, failed clause K2 as written for two of four labels (a column of the constraint
record at 1.6e-15; `JOURNAL-noise-draws.md` entry 11); decision 0083 item 3(d) restated it in absolute
difference against a processor build without floating-point contraction: card 8.8e-17 and 7.6e-17
against 3.3e-16 and 3.1e-16, both hold (`tracks/core/RELEASE-v0.13.md` section 2; run
core-20261203-041639-d8181bb). Executables: `scratch/core/exe/core_nrpic_v13/` (READY).

## 0. In one screen

- One draw per pair of opposite wave vectors is the prescription that paper B
  (arXiv:2512.14649) prints, at the lines of section 1 (decision 0079 item 2): runs that
  follow it are not defective and stay the default. Nothing here, or anywhere in core's
  texts, says anything about any authors' code or results beyond the printed text.
- Absent or `pair`: the code as it was, to the byte. One complex draw per pair (k, -k) with
  the complex mode function. Every run then carries a net field momentum along the normal of
  the hemisphere of the mode set.
- `independent`: two independent draws per pair. Same power per mode, same one-point
  statistics, real cross-spectrum of field and momentum; the box mean of the momentum
  density has zero mean, and the ensemble mean of the second-order field is the same on a
  whole lattice orbit.
- Measured (eight seeds, slow-roll and inflection decks at 32 cells, t = 1.96): box mean of
  Pi D_x phi in units of its one-draw scatter: -23.1 and -22.3 with one draw (formula -23.8,
  -23.0), +0.06 and +0.03 with two (0 +- 0.25); in units of the typical local momentum
  density -0.13 against +0.0004. The box mean <M_x> of the momentum constraint is 8 pi times
  it to one per cent; the local norm of the momentum constraint is the same in both.
- Uniform periodic mesh, one rank, `noise = mukhanov_sasaki` with shell mode functions
  (`noise_level` 0 or 1), scalar and tensor sectors, several fields, the kick option. Stops:
  section 5.

## 1. The two prescriptions, at their source lines

Read by the knowledge base (`origin/kb/main:tracks/kb/lead_b68/DRAWS.md`; line numbers of the
arXiv sources in the raw store; nothing here is about any authors' code beyond the printed
text). [VERIFIED that the texts read so: kb]

- One draw per pair. arXiv:2512.14649 (`PRD_v2.tex`): Gaussian alpha_k "for all (k, k') in
  the same Fourier hemisphere" (L121-127), the other half by the "inverse hermitian Fourier
  transform" (L297); R_k(t) alpha_k with the statistics of that equation (L308-310); "drawn
  once at some fixed early time" (L312); the sources of K and At_ij "sharing the same random
  lattice draw" (L375). Its recipe arXiv:2502.06783 (`main_V2PRD.tex`): amplitudes "f_k as
  opposed to |f_k|" (L463-465); no hermitian conjugate is added, alpha_{-k} = alpha_k^*
  (L852-856, with the footnote on the factor sqrt 2 of the other form); L869-873.
  This is `pair`, and it is the default (decision 0079 item 2(a)).
- Two draws per pair. arXiv:2401.08530 (`Stochastic_Inflation.tex`) L452-463: dX ~ (1/sqrt 2)
  [F^-1{dX_k alpha_k} + c.c.] with <alpha_k alpha_k'> = 0 and <alpha_k alpha_k'^*> = delta for
  all k, k' (no hemisphere), alpha_k ~ CN(0,1). Read as written, the coefficient of a wave
  vector is (dX_k alpha_k + dX_k^* alpha_{-k}^*)/sqrt 2 with alpha_k and alpha_{-k}
  independent. [VERIFIED that the formula reads so; JUDGEMENT of kb on the intent: that
  paper's own runs are single-patch.] Tensor sources L774-776, written with "+ c.c." and no
  hemisphere.
- The real part only. arXiv:2405.10692 (`draft_JCAP.tex`) L340: the cross-correlation of the
  field noise and the momentum noise is proportional to the real part of the cross-spectrum
  (and that run drops the momentum noise, L352). `independent` has that cross-spectrum.

## 2. What the option does

A first-order quantity X of a mode (R^> and its derivative on the slice, the kick sources S_R
and T_ij, the tensor field and its source, the fields of a mode matrix) has a complex shell
factor X_k(t), real-linear in the lockstep mode function. The coefficient of exp(i k.x), k in
the hemisphere of the mode set, is

    pair          c_k = X_k A_k
    independent   c_k = Re(X_k) A_k + i Im(X_k) B_k                                    (1)

with A_k the draw of `pair` (same key) and B_k a second draw. (1) IS the operator form
(X_k a_k + conj(X_k) conj(a_{-k}))/sqrt 2 with A = (a_k + conj(a_{-k}))/sqrt 2, B = (a_k -
conj(a_{-k}))/sqrt 2: a unitary change of two independent unit complex Gaussians. The slice
and every kick use the same A and B. Because every map from the mode function to a shell
factor is linear with real coefficients that depend on time alone, the part with A evolves
with Re of the mode function and the part with B with Im: no second set of lockstep data and
no change of the mode files (their columns Re and Im are the two real coefficient sets;
`noise_mode_file`, `noise_tensor_mode_file` and the `.modes`, `.tmodes` records keep their
formats). Exact at `noise_level` 0 and 1 (uniform real coefficients).

Consequences [derived in the journal, entry 2; each tested, section 6]:

| | pair | independent |
|---|---|---|
| power of a mode <\|c\|^2> | \|X\|^2 | \|X\|^2 |
| cross-spectrum <c^X conj c^Y> | X conj(Y) | Re[X conj(Y)] |
| one-point moments of any first-order fields | same | same |
| box mean J_a of Pi D_a phi, w = Im[T^P conj T^f] | sum 2 k_a w \|A\|^2 | sum 2 k_a w Re(A conj B) |
| its mean; its variance | 2 sum k_a w; 4 sum k_a^2 w^2 | 0; 2 sum k_a^2 w^2 |
| ensemble symmetry on the lattice | q -> -q only | all 48 lattice symmetries |
| linearised constraints of slice and kicks | hold | hold (per coefficient, for any coefficient) |
| sign partner (`noise_mode_scale = -1`) | exactly minus | exactly minus |

Re(A conj B) = (|a_k|^2 - |a_{-k}|^2)/2: the net momentum counts the quanta of +k against
those of -k; `pair` puts every quantum on the hemisphere.

A run with `independent` and a run with `pair` and the same seed share A: they differ in the
part of the field that multiplies Im of the mode functions alone. The phase convention of a
mode file, irrelevant under `pair`, selects under `independent` which realisation a seed
gives (not the ensemble).

`equal` is a control value: the code path of `independent` with B := A. It reproduces `pair`
(measured: to the byte on the decks of section 6). Not for production.

## 3. Sectors

- Scalar, one field (`NoiseSynthesize` -> `DrawsSynthesize`): slice (`<problem> id =
  stochastic`), kicks of Pi, Khat, At_ij, levels 0 and 1.
- Tensor (`noise_tensor = true`): sum_s eps^s_ij [Re(h) A^s + i Im(h) B^s], two polarisations
  with two draws each; columns 5 and 6 of `.sf.tens.hst` are the sums of the realisation with
  both draws. The start-up message of the tensor slice (rms) is still the one-draw formula.
- Several fields (`nfields` 2 to 4): sum_alpha [Re(u_I^alpha) A^alpha + i Im(u_I^alpha)
  B^alpha] per field I.
- `noise_kick_consistent` (k, pi, flow, time): unchanged; the corrections are built from the
  synthesised fields, which carry both draws.
- Restart: nothing is stored; the draws are functions of the seed and the option is in the
  parameter text of the restart file.

## 4. Random streams

Stream 3, mode-keyed sub-streams. Second draw of the degree of freedom d: d + 256
(`rng::StochasticSecondDraw`, twin `rng.stochastic_second_draw`): 256 scalar and quantum mode
1, 257 and 258 the tensor polarisations, 259 to 261 quantum modes 2 to 4. Entity of the mode,
step 0, draw 0. With the option absent no such key is formed and every existing draw is
unchanged. Proposed text for `coord/INTERFACES/rng.md` section 6.2:
`tracks/core/interfaces/rng_6.2_noise_draws.md`.

## 5. Stops (status 1, one line each)

`noise = power`; several MPI ranks; a refined mesh; `noise_mode_eq = mesh`, hence
`noise_level = 2` (the record `.rmodes` divides by one draw; the mesh fields themselves would
carry two draws through unchanged by the argument of the journal, entry 2.3, but no run of
this session tested it). A value other than pair, independent, equal.

## 6. What is tested, by run

All on processors, serial build of this branch (`scratch/core/exe/core_noise-draws/
athena_cpu`), decks SR32 = `sr_stochastic`, US32 = `usr_stochastic`, UT32 =
`usr_stochastic_tensor` at 32 cells, noise_nmax2 = 64 (1067 modes), seeds 20261202 on.
Predictions in the journal, entry 4, before the runs; two failures on the way in entry 5.

| Test | Runs | Result |
|---|---|---|
| T1 default bytes: option absent and `pair` against the union build, SR32, US32, UT32 to t = 0.5 | core-20261202-205226-483a350 (union), core-20261202-205600-822f620, comparisons core-20261202-205632-5e0c2f4, core-20261202-205636-2f0ba62 | 8, 8 and 12 files identical in both comparisons. First build FAILED (a branch inside the synthesis kernels changed the rounding of the default): repaired by leaving the three syntheses untouched |
| T1 regression against core-v0.12, twelve set-ups | core-20261202-213914-6f3f4cc | 75 of 75 items identical (section 6a) |
| T2 code against twin, mode by mode: delta phi and delta Pi of every mode against Re(T) A + i Im(T) B with B from dof 256 | core-20261202-211139-b5c14a8, reading core-20261202-211943-2cbd81b | slice 4.5e-9 (SR), 1.3e-10 (US) of the largest coefficient; t = 0.98: 4.5e-7, 3.3e-7; t = 1.96: 3.5e-7, 3.5e-6; the one-draw runs the same (4.0e-9, 1.6e-10, 4.4e-7, 3.4e-7, 3.3e-7, 3.5e-6). The first eight-seed set FAILED this test at order one (the second-draw arrays shared the allocation of the first): found and repaired |
| T2 power per shell and box moments, eight seeds | same | both ensembles on the linear spectrum within sampling; var phi, var Pi, cov over linear at t = 0.98: 0.89, 0.95, 0.94 (one draw) and 0.97, 1.02, 1.02 (two), errors 0.03 to 0.09 |
| T3 box-mean momentum per seed | one draw core-20261202-205648-1e10d29 (members absent), two draws core-20261202-211139-b5c14a8; reading core-20261202-211943-2cbd81b | every run on the sum with its own draws to 1e-5 of the one-draw scatter. Seed mean in that unit: SR 0.98: -4.91 (formula -5.53 +- 0.35) and -0.26 (0 +- 0.25); SR 1.96: -23.14 (-23.77) and +0.06; US 0.98: -4.87 (-5.48) and -0.26; US 1.96: -22.32 (-22.95) and +0.03 |
| T3 scatter | same; twenty-four seeds core-20261202-213349-7bad0e4 | eight seeds, two draws: 1.19 (t = 0.98) and 0.63 (t = 1.96) against 0.707: the clause "within [0.5, 1.6]" FAILED at t = 0.98 (probability 0.007 in the distribution of the formula); with twenty-four seeds 0.82 at t = 0.98 (p = 0.13) and 0.69 on the slice; one draw 0.57 and 1.05 against 1 |
| draws fair | core-20261202-212350-1ad02f5 | 200000 seeds, four modes, dof 0 to 3 against 256 to 259: second moments, <A conj B>, <A B>, variance and tail of Re(A conj B) at their expectations within sampling |
| T4 momentum-constraint record (`con_signed = true`) | reading core-20261202-211943-2cbd81b | <M_x>/(8 pi J_x) 1.002 to 1.009 with one draw (0.94 to 1.02 with two, where J_x is near zero); local norm <\|M\|/[M]> at t = 1.96: 7.075e-5 and 7.062e-5 (SR), 6.84e-5 and 6.80e-5 (US) |
| T5 control `equal` | core-20261202-211849-a03fdf4, core-20261202-211856-c3c6ba7, core-20261202-212411-b517f05; reading core-20261202-213133-2e85ffe | UT32: 5 of 5 dumps identical to the one-draw run; kick option deck and two-field deck: largest relative difference 0 |
| T6 restart | core-20261202-213217-3b77aaa, reading core-20261202-213338-4ea7d44 | continued from the restart file of t = 0.5: 4 of 4 dump and mode files identical, every history record identical, for independent and for one draw |
| T7 MeshBlocks | core-20261202-211852-209ffab | 2^3 MeshBlocks of 16 cells against one: largest relative difference of the fields 0 in five dumps |
| T8 cost | the eight-seed sets | 99 to 104 s per run (41 cycles, 32^3, one core) in both: no difference resolved |
| T9 ensemble mean within a lattice orbit (`sf_tt2_mean`, 16 cells, noise_nmax2 = 9, t = 1.2) | core-20261202-205712-484c641 | spread of the mean even TT power: 5.9e-3 to 1.04e-2 with one draw, at most 6.8e-16 with two; shell means two over one 0.997 to 1.0005 |
| `sf_tt2.Reference(draws="independent")` against the two-draw runs of seed 20261202, slice and with the kicks | core-20261202-215228-320a4fb (figure looked at) | delta phi: 1.7e-9 (SR), 5.2e-11 (US) on the slice, 2.9e-7 and 3.0e-7 at t = 0.98, 2.0e-7 and 3.5e-6 at t = 1.96; delta Pi 1.8e-12, 6.2e-12, then 6e-7 to 2e-5: the level of the one-draw reference |
| tensor sector | core-20261202-211856-c3c6ba7, reading core-20261202-213133-2e85ffe | gt_ij of the slice against the twin (`sf_tt2.Reference(draws=...)`, dof 257, 258): 2.0e-7 (one draw 2.2e-7); mesh sums over the realisation's linear sums 1.000000 at t = 0 and 1.0026, 1.0047 at t = 1 (one draw 1.0029, 1.0039) |
| kick option, inflection deck with both sectors to t = 1.26 | core-20261202-212411-b517f05 | <\|M\|/[M]>: 1.057e-5 without, 1.938e-6 with `true` and with `time` (one draw 1.082e-5 and 2.152e-6). The box mean <M_x> is not changed by the option in either ensemble (-2.04e-12 with one draw, +1.98e-13 with two) |
| several fields, `mf_double_quadratic` to t = 1 | same | constraints of the slice: <\|H\|/[H]> 6.6e-12, <\|M\|/[M]> 8.8e-6 (one draw 6.2e-12, 8.1e-6); <M_x> at t = 1: -2.6e-14 against -8.9e-13 |

Formula against the knowledge base's model problem (massless field in de Sitter, sharp
crossing at sigma = 1, 16 cells; run core-20261202-203436-2d243d9): one-draw mean 0.5947 and
0.4901 of the local size (the knowledge base's 0.5947, 0.4901); two-draw scatter of formula
(2) 0.0718 and 0.0372 (its Monte Carlo 0.073, 0.037).

### 6a. The final build (published executables, source commit in `COMMIT`)

- Regression against release core-v0.12 (`regress_v04.py`, twelve set-ups, run
  core-20261202-213914-6f3f4cc, figure core-20261202-214922-47da6c3 looked at): 75 of 75 items
  identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4,
  c5 10). No regression set-up has a table potential (the one change without an option of
  the union, from core/defects).
- T1 on the published `athena_cpu` (run core-20261202-214739-33af1ad; comparisons
  core-20261202-214904-ee33bb5 and core-20261202-214907-78ca5e3 against the union build's
  core-20261202-205226-483a350): option absent 8, 8, 12 files identical (SR32, US32, UT32);
  `noise_draws = pair` the same.
- T5 on SR32 and US32 to t = 2 (run core-20261202-211849-a03fdf4, reading
  core-20261202-214916-a6aa0d7): `equal` writes 9 of 9 dumps of the one-draw run to the byte.
- Card: not run. Queue entry q0171 (`core-nd-card`, priority 2); processor twins and their
  rounding realisations core-20261202-214547-30ca8ce; the judging script was run with one
  processor realisation in the place of the card (core-20261202-214932-a3cd093: it runs, and
  the rounding spread of J_x between two processor realisations is 1e-9 of its scatter).

## 7. Not done, not tested

- `noise_level = 2` and `noise_mode_eq = mesh`: stopped (section 5).
- Several fields: no twin predicts the coefficients mode by mode, so the keys of the second
  draws of quantum modes 2 to 4 (259 to 261) are checked by no comparison; what is tested is
  the control (bytes of `pair`), the constraints of the slice and the net momentum of one
  two-field run. Three and four fields were not run.
- The members `pi` and `flow` of the kick option with two draws; `noise_tensor_mode_eq =
  lattice` with two draws; `<problem> slice_window = false`; 64 cells and more; cards (one
  queue entry, section 9).
- The delta-N statistics, criterion (V) and the F4 residual in pairs of runs: Track E
  (decision 0079 item 2(d)).
- `sf_tt2_mean`: the parts ":re", ":im" are built and used in T9; the comparison of its
  ensemble mean with seed means of runs (the R2 of the one-draw reference) was not repeated
  with two draws, and `shell_variance` was not checked with the doubled set.

## 8. How to run a pair that differs in the ensemble alone

Take any stochastic deck; add the line `noise_draws = independent` to its `<scalar_field>`
block for one member and nothing (or `pair`) for the other; same seed, same mode files.
(A fresh start refuses a key the deck does not hold, so the line goes into the deck, not on
the command line.) Examples: `problems/scalar/sr_stochastic_draws.athinput`,
`usr_stochastic_draws.athinput`, `usr_stochastic_tensor_draws.athinput` against the decks
without `_draws`. For the box mean of the momentum constraint add `con_signed = true`
(columns 22 to 24 of `.sf.con.hst`). The prediction of a run's first-order fields with its
draws: `sf_tt2.Reference(draws="independent", ...)` (`sf_tt2.model_from_deck` reads the
option); the ensemble mean: `sf_tt2_mean.from_deck` (it makes the two parts per degree of
freedom when the deck says independent).

## 9. Card check

One queue entry at priority 2, q0171 (`core-nd-card`): `tracks/core/analysis/noise_draws/
card.list` (a copy in the published directory), four cases at 32 cells to t = 1: the slow-roll
deck without the option (the baseline of the rule), the slow-roll and inflection decks and
the deck with both sectors with two draws. Prediction and judging rule: journal entry 8.
Judge with
`python3 tracks/core/analysis/noise_draws/nd_card.py <out> --card <directory of the batch>
--proc /data/haiyangw/nrpic/scratch/core/core-20261202-214547-30ca8ce` (registered).
