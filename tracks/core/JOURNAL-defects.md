# Journal of the source item "defects" (branch `core/defects`, slot `wt/core-s8`)

Batch 65, 2026-12-02, one Fable session. Task: decision 0075 items 3, 5, 6; `NEXT_SOURCE.md` on
`origin/core/nrpic`, table "ONE ORDER after batch 64", items 16 and 17; Track E's reproducer
`track/E-stoch-inf:tracks/E-stoch-inf/future/f8/README.md`; the second agent's requests 1 to 3
(`track/E-stoch-inf:tracks/E-stoch-inf/tt2/check/README.md`, section Requests). Labels: [VERIFIED]
read at the locator or measured in the run named, [JUDGEMENT], [TO VERIFY].

## Entry 0 (16:20Z): state

`git switch -c core/defects origin/core/tracks-acf`, then `git merge main` (c7a0e96bf) and
`git merge origin/core/tt-second-order` (ad5d84f70): clean, no conflict. The branch is release
core-v0.12 plus `deposit_cap_spread`, `adm_mass_*`, the finder warning (tracks-acf, source d613eaa1)
plus the Python reference `sf_tt2`. The lead's reproducers of batch 64 (`analysis/flat_defect/`,
`analysis/filter_faces/`) are copied from `origin/core/nrpic` unchanged (the same blobs, so a later
merge is silent). No pause flag at 16:20Z.

## Entry 1 (16:35Z): design of item A, the table potential

### 1.1 What the code does now [VERIFIED by reading, `scalar_field/scalar_field.hpp` 96-116]

With s = (phi - phi_min)/h, n = int(s), t = s - n, node values f0, f1 and node slopes D0, D1:

    V   = (2t^3 - 3t^2 + 1) f0 + (t^3 - 2t^2 + t) h D0 + (-2t^3 + 3t^2) f1 + (t^3 - t^2) h D1
    V'  = ((6t^2 - 6t) f0 + (3t^2 - 4t + 1) h D0 + (-6t^2 + 6t) f1 + (3t^2 - 2t) h D1)/h
    V'' = ((12t - 6) f0 + (6t - 4) h D0 + (-12t + 6) f1 + (6t - 2) h D1)/h^2     (several fields only,
                                                              `scalar_field_multi.cpp` 143-152)

V' is a difference of two products of size |a| V0 divided by h: an error eps V0/h whatever V' is, and
with the products fused into a multiply-add (GCC `-ffp-contract=fast`, nvcc `--fmad=true`) the two
equal node values of a flat table no longer cancel (the lead's FD-5, run
core-20261202-141821-e29ec70). V'' has the same weakness with 1/h^2: eps V0/h^2 = 1e-17/2e-19 ~ 50
for Track E's flat table (h = 4.49e-10), against a true value of zero [JUDGEMENT from the formula;
the mass matrix of the mode equations of several fields reads it]. V itself has no such weakness (an
error eps V0, relative eps), but in the old form a flat table gives V0 (1 + O(eps)) that changes
with t.

### 1.2 The form in differences

Let df = f1 - f0, m = df/h (the secant slope), e0 = D0 - m, e1 = D1 - m. The same cubic is

    V   = f0 + t df + h t (1 - t) ((1 - t) e0 - t e1)
    V'  = m + (1 - t)(1 - 3t) e0 + t (3t - 2) e1
    V'' = ((6t - 4) e0 + (6t - 2) e1)/h

Check: t^2(3-2t) + t(1-t)(1-2t) = t, so the m-part of the value is t h m = t df; the coefficients of
V' sum to 6t(1-t) + (1-t)(1-3t) + t(3t-2) = 1, so the m-part of V' is m; and
(6-12t) + (6t-4) + (6t-2) = 0, so V'' has no m-part. [VERIFIED by expanding; the Python twin's test
compares the two forms on a cubic to rounding, entry 3.]

Properties:
- df = f1 - f0 is one subtraction of two table entries: nothing to contract, and exact (Sterbenz)
  when f0/2 <= f1 <= 2 f0, which every resolved table of one sign satisfies. m = df/h is a division,
  e0 = D0 - m a subtraction of a quotient: no product, so no multiply-add can be formed there.
- A flat table (f0 = f1, D0 = D1 = 0): df = 0, m = 0, e0 = e1 = 0 exactly, so V' = 0 + c0*0 + c1*0 =
  0 and V'' = 0 exactly, with or without contraction of the remaining products, on processors and on a
  card; V = f0 + t*0 + (...)*0 = f0 exactly.
- A table that is not flat: V' = m + corrections of size h V''; the error is eps |V'| + eps h |V''|
  from the arithmetic, plus what the file itself carries: node values written in decimal are rounded
  to eps V0, and a difference of two of them divided by h is uncertain by eps V0/h whatever form is
  used. That part stays (the interface text tells deck writers to tabulate V - V0 with `v_offset`).
- The lead's proposal (b), subtracting the first node value at load, is NOT done: with df formed
  first it changes nothing in V' and V'' and would only move the rounding of V; one change fewer.

### 1.3 The index

s = NaN fails both `s <= 0` and `s >= smax`, and `static_cast<int>(NaN)` is INT_MIN on x86 (the
lead's FD-6). New order of the branches: `s <= 0` (lower tangent), `s >= smax` (upper tangent),
`s > 0` (inside: n = int(s) clamped to [0, ntab-2]), else (NaN) V = V' = s without reading the
table. Infinite phi takes a tangent branch. The second derivative returns NaN for NaN in the same
way. No input can index outside [0, ntab-1].

### 1.4 The lockstep data

The host vector y0 of the lockstep (time, background, mode functions; the tensor block; the mode
matrices of several fields) is integrated inside the stages; the guard tests mesh fields after the
cycle and never sees it (FD-6). New: `ScalarField::NoiseLockstepCheck` (own file
`scalar_field/scalar_field_lockstep.cpp`), called by `NoiseStage` before the right-hand side of the
lockstep is formed (the state y0 of the stage) and after it (yrhs). When an entry is not finite and
`<z4c_guard> stop_nonfinite` is on (the default): one message with the stage, the first entry, the
background; the guard is TOLD (`nrpic::GuardTell`, new, `particles/nrpic_guard.cpp`) and stops the
run at the end of this cycle in its usual way (report on the screen and in `<basename>.guard.txt`,
the outputs once more, exit status 3); for the rest of the cycle `NoiseStage` forms nothing new (the
fields of the kicks keep the values of the last good stage), so no stage evaluates the model at a
state that is not a number. With `stop_nonfinite = false` nothing is told and the run goes on as
before (but cannot fault in the table any more). A told stop is honoured at the end of the cycle
whatever `check_dcycle`.
Entries that are a record only are not tested: with `noise_level` 1 or 2 the Friedmann background
y[1 .. 2 nfields + 1] is integrated as a diagnostic beside the box means (a healthy run whose
diagnostic leaves the domain of the square root must not stop: bytes of analytic runs).
This acts without an option for every potential: a run with an analytic potential that reaches a
non-finite lockstep vector now stops at the end of that cycle (before: one cycle later through the
fields if the kicks were on, never if they were off). Runs that stay finite keep their bytes.

### 1.5 Several fields, Python

`SfMultiPotentialEval` calls `SfPotentialEval` per field (rows 2f, 2f+1): fixed with it.
`SfPotentialD2` (table branch) is rewritten as in 1.2. `python/nrpic/` holds NO twin of the table
potential today (`scalar_field.potential` raises for any kind but the four closed forms; grep of
`python/nrpic` for table, Hermite: nothing) [VERIFIED by reading]. A twin is added in the new form,
`scalar_field.potential("table", table_file=... | table=(phi, V, dV))` and `potential_d2`, so that
`sf_multi.Potential` takes a table field too; its test is new, no existing twin test changes.

### 1.6 Predictions (before any build or run of this session)

- A-T0 twin (`analysis/defects/t_twin.py`): flat table: V' == 0.0 and V'' == 0.0 exactly and
  V == V0 exactly at 10^4 points; the old form (same file, for comparison) gives |V'| up to
  ~eps V0/h ~ 1e-8 only when its products are fused (numpy does not fuse: there the old form gives 0
  on a flat table; with `math.fma` (Python 3.13) or a C snippet built with `-ffp-contract=fast` it
  does not; I use a C snippet with the compiler of the build). A cubic is reproduced by both forms,
  new form to 4 eps relative in V'. NaN returns NaN. Refuted if the new form gives a non-zero slope
  on the flat table under contraction.
- A-T1 flat deck Z0 (`analysis/flat_defect/run_flat.sh`) on the new processor build, contraction on:
  rms step residual of <Pi> against the free decay below 1e-20 (the lead's zero-table case gave
  1.46e-22); no sign change; and the history of Z0 equals the history of Z1 (zero table with
  `v_offset = V0`) byte for byte, because both now evaluate V = V0 and V' = 0 exactly. Refuted if a
  residual above 1e-20 or a differing byte remains.
- A-T2 case K0 (kicks on) on the new build: exit status 0 at t = 1, every field finite, step
  residual of <Pi> ~ 1e-22 (the lead's K1: 2.5e-22).
- A-T3 a deck driven to a non-finite state (the flat deck with `noise_mode_scale = 1e12`): exit
  status 3, a guard report, no signal 11. Which test fires first (lockstep or fields) I do not
  predict; I expect the lockstep (the mean lapse of the mesh enters its right-hand side in the stage
  after the mesh has overflowed).
- A-T3c the index alone: the table wave deck of `analysis/scalar/test1_wave.py` with `problem/phi0 =
  nan`: release core-v0.12 ends with signal 11 at start-up; the new build ends with status 3 (guard
  at the initial data). Refuted if the new build faults or the release does not (then my reading of
  the start-up path is wrong, and the test is not one).
- A-T4 regression: the 75 items of `regress_v04.py` against `.work/build_cpu_v12`: 75 identical (no
  item holds a scalar field [VERIFIED by reading the case list: geo, boris, dep, east, os, jeans,
  binary, c1-c5]). The decks of `problems/scalar/` (all analytic potentials, 8 cycles): every file
  identical. Table decks (the wave test's table case, the multi-field deck with a table field, the
  flat decks): bytes change.
- A-T5 size of the change on Track E's table decks (`run_fd9.sh`: f11 pa_s1, f4 R32b, homogeneous):
  max |Pi_b(new) - Pi_b(v12)|/max|Pi_b| within a factor 3 of the lead's release-against-no-contraction
  numbers (9.4e-12 and 3.1e-12), i.e. below 3e-11; the two analytic decks of that script 0 exactly.
- A-T6 card against processor (card list, one queue entry): flat deck Z0 on the card build: <Pi>
  on the free decay with a step residual below 1e-20 (exact zero slope on the card too); a sloped
  table deck: card minus processor of Pi_b within the spread of two processor realisations with
  the step changed by 1e-12 either way, times 10.

## Entry 2 (16:40Z): design of item B

`deposit_cap_spread = shape` with the linear cloud: the shape function is one degree below the
assignment function, a cube with sharp faces, and the deposit has sheets of +47 per cent (run
core-20261202-112116-314c2c7, tracks-acf). Decision 0073 item 2(a): stop instead of the note. The
read of the option in `particles/nrpic.cpp` (lines 322-330 of the branch) becomes a fatal error with
one line that names pcs and tsc. Prediction B-T1: cic + shape ends at start-up with exit status 1
and that line; B-T2: pcs + shape on `problems/tests/deposit_cap_spread.athinput` gives the bytes of
the executable `scratch/core/exe/core_tracks-acf/athena_cpu`; B-T3 is A-T4 (option absent: 75/75).

## Entry 3 (16:45Z): outcomes of A-T0 to A-T3c and of B; one more prediction

Processor build `.work/build_cpu_defects` (source 9a9dbc095; g++ 11.4, `-O2 -g`, Kokkos Serial, the
flags of the release builds, contraction on). Figures looked at: `fig_twin.png`, `fig_defects_a.png`
(entry 4 says what they show).

- **A-T0**, run core-20261202-163352-77c969a (the first attempt core-20261202-163332-9a9dbc0 ended
  FAILED on check 3 only: my criterion expected -inf at phi = -inf, but the lower tangent of the
  test cubic has slope -1.55, so +inf is right; the criterion was corrected, nothing else).
  **HELD**, 7 of 7 checks: twin on Track E's flat table (h = 4.49e-10, V0 = 0.11937): V' = 0, V'' = 0,
  V = V0 exactly at 10^4 points; compiled with `g++ -O2 -march=icelake-server -ffp-contract=fast`
  on flat nodes: the form of core-v0.12 gives V' != 0 at 20000 of 20000 points, up to 3.09e-8, and
  V'' up to 275 (true value 0); with `-ffp-contract=off` it gives 0; the form in differences gives
  0 at every point under both. Sloped table with the same h (exact rational reference): error of V'
  3.1e-8 (old, contracted), 8.4e-8 (old, not contracted) against 1.1e-19 (new, both), with
  |V'| = 4.1e-4; error of V'' 275 and 787 (old) against 3.5e-10 (new), with |V''| = 4.5e3.
  So the old form is wrong at the level eps V0/h = 5.9e-8 with or without contraction (as the lead
  wrote), and the new one at eps |V'|.
- **A-T1 HELD**, run core-20261202-163358-96eabec, reading core-20261202-163915-9b86370: new build,
  Z0: rms step residual of <Pi> 1.46e-22 (max 5.6e-22), no sign change, 52 rows to t = 1; the 12
  output files of Z0 equal those of Z1 (zero table with `v_offset`) byte for byte. Release
  core-v0.12 on Z0 in the same run: rms 1.11e-10, five sign changes (the lead's FD-0 numbers).
- **A-T2 HELD**: new build, K0 (kicks on): exit status 0 at t = 1, finite, residual 2.52e-22 (the
  numbers of K1). Release on K0: signal 11 (status 139) after t = 0.746, <Pi> = 1.9e82 in its last row.
- **A-T3 HELD for the status, the lockstep test NOT exercised**: N0 (`noise_mode_scale = 1e12`)
  ends with status 3 at cycle 2 on the new build AND on the release, both by the guard's own test
  ("non-finite values in the evolved fields"): the mesh overflowed in a cycle whose lockstep data
  were still finite. My expectation that the lockstep test fires first was wrong; the deck does not
  test the new stop. A deck that does is J0 below.
- **A-T3c HELD in its first half, FAILED in its second**: table wave deck with `problem/phi0 =
  nan`: release: signal 11 at start-up (status 139); new build: no fault. But the new build does
  not stop either: it runs to t = 10 with <phi> = nan and status 0, because the deck is a test
  field in flat space and the guard tests the fields of the spacetime solver only, not the scalar
  field's own. That gap of the guard is older than this session and is not closed here (named in
  the changelog draft under "not done").
- **A-T4 (table decks)**: closed-form quartic wave deck: the release's bytes (1 file). Table wave
  deck (quartic table, 2001 nodes, t = 10, 320 cycles): `kg.sf.hst` changes; <phi> and <Pi> move by
  3.0e-14 and 3.1e-14 of their maximum (the table against the closed form: 9.1e-10 and 1.7e-9, the
  interpolation error, on both builds). Two fields with field 2 a table: history and dump change;
  <phi2>, <Pi2> move by 1.0e-14 and 2.5e-14.
- **B-T1 HELD**: cic + shape ends at start-up with status 1 and the line "<particles>
  deposit_cap_spread = shape needs deposit_shape = pcs or tsc: ..." (`nrpic.cpp` line 329).
  **B-T2 HELD**: pcs + shape, 4 cycles of `problems/tests/deposit_cap_spread.athinput` with the
  blob of the tracks-acf tests: 7 files identical to `scratch/core/exe/core_tracks-acf/athena_cpu`.

### Prediction J0 (16:47Z, before the run)

Flat deck of Track E, kicks on, with a table whose node values alternate by one unit in the last
place (1.39e-17): the secant slope between the nodes is +-3.1e-8, of the size the contraction gave
core-v0.12 on the flat table (up to 3.1e-8, A-T0), but now a property of the data, which no form of
the arithmetic removes. Expected: the run blows up as the release did on the flat table (FD-7), the
host lockstep vector becomes not a number (the lead's gdb trace of FD-6), and the new build ends
with status 3 with the reason "the lockstep data of the stochastic sources of the scalar field
(host) are not finite" in `f8.guard.txt`; the release ends with signal 11. Refuted for the new stop
if the reason is the fields' (then again the mesh went first and the lockstep test stays
unexercised), and for the test as such if the run survives to t = 1.

### Predictions of the regression and of FD-9 on the new build: entry 1.6 (A-T4, A-T5), unchanged.

## Entry 4 (16:44Z by `date`): J0, the figures, the card clauses

Correction of times: the headings of entries 1 to 3 (16:35Z, 16:40Z, 16:45Z, 16:47Z) were written
by estimate and are late; by the commits the design (entries 1, 2) was written at 16:27Z, entry 3
and the prediction J0 at 16:40Z. The order is as written: design before the build, every
prediction before its run (run ids carry the times).

- **J0 HELD** (run core-20261202-164050-624d354, case new_J0; still running its other cases at
  16:44Z): with the table whose node values alternate by one unit in the last place and the kicks
  on, the new build ends with status 3 at t = 0.785 (cycle 40); `f8.guard.txt`: "reason: the
  lockstep data of the stochastic sources of the scalar field (host) are not finite", "entry 1 of
  220 (phi_b) is -nan at stage 4 of the cycle that started at time 7.657632093125121e-01, cycle
  39", with the fields of the mesh non-finite in the same cycle (258651 values). Stage 4 is where
  the lead's gdb trace of the release had the fault (FD-6). The release on the same table: entry 5.
  This is also the statement for deck writers: a table with rounding noise of eps V0 in its node
  values on a spacing of 4.5e-10 is a different potential (slope +-3e-8), which the code now
  evaluates as given; a flat or nearly flat potential is to be tabulated as V - V0 with `v_offset`.
- Figures looked at: `fig_twin.png` (run core-20261202-163352-77c969a): left, V' of the old form on
  flat nodes under contraction scatters between +-3.1e-8 in steps that widen towards t = 1/2, the
  uncontracted old form and the new form lie on zero; right, on the sloped table the old form's
  error lies at 1e-9 to 6e-8 under the line eps V0/h, the new form's at 1e-19 or exactly zero
  (drawn at the floor of the axis). `fig_defects_a.png` (run core-20261202-163915-9b86370): left,
  <Pi>/<Pi>_0 of the release zig-zags through zero from t = 0.2 while the three new cases lie on one
  decaying curve; right, step residuals at 1e-11 to 1e-10 (release) against 1e-24 to 1e-21 (new).
  Both figures have their y-labels cut at the top and a legend over data in the right panel of
  `fig_twin.png`: cosmetic, not corrected.
- Item C, unit checks of `sf_tt2` after the docstring change: 30 of 30 hold (run
  core-20261202-164241-f5301d8, "failed: none").

### Card check, predictions (before the queue entry)

One batch entry, list `analysis/defects/card.list`, executable `scratch/core/exe/core_defects/
athena_gpu` (source 9a9dbc095, `scripts/build_gpu.sh`, nvcc 12.6, whose default contracts products
into multiply-adds), processor twin `card_cpu.sh` with `athena_cpu`, judge `card_judge.py`.
- K1 `k1_flat` (the flat table, homogeneous): on the card the rms step residual of <Pi> against the
  free decay is below 1e-20, no sign change, t = 1 reached; <Pi> of card and processor agree to
  1e-12 of its maximum. Refuted if the card shows a residual above 1e-20: then the form is not
  safe against the card compiler's contraction and the claim "on processors and on a card" falls.
- K2 `k2_kicks` (kicks on): status 0, finite to t = 1, residual below 1e-20 (the kicks of this deck
  have no homogeneous part).
- K3 `k3_wave` (quartic table, 320 cycles) and `k3_mf` (two fields, field 2 a table): card minus
  processor of <phi>, <Pi> (<phi2>, <Pi2>) within ten times the larger difference of two processor
  realisations with `cfl_number` changed by 1e-12 either way (floor 1e-13 relative).
- K4 `k4_jitter` (the J0 deck): the batch records status 3; a guard file with a reason (lockstep
  or fields: the order of the two inside the cycle may differ on a card); the last history row
  between t = 0.6 and 0.95; no fault.
- K5 `k5_cic`: the refusal line of item B, no cycle run.
Cost asked: 0.2 card-hours (six cases of seconds to a minute each).

## Entry 5 (16:50Z by `date`): regression, the release on J0, the judge, item C, item D (design only)

- **A-T4 HELD for the 75 items**: `regress_v04.py` against `.work/build_cpu_v12`: REGRESSION PASS
  (run core-20261202-164054-2a7f21b, still running its second part, the decks of
  `problems/scalar`: entry 6).
- **J0, the release half FAILED**: I predicted that release core-v0.12 ends with signal 11 on the
  jitter table with the kicks on; it ran to t = 1 with status 0 (case old_J0 of run
  core-20261202-164050-624d354). So the blow-up is not a property of "a slope of 3e-8 of either
  sign" as such: the release on the exactly flat table faults (its own rounding pattern), the new
  build on the jitter table blows up at t = 0.77, the release on the jitter table survives one
  unit of time. Which trajectories cross Pi_b = 0 with an eps2 large enough is not predicted by
  me; what the test establishes is only the new stop (status 3, reason and entry named, no fault).
- **Judge of the card check tested** with the processor twin in the card's place (run
  core-20261202-164804-85456c7; the first attempt -164736-e67a749 failed on the JSON of a numpy
  bool): the six clauses evaluate; the spread of the two processor realisations of K3 is 1.5e-11
  and 2.3e-11 (wave: <phi>, <Pi>) and 4.8e-12 and 5.7e-12 (two fields), so the card bounds are
  1.5e-10, 2.3e-10, 4.8e-11, 5.7e-11. Twin run core-20261202-164505-459c4c1 (statuses 0, 0, 0, 0,
  3, 1 as predicted for the processor). Card entry: q0168, waiting at 16:47Z; NOT judged here.
- **Item C** (commit "tt_second_order: ..."): request 1: the u2 stencil leak is NAMED as the cause
  of the 2.0e-3 floor on 16 < |n|^2 <= 64 with the second agent's test (3.2e-4 with the run's own
  u2, 1.96e-3 without; its run E-20261202-144010-09dd8cd), not included in `sf_tt2` (section 10 of
  the interface text says so); request 2: (G.1) with stencil symbols DEFINES the Poisson-gauge
  field, the difference to (9.1) is quoted as its lattice uncertainty (9.8e-2, 1.3e-4, 2.0e-6 at
  N = 16, 32, 64 on plane waves; up to 6.3e-3 of X on a dump; the second agent's numbers, not
  rerun by core); U6 is stated as a test with continuum symbols (read in `t_unit.py` lines
  303-304); request 3: the leak sentence of section 7 and the matching item of section 8
  corrected. The 30 unit checks hold (run core-20261202-164241-f5301d8). Its figure
  `fig_tt2_unit.png` was not looked at in this session (the module's code did not change; the
  lead looked at the same figure of run core-20261202-141530-f0cdc55).

### Item D: the source filter at level faces. Design and tests; NO source in this session

Why it is not conservative [VERIFIED by reading `particles/nrpic.cpp` 1401-1455 and the header of
`particles/nrpic_levelface.cpp`; the size by the lead's run core-20261202-141944-8243fba]:
`NrpicFilterPass` applies the 27-point product (w1, w0, w1)^3 on every MeshBlock in one sweep,
with ghost cells filled once: by copy on a level, by restriction (the coarse side sees the mean of
eight fine cells) and by prolongation (the fine side sees interpolated coarse values) across
levels. With w0 + 2 w1 = 1 each one-dimensional factor is u_i + w1 (u_{i+1} - 2 u_i + u_{i-1}), a
difference of the fluxes F_{i+1/2} = -w1 (u_{i+1} - u_i). On one level a face has one flux and the
sum over the mesh is kept to rounding (1.1e-14). At a level face the flux is computed twice, by
the coarse block from restricted data and by the fine blocks from prolonged data, and the
smoothing length is the cell of the level, so that the flux per area is four times larger on the
coarse side: no flux is consistent with both, exactly the situation of the compensation pass
before core-v0.9. In addition the edge and corner ghosts of the one-sweep product are not the
intermediate values of three directional sweeps there. The sum of u dV changes by the mismatch
times the face area: 1.4e-4 to 6.5e-4 of the integral in the lead's flat-space test.

Design: `<particles> filter_level_faces = conservative` (absent or `legacy`: today's pass and
today's bytes; decision 0075 item 6). With it, on a mesh with more than one level, each pass of
`NrpicFilterSources` is done in flux form, direction by direction, by the machinery core-v0.9
built for the compensation: `NrpicCompensateLimited(c, c2, lim)` forms u - c d2 u + (c2/16) d4 u
per direction and `NrpicCompensateLevelFaces` lets the coarse cell at a level face give back its
own flux and take one eighth of the sum of the four fine fluxes. A binomial pass is c = -1/4,
c2 = 0, lim = 0; the filter's compensation pass with the weights (-c, 1 + 2c, -c) is c itself. So
the change is a branch in `NrpicFilterSources` and the read of the option, no new kernel. The fine
side's flux is the one kept, as in core-v0.9. On a mesh with one level the option takes the old
pass (the product of three sweeps equals the one-sweep product only to rounding, and one level
must keep its bytes).
[TO VERIFY by reading before coding, not read in this session: that `NrpicCompensateLimited` with
lim = 0 treats the ten components alike; that it exchanges ghosts between its directional sweeps;
its sign convention for c; that the face correction covers the faces of `<particles_amr>` meshes
after a regrid.]
Not covered by the design: a level face between MPI ranks (as for the compensation); the metric
weight (the filter acts on E, which carries 1/sqrt(gamma): the proper-volume integral is kept only
where sqrt(gamma) is uniform over the stencil; filtering E sqrt(gamma) would be a second option);
cost (three sweeps and three ghost exchanges per pass instead of one and one).

Tests for the session that codes it (each with a prediction written first): (1) the lead's FF-S
(`analysis/filter_faces/run_ff.sh`: two static levels, flat space, nfilter 2 + compensation):
|int E_filt/int E - 1| below 1e-13 at every cycle with the option, 1.4e-4 to 6.5e-4 without; (2)
the same with three static levels; (3) with `<particles_amr>` across a regrid; (4) one level:
every output byte for byte equal with the option on and off; (5) a run continued with `-r` equal
to the uninterrupted one (the filter has no state of its own); (6) 75 of 75 with the option
absent; (7) cost per deposit on a card with the option on and off; (8) Track A's P0 data: filtered
against unfiltered integral, split into the part the option removes and the part of the metric
weight. Posts to A, C, D and F follow that session, not this one.

## Entry 6 (17:10Z by `date`): A-T5, the decks of problems/scalar, disk, close

- **A-T5 HELD** (run core-20261202-164050-624d354 closed completed, every case status 0; reading
  core-20261202-170813-59b655b against the lead's runs core-20261202-142340-704889d (release) and
  -142402-83d4fe9 (no contraction); `fig_fd9_new.png` looked at): max over the rows of
  |Pi_b(new) - Pi_b(other)|/max|Pi_b|, and the same for <Pi>:

  | deck (homogeneous, noise_mode_scale = 0) | new against release | new against no contraction |
  |---|---|---|
  | f9_usr32 (inflection), 214 rows to t = 10.44 | 0 and 0 exactly | 6.0e-15 and 2.1e-14 |
  | f9_sr32 (quadratic), 205 rows to t = 10 | 0 and 0 exactly | 2.0e-15 and 5.4e-13 |
  | f11 pa_s1 (table), 124 rows to t = 6 | 6.8e-12 and 6.8e-12 | 9.1e-12 and 9.0e-12 |
  | f4 R32b (table), 77 rows to t = 5.97 | 4.8e-12 and 2.1e-12 | 4.8e-12 and 4.0e-12 |

  Predicted: tables below 3e-11, closed forms exactly 0 against the release. Both held. The figure:
  the two closed-form decks lie on the floor of the axis (exact zero); f11 scatters between 1e-13
  and 7e-12 from the first row; f4 R32b is exactly zero up to t = 2.5 and jumps to 4.8e-12 at its
  kink, then falls (a straight line because its history has a row every 8 cycles). Why f4 R32b is
  exactly zero before the kink I did not look up [TO VERIFY: the field is then on a tangent beyond
  the table's end or on nodes where both forms are exact].
- **Decks of `problems/scalar`** (second part of run core-20261202-164054-2a7f21b, closed
  completed): 68 files identical between release and new build, none differing, none present in
  one run only. The script's verdict line says FAIL because `noise_ms` ends with status 1 under
  BOTH executables as the script calls it (nothing of it is compared; cause not looked up
  [TO VERIFY]); `flrw_dust_field` is not run (needs a particle file), as in earlier releases.
  So: every closed-form deck that ran keeps the bytes of core-v0.12; one deck was not compared.
- Disk (registered reading core-20261202-170817-6e62827, MB): regression run -164054-2a7f21b 7864;
  run -163358-96eabec 805; `exe/core_defects` 378; run -164050-624d354 320; the twin -164505-459c4c1
  20; the rest 1 each; in the worktree `.work/build_cpu_defects` 1107 and `.work/build_gpu_defects`
  281. `tracks/core/DISK.md` has the section.
- Shared source lines touched (for the merge): `scalar_field/scalar_field.hpp` (the table branch of
  `SfPotentialEval`, the new `SfTableD2` after it, two members after `noise_ready`);
  `scalar_field_multi.cpp` (the table branch of `SfPotentialD2`, now one call);
  `scalar_field_noise.cpp` (one hook at the top of `NoiseStage`, one at the end of `NoiseUpdate`);
  new `scalar_field_lockstep.cpp` and its line in `CMakeLists.txt`; `particles/nrpic_guard.cpp`
  (two members of the state, `GuardStopsNonfinite`, `GuardTell`, three places in `GuardCheck`);
  `particles/nrpic_cosmo_ext.hpp` (two declarations); `particles/nrpic.cpp` (the note of
  `deposit_cap_spread` at lines 322-333 became a fatal error); `python/nrpic/scalar_field.py` (the
  table twin before `potential`), `python/nrpic/sf_tt2.py` (docstring of `poisson_terms`).

### Handoff (for the lead of core; this slot keeps no HANDOFF.md of its own)

- Pending card run: queue entry **q0168** (`core-defects-card`, priority 2, 0.2 card-hours asked,
  list `analysis/defects/card.list`, executable `scratch/core/exe/core_defects/athena_gpu`).
  When it has run: `harness/bin/nrpic-run finish <its run id>`, then registered
  `python3 tracks/core/analysis/defects/card_judge.py <card run dir> /data/haiyangw/nrpic/scratch/core/core-20261202-164505-459c4c1 '$NRPIC_RUN_DIR'`
  and look at `fig_defects_card.png`; clauses and what refutes them: entry 4.
- Not done: item D (design and tests: entry 5); the guard's test of the scalar field's own
  variables; the u2 term inside `sf_tt2`; why `noise_ms` does not start in `decks_bytes.py`; why
  f4 R32b is exactly unchanged before its kink.
- No local run of this session is open; nothing writes into the worktree.

## Entry 7 (2026-12-03 03:06Z, release session of batch 72): the card check q0168 judged as written

q0168 (job 6121, COMPLETED) closed as run core-20261203-014316-d193272 (`nrpic-run finish` says
"failed (exit 3)" because the batch's last statuses are k4_jitter rc=3 and k5_cic rc=1, both the
predicted stops; k1 to k3 rc=0). Judged with `card_judge.py` as entry 6 names it (run
core-20261203-030436-bb3a1ab; `fig_defects_card.png` looked at: every step residual of <Pi> lies
below the 1e-20 line, the card's at 1e-26 to 1e-24 (k1) and 1e-23 to 1e-22 (k2); the card minus
processor curves of K3 lie two orders and more below the step realisations).

- **K1 FAILED as written** in its last part: "<Pi> of card and processor agree to 1e-12 of its
  maximum": 1.026e-12. The other parts hold: rms step residual 3.7e-25 (bound 1e-20), no sign
  change, t = 1 reached, finite.
- K2 HELD: status 0, t = 1, finite, residual 3.4e-23, no sign change (card against processor
  1.9e-12, which this clause does not bound).
- K3 HELD: k3_wave <phi> 6.2e-14 and <Pi> 6.7e-14 against bounds 1.5e-10 and 2.3e-10; k3_mf
  <phi2> 1.3e-14, <Pi2> 1.2e-14 against 4.8e-11, 5.7e-11.
- K4 HELD: status 3, guard file with the lockstep reason, last time 0.785, no fault.
- K5 HELD: the refusal line "deposit_cap_spread = shape needs deposit_shape", no cycle run.

Under decision 0063 item 2 the branch is HELD FOR RULING on its own clause K1, besides standing on
core/tracks-acf, whose check q0163 also failed its K1 (JOURNAL-tracks-acf.md entry 5). No cause is
named for the 1.026e-12; the processor realisations of K3 were not made for k1_flat, so the clause
has no rounding yardstick of its own [JUDGEMENT].
