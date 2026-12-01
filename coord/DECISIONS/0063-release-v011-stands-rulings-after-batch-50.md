# 0063 Release core-v0.11 stands; rulings after batches 50 and 51a

Status: ACCEPTED · 2026-12-01 · orchestrator (decision 0017)

The allotments stand.

1. Release `core-v0.11` (tag on 01202bb7, merge 29187c4d; the tensor stochastic
   sources of inflation, `<scalar_field> noise_tensor`) was made by the release
   session although three clauses of its card-check prediction failed as written,
   and the clerk tagged it before the orchestrator had ruled. The release stands,
   for these reasons, each from a run:
   (a) the bound on the error against the lattice reference (1e-5) fails with the
   same number on both builds (2.3253981e-5 on the card, 2.3253982e-5 on processors;
   run core-20261201-195530-2e8ab13): it is a statement about the scheme, already
   recorded as not held in the processor battery, and says nothing about the card
   build, whose transverse-traceless coefficients equal the processor's to 1e-10;
   (b) the constraint records differ between the builds by 5.5e-6 and 2.5e-3 against
   a predicted 1e-6, but a processor run with its step changed by 1e-12 differs from
   the processor run by 40 and 160 times as much (run core-20261201-200725-b0bd9df):
   the record is a ratio that rounding moves, and the card lies inside the processor
   build's own spread;
   (c) the factor 1.5 on the constraint records of the inflection deck with both
   sectors fails equally on processors, on the card and in Track E's own card run
   (29 and 9.2): decision 0062 item 4.
   Byte regression of the merged build 75 of 75; Track E's independent check on
   processors and its card run name nothing blocking. The three clauses stay
   recorded as failed as written in the release file and the changelog.
2. Rule from now on. A card check predicts card against processor; statements about
   the scheme belong to the processor battery. A release session that meets a failed
   clause writes "HELD FOR RULING" in the first line of its release file and stops;
   the clerk's precondition refuses that line as it refuses NOT RELEASED. The session
   was right to write its rule before the numbers and to say first what it had done;
   the fault was the orchestrator's batch, which let the clerk follow without a stop.
3. Two slips of the release session, both reported by it. (a) A build ran for half a
   minute in the main checkout and made `.work/build_cpu_mpi_v11rc`, which the
   session removed by its literal path: a directory it had just made itself; noted,
   nothing lost. (b) It called the Artifact tool by mistake and published the release
   record `RELEASE-v0.11.md` as a private page of the user's account. It holds the
   release record only. Deleting it is the user's decision; the orchestrator tells
   the user. Sessions of this program do not publish artifacts.
4. Several scalar fields (candidate for `core-v0.12`, decision 0062 item 1):
   conditions (b) and (c) are met. Track E's checker derived the linearised
   constraints for several fields before reading either side and found core's
   initial slice right and the specification's wrong on a turning trajectory; a run
   in which either could fail agrees; the direct test of the noise correlation on
   coupled decks holds and its negative control fails as it should
   (`tracks/E-stoch-inf/future/mf_check/CHECK.md`: blocking for a release: none). No
   third reader is needed. The release waits for its card check (q0145) only, under
   the rule of item 2.
5. Disk. `/data` has 6.5 TB free at 13:00 PST, half a terabyte less than seven hours
   earlier. At that rate it is full within days. Nothing is deleted without the user
   seeing the sizes; the orchestrator lists the largest run directories for the user
   today. Until then: no new chain above 0.3 TB is entered, 256-cell dumps use the
   lean dump as soon as `core-v0.12` exists, and every owner names, in its next
   session, which of its directories are superseded and could go.
