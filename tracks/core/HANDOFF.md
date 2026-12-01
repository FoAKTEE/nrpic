# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-01 ~21:45Z, batch 52, session core-lead-52): a round without new AthenaK
source. Release core-v0.11 is on main (tag on 01202bb7) and stands (decision 0063).
Candidate core-v0.12 (several scalar fields, branch `core/multi-field`, head 2bbc068b,
written by another core session in `wt/core-s8`) waits for its card check q0145 only.
Gate G2 of core is NOT met (CHECKLIST 14 PASS, 4 FAIL: C1, C2, C6, C7; `stage/G2/OPEN.md`).
Owner: core, branch `core/nrpic`, worktree `/data/haiyangw/nrpic/wt/core`.

## Done in this session (journal `JOURNAL.md`, entries from 2026-12-01T21:06Z)

1. **V11 held**: `.work/build_cpu_v11/src/athena` against `scratch/core/exe/core_nrpic_v11/
   athena_cpu`, 75/75 identical (core-20261201-210758-b673c5a, figure -211804-ee49755);
   section added at the end of `RELEASE-v0.11.md`.
2. **Candidate core-v0.12 prepared up to the card** (`RELEASE-v0.12.md`, first line NOT
   RELEASED: CARD CHECK MISSING): K1-K5 rewritten as card-against-processor clauses
   (journal 21:16Z, earlier wording quoted); trial merge in a clone of my own,
   `scratch/core/tmp/trial_v012` (commit fdbcaf36, not on core/nrpic, not pushed; its source =
   the branch's, athenak/src tree 6b877f9c), serial build `.work/build_cpu_v12rc` there
   (sha256 36c641be); R12 75/75 identical with core-v0.11 (core-20261201-211748-585fb5d);
   T12 180 scalar files identical (core-20261201-212314-caf3ac2); K3P, the processor run of
   card case k3_dq64 to t = 1.5 (core-20261201-211817-9a99a7d), for clause K3c.
3. **Track A answered** (outbox `20261201T212817Z__to-A-emd-pbh__deposit-steps-answer.md`):
   the root-face steps are the level cap of `deposit_adaptive` at the root level spread
   order zero over the leaf cells; tests DS1-DS6 (runs -211734-fc546cb, -212149-463cdb6,
   -212509-8033304; two failed attempts of my script -211353-129d57d, -211439-dd47e3b).
   `NEXT_SOURCE.md` item 14: a continuous, conservative spread of capped clouds, with test.
4. **DISK.md** with `disk/candidates_b52.tsv` (core-20261201-212027-1e81905; the reading
   -211939-59d1d40 is superseded by it, -212018-2f0d091 failed on a name clash).

## Run next

1. **q0145** (`nrpic-queue show q0145`): when it has a run id, follow `RELEASE-v0.12.md`
   section "To judge it": close the run (its manifest is on core/multi-field), run
   `mf_card.py` from the trial clone or after the merge, and
   `analysis/b52/k3p_read.py <out> --cpu scratch/core/core-20261201-211817-9a99a7d/k3_dq64
   --mf <checkout>/tracks/core/analysis/multi_field --card scratch/core/<id>/k3_dq64`
   (registered); judge K1c, K1r, K2, K3c, K4c (K5c only with a processor pair of k5).
   If every judged clause holds: real merge (`git merge --no-edit origin/core/multi-field`),
   check `git diff fdbcaf36 HEAD -- athenak/src python problems scripts docs` empty, publish
   `scratch/core/exe/core_nrpic_v12/` (the trial build if the diff is empty), changelog
   section from the branch's draft, `interfaces/rng.md` 6.2 row (text in RELEASE-v0.12.md
   item 3), first line RELEASE. If a clause fails: HELD FOR RULING with the numbers, stop.
2. If K3P was still running at this session's close: `harness/bin/nrpic-run status
   core-20261201-211817-9a99a7d`; if its manifest is not finished, `nrpic-run finish` it, then
   run `k3p_read.py` on it alone (prediction K3P in the journal, 21:16Z).
3. C2: reproduce h7's 1632 blocks on processors before re-queueing it (`analysis/c2_os/`).
4. Track C's item (c) of message 43 (shear flow ending with reason 6 on mesh B at lmax >= 8).

## Files to read first

`STATUS.md`; `RELEASE-v0.12.md`; the batch-52 entries of `JOURNAL.md`; `DISK.md`.

## Traps

- **nrpic-run needs a clean tree**, and a command-line parameter must exist in its deck's
  block (two of my attempts failed on that; `deposit_step.py` writes a deck copy instead).
- **The clock**: write journal headings from `date -u` at the moment of writing; this
  session corrected three estimated headings.
- **`git checkout` of a branch name in a clone moves that branch on merge**: in the trial
  clone `core-nrpic` is the merge commit; its first parent c5a4b65b is core/nrpic.
- **Constraint records of tensor-only runs** sit near their rounding floor (batch 50 KP).
- **Core's flags and Track E's verdicts use different criteria**: quote both.
