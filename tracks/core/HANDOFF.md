# HANDOFF of core

Written for a reader with no memory of the last session. Rewritten at the end of every session.

State (2026-12-01 16:46Z, batch 48, session core-lead-48): a round without AthenaK source
change. Release core-v0.10 is on main (tag on 87da91ef). **core-v0.11 is NOT RELEASED**: its
card check has not run. Gate G2 of core is NOT met (CHECKLIST 14 PASS, 4 FAIL: C1, C2, C6, C7).
Owner: core, branch `core/nrpic`, worktree `/data/haiyangw/nrpic/wt/core`. The candidate is
branch `core/noise-tensor` (worktree `wt/core-s7`, source commit 01202bb7, head 701937c0,
executables `scratch/core/exe/core_noise-tensor/`); do not edit that worktree from the lead.

## Done in this session (journal `JOURNAL.md`, entries from 2026-12-01 16:33Z)

1. **q0136** (`core-nt-card`): waiting, never dispatched (attempts 0); first in the dispatch
   order at 16:43Z; `wt/core-s7` is clean so the dispatcher can submit it. Not preempted:
   no retry needed.
2. **Track E's check** read (`tracks/E-stoch-inf/tensor/check/CHECK.md` at e857d228 on
   `track/E-stoch-inf`): "Blocking for release core-v0.11: none" for processors; the card
   build is not judged by it (E's own card entry q0137 = job 6006, pending).
3. **Battery analysis rerun** (decision 0060 item 1(c)): B2 run core-20261201-163809-2415c21
   (the corrected T2 criterion of 30590b48 raised `KeyError(0)`), B3 run
   core-20261201-164046-e13653b with `analysis/b48/t_runs_t2_rows.patch` (flags of record:
   all held but G), comparisons core-20261201-164025-14300f5 and -164108-98fedf5
   (`analysis/b48/compare_summaries.py`). Scripts were exported with `git archive` from
   701937c0 into `scratch/core/tmp/nt-701937c{,-p1}/` because the branch is not merged.
4. **`RELEASE-v0.11.md`** written with NOT RELEASED in its first line, what is missing, the
   facts for the release session (clean merge; code of a merge = branch source; its
   regression run core-20261201-134705-01202bb) and the interface wording E asks for.
5. **q0131** closed as failed (h7 exit 1: 1632 blocks at the first regrid against
   `max_nmb_per_rank = 1000`; model of `make_c2c.sh` said 624); reader extended (lines
   n41eta1, h7; C2e-C2g), run core-20261201-163615-9ff96e4, figure looked at: C2e held (eta1
   drift independent of N), C2f not judged, C2g refuted.
6. **`NEXT_SOURCE.md`** items 9-13 (finder default-grid warning; several scalar fields;
   F9 not a source item; lean dump; W precision); answer to E posted
   (`outbox/20261201T164507Z__to-E-stoch-inf__v011-state-and-plan-answers.md`), messages
   47 and 48 acknowledged.

## Run next

1. **When q0136 has run** (`harness/bin/nrpic-queue show q0136` gives a run id and job):
   `sacct -j <job>`; `harness/bin/nrpic-run finish <run id>`; judge K1-K4 of
   `JOURNAL-noise-tensor.md` entry 3 with the registered reader (handoff section of that
   journal: `t_card.py '$NRPIC_RUN_DIR' --card <card run dir> --cpu
   /data/haiyangw/nrpic/scratch/core/core-20261201-133628-edb953a`; `t_card.py` is on the
   branch only: export it with `git archive` as this session did, or merge first only if
   K passes). Look at `fig_t8_ratio_128` and `fig_t9_usr_128`. If preempted: `nrpic-queue
   retry q0136`.
2. **If K1-K4 hold**: the release steps of `RELEASE-v0.11.md` (merge `origin/core/noise-tensor`,
   apply `analysis/b48/t_runs_t2_rows.patch` to `analysis/noise_tensor/t_runs.py`, build,
   75-item regression against `.work/build_cpu_v10`, branch tests and quick tests, the file
   made final, changelog from `interfaces/CHANGELOG-v0.11-draft.md`, `noise_tensor.md` with
   E's odd-M wording, `rng.md` 6.2, `scratch/core/exe/core_nrpic_v11/`).
3. C2: reproduce h7's 1632 blocks on processors before re-queueing it (STATUS next 2).
4. Track C's message 43: answered (outbox `finder-grid-answer`; finder_stop.md section 8 has
   C's converged ladder); its item (c), the shear flow ending with reason 6 on mesh B at
   lmax >= 8, is open: read C's run C-20261201-131455-c5ea121 (flow_iterations 2000) first.

## Files to read first

`STATUS.md`; `RELEASE-v0.11.md`; the last entries of `JOURNAL.md` (B2, B3, C2-OS3);
`NEXT_SOURCE.md` section "Added in batch 48"; `git show origin/core/noise-tensor:tracks/core/JOURNAL-noise-tensor.md`
(entries 2, 3, 5 and its handoff).

## Traps

- **The corrected T2 criterion on the branch does not run** (rows are dicts); the patch in
  `analysis/b48/` fixes one line. Without it `t_runs.py --analyse-only` stores no T2 flag.
- **Core's flags and Track E's verdicts use different criteria** (core's corrected
  criteria vs. E's `TESTS.md` with proposed amendments A1-A7): quote both, do not merge them.
- **The radius rule block model** of `make_c2c.sh` undercounts by 2.6 (h7): do not trust it
  for `max_nmb_per_rank`.
- **nrpic-run hashes every input file**; a local run needs a clean tree (commit journal
  edits first). `nrpic-run finish` records a batch "failed" when any member exits non-zero.
- **The clock**: write journal times from `date -u`, not by estimate (this session corrected
  three headings). Temporary files: `scratch/core/tmp/`.
