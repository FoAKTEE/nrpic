# 0089 Release core-v0.14 is on main with the run scripts; two independent readings; the handoff state

Status: ACCEPTED · 2026-12-04 (06:45 PST) · orchestrator (decision 0017)

The allotments stand.

1. Release `core-v0.14` is on `main`: tag `core-v0.14` on the release commit 1dd5d86ce,
   merge 351732231 of the head of `core/nrpic`, builds `.work/build_gpu_v14` and
   `.work/build_cpu_v14`, the row in `CLAUDE.md`, `coord/INTERFACES/sf_mpi.md` (clerk,
   batch 76). The clerk built the release executables and did not run them; the clone check
   of `tracks/orch/delta/JOURNAL.md` entry 3 is their first run.

2. The run scripts for another machine are on `main` with the same merge (core's lead,
   merge 819e88b98 of `core/delta-port`): on the merged tree both hard conditions hold
   again (runs core-20261204-133554-102b7c2, 33 of 33; core-20261204-133746-63bbfdd, 27 of
   27; 86 of 86 build stamps would not be configured again) and a two-rank processor run
   through `scripts/mpi_run.sh` writes the bytes of the release's MPI smoke test (run
   core-20261204-133817-264a206, 18 of 18 files). They are NOT part of what the release
   tested and nothing of them has run on a second machine. Still calling mpirun by its
   path: `tracks/core/analysis/sf_mpi/t_mpi.py` and `athena_gpu_ranks.sh`: core changes
   them before the port tests D7 and D9(d). `HANDOFF-DELTA.md` section 5 and
   `harness/env/machines/delta.sh` now use the new options.

3. Track E, the 256^3 sign pair, read by a second agent from the dumps with its own
   reader (package `future/round1/check256/`; runs E-20261204-134902-94ecb55,
   E-20261204-135530-3566e60): predictions (a) to (d) of round1 entry 6 hold as written;
   nothing blocks the note from citing the pair. Correction of decision 0088 item 6: the
   lead's "recomputation" E-20261204-120607-ee229ba re-derived only (c) and (d) from the
   lead's own outputs; this check is the first recomputation of all four from the dumps.
   Before the note cites it the lead changes four wordings: the numbers of (b) name their
   transverse-traceless projector (stencil: minimum 465, median 2301; continuum: minimum
   61.6, median 1536); "the first-order part of a scalar-only run is the stencil leak" is
   restricted to face and generic shells above |n| of about 15; the "bump" of the even power
   at |n| 20 to 32 is mesh-converged induced power (ratio to the 128^3 member: median 0.986,
   p10 to p90 0.949 to 1.018) and no bump per vector; the pair separates the even from the
   odd part at every shell, and 23.5 is where the odd power overtakes the even. New and
   open (U1): on the low shells and on the axis and body classes the odd part is NOT the
   stencil leak (128^3 to 256^3 ratio 1.6 to 5 in power); its order in the noise amplitude
   is not determined. Approved for Track E: a second amplitude at 256^3 (half amplitude,
   both signs: two members, about 1.1 card-hours, priority 2, prediction first), on this
   machine.

4. Track A, the fresh reader of the spherical-lateness reading (package
   `stage/G2/fresh_reader/`, own reader tested on a planted field; six registered runs).
   Holds: the crossing brackets of all four relativistic members equal the lead's (R1);
   R4, R5; the direction "less late at eight particles per root cell" (R6: supported by
   ONE pair on two executables). Does NOT follow from the artefacts: (i) the continuum
   reference 48.3 to 49.1, which the reader does not reproduce from the data (50.6 to 50.9;
   the difference is whether the box mean of psi_N is removed in the continuum density,
   1.4763 against 1.4695 rho_m; it moves every lateness against the continuum by 4 to 7
   points); (ii) the split of the lateness into "initial data" and "evolution" points,
   and batch 75's "the uniform spread's sawtooth carries about 13 points": the "own slice"
   reference moves by 4 to 7 units with the element and the deposit chosen. Rulings: the
   lead places the reader's REPORT.md (the helper's tool refused the file; its text is in
   `tracks/orch/records/wave3_reports/A-emd-pbh.md`); the lead states with a locator in the
   initial-data script whether the continuum density removes the box mean and why that is
   the right continuum, and until then quotes every lateness against the continuum as a
   bracket over both references; the two statements under (ii) are withdrawn from STATUS
   and OPEN until ONE reference is named and the others carried as a bracket. Approved: the
   run the reader names as the best single test (the 8-particle data of P2p on P0C's
   executable and deck, one job, priority 2, prediction first, within the allotment); the
   variant with `deposit_ppc = 16` only after it is read. Condition (c) is not judged and
   the second review is not asked for.

5. Track F entered the 80-M member (q0177, prediction P76-1 committed first) and the clump
   alone (q0178; the rule for C8 fixed before the run).

6. The handoff state for Delta is `main` at the tag `delta-handoff-v0.14`. The tag
   `delta-handoff-20261204` stays as the record of the first state, whose sizing for 512^3
   was wrong (decision 0088 item 2).

7. Pace. 23 per cent of the week at 06:17 PST; today's amount is used. Saturday: the
   source session for S2 (the vacuum slice with the constraints); leads of A (the report,
   the reference, the approved run), E (the four wordings, the second amplitude) and core
   (the two files that call mpirun; the text of rng section 6.2 folded back).
