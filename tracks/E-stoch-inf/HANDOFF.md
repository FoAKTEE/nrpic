# HANDOFF of E-stoch-inf

State in three lines: Track E (stochastic inflation in NR, S11) passed G0, G1, G2 (G1, G2 with reservations;
coord/GATES.md). G3 (tail statistics of zeta, SCOPE 4d + 4d.9) is fully run and read on 128 of 128 pairs and 16 level-2
pairs; only A4, the A8 record and the review steps remain. The tensor sector (decision 0057 item 5) is specified
(tensor/spec), posted to core, and Track E's independent check is prepared (tensor/check, stage/G2T).

Run next: cd /data/haiyangw/nrpic/wt/E-stoch-inf && git merge --no-edit main && git status --short &&
harness/bin/nrpic-ctx inbox --show && harness/bin/nrpic-queue list --owner E-stoch-inf && ls /data/haiyangw/nrpic/scratch/core/exe/

## Card jobs of this owner

None queued or running. Every G3 card run is closed (g3/JOURNAL.md entry 21 lists them).

## Next, in order

1. G3 A4 (SCOPE 4d.9 A4): the box's d phi and d Pi at N_f (box means removed; variance and skewness of each) against the
   reference's `state_Nf` (ref json of E-20261125-152832-c301e92 and -163825-ca2ebaa: phi and varpi = dphi/dt with M_Pl = 1).
   Write the precision and the unit map of Pi first (RISKS R48; read_pilot.py and g3/zeta_verify/scripts/zv_lib.py hold
   the code-to-reference conversion of phi), then one registered pass over the 256 final dumps (usr.sf.00001.dump in each
   member directory listed in entry 21's runs), 3 cores. Also the A8 record of k000, k001 (E-20261128-213607-27374c8).
2. G3 package: registered note run_all pointing the G3 ledger rows and figures at E-20261201-134431-f4001b0 (README of
   repro/note), EVIDENCE.md, `nrpic-stage report`, then send the fresh verifier (decision 0016): (V), (T), A5, level 2 and the
   R39 reading from the dumps and reference samples with its own reader. `nrpic-stage verify E-stoch-inf G3 --full` needs
   a session that can wait (about 300 GB of card outputs).
3. Tensor: when core publishes `scratch/core/exe/<core noise-tensor branch>/READY`, rename the option lines of
   tensor/check/inputs/sr64_tensor.athinput to core's names, check every override of tests.list against the deck, write
   predictions in tensor/check/JOURNAL.md, register T0-T7 and T10 on processors, read them with tt_power.py and
   tensor/spec/ref, and fill stage/G2T/CRITERIA.md; queue T8/T9 (SR256/USR256, about 0.9 card-hours) at priority 2.
   Meanwhile, processor gaps of tensor/spec/AUDIT.md section 5: the TT projection of the scalar-only dumps (RSF256,
   USF256, C128S, CL256S) with tt_power.py `dump` mode (check the dump variable names first: the reader assumes gt_xx ...).

## Where things are

- G3: scope spec/scope/SCOPE.md 4d, 4d.9 (A13 = "G3 met"); predictions and outcomes g3/JOURNAL.md entries 2-21; readers
  g3/read_pilot.py, g3/pairs_g3.py, g3/level2_pairs.py, g3/r39_paired.py; reference langevin/scripts/ref_spec.py
  (NRPIC_REF_PAIRSEED for paired streams). Package stage/G3/ (CHECKLIST, OPEN, STAGE_REPORT, VERIFY_RESULTS).
- Results: E-20261201-134431-f4001b0 (pairs/, level2/, r39/ under scratch/E-stoch-inf/).
- Tensor: tensor/spec (SPEC, TESTS, AUDIT, ref/, modes/), tensor/check (tt_power.py, inputs/, JOURNAL.md), stage/G2T.
- Review of this batch: stage/REVIEW-wave3.md part M.

## Traps

- A wait on a local run must test for "completed" or "failed": its manifest says "running", never "submitted"
  (batch 47 ran 9 cores for ten minutes that way). Card runs read "submitted" until finished.
- `nrpic-run finish` of a full card run reads 16-34 GB; two chains in parallel share the disk; commits wait on index.lock.
- ref_spec.py writes copies of its figures and json into langevin/fig and langevin/results: commit them after the run.
- The note PDF is near the 5 MB hook: ghostscript /prepress after every rebuild (5.15 MB now).
- AthenaK takes command-line overrides only for lines the deck has; the tensor decks carry PROPOSED option names.
- zeta = -R^NR at first order; F_+ of zeta corresponds to F_- of R^NR (A2).
- Never read the brief whole; line ranges: S11 445-465, track sheet 785-802, gates 674-686, verification suite
  834-860, context protocol 957-1004.
