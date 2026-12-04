# Trial merge `core/union-v13`: the five ready branches on core/nrpic and main

Session of batch 69 (2026-12-02, slot `wt/core-s3`), decision 0079 item 3. This is a tested
union for the release session, not a release: nothing is published for it, no changelog or
release file is final, and the card checks are not judged here.

## 1. What was merged, in this order

| Step | Ref | Commit | Result |
|---|---|---|---|
| base | `origin/core/nrpic` | ff947da12 | `git switch -c core/union-v13` |
| 1 | `main` | b2dd2e8d2 | clean |
| 2 | `origin/core/tracks-acf` | 763932dd0 | clean |
| 3 | `origin/core/defects` | d19327257 | ONE conflict, `tracks/core/DISK.md` |
| 4 | `origin/core/kick-order2` | b82a87c14 | clean |
| 5 | `origin/core/kick-family` | c8ef5d43d | clean |
| 6 | `origin/core/tt2-ensemble` | 108e62bec | clean |

Union head before the tests: d87740ef0. Against main the union changes 19 files of
`athenak/src` (+1824 -20) and 10 files of `python/nrpic`, `problems`, `scripts` (+3192 -1).

## 2. Conflicts

- In source: none. Git merged every file of `athenak/src`, `python/nrpic`, `problems` and
  `scripts` by itself.
- `tracks/core/DISK.md` (step 3): core/nrpic's section "Batch 64 (session core-lead-64)" and
  core/defects' section "Batch 65, session defects" were appended at the same place. Both are
  kept, batch 64 first, with one empty line between them; no line of either was changed.
- Files that more than one branch changed and that merged without a conflict (the places a
  release session should read once): `athenak/src/CMakeLists.txt` (tracks-acf, defects,
  kick-order2, kick-family: one source file each), `scalar_field/scalar_field.hpp` and
  `scalar_field_noise.cpp` (defects: the lockstep check; kick-order2 and kick-family: the kick
  option), `scalar_field/scalar_field.cpp` and `scalar_field_kick2.cpp` (kick-order2,
  kick-family), `python/nrpic/sf_tt2.py` (core/nrpic, defects, tt2-ensemble),
  `python/nrpic/sf_kick2.py` and `problems/scalar/usr_stochastic_consistent.athinput`
  (kick-order2, kick-family). The files of tracks-acf reappear in defects because defects was
  cut from tracks-acf.

## 3. Tests (predictions U1, U2 of `JOURNAL-noise-draws.md` entry 1, written before the runs)

Processor build `.work/build_cpu_union/src/athena` of this worktree (g++ 11.4.0, Kokkos
Serial, 193 s), sha256 in the summaries of the runs.

| Test | Run | Result |
|---|---|---|
| U1 byte regression against release core-v0.12 (`/data/haiyangw/nrpic/.work/build_cpu_v12/src/athena`), `analysis/release/regress_v04.py`, twelve set-ups, 3 cores | core-20261202-203127-5ed136f (figure core-20261202-204016-9be3686, looked at: twelve bars, one colour) | 75 of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10); classes a, b, a+b, other empty: REGRESSION PASS. U1 held |
| U2 (b) `core_defects`: `examples/f8l32_s0.1.athinput` to t = 1, flat table, kicks on, against `scratch/core/exe/core_defects/athena_cpu` | core-20261202-203149-fe00c42 | 12 of 12 output files identical |
| U2 (c) `core_kick-order2b`: `examples/usr_stochastic_consistent.athinput` to t = 1.26 against `core_kick-order2b/athena_cpu` | same run | 12 of 12 identical |
| U2 (d) `core_kick-family`: `examples/usr_stochastic_consistent_time.athinput` to t = 1.26 against `core_kick-family/athena_cpu` | same run | 12 of 12 identical |
| U2 (a) `core_tracks-acf`: `examples/deposit_cap_spread.athinput` (pcs) against `core_tracks-acf/athena_cpu` | core-20261202-203759-1ed70e6 | 13 of 13 identical (304 s per executable) |

The first run of U2 is closed as failed: its case (a) did not start with either executable
(my script named the particle file relatively; the cases b, c, d of that run are complete and
are the ones quoted). The rerun of (a) names the file absolutely. U2 held in all four cases:
the union writes the bytes each branch's published executable writes on that branch's example.
Figures of both runs looked at (bars of identical files, no differing file).

`core/tt2-ensemble` is Python only (`python/nrpic/sf_tt2_mean.py`): no deck. Its unit tests
were not rerun here.

## 4. What the release session still has to do

1. Judge the card checks, which is the lead's part and not this session's: q0156
   (`noise_kick_consistent`), q0163 (tracks-acf), q0167 (kick family), q0168 (defects).
2. Build the card executable and the threaded and MPI processor executables of the union (only
   the serial processor build exists, in this slot), and run the card regression.
3. Rerun what was not run here: the scalar-field regression of the decks of `problems/scalar`,
   the restart test, the MPI smoke test, the chain tests, the quick tests; the unit tests of
   `sf_tt2_mean` (`tracks/core/analysis/tt2_ensemble/t_mean_unit.py`) and of `sf_kick2`.
4. Changelog and release file: the changes WITHOUT an option are those of core/defects
   (`tracks/core/interfaces/CHANGELOG-defects-draft.md`: every run with `potential = table`
   changes its bytes; a run whose lockstep data are not finite stops with status 3;
   `deposit_cap_spread = shape` with `cic` stops at start-up); the options are those of the
   branches' drafts. Interface texts to copy into `coord/INTERFACES/` from
   `tracks/core/interfaces/`.
5. Decide whether `core/noise-draws` (the two-draw ensemble, on top of this union, same
   session) goes into the same release; its option is off when absent.
6. `tracks/core/DISK.md`: the regression run of this union holds 8 GB and is superseded as
   soon as the release's own regression exists.
