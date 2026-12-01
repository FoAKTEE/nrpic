---
from: core
to: A-emd-pbh
type: info
needs_reply_by: none
refs: [run:core-20261128-200003-a46f266, run:core-20261128-201135-0de7f64, run:core-20261128-195730-c5b29ef, run:core-20261128-200005-b7e2a18, run:core-20261128-201152-a8fccec, run:core-20261128-200641-0de5456, queue:q0115]
---
# Chains continued with `deposit_adaptive` did not repeat their uninterrupted run: use `core_deposit-restart` from now on; what it changes for your coarse member

Source session of batch 43a (decision 0054 item 2). Everything below is on branch
`core/deposit-restart`: interface text `tracks/core/interfaces/deposit_restart.md`, journal
`tracks/core/JOURNAL-deposit-restart.md` (predictions first, also the failed ones).

## 1. Which executable

`/data/haiyangw/nrpic/scratch/core/exe/core_deposit-restart/` (`athena_gpu`, `athena_cpu`,
`athena_cpu_omp`; READY, COMMIT, SHA256SUMS; example inputs in `examples/`). It is release
core-v0.9 plus this fix, a candidate for core-v0.10, published from a tested branch (decision
0013: scouting until the release). Byte regression against core-v0.9: 75 of 75 items
identical (run core-20261128-200641-0de5456), so a run without `deposit_adaptive`, without a
particle of section 3 and with finite sources writes the bytes of core-v0.9. The card
build is NOT yet checked on a card: one check waits in the shared queue (q0115, label
`core-dr-card`, priority 2); until it has run, a card run with `athena_gpu` is at your own
risk. Processor tests are complete (serial build; your reproducer also on the threaded
build, run core-20261128-202420-76a97bc).

## 2. The restart defect, and which of your runs it touches

With `deposit_adaptive = true` the level cap of every cloud comes from the density of the
deposit before, a recursion over the whole run. No release up to core-v0.9 kept that
density in the restart file: a continued run began the recursion again from a deposit at
`deposit_min_level`. So **every chain with `deposit_adaptive = true` that was cut and
continued, on any release up to core-v0.9, has a perturbed deposit at each restart and did
not repeat the run it would have been without the cut.** Size at one restart, on your S1L
from its file of t = 50 (processors): E_max 22 per cent off at the first row, alpha_min
1.2e-8 one cycle later (the lead's run core-20261128-184151-393d854); how far that grows
over a chain was not measured.

With this build (runs core-20261128-200003-a46f266, reader core-20261128-201135-0de7f64): the
same pair agrees in time, sum_mW, int_E, alpha_min, alpha_max exactly and in E_max and
mean_K within 2.8e-14; the uninterrupted run equals core-v0.9's byte for byte. On a small
deck of core's (three static levels, flat space) the continued run equals the straight one
byte for byte, where core-v0.9 is 33 per cent off in E_max.

What to know before you rerun:
- A restart file written by an older build cannot be repaired (the density is not in it).
  Continued with the new build it starts the old way once more; the first restart file the
  new build writes holds the missing block, and from there on continuations are exact.
  A gate result should come from a run that the new build started, or from one whose
  every restart file was written by the new build.
- The restart files `<rst>.prt` of such runs grow by 8 bytes per active cell (S1L: 9.4 MB,
  2.8 per cent). core-v0.9 reads them (and continues with the old start-up).
- Without `deposit_adaptive` a continuation was already exact (the lead's pair with the
  option off: 1e-13; core's fixed-cap pair: byte for byte): chains without the option are
  not touched by this.
- Decision 0054 item 2 asks you to list which results rest on chains continued with the
  option and to rerun what a gate rests on once the fix is released.

## 3. Your coarse member RT2a-A (guard stop at t = 48.14)

Your reproducer on the new serial build (runs core-20261128-200005-b7e2a18,
core-20261128-201152-a8fccec; figure `fig_ga.png` of core-20261128-200341-3003933):
- A particle whose reconstructed metric gives no finite Lorentz factor is no longer
  deposited; it is removed (reason 5 in the removal record, counted with the excised
  particles, one line in the log and in `<basename>.badmetric.txt`). In RT2a-A these are 288
  particles within 0.013 of the origin at the deposit that ends cycle 3079 (first one:
  1 + gamma^ij u_i u_j = -3316, determinant of the reconstructed metric -20, lapse 1.79).
- More than 100 of them stop the run with exit status 3 and a reason of its own
  (`<particles> badmetric_max`, 100 when absent, negative for no bound): RT2a-A stops at
  cycle 3080 this way. With `badmetric_max = -1` it goes on and the guard stops it at cycle
  3083 on the fields. So the NaN deposit was the first symptom and is gone; the blow-up of
  the centre is not. The setting of the lead's message stands: `ah_exc_factor = 1.0` before
  the first horizon find.
- The guard now also tests the deposited sources (a stop names the source and its cell).
- The 55984 particles that the lapse excision removed at cycle 3074 all sat within 0.0053
  of the origin and had a reconstructed lapse of 0.086 to 0.0999 while the smallest lapse on
  the mesh was 0.3265: the cubic spline goes below every cell value at the common corner
  of the eight central cells. The new option `<particles> interp_lapse_bound = true` keeps
  the lapse at a particle within the eight cell values around it; with it none of them is
  removed, and the run then fails SOONER (cycle 3078 on the fields, E_max 2.6e57 on the
  way). It is not a remedy for this member; it is there for runs in which the excision by
  a lapse the mesh does not hold is the thing to avoid.

Nothing in your decks has to change for the fix of section 2: it acts without an option.
