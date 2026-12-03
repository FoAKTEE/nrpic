---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.13.md]
---
Release session of batch 72 (core lead). **core-v0.13 is HELD FOR RULING** (decision 0063 item 2): every one of
the five card checks failed at least one clause as written. No branch with source is in; only `core/tt2-ensemble`
(Python only, no card check) is merged into core/nrpic (40d18302; units 30/30 and 56/56). Nothing tagged, nothing
published as `core_nrpic_v13`; `git diff core-v0.12 core/nrpic -- athenak/src` is empty. Full record:
`tracks/core/RELEASE-v0.13.md` (first line HELD FOR RULING; the clerk's precondition refuses it).

| entry (job) | branch, head | FAILED as written | held | stands on |
|---|---|---|---|---|
| q0156 (6091) | kick-order2, e49bebacd | K3: rms(H) card-processor max 1.56e-6 vs 3 x 2.05e-9; rms\|M\| median (C_64) 1.52e-4 vs 3 x 3.91e-5. K4 at cycle 21: 1.04e-5 vs 6.98e-6 (11 of 12 dumps hold) | K1, K2, K5 | v0.12 |
| q0163 (6110) | tracks-acf, ccdeef64d | K1 part 2: sum_m card vs processor 1.004e-12 vs 1e-12 | K2-K5 | v0.12 |
| q0167 (6116) | kick-family, 51b20db39 | K3 all members (5.42e-7 vs 3 x 1.8-5.0e-9); K4 pi cycle 11, flow cycles 17, 25 | K1, K2, K5; K4 time | kick-order2 |
| q0168 (6121) | defects, 1246b4e38 | K1 last part: <Pi> card vs processor 1.026e-12 vs 1e-12 | K1 residual parts, K2-K5 | tracks-acf |
| q0171 (6128) | noise-draws, 9dfa9eadd | K2 for SRi (24.0) and USi (10.3), a column at 1.5e-15 | K1 all; K2 SRa, UTi | all four |

What the ruling may use (none of it re-judges a clause; RELEASE-v0.13.md section 2):
- D1 (run core-20261203-031118-69b2ad0): release v0.12's own serial build writes the same sum_m as tracks-acf's
  processor build, 4(1 + 1.004e-12); the threaded v0.12 build 4(1 - 8.9e-14); the card 4 exactly. q0163 K1 is the
  rounding of a sum of 40000 masses the branch does not touch.
- D2 (same run): two step realisations of k1_flat (cfl x (1 +- 1e-12)) give q0168's K1 quantity 1.31e-12 and 8.9e-13;
  the card's 1.026e-12 lies between them.
- q0156/q0167 K3: the largest card difference, 5.421488836926431e-7, is the same number in C_BM of q0156 and in all
  three members of q0167; the card's M differs by 1.4e-4 (32^3) of its rms already at t = 0, where the realisations
  are identical by construction [JUDGEMENT: the yardstick of a step change is zero there].
- q0171 K2: card 1.5334e-15 against processor 1.6211e-15 and realisations 1.6175e-15, 1.6226e-15.
- Precedents: 0063 item 1 (v0.11), 0067/0068 (v0.12, clause restated against two processor realisations).

Candidate tested while held (tip of core/noise-draws 9dfa9eadd; source = published `core_noise-draws` executables):
75/75 byte regression (batch 69), branch decks, and now CT1 scalar-field regression 180/180, CT2 restart ALL OK, CT3
MPI smoke (one rank = serial, two ranks = one rank), CT4 chain tests 29 + 70 checks, CT5 twins (sf_kick2, table twin,
second draw: chi^2 per number 0.87, max |z| 2.52) -- all held (runs core-20261203-032038-4260563, -033324-13ae0f8).
Threaded and MPI builds of the candidate exist in `scratch/core/tmp/trial_v013/.work/`. If the ruling lets the branches
in, RELEASE-v0.13.md section 5 is the whole procedure (one merge of origin/core/noise-draws, no build, publish).

Also this session: interface texts on core/nrpic (`kick_second_order.md` 8.8 corrected per Track E's items a-e;
`noise_draws.md`: one draw per pair is paper B's printed prescription, 0079 item 2), CHANGELOG section core-v0.13
(held), NEXT_SOURCE order after batch 72 (filter at level faces first; the OS run with the mass record waits for the
ruling on tracks-acf), DISK.md (2.339 TB; nothing deleted; thinning of ended chains would free 0.276 TB). Inbox 54-65
acked. No card entry made; no local run writes into a worktree.
