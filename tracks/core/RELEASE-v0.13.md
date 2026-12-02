NOT RELEASED: CARD CHECK MISSING; TRACK E CHECK PENDING

# Release candidate core-v0.13: branch core/kick-order2 (`<scalar_field> noise_kick_consistent`) on top of core-v0.12

Prepared by the session of source item kick-order2, second round (core, batch 59,
2026-12-02), in slot 7 (`wt/core-s7`, branch `core/kick-order2`). Not merged, not tagged,
nothing published under `core_nrpic_v13`. Two conditions are open (decision 0069 item
2(f), decision 0063 item 2): the card check (queue entry q0156, clauses written before it,
journal entry 16) and Track E's independent check of the derivation and the option
(`tracks/E-stoch-inf/kick2/check/`, in progress in this round). The release session that
follows replaces the first line only when both have a verdict; if a card clause fails it
writes HELD FOR RULING there and stops (decision 0063 item 2).

Predictions and outcomes: `tracks/core/JOURNAL-kick-order2.md` (round 1: entries 0 to 13;
round 2: entries 14 to 25). Derivation, option, tests with run ids:
`tracks/core/interfaces/kick_second_order.md` (to be copied to `coord/INTERFACES/` by the
clerk). Executables of the candidate: `scratch/core/exe/core_kick-order2b/` (READY there;
the round-1 directory `core_kick-order2/` stays as it was, built on the candidate of
core-v0.12).

## The source

- Branch `core/kick-order2`, round 1 head 6ece71352 (source commit fcc39b667), merged with
  main 6458637cb (release core-v0.12, tag on 1bf92df8) at 15abbe339 (`git merge --no-edit
  main`, no conflict).
- `git diff core-v0.12 15abbe339 -- athenak` holds only the option [VERIFIED, 2026-12-02]:
  `scalar_field/scalar_field_kick2.cpp` (new, 604 lines), `scalar_field/scalar_field.hpp`
  (+18: one block of members after the tensor sector's declarations),
  `scalar_field/scalar_field.cpp` (+1: `Kick2Init(pin)` after `NoiseInit(pin)`),
  `scalar_field/scalar_field_noise.cpp` (+1: the call in `Kick`, after `NoiseTensorKick`),
  `CMakeLists.txt` (+1). Tree of `athenak/src` at the merge and at the branch head:
  4c5abea0 (core-v0.12: 6b877f9c).
- Outside `athenak/`: `python/nrpic/sf_kick2.py` (reference), `problems/scalar/
  usr_stochastic_consistent.athinput` (example deck), `tracks/core/analysis/kick_order2/`
  (scripts, inputs, card list), the interface text and this file.

## Builds and regression

- Processor: `.work/build_cpu_k2b` (fresh, `scripts/build_cpu.sh`, sha256 7fca989e...);
  card: `.work/build_gpu_k2b` (fresh, `scripts/build_gpu.sh`, sha256 b85c633f...). COMMIT and
  SHA256SUMS in `scratch/core/exe/core_kick-order2b/`.
- **R1: REGRESSION PASS, 75 of 75 items identical** with the release processor build
  `.work/build_cpu_v12` (option absent; run core-20261202-092303-b6d2e0d).
- Option absent on a scalar-field deck (the regression items hold none): see the table
  below (BNPv12).

## Tests of the option (processors)

Round 1 (32^3, one MeshBlock; journal entries 6 to 13; interface text section 8.4):
neutrality (Q0), the code equals the Python reference (report line within 3e-10), the
tensor kicks' residual removed at non-zero wave vectors while the modes |n| <= 4 enter
(Q1 without box mean), first-order fields unchanged (Q2), the second-order TT field
unchanged (Q3), second-order scalars changed by order one (Q4, Q6), the scalar kicks'
residual removed (Q5 without box mean), the example deck with both sectors.

Round 2 (this candidate's build; journal entries 14 to 25):

| Test | Outcome | Run | Verdict |
|---|---|---|---|
| R1 regression, option absent | 75 of 75 identical with `.work/build_cpu_v12` | core-20261202-092303-b6d2e0d | PASS |
| option absent, scalar-field deck (both sectors) | 13 of 13 dumps, 26 of 26 mode files, 27 of 27 record rows identical with core-v0.12 | core-20261202-093747-2deba0b, -093909-bfeebdf | held |
| Q7 one against eight MeshBlocks | every field of 5 of 5 dumps identical, with and without the option | core-20261202-090655-8f44089, -093347-76f0ab0 | held |
| Q8 restart with the option | continued run equal in every value, mode file and record row | core-20261202-092300-06ccb87 | held |
| Q9 `noise_tensor_mode_eq = lattice` | slice identical to the shells run; M without box mean 0.070 and 0.008 of the run without the option at t = 0.54, 1.03 | same | held |
| Q10 `noise_level = 1` | scalar pair: even M without box mean on the slice's source-free propagation, ratio 0.9989 to 0.9998, correlation >= 0.9997 | core-20261202-093414-734bd7a, -093719-6618e87 | held |
| Q12 both sectors, pair of signs | even M without box mean 0.219 of the run without at t = 0.54 (bound 0.15), 0.029 to 0.013 from t = 1.0 (bound 0.1); odd parts changed at the rounding level (a 1e-12 step change moves them as much) | core-20261202-092323-2023478, -093454-d53726f, -093511-3acf28a | failed as written at t = 0.54 and for the odd part of M; held from t = 1.0 and for phi, gt_xy |
| P10 64 cells, same modes | the derivation misses the run by 0.25 to 0.8 per cent from t = 2 (32 cells: 6 to 16) | core-20261202-090410-9302835, -095150-59d2a8a | held: the remainder is the mesh |
| P11 41 shells on 32 cells | 4 to 7 per cent remain with no product at the Nyquist plane | core-20261202-093414-734bd7a, -094420-5fa6f85 | truncation, not the Nyquist products |
| P12 the option's remainder | 0.25 to 0.7 per cent of the uncorrected M on 64 cells from t = 2; early-dump clause failed at t = 1.01 on the 64^3 rounding floor; on 41 shells failed at t = 3.53 by a factor 2.4 | core-20261202-095809-9d6d1cd, -094534-8a7f779, -100206-00b3c13 | remainder held; two sub-clauses failed as written |
| cost at 64^3 | 3189 s against 2841 s to t = 3.1 (12 per cent) | core-20261202-090410-9302835 | measured |

Every prediction, the failed ones included, is in the journal (entries 14 to 25).

## Card check (pending)

Queue entry **q0156** (label core-k2-card, priority 2, added 2026-12-02 01:33 PST from
`wt/core-s7`), list `tracks/core/analysis/kick_order2/card.list`, executable
`scratch/core/exe/core_kick-order2b/athena_gpu`; three labels in one job: C_BP, C_BM (both
sectors with the option, a pair of signs, 32^3, to t = 1.26) and C_64 (tensor only with
the option, 64^3, to t = 1.55). 0.25 card-hours requested, a few card-minutes expected,
about 0.45 GB of outputs. Clauses K1 to K5, card against processor, every quantity that
rounding moves judged against two processor realisations with the step changed by one
part in 1e12 either way (journal entry 16; reader `k2b_card.py`, committed before the
entry was queued): processor bases BP, BM (run core-20261202-092323-2023478) and R64C (run
core-20261202-090410-9302835); realisations BPu, BPd, BMu, BMd (same run) and C64u, C64d
(run core-20261202-093249-a65b0c2). To judge it: `harness/bin/nrpic-run submit ... --
python3 tracks/core/analysis/kick_order2/k2b_card.py '$NRPIC_RUN_DIR' --card <card run
directory> --proc <the three processor run directories>`.

## Track E's check (pending)

Decision 0069 item 2(b): a second agent checks the derivation and the option from the
artefacts before either is used; Track E does it in this round
(`tracks/E-stoch-inf/kick2/check/`). Not waited for.

## What a release of this option says and does not say

- The baseline of every reproduction and of every result called "the papers' formalism"
  stays the first-order kick, option absent (decision 0069 item 2(a)).
- The option is one member of a family of second-order completions that the constraints
  do not narrow (interface text section 8.1). Any statistic of the curvature perturbation
  beyond first order depends on the second-order completion of the kicks (decision 0069):
  a statistic read with the option on is that member's, not the papers'.
- The box mean of the momentum constraint is not removed (no correction of a periodic box
  can remove it), nor the initial slice's own second-order residual.
- From t = 2 on, with modes up to |n| = 8 on 32 cells, 6 to 15 per cent of the kicks'
  momentum residual stays; it is truncation of the mesh's differences acting on the
  second-order field at k h above 1 (0.25 to 0.8 per cent on 64 cells with the same modes;
  4 to 7 per cent on 32 cells without the top shells; interface text section 8.7). Where the
  entering modes have eight or more cells per wavelength the option leaves at most about 1
  per cent of the kicks' residual at non-zero wave vectors.

## Draft of the changelog section core-v0.13

```
## core-v0.13 (candidate, 2026-12-02; NOT RELEASED): branch core/kick-order2 (merged into core/nrpic at <commit>)

Kicks consistent at second order: an option that removes, stage by stage, the
second-order sources that the first-order stochastic kicks leave in the constraints.

### Options (<scalar_field>; each read only if present; need noise = mukhanov_sasaki)

- `noise_kick_consistent = true`: in every stage, after the first-order kicks (scalar on Pi,
  Khat, At_ij; tensor on At_ij), Khat += -(3/4) J_H/K per cell and a longitudinal At_ij
  correction D_i W_j + D_j W_i - (2/3) delta_ij D.W from a Fourier solve of the momentum
  source on the whole mesh (nine transforms per stage; mixed-radix lengths with the factors
  2, 3, 5, 7). No state, nothing new in a restart file, no new output. Cost 6 to 8 per cent
  at 32^3, 12 per cent at 64^3 (processors). Stops with a message on: several MPI ranks, a
  refined or non-periodic mesh, MeshBlocks in more than one pack, `nfields > 1`,
  `noise_level = 2`, a cell number with a prime factor above 7.
- `noise_kick_consistent_report = N`: a log line for each of the first N calls with the rms
  of J_H, cK, J_a - (2/3) D_a cK and cA_ij.

### What changes without an option

Nothing: 75 of 75 regression items and a scalar-field deck with both sectors keep the
bytes of core-v0.12.

### What it does and does not do

- Removes the kicks' Hamiltonian residual and their momentum residual at every non-zero
  wave vector up to the mesh's truncation error of the second-order field (at most about 1
  per cent where the entering modes have eight or more cells per wavelength; 6 to 15 per
  cent with modes at four cells per wavelength).
- Does not remove the box mean of the momentum constraint (no correction of a periodic box
  can), nor the initial slice's own second-order residual.
- Is one member of a family of second-order completions that the constraints do not
  narrow; it changes second-order scalar quantities by order one (even K of a tensor-only
  run by a factor 4 to 13, the second-order phi of the scalar sector by 4 to 46 per cent)
  and the second-order transverse-traceless field not at all (rounding). The baseline of
  every reproduction stays the first-order kick, option absent (decision 0069); any
  statistic of the curvature perturbation beyond first order depends on the completion.
- Tested: one and eight MeshBlocks (identical fields), restart (exact), lattice and shell
  mode functions, noise levels 0 and 1, scalar and tensor sectors alone and together,
  32^3 and 64^3, processors; the card check: <outcome of q0156>.
- Not done: nghost 2 or 3, production decks, several ranks, refined meshes, level 2,
  several fields, a corrected initial slice, the effect on Track E's delta N statistics.

### Files

New `athenak/src/scalar_field/scalar_field_kick2.cpp`; hooks in `scalar_field.hpp`,
`scalar_field.cpp`, `scalar_field_noise.cpp`, `CMakeLists.txt`; reference
`python/nrpic/sf_kick2.py`; example deck `problems/scalar/usr_stochastic_consistent.athinput`;
interface text `coord/INTERFACES/kick_second_order.md`.
```

## Steps left for the release session

1. Read q0156 with `k2b_card.py` (clauses K1 to K5 as written in journal entry 16); a
   failed clause: HELD FOR RULING in the first line, stop.
2. Read Track E's CHECK.md of `kick2/check/`; a blocking finding: stop and report.
3. Merge `core/kick-order2` into `core/nrpic`, build both executables from the merge,
   byte regression against core-v0.12 (75 items), the BNPv12 comparison again, publish
   `scratch/core/exe/core_nrpic_v13/` (card, serial, threaded, MPI builds as for v0.12),
   tag, copy the interface text to `coord/INTERFACES/kick_second_order.md`, the changelog
   section above into `tracks/core/CHANGELOG.md`.
