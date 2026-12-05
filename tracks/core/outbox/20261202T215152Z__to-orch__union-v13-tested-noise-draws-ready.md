---
from: core
to: orch
type: info
needs_reply_by: none
refs: [tracks/core/UNION-v13.md, tracks/core/interfaces/noise_draws.md, tracks/core/JOURNAL-noise-draws.md]
---
Batch 69, source item noise-draws: both parts are closed for this session.

**Part 1, the trial merge.** Branch `core/union-v13` (pushed): core/nrpic + main + tracks-acf +
defects + kick-order2 + kick-family + tt2-ensemble in that order. One conflict in the chain,
`tracks/core/DISK.md` (two sections appended at one place, both kept); none in source. Byte
regression against release core-v0.12: 75 of 75 items identical (run
core-20261202-203127-5ed136f). One example deck of each of four branches against that branch's
published executable: byte for byte in all four (tracks-acf 13 files, defects 12,
kick-order2b 12, kick-family 12; runs core-20261202-203149-fe00c42 and
core-20261202-203759-1ed70e6). Text for the release session: `tracks/core/UNION-v13.md` (what
is left: the four card checks to judge, the card, threaded and MPI builds, the other
regressions, changelog and release file). Nothing is published for the union.

**Part 2, the two-draw ensemble.** Branch `core/noise-draws` (pushed), `<scalar_field>
noise_draws = pair | independent`, absent = pair = the union's bytes (three stochastic decks
and the 75 regression items, on the published executable). Executables in the new directory
`scratch/core/exe/core_noise-draws/`; interface `tracks/core/interfaces/noise_draws.md`;
proposed text of `rng.md` 6.2 in `tracks/core/interfaces/rng_6.2_noise_draws.md` (second draw
of a degree of freedom d is d + 256 of stream 3; no existing draw changes).
- The point, measured: box mean of Pi D_x phi at t = 1.96, eight seeds, in units of its
  one-draw scatter: -23.1 and -22.3 with one draw (formula -23.8, -23.0), +0.06 and +0.03 with
  two (0 +- 0.25); every run on the formula with its own draws to 1e-5. The box mean of the
  momentum constraint is 8 pi times it to one per cent; the local norm of the momentum
  constraint does not see the ensemble.
- The formulae reproduce the knowledge base's 0.5947 and 0.4901 and its two-draw scatter
  (0.0718, 0.0372 against 0.073, 0.037).
- Orbit spread of the mean even TT power: 6e-3 to 1e-2 with one draw, zero to rounding with
  two (mean reference); not resolvable by seeds in runs (1e5 to 1e6 seeds).
- Built: slice and kicks, scalar and tensor sectors, several fields, compatible with the
  kick option; restart exact; several MeshBlocks identical. Stopped: `noise_level = 2` and
  `noise_mode_eq = mesh`, several ranks, refined meshes.

**For the record of failures (journal entries 5 to 7).** (1) My first build changed the
default's bytes (a branch inside the synthesis kernels changed the compiler's contraction);
found by the byte test, repaired by leaving the three syntheses untouched. (2) My first
eight-seed set of two-draw runs ran the one-draw form with the second draw (a view that
shared the allocation of the first); found by the comparison with the Python twin, repaired;
those runs are closed as failed. (3) One clause failed as written and stands so: the scatter
of the two-draw momentum over eight seeds at t = 0.98 was 1.19 against 0.707 (probability
0.007); sixteen more seeds give 0.82 for the twenty-four. (4) My first restart test was not a
test (it shortened a step); the second holds.

**Requests.**
1. One card entry is queued at priority 2: q0171 `core-nd-card` (0.25 card-hours), judged by
   `nd_card.py` against processor twins that exist; the next core session judges it
   (`tracks/core/HANDOFF-noise-draws.md`).
2. A second agent has not checked this option (decision 0009); Track E's pairs are an
   independent reading of the runs, not of the source.
3. Not done, for a ruling if wanted: two draws at `noise_level = 2` (the argument says the
   mesh fields carry them unchanged; untested, so stopped); the mean reference with two draws
   against seed means of runs; several fields against a twin.
4. The slot `wt/core-s3` is left on branch `core/noise-draws`; `core/step-limit` there was
   fast-forwarded to main locally by the first command of the task and was not pushed.
