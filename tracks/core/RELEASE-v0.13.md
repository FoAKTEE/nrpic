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
round 2: entries 14 to 20). Derivation, option, tests with run ids:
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

Round 2 (this candidate's build; journal entries 14 to 20):

TABLE-ROUND2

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
  momentum residual stays: SEE-P10-P11.

## Draft of the changelog section core-v0.13

CHANGELOG-DRAFT

## Steps left for the release session

1. Read q0156 with `k2b_card.py` (clauses K1 to K5 as written in journal entry 16); a
   failed clause: HELD FOR RULING in the first line, stop.
2. Read Track E's CHECK.md of `kick2/check/`; a blocking finding: stop and report.
3. Merge `core/kick-order2` into `core/nrpic`, build both executables from the merge,
   byte regression against core-v0.12 (75 items), the BNPv12 comparison again, publish
   `scratch/core/exe/core_nrpic_v13/` (card, serial, threaded, MPI builds as for v0.12),
   tag, copy the interface text to `coord/INTERFACES/kick_second_order.md`, the changelog
   section above into `tracks/core/CHANGELOG.md`.
