# Reviews by the lead of core (G2 package, item C12)

Written 2026-11-28 (batch 42, session core-lead-42). Core's helper work came as source
branches (Fable sessions) and helper packages; the lead reviewed each before it entered a
release, and the record of each review is the release file named below (byte regression
against the release before, the branch's own tests rerun on the merged build, the card
check of the merged card executable) together with the merge commit. This file collects
them; it adds no new judgement except where marked.

| Release (tag) | Branches reviewed | Record of the review | What was rechecked by the lead |
|---|---|---|---|
| core-v0.1 (7daed195), core-v0.2 (52c44eb2) | wave-1 integration of six branches | `STAGE_REPORT.md`, `EVIDENCE.md`, `verify/LADDER.md`; `docs/TESTLOG.md` | ladder regressions G (104/104) and O (13/13) on the merged source |
| core-v0.3 (609a875b) | rng, collisions, scalar field, initial data with K, punctures, Newtonian mode | `CHANGELOG.md` section core-v0.3; wave-1 journals | byte regression of the twelve wave-1 set-ups |
| core-v0.4 (f9323185) | seven wave-2 source branches | `RELEASE-v0.4.md` | byte regression PASS; branch tests on the merged build |
| core-v0.5 (c3eb42e0) | threaded build, MPI, cosmo-amr, scalar-3 | `RELEASE-v0.5.md` | byte regression PASS; card check PASS (core-20261121-074846-e830785) |
| core-v0.6 (984bde68) | newton-2, faces, idsolve-2 | `RELEASE-v0.6.md` | byte regression 75 of 75; card check PASS (job 4800) |
| core-v0.7 (5f75e5b9) | noise level 2, step limit, preempted runs, gauge-2, clump-2 | `RELEASE-v0.7.md` | byte regression 75 of 75; quick tests; card check PASS (q0039) |
| core-v0.8 (01d4aeeb) | restart-finder | `RELEASE-v0.8.md`, `JOURNAL-restart-finder.md` | byte regression 75 of 75; MPI smoke test; card check PASS (K3 in part refuted, recorded) |
| core-v0.9 (ad54460e) | faces-finder | `RELEASE-v0.9.md`, `JOURNAL-faces-finder.md` | byte regression 75 of 75 (core-20261128-020122-3a1a3dd); branch tests on the merged build (core-20261128-021251-d4575ac); restart test (core-20261128-020910-9292e5d); card check PASS (core-20261128-052151-e5a2d55); release builds 75 of 75 (core-20261128-182735-9bbd102) |

Second agents: the fresh-context verifier of G2 (`VERIFIER.md`, decision 0016) recomputed
a sample of the package's numbers from the manifests; its text defects were corrected
(CHECKLIST C16).

Reviews of track findings that named core (batch 42, [JUDGEMENT] of the lead, runs named):
Track A's guard stop of its coarse member begins as a non-finite deposit at the origin
one cycle before the guard stops (core-20261128-183043-e270622, -184203-896492d), a defect
of the release recorded in `NEXT_SOURCE.md` item 1; Track A's restart step of S1L is tested
by RS (core-20261128-184151-393d854), outcome in `JOURNAL.md`.
