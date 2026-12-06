# JOURNAL of core

Append-only, newest at the bottom, one entry per session:
`## <UTC time>  session <name>  commits <a>..<b>  runs <ids>` followed by
did / found / evidence / changed my mind about / open. Predictions are written here before
a test runs, outcomes after.

## 2026-11-15T14:53Z  session core-lead (integration of wave 1)  commits 74ed745..048bd93 (and this edit)  runs: core-20261115-065452..150426, list in stage/G2/EVIDENCE.md

Helpers of this wave and their own journals: interfaces (`tracks/core/interfaces/JOURNAL.md`),
verify (`tracks/core/verify/JOURNAL.md`), id (`JOURNAL-id.md`), rng (`JOURNAL-rng.md`),
coll (`JOURNAL-coll.md`), scalar (`JOURNAL-scalar.md`), newton (`JOURNAL-newton.md`),
mp (`JOURNAL-mp.md`).

### Did (before the tests)
- Merged into core/nrpic, in this order: core/rng (fcc3179), core/collisions (c88804c),
  core/scalar-field (65648c8), core/id-extrinsic (dc93a72), core/multi-puncture
  (7c11538), core/newton (66bd4c3). Textual conflicts only in the newton merge
  (CMakeLists.txt source list, end of NrpicInit, members before `private:` of
  particles.hpp), resolved by keeping both sides.
- Two maintainer fixes on top: 0f11630 (format-2 curvature `+=` instead of `=`, so that
  the Bowen-York curvature of moving punctures survives; the hazard named by mp) and
  609a875 (collisions refused with `pusher = newton`, whose lapse slot holds the
  potential).
- test2_numbers.json (1.5 MB) of the id package replaced at the tip by its gzip copy.
- Builds from a snapshot of the source (git archive): baseline = main source at 74ed745
  (`.work/build_cpu_base`, `.work/build_gpu_base`), merged = 609a875
  (`.work/build_cpu_609a875`, `.work/build_gpu_609a875`). The merged processor build
  has the same nine compiler warnings as the baseline, none in new files.
- Independent check of the random-number twin (not a run of the code): 3000 keys incl.
  zero and all-ones counters and keys, python/nrpic/rng.py philox4x64 against numpy's
  Philox (my own counter mapping): 0 mismatches.

### Predictions (written before the runs)
P1 Byte regression, processor, baseline vs merged, newton's tool (cases geo, boris, dep,
   east, os, jeans, binary) and rng's tool (c1-c5): every output file identical except
   the 35-36 never-set bytes of mesh restart headers (offsets 8252-8287, known from the
   scalar and rng packages). Refuted by any other differing byte.
P2 nrpic_cf regression (mp's regress_cf.athinput, id's cf_table_regress.athinput),
   processor: all data files identical between baseline and merged. Refuted by any
   differing data file.
P3 Verify suite on the merged executables: G 104/104 on processors; O 13/13, F 13/13,
   L (variant number) 10/10 on a card, numbers equal to the verify package's to the
   printed digits (the card is not byte-reproducible with deposit, so O and L may differ
   in the last digits; a change above 1e-10 relative in M_AH or delta would refute).
P4 Quick tests of the merged packages, merged processor executable: rng table equal to
   the twin bit for bit; collision replay and option-absent identity as on the branch;
   scalar test 1 (wave) orders 2/4/6; Newtonian point-mass field error 1.61e-2 at N=32
   (to 3 digits); Bowen-York static data at one resolution equal to mp's numbers; id
   test-0 reader agreement 1e-16. Refuted by any verdict that differs from the branch.
P5 Combined initial data (new test, needs the fix 0f11630): K_ij of a run with a format-2
   table and a puncture with momentum equals, to rounding (1e-15 relative), K_ij of the
   same table with a momentum-free puncture plus K_ij of a format-1 table with the same
   u(r) and the moving puncture. Without the fix the Bowen-York part would be missing
   (difference of order P psi^-2/r^2). Refuted by a difference above 1e-13 of max|K|.

### P5, first outcome and revised criterion (15:04Z, before the rerun)
- Run core-20261115-150315-23eca56 (merged processor executable): K(comb) - [K(A) + K(B)]
  is 9.96e-8 of max|K| at most, while K(comb) - K(A) = K(B) is of order one (5.9 in
  K_yy): the Bowen-York part is present, but my criterion of 1e-15 failed. Cause, not
  yet tested when this is written: the `.bin` dumps are single precision (the interfaces
  helper had recorded it, diagnostics.md), so each of the three stored values carries a
  float32 rounding; I predicted with double precision in mind. A failed prediction of the
  analysis, kept on record.
- Revised criterion (written before the rerun): point by point
  |Kc - (Ka + Kb)| <= (ulp32(Kc) + ulp32(Ka) + ulp32(Kb))/2; PASS if no point of any
  component exceeds it. Refuted by a single point above the bound.
- The first combined runs inside core-20261115-145448-3629622 (processors) and
  core-20261115-145939-3629622 (card) failed before P5 started: the command line set
  parameters that regress_cf.athinput does not have (AthenaK refuses them). The P5 input
  is now written by the script.

### Outcomes (15:06Z)
Executables: processor baseline `.work/build_cpu_base` (main source 74ed745), merged
`.work/build_cpu_609a875`; card baseline `.work/build_gpu_base`, merged
`.work/build_gpu_609a875` (sha256 in `scratch/core/tmp/lead/exe_sha256.txt`).
- P1 HOLDS. Newton's tool, processors: geo, boris, dep, east, jeans, binary identical in
  every file; os identical except the restart files, which differ in 34 bytes at
  offsets 10858-10893 = the never-set mesh_indcs bytes (masked comparison: IDENTICAL,
  18 files) (runs core-20261115-145316/145317 geo, -145318/145319 boris, -145320/145325
  dep, -145329/145337 east, -145344-5407341/-145755-3629622 os, -150203/150210 jeans,
  -150217/150256 binary). rng's tool, processors (core-20261115-145323-5407341): c1-c4
  identical; c5 differs only in the three mesh restart files, 32 bytes inside
  8253-8288 (masked: IDENTICAL, 10 files). Card (job 4430, core-20261115-145921-3629622):
  c1, c2 identical; c3-c5 deposit, baseline differs from itself in the same files, no
  verdict (as predicted for the card).
- P2 HOLDS. regress_cf IDENTICAL (16 files) on processors (core-20261115-145448-3629622)
  and on the card (core-20261115-150426-9377fe8); cf_table_regress IDENTICAL at the start
  on the card (6 files, start-only comparison); its full processor comparison is still
  running inside core-20261115-145448-3629622 at the time of writing (see the next entry).
- P3 HOLDS. G (processors, core-20261115-065452-3629622) 104/104, all 104 values equal to
  the verify run. O (core-20261115-065901-3629622) 13/13: first horizon mass
  1.000352575670864 as before, max|M_AH - 1| equal to 3e-12 relative. F
  (core-20261115-065903-3629622) 13/13, every value equal to all printed digits. L
  (core-20261115-065904-3629622) 10/10, delta/linear - 1 equal to 2e-12 absolute (card
  deposit scatter). Card job 4429, 5 min 23 s.
- P4 HOLDS for what was rerun. rng kick demonstration D1 (core-20261115-145543-3629622):
  14 of 14 expectations, checksums of a1 and n1 identical to the rng helper's build
  (run core-20261115-121609-fb0491a). Collision replay (core-20261115-145545-3629622): 7
  of 7 cases, momenta to 8.9e-16 (flat) and 9.8e-15 (curved), as on the branch.
  Scalar test 1a (core-20261115-150004-3629622): orders 1.991, 3.957, 5.918 as on the
  branch. Newtonian point mass (core-20261115-150209-3629622; the first attempt
  core-20261115-150002-3629622 failed in my driver, input not copied): rms force error
  1.609e-2 and 4.94e-3 at N = 32, 64, order 1.70, as on the branch. Bowen-York reference
  (check_bowen_york.py) and the id derivation (check_derivation.py) pass when rerun
  (pure Python, no run id). Not rerun: id test 0 reader, mp static series.
- P5: first criterion FAILED (single-precision dumps, entry above); with the revised
  criterion it HOLDS on processors (core-20261115-150404-9377fe8) and on the card
  (core-20261115-150426-9377fe8): no point of any K_ij component above the float32
  rounding bound (largest ratio 0.998), while K(comb) - K(A) = K(B) up to 5.9.
  Figure `fig_cf_combined.png` in the run directory looked at.
- The rng helper's pending card job 4414 had run (5 runs, core-20261115-135211..135312-
  a6e5c46): table equal to the twin, demonstrations D1 and D2 pass on the card, card
  regression c1, c2 identical, c3-c5 no verdict. Its five manifests, 25 manifests of the
  scalar package and 9 of the id package, left untracked in the helpers' worktrees, are
  copied into tracks/core/runs/ and committed with git add -f (harness/RULES.md).
- id package, the nine card runs that finished after its session: test2_evolution.py
  (core-20261115-145804-3629622) ran for t2 and crashed for t3 (zero-size array of the
  unstable fixed-gauge bound ball); details in JOURNAL-id.md, lead entry.
Card time of this session: 0.10 card-hours (jobs 4429, 4430, 4431).

### Check of the work packages from their artefacts (step 1 of the lead's task)
- doc: CONFIRMED at the paper source the corrections I sampled (L945 "<~ 10^-3", L641
  first-order deposit, L680-682 filter without a pass count, L1340 64.15625 M and L1360
  64.175 M, L926 Staley, L836 independent integration, L1393 no cosmology). NOT
  CONFIRMED: the D1 format read-back (not rerun; figures d1_*.png not opened by me).
  WRONG: nothing found.
- verify: CONFIRMED by rerun on the merged executables (G, O, F, L; above); paper
  locators L917, L1138, L1199, L971 checked. Small defect fixed: `options_at.py` gave
  empty results when run from its own directory as its README says (ls-tree paths are
  relative to the cwd); now `--full-tree`. NOT CONFIRMED: the prolate and cluster rows
  (re-read of earlier files only). Observation: the dust-collapse figure shows one
  lapse point at t = 25 M off by 1e-5 (OPEN.md item 17).
- rng: CONFIRMED twin = numpy Philox on 3000 new keys (my own mapping) and the kick
  demonstration D1 on the merged build with checksums equal to the branch build; the
  pending card job 4414 had run and passed. NOT CONFIRMED: the 253 statistical tests,
  the card cost numbers. Figures fig_kick_demo, fig_rng_pvalues looked at (card p-values
  run a little below the diagonal at mid quantiles, within the KS band of 58 tests).
- coll: CONFIRMED replay (7/7 on the merged build, same numbers). Figures of the
  relaxation and of the Kn = 3 cluster looked at; the cumulative energy gain in the
  figure (1.25e-5 and 0.55e-5 for f = 2, 1 at Kn = 3) agrees with the per-collision gains
  of the report times about 5200 collisions. NOT CONFIRMED: rate, conservation,
  reproducibility runs (not rerun).
- scalar: CONFIRMED test 1a orders on the merged build. NOT CONFIRMED: tests 2-6 (not
  rerun). Fixed: its 25 manifests were never committed on its branch (now added).
- id: CONFIRMED format-1 regression and the combined curvature (P2, P5), derivation
  script passes. The nine queued card runs had finished; analysis partly done (lead
  entry in JOURNAL-id.md). Defect: the t3 analysis crashes on a run without particles.
- mp: CONFIRMED reference module (check_bowen_york.py passes) and the semantic merge
  hazard it named (fixed, P5). NOT CONFIRMED: evolved runs (used executable 7a60df2).
  Observation not discussed by the package: the light horizons drift by 1.3 to 1.5
  percent in 16 M (OPEN.md item 10).
- newton: CONFIRMED point-mass field on the merged build (same numbers). Observation:
  the potential at the probes converges by 1.5 only from N = 64 to 128 in the package's
  figure field_point.png (not discussed). NOT CONFIRMED: collapse, wave, restart (not
  rerun).
- Written by the lead: tracks/core/CHANGELOG.md (core-v0.3 = 609a875), stage/G2/
  EVIDENCE.md, OPEN.md, CHECKLIST.md (filled), STAGE_REPORT.md (nrpic-stage report).
  The write of stage/G2/REPORT.md was refused by this session's write guard for
  subagents; its content is distributed over these files and this entry.
- Changed my mind about: card regressions. I planned byte comparison on the card for
  every case; with deposit only a comparison at the start, or against the baseline's own
  scatter, is meaningful (scripts/README.md corrected).
- P2, completion (15:12Z): the processor comparison of cf_table_regress inside
  core-20261115-145448-3629622 ended IDENTICAL (9 files, never-set restart bytes masked);
  that run exits 1 because its P5 part used the first, faulty set-up (entry above). P2
  HOLDS on processors and on the card.

## 2026-11-20T22:10Z  session core-lead (wave 3: merge of the seven wave-2 branches, release candidate core-v0.4)

State found: worktree clean at d377d12d, main merged (ff1591bd). No `RELEASE-v0.4.md`,
no `scratch/core/exe/core_nrpic_v04/`: nothing of this step existed. No pause flag.

### Review of the seven branches as maintainer (git diff main...<branch> -- athenak/src python problems scripts docs)

Tips taken: core/requests-b f134b775, core/gauge 58d10777, core/scalar-2 207424d2,
core/clump-curvature 56d7335c, core/id-solver d88ff4f9, core/requests-adf b6041dbc,
core/collisions-2 8c03bc96 (the last two still write records; `athenak/src` of every
branch is unchanged since the commit of its published executables [VERIFIED: `git diff
<COMMIT of READY> <tip> -- athenak/src` empty; clump-curvature two comment lines]).

- requests-b: PASS. New parameters read with DoesParameterExist (parameter dump of old
  inputs unchanged). Two changes act without an option: (i) the 36 never-set bytes of
  `Mesh::mesh_indcs` are zero (restart files change in these bytes, G2 OPEN item 15);
  (ii) the sign of axy, ayz in `z4c_linear_wave.cpp` (upstream tensor was transverse only
  for k2 = 0 or k along an axis) and the error routine compares at the final time: an
  existing oblique linear-wave input with k2 != 0 changes. Both are documented
  corrections (docs/UPSTREAM_DEFECTS.md).
- gauge: PASS. Everything in `z4c_gauge_ext.hpp`, a loop of its own after the main
  right-hand-side loop; three hook lines.
- scalar-2: PASS. Two new files; hooks guarded by options. With all three kicks off the
  stage no longer synthesizes noise fields (nothing reads them; dumps call
  NoiseFieldsOfState themselves).
- clump-curvature: PASS. One new header, additions in nrpic_cf.cpp; a Gaussian with
  p/s keys was a fatal error before.
- id-solver: PASS. New boundary kind `mg_robin`, `SolvePoisson`; everything behind
  `<particles> id_solve`.
- requests-adf: PASS with three corrections that act without an option, to be listed in
  the changelog as behaviour changes: (1) m = 0 particles on the mesh metric are tracers
  on timelike geodesics (releases v0.2, v0.3: null); `zero_mass = null` gives the old
  rule; light rays (m = -t_e, at least -1e-30 in cosmo/ic/ray_ic.py line 11) are not
  affected [VERIFIED by reading]; (2) `Driver::Finalize` no longer advances `last_time`
  for an output written off its schedule, so the parameter dump embedded in such final
  files changes in `last_time` lines; (3) analytic metrics honour `alpha_exc` (default
  -1: off) and remove flagged particles. NRPIC_NIDATA grows from 3 to 4 (PPERI); the
  restart format keeps three integers per particle.
- collisions-2: PASS. `coll_energy` absent leaves the cell kernel arithmetic as it was;
  known from the package (JOURNAL-coll2.md, outcome D, run core-20261119-141059-f3ccf56):
  on a card collisional runs with the options absent differ from release v0.3 at rounding
  (momenta 2e-14), same pairs; processors byte-identical.

Merge order (small conflicts): requests-b, gauge (both z4c.cpp/hpp), scalar-2,
clump-curvature, id-solver, requests-adf, collisions-2 (the last three share
nrpic.cpp, particles.hpp, CMakeLists.txt, docs/FORMATS.md).

### Predictions, written before the merge is built or run

R  Byte regression on processors, merged executable against release core-v0.3
   (`.work/build_cpu_v03/src/athena` of the main checkout), twelve set-ups of wave 1
   (geo, boris, dep, east, os, jeans, binary of `tools/regress_relativistic.py`; c1-c5
   of `analysis/rng/run_regression.py`), same arguments, new options absent. Predicted:
   every output file identical except two classes, both intended corrections:
   (a) restart files: the 36 never-set bytes of the mesh header (now zero);
   (b) files that embed the parameter dump (restart, bin) and are written by
       `Driver::Finalize` when the run stops off the schedule of an output: lines
       `last_time = ...` of that dump only.
   Refuted by any other differing byte: a data value, a history line, a snapshot, a
   parameter line other than `last_time`, a missing or extra file. Then the branch that
   causes it is found by bisection over the merge commits and left out.
Q  Quick test of every merged branch on processors: the example its READY names, run
   with the merged executable and with the branch's published `athena_cpu`, gives the
   same bytes (same exceptions (a), (b), which the branch executables do not all have).
   Refuted by a differing data byte: two branches would then interact in one kernel
   (the push kernel of nrpic.cpp is shared by requests-adf and collisions-2; gauge's
   journal entry 3 records that a term inside a kernel moved last digits of unrelated
   runs). Each example must also show the physical number its READY states (same
   executable source, so this is a check of my driver, not a new test).
C  Card executable: the examples run to their end on one A100 (exit 0) and agree with
   the processor runs to rounding where no deposit sum is involved (lw_oblique error
   norms to 1e-12 relative, id-solve iteration counts equal); with deposit, agreement
   to 1e-10 at the start. Refuted by a crash or a difference above these bounds.

### 22:08Z to 22:55Z, recorded on 2026-11-21 by the session that continued (the first one was cut at 22:34Z by the usage limit)

Merges made by the first session, one commit per branch, in the order planned: 3ab47062
(requests-b), 120aa7cf (gauge), 54dc527e (scalar-2), e2498da4 (clump-curvature), de42b294
(id-solver), 7b0fcf27 (requests-adf), f9323185 (collisions-2, 2026-11-20 22:05:31Z).
Builds, both from scratch after the last merge [VERIFIED: build logs, 221 and 225
compiled objects, configure lines of a new directory]: processors
`.work/build_cpu_v04rc` 22:05Z to 22:08:31Z (156 s), card `.work/build_gpu_v04rc`
22:16:11Z to 22:35:00Z (1129 s). The tree was clean at those times (`git.dirty = false`
in the manifests registered at 22:08:49Z, 22:16:07Z and 22:27:24Z) and `git diff f9323185
HEAD -- athenak python problems scripts` is empty today.

Outcome of R (run core-20261120-221607-4985804, 3 cores, 398 s; the first attempt
core-20261120-220849-cea5881 ended FAIL through the driver's own rule: the case binary
writes no file and had "nothing compared"; rule corrected in 49858043, same runs):
PREDICTION HELD. 12 set-ups, 73 output files and 2 sets of log result lines compared:
60 files identical, 8 of class a (the five restart files of os, the three of c5: 36
non-zero unset bytes in the release, 0 in the candidate), 5 of class b (jeans
`bin/JeansWave.hydro_w.00001.bin`: `<output2> last_time` 0.1 against 0; c3: four final
bin files, `last_time` 200 or 50 against 0), none of class a+b, none other. Every data
byte, history line and snapshot equal. sha256 of the candidate processor executable
8bff3107...d506, of the release d983155b...c25c.

Outcome of Q, first attempt (run core-20261120-222724-75e323c, 1 core, 1663 s, exit 1):
the driver printed QUICK TESTS FAIL for one item, `clump/particles.json`, class other
("2240 and 2237 bytes"). That file is not written by AthenaK: `problems/ic/make_ic.py`
writes it during the preparation of the run directory and records the output directory
in it (`.../clump/branch` against `.../clump/new`: 3 characters, the only differing
line; `diff` of the two files, checked today). Everything AthenaK wrote is of class
identical or b: lw16 3 identical + 1 b, leak 7, eta 7 + 1 b, sr 4, clump 5, ids 8,
tracer 3, pert 2, coll 4; all 13 numbers inside their bands. So Q held in substance and
the verdict line is a defect of my driver (it compared a preparation product). The run
stays on record as failed; the driver is corrected (preparation products are listed
before AthenaK starts and reported separately) and the test is run again.

## 2026-11-21T02:58Z  session core-lead-2 (wave 3, evening batch: release candidate core-v0.4, continued)

State found: branch at e22fd12c (pushed), one untracked file of the first session
(`analysis/release/fig_regress_v04.py`, complete, never run), run
core-20261120-222724-75e323c registered and not closed. No `RELEASE-v0.4.md`, no
`scratch/core/exe/core_nrpic_v04/`. No pause flag. main merged (0d35ba93; no source in it).
Late commits on two merged branches, records only [VERIFIED: `git diff --stat
HEAD...origin/core/<b>`]: requests-adf bc38aafc (READY text, card judgement figure,
REQUESTS_ADF.md, diagnostics.md, multi_puncture.md), collisions-2 6801bffb and 4c798e7a
(collisions.md, docs/COLLISIONS.md, journal, one outbox message). I merge them now: they
are the closed records of the two packages and the interface texts the release copies.
The card queue holds one job of core (4755), so one job of mine may be queued.

### Predictions, written before the runs

Q2 Quick tests again with the corrected driver, same executable (sha256 8bff3107...),
   4 cores. Predicted: every file AthenaK writes has the bytes of the first attempt
   (processor runs are reproducible), so 43 files identical and 2 of class b against
   the branch executables, none other; the 13 numbers the same in all printed digits;
   among the preparation products only `clump/particles.json` differs between the two
   directories. Refuted by any file of class other, a number outside its band, or a
   number that differs from the first attempt.
C  (first session, above) stays as written. What I add before the card job, with my
   own expectation where it differs:
   C1 every case of the list ends with status 0 on one A100;
   C2 the 13 numbers of the quick test, computed from the card runs, lie inside the same
      bands; exception I expect: `sr_H_ratio_start` (2.6e-12, a rounding residual of the
      slice) may leave [2e-12, 3.2e-12] on a card only if the slice differs, and the
      READY of scalar-2 says the slice is bit-identical on a card, so I predict inside;
   C3 ids: 17 outer iterations as on processors; coll: 141140 collisions and no pair
      without a root, as on processors (the READY of collisions-2: no acceptance flips);
   C4 against the processor runs of the same inputs: tracer |r_card - r_cpu| <= 1e-9 M
      over 300 M; clump M-norm2 and H-norm2 at t = 0 within 1e-10 relative; leak
      alpha_max within 1e-10 relative at every record; pert snapshots within 1e-12;
   C5 lw: I expect the first session's bound "error norms to 1e-12 relative" to FAIL as
      written: the error norm (5.3e-11 at 16 cells, 5.9e-12 at 32) is a difference of
      fields of order one, so card rounding of 1e-16 to 1e-15 in the fields is 1e-5 to
      1e-3 of it (the READY of requests-b has 7.561685e-11 against 7.561707e-11 for the
      circular wave, 2.9e-6 relative). My bound: |RMS-L1(card) - RMS-L1(cpu)| <= 1e-14
      absolute at both resolutions, order from 16 to 32 cells inside [3, 13].
   Refuted by a crash, a number outside its band, a differing count in C3, or a
   difference above the bounds of C4 and C5.

Correction of Q2 before the run (02:59Z): the counts "43 identical" above, and the
per-test counts of the first attempt, include five preparation products that were equal
(leak `particles.nrp`, clump `particles.nrp`, ids `gauss_h0p5.nrp` and `.json`, coll
`box.nrp`). Of the files AthenaK writes the first attempt has 38 identical and 2 of
class b; that is what Q2 predicts, with 6 preparation products reported separately, one
of them differing (`clump/particles.json`).
Card list `analysis/release/card_v04.list`: the eleven cases of the quick test with the
particle files that run core-20261120-222724-75e323c prepared (checksummed as inputs).

### Outcomes (2026-11-21)

Q2 (run core-20261121-025955-bd47414, 4 cores, 537 s, exit 0, QUICK TESTS PASS):
PREDICTION HELD. Of the files AthenaK writes, 38 identical and 2 of class b against the
branch executables (lw16 `bin/lwo.z4c.00001.bin`: `<output2> last_time` 1000 against 0;
eta `bin/bye.con_H.00001.bin`: `<output3> last_time` 10 against 0: the branch
executables of requests-b and gauge do not have the Finalize correction of
requests-adf), none other. Six preparation products, one differing
(`clump/particles.json`, the directory name). The 13 numbers equal those of the first
attempt bit for bit, and every file the merged executable wrote equals its file of the
first attempt (56 files compared; `particles.json` of clump and clump0 aside). So the
merged executable gives, for the example of each branch, the bytes of that branch.
Figure `fig_quick_v04.png` looked at. What it shows beyond the bands: the oblique-wave
error falls by 2^3.17 from 16 to 32 cells, not 2^6: at 32 cells it sits a factor 7 above
the sixth-order guide. The package found a part of second order in the amplitude that
does not fall with resolution after one period (READY of requests-b, test T8), which
would give this [JUDGEMENT: not tested here]; the band [3, 13] of my quick test is
therefore a weak check of the order and no more than "the generator and the error file
work". Layout defects of the figure (axis labels over tick labels and over the next
panel, one title cut) corrected in the driver; the figure is remade from the same runs
(`--analyse-only --runs`).
Regression figure: run core-20261121-030235-cc329f5 (supersedes -030223-bd2eddc, whose
legend covered a bar), looked at: 75 compared items, 62 identical, 8 a, 5 b, no other.
Option scan `verify/options_at.py core-v0.3 HEAD`: 61 added, 0 removed, 0 changed
defaults (`scratch/core/tmp/lead_v04/options_v03_v04.json`).

### Publication and records (2026-11-21T03:10Z to 03:15Z)

- Published `/data/haiyangw/nrpic/scratch/core/exe/core_nrpic_v04/`: `athena_cpu`
  (sha256 8bff3107...8955d506, the executable of R and Q2), `athena_gpu` (sha256
  ab3ee2a6...4143623b, the executable the card job holds as `batch.list.exe`), `COMMIT`
  (source f9323185), `SHA256SUMS` (checked), `READY` (19 new options or groups, one
  example input each, all 25 example inputs exist in the tree [VERIFIED: test -f]),
  `branches/READY.<branch>`.
- Written: `RELEASE-v0.4.md` (REGRESSION PASS), `CHANGELOG.md` section core-v0.4,
  `stage/G2/OPEN.md` first section (no branch left out; items 6, 7, 9, 15 changed by the
  release; defects a to i), `stage/G2/EVIDENCE.md` section of the candidate, STATUS,
  HANDOFF.
- Review of the first session's merge resolutions by reading (`git show --cc`): hand
  resolutions in z4c.cpp/hpp, CMakeLists.txt, nrpic.cpp, nrpic_io.cpp, particles.hpp,
  docs/FORMATS.md, rng.md are unions of both sides; in `NrpicPush` the order is
  perturbing kick, test kick, accretion bracket. Q2 is the test that each side kept its
  behaviour.
- Not changed: the comment of `NrpicCollideOptions::ext` (columns 32 to 35, should be
  36). A source edit after the tests would make the published executables differ from
  the source commit; it is OPEN.md item f.
- Changed my mind about: the times in my headings (I wrote estimates 03:00Z and 03:12Z
  where the clock said 02:58Z and 02:59Z; corrected from `git log`), and the count of
  Q2 (corrected before the run).
- Card check: job 4758 queued at 02:59Z behind 4755 (core), 4756 (C), 4757 (E); both
  cards busy until about 03:27Z and 03:36Z (squeue at 03:12Z). Its outcome is recorded
  below when it has run; until then RELEASE-v0.4.md and READY say PENDING.

### Prediction S, written before the run (2026-11-21T03:16Z; processor work while job 4758 waits)

The quick test runs nine example inputs; the READY I published names others that no
run of the merged executable has started. S: six of them on processors, merged
executable against the executable of the branch (driver `analysis/release/more_v04.py`):
boost (`idsolve/gaussian_boost.athinput`, 32 cells: id_vector), spin
(`clump/clump_spin.athinput`: comp0_s3, initial data), pairh
(`tests/pair_horizon.athinput`: pair surface, two steps), uneq
(`puncture/by_unequal.athinput`, one step: shift_eta_profile on a pair), acc
(`tests/accretion_static.athinput`, 400 steps: removal record, flux spheres, pericentre
counter), kepler (`tests/newton_point_mass.athinput`, 100 steps: newton_pm_mass).
Predicted: all twelve runs end with status 0 and every file AthenaK writes is identical
or differs in class a or b only. Refuted by a file of class other, or by a non-zero
status of the merged executable where the branch executable ends with 0. If both end
non-zero for a case, my arguments are at fault and the case says nothing about the
merge. Not covered by any run of the merged executable even then: waveform_at_new_time,
lapse_leak on a ball, the restart schedule after a stop, the periodic Newtonian box.

Outcome of S (run core-20261121-031604-dccccbb, 4 cores, 285 s, exit 0, MORE EXAMPLES
PASS): PREDICTION HELD. All twelve runs status 0. 42 files AthenaK wrote: 40 identical,
2 of class a (`rst/acc.0000{0,1}.rst`: 36 non-zero unset bytes with the executable of
requests-adf, none with the merged one), none of class b, none other. Per case (files):
boost 7, spin 4, pairh 8, uneq 9, acc 8 (6 + 2 a), kepler 6. Preparation products equal
in both directories except `spin/particles.json` (directory name). Wall times of merged
and branch executable within 3 per cent of each other except acc (3.6 against 4.0 s).
Figure `scratch/core/core-20261121-032134-8dd42e4/fig_more_v04.png` looked at (third
drawing: the first had its legend over the exit labels, the second a cut axis label).
With Q2: fifteen example inputs of the READY give, with the merged executable, the
bytes of the branch that wrote them. Still started by no run of the merged executable:
`waveform_at_new_time`, `lapse_leak` on a ball (`ball_leak`, `es_gauge`), the restart
after a stop (`restart_schedule`), the periodic Newtonian box, `clump_puncture`,
`jeans_mc`, the id-solver ball and torus, `accretion_tracker`.

Outcome of C (card run core-20261121-025945-54dc669, Slurm job 4758, one A100, 34 s =
0.0094 card-hours, started 03:27:57Z; judged by run core-20261121-033000-f1c0f5d, which
supersedes core-20261121-032851-5f911b8: same data and checks, labels of the figure):
CARD CHECK PASS.
- C1 held: all eleven cases status 0.
- C2 held: the thirteen numbers inside their bands on the card. `sr_H_ratio_start`
  2.6247552e-12 against 2.62475534e-12 on processors (5.4e-8 relative): inside, as
  predicted.
- C3 held: 17 outer iterations on both, conjugate-gradient steps and V cycles equal in
  every iteration; collisions equal in each of the 20 steps (141140), no pair without a
  root on either, 848 rejected on both.
- C4: tracer |r_card - r_cpu| at most 2.4e-13 M over 300 M (bound 1e-9; positions
  1.0e-12); lapse of the homogeneous universe within 2.6e-15 at all 65 records (bound
  1e-10); snapshots of the perturbing-force case bit-equal (bound 1e-12): held. Clump:
  `M-norm2` and `H-norm2` at t = 0 are equal in the six digits that file prints, which
  resolves 5e-6 and not my bound of 1e-10: that item, as I wrote it, is NOT TESTED by
  the file I named. The 21 columns of `clump.nrpic.hst` that do not vanish by symmetry
  (16 digits) agree to 5.0e-14 at t = 0 and 6.1e-11 after one step, so the first
  session's "with deposit, agreement to 1e-10 at the start" HELD on that file.
- C5 held: |RMS-L1(card) - RMS-L1(cpu)| = 9.0e-17 at 16 cells and 4.8e-16 at 32 cells
  (bound 1e-14); the order from 16 to 32 cells is 3.1677 on the card, 3.1676 on
  processors.
- The first session's bound "lw_oblique error norms to 1e-12 relative" FAILED as
  written: 1.7e-6 and 8.1e-5 relative. I expected this before the run (C5 above): the
  error norm is 5e-11 and 6e-12 on fields of order one, so rounding of 1e-16 in the
  fields is that fraction of it. Its other parts held (status 0, iteration counts).
- Reported, not judged (figure, middle panel): the largest difference of a history
  column over the column maximum. Over the columns above 1e-10 it is below 1e-10 in
  twelve of eighteen files; larger in `leak/flrwleak.cstat.hst` (Mr_mean 0.45, Mr_max
  0.2: |M|/[M] where both are at rounding in a homogeneous universe, M_max 2.7e-14),
  `leak/flrwleak.z4c.user.hst` (1.5e-6: one unit of the last of six printed digits of
  H-norm2), `sr` (max|H| and max |M|/[M]: 1e-3 to 2e-3 relative, 1.9e-13 and 8.7e-8
  absolute), `ids/gauss.cstat.hst` (Hr_max 2.4e-5), and the constraint norms of the
  linear wave (1e-21, differing at 1e-2). [JUDGEMENT] each is a quantity at rounding
  level or at the tolerance of a solve; none was tested further.
Figure `scratch/core/core-20261121-033000-f1c0f5d/fig_card_v04.png` looked at. Card time
of this package: 0.0094 card-hours of the one allowed.

## 2026-11-21T06:32Z  session core-lead-3 (batch 2a: merge of four wave-3a branches, release candidate core-v0.5)

State found [VERIFIED by the commands named]: `git merge --no-edit main` was a fast
forward to 66254fe4 (main carries release core-v0.4 and its tag); worktree clean; no
pause flag; no `RELEASE-v0.5.md`, no `scratch/core/exe/core_nrpic_v05/`. `squeue`: no
job of core queued or running (4769 of F runs, 4770 of C waits). Tips to merge (local =
origin): core/build-openmp 983351aa (source a9c34e7a), core/scalar-3 88544a5b (source
5cc28211), core/cosmo-amr bb360ef2 (source 1548d49c, the corrected fine-shape deposit),
core/mpi f9a2c022 (source ca46836a; since then only example inputs under
`problems/tests/`). Slurm job 4763 of package cosmo-amr (T14b, T10g) ended COMPLETED
after 9 min 55 s (`sacct -j 4763`); it is not judged by its package yet. Of package mpi
two finished runs are unjudged in its worktree: the one-rank flow-perturbation run
core-20261120-223502-f9a2c02 (manifest untracked there) and the two-card job 4733
(COMPLETED, 78 s). I do not write into those worktrees.

Review of the four diffs against main (`git diff main...<branch> -- athenak/src python
problems scripts docs`), overlaps found before merging [VERIFIED by reading the diffs]:
- build-openmp replaces the two `Kokkos::atomic_add` of the deposit kernel by
  `dep.Add` and brackets the particle loop by `thread_dep.Begin/End`; with
  `deposit_threads = private` the source array is OVERWRITTEN in `End` by the sum of
  the per-thread copies.
- cosmo-amr adds a third addition into the source array (branch `deposit_fine_shape`)
  with `Kokkos::atomic_add`: in the merged kernel it must become `dep.Add`, or the
  private mode would lose those shares.
- mpi adds `NrpicMpiDepositRemote()` after the particle loop (packets of clouds that
  reach other ranks, added with atomic additions through `nrpic_cloud.hpp`, a second
  copy of the leaf-cell loop): it must come AFTER `thread_dep.End`, and its copy of the
  kernel has no fine-shape branch, so `deposit_fine_shape` on several ranks would give
  the uniform spreading for the remote part of a cloud and the fine shape for the local
  part. Resolution planned: stop with a message on more than one rank for
  `deposit_fine_shape`, as mpi does for the options it has not ported; the same stop for
  the options of release core-v0.4 that write files or change particles outside the
  ported functions (to be listed from the merged source), and for the files of
  cosmo-amr written per rank.
- scalar-3 touches the scalar field and `utils/rng_mesh.hpp` only; it contains the
  commits of scalar-2, which release core-v0.4 has.

### Predictions, written before any merged executable exists

M  Order scalar-3, build-openmp, cosmo-amr, mpi (one merge commit each). Conflicts
   expected in `nrpic.cpp` (deposit kernel: omp against cosmo-amr against mpi),
   `particles.hpp`, `CMakeLists.txt`, `tracks/core/interfaces/rng.md` (scalar-3 against
   the stream registry of release core-v0.4) and the shared records (`STATUS.md`,
   `HANDOFF.md`). All four build as serial processor, card, threaded (omp) and MPI
   processor executables.
R  Byte regression of the serial processor executable against release core-v0.4
   (`/data/haiyangw/nrpic/.work/build_cpu_v04/src/athena`), the twelve set-ups of
   `regress_v04.py`, new options absent: all 75 items identical; classes a and b empty
   (release core-v0.4 has both corrections). Refuted by one differing file. Where I
   think it could fail: cosmo-amr changes code that runs without an option (the
   horizon finder and tracker for periodic meshes, the step limit in `z4c_newdt.cpp`,
   `nrpic_cosmo.cpp` setting the refinement function, the guard call in the driver);
   its own regression (T0c) was against core-v0.3 on seven set-ups.
R2 The MPI processor build started without mpirun and the threaded build at one thread:
   the same 75 items identical to release core-v0.4. (Against core-v0.3 the MPI build
   differed in 36 unset header bytes of the mesh restart files; core-v0.4 zeroes them,
   so I predict no difference now.) The threaded build at one thread: READY of
   build-openmp says its serial executable reproduces the release and the threaded one
   at one thread equals the atomic result; for gas with multigrid (jeans, binary) the
   iterates may differ between the Serial and the OpenMP back end even at one thread
   [JUDGEMENT: the plain sum in `Multigrid::CalculateAverage` is a reduction whose
   order the back end chooses]; I predict identical for the ten set-ups without
   multigrid and make no prediction for jeans and binary.
Q  One example per merged branch, merged serial executable against the branch's
   published processor executable, byte for byte (branches lack the two corrections of
   core-v0.4, so classes a and b may appear in restart files and final dumps):
   Q-s3  `problems/scalar/sr_stochastic_gauge.athinput` (con_signed), 12 steps:
         identical. And `usr_stochastic.athinput`, 12 steps: identical.
   Q-amr `problems/cosmo_amr/flrw_tracker.athinput` and `peak_amr.athinput` (short):
         identical to `core_cosmo-amr/athena_cpu` (source 1548d49).
   Q-omp `problems/tests/deposit_threads.athinput` with the threaded build: two runs at
         4 threads with `private` byte-identical; 1 against 4 threads within 1.3e-12 of
         the largest number of a file (READY section 3); the serial executable prints
         the note and gives the files of the deck without the option.
   Q-mpi `mpi_kerr_swarm.athinput` on 1 and 2 ranks: particle files byte-identical;
         `mpi_cluster.athinput` on 1 and 2 ranks: positions within 1e-13, history
         within 1e-11 (READY T3: 4e-15 and 5e-13 after 40 cycles), deposit identity
         1e-14. One rank of the MPI build against the serial executable: identical.
   New in the merged source and tested by no branch: `deposit_threads = private` with
   the fine-shape branch (threaded build, `peak_amr` or the refined deposit test with
   `deposit_fine_shape`): 1 against 4 threads within 1e-12 of the largest number, and
   sums conserved to 1e-13. Refuted by a difference of order of a cloud share (then
   an addition bypasses the private copies).
   Refuted in general by a file of class other, or a number outside the bound named.
C  Card (at most one card-hour; one job): the card executable runs one short example
   of each branch that deposits or evolves on a card (flrw_tracker, sr_stochastic_gauge,
   deposit_threads deck without private, one mpi example on one rank) with status 0 and
   within 1e-10 of the processor run in the conserved sums. If the queue does not give
   a card in time, the job is named as pending and the release says what did not run.

### Outcomes (2026-11-21)

M  [VERIFIED: `git log --first-parent`] Four merge commits: scalar-3 604e9ad8,
   build-openmp 0d0f5ba5, cosmo-amr e103b3e3, mpi c3eb42e0 (source commit of the
   candidate: the last one that changes `athenak/`). Conflicts as predicted in
   `rng.md` (rows 1, 2 and section 6.1 of core-v0.4 kept, row 3 of scalar-3 taken, its
   table became section 6.2), `particles.hpp` (three times), `CMakeLists.txt`,
   `nrpic.cpp` (cosmo-amr and mpi); NOT in `STATUS.md` or `HANDOFF.md` (the branches
   did not touch them), and build-openmp merged `nrpic.cpp` without a conflict (I had
   expected one). Three resolutions that no conflict marker asked for, each in its
   merge commit: the additions of the fine-shape branch go through `dep.Add`;
   `thread_dep.End` comes before `NrpicMpiDepositRemote`; `NrpicMpiInit` stops a run
   on several ranks for `removal_record`, `acc_nsphere`, `peri_count`, `perturb_gamma`,
   `id_solve`, `region_dcycle`, `deposit_fine_shape`.
   Found by reading the cosmo-amr diff, three things act without an option: the guard
   (`<z4c_guard> stop_nonfinite`, default true) stops a Z4c run whose fields are not
   finite, exit status 3; `nrpic_cosmo` enrols a refinement function; the summary file
   of the horizon finder and the tracker file are opened at the first record, i.e. in
   the run directory of `-d` and no longer in the directory the executable was started
   in [VERIFIED: `main.cpp` 359 to 386, `AddCoordinatesAndPhysics` before
   `ChangeRunDir`]. The release drivers start AthenaK inside the run directory, so they
   cannot see the third.
   Serial processor build `.work/build_cpu_v05rc` from the clean tree at c3eb42e0:
   156 s on six jobs, no error (sha256 b462068a...).
R  HELD. Run core-20261121-063859-e410ee3 (6 cores, 283 s): the serial candidate against
   release core-v0.4 (`.work/build_cpu_v04`, sha256 daada48f...), twelve set-ups, 75
   items, all identical; classes a, b, other empty; every run status 0.
T14b of package cosmo-amr (card job 4763, finished, not judged by its package): judged
   here with the package's script, read-only on its outputs, run
   core-20261121-063923-5ed0a51. Against the prediction of its journal (entry 03:26):
   homogeneous cases uniform to 2.2e-14 (U, S, A) and 1.1e-13 (M) in E on the card
   (bound 1e-12); alpha_max equal to the processor runs to 1.8e-15 (bound 1e-12);
   M: MeshBlock counts equal at every record, tracker within 4.4e-16; ladder: 64 to 120
   MeshBlocks at cycle 5 on both, 32768 particles and the rest mass unchanged, identity
   2.2e-16 (bound 1e-13), Hr_max within 9.2e-12 of the processor value (bound 1e-9);
   G: status 3 with its file, stop at cycle 16 against 18 on processors (not
   predicted; the script prints FAIL for the cycle, as in T14). HELD. Sf is not judged
   by the script. Figure `fig_t14_card.png` of that run looked at (three panels: lapse
   ratio at 1e-16 to 1e-15, the unstable run departing from record 9 on, MeshBlock
   counts on one line). So the card executable of source 1548d49 (the deposit of the
   candidate) has run on a card with the processor result. T10g of the same job (the
   scouting run for Track A) ended with the guard at t = 12.504, cycle 1101, "conformal
   factor chi not positive" (`s1g/peak.guard.txt`); its judgement against the
   prediction of entry 03:33 is the package's and Track A's, not done here.
Read, not judged: run core-20261120-223502-f9a2c02 of package mpi (its `run.log`): on
   ONE rank a change of the finder's flow constant by 1e-13 changes the search of
   t = 0.1875 by 4.8e-3 in the smallest radius and the removed particles from 43 to 41,
   while the three searches before agree to 1.9e-10 or better. This is the outcome its
   entry 28 (P7g) asked for; the entry is the package's to write.

### Quick tests (2026-11-21T06:50Z to 06:58Z)

Builds from the clean tree at c3eb42e0, each in a new directory: threaded
`.work/build_omp_v05rc` (`scripts/build_cpu_omp.sh`, 360 s on three jobs, sha256
4d327a4d...), MPI `.work/build_cpu_mpi_v05rc` (`CMAKE_EXTRA="-DAthena_ENABLE_MPI=ON"
scripts/build_cpu.sh`, Open MPI of `/home/emost/codes/openmpi`, 306 s, sha256
003736e1...). Correction of the entry above: the regression R took 265 s (manifest),
not 283.

Run core-20261121-065009-29b855c (driver `analysis/release/quick_v05.py`, 6 cores, 31
AthenaK runs) ended **FAIL** through two checks; both are errors of my driver, found by
looking at what differs, and the runs were evaluated again without running anything in
core-20261121-065726-bf06a85 (**PASS**; figure `fig_quick_v05.png` looked at after a
first version with overlapping labels was redrawn):
- the driver compared the whole history of the fine-shape run with the plain run and
  asked for 1e-13: 1.65e-7 of the largest number. The columns that differ are E_probe,
  E_max and E_min (14, 31, 32), which the fine shape must change; the mesh integrals
  (columns 9 to 12) agree to 5.2e-14 of sum m W. The prediction ("sums conserved to
  1e-13") was right, the check was not what it said.
- prediction Q-mpi, clause "history within 1e-11", FAILED as I wrote it: the constraint
  statistics `cl.cstat.hst` differ by 8.5e-10 between 1 and 2 ranks (column 11, the
  largest relative Hamiltonian constraint), the history of the module by 4.6e-13. I had
  taken the READY's "history 5e-13" as a bound for every history file. The package's own
  run with its branch executable (core-20261119-154814-ca46836) has 8.502235846576052e-10
  and 4.636286737306016e-13: the same digits. The check now judges the history of the
  module and reports the statistics beside the package's value.
Outcomes against the predictions Q:
- Q-s3 HELD: `sr_stochastic_gauge` (con_signed, 27 columns) and `usr_stochastic`, 12
  steps: 6 and 6 files identical to the executable of core/scalar-3.
- Q-amr HELD: `flrw_tracker` (12 steps) and `peak_amr` as case ladder of T9 (10 steps,
  64 to 120 MeshBlocks, fine-shape deposit, region norms): 5 and 5 files identical to
  the executable of core/cosmo-amr (source 1548d49).
- Q-omp HELD: two runs at 4 threads with `private` byte-identical; 4 threads against 1:
  2.1e-18 (history), 1.2e-16 (source dump in double precision); atomic at 4 threads the
  same; the serial executable prints "this executable adds atomically" and gives the
  bytes of the deck without the option, and the bytes of `athena_cpu_serial` of
  core/build-openmp. Deposit identity 5.5e-14 at worst.
  Not predicted, measured: the threaded build at ONE thread against the serial build:
  history 4.2e-22, source dump 1.1e-14 of the largest number, i.e. not the same bits
  (the two builds differ in optimisation level, -O3 -DNDEBUG against -O2).
- New combination HELD: fine-shape deposit through the per-thread copies: two runs at 4
  threads byte-identical; 4 threads against 1: 1.1e-18 (history), 2.1e-16 (dump);
  atomic at 4 threads 3.6e-16; 1 thread against the serial build 1.1e-14; tsc with
  fine shape 7.5e-15; identity 3.0e-14 at worst; the fine shape changes the dump by
  0.52 of its largest value against the plain cic deposit (so the branch is taken) and
  the integrals by 5.2e-14.
- Q-mpi: Kerr swarm on 1 and 2 ranks: 9 particle files identical (trajectories, metric
  at the particles, five snapshots, two particle restart files), 2119 particles handed
  over. Cluster on 1 and 2 ranks: positions 3.1e-15 (bound 1e-13), history of the
  module 4.6e-13 (bound 1e-11), identity 7.8e-15 and 1.7e-15 (bound 1e-14), 2786
  particles handed over and 53923 deposit packets. HELD except the clause above.
  Added after the run: every file of these four runs against the package's runs with
  its branch executable (core-20261119-145615-4c98c59, core-20261119-154814-ca46836):
  10 of 12, 11 of 13, 20 of 24 and 21 of 25 files identical; the others are the mesh
  restart files, whose data are identical outside the 36 header bytes that core-v0.4
  zeroes and whose parameter dump holds the run directory and four lines of the
  example inputs that the package edited after those runs (`deposit_comp_c`,
  `filter_compensate`, `source_density`, `source_extrap`).
- The stop added at the merge: `mpi_deposit_smr` with `deposit_fine_shape` on 2 ranks
  ends with status 1 and "<particles> deposit_fine_shape (the part of a cloud on another
  rank has no fine shape) has not been ported to more than one MPI rank"; on one rank
  of the same executable the deck runs (status 0).

### Prediction of the card check, written before the card executable exists

List `analysis/release/card_v05.list` (nine cases, decks of the quick run), judged by
`card_v05.py`: K1 every case status 0; K2 particle sums and mesh integrals (columns 4
to 12 of the history of the module) within 1e-10 of sum m W of the processor run; K3
deposit identity on the card within 1e-13; K4 MeshBlock counts of trk and peak equal
at every record, tracker path within 1e-12; K5 source dumps of the four deposit cases
within 1e-12 of the largest number; K6 the card prints the note of `deposit_threads`.
Refuted by a status other than 0 or a number above its bound. Where I am least sure:
peak (the lapse ladder decides refinement by a threshold; a rounding difference could
move a regrid by one check, though T14b of the package saw none), and cluster (40
cycles of a self-gravitating cluster: the package measured 5.4e-13 between two
one-card runs of its build).

### Regressions of the MPI and the threaded build (2026-11-21T07:16Z)

- R2, MPI build started without mpirun: HELD. Run core-20261121-065743-1202666: 75
  items identical to release core-v0.4, nothing of class a, b or other.
- R2, threaded build at one thread: FAILED. Run core-20261121-070623-077b056
  (`regress_v04.py` ends FAIL by its rule): 31 of 75 items identical (geo both files,
  jeans all five, single files elsewhere), 44 differ. The differences are at rounding
  level [VERIFIED by reading the histories of both runs with `card_v05.hst_columns`]:
  every column of the module's histories above rounding agrees to 1.2e-15 (east 1.1e-15,
  c4 1.2e-15, zero in the others), the constraint statistics to 1.4e-10 (east, column
  9, H_max) and 1.9e-12 (c4, column 15); binary: the result lines of the multigrid log
  differ. All 24 runs status 0. I had predicted identity for the ten set-ups without
  multigrid, on the strength of the READY of build-openmp ("with one thread it equals
  the atomic result"), which speaks of the threaded executable against itself, not
  against the serial build. The quick test had shown the same an hour earlier (source
  dump 1.1e-14 between the threaded build at one thread and the serial build).
  Consequence for the release: `athena_cpu_omp` is not a reference for byte
  comparisons; `athena_cpu` and `athena_cpu_mpi` are.
- Cause not established. The two builds differ in two things: the flags (-O3 -DNDEBUG
  against -O2) and the Kokkos back end (OpenMP against Serial). Test R3, prediction
  written before the build: the threaded build with the flags of the serial build
  (`OMP_OPT=debug scripts/build_cpu_omp.sh`, -O2 -g, asserts on) at one thread gives
  the bytes of release core-v0.4 on the ten set-ups without multigrid (geo, boris, dep,
  east, os, c1 to c5). If it does, the flags are the cause and a track that needs
  threads AND bytes has a build for it. Refuted by any differing data byte in those
  ten: then the back end itself changes the arithmetic at one thread (other inlining
  and contraction in its kernels) and no threaded build is a byte reference. No
  prediction for jeans and binary (the multigrid average).
- R3 REFUTED in part. Run core-20261121-071842-f5a8b56 (threaded build with -O2 -g,
  `.work/build_omp_dbg_v05rc`, one thread, 6 cores, against release core-v0.4): 53 of
  75 items identical. Identical: geo, boris, dep, jeans, binary, c1, c2, c3, c5 (every
  set-up that does not evolve the spacetime, the two multigrid cases among them, for
  which I had made no prediction). Not identical: east (10 of 12 files), os (10 of
  16), c4 (2 of 4), the three with Z4c, at rounding (module histories 8.8e-16,
  constraint statistics 1.5e-10 in east and 1.8e-12 in c4); in os the first mesh and
  particle restart files are identical, so the initial data agree and the evolution
  does not. So the flags account for the particle-only set-ups (they differ with -O3
  -DNDEBUG and not with -O2) and the OpenMP build for the set-ups with Z4c (they differ
  with either flags) [VERIFIED by these two runs; which statement of the Z4c kernels is
  compiled differently was not looked for]. No threaded build is a byte reference.

### PAUSED (flag `locks/PAUSE` found at 2026-11-21T07:27Z): where I stopped

Done and pushed (origin/core/nrpic = 1b9c9f14 before this entry): the four merges
(source c3eb42e0), the four builds, the byte regression (PASS), the quick tests (PASS),
the regressions of the MPI and the threaded build, the flags test R3,
`RELEASE-v0.5.md` (first line REGRESSION PASS), `CHANGELOG.md` section core-v0.5,
`stage/G2/OPEN.md` section core-v0.5, `docs/FORMATS.md`, the last sections of
`interfaces/{mpi,threaded_build,cosmo_amr}.md`, STATUS, HANDOFF, and the published
directory `scratch/core/exe/core_nrpic_v05/` (four executables, COMMIT, SHA256SUMS,
READY, branches/).
Not done:
1. The card check. Run core-20261121-070946-1907f7b, Slurm job 4772, was still queued
   (the queue gave 08:02Z as its start). It may run on its own. `athena_gpu` of the
   candidate has not run on a card; RELEASE-v0.5.md and the READY say so. Closing
   steps: HANDOFF.md, "ONE RUN IS PENDING". Card time used by this package: none.
2. The messages to the tracks (one per track, which of its requests of
   `coord/REQUESTS.md` releases core-v0.4 and core-v0.5 serve): not started because
   of the flag. What I had read for them, so that the next session need not look it up
   again [each from the triage texts `interfaces/REQUESTS_{A2,ADF,B}.md`,
   `cosmo_gauge.md` section 7 and the source; none of it is posted]:
   - A: done in core-v0.5: `nrpic-cosmo-user-ref-func` (refinement function,
     `<particles_amr>`), `periodic-horizon-finder` items 1 to 3 (points mapped into the
     box, `<fastflow> diagnostics`, files in the `-d` directory),
     `refined-mesh-diagnostics` (`<particles> region_dcycle`), `stop-on-nonfinite`
     (`<z4c_guard>`, default on), `step-limit-coordinate-light-speed` (`<z4c>
     dt_lightspeed`), `processor-executable-threads` (`athena_cpu_omp`),
     `amr-for-first-horizon` (answered: no sub-cycling; example `peak_amr.athinput`);
     done in core-v0.4: `gauge-expanding-ball` (`<z4c> lapse_leak`; the K_ref and
     softplus forms declined with reasons in `cosmo_gauge.md` 7.1). Deferred to the
     unfinished branches: phase-1 generator, CMC slice, refined-level constraint solve,
     Zel'dovich ball (core/id-solver-2); special-relativistic push, snapshots at
     chosen times, per-species moments, which W the Newtonian history reports
     (core/newton-2). Not answered by either release: the finder keys and the restart
     question of `scouting-runs-ball`, the finder's spin projection, dispersion data.
   - B: done in core-v0.4: the linear-wave correction and the jitter tool; in
     core-v0.5: the threaded build. Deferred: TT part of the initial data; species
     history and the Poisson order (both exist on the unfinished core/newton-2); the
     new request `insitu-fourier-modes` of 2026-11-21 is unread.
   - C: nothing new in core-v0.5; collisions stop on several ranks; the four format
     requests, the ADM-mass diagnostic and collisions on refined meshes stay deferred.
   - D: done in core-v0.5: `finder-summary-outdir` (files in the `-d` directory),
     `openmp-cpu-build` (`athena_cpu_omp`), `trajmet-format-doc` (FORMATS.md: 17
     values); in core-v0.4: `lapse_leak`, `publish-gauge-exe`. Deferred: outer
     boundary (core/z4c-faces), throughput and self-force text (core/newton-2), proper
     time on analytic metrics, mass refinement near the hole. Four new requests of
     2026-11-21 are unread.
   - E: done in core-v0.5: `rng::ModeEntity`, the meaning of stream 3 and the epoch
     rule (`rng.md` sections 6 and 6.2), `con_signed`.
   - F: done in core-v0.4: `shift_eta_profile`, the card memory at 2700 MeshBlocks
     (`REQUESTS_ADF.md`, row mem2700), Gaussian clumps with momentum; in core-v0.5: the
     MPI processor build (no MPI card build released). Deferred: equilibrium clumps
     with momentum (core/clump-table). Two new requests of 2026-11-21 are unread.
3. The inbox of core holds twelve messages of 2026-11-19 to 2026-11-21 that I listed
   and did not read or acknowledge (numbers 76 to 87 of `nrpic-ctx inbox`).

## 2026-11-21T07:47Z  session core-lead-4 (batch 2b: closing release core-v0.5)

State found [VERIFIED by the commands named]: `git merge --no-edit main` brought main's
release commits (tag core-v0.5 on c3eb42e0, `coord/INTERFACES/` copies, decision 0021);
worktree clean; no pause flag; `squeue`: no job of core. `sacct`: job 4772 (the card
check) COMPLETED 07:42:27Z to 07:42:40Z, job 4763 (cosmo-amr T14b, T10g) COMPLETED
20:47 to 20:57 PST of 2026-11-20, job 4733 (mpi, two cards) COMPLETED. Release
executables: `.work/build_cpu_v05/src/athena` (sha256 222b8fa4..., 260888800 bytes)
and `.work/build_gpu_v05/src/athena` (2512c8d5...), built by the clerk from main, whose
`athenak/src` equals c3eb42e0 (`git diff c3eb42e0 9f7f85be -- athenak/src`: empty);
their checksums differ from the candidate's (b462068a..., 9d08dc13...), as
RELEASE-v0.5.md said a build in another directory may.

### Card check of the candidate (prediction K1 to K6 of the entry of 06:32Z): PASS

Run core-20261121-070946-1907f7b finished (all nine cases status 0, 13 s of card), judged
in core-20261121-074846-e830785: K1 to K6 held (sums 2.3e-13 of sum m W at worst,
identity 9.9e-16, MeshBlock counts and tracker path equal, source dumps 3.1e-14, the
note of `deposit_threads`). Panel b of `fig_card_v05.png` (looked at) is high for s3g,
usr, trk only: columns that are ratios of rounding-level residuals (trk: Mr_max, whose
numerator M_max is at most 1.7e-13; s3g, usr: pointwise max |M|/[M], while <|M|>
agrees to 4e-6 of itself) [VERIFIED from the files]. Written into RELEASE-v0.5.md
(section "Card check", now PASS) and the READY of `core_nrpic_v05` (STATUS, NOT TESTED,
CARD CHECK).

### Predictions, written before the runs of this session

S  T14b case Sf of package cosmo-amr (card run of job 4763 against T2b's processor run;
   `analysis/cosmo_amr/t14b_sf.py`, the measures `t14_card.py` applies to U, S, A): the
   bounds of the package's prediction for the homogeneous cases (its entry of 03:26):
   status 0; chi and E uniform on the card to 1e-12; alpha_max equal to the processor
   run to 1e-12 at every record; the same MeshBlock counts; identity below 1e-13.
   Refuted by any number above its bound.
R  Byte regression of the release processor build against the candidate
   (`regress_v04.py --base <candidate athena_cpu> --new .work/build_cpu_v05/src/athena`,
   twelve set-ups): all 75 items identical, classes a, b, other empty. Same source, same
   compiler and flags; the executables differ in their bytes (paths of the build
   directory in the debug information) [JUDGEMENT: nothing that enters the arithmetic].
   Refuted by one differing data byte.
G  Release card build, one short card job (the nine cases of `card_v05.list`, 13 s on a
   card): (i) `card_v05.py` against the processor runs: K1 to K6 hold with the bounds of
   06:32Z; (ii) `card_pair.py` against the candidate's card run of job 4772: s3g and usr
   (scalar field, no particles, no atomic additions) byte-identical in every file; the
   seven deposit cases not necessarily byte-identical (atomic additions in an order a
   card does not fix), their module histories within 1e-12 of each column [JUDGEMENT].
   Refuted for (ii) by a difference in s3g or usr, or by a deposit-case history column
   above 1e-12.

### Outcomes S and R (2026-11-21T08:00Z)

S HELD. Run core-20261121-075446-4944747 (`t14b_sf.py`): Sf on the card uniform to
  1.3e-14 (chi) and 2.3e-14 (E), alpha_max equal to T2b's processor run to 1.1e-15, 34
  MeshBlocks at every record, identity 4.4e-16. Figure `fig_t14b_sf.png` looked at.
R HELD. Run core-20261121-075456-a505400 (`regress_v04.py`, 6 cores): the release
  processor build `.work/build_cpu_v05/src/athena` against the candidate `athena_cpu`:
  75 of 75 items identical, classes a, b, other empty, every run status 0. Figure of
  run core-20261121-080001-5da4067 looked at (twelve bars, one colour). So the release
  executable and the candidate differ in their bytes (sha256 222b8fa4... against
  b462068a...) and not in any output of the twelve set-ups.
Also closed (package records, details in their journals): cosmo-amr T10g (two of five
predictions failed as written) and mpi P6 (rate clause of P6c failed), P7g (held).
G: card job 4775 queued (priority) since 07:54Z.

### Prediction of the chain test (decision 0021 item 6), written before it runs

Change of `scripts/submit_chain.sh`: an exit of the executable with status 137 or 143
without a line "Terminating on" and without a signal to the job itself is an outside
kill: the segment is resubmitted, at most MAX_OUTSIDE_KILLS = 2 times in a row (the count
is reset by a segment that ends at the wall clock or the time limit); the executable
runs as `chain/<PROC_NAME>`, a hard link to `chain/athena`, default `nrc-<8 hex of the
rundir>`; a PROC_NAME containing "athena" is refused; a chain whose config has no
PROC_NAME gets the default at its next segment. Test `scripts/tests/test_submit_chain.py`
(fake sbatch and squeue, a fake executable that kills its own process id), prediction:
A kill9, kill15, wall, tlim: QUEUED, QUEUED, QUEUED, DONE; 4 calls of sbatch.
B kill9 three times: QUEUED, QUEUED, FAILED "killed from outside 3 times"; 3 calls.
C kill9, kill15, wall, kill9, kill9, tlim: five times QUEUED, then DONE; 6 calls.
D exit 1 without a message: FAILED at once ("exit status 1"); 1 call.
E SIGKILL after "Terminating on time limit": FAILED ("exit status 137"); 1 call.
G old config without PROC_NAME: kill9 then tlim: QUEUED, DONE, under the default name.
H PROC_NAME=athena_run1 refused at start, no sbatch call.
Every fake process reads its own name in /proc/self/comm as nrc-<hash>, the same for
the segments of one chain and different between chains. Refuted by any other status
sequence or call count, or by a process named athena. Where I am least sure: that
/proc/self/comm of a bash script is the name of the hard link it was started through
(the kernel takes it from the file name given to execve) [JUDGEMENT, tested here].

### Outcome of the chain test, first run: FAILED by my fake, not by the script

Run core-20261121-080555-9730e2a: all six status sequences, all sbatch counts, the final
reasons and the refusal of `athena_run1` held as predicted (A to E, G, H). The name
check failed in every scenario: the fake executable recorded the process name `bash`,
because it began with `#!/usr/bin/env bash`, so `env` executed `bash` and the process
took the name of that file [VERIFIED: comm.log of each scenario]. This tests the fake,
not the chain: the name of the file the chain executes is never seen. My judgement in
the prediction ("the kernel takes it from the file name given to execve") is what the
second run tests, with `#!/bin/bash` (the kernel executes the linked script itself).
Prediction for the second run: the same statuses and counts, and the name nrc-<hash>
in every comm.log line. For AthenaK, which is an ELF binary, there is no interpreter.

### Outcome of the chain test, second run: HELD

Run core-20261121-080619-6a0793f (third run core-20261121-080635-3405fca: the same with
the legend of the figure inside it; figure `fig_submit_chain.png` looked at): every
status sequence and sbatch count as predicted (A: Q Q Q D, 4; B: Q Q F "killed from
outside 3 times in a row (exit 137)", 3; C: five Q then D, 6; D: F "exit status 1", 1;
E: F "exit status 137", 1; G: Q D, 2, under the default name although its config had
no PROC_NAME); H refused with no sbatch call. Every fake process recorded its own name
as nrc-<hash> (six different names for six chains), and `chain/athena` and
`chain/nrc-<hash>` are one file (link count 2) [VERIFIED: `comm.log`, `ls -l`]. So the
kernel names a process started through the hard link after the link, as predicted.
Not tested: a real Slurm job and a real AthenaK (the change touches neither the sbatch
line nor what AthenaK does); a running chain keeps the script it was started with
(sbatch spools it), so chains of other owners change only after they sync with main.

### Messages, triage, inbox (2026-11-21T08:05Z to 08:15Z)

- Read the twelve messages 76 to 87 of the inbox and message 88 (release announcement);
  read the requests of 2026-11-19 that `coord/REQUESTS.md` (state 14:35Z) does not list
  (64 to 75). Triage in `tracks/core/interfaces/REQUESTS_WAVE3.md`: W1 to W20, section 3
  for the older requests no triage text covered; three requests that arrived at 08:08Z to
  08:11Z (A `szekeres-dumps-kij`, C `collisions-several-ranks`, `heat-conduction-tested`)
  as W21 to W23.
- Text answers made today, so that the triage is true: `docs/FORMATS.md` snapshot row
  with the proper-time block (verified at `NrpicWriteSnapshot`; C's F3 quoted as C's
  finding, not checked); `REQUESTS_ADF.md` 2.3, what E of the accretion records is (D);
  `cosmo_gauge.md` section 8, D's ES-1G as D reports it; `collisions.md` and the READY of
  `core_collisions-2`, heat conduction tested by C. A's request for K_ij is served by the
  upstream group `variable = adm` [VERIFIED at `coordinates/adm.cpp`], not checked by
  core against a known solution.
- Posted one message per track (`20261121T0812*__to-<track>__core-v04-v05-answers.md`):
  done with option and example input (every example input checked to exist and every
  option name found in the source), deferred to which unfinished branch or to a package
  without a branch, declined with the reason; and two replies at 08:13Z for W21 to W23.
- Acknowledged every message of the inbox (0 left at 08:13Z): 76 to 88 and the three
  late ones as read today; 1 to 75 as read and triaged by earlier sessions, which never
  acknowledged them with the tool (the note says so).

### State at the end (2026-11-21T08:16Z)

Done: steps 1 to 6 of the batch-2b task except the judging of job 4775. Pending: the
release card build on the card-check list, run core-20261121-075439-58c2787, Slurm job
4775, queued for a card since 07:54Z (both cards busy with other jobs; a job of another
core session, 4777, is queued too). Prediction G stands as written; the steps to close it
are in HANDOFF.md. Card time of this session: 0.1 card-hours reserved, none used yet.

## 2026-11-21T12:55Z  session core-lead-5 (batch 3: merge of three source branches, release candidate core-v0.6)

### State found

- `core/nrpic` at 123f407e, clean, pushed; main merged (dcdc2ad8). No pause flag.
- The pending run of the last session, core-20261121-075439-58c2787 (release card build
  of core-v0.5, Slurm job 4775), has run: nine cases, status 0 each (`nrpic-run status`).
  It is judged below against prediction G of the entry of 07:47Z.
- Branches offered [VERIFIED `git log`, `git merge-base --is-ancestor c3eb42e0`]:
  core/newton-2 b7c9fc73 (closed, holds core-v0.5), core/z4c-faces 5d875275 (closed,
  holds core-v0.5), core/id-solver-2 3087526a (partial: card check Kc staged, never
  run). core/clump-table (7cc6c7b9, merged main at 04:52 PST, its session is at work)
  and core/oblate (4f01a81f of 2026-11-20, does not hold core-v0.5, no READY for a
  merged state) are not closed at 12:55Z; I look again before the builds start.

### Review of the three diffs against main (source of core-v0.5), as maintainer

core/z4c-faces (9 files, 814 lines added, none removed) [VERIFIED by reading the diff]:
- Every option is read only if present (`SbcExt::Read`, `z4c_sbc_ext.cpp` 35-101); the
  members default to the stock path (`variant = 0`, `theta_mode = 0`, `speed = 0`,
  `ghost_falloff = false`); the three hooks are `if (sbc.Extended()) return ...` at the
  top of `Z4cBoundaryRHS` and `if (sbc.ghost_falloff) GhostFalloff(...)` after the stock
  fill in `Prolongate` and `ApplyPhysicalBCs`. So the new options are off by default.
- How the failed byte regression was resolved (report of the package, journal entry 12
  of the branch): not by masking a difference. The body of the option reader stood in
  the header that `z4c.hpp` includes, and g++ 11.4 then compiled the unchanged
  `z4c_calcrhs.cpp` with two more fused multiply-adds; the reader moved to
  `z4c_sbc_ext.cpp`, the header keeps data members, the one-line `Extended()` and a
  declaration. Evidence of the package: r2, 45 files of 7 set-ups byte-identical with
  release core-v0.5, and the object comparison o1. That is the right repair; whether it
  survives the merge with two branches that add members to `Particles` is what my
  regression R tests (the cause is a compiler decision, so only a run says).
- Kernel `Z4cBoundaryRHSNonwave` writes rhs of a boundary cell from rhs of the cell one
  step inward along every direction in which it lies on a face; that cell is never a
  boundary cell (MeshBlocks have at least four cells), so no cell is read after it was
  written by another thread. `GhostFalloff` uses `Real G[4]` with p = `extrap_order`,
  which `z4c.cpp` 173 clamps to 2..4. Both divide by the distance from the mesh origin:
  a face through the origin is not guarded (documented as "not tested").
- Removed options `sbc_damp_gam`, `sbc_damp_theta` stop the run if non-zero. Accepted.

core/newton-2 (11 files, 1100 added, 37 removed) [VERIFIED by reading]:
- Hooks: five lines in `nrpic_newton.cpp` (init of the two new parts, `if (nw_fft)` in
  the potential, group sums after each kick and at the history); the two init functions
  return at once unless `newton_poisson` or `newton_ngroup` is in the input and add no
  parameter; the Fourier solver refuses a mesh that is refined, not periodic or in more
  than one pack. `particles.hpp`: one block of 38 lines of members. Accepted.

core/id-solver-2 (11 files, 1290 added, 68 removed) [VERIFIED by reading the shared
hunks and the option reader; the 840 lines of `nrpic_idsolve.cpp` only where they
decide defaults]:
- Nothing is read unless `id_solve` is present and true (`NrpicIdSolveInit` 115-117).
- `MGGravityDriver` no longer refuses `mg_bc = robin` on a refined mesh;
  `ApplyPhysicalBoundariesOctet` goes to the new `RobinBoundaryOctet` only if `robin_`.
  No released run can have reached either (the refusal stood in the way).
- Five things change in runs with `id_solve = true` without an option (section 8 of
  `id_solver2.md`): far field on by default on a mesh with no periodic face, the trace
  of the stress in the Jacobian, punctures of `nrpic_cf` enter the solve, refined
  meshes accepted, two more comment lines in the record.

### Decision: the default `id_far = multipole` stands

Asked by the package's report. Reasons: (1) against the semi-analytic continuum
solution the plain fill of the first pass has an error of W at the faces of -8.6e-3
and -9.3e-3 at 32 and 64 cells, which does not fall with the cell size, and the far
field +9.3e-4 and +2.4e-4, which falls (test W1 of the package, `id_solver2.md` section
5; off-centre: 5.6e-4 against 0.108, W2) [numbers of the package, not rerun by me];
(2) the solver was released in core-v0.4 with gate G2 of core open and its limits
listed, and no production run of a track rests on its bytes [JUDGEMENT: the tracks'
solved data are scouting runs]; (3) `id_far = robin` gives the bytes of core-v0.5 for
matter at rest (M1 of the package; my quick test Qi repeats it with the merged
executable); (4) a torus is not affected. It enters the changelog as behaviour that
changes without an option, with the sizes measured in M1.

### The nine never-set members of the mesh header (newton-2's request)

Nothing to change: `Mesh::ZeroUnusedMeshIndcs` (`mesh/mesh.cpp` 366-376) sets them to
zero since core-v0.4, in the constructor (356) and after reading a restart header
(`mesh/build_tree.cpp` 363) [VERIFIED by reading; changelog of core-v0.4, item 1 of the
corrections]. The seven differing restart files of newton-2's T11b were written by its
pre-merge build, whose source is older than core-v0.4. Prediction H below reads the
bytes from files the candidate writes.

### Predictions, written before any build or run

Base of every byte comparison: `/data/haiyangw/nrpic/.work/build_cpu_v05/src/athena`.

- **R** (driver `regress_v04.py`, twelve set-ups, new options absent): 75 of 75 items
  identical, classes a, b and other empty. Refuted by one item that is not identical.
  If it fails in the set-ups with Z4c only (east, os, c4), the first suspect is again a
  compiler decision in files that include `z4c.hpp`; `compare_objects.py` of package
  faces then names the object.
- **Rm**: the MPI build started without mpirun: 75 of 75. **Ro** (threaded build at one
  thread, not a byte reference): every run ends with status 0; geo and jeans identical,
  the rest at rounding as for core-v0.5 (31 of 75 identical then); a difference above
  1e-9 in a history column would be a finding.
- **H**: in every mesh restart file the candidate writes in R (os, c5) the nine members
  cnx1 to cke of `mesh_indcs` are zero. Refuted by one non-zero byte.
- **Qn** (newton-2): the merged `athena_cpu` on `problems/newton/periodic_fft.athinput`
  (wave of 32^3 particles, both symbols) with one group history writes the bytes of the
  branch's `scratch/core/exe/core_newton-2/athena_cpu`, restart files included (both
  sources zero the header). Refuted by a differing file.
- **Qf** (z4c-faces): `problems/tests/z4c_faces.athinput` with `time/nlim=8`: (i) as
  written (the full set) the bytes of the branch's `athena_cpu`; (ii) with the stock
  values on the command line (`extrap_order=2 ghost_falloff=false
  sbc_variant=sommerfeld sbc_speed=unit`) the bytes of the release executable run with
  the same command line. Refuted by a differing file in (i) or (ii).
- **Qi** (id-solver-2): (i) the package's `regress_m1.py` with the merged executable
  against release core-v0.5 gives its M1: with `id_far = robin` Gaussian at rest,
  expanding ball and torus byte-identical; with the default psi differs by 1e-8 to
  1.5e-6 and nothing else of the first pass changes; (ii) `regress_r2.py --same` on the
  case directories of run core-20261121-080135-890689a: the eight second-pass cases
  byte-identical to the branch executable's files (79 files). Refuted by a differing
  file in (i, robin, matter at rest) or in (ii).
- **C** (the combinations the merge creates; none of the three branches touches the
  code of another, so I expect no interaction): the faces options together with a
  solved initial slice (`id_solve` on the expanding ball, then eight steps with the
  full set of faces options) runs to the end with finite fields and with the initial
  slice of the same run without the faces options (the solve happens before the first
  step: `ball.idsolve.txt` identical). Refuted by a non-finite stop (status 3) or a
  different record of the solve.
- **Kc** (the package's prediction, entry 15 of `JOURNAL-idsolve2.md`, card executable
  of the branch at 395e17d, sha256 0fb76bdb...): same outer iterations as processors
  (within one on refined meshes), psi and W to 1e-12 of their maxima on uniform meshes
  and 1e-9 on refined ones, P_ADM_x of `p5_mov_n64` = 0.5499999519755 to 1e-11; refuted
  if an iteration count differs by more than one or a field by more than 1e-8.
- **K6** (merged card executable, short list, at most 0.3 card-hours asked): every
  case status 0; Newtonian plane wave with the Fourier solver: particle sums of the
  history equal to processors to 1e-10 relative; faces example (8 steps, full set):
  constraint norms of the history equal to processors to 1e-7 relative; two cases of
  the id solver (`p5_mov_n64`, `g_smr1`): iteration counts as on processors (within one
  on the refined mesh); two cases of core-v0.5 (`dep`, `cluster` of `card_v05.list`):
  history columns 4 to 12 equal to processors to 1e-10 and the deposit identity below
  1e-13. Refuted by a status other than 0 or a bound exceeded.

### Amendment of prediction C before its run (13:05Z)

Read after the entry above was committed and before the quick test ran:
`nrpic_idsolve.cpp` 1787 calls `Z4c::ApplyPhysicalBCs`, which after the merge of
core/z4c-faces also applies the fall-off fill when `ghost_falloff = true`. So with
`id_residual = code` the record of the solve might differ with the faces options
(the monitor reads ghost cells); with `stencil` I still expect it identical. C is run
in both modes. (Written into this journal only now, with the outcomes; the test design
in `quick_v06.py`, committed as 7cf7db88 before the run, has both modes.)

### Outcomes (2026-11-21T13:45Z)

Merges: a1fffa58 (newton-2), 1419f19a (z4c-faces), 984bde68 (id-solver-2), no conflict.
Source commit of the candidate: 984bde68c6201c8f100ced3d6a7effbea9cafd80. Builds:
serial 164 s on 6 jobs, card 1127 s on 3, MPI 479 s on 2, threaded 289 s on 4.

- **R held.** 75 of 75 items identical with release core-v0.5, classes a, b, other
  empty (run core-20261121-130202-7cf7db8). The compiler effect of the faces header
  does not come back in the merged source.
- **Rm held** (75 of 75, core-20261121-132245-c02f6b7). **Ro held**: every run status
  0, 32 of 75 identical, geo and jeans identical, module histories within 1.2e-15,
  constraint statistics within 1.4e-10 (east) and 1.9e-12 (c4), below the 1e-9 I set
  (core-20261121-133243-74c17ff, judged in core-20261121-134007-f8513b0).
- **H held.** 12 mesh restart files, the nine members zero in each
  (core-20261121-130813-710b3cc).
- **Qn held** (28 of 28 files identical with the branch executable). **Qf held** in
  both parts (5 of 5 with the branch executable; 5 of 5 with release core-v0.5 at the
  stock values). Same run.
- **Qi held.** (i) `id_far = robin`: 8, 9, 8 files identical with core-v0.5 (Gaussian at
  rest, ball, torus); default: psi by 9.7e-9, 3.6e-8, 1.48e-6, W by 2.67e-3, the numbers
  of the package's M1 (core-20261121-131148-6efd1b8). (ii) 79 of 79 files identical
  (core-20261121-131250-f8df905).
- **C held, and the amendment's worry did not materialise**: the record of the solve
  is byte-identical with and without the faces options in both modes; four runs status
  0, finite; mean |H| after 8 steps 4.9e-4 without, 3.6e-4 with. Why the fall-off fill
  does not enter the record in mode code I have not looked up in the source (the call
  at 1787 may lie after the last residual): no cause is named.
- **Kc held** (the package's prediction): outer iterations 34, 16, 20, 27, 5 on card
  and processors, psi within 2.2e-15, W within 2.5e-14, P_ADM_x 5.499999519755e-01 on
  both (card run core-20261121-125651-edde517, 87 s; judged in
  core-20261121-133219-2c8f63c).
- **K6 open**: job 4800 (run core-20261121-132052-f330004) submitted at 13:20Z, the
  earliest moment the card build existed and a second slot of core was free; seven jobs
  of other owners are ahead of it. Steps to judge it: `RELEASE-v0.6.md`, section "Card
  check of `athena_gpu`".
- Not predicted, closed on the way: the release card build of core-v0.5 (job 4775,
  prediction G of 07:47Z) held in both parts (core-20261121-125722-91a199a,
  core-20261121-125743-84f0e42; module histories of the two card runs within 1.2e-15);
  the faces package's card check k1 (job 4782 had run at 01:40 PST and was never
  judged): 7.3e-12 from processors in both cases, bound 1e-7
  (core-20261121-134059-e3ab6f3, status failed by a side effect of the comparison
  script: it lists the card's log files as missing).

Faults of mine in this session, on record:
1. `RELEASE-v0.6.md`, `CHANGELOG.md` and the published `COMMIT` first carried forty
   hexadecimal digits for the source commit that I had written without taking them from
   git (only the first eight were right). Found when `git rev-parse` was printed beside
   the first line; corrected in all three files before anything was pushed (the commit
   after the one that adds the release file). A full hash is copied from `git
   rev-parse`, never completed by hand.
2. `hst_pair_v06.py` failed in its first registered run (core-20261121-133938-efeb8b4:
   the classes of the regression summary are lists) and in its second drew the
   non-finite history of c5 as a bar (core-20261121-133947-f7d1d50); the third run
   counts.
3. The first drawing of `fig_quick_v06.png` had the legend over two bars; drawn again
   (core-20261121-133153-89d375b).
4. The amendment of C was written into the journal after the run, not before (above).

Left out of the candidate: core/clump-table (at 13:37Z its tip 099882b3 says "merge
notes for core's lead in the interface text"; no executables with READY for that state
are published) and core/oblate (unchanged since 2026-11-20). Both go to the next
release.

Card time: 0.024 card-hours used (Kc), 0.3 asked (job 4800). Processors: at most six
cores at a time (builds and runs together).

## 2026-11-21T15:46Z  session core-lead-6 (batch 4a: closing release core-v0.6, gate package G2)

State at start: main merged (decision 0022, release core-v0.6 on main, tag on 984bde68).
Slurm job 4800 (run core-20261121-132052-f330004, card check K6 of the merged card
executable) COMPLETED in 46 s, fifteen cases with rc 0 in `batch.list.status`; not yet
judged. Release builds on main: `.work/build_cpu_v06/src/athena` (sha256 91fc59b3...),
`.work/build_gpu_v06/src/athena` (ea473498...); their checksums differ from the
candidate's (2ec1f232..., 168e5da6...), as builds in other directories do (paths in the
debug information) [VERIFIED by `sha256sum`]. No source change in this session.

### Predictions, written before the release builds run (15:46Z)

- **K6** stands as written in the entry of 12:55Z; judged now with `card_v06.py` and
  `card_v05.py` on the outputs of job 4800.
- **R6** (release processor build `.work/build_cpu_v06/src/athena` against the
  candidate `scratch/core/exe/core_nrpic_v06/athena_cpu`, `regress_v04.py`, twelve
  set-ups of wave 1): 75 of 75 items identical, classes a, b and other empty, as for
  core-v0.5 (core-20261121-075456-a505400). Refuted by one differing item.
- **G6** (release card build `.work/build_gpu_v06/src/athena` on the fifteen cases of
  `card_v06.list`; the whole list ran in 46 s in job 4800, so the full list costs no
  more card time than one case would wait for, and I ask 0.1 card-hours): (i) every case
  status 0; against the processor runs `card_v06.py` and `card_v05.py` give the verdicts
  they give for job 4800; (ii) against the candidate's card run (job 4800, `card_pair.py`)
  the vacuum cases f_full, s3g and usr byte-identical in every file (they deposit
  nothing), and every history of the other cases within 1e-12 of each column above 1e-6
  of the largest column (atomic deposition on the card is not repeatable bit for bit;
  for core-v0.5 the module histories agreed to 1.2e-15). Refuted by a status other than
  0, a difference in f_full, s3g or usr, or a history column beyond 1e-12.

### Outcomes (2026-11-21T15:56Z)

- **K6 held.** Job 4800 ran at 15:21Z (46 s), fifteen cases with status 0. Judged in
  core-20261121-154700-2de4974 (`card_v06.py`: Newtonian histories within 1.6e-11 of
  processors, bound 1e-10; f_full identical, c_cd1 1.9e-10, bound 1e-7; solver outer
  iterations 22, 34, 20 on both, psi_max equal to 2.5e-15 at worst) and
  core-20261121-154710-220c1b0 (`card_v05.py`: K1 to K6 of core-v0.5 held, deposit sums
  2.3e-13 at worst, identity 9.9e-16, dumps 3.1e-14). Not bounded and different: Hr_max
  (column 11) of `gauss.cstat.hst` of g_smr1, 1.380745 against 1.379534 (8.8e-4), while
  H_max agrees to 1.2e-12 [VERIFIED by reading both files]; the same class as trk column
  15 of core-v0.5 (0.14 again). Figures looked at; in `fig_card_v06.png` the dashed
  bounds run across all cases although each applies to its own, so the g_smr1 bar seems
  to cross one: noted in the release file, the script not changed.
- **R6 held.** Release processor build against the candidate: 75 of 75 items identical,
  classes a, b, other empty (core-20261121-154737-dc1e4c1; figure
  core-20261121-155317-1ee04bf looked at).
- **G6 open.** Job 4810 (run core-20261121-154654-d3ec487) queued at 15:47Z; commands to
  judge it in `RELEASE-v0.6.md`, section "Release builds against the candidate".

Records written: `RELEASE-v0.6.md` (first lines, card section, release builds),
`scratch/core/exe/core_nrpic_v06/READY` (athena_gpu line), `CHANGELOG.md` (section "Run
scripts" of core-v0.6: the chain script), `REQUESTS_WAVE3.md` section 5 (W24 relaxed
lapse first for core-v0.7, W25 to W29), inbox acknowledged (E lockstep, orch release).

G2 package: `nrpic-stage collect` gave 18 items (two new of decision 0012/0016, renumbered
from C12); filled: 10 PASS, 8 FAIL. G2 is not met (OPEN.md, first section): ladder rows 3
and 4 PARTIAL, no single three-way convergence study, no note, no verifier, architecture
schematic stale, no REVIEW/SCOPE documents in the stage directory. Read for it: Track C's
drift package (M/4 mesh pushes clusters outward, seven to ten times less on M/8: core's
M/4 bisection does not test the threshold) and Track D's g2runs (relaxed lapse grows a
vacuum horizon by 1.3e-3; the term acts wherever alpha > alpha_0,
`z4c_gauge_ext.hpp` line 19).

Faults of mine in this session, on record: the first wording of C1's evidence said the
ladder rows carry over "byte for byte" from the wave-1 regressions; core-v0.4 differed
in classes a and b and the full ladder runs were not repeated, so it was reworded to a
judgement before the commit.

### Stage check (2026-11-21T16:20Z)

`nrpic-stage verify core G2` with output checksums read run outputs for 13 minutes and
had reached the runs of 2026-11-19 when I stopped it by its process id (log
`scratch/core/tmp/lead_b4a/verify.log`, exit 143); with `--no-checksums` it took 5.5
minutes and FAILS on two checks: no working note, and 10 of 1405 runs with record
problems (9 runs name the executables of `core_cosmo-amr`, published again after the
runs; job 4810 not finished). The 11th of the first pass, core-20261119-143517-ec2f4fc
(gauge test E2, job 4641, both cases rc 0, never closed), is closed now with
`nrpic-run finish`. `nrpic-stage report`: verdict FAIL, eight items FAIL (C1, C2, C6,
C7, C12, C14, C15, C16); decision requested: keep core at G2 in progress.

## 2026-11-21T20:26Z  session core-lead-7 (batch 5: cards first; no source change)

State at start: main merged (decision 0025). Job 4810 (run core-20261121-154654-d3ec487,
release card build on the fifteen cases) COMPLETED at 17:21Z in 48 s, fifteen cases rc 0;
closed with `nrpic-run finish` and judged below against prediction G6 (entry of 15:46Z).

### Outcome G6 (release card build `.work/build_gpu_v06/src/athena`), 20:21Z

- (i) HELD. `card_v06.py` CARD PASS (status, newton, faces, solver held; Newtonian
  histories within 1.6e-11 of processors, c_cd1 1.9e-10; solver outer iterations 22, 34,
  20 as on processors), run core-20261121-202028-a32d12c; `card_v05.py` CARD PASS (K1 to
  K6 held; deposit sums 2.3e-13 at worst, identity 9.9e-16, dumps 3.1e-14), run
  core-20261121-202041-0b6d418. Not bounded, as for job 4800: g_smr1 `gauss.cstat.hst`
  column 11 (Hr_max) 2.8e-3 against processors.
- (ii) PARTLY REFUTED. Against the candidate's card run (job 4800), run
  core-20261121-202057-a5b2ed6: the vacuum cases f_full (5 of 5 files), s3g (6 of 6) and
  usr (6 of 6) byte-identical: held. Every module history (`*.nrpic.hst`) within 2.2e-15
  and every `z4c.user.hst` equal or within 1.7e-29 absolute: held. The bound 1e-12 on
  every history column is refuted in the constraint-statistics files only: `cstat.hst`
  column 11 (Hr_max) of g_smr1 1.9e-3 and of cluster 7.6e-10, column 12 (Hr_mean) of
  p5_mov_n64 1.4e-11, column 15 (Mr_max) of trk 2.0e-2 and of peak 2.1e-10; H_max
  (column 9) is not among them. These columns are ratios of a residual to the sum of the
  magnitudes of its terms, taken where both are at rounding level, so they carry the
  card's non-repeatable atomic deposit at order one [JUDGEMENT; the same class as
  g_smr1 column 11 in job 4800 and trk column 15 of core-v0.5]. My prediction did not
  exclude them; it should have. Verdict on the release card build: PASS on the release
  criteria (both CARD PASS), with that bound of G6 (ii) refuted as written. Figures
  `fig_card_v06.png`, `fig_card_v05.png`, `fig_card_pair.png` looked at (the pair figure
  shows the five cstat bars, 1e-11 to 2e-2, and the module bars near 1e-14).

### Ladder row 4 on the M/8 mesh: rule, measured quantity, predictions (20:26Z, before any run)

Why again: on M/4 the mesh pushes clusters outward and stabilises them (Track C's drift
package, `git show track/C-sidm:tracks/C-sidm/drift/README.md`, requests 1-3), so core's
M/4 bisection (`verify/LADDER.md` row 4, wave 2) did not test the threshold. Why not a
growth rate: Track C's G1 gate review (`git show
track/C-sidm:tracks/C-sidm/stage/G1/GATE_REVIEW.md`, C2) found growth rates on cluster runs
window-dependent (ln|d| concave) and binds "no constant growth rate" at G2; the measured
quantity here is therefore the collapse time, or the contraction against a control.

Set-up (all six runs the same except y_c and the kick): wave-2 protocol (10^4 stratified
particles, seed 1, equilibrium table, `--no-consistent-table`), deck
`tracks/core/verify/row4/st_m8.athinput`: the release input `problems/st/st_cluster_amr.athinput`
on a STATIC mesh with the level-6 nest (M/4) inside |x|_inf < 6 M and a level-7 region
(M/8) inside |x|_inf < 3.9 M (Track C's M/8 region), nothing finer; finder every 32 cycles
(every 1 M as before); to 300 M; release card executable
`/data/haiyangw/nrpic/.work/build_gpu_v06/src/athena`; chains with restarts every 20 M.
- Member: one-percent uniform inward kick (`--vpert 0.01`). Control: the same model, same
  seed and particle positions, no kick (`--vpert 0`), same mesh, run as long. The control
  carries what the mesh and the particle noise do by themselves; the kick is the only
  difference [JUDGEMENT: for these collisionless runs "collisionless control" is read as
  "the run without the perturbation"].
- First level of the bisection: ends y_c = 0.605 (collapsed at 191 M on the earlier
  finer AMR mesh, `runs/st/yc0605_v5`) and 0.755 (0.756 unperturbed stayed 800 M); middle
  0.680 (turning point of E_b/M_0 at y_c* = 0.6796, run core-20261115-152805-47d8f25).

Measured quantities (script to be written for the analysis, reading `st.nrpic.hst` column
13, the central lapse at the origin probe, and `st.horizon_summary_0.txt`):
- t_c: the first time an apparent horizon is found or the central lapse falls below 0.3.
- D = mean of alpha_c over 200-300 M of the member minus the same mean of its control
  (when neither collapses by 300 M). Also kept: the mean of each run against its own
  equilibrium alpha_c, and the coordinate r50 of the particles from the snapshots.

Class of a member (fixed now):
- COLLAPSE: t_c <= 300 M. CONTRACTS: no collapse and D < -0.02. EXPANDS: no collapse and
  D > +0.02. STAYS: |D| <= 0.01. UNDECIDED: 0.01 < |D| <= 0.02.
- If the control collapses and the member does not, the model counts as unstable
  (the noise alone takes it away) and the member as UNDECIDED in D.
Side of a model: UNSTABLE if the member or the control collapses, or the member
CONTRACTS or EXPANDS; STABLE if the member STAYS and its control does not collapse.
Bracket: y_lo = the largest UNSTABLE y_c, y_hi = the smallest STABLE y_c; valid only if
y_lo < y_hi and no UNDECIDED member lies between them. Next level: the midpoint of
(y_lo, y_hi) with its control. An UNDECIDED middle is continued with its control to
600 M (restarts are exact) before any next level. A non-monotone outcome (a STABLE model
below an UNSTABLE one) gives no bracket and is recorded as such.

Predictions:
- P1. 0.605 member COLLAPSES with t_c between 120 and 300 M; its control does not
  collapse before the member. Refuted by no collapse by 300 M (then M/8 still
  stabilises at 10^4 particles, or the earlier collapse needed the AMR mesh).
- P2. 0.755 member STAYS (|D| <= 0.01), no collapse in member or control, and the
  control's own 200-300 M mean within 0.01 of its equilibrium alpha_c (Track C's M/8
  controls drifted 0.002-0.004 by 300 M). Refuted by a collapse, |D| > 0.01 or a control
  drift beyond 0.01.
- P3. 0.680 member does not collapse by 300 M and is STAYS or UNDECIDED (a growth time
  near the turning point exceeds 300 M). Refuted by a collapse (threshold above y_c*)
  or CONTRACTS/EXPANDS beyond 0.02.
- P4. Cost: 6.4 to 8.3 s of card time per M (Track C's M/8 deck with 10^5 particles:
  8.2-8.3 s per M), 0.55-0.7 card-hours per run to 300 M, 3.3-4.2 for the six runs;
  each fits one 50-minute segment. Refuted by more than 10 s per M.

Queue: six chains registered with `nrpic-run submit --launcher chain --gpu-hours 2.0`
(at most two segments each; 12 card-hours asked at most, about 4 expected); two eligible,
the other four held at once and released one at a time by
`tracks/core/verify/row4/sequencer.sh` (setsid nohup, log
`scratch/core/tmp/lead_b5/sequencer.log`). Order: 0.605 member, 0.755 member, 0.680
member, 0.605 control, 0.755 control, 0.680 control.

### What ran after the predictions (20:27Z-20:45Z)

- Initial data: run core-20261121-202643-d66c4ee (`make_row4.py`): y_c = 0.605, 0.680,
  0.755 with alpha_c = 0.6281, 0.6875, 0.7509, R/M = 5.750, 6.558, 7.902; turning point
  y_c* = 0.6796 (E_b/M_0 = 0.036058), equal to run core-20261115-152805-47d8f25. The
  0.755 cluster reaches R = 7.9 M, at the outer edge of the M/4 nest (blocks to 8 M);
  its outermost particles sit in M/2 cells, as in the wave-1 run 0.756 on M/2 [noted,
  not tested].
- Deck smoke test on processors (release processor build, 0.680 member, 4 cycles): run
  core-20261121-202702-c6a4d7d: 456 MeshBlocks, 64 of them at level 7 (M/8), dt = M/32,
  "Terminating on cycle limit", 10^4 particles kept. Same block count as Track C's M/8
  deck (456). AthenaK warns that `num_levels` is unused with static refinement.
- Six chains submitted with `nrpic-run submit --launcher chain --gpu-hours 2.0` (release
  card executable): run ids and jobs in STATUS.md and HANDOFF.md; jobs 4841-4844 held at
  once, sequencer pid 2668479 started with setsid nohup. At 20:44Z all six were waiting
  behind eleven jobs of other owners. P1-P4 open.
- Code test of `row4_fate.py` on the wave-2 M/4 runs (core-20261121-204433-1c720e0; the
  pairs exercise the code, they are not member and control): it reads, classifies and
  draws (figure looked at). It shows that the late central-lapse swings of those runs
  are larger than the 0.01 band, so a 100 M mean can move by about 0.01; the rule is not
  changed after seeing this, the caveat goes with the outcome.

Faults of mine on record: none known in this session beyond the G6 (ii) bound, which
did not exclude the normalized constraint columns.

## 2026-11-21T23:16Z, batch 8, session core-lead-8 (no cards, no source change)

Task: (1) corrections after the fresh verifier's report (`stage/G2/VERIFIER.md` section 3),
C16 marked, OPEN.md items for the restart limit (decision 0027 item 3) and the step rule
with a Gamma-driver shift (0027 item 2), provenance of the pre-program run directories of
ladder rows 2 and 4; (2) core's working note for G2 under `tracks/core/note/`. The six
row-4 chains of batch 5 and their sequencer are not touched (6 core jobs in the queue at
23:15Z).

Plan and predictions, written before any run of this session:
- Q1 (inventory of pre-program directories, registered processor run, one core): each of
  `runs/os/nocap_sc`, `runs/os/nocap_v4`, `runs/prolate/e09_v8`, `runs/st/yc0900_v4`,
  `yc0819_v4`, `yc0605_v5`, `yc0500_v5`, `yc0283_v5`, `migration_yc0500_v4`,
  `yc0756_unpert` holds its input file, at least one timestamped copy of the executable
  that ran (`athena.<stamp>.exe`) and the files the ladder numbers are read from
  (`*.nrpic.hst`, `*.horizon_summary_0.txt`). Refuted by any of these missing.
- Q2 (note figures, one registered run of `note/scripts/run_all.py` reading raw outputs):
  (a) the largest relative errors of E, L_z, Q of the Kerr passage read from the
  regression-G trajectories equal LADDER row 1 to four digits; (b) the first horizon
  of `runs/os/nocap_sc` at 16.39 M with M_AH/M 1.0004 and the largest deviation to 60 M
  1.34e-3, and regression O to 25 M within 6.3e-4; (c) the central lapse of the five
  cluster models stays (0.900, 0.819), collapses (0.605 by 191 M, 0.500 by 104.3 M) and
  rises toward one (0.283) as LADDER row 4 says. Refuted by any number differing beyond
  its printed digits.

### Q1 outcome (23:18Z-23:25Z): inventory run core-20261121-231825-135474c

Held for inputs, executable copies, logs and both history files in all ten directories
(two builds: `eea69999...` and `bbb74535...`; chains keep theirs in `chain/`). FAILED as
written for the horizon summaries: absent in `st/yc0900_v4`, `st/yc0819_v4`,
`st/migration_yc0500_v4`, `st/yc0756_unpert`, where no finder ran; their ladder numbers
come from the history files, so nothing the ladder states is without its file. Figure
`fig_inventory.png` looked at. The directories are named as pre-program in
`verify/preprogram/README.md` (no manifest written after the fact: the source commit and
the command lines are not recoverable).

### Working note: story first (paper-writing Sec. 10, steps 1-3), 23:30Z

300-word version. Every science track of the program builds on one implementation of
the particle-in-cell coupling between collisionless matter and the Z4c evolution inside
AthenaK. This note says what that implementation is, what each of four releases added,
and how far it has been verified against the rows of the verification ladder that core
owns. The base pushes particles along geodesics with an implicit midpoint rule or a
spacetime Boris rule, deposits their stress-energy with clouds across refinement levels,
and feeds it to Z4c. On a fixed Kerr black hole both pushers conserve energy, angular
momentum and the Carter constant to the paper's digits and converge at second order.
A dust ball collapses to a black hole whose horizon mass agrees with the initial mass at
the paper's level at formation and drifts slightly beyond it later. A prolate spheroid
forms its horizon at the paper's time, with a mass deficit that shrinks with
resolution but does not vanish at two resolutions. The five star clusters of the paper
meet the paper's fates; the bisection of the stability threshold on a coarse mesh did
not collapse because that mesh pushes clusters outward, and its repetition on a finer
mesh is running. Four releases added collisions, scalar fields with stochastic
sources, Newtonian reference gravity, elliptic initial data, several black holes,
threads, several ranks, refinement in the periodic box and new outer faces, each tested
by its package. A fresh verifier recomputed fourteen claims from raw outputs: the numbers
hold; one general statement (exact restarts) holds only for periodic set-ups and the
particle state; five texts needed a corrected measure or count. Open for the gate: the
oblate data, the threshold on the finer mesh, three-way convergence of one coupled
set-up, and two limits for the next release (the relaxed lapse near a black hole, a step
limit with the gauge speeds).

Longer version: the outline of `WRITING_GUIDE.md` with one paragraph per subsection
(written as the main text directly; no separate 1000-word file). Step 4 (reviewer
subagents) not run: no subagent tool in this session.

### Q2 outcome (23:28Z-23:31Z): runs core-20261121-232757-f86d965, -232936-d979f1c

Held, all three parts. (a) Kerr passage largest relative errors from the raw trajectories
of regression G equal LADDER row 1 to four digits (2.781e-8, 0, 1.254e-7; 9.046e-8,
1.136e-8, 7.825e-7; 2.162e-6, 5.304e-6, 5.060e-5; 2.046e-6, 3.788e-6, 5.289e-5);
orders 2.0001/2.0003, 1.9998/1.9991, 1.9997/1.9989. (b) `runs/os/nocap_sc`: first
horizon 16.3894 M, M_AH/M 1.000353, largest deviation to 60 M 1.338e-3, all 9328
particles removed by 19.74 M; regression O: identical first horizon and mass, 6.345e-4
to 25 M. The deviation first exceeds 1e-3 at 29.11 M and stays above from 30.92 M (the
verifier's "from 31 M"). (c) the five fates as LADDER row 4 (0.900: 0.8862-0.8919;
0.819: 0.7875-0.8190; horizons 191.0 M and 104.31 M, M_AH/M 0.99999, 1.0001; 0.283 at
270 M 0.97598); M/4 bisection means equal the LADDER table to four digits. Inputs: 11
sha256 checks passed (pre-program files against the inventory), 31 inputs without a
recorded checksum (wave-1 manifests list no outputs). Figures looked at: fig_geodesic
(after one layout change: running maxima instead of raw errors), fig_collapse,
fig_clusters (legends moved off the data), schem_architecture (rescaled to page width;
legend and tags moved). The second run differs from the first only by the ledger's
escape of `<` and `>`, seen on page 8. Note compiled (8 pages, all read), checker: 0
undefined references or citations, 0 overfull boxes.

### Close of session core-lead-8 (23:32Z)

Done: verifier corrections (five texts, C3 label, C16), OPEN.md u and v, W31, the
pre-program inventory, the working note (C14, C15). No source change, no card job; the
six row-4 chains and their sequencer untouched (4839 running at 23:30Z).
Not done: `nrpic-stage verify` on the clean export (C6; the last full verify read run
outputs for 13 minutes in batch 4a); reviewer subagents of the story-first procedure
(no subagent tool); inbox messages outside the task (listed in HANDOFF.md).
Faults of mine on record: the inventory prediction Q1 was written too broadly
(horizon summaries exist only where a finder ran); the first ledger printed `<` as an
inverted exclamation mark (OT1 encoding), seen on page 8 and fixed by a second
registered run; the first architecture schematic was drawn at poster scale (text too
small at page width) and had overlapping legend labels, both seen on the PNG and fixed
before the registered run.

## 2026-11-23T01:50Z (2026-11-22 17:50 PST), batch 10a, session core-lead-10a (analysis round; no AthenaK source change)

Task: close the six row-4 chains (all six DONE at tlim by `submit_chain.sh --status`,
segments of jobs 4839-4844), classify by the rule of 2026-11-21T20:26Z, queue the next
level; note, G2 stage, inbox answers to Track A (step limit) and kb (paper-code links).

### Prediction before the footer test of `scripts/cpu_run.sh` (Track A request (iii), 2026-11-23T01:50Z)

Track A (outbox 20261121T231546Z, item iii) reports that the footer's awk call fails with
`-v load=...` under gawk and that a non-zero exit of athena leaves the script at `wait`
under `set -e`. Fix: rename the awk variable to `ldavg`; `rc=0; wait "$apid" || rc=$?`.
Prediction: with ATHENA_EXE=/bin/true the fixed script exits 0 and writes one footer line
`# exit=0 ...`; with a stub that exits 3 it exits 3 and writes `# exit=3 ...`; the
unfixed script exits 2 on /bin/true without a footer (reproducing A). Refuted by a
missing footer or a different exit status in either case.

Outcome (2026-11-23T01:50Z; stubs in `scratch/core/tmp/lead_b10a/footer/`, not a
registered run: a shell test with /bin/true and a stub, no simulation): the unfixed script
exits 2 on /bin/true with "awk: fatal: cannot use gawk builtin `load' as variable name"
and no footer (A's report reproduced); on the exit-3 stub it exits 3 without a footer
(set -e at `wait`). Fixed script: exit 0 with `# exit=0 ...`, exit 3 with `# exit=3 ...`.
Prediction holds. (The cpu_share of a zero-second stub is meaningless, as expected.)

### Outcomes of row 4 on M/8, level 1 (2026-11-23T02:05Z): runs closed, fates by the rule of 2026-11-21T20:26Z

All six chains ended in one segment each at tlim = 300 M (jobs 4839-4844, status DONE;
`nrpic-run finish`, commits e66f7a58..cbee7c2b). Fate analysis: run
core-20261123-020318-e952741 (`verify/row4/row4_fate.py`, figure `fig_row4_m8.png` looked
at: normalised central lapse of all six, and member minus control with the 200-300 M
window); the note's figure (`note/scripts/fig_row4_m8.py`, absolute central lapse with
the equilibrium values; test render in `scratch/core/tmp/lead_b10a/figtest/`, looked at)
shows the same.

| y_c | alpha_c eq | member | control | class / side |
|---|---|---|---|---|
| 0.605 | 0.6281 | t_c 180.5 M (lapse < 0.3), first AH 188.0 M, M_AH/M 1.009 at the last search | no collapse; mean 200-300 M 0.7303 (+0.102 against its own equilibrium: moves outward, towards its equal-binding partner) | COLLAPSE / UNSTABLE |
| 0.680 | 0.6875 | t_c 219.5 M, first AH 225.0 M, M_AH/M 1.006 | t_c 251.5 M, first AH 256.0 M, M_AH/M 1.005 | COLLAPSE / UNSTABLE (control collapses too) |
| 0.755 | 0.7509 | no collapse; mean 0.7264 (-0.0246 against eq) | no collapse; mean 0.7247 (-0.0262) | STAYS, D = +0.0016 / STABLE |

Bracket by the rule: y_lo = 0.680, y_hi = 0.755, valid (no UNDECIDED member between,
monotone). **The stability threshold on cells of M/8 with 10^4 particles is bracketed
between y_c = 0.680 and 0.755** [VERIFIED by run core-20261123-020318-e952741, under the
rule as written]. The turning point y_c* = 0.6796 lies 0.0004 below the bracket.
Caveat named before the runs: the late swings of the 0.755 pair are about +-0.03 (member
minus control +0.02 near 285 M, -0.03 at 300 M; panel b), so a 100 M mean can move by
about 0.01; D = +0.0016 lies 0.008 inside the STAYS border.

Predictions:
- P1 HOLDS: 0.605 member collapses, t_c = 180.5 M in (120, 300); its control does not
  collapse at all.
- P2 PARTLY REFUTED: 0.755 member STAYS (|D| = 0.0016), no collapse in either run; but
  the control's 200-300 M mean lies 0.026 below its equilibrium, beyond the 0.01
  predicted from Track C's M/8 King controls (0.002-0.004). The drift is inward (lapse
  down), the same in member and control, so it is the mesh or the particle noise, not
  the kick [JUDGEMENT]; its cause is not tested.
- P3 REFUTED: the 0.680 member collapses (t_c = 219.5 M), and so does its control
  (251.5 M). On this mesh the model just above the turning point is unstable to the
  particle noise alone; the threshold of the discretised system lies above y_c*
  [JUDGEMENT: a model 0.0004 from a marginal point would grow slowly; collapse within
  260 M from noise points to a threshold noticeably above 0.680, not located yet].
- P4 HOLDS: 2255-2280 s of card time per run to 300 M (athena "cpu time used", chain
  logs), 7.5-7.6 s per M, 0.63 card-hours per run, 3.8 card-hours for the six; each run
  fitted one segment.

### Next level: three models with their controls, predictions before any run (02:05Z)

Design [JUDGEMENT, written now]: the rule names one next point, the midpoint 0.7175.
Card time is not the scarce resource this week, sessions are (decision 0026 item 6,
weekly window near its end); so the two points of the level after it, 0.69875 and
0.73625, run at the same time, each with its control: six chains, the same deck, seed,
particle number, kick and executable as level 1 (`verify/row4/st_m8.athinput`, release
card build `.work/build_gpu_v06/src/athena`, 300 M, `--gpu-hours 2.0` each: 12
card-hours asked at most, about 3.8 expected). Each member is classified by the same
rule; the bracket after this round is formed from all six models of levels 1 and 2 with
the same validity test (monotone, no UNDECIDED member inside). Two jobs eligible, the
other four held and released by `verify/row4/sequencer.sh` (stop file and log under
`scratch/core/tmp/lead_b10a/`). Order: 0.7175 member, 0.7175 control, 0.69875 member,
0.69875 control, 0.73625 member, 0.73625 control.

- P5. 0.69875: the member collapses within 300 M, t_c between 200 and 300 M (later than
  0.680's 219.5 M). Refuted by no collapse of the member (then the threshold lies below
  0.69875, within 0.019 of the turning point).
- P6. 0.73625: member STAYS (|D| <= 0.01), neither run collapses. Refuted by a collapse
  or |D| > 0.01.
- P7. 0.7175: no prediction of the side (it is the open middle); predicted only that it
  does not collapse before 0.69875's member if both collapse, and that the outcome is
  monotone in y_c over the five models 0.680-0.755. Refuted by a non-monotone outcome
  (a STABLE model below an UNSTABLE one).
- P8. Controls without collapse drift inward as at 0.755: their 200-300 M mean lies
  0.01 to 0.04 below their equilibrium alpha_c. Refuted by an upward drift or one beyond
  0.04.
- P9. Cost: 7.3 to 8.0 s of card time per M, 0.61-0.67 card-hours per run, one segment
  each. Refuted by more than 9 s per M.

### What was queued (02:05Z)

- Initial data: run core-20261123-020409-4fae8fb (`make_row4.py --yc 0.69875 0.7175
  0.73625`): alpha_c = 0.7029, 0.7186, 0.7346; R/M = 6.828, 7.136, 7.491; turning point
  unchanged (y_c* = 0.6796, E_b/M_0 = 0.036058). Directory tags are rounded to three
  digits (yc0p699, yc0p718, yc0p736); the files carry the exact y_c.
- Six chains with `nrpic-run submit --launcher chain --gpu-hours 2.0 --exe
  .work/build_gpu_v06/src/athena` (12 card-hours asked at most):

| Model | Run id | First job |
|---|---|---|
| 0.7175 member | core-20261123-020450-7e42037 | 4923 (eligible) |
| 0.7175 control | core-20261123-020452-e635a8e | 4924 (eligible) |
| 0.69875 member | core-20261123-020454-8fec6b2 | 4925 (held) |
| 0.69875 control | core-20261123-020456-884f550 | 4926 (held) |
| 0.73625 member | core-20261123-020458-dfc38d7 | 4927 (held) |
| 0.73625 control | core-20261123-020500-9b192cd | 4928 (held) |

  Sequencer pid 3075029 (setsid nohup; a copy of `verify/row4/sequencer.sh` with its stop
  file moved to `scratch/core/tmp/lead_b10a/sequencer.stop`; log
  `scratch/core/tmp/lead_b10a/sequencer.log`) releases 4925-4928 in that order. At 02:05Z
  seven jobs of other owners were ahead in the queue. P5-P9 open.

### Answers to the inbox (02:08Z; no AthenaK source change)

- Track A, `periodic-gamma-driver-step` (acknowledged in batch 8): answered in outbox
  20261123T020802Z. (i) gauge speeds in the step limit stay W31 for core-v0.7; the rule of
  decision 0027 item 2 holds meanwhile; `LightSpeedTimeStep` counts only the light speed
  [VERIFIED by reading z4c_newdt.cpp at HEAD]. (ii) accepted, no date (with W24/W30).
  (iii) done this session (footer test above); W31 row updated in REQUESTS_WAVE3.md.
- kb, `paper-code-links-tests` (message 105): answered in outbox 20261123T020802Z. Item 3
  confirmed by reading the source: the paper's identity is `dep_sum` of
  NrpicDepositSources (nrpic.cpp:1179-1180) written by NrpicWriteHistory
  (nrpic_io.cpp:289); NrpicWriteConservation returns on refined meshes (nrpic_io.cpp:662,
  :665). Item 4 confirmed: `<z4c> nco` is read nowhere in athenak/src (only a local
  variable in restart.cpp:154-306); the deck line stays for now because the deck's sha256
  is in the manifests of the paper's runs. Candidates offered [JUDGEMENT]: M25 and M20 the
  dust-collapse runs, M18 the id_solver tests T1 and T3 (the `code` monitor after the
  solve, 1e-11 to 1e-12), M19 stays claimed, M24 Track A's periodic_diag runs.

### Close of session core-lead-10a (2026-11-23T02:15Z)

Done: six row-4 chains closed and judged (bracket 0.680-0.755 on M/8, run
core-20261123-020318-e952741); level 2 queued (six chains, 12 card-hours asked, two
eligible, sequencer pid 3075029); note rebuilt (core-20261123-020543-eb1cd2a, 9 pages,
checker clean, pages read); stage G2 OPEN/CHECKLIST, verify (FAIL only on the six queued
chains and on main's two new commits, merged after) and report rerun; cpu_run.sh footer
fixed with a stub test; answers to A and kb posted, kb's message acknowledged. G2 not met.
Faults of mine on record: the first journal header of this session carried the date of
the shell's local time (2026-11-22) with a UTC hour; corrected to 2026-11-23T01:50Z
before the commit. Not done: inbox messages 1-8, 103 and D's new 11 (task scope).

## 2026-11-24T12:51Z (2026-11-24 04:51 PST), batch 11, session core-lead-11 (analysis round; no AthenaK source change)

Task: close the six level-2 chains of row 4 on M/8 (all DONE at tlim 300 M in one segment
each, jobs 4923-4928, by `submit_chain.sh --status`), classify by the rule of
2026-11-21T20:26Z, say whether the threshold is bracketed, queue the next level
(release card executable of core-v0.6, at most twelve card-hours, two jobs eligible);
note, G2 stage, answers to Track A (step limit) and kb (paper-code links), and the
outcome of T5 of branch core/noise-level2 (Track E's card smoke). Sequencer of batch 10a
(pid 3075029): released 4925-4928 by 06:08Z on 2026-11-23 and exited at 06:09Z ("all
jobs released"); nothing of core was queued at the start of this session.

### Outcomes of row 4 on M/8, level 2 (2026-11-24T13:01Z): fates by the rule of 2026-11-21T20:26Z

Six chains closed (`nrpic-run finish`, one segment each). Fates of all six models of
levels 1 and 2: run core-20261124-130055-9fc9901 (`verify/row4/row4_fate.py`, as of commit
9fc99012: same rule; it now colours by y_c and joins continuations; figure
`fig_row4_m8.png` looked at: panel (a) shows member and control of every model falling
together from 0.680 to 0.7175, the collapse later the larger y_c, and the 0.73625 and
0.755 pairs dipping to 0.86-0.93 of their equilibrium lapse near 270 M and coming back;
panel (b) shows member minus control inside +-0.035 for 0.7175, 0.73625 and 0.755).

| y_c | alpha_c eq | member | control | class / side |
|---|---|---|---|---|
| 0.605 | 0.6281 | t_c 180.5 M | no collapse (moves outward) | COLLAPSE / UNSTABLE (level 1) |
| 0.680 | 0.6875 | t_c 219.5 M | t_c 251.5 M | COLLAPSE / UNSTABLE (level 1) |
| 0.69875 | 0.7029 | t_c 244.25 M (lapse < 0.3), first AH 252.0 M | t_c 259.75 M, first AH 264.0 M | COLLAPSE / UNSTABLE |
| 0.7175 | 0.7186 | t_c 294.25 M (lapse < 0.3; no AH by 300 M) | t_c 293.5 M (lapse < 0.3; no AH by 300 M) | COLLAPSE / UNSTABLE |
| 0.73625 | 0.7346 | no collapse; mean 200-300 M 0.6930 (-0.0416 against eq) | no collapse; mean 0.6916 (-0.0430) | STAYS, D = +0.0014 / STABLE |
| 0.755 | 0.7509 | no collapse; mean 0.7264 | no collapse; mean 0.7247 | STAYS, D = +0.0016 / STABLE (level 1) |

Bracket by the rule: y_lo = 0.7175, y_hi = 0.73625, valid (monotone, no UNDECIDED
member inside); next midpoint 0.726875. **On cells of M/8 with 10^4 particles the
threshold of collapse within 300 M is bracketed between y_c = 0.7175 and 0.73625**
[VERIFIED by run core-20261124-130055-9fc9901, under the rule as written]. The turning
point y_c* = 0.6796 lies 0.038 below the bracket.

Predictions of 2026-11-23T02:05Z:
- P5 HOLDS: the 0.69875 member collapses at 244.25 M, inside (200, 300) and later than
  0.680's 219.5 M.
- P6 HOLDS: the 0.73625 member STAYS (|D| = 0.0014), neither run collapses.
- P7 HOLDS: the 0.7175 member collapses (294.25 M) after the 0.69875 member (244.25 M);
  the five models 0.680-0.755 are monotone (UNSTABLE 0.680, 0.69875, 0.7175; STABLE
  0.73625, 0.755).
- P8 REFUTED (just): the only control without collapse at level 2, 0.73625, has its
  200-300 M mean 0.0430 below its equilibrium, beyond the bound 0.04 written; the drift is
  inward as predicted. With 0.755 (0.026) the drift grows towards the bracket.
- P9 HOLDS: 2258-2280 s of card time per run to 300 M (athena "cpu time used" of the
  chain logs), 7.53-7.60 s per M, 0.63 card-hours per run, 3.8 for the six; one segment
  each.

What else the runs show (read from the same histories; supplement of the fate run,
`windows_50M` in its `row4_fate.json`):
- Near the bracket the kick no longer matters: at 0.7175 member and control collapse
  0.75 M apart; at 0.69875 15.5 M apart, at 0.680 32 M apart. The controls' collapse
  times rise with y_c (251.5, 259.75, 293.5 M).
- The stable pairs drift inward steadily, member and control alike. Means of
  alpha_c / alpha_c^eq over 50-M windows from 0 to 300 M: 0.73625 member 0.9997, 0.9968,
  0.9855, 0.9696, 0.9532, 0.9333 (control 1.0039, 1.0054, 0.9911, 0.9685, 0.9485, 0.9343);
  0.755 member 1.0000, 0.9966, 0.9899, 0.9821, 0.9711, 0.9638 (control 1.0033, 1.0029,
  0.9922, 0.9769, 0.9663, 0.9640). The 0.7175 pair stood at 0.95 over 175-200 M and at
  0.91-0.93 over 200-250 M before it ran away; the 0.73625 pair stands at 0.933 over
  250-300 M.
- So the bracket of the rule may be set by the 300-M window rather than by a stability
  threshold: a model that drifts inward at a steady rate reaches the runaway later the
  larger its y_c [JUDGEMENT; not tested yet: no run longer than 300 M exists on this
  mesh]. Level 3 is designed to test exactly this (below).

### T5 of branch core/noise-level2: card smoke run by Track E (read 2026-11-24T12:56Z)

Track E ran core's pending card smoke T5 of `<scalar_field> noise_level = 2` through its
sequencer (decision 0031 item 3): batch T5SMK, run E-20261123-035724-b661081, branch card
executable `scratch/core/exe/core_noise-level2/athena_gpu` (source 6ca93cba), six 64^3
decks (core's four of `card_t5.list` byte for byte, plus sr64_l1m and usr64_l0m with
`noise_rmodes_dump`); check SMOKECHK, run E-20261123-090718-6203c87 (`verdict.json`,
`smoke_check.png` in its directory; the figure looked at: card/processor differences of
rms and means against cycle, the six rms(phi - <phi>) curves on top of each other, wall
per cycle). Verdict PASS:
- all six exit 0 and reach tlim (SR t = 8.44 in 344 cycles, USR 10.5 in 428), records
  finite, dumps 9 of 9 and 22 of 22, `.rmodes` 9 and 22 where asked;
- card against core's processor run core-20261123-030705-6b6a4bd over cycles 0-30: box
  means within 1.7e-13 relative, rms(phi - <phi>) and rms(Pi - <Pi>) within 2.0e-11
  (E's bands 1e-12 and 1e-7 held);
- wall per cycle, level 2 over level 0: SR 1.156, USR 1.136. Core's T5 prediction
  (JOURNAL-noise-level2.md on the branch, entry 1: completes, finite; level 2 costs +5
  to +20 per cent at 64^3) HOLDS on the card; on processors it had been refuted on the
  low side (1.027, 0.992, entry 4).
- E's preview at the end of the 64^3 runs: SR level 2 against level 1 on the mesh 1.5e-6
  relative (E's bar 1e-4), USR level 2 against level 0 on the mesh -6.4e-6 (bar 1e-2).
After it E ran the six 256^3 ablation runs with the branch executable: five completed;
AL2S (E-20261123-152119-38957ba) was cut at t = 7.53 of 8.5 by its segment cap after a
preemption (every segment exit 0, the third segment refused by MAX_SEGMENTS = 2; chain
`events.log`), not by a fault of the executable; E's package repro/continue continues it.
T5 is closed. Still open on that branch: the Fable review of its diff (running beside this
session in worktree wt/core-s2; not touched), and the card cost at 256^3 (E's runs carry
it).

### Level 3 of row 4 on M/8: design and predictions (2026-11-24T13:05Z, before any run)

Design [JUDGEMENT, written now]. The rule names one next point, the midpoint 0.726875,
with its control. The question the level-2 runs raise is whether the "STABLE" side holds
beyond the window of the rule. Level 3 therefore runs:
- A. 0.726875 member and control from t = 0 to 600 M (tlim 600; the same deck, seed,
  particle number, kick and executable as levels 1 and 2). Classified by the rule exactly
  as written (it reads t <= 300 M only); 300-600 M is a supplement.
- B. The 0.73625 member and control continued from their 300-M restart files
  (`rst/st.00015.rst` of core-20261123-020458-dfc38d7 and -020500-9b192cd) to 600 M, in new
  run directories, with the same release card executable (wrapper
  `verify/row4/athena_resume.sh`: the first segment starts with `-r <restart>`).
- C. The 0.755 member and control continued the same way (core-20261121-204232-f74c942,
  -204237-ae00ca2) to 600 M.
Each chain `--gpu-hours 1.97` (two segments of 59 min): 11.82 card-hours asked, about 5.1
expected (P15). Two eligible, four held, released by `verify/row4/sequencer.sh` (stop file
and log under `scratch/core/tmp/lead_b11/`). Order: 0.726875 member, 0.73625 control
continued, 0.726875 control, 0.73625 member continued, 0.755 control continued, 0.755
member continued. The fates of all models are then read with the same script, the
continuations joined to their first parts (`<dir>+<continuation dir>`).

Predictions:
- P10. 0.726875 by the rule: neither run collapses by 300 M (the controls' collapse times
  rose 33.75 M over the last 0.01875 in y_c, so at least about 16 M more over 0.009375:
  310 M or later); |D| <= 0.01, the member STAYS, the model is STABLE, and the bracket
  becomes (0.7175, 0.726875). Refuted by a collapse of either run at or before 300 M.
- P11. 0.726875 beyond 300 M: member and control both collapse between 300 and 420 M,
  within 30 M of each other. Refuted by no collapse by 600 M, by a collapse after 420 M,
  or by collapse times more than 30 M apart.
- P12. 0.73625 continued: member and control both collapse between 320 and 500 M (their
  250-300 M level, 0.933 of the equilibrium lapse, is where 0.7175 stood about 50-75 M
  before its runaway; the drift has not slowed). Refuted by no collapse by 600 M (the
  drift stops and 0.73625 is stable over twice the window), or by a collapse before 320 M.
- P13. 0.755 continued: no collapse before 450 M, and the drift goes on: the 400-450 M
  mean of alpha_c / alpha_c^eq lies at least 0.01 below the 250-300 M mean (0.9638
  member, 0.9640 control) in both runs. Whether it collapses by 600 M is not predicted.
  Refuted by a collapse before 450 M, or by a 400-450 M mean less than 0.01 below the
  250-300 M mean in either run.
- P14. The continuations join their first parts without a jump: the central lapse of the
  continuation's first record at or after 300 M differs from the first part's record at
  300 M by less than the largest change between consecutive records over 280-300 M of
  the first part. Refuted by a larger jump (a restart that does not carry the state).
- P15. Cost: 7.5 to 7.7 s of card time per M: the two 600-M runs 1.25-1.3 card-hours in
  two segments each, the four continuations 0.63-0.65 in one segment each, 5.0-5.3 in
  all. Refuted by more than 9 s per M.

What the outcomes would mean (written now): if P11 and P12 hold, the 300-M bisection
measures how long a model resists a common inward drift, not a stability threshold;
row 4 on M/8 is then reported as "collapse within 300 M bracketed between 0.7175 and
0.726875 (or 0.73625)", the drift becomes the open item of the row, and a criterion that
does not depend on the window is proposed to orch (the drift rate against cell size and
particle number). If P12 is refuted (0.73625 holds to 600 M), the 300-M bracket stands as
an estimate of the threshold with the window doubled.

### What was queued (2026-11-24T13:04Z)

- Initial data: run core-20261124-130236-68d4ee5 (`make_row4.py --yc 0.726875`):
  alpha_c = 0.7266, E_b/M_0 = 0.035258, R/M = 7.307 (inside the M/4 nest), turning point
  unchanged (y_c* = 0.6796, E_b/M_0 = 0.036058). Directory tag yc0p727; the files carry
  the exact y_c.
- Six chains, `--gpu-hours 1.97` each (two segments; 11.82 card-hours asked):

| Model | Run id | Parent (300-M restart) | First job |
|---|---|---|---|
| 0.726875 member, 0-600 M | core-20261124-130310-597d9ca | - | 5154 (eligible) |
| 0.73625 control, 300-600 M | core-20261124-130321-ed96d4d | core-20261123-020500-9b192cd | 5155 (eligible) |
| 0.726875 control, 0-600 M | core-20261124-130340-31cf5e8 | - | 5156 (held) |
| 0.73625 member, 300-600 M | core-20261124-130347-7d6a10d | core-20261123-020458-dfc38d7 | 5157 (held) |
| 0.755 control, 300-600 M | core-20261124-130356-d9d09bf | core-20261121-204237-ae00ca2 | 5158 (held) |
| 0.755 member, 300-600 M | core-20261124-130406-09319a0 | core-20261121-204232-f74c942 | 5159 (held) |

  The 600-M runs use the release card executable directly; the continuations use
  `verify/row4/athena_resume.sh` (same executable, copied as chain/nrcr-<hash>, sha256
  checked; its restart file and `.prt` are inputs of the manifest with their checksums).
  Sequencer pid 3904230 (setsid nohup; copy of `verify/row4/sequencer.sh` in
  `scratch/core/tmp/lead_b11/`, stop file `scratch/core/tmp/lead_b11/sequencer.stop`, log
  `sequencer.log` there; it now logs every 15 min why the next job waits) releases
  5156-5159 in that order. At 13:04Z seven jobs of other owners were pending ahead.
  P10-P15 open.

### Stub test of the resume wrapper (2026-11-24T13:09Z; not a registered run: a shell test with /bin/echo, no simulation)

Prediction: a copy of `verify/row4/athena_resume.sh` with REAL=/bin/echo (and its sha256)
prints, in a run directory without `rst/*.rst`, `-r <restart> -d ... -t ... time/tlim=600`
(the `-i <deck>` pair replaced, `nrpic_resume=` removed), and with an own restart file
present the arguments unchanged except `nrpic_resume=` removed; it copies the binary to
`chain/nrcr-<hash>`. Refuted by any other argument list. Outcome
(`scratch/core/tmp/lead_b11/wraptest/`): exactly that, both cases; `chain/nrcr-12bf4aa7`
written. Held. The first card segments of the four continuations will show the same
line in their logs.

### Note, stage, answers (2026-11-24T13:30Z-14:10Z)

- Working note rebuilt by run core-20261124-133602-3e31713 (`run_all.py`): Fig. 5 now shows
  levels 1+2 in units of the equilibrium lapse (one colour per model from a sequential map;
  crosses at the collapse times) and, in panel (b), the two models without collapse with
  50-M window means (the drift); 20 new ledger rows (134 in all); 37 inputs sha256 ok, 31
  without a recorded checksum (wave-1, unchanged). Section III D rewritten: the bracket
  of collapse within 300 M, then why it may be set by the window, and what level 3 tests;
  abstract and summary follow; the abstract carries no mathematics now (checker item
  2.5). Compiled (10 pages), checker clean on references, citations and overfull boxes;
  pages 1, 4, 5, 7-9 read. A LaTeX error on the first preview (a caret in two ledger
  descriptions) was fixed before the registered run.
- The note scripts now default their output to `note/` when called without OUTDIR: the
  stage verify calls them without arguments, and in batch 10a it was run with
  `--no-rerun`, so the rerun check had never passed (four IndexErrors in this session's
  first verify). Fault of mine on record: writing the new `note/.gitignore` with printf
  replaced the existing one (LaTeX patterns); restored in the next commit.
- Stage G2: OPEN.md item 2 (level 2, the drift, level 3) and item 4 (open chains),
  CHECKLIST C1 and C7; collect (18 items kept), verify, report.
- Outbox 20261124T130733Z to Track A: W31 (gauge speeds in the step limit, warnings for
  the bound and for lapse_leak x dt) is written this batch by core's source slot
  "step-limit" with A's reproducing inputs as its tests; that slot posts the executable
  itself; rule cfl <= 0.6 meanwhile. Outbox 20261124T130734Z to kb: correction of core's
  answer of 2026-11-23 on link M18. The monitor after the solve cannot test the factor of
  the matter term, because in mode `code` the solver drives the very residual the monitor
  reads (F = -(psi^5/8) H, nrpic_idsolve.cpp:994-996, H from ADMConstraints with
  `-16*M_PI*tmunu.E` at z4c_adm.cpp:486) [VERIFIED by reading the source]. The test that
  depends on the factor is id_solver T1 in mode `code`: psi converges at second order to
  the continuum solution with the right matter term (-1.92e-2, -5.22e-3, -1.33e-3 at
  dx = 1, 0.5, 0.25). Fault of mine on record: the argument of batch 10a was wrong.

### Close of session core-lead-11 (2026-11-24T14:20Z): PAUSED

The pause flag `locks/PAUSE` was found at 14:19Z; nothing new was started after it.
Done: six level-2 chains closed and judged (collapse within 300 M bracketed between
y_c = 0.7175 and 0.73625, run core-20261124-130055-9fc9901; the surviving pairs drift
inward steadily, so the bracket may be set by the window); level 3 queued with
predictions P10-P15 (six chains, 11.82 card-hours asked, jobs 5154/5155 eligible,
5156-5159 held, sequencer pid 3904230); T5 of core/noise-level2 recorded (PASS on the
card, Track E's check); note rebuilt (core-20261124-133602-3e31713, 10 pages); stage G2
collect, verify (rerun PASS for the first time; runs FAIL only on the open chains), report;
outbox to A (W31 in work) and kb (M18 correction). Where I stopped: nothing half-done;
the next session reads level 3 with the commands in HANDOFF.md. G2 not met.
Faults of mine on record: the argument for M18 of batch 10a (corrected); the overwritten
note/.gitignore (restored); two wait loops of mine matched their own command line with
`pgrep -f` and never ended (stopped by their task ids, no process killed by pattern).
Not done (task scope): inbox messages 1-10.

## 2026-11-24T21:05Z (2026-11-24 13:05 PST), batch 12, session core-lead-12 (card runs into the shared queue; no AthenaK source change, no analysis)

Task: hand core's waiting card runs to the shared queue (decision 0033 items 1-7;
harness/RULES.md, section "Shared card queue"; orch outbox 20261124T201500Z and
20261124T210500Z). Sequencer pid 3904230 was stopped by orch at 12:00 PST (20:00Z); its log
`scratch/core/tmp/lead_b11/sequencer.log` ends at 19:49Z with 5156-5159 still held.

State of the six level-3 chains of row 4 on M/8 (sacct from 2026-11-24T04:00 PST;
`submit_chain.sh --status`):

| Run id | Model | What happened | Own restart |
|---|---|---|---|
| core-20261124-130310-597d9ca | 0.726875 member, 0-600 M | job 5154 ran 37:45 (10:39-11:17 PST) to t = 287.5 M, PREEMPTED; resubmission 5182 CANCELLED at 11:57 PST | rst/st.00014.rst (t = 280 M) |
| core-20261124-130321-ed96d4d | 0.73625 control, 300-600 M | job 5155 ran 57 s (300 -> 306.5 M), PREEMPTED; resubmission 5189 CANCELLED | none |
| core-20261124-130340-31cf5e8 | 0.726875 control, 0-600 M | job 5156 held, CANCELLED, never ran | none |
| core-20261124-130347-7d6a10d | 0.73625 member, 300-600 M | job 5157 held, CANCELLED | none |
| core-20261124-130356-d9d09bf | 0.755 control, 300-600 M | job 5158 held, CANCELLED | none |
| core-20261124-130406-09319a0 | 0.755 member, 300-600 M | job 5159 held, CANCELLED | none |

Decisions [JUDGEMENT]:
- 597d9ca had computed 37 min and holds its own restart at 280 M: it is CONTINUED IN PLACE
  (not closed), through the queue with `--cmd` and a new wrapper
  `verify/row4/continue_chain.sh` (one `submit_chain.sh` start on its own directory, the
  chain's registered settings, MAX_SEGMENTS = the registered 2; segment 1 is used, so one
  more segment of 50 min; 320 M left at 7.55 s/M of segment 1 is about 40 min).
- ed96d4d computed 6.5 M and wrote no restart file of its own; continuing it in place would
  start again from the parent's 300-M restart and append a second copy of 300-306.5 M to
  its history files. It is closed as stopped and run again as a new registered run with
  the same arguments, which starts from that same newest restart (the parent's
  rst/st.00015.rst). Its 26 history rows stay on record in its directory.
- The four held runs never ran: closed as stopped (`nrpic-run finish --status stopped`,
  commits dc9e210f..a58b5692) and queued again with the arguments they were registered with
  (`--launcher chain --gpu-hours 1.97 --exe ...`; the continuations `--exe
  tracks/core/verify/row4/athena_resume.sh` with the parent and its restart files as
  `--input`).
- Priority 2: the G2 stage package of core waits for these six (OPEN.md item 2; CHECKLIST
  C1, C7). No `--after`: the six are independent, and the order of adding is the plan's
  order (0.726875 member, 0.73625 control, 0.726875 control, 0.73625 member, 0.755 control,
  0.755 member). Predictions P10-P15 (entry 2026-11-24T13:05Z) stand unchanged; their run
  ids change for the five new runs (HANDOFF.md maps queue entries to models).

### Dry-run test of continue_chain.sh (prediction, 21:05Z; a shell test, no job, not a registered run)

Prediction: (a) `DRY=1 continue_chain.sh core-20261124-130310-597d9ca` prints one
`submit_chain.sh` line on that run directory with the deck
`tracks/core/verify/row4/st_m8.athinput`, the three overrides of its manifest, ATHENA_EXE =
the release card build of core-v0.6, JOB_NAME = the run id, PROC_NAME = nrc-f97a0e86,
MAX_SEGMENTS = 2, names rst/st.00014.rst as the restart it resumes from and one segment
left, and submits nothing (squeue unchanged). (b) Without DRY and without the dispatcher's
marker it refuses with a non-zero exit. (c) On ed96d4d it refuses (finished manifest, no
own restart). Refuted by any submission, by a different argument list, or by (b) or (c)
going through.

Outcome (21:06Z): (a) as predicted: one line, `env ATHENA_EXE=/data/haiyangw/nrpic/.work/build_gpu_v06/src/athena
JOB_NAME=core-20261124-130310-597d9ca MAX_SEGMENTS=2 PROC_NAME=nrc-f97a0e86 ATHENA_WALL=00:50:00
SLURM_TIME=00:59:00 CPUS=1 PARTITION=preempt MAX_OUTSIDE_KILLS=2 SLURM_EXTRA= CHECK_CMD=
scripts/submit_chain.sh <rundir> .../verify/row4/st_m8.athinput` with the three overrides of
the manifest; "resumes in place from .../rst/st.00014.rst (1 of 2 segments used, 1 left)";
exit 0; squeue of the account the same before and after (5206-5209, none of core); no
`continuations.log` written, events.log unchanged. (b) exit 3, "refused: not called by the
dispatcher". (c) exit 1, "manifest status is 'stopped'". Held. A first version failed
(a) and (b) with "squeue did not answer": `squeue -j 5182` exits non-zero for a job Slurm
no longer lists; the wrapper now reads the account's whole queue and matches the job id and
the job name. Fixed before any entry was queued.

Correction (21:10Z): the first commit of this entry (e9f87bf3) carried estimated clock times
for the prediction (21:10Z) and the outcome (21:14Z) and in the note of manifest 597d9ca
(21:15Z); the clock says prediction 21:05Z, test 21:06:07-21:06:20Z (squeue snapshots in
scratch/core/tmp/), commit 21:06:54Z. Corrected; fault of mine on record.

### Queue hand-over (21:08Z)

`harness/bin/nrpic-queue add` (script scratch/core/tmp/lead_b12/queue_add.sh; each `add`
checked its arguments with `nrpic-run submit --dry-run`): q0028 row4-l3-0p726875-member-cont
(`--cmd 'tracks/core/verify/row4/continue_chain.sh core-20261124-130310-597d9ca 2'`), q0029
row4-l3-0p73625-control, q0030 row4-l3-0p726875-control, q0031 row4-l3-0p73625-member,
q0032 row4-l3-0p755-control, q0033 row4-l3-0p755-member; all priority 2, waiting; the
account's queue was at 5 of 5 (jobs of B, C, D, F). Budget at 21:08Z: G2 used 15.76,
reserved 2.07, left 22.17 of 40.

### Close of session core-lead-12 (21:12Z)

Done: the six level-3 runs of row 4 are in the shared queue (q0028-q0033); five cancelled
runs closed as stopped; 597d9ca continued in place by the new wrapper (dry-run test held);
HANDOFF (queue ids beside the models, read commands), STATUS (card plan). Nothing
half-done; no run computed in this session; P10-P15 open. G2 not met.

## 2026-11-25T02:12Z (2026-11-24 18:12 PST), batch 14, session core-lead-14 (merge of four source branches, release candidate core-v0.7)

### State found

- `core/nrpic` at 16e4942a after `git merge main` (4f4e0e81, decision 0035), clean. No
  pause flag. `tracks/core/RELEASE-v0.7.md` does not exist: nothing of this task was
  done before.
- Branches offered (decision 0035 item 4) [VERIFIED `git log`, `git merge-base
  --is-ancestor core-v0.6 <branch>`, READY of each under `scratch/core/exe/`]:
  core/noise-level2 5c98beef (source 64f150ec, reviewed on Fable, holds core-v0.6; card
  run R5 = queue entry q0035, waiting), core/step-limit 3a9a3498 (source 5c4b644f,
  holds core-v0.6; card smoke run q0036, waiting), core/gauge-2 61c8fc4d (source
  984110c3, holds core-v0.6, closed on 2026-11-21), core/clump-table ff11719d (source
  7cc6c7b9, holds core-v0.5 and NOT core-v0.6, READY of 2026-11-21, worktree clean, no
  commit since). core/oblate: left out as the task says.
- core/clump-table, the card check M2 its READY names as outstanding: the run
  core-20261121-132629-47ccb97 (Slurm 4803) DID run on 2026-11-21 07:36 PST, status 0
  (`batch.list.status`), and nobody judged it: the branch has no entry after its
  publication. Its prediction M2 was written before the run (JOURNAL-clump2.md of the
  branch, session clump2-4, "The merged source: predictions M1, R5, M2"): first record
  equal to 1e-11; minimum lapse, sum m u_x, sum m W within 1e-9 at every common record
  to 50 M; refuted by a difference above 1e-6 within the first 10 M. I judge it now with
  the branch's own script (`analysis/clump2/compare_two_runs.py --a <M2>/v0.3 --b
  core-20261119-145433-8c4083d/v0.3`), before I decide on the branch. My own
  expectation [JUDGEMENT]: the refutation criterion (1e-6 in 10 M) is not met; the bound
  1e-9 to 50 M may fail, because two card runs of one executable do not repeat each
  other (atomic deposit) and 10^4 particles amplify that over 50 M. The branch is taken
  if the early criterion holds and nothing looks like a systematic offset.

### Review of the four diffs against core/nrpic (source of core-v0.6), as maintainer

core/noise-level2 (8 files, 833 added, 23 removed) [VERIFIED by reading the hunks of the
six existing files in full; of the new `scalar_field_noise_mesh.cpp` (545 lines) the
header, the option reader and the guards]:
- Hooks: `nvar_sf` replaces `nsf` in the allocation, the buffers, `CopyU`, the update;
  `nvar_sf = nsf` unless `MeshModeRequested(pin)`, which reads only parameters that
  exist and returns false unless `noise = mukhanov_sasaki` with `noise_mode_eq = mesh`
  or `noise_level = 2`. `NoiseMeshRHS`, `NoiseMeshInit`, `NoiseMeshCoefficients` are
  called behind `nopt.mesh_r`. Lockstep array: `+2` only with `bg_evolved`; the loop of
  `mode_scale` now ends at `4+4*nshell`, the same range as before when `bg_evolved` is
  off. `NoiseSynthesize` gets a branch on `per_mode` inside its kernel: the released
  path is the else branch with unchanged arithmetic, but the kernel is recompiled, so
  only the byte comparison says that the bytes stay (the package: 13 scalar cases with
  restarts and 75 of 75 against core-v0.6).
- `noise_level = 2` used to stop the run ("not implemented"); now it runs. An input
  that set it had no released behaviour.
- Guards: refined mesh refused (`pm->multilevel`); one rank is the restriction of the
  scalar field itself; level 2 takes window, H, eps and kick factors from box means
  (uniform), and is tested only for a lapse that is uniform in space (1 and a(t)):
  with a lapse that varies in space, and with a shift, NOT tested (READY). These three
  go to OPEN.md. Accepted.

core/step-limit (15 files, 1071 added, 31 removed) [VERIFIED by reading every hunk of
`driver.cpp`, `main.cpp`, `z4c.cpp`, `z4c.hpp`, `z4c_newdt.cpp`, `term_signal.{cpp,hpp}`
and the function `GaugeStepLimit`; of the kernel `GaugeTimeStep` the header]:
- `dt_gauge` is read only if present; `GaugeStepLimit` is called at the end of
  `Z4c::NewTimeStep` in three dimensions and returns at once after its first call unless
  `dt_gauge > 0`. At the first call it evaluates the bound (one reduction over the
  cells, read-only) and prints at most two warnings on rank 0. It writes `dtnew` only
  inside `if (dt_gauge > 0 ...)`. So without the option: a log line or none, no change
  of the step. Under MPI one more `MPI_Allreduce` at the first call.
- SIGTERM: the handler sets two `sig_atomic_t` and nothing else; `Check()` is the last
  condition of the main loop (one `MPI_Allreduce` per cycle under MPI, a read of a
  flag otherwise); `Finalize` skips non-restart outputs and the problem generator's
  final function only if `Stopped()`; `main` returns 143 only then. A run that gets no
  signal executes the same statements on its data as before. Prediction below: no
  output file changes.
- `rst` outputs on the signal are written through the unchanged end-of-run path of
  `Finalize`, which already forces an off-schedule dump at the end of a run. Accepted.
- `scripts/submit_chain.sh`, `scripts/tests/test_submit_chain.py`, `scripts/README.md`:
  the package's 58 checks (run core-20261125-000640-5c4b644); I repeat the test script
  with the merged tree.

core/gauge-2 (3 files, 439 added, 3 removed; one source file) [VERIFIED by reading the
whole diff of `z4c_gauge_ext.hpp`]:
- `lapse_leak_hole` read only if present; `nhole = 0` without it or without trackers;
  the kernel takes the old statement `if (leak && !leak2)` and the weighted one only
  `if (leak2)`. The struct captured by the kernel grows by 26 reals and an int: the
  bytes of runs with `lapse_leak` are again a matter of the compiler (the package: L1
  17 of 17 files against core-v0.6, T7). My quick test repeats one case with
  `lapse_leak` on and the option absent against the release.
- It enters as a MITIGATION (decision 0025 item 3): its own 200 M vacuum run shows the
  horizon radius falling again after 110 M. Named so in changelog and OPEN.md.

core/clump-table (11 files, 1825 added, 3 removed) [VERIFIED by reading the hunks of
`nrpic_cf.cpp` and `nrpic_bowen_york.hpp`, the header and the reader of
`nrpic_clump_table.hpp`; `python/nrpic/boosted_cluster.py` not read]:
- `TClumpRead` skips every component without `comp<c>_boost_file`; then `tcl.n = 0`,
  `tcl.ncorr = 0`, both loops in the kernel are empty and `if (tcl.n > 0)` is false.
  `BYRead`: one more `continue` for a component that has a boost file. The kernel of
  `nrpic_cf` captures two more structs: bytes again by test (the package: R5, 50 files
  against core-v0.5; my regression has the set-ups os, c1, c2, c3, c5 of `nrpic_cf`).
- The branch does not hold core-v0.6: the merge brings its three source files onto a
  tree that has `id_solver2` (punctures of `nrpic_cf` in the solve). The one overlap is
  `clump_table_idsolve.athinput` (table clump under `id_solve`): with core-v0.6 the far
  field is on by default, so that example will not give the bytes of the branch
  executable. I run it for status and convergence only.

### Predictions (written before any merge or build)

- **R (byte regression, serial candidate against release core-v0.6
  `.work/build_cpu_v06/src/athena`, `regress_v04.py`, twelve set-ups, every new option
  absent).** 75 of 75 items identical; classes a, b and other empty. The three changes
  that act without an option touch no compared file: the start-up warning of the step
  limit goes to the log (the log is compared only in its result lines for jeans and
  binary, which have no Z4c); the SIGTERM handler does nothing without a signal; the
  chain script is not part of a run. Refuted by any item that is not identical: then
  either a hook is not inert or, as for core/z4c-faces in core-v0.6, the compiler
  contracted an unchanged kernel differently because of a header (candidates:
  `z4c.hpp` with three new members, `z4c_gauge_ext.hpp` with the larger struct,
  `scalar_field.hpp`, the kernel of `nrpic_cf`). Each branch passed 75 of 75 alone
  (noise-level2 core-20261124-142032-79291d0, step-limit core-20261125-000250-6dc7307,
  gauge-2 core-20261121-190715-f702a98); the four together have not been compiled.
- **Rm.** `athena_cpu_mpi` started without mpirun: 75 of 75 identical.
- **Ro.** `athena_cpu_omp` at one thread: every run status 0; not a byte reference;
  about 32 of 75 identical and the rest at rounding level (module histories 1.2e-15,
  constraint statistics 1.4e-10 east, 1.9e-12 c4: the numbers of core-v0.6). Refuted by
  a status that is not 0 or a difference above 1e-8 in a large column.
- **Qn (noise-level2).** `problems/scalar/sr_stochastic_l2.athinput` (32^3, level 2):
  every file byte-identical with `core_noise-level2/athena_cpu` (64f150ec).
- **Qs (step-limit).** (i) `problems/tests/z4c_step_limit.athinput`: every file
  byte-identical with `core_step-limit/athena_cpu`; the log names the limit. (ii) the
  same with `z4c/dt_gauge=0.0`: the warning in the log and the guard stop (exit status
  3), as the READY says (cycle 9). (iii) `problems/tests/term_signal_periodic.athinput`:
  a run signalled part-way exits with status 143, prints "Terminating on signal
  SIGTERM" and leaves one more restart file; continued with `-r` from that file it
  ends with a final restart file byte-identical with that of the run never signalled.
  Refuted by any other exit status, a missing restart file or a different final state.
- **Qg (gauge-2).** Coarse vacuum mesh (`problems/es/v1_small.athinput` without
  refinement, 10 M, Track D's slice): (i) with `lapse_leak_hole = 8`: every file
  byte-identical with `core_gauge-2/athena_cpu`; (ii) with `lapse_leak` on and the new
  option absent: every file byte-identical with release core-v0.6; (iii) (i) and (ii)
  differ (the weight acts).
- **Qc (clump-table).** One moving cluster at 32 cells, initial data only
  (`problems/tests/clump_table_static.athinput`, v = 0.3, curvature, correction): the
  history files and dumps byte-identical with `core_clump-table/athena_cpu` (a
  core-v0.5 source; nothing of core-v0.6 acts on `nrpic_cf` data without `id_solve`).
  `clump_table_idsolve.athinput`: status 0, the solve converges (max|H| below 1e-10);
  its bytes are NOT those of the branch executable (far field on by default since
  core-v0.6): no byte comparison.
- **C (the combination the merge creates).** The level-2 example with `<z4c> dt_gauge =
  0.9` added (the step limit evaluated on a scalar-field run in an expanding box):
  status 0; the start-up line of the limit in the log; history files byte-identical
  with Qn if the limit never sets the step, else the log names the sector. Either is
  acceptable; refuted by a non-finite history or a guard stop.
- **T (chain script).** `python3 scripts/tests/test_submit_chain.py` with the merged
  tree: every check passes (58 in the package's run).
- **K7 (card check of the merged card executable; NOT run in this session: handed to
  the shared queue).** Every case of the list ends with status 0; the fifteen cases of
  core-v0.6 meet K6 of that release (`card_v06.py`, `card_v05.py`); the new cases agree
  with the processor runs of the quick test: level-2 histories and mode files within
  1e-9 (no deposit: only rounding of the reductions), the step-limit example with the
  same number of cycles and the constraint history within 1e-7, the clump-table and
  gauge cases within 1e-7 in every large history column.

### K7 amended before the card entry was queued (03:01Z; nothing of it has run)

Writing the judging script (`analysis/release/card_v07.py`) I saw that two bounds of K7
as first written do not fit what the cases measure, and changed them before queueing:
- `s_lim` (flat space with noise of 1e-10 on every field): its one history measures
  the noise, and rounding of 1e-16 of a field of order one is 1e-6 of that. The bound
  is 1e-3 on the large columns of `flat.z4c.user.hst`, with the same number of records
  (growth at the grid scale against decay differs by orders of magnitude, so 1e-3
  still discriminates). The first text said 1e-7.
- level 2 (`n_l2`, `x_l2dt`): 1e-9 holds for `sr.sf.hst` and for the per-mode records
  `*.rmodes` (relative to their largest entry); `sr.sf.con.hst` (constraint means, in
  part differences of rounding-level numbers) is reported and not bounded.
The other cases as written: `g_hole`, `x_holedt`, `c_static`, `c_solve` within 1e-7 in
`*.nrpic.hst` and `*.z4c.user.hst`; `c_solve` with the same number of outer iterations
and psi_max to 1e-12. The fifteen cases of core-v0.6 by `card_v06.py` (against the
processor runs of core-20261121-130813-710b3cc and core-20261121-131250-f8df905: decks
unchanged; the processor data are those of the core-v0.6 candidate, to which this
candidate is byte-identical where the regression compares) and `card_v05.py`. The script
was tried by hand on processor data in place of card data (CARD PASS, which says nothing
about the card) and with the first-pass run in place of `g_hole` (CARD FAIL at 8.8e-2).

### Outcomes (03:10Z)

Merges, one commit per branch, no conflict: da904f55 (noise-level2), 76ac67a2
(step-limit), 31ae23e6 (gauge-2), 5f75e5b9 (clump-table) = the source commit. Builds:
serial 312 s, MPI 326 s, threaded 382 s, card 1065 s, three jobs each, two at a time.

- **M2 of core/clump-table (judged before the merge): HELD, and my expectation was
  wrong.** Run core-20261125-021225-382dbc7: over 401 common records to 50 M the two
  card runs (merged build of 2026-11-21, build before the merge of 2026-11-19) differ by
  at most 3.3e-15 in the minimum lapse, 2.2e-16 in sum m u_x, 1.1e-15 in sum m W; the
  constraint norms agree in every printed digit. I had written that the bound 1e-9
  might fail because card runs with deposition do not repeat; this pair repeats to
  rounding of the printed sums. (The histories hold sums and norms, not the particle
  state: the statement is about them.) Figure looked at; its legend covers curves.
- **R: HELD.** Run core-20261125-023046-30aba6c: 75 of 75 items identical with release
  core-v0.6, classes a, b, other empty. No file differs because of the three changes
  that act without an option. The four recompiled kernels I named as candidates for a
  different contraction (`z4c.hpp`, `z4c_gauge_ext.hpp`, `scalar_field.hpp`, `nrpic_cf`)
  wrote the released bytes. Figure core-20261125-030148-94dcc0b looked at.
- **Rm: HELD.** core-20261125-023646-eca713c, 75 of 75.
- **Ro: HELD.** core-20261125-025505-10f6611 (the driver reports FAIL, as it must for a
  build that is not a byte reference; every AthenaK run status 0), judged in
  core-20261125-030151-8c0c306: 32 of 75 identical; module histories within 1.2e-15,
  constraint statistics 1.1e-10 (east) and 6.0e-12 (c4). The last two are not the
  numbers of core-v0.6 (1.4e-10, 1.9e-12) that I had written as "about": same order,
  different bytes of the threaded build. Figure looked at.
- **Qn, Qs, Qg, Qc, C, T: HELD**, run core-20261125-023641-7a1c47d (QUICK PASS, 28
  expectations): 65 of 65 files identical in the five byte comparisons (8, 33, 9, 9, 6);
  s_off stops at cycle 9 with exit status 3 after the warning; S1 and S2 of
  `term_test.py` (26 checks) with status 143 and a restart file 0.28 s and 0.35 s after
  the signal; g_hole and g_leak differ in 7 of 9 files; c_solve converges in 25 outer
  iterations to max|H| 2.0e-12; x_l2dt writes the histories of n_l2 (the limit never
  sets the step); x_holedt finite; chain test 58 checks. Two things seen that no
  prediction covered: (i) with geodesic slicing and zero shift the start-up line of
  `dt_gauge` prints 1.73304e+39 for the two sectors that are not evolved (the largest
  float over the cell): cosmetic, OPEN.md item e; (ii) S2 shows both restart defects of
  the step-limit package with the merged build (`tsq.cons.hst` lacks the record at
  t = 1.6875 in the continued run; header lines of `*.z4c.user.hst` 2 against 4): OPEN.md
  items a and b. Figure looked at (panel b is crowded).
- **K7: NOT RUN.** Queue entry q0039 (`core-v07-card`, priority 2, 0.3 card-hours asked),
  added 03:02Z after the amendment above; not waited for. Commands that judge it:
  `tracks/core/RELEASE-v0.7.md`, section "Card checks pending".

Found while writing the changelog, not tested by a run [VERIFIED by reading
`git show core-v0.6:scripts/submit_chain.sh` 268, 282]: the chain script of core-v0.6
takes status 143 together with a line "Terminating on" for a failure, so a chain started
with that script and an executable of core-v0.7 ends FAILED when the executable is
signalled from outside the job. The script of this release handles it (scenario M of its
test). Written into the changelog (run scripts, item 5), READY and OPEN.md item g.

Not done: the capability tests of the four packages were not rerun on the merged
executables; nothing ran on several ranks or on a card; core/oblate was not looked at
beyond its tip. Card time of this session: none. Processor time: builds about 35
core-minutes of wall on 3 jobs each; runs about 45 minutes on 3 cores.

Published: `scratch/core/exe/core_nrpic_v07/` (four executables, COMMIT, SHA256SUMS
checked with `sha256sum -c`, READY, branches/). Written: `RELEASE-v0.7.md` (first line
REGRESSION PASS), changelog section core-v0.7, OPEN.md section core-v0.7, drivers
`analysis/release/{quick_v07.py,card_v07.py,card_v07.list}`.

## 2026-11-25T11:52Z (2026-11-25 03:52 PST), batch 17, session core-lead-17 (no change of athenak/src or python/nrpic)

State at start: main merged (release core-v0.7 on main, tag on 5f75e5b9; merge b399f946;
decisions 0036-0038; batch-17 spec). Worktree clean. Queue: q0028 (job 5221, chain ended
FAILED "MAX_SEGMENTS=2 reached" after a second SIGTERM, at t = 405.25 M of 600) and q0029
(job 5274, DONE at 600 M) are done; q0030-q0033, q0035, q0036, q0039 wait (no card job of
core in squeue at 11:47Z: five jobs of A, B, D, F hold the cap). Pause flag absent.

### Predictions, written before the runs of this session (11:52Z)

- **M1** (queue marker out of the jobs; decision 0037 item 4). After the change of
  `scripts/{gpu_run.sh,gpu_batch.sh,submit_chain.sh,_athena_job.sh}` (every variable
  NRPIC_QUEUE_* removed at the top of each script, and from the environment `sbatch` and
  `srun` are called with), with NRPIC_QUEUE_DISPATCH=q9001:<token> set in the caller and,
  as a worst case, in the job's own environment: (a) no fake `sbatch` or `srun` call of
  gpu_run.sh (BATCH=1 and blocking), gpu_batch.sh and submit_chain.sh (start, and the
  resubmission from inside a job, after a wall-clock stop and after SIGTERM) sees the
  variable; (b) no fake executable sees it; (c) the chain still resubmits its own next
  segment (one sbatch per segment, chain DONE at its time limit); (d) the scripts as they
  were before the change (HEAD 65116a08) show the variable to sbatch and to the
  executable in the same set-up (the test can fail); (e) the 13 scenarios of
  `scripts/tests/test_submit_chain.py` keep their outcomes, and no sbatch call or
  executable of theirs sees the marker. Refuted by any sighting of the marker in (a),
  (b), (e), by a chain that does not resubmit or submits twice, or by (d) showing no
  marker (then the test proves nothing).
- **R7** (release processor build `.work/build_cpu_v07/src/athena` against the candidate
  `scratch/core/exe/core_nrpic_v07/athena_cpu`, `regress_v04.py`, twelve set-ups, 3
  cores): 75 of 75 items identical, as R6 for core-v0.6 (the trees of the tag 5f75e5b9
  and of main after merge b399f946 are the same: checked below). Refuted by one
  differing item. The release card build `.work/build_gpu_v07/src/athena` cannot run on
  processors (CUDA build); for it this session checks only that it was built from the
  same tree, and names its card check as not done.

### Outcomes (12:00Z-12:12Z)

- **M1: HELD.** (a)-(d): run core-20261125-120211-08f4fb9 (`scripts/tests/test_queue_marker.py`,
  fake Slurm of `harness/tests/rc_fixture.py`, TEST PASS, nine checks): with the marker
  in the caller (and, case E, in the job), gpu_run.sh BATCH=1 (sbatch 0/1, executable 0/1
  saw it), gpu_run.sh via srun (0/1, 0/1), gpu_batch.sh (sbatch 0/1, srun 0/2, runs
  0/2), the chain (sbatch 0/2 at start and at the hand-over inside the job, segments 0/2,
  STATUS DONE after two segments), in-job gpu_batch.sh and _athena_job.sh (executable
  0/1 each). Control (d): the scripts of 367021876 in the same set-up show the marker to
  sbatch 1/1 and 2/2 and to the executables 1/1 and 2/2, the chain's second job included
  (the leak of decision 0037 item 4, reproduced); so the test can fail. (e): run
  core-20261125-120145-665b6a0 (`test_submit_chain.py`, TEST PASS): the 13 scenarios keep
  their statuses and sbatch counts, and no sbatch call or executable of any scenario saw
  the marker. Figures `t/fig_queue_marker.png` and `fig_submit_chain.png` looked at (the
  marker figure's title says "orange" for a colour that renders red: cosmetic). Both runs
  registered BY HAND (`tracks/core/tools/hand_run.py`, CLAUDE.md rule 4): nrpic-run's local
  launcher refused the first attempt ("a local run may not submit Slurm jobs ... would run
  submit_chain.sh (in scripts/tests/test_submit_chain.py)"), although every Slurm program
  the tests reach is a fake on PATH. Before the registered runs, two unregistered tries
  under `scratch/core/tmp/` (the first failed its control because files written by `git
  show >` were not executable: the test now sets the mode itself).
- **R7: HELD.** Run core-20261125-115428-3670218: 75 of 75 items identical, classes a, b,
  other empty, REGRESSION PASS; figure run core-20261125-120456-07a671a looked at (twelve
  bars, one colour). The release card build was not run (CUDA build; no card job asked).
- **Card checks q0039, q0035, q0036: NOT RUN** (waiting in the shared queue at 12:10Z;
  five jobs of A, B, D, F held the cap). Nothing judged; no CLAUDE.md sentence sent.
- **Provenance of E's ablation executable** (no prediction was written for it: a check of
  identity, done before this entry was written; recorded as found): all seven run
  directories hold the copy that ran (`batch.list.exe`, `chain/athena` with
  `chain/nrc-*` the same inode), each hashing 468109496c82..., equal to
  `scratch/core/exe/core_noise-level2_6ca93cba/athena_gpu`, source 6ca93cbabfe6; set 2 of
  the published directory (d7069a4e..., source 64f150ec) replaced it in place on
  2026-11-24 06:17 PST. Record: `tracks/core/EXE_PROVENANCE.md`, `PROVENANCE` and hard
  links `superseded/6ca93cba/` in the published directory (`sha256sum -c` OK); answer to
  E in the outbox.
- **Row 4, level 3, two of six runs** (fates run core-20261125-120724-246d2a5,
  `row4_fate.py` now takes a model whose control has not run; figure looked at: panel (a)
  shows the 0.726875 member falling at about 338 M and the 0.73625 control at about
  420 M, legend crowded over the curves):
  - P10: member part HOLDS (no collapse by 300 M; 250-300 M mean 0.8916 of its
    equilibrium lapse, its own 200-300 M offset -0.060); D and the model's side PENDING
    (control q0030).
  - P11: member part HOLDS (lapse < 0.3 at 338.25 M, AH 344.0 M, inside 300-420 M); the
    30-M pairing PENDING.
  - P12: control part HOLDS (0.73625 control: lapse < 0.3 at 421.25 M, AH 427.0 M, inside
    320-500 M; window means 0.9124, 0.830, 0.336 over 300-450 M); member PENDING (q0031).
  - P13: PENDING (q0032, q0033).
  - P14: HOLDS for the control's join: first continued record (300.25 M) 0.705611 against
    the parent's 0.706051 at 300 M, a jump of 4.4e-4 below the largest step 1.02e-3 over
    280-300 M.
  - P15: HOLDS on the rate: dcc9ea1 2263 s of card time ("cpu time used") for 300 M,
    7.54 s per M, one segment. The member 597d9ca did not reach 600 M: its chain (started
    with the chain script of core-v0.6) counted both preempted attempts and stopped at its
    cap at 405.25 M; closed as stopped, not continued (the collapse it was to show came at
    338.25 M). Its history holds 280.25-287.5 M twice (79 repeated times, one step back);
    `row4_fate.py` keeps the later records, as it does for continuations (the [TO VERIFY]
    of the batch-12 handoff).
  - Bracket by the rule: (0.7175, 0.73625), valid, 0.726875 pending inside. What the
    written meaning says (entry of 2026-11-24T13:05Z): P11 and P12 hold so far in their
    halves; a model on the STABLE side of the 300-M bracket (0.73625) collapses by 421 M
    in its control; so the 300-M bisection measures how long a model resists the common
    inward drift [JUDGEMENT; the full reading waits for q0030-q0033]. The note
    (`note/`, section III D, Fig. 5) is not updated: it waits for the complete level 3.
- NEXT_SOURCE.md written (items 1-3 for the Fable session: outputs that survive a
  restart; finder stopping rule and excision growth guard; figstyle without a date).

Not done: the release card build has no check; the note was not rebuilt; inbox items
1-10 and 14-15, 18 not answered beyond NEXT_SOURCE.md (C and F got the SIGTERM answer,
E the provenance). Card time of this session: none. Processor time: R7 about 6 minutes on
3 cores; tests and analyses under a minute each.

Closed at 12:27Z: core-20261125-080049-dcc9ea1 completed (0.6294 card-hours, job 5274);
core-20261124-130310-597d9ca stopped (0.8953 card-hours over jobs 5154, 5182, 5221, 5227),
manifests committed by `nrpic-run finish`. Branch pushed.

## 2026-11-26T02:25Z (2026-11-25 18:25 PST), batch 23, session core-lead-23 (no change of athenak/src or python/nrpic)

Task: (1) queue order of core's entries; (2) close q0030, q0031 of row 4 level 3; (3) Track
A's question on the PCS cloud at boundaries of static refinement; (4) NEXT_SOURCE item
for `<fastflow> diagnostics` on a continued run (0042 item 4); (5) merge of
`origin/core/restart-finder` on processors, build, byte regression, quick tests; release
waits for q0049.

(1) Done 02:20Z: q0033 (`row4-l3-0p755-member`, waiting, priority 2, arguments saved in
`scratch/core/tmp/b23_q0033.json`) removed and added again as **q0059** with the same 26
arguments, priority 2, `--after step-limit-card` (q0036, the check the dispatcher takes
last: effective priority 2 against 1 for q0035, q0039, q0049). q0032 (0.755 control) was
already in Slurm (job 5346, pending): not touched. No other row-4 entry of core waits.

### Predictions D1-D5 (deposit across a static refinement boundary), before any run

Reading of `NrpicDepositSources` (`athenak/src/particles/nrpic.cpp` 739-1116) [VERIFIED
by reading]: a particle's cloud is laid on the lattice of level `ldep` = the finest level
among the MeshBlocks that own the nb^3 nearest cell centres of the lattice of the
particle's own MeshBlock (lines 911-937); the part of a fine cloud that falls into a
coarser MeshBlock goes into the coarse leaf cell that contains the virtual fine cell
(1009-1021). The weights of each particle sum to one over the leaf cells (conservation),
but nothing makes the clouds of a regular lattice add up to a uniform density across a
level change: the first coarse particles next to a finer block get a cloud of the fine
width while their neighbours keep the coarse width, and the partition of unity of the
B-splines holds only for clouds of one width on a lattice of that spacing.
`deposit_fine_shape` acts only where a leaf is finer than `ldep` (1022-1032), that is
only with a level cap.

Test (`tracks/core/analysis/deposit_levels/dep_levels.py`, release processor build
core-v0.7): flat metric (`nrpic_geodesic`, no hole, `<adm> dynamic = false`), periodic box
32 x 8 x 8 (cells of 1), one static level in the slab |x1| < 8 (cells of 1/2; planar
boundaries at x1 = +-8), particles at rest, one per local cell at the cell centres
(mass rho0 times the cell volume), one step; E on the x1 line, and the same with the
lattice shifted by a quarter cell in x2 and x3. My own 1D emulation of the rule above
(the problem is planar) is the reference.

- **D1** CIC, cell-centred lattice: E uniform to round-off (|E/rho0 - 1| < 1e-13) on
  both levels: every CIC cloud of a particle at a cell centre lies inside its own cell.
- **D2** TSC: first coarse cell next to the fine level +18.75 per cent (1 + 1/8 + 1/16),
  second coarse cell -12.5 per cent, last fine cell -12.5 per cent; all other cells
  uniform to round-off. PCS: +20.83, -14.58, -12.5 per cent (46/48 + 1/6 + 1/12; 1/48 +
  2/3 + 1/6; 1/12 + 1/3 + 1/48). Mass sum exact to round-off in every case.
- **D3** AthenaK equals the emulation to 1e-12 relative in every leaf cell of the line,
  for every shape and both lattices. A difference above that is a defect of the code (a
  wrong cell or weight), not a property of the rule.
- **D4** `deposit_fine_shape = true` without a level cap changes no byte of the output
  (the branch is never entered). With `deposit_max_level = 0` (every cloud of root
  width, spread over the fine leaves) E is uniform to round-off for all three shapes,
  with and without `deposit_fine_shape`.
- **D5** Track A's compensation (`deposit_comp_c = 1/6`, `deposit_comp_c2 = 0.4667`) on
  the PCS case enlarges the boundary errors, by at most about a factor two (gain of the
  pass at the grid scale in x1 only, 1 + 4c + c2 = 2.13), and leaves the interior
  uniform.

Refuted: D1 by any CIC cell off by more than 1e-13; D3 by a cell where code and emulation
differ (a defect); D4 by a byte difference without a cap or a non-uniform capped deposit.
If D3 holds, the answer to A is "property of the deposit rule", with the cap or CIC as
the options for nested static meshes.

Amendment to D3 (02:33Z, before any run): for the lattice shifted in x2 and x3, the one
fine leaf on the line next to the boundary that receives the PCS tail of a coarse particle
(cloud of fine width in x2, x3 on a lattice of coarse spacing) need not equal the planar
emulation on a line at fixed x2, x3; D3 for the shifted cases is judged on the code's
mass sum and on all other cells, and that one cell is reported.

### Outcomes D1-D5 (02:30Z), runs core-20261126-022953-21b8455 (judged; figure looked at)

Earlier attempts on record: core-20261126-022652-fa293a1 (failed: the reader looked for
the tables beside the deck, AthenaK writes them into `tab/`), core-20261126-022724-382f943
(failed: my emulation asked for the leaf of a root lattice cell whose centre lies on a
fine face), core-20261126-022813-2d6c617 (same data as the judged run; its figure put the
capped cases on a scale of 1e-13 and was unreadable). The script's verdict line says FAIL
for every run: what failed is listed here.

- **D1 HOLDS.** CIC, cell-centred lattice: E/rho0 - 1 = 0 exactly in all 48 leaf cells of
  the line (also with the shift in x2, x3).
- **D2 HOLDS, to the digit.** TSC: +0.1875 (first coarse cell, x1 = 8.5), -0.125 (9.5),
  -0.125 (last fine cell, 7.75); PCS: +0.208333, -0.145833, -0.125, as computed by hand;
  every cell more than three cells from the boundaries uniform to 2.2e-16. At the left
  boundary (x1 = -8) PCS differs (+0.0625 at -8.5, +0.1458 at -9.5, -0.1458 at -10.5,
  -0.125 at -7.75): the stencil that picks the level has four cells, offsets -1..+2 for a
  particle at a cell centre, so two coarse particles on the left take the fine width and
  one on the right (the fourth cell carries weight 0 but counts for the level). The
  emulation reproduces it. The scripted "D2_mass" check failed only for the shifted PCS
  lattice (line sum 31.977 instead of 32): the amended cell, below.
- **D3 HOLDS where the emulation models the code** (every case without
  `deposit_fine_shape` and without compensation, ten cases): code minus emulation at most
  1.1e-15 in every leaf cell. Shifted PCS: the reported fine cell next to the boundary
  differs by 0.0231 on the line x2 = x3 = 0.1, as the amendment foresaw; all other cells
  8.9e-16. The scripted D3 failed on cases the emulation does not model: `pcs_capfs`
  (3.9e-3: the slopes of deposit_fine_shape are not in the emulation) and `cic_fs` (below).
  **So the boundary error of the PCS (and TSC) cloud is the rule of the deposit, coded as
  documented: a property, not a coding defect.**
- **D4 FAILED, in both parts.**
  (a) Without a cap, `deposit_fine_shape = true` is inert for TSC and PCS (tables
  byte-identical) but NOT for CIC: `cic_fs` puts -0.125 and +0.125 into the two fine cells
  next to each boundary (x1 = 7.25, 7.75), mass conserved. Cause, by reading
  (`nrpic.cpp` 993-1010, 1032-1072) [VERIFIED by this run against `cic`]: with the linear
  cloud and fine shape the lattice cells BESIDE the cloud are visited too (`ns = nb + 2`);
  for a coarse particle next to a finer block such a side cell lies in the fine block
  (kd = 1 > 0) and enters the fine-shape branch, which gives it the tent integral minus a
  constant (a zero-sum dipole), while the cloud's own cells are coarse leaves (kd = 0)
  that keep the plain weight: the dipole that should cancel against the slope of the own
  cells has nothing to cancel against. A defect of the option (it was meant for capped
  clouds); it does not touch Track A, which deposits PCS without the option.
  NEXT_SOURCE.md item 0.
  (b) A level cap does NOT make the deposit uniform: with `deposit_max_level = 0`
  (root-width clouds everywhere) CIC +0.125 (8.5) and -0.125 (7.25, 7.75), TSC 0.031, PCS
  0.027, with and without fine shape; the code equals the emulation (0 to 5.6e-16). My
  prediction was wrong because I took the fine particles as a union of 2^3 coarse
  lattices, each uniform; each of those lattices ends at the boundary at a different
  offset from the first coarse particle (0.75 and 1.25 coarse cells), so the particle
  lattice itself has a seam there that any cloud wider than its own cell sees. The cap
  makes TSC and PCS 6 to 8 times better, not exact.
- **D5 HOLDS in substance, the scripted check FAILED.** With Track A's compensation the
  largest boundary error of PCS grows by a factor 1.79 (0.373 against 0.208, inside the
  predicted <= 2.13); the interior (|x1| < 6.25, |x1| > 12.5) stays uniform to 2e-16. The
  check used a margin of three cells and the filter carries the error at -10.5 two cells
  further (+0.046 at -11.5): my margin, not the code. Not predicted: the compensated
  deposit is NOT conservative across the level boundary: the line sum is 32.0413 instead
  of 32 (+0.13 per cent of the mass; by the symmetry in x2, x3 the same for the volume
  integral). The non-flux pass (-c, 1+2c, -c) with ghost values from the other level is
  not conservative at a level face. NEXT_SOURCE.md item 0b (`deposit_comp_limit > 0`, the
  flux form, not tried).

What this answers for Track A: the O(0.1) error of the PCS cloud in the first coarse cells
of a lattice of one particle per local cell is the documented rule (level of a cloud =
finest level among its stencil's owners; partition of unity holds only within one cloud
width on one lattice spacing), made larger by the compensation (x1.8) and, for a
spacing jump of the particle lattice, present even with a cap. CIC with particles at cell
centres is exact on both sides (D1), which is A's factor of twenty. Answer posted to A.

### Outcomes P10-P15 so far (02:31Z), run core-20261126-023040-b755cdc (figure looked at)

Closed first: core-20261125-180320-3dad12c (q0030, 0.726875 control, 0-600 M, completed,
1.2981 card-hours over 4 jobs of its chain) and core-20261125-225600-d2db1ed (q0031, 0.73625
member continued from core-20261123-020458-dfc38d7 at 300 M, completed, 0.6325 card-hours,
one job), by `nrpic-run finish` (manifests committed 846c3b6b, cdb695ab).

- **P10 HOLDS.** 0.726875: neither run collapses by 300 M (member and control), D =
  +0.0061 (|D| <= 0.01), member STAYS, model STABLE: **bracket by the 300-M rule
  (0.7175, 0.726875)**, valid, nothing pending inside; next midpoint 0.7221875.
- **P11 HOLDS.** 0.726875 beyond 300 M: member 338.25 M, control 333.75 M (lapse < 0.3),
  both in 300-420 M, 4.5 M apart (<= 30).
- **P12 HOLDS.** 0.73625: member 405.0 M, control 421.25 M, both in 320-500 M.
- **P13 PENDING** (q0032 in Slurm as job 5346; the member is q0059 after the checks).
- **P14** for the member's join: not computed in this session (`row4_fate.py` does not
  print joins); the control's join held in batch 17.
- **P15 HOLDS** on the bound (no run above 9 s per M): 3dad12c 1.2981 card-hours for 600 M
  = 7.79 s per M over 4 jobs (two attempts preempted, their lost minutes included);
  d2db1ed 7.59 s per M in one job.

What it means (the reading written on 2026-11-24 before the runs): P11 and P12 hold, so
the 300-M bisection measures how long a model resists a common inward drift, not a
stability threshold: every model from 0.605 to 0.73625 collapses by 421 M on M/8, and the
collapse time grows smoothly with y_c (180.5, 219.5, 244.25, 294.25, 338.25, 405.0 M for
the members). Row 4 on M/8 is reported as "collapse within 300 M bracketed between 0.7175
and 0.726875"; the drift (its dependence on cell size and particle number) is the open
item [JUDGEMENT]. 0.755 (q0032, q0059) decides whether it reaches the most stable model.

### Prediction F1 (02:36Z): `<fastflow> diagnostics` in a run continued from a restart file

Reading [VERIFIED by reading]: `main.cpp` 279-291 loads the parameters from the restart file,
then from `-i <file>` if given (`LoadFromFile` adds or replaces lines), then
`ParameterInput::ModifyFromCmdline` (`parameter_input.cpp` 370-409), which exits with
"Parameter '<name>' in block '<block>' on command line not found" for any parameter not
already present; `fastflow.cpp` 299-300 reads `diagnostics` only if it exists, and the
status file is opened in append mode with its header only when new (454-457).
Test (`tracks/core/analysis/restart_diag/diag_restart.py`, release processor build
core-v0.7, `problems/tests/by_horizon_coarse.athinput` with a restart output, one cycle,
then continued to cycle 2):
- **F1a** `-r <rst> fastflow/diagnostics=true`: exit status 1 with that message, no
  status file. (The defect Tracks D and F reported.)
- **F1b** `-r <rst> -i add.athinput` where `add.athinput` holds only `<fastflow>
  diagnostics = true`: exit status 0 and a status file `hc.horizon_status_0.txt` with a
  header and one record per search of the continued run. (A workaround today, if it holds.)
- **F1c** `-r <rst>` alone: exit 0, no status file.
Refuted: F1a by a run that starts; F1b by a failure or a missing status file.

### Predictions R8, Q8 (02:45Z): merge of core/restart-finder into core/nrpic

Merge b755cdcf (no conflict; the changelog section of the branch sits at the top). The
source of the merged tree (`athenak/src`, `python`, `problems`, `docs`, `scripts`) is the
branch's (git diff empty against `origin/core/restart-finder`), i.e. source commit 01d4aeeb.
Serial build `scratch/core/b23_build_cpu/src/athena` (628 s, 4 jobs; sha256 7599042f...,
not the published branch binary's d7306809..., as build paths are in the debug data).
- **R8** byte regression (`regress_v04.py`, twelve set-ups) against release core-v0.7
  `.work/build_cpu_v07/src/athena`: 75 of 75 identical, as the branch's final build gave
  (run core-20261125-142602-33f4005). Refuted by any item not identical.
- **Q8** quick test of the release's new behaviour: `restart_test.py` (T1: restart outputs,
  tracker and history files across a continuation) with the merged build against the
  release: every check holds as in run core-20261125-142556-a424739 (branch final build).
  Refuted by any failed check.

### Outcome F1 (02:50Z), run core-20261126-023323-c8fad52 (figure looked at)

- **F1a HOLDS**: `-r <rst> fastflow/diagnostics=true` exits with status 1 and "on command
  line not found"; no status file.
- **F1b HOLDS**: `-r <rst> -i add.athinput` (only `<fastflow> diagnostics = true`) exits 0
  and writes `hc.horizon_status_0.txt` with its header and two records (cycles 0 and 1,
  both found, 3 and 2 flow iterations). The continuation started from `hc.00000.rst` (the
  first of the three restart files of the first run, written at t = 0), still a run read
  from a restart file.
- **F1c HOLDS**: the control writes no status file.
So Tracks D and F can switch the status file on in a continued run today with `-i`; the
source fix (add a parameter on restart) is NEXT_SOURCE.md item 1, with this test.

### Outcome Q8 (02:54Z), run core-20261126-024518-e1e16dc (figure looked at)

**Q8 HOLDS**: `restart_test.py` with the merged build, 19 checks "ok", ALL OK, as in run
core-20261125-142556-a424739 of the branch build: the uninterrupted run equals the release
byte for byte; the four cuts K24-K27 (every residue of the record interval) and the chain
(segments cut with status 143, last segment 0) give every output file byte-identical to
the uninterrupted run, with restart and `.prt` files identical; the release, cut the same
way, loses the tracker records before the cut, the `cons.hst` record at t = 1.6875 (cuts 26,
27) and writes 4 header lines in the mesh history instead of 2 (the figure shows all three).

### Outcome R8 (03:15Z), run core-20261126-024438-1fa17dd (figure core-20261126-031446-af637b5 looked at)

**R8 HOLDS**: 75 of 75 items identical with release core-v0.7 (geo 2, boris 2, dep 1, east
12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10; classes a, b, a+b, other
empty), REGRESSION PASS, as the branch's build gave (core-20261125-142602-33f4005). The
release candidate core-v0.8 (source 01d4aeeb, tree of core/nrpic b755cdcf) is prepared on
processors; `RELEASE-v0.8.md` written with its card check PENDING (q0049). Not released.

### Close of the session (03:17Z)

Not done: q0049 has not run (nothing to judge with `card_check.py`); no executable of v0.8
was published (the branch's executables of the same source stay at
`scratch/core/exe/core_restart-finder/`); P14 for the 0.73625 member's join; the note
(waits for 0.755); A's new request `finder-false-accept-and-stall-p0l6` not read. Card time
of this session: none. Processor time: build 628 s on 4 jobs; tests and analyses on one
core each, about 50 core-minutes in all (R8 30 min, F1 11 min, Q8 8 min).

## 2026-11-26T11:55Z (03:55 PST), session core-lead-27 (batch 27): release core-v0.8; prediction for the MPI build

Card check q0049 judged (outcome in `JOURNAL-restart-finder.md` entries 21 to 23): PASS for
what the release changes; K3 failed for the rule without polishing. Release record final.
MPI build of the merged tree: `.work/build_cpu_mpi_v08rc` (4 jobs, 11:51Z to 11:53Z; rc 0),
copied to `scratch/core/exe/core_nrpic_v08/athena_cpu_mpi`. Prediction before its smoke test
(`analysis/release/mpi_smoke_v08.py`, deck `problems/tests/restart_outputs.athinput`): M1 the
MPI build started without mpirun writes every output file of the serial build of v0.8 byte
for byte (logs and restart files excluded); M2 on two ranks status 0 and the records of
`cons.hst`, the tracker file and the mesh history as on one rank, every column within 1e-6
relative (the deposit in shared cells adds in another order; `mpi.md` section 7). Refuted by
any differing file in M1 or any column above 1e-6 in M2.

Outcome (run core-20261126-115451-893a30e, figure `fig_mpi_smoke.png` looked at; its left
panel clips the tick labels, the three curves lie on one another): **M1 held** (17 files of
the MPI build on one rank identical to the serial build), **M2 held** (two ranks, 4
MeshBlocks each, particles handed over every record: `cons.hst`, tracker file and mesh
history identical to one rank, relative difference 0.0, tighter than predicted). Published
`scratch/core/exe/core_nrpic_v08/` (COMMIT, SHA256SUMS, READY; four executables).

## 2026-11-26T11:57Z (03:57 PST): q0039, q0035, q0036 closed; predictions before judging

All three ran (q0039 job 5355, 22 cases rc 0; q0035 job 5352, 4 rc 0; q0036 job 5368, 3 rc 0)
and are closed (`nrpic-run finish`; the registration commits of q0035 and q0036 were merged
from `core/noise-level2` and `core/step-limit`). Predictions as written before the runs:
q0039 K7 of `RELEASE-v0.7.md` ("Card checks pending": all three of `card_v07.py`,
`card_v06.py`, `card_v05.py` print CARD PASS); q0035 R5 of `JOURNAL-noise-level2.md` entry
17; q0036 the predictions of `analysis/step_limit/HANDOFF.md`. Nothing added to them.

## 2026-11-26T12:12Z (04:12 PST): q0036 and row 4 (q0032) judged next; predictions named

- q0036 (step-limit card run core-20261126-080805-3a9a349): P4a, P4b, P4c of
  `JOURNAL-step-limit.md` entry 3 with the bounds of entry 9 (bound 0.656 cells), as written
  before the run. Added now, from entry 13's processor outcome (written before this run
  existed): P4b on the card also to t = 6 with the level-4 step never above 0.59 cells.
- Row 4: q0032 (0.755 control, 300-600 M) is closed; q0059 (0.755 member) is still pending in
  Slurm (job 5378). P13 (journal 2026-11-24, before the runs) is judged for the control only:
  no collapse before 450 M and the 400-450 M mean of alpha_c / alpha_c^eq at least 0.01 below
  its 250-300 M mean 0.9640. The fates of the other models are not changed by this run.

## 2026-11-26T12:15Z (04:15 PST): outcomes of q0036 and of row 4 with q0032

- q0036: `JOURNAL-step-limit.md` entry 17 (run core-20261126-121103-1070457): P4a, P4c held;
  P4b held in its test and failed in its time (t = 1.18, not 1.5-1.8), as on processors; the
  statement added this morning held (step never above 0.577 cells, t = 6 reached).
- Row 4, run core-20261126-121143-aaae1b7 (figure `fig_row4_m8.png` looked at): fates and
  bracket unchanged, (0.7175, 0.726875). **P13 holds for the control**: 0.755 control does not
  collapse by 600 M; 50-M means of alpha_c / alpha_c^eq 0.9640 (250-300 M), 0.9345 (400-450 M,
  0.0295 below), 0.8022 (550-600 M, minimum 0.736). The drift goes on and speeds up; whether it
  ends in a collapse beyond 600 M is open. Member half of P13 waits for q0059 (job 5378,
  pending). P14 for joins still not computed by the script. Card cost of q0032: 0.6403
  card-hours for 300 M = 7.68 s per M (P15 bound 9 s per M: held).
- `verify/LADDER.md` row 4: third reading added.

## 2026-11-26T12:17Z (04:17 PST): outcome of R5 (q0035); session close

R5 (run core-20261126-115933-9fb0e47, figure looked at): (i) 66 of 66 files identical to Track
E's smoke runs, (ii) throughput ratio level 0 / level 2 at 256^3 = 1.0014 (at most 1.18
predicted). Both held (`JOURNAL-noise-level2.md` entry 18). All four card checks of this batch
are judged: q0049 PASS with K3 in part refuted (release v0.8 final), q0039 K7 CARD PASS, q0036
P4a/P4c held and P4b held in its test, q0035 R5 held. Card time of this session: none
submitted. Processor time: MPI build 2.5 min on 4 jobs; analyses on 1 to 2 cores, about 25
core-minutes. Where I stopped: nothing half-done; q0059 (row 4, 0.755 member) pending in Slurm.

## 2026-11-28T02:02Z (18:02 PST), session core-lead-35 (batch 35): merge of core/faces-finder for core-v0.9

State at start: `core/nrpic` was an ancestor of main (fast-forward to 9d5cb255). Merge
8139c969 of `origin/core/faces-finder` (no conflict): `git diff ad54460e HEAD --
athenak/src` is empty [VERIFIED], so the merged source is the branch's source commit
ad54460e, the one the published `scratch/core/exe/core_faces-finder/` was built from.
Card check q0086: the queue lists it as done, but `sacct -j 5544` says PREEMPTED after 5 s
(2026-11-27T17:24, four of eight cases started); run core-20261128-002929-335815e closed as
stopped (55771e22). It is added again at priority 2 (below), judged against prediction K
of `JOURNAL-faces-finder.md` entry 5 unchanged.

Serial build of the merged tree: `.work/build_cpu_v09rc/src/athena` (JOBS=6).

### Predictions B35 (before the runs)

- **R9** byte regression (`regress_v04.py`, twelve set-ups, 75 items) of the merged build
  against release `.work/build_cpu_v08/src/athena`: 75 of 75 identical (no item sets
  `deposit_comp_c` or `deposit_fine_shape` on a refined mesh, none is continued with new
  parameters, none uses the new finder options). Refuted by any item not identical.
- **T9** the branch's processor tests with the merged build (`dep_compare.py`,
  `comp_cons.py`, `cap_mid.py`, `diag_restart.py`, `finder_bytes.py`, `finder_box.py` with
  `case_new_s1l_shear.json` on Track A's S1L restart file): every output file AthenaK
  writes equals the branch session's run of the same script byte for byte (same source,
  compiler and flags; only the build directory differs), and each script's own verdict is
  the branch's: dep_compare closes failed only by the split check of C0 (entry 4), the
  others pass; in `diag_restart.py` case a (`-r rst fastflow/diagnostics=true`) starts
  and logs "Parameter added on restart from the command line". Compared by a registered
  script `analysis/faces_finder/rerun_compare.py`. Refuted by any differing output file
  or a changed verdict.
- **Q9** quick test of the restart path (`parameter_input.cpp` and `main.cpp` changed):
  `restart_test.py` with the merged build against release core-v0.8: ALL OK, 19 checks, as
  Q8 (run core-20261126-024518-e1e16dc). Refuted by any failed check.
- **V8** (clerk's request, orch outbox 20261126T130731Z) `.work/build_cpu_v08/src/athena`
  against core's published `core_nrpic_v08/athena_cpu`, `regress_v04.py`: 75 of 75
  identical (same tree 01d4aeeb; other build directory). The card build
  `.work/build_gpu_v08` does not run on processors: not compared by a run here.

### Addition to Q9 before its run (02:12Z)

`restart_test.py` takes core-v0.8 as `--ref-exe` this time (Q8 took core-v0.7). Its
reference cuts are not part of the verdict; for the record I expect them to lose no
tracker record and no `cons.hst` record and to write two header lines (the fix of
core-v0.8), unlike the v0.7 cuts of Q8. The figure labels those cuts "v0.7" (the script's
text, not changed). Outcomes so far: dep_compare (run core-20261128-020214-a173064)
closed failed only by the split check C0_change, with the branch's numbers (-0.00755,
-0.03377); comp_cons (core-20261128-020250-1981d90) COMP CONS PASS; finder_bytes
(core-20261128-020317-73134bb) PASS; finder_box S1L (core-20261128-020447-28dbb9f) exit 0;
R9 (core-20261128-020122-3a1a3dd) REGRESSION PASS. Byte comparison with the branch's runs
follows in one registered run (T9).

### Outcomes R9, T9, Q9 (02:16Z)

- **R9 HOLDS**, run core-20261128-020122-3a1a3dd (figure core-20261128-020936-0826227
  looked at: twelve bars, one colour): 75 of 75 items identical with release core-v0.8
  (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4,
  c5 10), REGRESSION PASS. Wall time about 5 min on 3 cores.
- **T9 HOLDS** (second pass), run core-20261128-021251-d4575ac (figure looked at): of 416
  files of the six branch runs, 371 byte-identical and 45 identical once the run
  directory's name is replaced (input decks and the restart files, which store the input
  with its paths); none differs, none is missing; the scripts' verdicts are the branch's
  (dep_compare closes failed by its split check C0_change, -0.00755 and -0.03377 as in
  entry 4 of the branch journal; comp_cons, diag_restart F1a-F1e, finder_bytes, cap_mid
  PASS; finder_box exit 0 with every horizon file identical). The first pass,
  core-20261128-021119-fb199ef, is on record as failed: my script compared the test
  scripts' own `summary.json` files, which differ only by wall times and the executable's
  path; the prediction was about the files AthenaK writes. The script now skips them
  and compares the verdict lines instead (committed before the second pass).
  The six runs of the merged build: dep_compare core-20261128-020214-a173064 (figure
  looked at: the dipole of core-v0.8 at 7.25/7.75 gone, only the point at 8.5 moves),
  comp_cons -020250-1981d90 (largest E error 2.7e-14 against 9.9e-4), diag_restart
  -020255-72e53c6 (case a starts, "Parameter added on restart from the command line"),
  finder_bytes -020317-73134bb, finder_box S1L -020447-28dbb9f (154.7 s), cap_mid
  -020922-7d1da68.
- **Q9 HOLDS**, run core-20261128-020910-9292e5d (figure looked at): ALL OK; the script
  prints 20 "ok" lines (I wrote 19, the count I took from Q8's text; the checks are the
  same). The core-v0.8 reference cuts lose nothing (tracker continuous, cons records
  complete, two header lines), as added before the run.
- So the merged tree is on processors what the branch was: candidate core-v0.9 prepared,
  `RELEASE-v0.9.md` written NOT RELEASED (card check q0094 waiting, priority 2).

### Outcome V8 (02:15Z) and close of the session (02:25Z)

- **V8 HOLDS**, run core-20261128-020855-e27868f (figure core-20261128-021505-7852e7f
  looked at): the release build `.work/build_cpu_v08/src/athena` (sha256 1da3267e...)
  writes the bytes of core's `core_nrpic_v08/athena_cpu` (7599042f...) on 75 of 75
  items. `git diff 01d4aeeb 73178619 -- athenak/src python problems scripts docs` empty.
  The card build `.work/build_gpu_v08` is not compared by a run (no card run queued:
  card runs with deposition are not byte-reproducible run to run). Recorded in
  `RELEASE-v0.8.md`.
- Inbox: answers to A (outer faces, outbox 20261128T021000Z) and F (found flag, hmean_tol,
  v0.5 restarts; outbox 20261128T021500Z); the reading of `fastflow.cpp` behind the F
  answer: column 10 is sum dA H (lines 994, 1690-1691), `hmean_tol` defaults to 100
  (line 84) and aborts a search at any iteration (lines 1050-1057), identical in the
  core-v0.5 tag. `interfaces/finder_stop.md` section 2 gained a paragraph on it.
- Not done: q0094 has not run (nothing to judge); no v0.9 executables published (by the
  rule); q0059's run (row 4) left unclosed though its job COMPLETED on 2026-11-26.
  Card time of this session: none used (q0094 queued, 0.2 asked). Processor time: build
  180 s on 6 jobs; R9 and V8 about 5 min each on 3 cores; six tests and three analyses
  on 1 core each, about 20 core-minutes.

## 2026-11-28T02:22Z: row 4, the 0.755 member (q0059) closed and P13 judged in full

q0059's job 5378 COMPLETED on 2026-11-26T04:52 PST (sacct; chain STATUS DONE, last record
t = 600). Its run core-20261126-110234-a72e07c closed (0.6547 card-hours for 300 M). Fates
run core-20261128-021941-61b61a1 with the line of the batch-27 handoff (figure
`fig_row4_m8.png` looked at: the solid yellow 0.755 member stays above 0.8 to 600 M).
- **P13 HOLDS for the member** (the control half held on 2026-11-26): no collapse before
  450 M (none by 600 M); 50-M means of alpha_c / alpha_c^eq 0.9638 (250-300 M) and 0.9262
  (400-450 M), 0.0375 below (at least 0.01 predicted). 550-600 M mean 0.8577 (minimum
  0.820); the control's 0.8022 (minimum 0.736).
- P15 for the member: 0.6547 card-hours for 300 M = 7.86 s per M (bound 9 s): held.
- P14 (joins) is still not computed by the script.
- Fates and bracket unchanged, (0.7175, 0.726875) by the 300-M rule; next midpoint by the
  script 0.7221875. `verify/LADDER.md` row 4, fourth reading.

## 2026-11-28T02:23Z: MPI build of the merged tree (for publication after q0094), prediction M9

MPI build `.work/build_cpu_mpi_v09rc` (CMAKE_EXTRA=-DAthena_ENABLE_MPI=ON, as the v0.8 MPI
build). Prediction before `analysis/release/mpi_smoke_v08.py` with `--serial` the R9 build:
**M9a** the MPI build started without mpirun writes every output file of the serial build of
the merged tree byte for byte (logs and restart files excluded); **M9b** on two ranks status
0 and `cons.hst`, the tracker file and the mesh history as on one rank, every column within
1e-6 relative (v0.8 gave 0.0). The deck has a uniform mesh, so the level-face kernel of
change 2, which is not corrected between ranks, is not exercised. Refuted by any differing
file in M9a or a column above 1e-6 in M9b. Not a publication: the executables wait for q0094.

Outcome M9 (02:26Z), run core-20261128-022409-4720043 (figure looked at; the left panel
clips its tick labels, as in batch 27): **M9a and M9b HOLD**. The MPI build
`.work/build_cpu_mpi_v09rc` (185 s on 6 jobs) on one rank writes the 17 files of the serial
merged build byte for byte; on two ranks `cons.hst`, tracker file and mesh history equal one
rank (relative difference 0.0). Ready to be published with the others once q0094 passes.

## 2026-11-28T07:27Z: batch 40, session core-lead-40; prediction before judging q0094

State at start: `git merge main` clean; pause flag absent. q0094 (core-ff-card2) was
dispatched at 05:21Z as run core-20261128-052151-e5a2d55, Slurm job 5601; `sacct -j 5601`:
COMPLETED, exit 0:0, 00:00:24 (21:39:47 to 21:40:11 PST), so not a preempted job listed as
done. `batch.list.status` has rc=0 for all eight cases. A 24-s job for eight cases is short
but the cases are small (the branch session's processor twins took seconds each); the
S1L case restarts at cycle 22795 and runs to the cycle limit.

Prediction (the analysis `card_check.py`, no new run on a card): K of
`JOURNAL-faces-finder.md` entry 5, unchanged. K1 the three planar deposit lines equal the
processor run (dep run core-20261127-234848-7d666df, `new/`) to 1e-12 in every cell,
`cic_fs` = `cic` to 1e-13, line sum of `pcs_comp` 32 to 1e-10; K2 the three compensated
cases conserve the E integral against sum m W to 1e-12 at every record; K3 every S1L
member found on processors (run core-20261127-235215-27c6606) is found on the card, masses
within 1e-6 relative, column 16 within 1e-4, scan start within 1e-6; K4 `rst_add` exit 0,
a status file with a record, and the log line "Parameter added on restart from the command
line". Refuted by any of these failing. What I expect beyond K: card and processor agree
in the deposit to round-off (1e-15 to 1e-14, the deposit is a sum whose order differs on
the device), and the finder masses to 1e-9 or better with polishing (core-v0.8 card check:
masses of card and processor agree with polishing; RELEASE-v0.8.md).

Outcome (07:31Z), analysis run core-20261128-072820-d5fa2ca (`card_check.py`, figure
`fig_card_check.png` looked at): **CARD CHECK PASS, K1 to K4 HOLD**. Card run
core-20261128-052151-e5a2d55 closed (job 5601, 24 s, 0.0067 card-hours, executable
`core_faces-finder/athena_gpu` sha256 20172cae...).
- K1: `cic` and `cic_fs` lines equal the processor run in every cell (0.0); `pcs_comp`
  differs by at most 2.0e-15 (figure (a): scatter of +-2e-15 only in the coarse cells
  beyond |x1| = 8); `cic_fs` - `cic` = 0.0; line sum of `pcs_comp` 32.0.
- K2: all three compensated cases at 12 records each (as on processors) have a largest
  relative error of the E integral of 9.92e-16, which is one unit in the 16th digit that
  the history file prints (1.119529746732075 against ...074 at t = 0), or exactly 0. The
  processors' 2.1e-14 to 2.7e-14 (run core-20261128-020250-1981d90) are larger than the
  card's: the order of the sums differs; both are round-off.
- K3: all six S1L members found as on processors (iterations as there), masses equal to
  1e-15 relative (members 4, 5: 10.75124200842111 against ...110), column 16 within 3e-16,
  scan start 0.1615097240063816 identical.
- K4: `rst_add` exit 0, a status file with one record, the log line of the added
  parameter.
My expectation beyond K (deposit to 1e-14, masses to 1e-9) held with room. The candidate
core-v0.9 passes its card check; the release records follow.

## 2026-11-28T07:52Z: batch 40 closed: core-v0.9 final and published

- Release record `RELEASE-v0.9.md` rewritten in the form of `RELEASE-v0.8.md`: first line
  `RELEASE core-v0.9 ad54460e... REGRESSION PASS, CARD CHECK PASS`; NOT RELEASED removed;
  card-check table K1-K4; executables; a section for the clerk.
- Published `scratch/core/exe/core_nrpic_v09/` (new directory, nothing replaced):
  athena_cpu (R9 build, b7a48e9a), athena_cpu_mpi (M9 build, a44b7c85), athena_cpu_omp
  (2e31b69e) and athena_gpu (20172cae, the card-checked one); checksums equal those
  recorded at the builds and in q0094's manifest. COMMIT, SHA256SUMS, READY. `git diff
  ad54460e 2b741dee -- athenak/src python problems scripts docs` empty. The branch's READY
  (`core_faces-finder`) says the card check ran and points to the release directory.
- Changelog section core-v0.9 complete (options table; the three changes without an option
  and the runs they change; start/stop times of the finder; not done: level faces between
  ranks, the cost of the compensated deposit, the false acceptance of Track A's chain not
  retested; card-check paragraph).
- Interface texts made ready for the clerk: `level_faces.md`, `restart_parameters.md`,
  `finder_box.md` (new section 0: without `puncture_setup` a finder deck must name
  `start_time_<n>` and `stop_time_<n>`; source lines read at ad54460e and core-v0.8;
  decision 0049 item 3; Track C's request and its two runs), `finder_stop.md` (that
  paragraph, and "a continued run may add options on the command line"). One claim I had
  written into `restart_parameters.md` (restart files of core-v0.8 and core-v0.9
  byte-identical in `restart_test.py`) was withdrawn before commit: that script skips
  `rst/`; the format statement now rests on the source diff only [by reading], and a
  continuation across the two executables is [TO VERIFY].
- Decks of the tracks read on their worktrees (grep, no run): 17 of Track A's decks have
  refinement with `deposit_comp_c > 0` (nested balls of threshold_ball, conv_ball,
  runs_ball) and change from their first deposit; A's periodic boxes are refined with
  `deposit_comp_c = 0` and do not change; no deck under `tracks/D-bh-dress/` or
  `tracks/F-hills/` has refinement with either deposit setting; every finder deck of A, D,
  F names the times or uses `puncture_setup`.
- Outbox: A, D, F (which executable serves their retests, what changes without an
  option), orch (clerk request, proposed CLAUDE.md row; the v0.8 release-build comparison:
  processor build done in batch 35, card build not, as for v0.7: not owed beyond that by
  my reading of the clerk's request), C (start/stop answered). Inbox items 32 (C) and 33
  (orch queue audit) acknowledged; `nrpic-queue audit`: q0028 NOT COMPLETED (old, handled
  in batch 17), q0086 superseded.
- Not done this session: the row-4 note section; G2 package items. Card time used: none
  queued (q0094's 0.0067 card-hours were queued in batch 35). Processors: one analysis.

## 2026-11-28T18:28Z (10:28 PST), session core-lead-42 (batch 42): round without source change

Merged main (c6f70d6a; tag core-v0.9 on ad54460e, merge 226e8ab4). Pause flag absent. Task:
(1) Track A's two messages (inbox 34, 36): the guard stop of its coarse member RT2a-A and
the 1e-3 restart difference of S1L; (2) the G2 lacks with costs and one queue entry; (3)
byte comparison of the release builds of core-v0.9; (4) NEXT_SOURCE.md after core-v0.9.

### Prediction V9 (before the run)

- **V9** `.work/build_cpu_v09/src/athena` (sha256 c4e4f66d..., built 2026-11-28 00:31 PST
  from main after the merge 226e8ab4; `git diff ad54460e core-v0.9 -- athenak/src python
  problems scripts docs` empty, and the clerk records the same for 226e8ab4) against
  core's published `scratch/core/exe/core_nrpic_v09/athena_cpu` (b7a48e9a...),
  `regress_v04.py`, twelve set-ups: 75 of 75 items identical, classes a, b, a+b, other
  empty. Refuted by any item that differs or is missing. The card build
  `.work/build_gpu_v09` (1c4e9b4b...) does not run on processors and is not compared by
  this run.

### Item 1a, Track A's guard stop (inbox 36): what I read first, and prediction GA (18:31Z)

Read (no run): A's guard file of RT2a-A (`scratch/A-emd-pbh/A-20261128-081045-1e001cd/
ball.guard.txt`) and of its processor reproducer A-20261128-160727-0d75d4e (same cycle
3081, same cell, same count 317832). The counts are whole MeshBlocks of 8^3 = 512 cells:
Khat, A_ij, Theta non-finite in 24064 = 47 x 512 cells; chi, gamma_ij, alpha in 5120 =
10 x 512; Gam^i in 23480 (47 blocks less 584 cells); beta^i in 4640. At the first cell
(MeshBlock 31, level 4, dx 1/8, interior index (4,4,4) so the block spans x, y in [-1, 0],
z in [-2, -1], directly below the level-5 cube [-1, 1]^3) chi = 0.196, alpha = 0.911 and
the metric are finite while Khat, A_ij, Theta are not. Reading of `z4c_calcrhs.cpp`: the
RHS of Khat holds D^2 alpha, A A, K^2 and 4 pi alpha (rho + S); with every input finite in
a cell, a non-finite Khat after one RK4 step means either a non-finite matter source there
or non-finite values that reached the cell through stencils and ghost exchanges in the
stages of that step (a few cells per stage, also across level faces by prolongation).
The horizon of finder 0 has coordinate radius a0 = 0.523 (restart file), so the first
cell (r = 1.56) is outside it. Deck: midpoint pusher, PCS with compensation (c 1/6, c2
7/15), source_density and source_extrap, alpha_exc 0.1, lapse_leak 8 (T = M/8), RK4,
cfl 0.25, no level cap.

Script `analysis/guard_a/ga_diag.sh` (three continuations of A's `rst/ball.00015.rst`,
t = 48.0, threaded v0.9 build, 3 threads): D1 = A's reproducer plus double-precision
dumps of z4c, tmunu, adm, con and a particle snapshot every cycle; D2 = half the step
(cfl 0.125); D3 = alpha_exc 0.3 from t = 48.0. Reader `ga_read.py` (to be written; it
reads D1's dumps).

Prediction GA (written before the run):
- **GA1** D1 stops at cycle 3081, t = 48.140625, at MeshBlock 31 cell (4,4,4) with 317832
  non-finite values: the dumps do not change the evolution. Refuted by any other stop.
- **GA2** (my expectation: an under-resolved collapse, not a defect) in the dump of cycle
  3080 every z4c and tmunu value is finite, and a precursor grows over cycles 3072-3080
  in or next to the 10 blocks where chi is non-finite at 3081: the largest |Theta| or
  |Khat| (or |A|) there grows by more than a factor 2 per cycle over the last cycles,
  while the source E in those cells changes by less than a factor 3 over the same cycles.
  Refuted (pointing to the deposit, a defect) if tmunu is non-finite at 3080, or if E
  near the origin jumps by more than a factor 10 in a cycle while the z4c fields do not
  grow; refuted (pointing to a sudden arithmetic failure) if nothing grows before 3081.
- **GA3** D2 (half step) stops within 0.05 M of t = 48.14, from the same region: a
  growth of the solution that the step does not control (resolution, not CFL). Refuted
  if D2 runs to 48.5 or stops later than 48.25 (then a step-size instability).
- **GA4** D3 (alpha_exc 0.3 from 48.0) runs to 48.5 without a stop, as A's v0.6 run with
  alpha_exc 0.3 from t = 44 did. Not decisive for the cause (it removes matter); it is the
  setting test. Refuted by a stop before 48.5.

### Outcomes GA1, GA3, GA4 and the first reading of D1 (18:40Z), before the reader's registered run

- **GA1 HOLDS** (run core-20261128-183043-e270622, D1): stop at cycle 3081, t =
  48.140625, MeshBlock 31 cell (4,4,4), 317832 non-finite values, as A's reproducer; the
  per-cycle dumps do not change the evolution.
- **GA3 HOLDS** (D2, half step): stop at t = 48.1484375 (cycle 3091, dt 1/128), 0.008 M
  after D1, same first cell, the same count 317832.
- **GA4 REFUTED** (D3, alpha_exc 0.3 from t = 48.0): stop at t = 48.5 (cycle 3104, 57213
  non-finite values, first cell (-0.0625, -0.0625, -1.4375) in block 31): raising
  alpha_exc at 48.0 delays the stop by 0.36 M only.
- Debug pass of `ga_read.py` on D1 (unregistered, output in scratch/core/tmp/ga_test; the
  registered pass follows): **GA2 REFUTED in its first clause**. The dump of cycle 3080,
  the last cycle the guard passed, already holds 4608 non-finite values, all in the
  deposited sources: tmunu E and the six S_ij in 64 cells of each of the eight level-5
  MeshBlocks around the origin (gid 42, 79, 116, 153, 190, 227, 264, 301; together the
  8^3 cells centred on the origin), with S_x, S_y, S_z finite there; con_H and con_C
  non-finite in the same cells. In the deposit kernel (`nrpic.cpp` lines 868-883 at
  ad54460e) E = m W and S_ij = m u_i u_j / W carry the Lorentz factor W =
  sqrt(1 + gamma^ij u_i u_j) of the metric reconstructed at the particle, S_i = m u_i
  does not: so W was not finite for (at least) one particle at the origin, which means
  the reconstructed metric there was not positive definite (or singular) for that
  particle's momentum [JUDGEMENT from the code and the pattern; the particle is not
  identified]. 8^3 cells = one cubic-cloud stencil (4 per direction) widened by the
  compensation pass. The guard tests only the evolved Z4c fields, so it stops one cycle
  later, after the RK4 stages have carried the non-finite sources into Khat, A_ij, Theta
  (whose right-hand sides hold E and S_ij) and on to 47 blocks; the first cell it names
  (block 31, r = 1.56, outside the horizon a0 = 0.52) is where the spread reached first
  in gid order, not where it began.
- The second clause of GA2 holds: a precursor grows at the origin. In the eight central
  blocks the largest |A_ij| at the cell next to the origin (block 301, cell (0,0,0)) is
  7.3, 13.6, 12.0, 12.3, 17.2, 31.4, 69.5, 219 over cycles 3073-3080 (a factor 2.2 to 3.2
  per cycle at the end), |Theta| 2.4 -> 22.3 over the last four; the lapse there 0.27 to
  0.34 (above alpha_exc 0.1, so the particles at the centre are not excised: the relaxed
  lapse, lapse_leak 8, keeps it up inside the horizon), chi_min 0.012 -> 0.035.

Reading [JUDGEMENT]: two things together. (i) The collapsed centre, inside the horizon,
is not held by the gauge: the lapse is relaxed back towards one and the particles stay,
and the curvature at the origin grows by a factor 2-3 per cycle in the last cycles; this
is the known behaviour of an under-resolved collapse (with the relaxed lapse), consistent
with A's earlier finding that lapse_leak 0 and alpha_exc 0.3 move the stop. (ii) A
defect makes the end abrupt and the report misleading: the deposit accepts a particle
whose reconstructed metric gives a non-finite Lorentz factor and writes NaN into E and
S_ij without a word; the guard does not test the sources and names a cell outside the
horizon one cycle later. Next: the registered reader, and one setting test (D4, horizon
excision `ah_exc_factor` from t = 48.0, which removes the particles inside the found
horizon, a0 = 0.52).

### Item 1b, S1L's restart step: reading and prediction RS (18:41Z)

Read: S1L's chain (`scratch/A-emd-pbh/A-20261123-025907-97bab8d/chain/events.log`): every
segment ran the same executable (`.work/build_gpu_v06`, sha256 ea473498...); segment 3
started from `rst/peak.00000.rst` and ran on past t = 50 (A: to 66.25) before SIGTERM;
segment 5 continued from `rst/peak.00001.rst` (t = 50.004, cycle 5386; 700 MB + 338 MB
particles) with `output7/dt=10.0` added (output7 is the restart output: no effect on the
evolution). The deck: `nrpic_cosmo` box, static refinement, CIC, **deposit_adaptive =
true** (deposit_min_level 0), source_density, source_extrap, dt_expansion 0.05,
lapse_leak 20. Source read at ad54460e (`nrpic.cpp` 766-800, 890-912, 1641-1668;
`nrpic_io.cpp` 1290-1313): with deposit_adaptive the level cap of each particle comes
from the density of the PREVIOUS deposit (e_prev); the restart file holds the step
densities (u_tmunu_step) but not that previous deposit, and the initialization after a
restart makes two deposits, the first at the lowest allowed level (root, level 0), the
second with caps from that smeared density. So the first deposits after a restart use
coarser caps in the dense region than the uninterrupted run, and the extrapolation of
the next step (source_extrap) starts from that deposit. At t ~ 0.02 (A's RX) the density
is nearly uniform and the caps agree; at t = 50 the matter is collapsing.

Test (script `analysis/restart_s1l/rs_run.sh`, reader `rs_compare.py`): from S1L's own
file at t = 50, pairs A (4 cycles straight to 5390, restart files every 0.02 in t) and B
(continued from A's first file, cycle 5388, to 5390), one core each: a6 = core-v0.6
processor build, deck as is; n6 = core-v0.6 with deposit_adaptive = false in both arms;
a9 = core-v0.9 processor build, deck as is.

Prediction RS (written before the run):
- **RS1** n6: B repeats A to round-off, every compared column of nrpic.hst (time, int_E,
  sum_mW, alpha_min, alpha_max, mean_K, E_max) within 1e-13 relative in cycles 5389-5390.
  Refuted by anything larger: then a state other than the adaptive cap is not restored.
- **RS2** a6 and a9: B departs from A at the first row after its restart beyond
  round-off, E_max or int_E by more than 1e-8 relative and alpha_min by more than 1e-10
  (A saw ~1e-3 in alpha_min within a row on the card). Refuted if a6 repeats to 1e-13:
  then the processor path is exact also at t = 50 and the card path (deposit order,
  restart reading on the card) is what remains.
- **RS3** a9 behaves as a6 (the restart format of core-v0.9 holds no previous deposit
  either; by reading). Refuted if a9 repeats to round-off while a6 does not.
If RS1 and RS2 hold, the cause is named: a run with deposit_adaptive is not continued
exactly from a restart file (a defect; the fix writes the previous deposit, or e_prev,
and tm_prev into the restart file), and it is not round-off growth.

### Prediction GA5 (setting test D4, 18:45Z), before its run

D4 (`analysis/guard_a/ga_exc.sh`): A's restart file at t = 44.0 (`rst/ball.00014.rst`,
before the first find at 45.75), threaded v0.9 build, 2 threads, with `<particles>
ah_exc_factor = 1.0` (particles inside the smallest coordinate radius of the found
horizon are removed; the rule waits for a search of this run to succeed, `nrpic.cpp`
458-475), tlim 49.0.
- **GA5** the finder finds the horizon again near t = 45.75 and the particles inside
  r ~ 0.5 are removed then (n_excised jumps); no particle is left where the metric is
  reconstructed badly, and the run passes t = 48.5 (D3's stop) without a guard stop.
  Refuted by a stop before 48.5. A stop between 48.5 and 49 would say: the deposit is
  removed as a trigger but the growth at the centre (the gauge) still ends the run.

### Outcome V9 (18:46Z)

- **V9 HOLDS**, run core-20261128-182735-9bbd102 (figure core-20261128-183820-8137428 looked
  at: twelve bars, one colour): the release build `.work/build_cpu_v09/src/athena` (sha256
  c4e4f66d...) writes the bytes of core's `core_nrpic_v09/athena_cpu` (b7a48e9a...) on 75 of
  75 items, REGRESSION PASS; wall time about 5 min on 3 cores. The card build is not compared
  by a run (reason in `RELEASE-v0.9.md`, new section "Release builds").

### Item 2, G2: the cheapest decisive item, C2 on one coupled set-up; prediction C2-OS (18:47Z; q0114's purpose line cites it as 19:20Z, a clock error of mine)

Choice [JUDGEMENT]: of the G2 lacks (list in `stage/G2/OPEN.md`, new first section), the
cheapest item that a card run can decide is C2, three-way convergence on ONE coupled
set-up, taken on ladder row 2: the Oppenheimer-Snyder dust collapse (deck
`problems/os/os_amr.athinput`, exact solution; regression O took 0.0881 card-hours to 25 M
with 9328 lattice particles, run core-20261115-065901-3629622). First job (list made by the
registered set-up run core-20261128-184444-353f6cf, `analysis/c2_os/make_c2.sh`; lattices
N/4 = 2176, N = 9328, 4N = 36137 particles; every line smoke-tested on processors), release
core-v0.9 card build, all to t = 25 M: n16, n26, n41 (particle number), l7 (one level fewer,
num_levels 7), eta1 (shift damping 1 instead of 2). The finer mesh (num_levels 9) is a second
job once this one gives the cost. Quantities: M_AH/M - 1 of finder 0 at its first find and
at its last find before 25 M, and the time of the first find (`os.horizon_summary_0.txt`).

Prediction C2-OS (before the queue entry):
- **C2a** (N leg): for X = M_AH at the last find and X = t of the first find,
  |X(n16) - X(n26)| > |X(n26) - X(n41)|: the sequence contracts with N. Refuted otherwise.
- **C2b** (mesh leg, coarse half): |M_AH(l7)/M - 1| > 2 |M_AH(n26)/M - 1| at the last find
  (first order or better as the finest cells halve). Refuted if l7 is closer to 1 than twice.
- **C2c** (gauge leg): |M_AH(eta1) - M_AH(n26)| <= |M_AH(l7) - M_AH(n26)| at the last find
  (the gauge changes the mass by no more than one level of the mesh). Refuted if larger.
- **C2d** (cost): every line ends with status 0 and a found horizon; the job uses <= 0.6
  card-hours, n41 <= 0.2.
A hold of C2a-C2c gives C2 its coupled set-up in three directions on the coarse side; the
mesh leg is complete only with num_levels 9.

### Prediction GA6 (setting test D5, 18:52Z), before its run

D4 runs at 11 s per cycle on 2 threads (297 cycles to t = 49: about 55 min, longer than
this session). D5 (`analysis/guard_a/ga_exc48.sh`) asks the same question in 64 cycles:
from `rst/ball.00015.rst` (t = 48.0) with `particles/ah_exc_factor = 1.0` and
`fastflow/find_every = 1` (the file holds 8; the finder is a diagnostic, so the evolution
changes only through the excision), tlim 49.0, threaded v0.9 build, 3 threads.
- **GA6** the first search after the restart finds the horizon (a0 near 0.52), the
  particles inside it are removed at once (n_excised rises in the first rows), the deposit
  holds no non-finite value at cycle 3080, and the run passes t = 48.5 without a guard
  stop. Refuted by a stop before 48.5. A stop between 48.5 and 49 would say that the growth
  at the centre (the gauge) ends the run even without the particles there.

### Outcome RS (18:55Z): S1L's restart step is the adaptive level cap, not round-off

Run core-20261128-184151-393d854 (three pairs from S1L's `rst/peak.00001.rst`, one core
each; B continued from A's file of cycle 5388); reader core-20261128-185441-e0bfaae
(`fig_rs.png` looked at: three panels, relative difference continued against straight per
column, cycles 5389 and 5390; the axis prints them as -1 and 0 with an offset of 5390).
- **RS1 HOLDS** (n6, core-v0.6, `deposit_adaptive = false`): every compared column within
  1e-13: int_E 4.8e-16, mean_K 2.1e-14, alpha_min, alpha_max, E_max, sum_mW and time
  identical. At t = 50, in the collapsing box, a processor run of this deck without the
  adaptive cap continues from a restart file at round-off.
- **RS2 HOLDS in its first clause, not in the timing of its second** (a6, core-v0.6, deck
  as is): at the first row after the restart (cycle 5389) E_max differs by 22 per cent
  (2.4497e-4 continued against 3.1365e-4 straight) and int_E by 7.9e-13, while alpha_min is
  still identical (the first step runs on the step densities restored from the file); at
  the second row (5390) alpha_min differs by 1.2e-8 relative (0.881157895 against
  0.881157885) and mean_K by 8.9e-10. I had predicted alpha_min > 1e-10 at the first row:
  it comes one row later, for the reason just named.
- **RS3 HOLDS** (a9, core-v0.9 processor build, deck as is): the same numbers as a6 to the
  last printed digit; the release keeps the defect.
- Cause, named after a run in which it could have failed [VERIFIED by the n6/a6 pair and
  by reading `nrpic.cpp` 775-791, 890-912, 1658-1666 and `nrpic_io.cpp` 1290-1313]: with
  `deposit_adaptive` the level cap of each particle is taken from the previous deposit,
  which the restart file does not hold; after a restart the caps come from a deposit at
  the lowest level, so the first deposits put the collapsing matter on coarser clouds (the
  E maximum 22 per cent lower) and the solution departs from the uninterrupted one at
  once. It is a defect of the restart, not the growth of round-off and not the card path.
  Its size on the card (A's ~1e-3 in alpha_min) is what the same departure grows into in
  the collapsing state [JUDGEMENT; the processor pair covers two cycles].
- Consequence for the tracks [JUDGEMENT]: every chain with `deposit_adaptive = true`
  (Track A's boxes S1L, P0L6 and their kin) takes a source perturbation of order the cap
  change at each continuation; continuations do not repeat an uninterrupted run. Decks
  without the adaptive cap are not affected (n6). Fix proposed: `NEXT_SOURCE.md` item 2
  (write the previous deposit into the restart file).

### Correction to the GA reading of 18:40Z (18:56Z)

I wrote that the lapse at the centre (0.27-0.34 on the mesh) is above alpha_exc 0.1, "so
the particles at the centre are not excised". Wrong: the history of D1 (and of A's card run
RT2a-A, the same numbers to 1e-14) shows n_excised 0 at cycle 3073, 55984 at 3074, 59248 at
3075, 61072 at 3081; np falls from 77704 to 18456. The excision rule tests the lapse of the
metric reconstructed at each particle (`nrpic.cpp` 538-542, `met(0, x, ap)`, with `interp =
bspline`), and that lapse fell below 0.1 for 55984 particles while no mesh value was below
0.34 (z4c dumps of D1, smallest alpha 0.342 at 3073). So the reconstruction near the steep
centre undershoots the mesh values strongly [JUDGEMENT from these two numbers; not isolated
by a run], and the non-finite W at cycle 3080 is most likely the same reconstruction giving
an indefinite metric for one of the 18456 particles left. The E maximum of the centre falls
from 3.04 to 0.012 over cycles 3073-3075 (the excision), which my reader showed but I had
not explained. `NEXT_SOURCE.md` item 6 corrected; item 1 stands (a non-finite W must not
reach the sources, and the guard must see the sources).

### Outcome GA6 (18:57Z) and the answer to item 1a

- **GA6 REFUTED in its main clause**, run core-20261128-185419-02805a3 (D5, 3 threads, 70 s):
  the first search after the restart finds the horizon (summary rows from t = 48.0156),
  the excision removes 59728 particles at cycle 3074 (as the lapse rule alone removed 55984
  in D1) and 17928 remain; no non-finite source appears at cycle 3080 and the run passes
  t = 48.14 (D1's stop). But the smallest lapse on the mesh goes to -2.36e3 at cycle 3082
  and -2.35e95 at 3083, and the guard stops at t = 48.171875 (cycle 3083): 204 non-finite
  values, only A_ij, 34 cells each, first cell MeshBlock 42 (level 5) at (-0.03, -0.03,
  -0.22), next to the origin. Excision moves the stop by two cycles; it does not remove it.
- So, for Track A's question [JUDGEMENT on the runs D1, D2, D3, D5]: the stop of the
  coarse member is the known blow-up of an under-resolved collapse at the centre, inside
  the horizon: |A_ij| at the origin grows 2-3 times per cycle (D1), the time of the stop
  does not depend on the step (D2: 48.148 at half the step), and removing the matter there
  (D5) or more of it (D3, alpha_exc 0.3: 48.5) only delays it. Its first symptom in the
  release is a defect: the deposit of one particle whose reconstructed metric gives a
  non-finite Lorentz factor puts NaN into E and S_ij at cycle 3080, and the guard, which
  does not test the sources, stops one cycle later at a cell outside the horizon. The
  defect makes the report misleading but is not the cause. No setting tested avoids the
  stop for long; what could: a finer centre (the stop is resolution-bound, not step-bound),
  or a lapse that is not relaxed back inside the horizon (`NEXT_SOURCE.md` item 6). Track A
  reads this member only to t = 46, so nothing is needed for its gate.
- D4 (excision from t = 44, run core-20261128-184550-5ced205) is still running at 11 s per
  cycle (t = 45.0 at 18:58Z); D5 answers its question at t = 48 already.

### Reader for q0114 written (18:59Z), before the job runs

`analysis/c2_os/c2_read.py` (debugged on copies of regression O's directory, unregistered,
output in scratch/core/tmp/c2_test_out): per line the first-find time and mass, the mass of
the last find at t <= 25 and the median of the found masses over 18-25; C2a-C2c judged as
predicted (on m_last and t_first) and, in addition, on the median. A risk written now, not a
change of the prediction: in regression O the found masses scatter by about 1e-4 from one
search to the next (1.00035, 1.00026, 1.00043 at 16.4-16.7 M) while m_med - 1 = 4.1e-6 and
m(25) - 1 = -3.1e-4, so the N and gauge differences may sit inside the scatter of single
searches; the median is the steadier measure.

### C2 set-up closed (19:06Z)

Run core-20261128-184444-353f6cf completed: lattices N/4 = 2176, N = 9328, 4N = 36137
particles (sum m 1.155147939 in each, the same rest mass as regression O); the processor
smoke test (release core-v0.9 processor build, two cycles each) exits 0 on all five lines
of `c2_os.list` (n16, n26, n41, l7, eta1), each reading its particle file. q0114 carries
this list. D4 at 19:06Z: t = 45.77, the finder found the horizon and the excision left
18824 particles (58880 removed).

### Outcome GA5 (19:41Z): horizon excision from the first find avoids the stop

- **GA5 HOLDS**, run core-20261128-184550-5ced205 (D4, from t = 44 with `ah_exc_factor` 1.0,
  2 threads, 53 min): the finder finds the horizon at t = 45.77 and the excision removes
  58880 particles at once (18504 left from 46.25 on); the run reaches tlim 49.0 with exit 0,
  no guard stop; the smallest lapse on the mesh stays smooth between 0.19 and 0.23 (0.208 at
  49.0). Figure core-20261128-193939-1cedc20 (`fig_ga_settings.png`, looked at): in the run
  as is the smallest lapse falls to 0.155 at t = 46.5, climbs to 0.39 at 47.8, and the
  lapse excision removes 55984 particles at 48.02, after which the centre fails within 0.12
  M (D1), 0.15 M (D5) or 0.48 M (D3); with the excision from 45.77 none of this happens.
- So the setting that avoids the stop [VERIFIED to t = 49 for this member, one run]:
  `<particles> ah_exc_factor = 1.0` set before the first horizon find (from the start, or on a
  continuation before the find; with core-v0.9 it can be added on the command line of a
  restart). Switching it on at t = 48 (D5) is too late. Why it works is not isolated
  [JUDGEMENT: the matter inside the horizon is removed while the lapse there is still
  smooth, before the relaxed lapse has pulled the centre up and the reconstruction at the
  particles fails]. Track A told in an addendum to its outbox message.

## 2026-11-29T08:48Z (00:48 PST), session core-lead-45 (batch 45): round without source change

Merged main (b67d40ad; rulings 0047 to 0056). Pause flag absent. Task: (1) judge the card
check q0115 of the candidate core-v0.10 (branch `core/deposit-restart`, worktree
`wt/core-s6`) and, if it passes, release; (2) close q0114 (C2 first job), judge C2a-C2d,
queue the next member; (3) the surface integral of the total mass that Track C's review
asks (decision 0056 item 4) on `NEXT_SOURCE.md`.

State read before any analysis (sacct and status files only):
- q0115: run core-20261129-060923-04b34f2, Slurm job 5818, COMPLETED 0:0 in 00:00:20
  (23:50:30 to 23:50:50 PST), executable `scratch/core/exe/core_deposit-restart/athena_gpu`;
  `batch.list.status`: rc 0 for dar_A, dar_A2, dar_B, m1_bad; rc 3 for m2_bound, g1_minf,
  ga1, l2 (the four stops K3 and K4 expect). Twenty seconds for eight small cases is short,
  not a sign of a preempted job (sacct COMPLETED, every member wrote its outputs).
- q0114: run core-20261129-041101-63301bc, job 5812, COMPLETED 0:0 in 00:20:11; members
  n26, n41, l7, eta1 rc 0, **n16 rc 1**: its log ends at t = 6.55 M (cycle 172) with the
  fatal error of `mesh_refinement.cpp` line 495, "Number of MeshBlocks in this rank on new
  tree = 3200 ... exceeds max_nmb_per_rank = 640". So C2d ("every line ends with status 0
  and a found horizon") is REFUTED already by the status file, and C2a cannot be judged as
  predicted (n16 has no horizon and nothing after 6.55 M). Seen before the reader ran.

The branch's script and the q0115 manifest are brought into `core/nrpic` with `git checkout
origin/core/deposit-restart -- <paths>` so that the run is closed and judged from this
worktree (the branch's worktree `wt/core-s6` is not mine to write in this session); the
later merge meets these paths as identical additions, except the manifest that `finish`
rewrites (resolved to this branch's closed copy).

Prediction before judging q0115: K of `JOURNAL-deposit-restart.md` entry 2 (lines 173-178),
unchanged: K1 dar_B (continued on the card from the processor's restart file at t = 2)
against dar_A over cycles 21-40: int_E within 1e-12, E_max within max(10 x |dar_A2 -
dar_A|, 1e-10), and nowhere near the 0.33 of the defect in cycles 21-24; K2 m1_bad: one
particle counted, np 9999, int_E finite; K3 m2_bound stops at cycle 0 on the bound,
g1_minf at cycle 0 on the sources; K4 ga1 removes 55984 at cycle 3074 and stops by cycle
3081, l2 removes none at cycles 3074-3076. Refuted by any of these failing. My expectation
beyond K: the processor numbers of entries 2-3 repeat on the card to 1e-12 or better in
ga1 and l2 up to the cycle of the stop (stop cycles 3080 for ga1 by the bound and 3078 for
l2 on the fields, as on processors), because the deposit order on the card changes sums at
1e-15 and the excision count is a threshold test that a 1e-15 change rarely flips; and a
dar_A2 - dar_A difference of 0 or of order 1e-15.

Prediction C2-OS for the remaining members (written 2026-11-28T18:47Z, entry above)
stands for C2b, C2c and the cost part of C2d; C2a is judged on n26 and n41 only as far as
it can be (no contraction can be shown with two members: recorded as NOT JUDGED, not as
held).

### Outcome K (08:50Z): CARD CHECK PASS, K1 to K4 HOLD

Card run core-20261129-060923-04b34f2 closed (finish recorded it first as "failed (exit 3)"
because four of the eight cases end with status 3 by design; closed again as completed,
both records in its history). Judge: registered analysis core-20261129-084920-c430b8c
(`analysis/deposit_restart/dr_card_check.py`, figure `fig_card.png` looked at: left panel
continued-against-straight E_max between 1e-16 and 3e-14 over cycles 21-40, far below the
dashed 0.33 of the defect; straight-against-straight at 0 (drawn at the 1e-18 floor) with
four points at 1e-16 to 1e-15; right panel ga1 removes 55984 at cycle 3074 and l2 none
before 3077).
- K1 HOLDS: int_E 4.0e-16, E_max 1.6e-14 continued against straight (bound max(10 x
  1.1e-15, 1e-10) = 1e-10), first four cycles 6.3e-15.
- K2 HOLDS: tag 17 removed at cycle 0 (reason 5), np 9999, n_excised 1, int_E finite.
- K3 HOLDS: m2_bound stops at cycle 0 on the bound, g1_minf at cycle 0 on the sources.
- K4 HOLDS: ga1 55984 removed at 3074, 288 particles without a finite Lorentz factor at the
  deposit ending cycle 3079, stop by the bound at 3080; l2 none at 3074-3076, 30 at the
  deposit ending 3076, guard stop on the fields at 3078.
My expectation beyond K, as far as judged: the counts (288, 30, 55984) and stop cycles
(3080, 3078) are the processors' (entries 2-3 of the branch journal); the history columns
of ga1/l2 were not compared with the processor runs digit by digit (not done). The card
deposit of dar_A2 against dar_A differs at 1e-16 to 1e-15 in four of twenty rows: card
deposits do not repeat bit for bit, as known.

Merged `origin/core/deposit-restart` into `core/nrpic` (37eeb029; one add/add conflict, the
q0115 manifest, resolved to this branch's closed copy). `git diff 87da91ef HEAD --
athenak/src python problems scripts docs` is empty [VERIFIED]: the merged source is the
branch's source commit 87da91ef1d04067f91cc8319a9dd19bafe532f31, from which the published
`core_deposit-restart` executables (the card-checked athena_gpu among them) were built.
Builds started: serial `.work/build_cpu_v10rc`, MPI `.work/build_cpu_mpi_v10rc` (3 jobs
each).

### Outcome C2-OS (08:52Z), q0114

Card run core-20261129-041101-63301bc closed as failed (exit 1: member n16); reader
core-20261129-085040-37eeb02 (`analysis/c2_os/c2_read.py`, figure `fig_c2_os.png` looked
at: n26, n41, l7 oscillate together within +-7e-4 of M_AH/M = 1 with a period near 1.5 M;
eta1 falls almost linearly from -2e-4 at 16.2 M to -5.8e-3 at 25 M).
- n16 (N/4 = 2176 particles): stopped at t = 6.55 M by the fatal error of
  `mesh_refinement.cpp` line 495, 3200 MeshBlocks asked against `max_nmb_per_rank = 640`;
  the other members end with 456 (n26, n41, eta1) or 400 (l7) blocks. The Lohner
  criterion of the deck (`<z4c_amr> lohner_refine 0.2`) acts on the Z4c fields; with a
  quarter of the particles it asks for refinement over most of the domain [JUDGEMENT: the
  particle noise of the sources roughens the metric; not isolated by a run].
- **C2a NOT JUDGED** (n16 has no horizon; contraction cannot be shown with two members).
  n26 against n41: t_first 16.389 and 16.200, m_med - 1 = 4.1e-6 and 2.1e-4.
- **C2b REFUTED as predicted** (on m_last): |m_last(l7) - 1| = 4.7e-4 against 2 x 3.1e-4
  for n26. On the median over 18-25 M it holds (4.5e-5 against 4.1e-6). The risk written
  before the job is what happened: single searches scatter by about 3e-4 (the
  oscillation in the figure), so the last find is not a measure of the mesh error.
- **C2c REFUTED**: the gauge leg changes the mass by 5.5e-3 (m_last) and 3.5e-3 (m_med),
  30 to 70 times the mesh leg (1.6e-4, 4.9e-5). With shift damping eta = 1 the area mass
  drifts down by about 6e-4 per M after the horizon forms; with eta = 2 (the deck) it does
  not. Cause not named [TO VERIFY: a coordinate effect of the weaker damping that the mesh
  does not resolve would fall with num_levels 9; a property of the slicing would not].
- **C2d REFUTED** in its first clause (n16); cost held: job 20 min 11 s = 0.34 card-hours
  (asked 0.6), n41 5 min 23 s = 0.09 card-hours (limit 0.2).
What C2 has after this job [JUDGEMENT]: an N pair and a coarse mesh pair that agree to
the scatter of the finder (a few 1e-4), and a gauge leg that does not converge with them.

### Predictions R10, T10, Q10, M10 (before the runs, 08:55Z)

- **R10** byte regression (`regress_v04.py`, twelve set-ups, 75 items) of
  `.work/build_cpu_v10rc` against release `.work/build_cpu_v09/src/athena`: 75 of 75
  identical, as the branch's B (core-20261128-200641-0de5456): no item uses
  `deposit_adaptive` with a restart, a non-finite particle or non-finite sources. Refuted
  by any item not identical.
- **T10** the branch's small-deck tests (`dr_small.sh` R, M1, M2, G1) with the merged
  build in place of `build_cpu_dr2`, compared by `faces_finder/rerun_compare.py` with the
  branch's final-build run core-20261128-201626-f6c0fa7: every AthenaK output file
  identical or identical up to the run directory's path; the core-v0.9 arms identical
  (same executable). Refuted by a differing file. The S1L test (R3, 347 MB restart file)
  and Track A's reproducer (GA, GA3, L2) are not repeated with the merged build: the
  source is byte-identical to 87da91ef and the card check repeated GA and L2.
- **Q10** `restart_finder/restart_test.py` with the merged build against core-v0.9: ALL
  OK (the deck has no `deposit_adaptive`, so the new restart block is not written).
  Refuted by any failed check.
- **M10** `release/mpi_smoke_v08.py` with the MPI build: one rank writes the serial
  build's files byte for byte; two ranks equal one rank within 1e-6 (v0.9: 0.0). Refuted
  by a differing file or a column above 1e-6.

### Prediction C2-OS2 (09:00Z), before the second C2 job is queued

Set-up run core-20261129-085244-b19a692 (`analysis/c2_os/make_c2b.sh`): lattice nlat 33 =
18853 particles (2.02 N), list `c2_os2.list`: n33 (2N, deck mesh and gauge), l9 (N, one
level more, `max_nmb_per_rank` 1000), l9eta1 (N, one level more, shift damping 1). Same card
build as the first job (`.work/build_gpu_v09`), so that the five members of q0114 and these
three form one set. Quantities as in C2-OS, from `os.horizon_summary_0.txt`; slope s =
d(M_AH/M)/dt by a straight-line fit over 18-25 M (eta1 of q0114: about -6e-4 per M, read
from the figure of core-20261129-085040-37eeb02; n26 about 0).
- **C2a'** (N leg, ratio 2): |m_med(n26) - m_med(n33)| > |m_med(n33) - m_med(n41)|, and
  t_first(n33) between t_first(n41) = 16.200 and t_first(n26) = 16.389 inclusive.
  Refuted otherwise (then the N differences are the finder's scatter, not a convergent
  sequence, and C2 needs a different measure than single-surface masses).
- **C2b'** (mesh leg, fine half): |m_med(l9) - m_med(n26)| < |m_med(l7) - m_med(n26)| =
  4.9e-5. Refuted if larger or equal.
- **C2c'** (does the gauge drift fall with the mesh?): |s(l9eta1)| <= 0.5 |s(eta1)| would
  say the drift of eta = 1 is a resolution effect; |s(l9eta1)| >= 0.8 |s(eta1)| would say
  it belongs to the gauge and not to the mesh. I expect the second [JUDGEMENT: the n26/l7
  pair shows the mesh moves the mass by 5e-5, a hundred times less than the drift]. In
  between: no conclusion.
- **C2d'** (cost and health): all three lines exit 0 with a found horizon before 25 M; the
  job uses <= 0.8 card-hours, each l9 line <= 0.35; the largest block count of l9 stays
  below 1000.

### Outcomes R10, T10, Q10, M10 (09:13Z) and publication

- **R10 HOLDS**, run core-20261129-085622-8097c58 (figure core-20261129-090456-f4595f2 looked
  at: twelve bars, one colour): 75 of 75 identical with release core-v0.9, REGRESSION PASS.
- **T10 HOLDS for every AthenaK output**: run core-20261129-090851-ee88c9c compared by
  core-20261129-091042-9a656b9 with the branch's core-20261128-201626-f6c0fa7: 88 files
  identical, 24 identical up to the run directory's path, 1 differs: `inputs.sha256`, the
  harness's checksum list, whose first line is the executable (5be57988 against 0cfe10ee,
  another build directory; `diff` read). The comparison run is closed as failed because
  `rerun_compare.py` does not skip that harness file; an error of my prediction's wording
  (I wrote "every AthenaK output file", the script compares every file). Figure looked at.
- **Q10 HOLDS**, run core-20261129-090508-c44601d: ALL OK, 20 checks (figure looked at).
- **M10 HOLDS**, run core-20261129-085809-e7b9aa6: one rank = serial (17 files), two ranks =
  one rank (0.0).
- Published `scratch/core/exe/core_nrpic_v10/` (new directory): athena_cpu 5be57988 (R10,
  T10, Q10 build), athena_cpu_mpi 8a2f1549 (M10), athena_cpu_omp 0e169130 and athena_gpu
  4bf54986 (copies of the branch's; the card-checked one), COMMIT, SHA256SUMS (`sha256sum -c`
  OK), READY, `examples/`. The branch's READY got a first paragraph pointing here.
- `RELEASE-v0.10.md` written final: first line `RELEASE core-v0.10 87da91ef... REGRESSION
  PASS, CARD CHECK PASS`. Changelog section core-v0.10 written.
- q0122 (label core-c2-os2, priority 2) queued: the second C2 job (n33, l9, l9eta1, 0.8
  card-hours asked, wall 55 min), prediction C2-OS2 above. Five jobs of the account were in
  Slurm at queueing; the dispatcher submits it when one ends.

### Session close (2026-11-29T09:14Z), batch 45

Done: (1) q0115 closed and judged, K1-K4 held, CARD CHECK PASS; merge 37eeb029; builds;
R10, T10 (outputs), Q10, M10 held; core-v0.10 final (RELEASE-v0.10.md, changelog,
interface row K, executables core_nrpic_v10). (2) q0114 closed (failed: n16 on the block
limit), C2-OS judged (C2a not judged, C2b split, C2c and C2d refuted); second job q0122
queued with prediction C2-OS2. (3) NEXT_SOURCE.md item 0 (ADM mass on spheres; Track C S9)
with the offline route; outbox to orch, A, C; OPEN.md C2 updated; STATUS, HANDOFF.
Not done: the offline ADM integral script (route named, not written); c2_read.py extension
for q0122 (written when q0122 has run). Card time used by this session: none started (q0114
and q0115 had been queued in earlier batches: 0.34 and 0.006 card-hours); queued 0.8 (q0122).
Processor time: two builds (3 jobs each, about 6 min), R10 2 cores 8 min, Q10 1 core 3 min,
M10 2 cores under 1 min, T10 up to 6 cores 2 min, C2 set-up 1 core 13 min, four analyses
of 1 core under 1 min each; at most 6 cores at a time (the C2 set-up ended at 09:05:49Z,
before T10 started at 09:08:51Z; run.log times).

## 2026-12-01, batch 46, session core-lead-46 (round without new source)

Start 12:33Z: merged main (decision 0057 new). q0122 (job 5835) COMPLETED by sacct, 23:34
elapsed, three lines rc=0; closed with `nrpic-run finish` (d13970df).

### Prediction V10 (12:37Z), before the release-build comparison

The clerk's release build `.work/build_cpu_v10/src/athena` (sha256 f6a6640a..., built
2026-11-29 01:21 PST) against core's published `scratch/core/exe/core_nrpic_v10/athena_cpu`
(5be57988...), `analysis/release/regress_v04.py`, twelve set-ups, 3 cores. Tag core-v0.10
is on 87da91ef; `git diff --stat core-v0.10 main -- athenak/src python problems scripts docs`
is empty today. Expect: 75 of 75 items identical, classes a, b, a+b, other empty (V10).
Refuted by any differing item; then the two builds differ in more than their directory
(flags, compiler, source), and the clerk's build is not the tested one.

### Outcome C2-OS2 (12:40Z; heading first written as 12:58Z by estimate, corrected from the commit time 12:42:40Z), reader core-20261201-123725-1e1c64f (figure looked at)

`c2_read.py` now reads both jobs (q0114 run core-20261129-041101-63301bc, q0122 run
core-20261129-104950-05a1a89, closed completed at d13970df: three lines rc=0, job 5835,
23:34). Median of M_AH/M over 18-25 M, slope s of a line fit over the same window:
n26 1.0000041, s -1.11e-4/M; n33 1.0002437, -1.05e-4; n41 1.0002074, -5.3e-5; l7 0.9999547,
-1.14e-4; l9 0.9999957, -1.12e-4; eta1 0.9964651, -5.91e-4; l9eta1 0.9964565, -5.88e-4.
- **C2a' HOLDS as written**: |n26-n33| = 2.40e-4 > |n33-n41| = 3.6e-5; t_first(n33) = 16.2002
  = t_first(n41), inside [16.2002, 16.3894]. But the contraction factor 6.6 for a ratio of
  about 2 in N (apparent order 2.7) is not a credible asymptotic order [JUDGEMENT]: n33 and
  n41 lie 2.1-2.4e-4 above 1 and n26 near 1 because the median of a drifting curve is
  taken; the N leg shows agreement within 2.4e-4, not a rate. The find times are quantized
  by the search interval (16 cycles, 0.19 M), so t_first carries no N information here.
- **C2b' HOLDS as written** (|l9-n26| = 8.4e-6 < |l7-n26| = 4.9e-5), and **C2c' gives the
  verdict "gauge"** (ratio 0.995), BUT the premise of both is false, found while reading
  the block counts (history column nmb): level 9 of l9 appears only at 17.76 M (l9eta1:
  17.23 M) and adds 56 blocks; a block model (4^3 root blocks, a block refined while its
  nearest point is inside a radius rule or it holds the centre) reproduces 456 and 512
  exactly, so the finest level of l9 is the cube |x_i| < 0.61 M, inside the horizon (mean
  coordinate radius 1.27 M with eta 2, 1.04 M with eta 1; `horizon_summary` column 11).
  The horizon surface lies on the same cells in l9 as in n26 (across the face of the
  level-7 cube |x_i| < 1.21 M with eta 2; inside it, on level 7, with eta 1). So l9 and
  l9eta1 refine only the interior: they show that the interior mesh moves M_AH by 8e-6 and
  leaves the eta1 drift unchanged, NOT that the drift is independent of the resolution of
  the horizon. C2c' is therefore no conclusion; my prediction's reasoning was wrong in the
  set-up (I assumed num_levels 9 refines the horizon). Also seen in the figure: the eta1
  drift starts at the first find (16.2 M, -2.3e-4), before the first excision (19.03 M;
  all particles excised by 19.74 M in every line, history column np), and has no kink at
  the excision: excision is not its cause.
- **C2d' HOLDS**: exit 0 and a horizon before 25 M in all three; card time from the logs
  0.089 (n33), 0.147 (l9), 0.154 (l9eta1), total 0.39 card-hours; largest block count 512.

What C2 has after two jobs: N leg (n26, n33, n41) agrees within 2.4e-4, no rate; mesh leg
only partly at the horizon (l7 horizon on level 6, n26 across levels 6/7) and l9 refines only
the interior; gauge leg: the eta1 drift (-5.9e-4/M) is 5x the deck gauge's and does not
change with the interior mesh. Next member, below.

### Prediction C2-OS3 (12:41Z; first written as 13:00Z by estimate, corrected), before the third C2 job is queued

Set-up `analysis/c2_os/make_c2c.sh` (registered run follows); list `c2_os3.list`, card
build `.work/build_gpu_v09` as before. Lines: n41eta1 (4N, deck mesh, eta 1) and h7 (N, deck
plus `z4c_amr/radius_1_rad = 1.35`, `radius_1_reflevel = 7`: every block within r < 1.35 M
on level 7 from the first refinement; model 624 blocks).
- **C2e** (N leg of the eta1 drift): r_N = |s(n41eta1)| / |s(eta1)|. r_N <= 0.6 says the drift
  is carried by the particles (the deck gauge's slope falls by 0.48 from N to 4N); r_N >=
  0.85 says it is not. I expect r_N >= 0.85 [JUDGEMENT: it starts before excision and is 5x
  the deck's at the same N]. In between: no conclusion.
- **C2f** (the horizon on level 7 everywhere): |m_med(h7) - m_med(n26)| <= 4.9e-5 (= |l7 -
  n26|) and s(h7) within 30 per cent of s(n26) = -1.11e-4. Refuted if either fails (then the
  level-6 cells under part of the n26 horizon carry an error that the l7/n26 pair
  underestimates).
- **C2g** (cost, health): both lines exit 0 and find a horizon before 25 M; h7 uses at most
  700 blocks (model 624) and 0.30 card-hours (model: level-7 step 9.46e-3 M, 2643 cycles x 624
  blocks x 4.78e-4 s per block-cycle from l9 = 0.22 card-hours); the job at most 0.40.
Then h8 (radius rule to level 8, model 1240 blocks, about 0.87 card-hours to 25 M: a chain or
two jobs) would make the mesh leg at the horizon l7/h7/h8, ratio 2.

### Set-up of C2-OS3, first try (12:47Z), run core-20261201-124244-6a3f30a

Smoke n41eta1 exit 0; smoke h7 exit 1: "Parameter 'radius_1_rad' in block 'z4c_amr' on
command line not found" (a fresh start refuses a name its input does not hold, core-v0.9
changelog). The block model printed n26 456, l9 512 (both as in the history), h7 624, h8
1240. Fix: the set-up writes a copy of the deck with the two radius lines under
`radius_0_reflevel` into the run directory and the h7 line reads it. Prediction C2-OS3
unchanged.

### Outcome V10 (12:57Z), run core-20261201-123540-b455ed1, figure core-20261201-125700-9e390ec

**V10 HOLDS**: 75 of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5,
binary 1, c1 5, c2 3, c3 14, c4 4, c5 10), classes a, b, a+b, other empty, REGRESSION PASS;
figure looked at (twelve bars, one colour). Line added to RELEASE-v0.10.md. The C2 third job
is queued: **q0131** (label core-c2-os3, priority 2, 0.4 card-hours asked, wall 45 min, list
of set-up run core-20261201-124749-e2d212e: smoke tests of both lines exit 0); five jobs of
the account were in Slurm at queueing.

### Finder angular grid (decision 0057 item 3): defaults and prediction FG (13:00Z)

Defaults in the source [VERIFIED by reading `athenak/src/z4c/fastflow.cpp` lines 59-61]:
`<fastflow> ntheta` 5 (Gauss-Legendre points in theta; the grid is built at line 182) and
`lmax` 4, global to all horizons of a run. Track C's numbers (outbox 20261129T090511Z, runs
C-20261129-085915-d16e623, C-20261129-090225-d2723cc): area mass 0.886, 0.942, 0.966, 0.977
at (5,4), (9,8), (13,12), (17,16) on a collapsed SIDM core at M/8, every case ending with
reason 7 (no surface passes trapped_tol 0.05).

Test FG (processors, `analysis/finder_grid/grid_probe.py`, threaded build of the release
`core_nrpic_v10/athena_cpu_omp`, 3 jobs x 2 threads): Track D's settled vacuum puncture V-1L
(mass 1, cells M/8; tight-rule masses 1.000979 to 1.000997 at ntheta 16, lmax 8, run
core-20261125-131950-1fb387d), dumps v1l.00002 (t = 100 M) and v1l.00012 (t = 500 M), one
cycle each with (ntheta, lmax) = (5,4), (9,8), (13,12), (17,16); horizon h0 centred, h1 with
the finder's centre displaced by 0.25 M; mass_tol 1e-5, polish 100.
- **FG1** (centred, a coordinate sphere up to the mesh): |m(5,4) - m(17,16)| <= 2e-4 and all
  four within 2e-3 of 1. Refuted if the default grid moves the mass of a round horizon by
  more than 2e-4.
- **FG2** (offset 0.25 M, surface off the finder's centre): |m(5,4) - m(17,16)| >= 1e-3
  [JUDGEMENT: with offset/radius near 0.3 the Legendre coefficients of the surface fall
  roughly as 0.3^l, so a truncation at l = 4 leaves a shape error of a few 1e-3], and
  |m_h1(17,16) - m_h0(17,16)| <= 1e-4. Refuted if the default grid is within 1e-3 off
  centre, or if the fine grid does not recover the centred mass.
- **FG3** (cost): wall time of one restart cycle grows with the number of surface points
  (2 ntheta^2: 50, 162, 338, 578); recorded, no threshold.

### Outcome FG (13:22Z), run core-20261201-125949-0be431b (figure fig_finder_grid.png looked at)

Area mass of Track D's settled vacuum puncture (mass 1, cells M/8), one search per grid,
every search found (status reason 0, 103 flow iterations, mean expansion below 1e-8):

| (ntheta, lmax) | t = 100 M centred | offset 0.25 M | t = 500 M centred | offset 0.25 M |
|---|---|---|---|---|
| (5, 4) default | 0.995262 | 0.995764 | 0.995253 | 0.995748 |
| (9, 8) | 1.000079 | 1.000147 | 1.000070 | 1.000138 |
| (13, 12) | 1.000820 | 1.000838 | 1.000811 | 1.000829 |
| (17, 16) | 1.001032 | 1.001039 | 1.001023 | 1.001030 |

- **FG1 REFUTED.** The default grid moves the mass of a round, centred horizon by -5.77e-3
  against (17,16) (prediction: at most 2e-4); (9,8) by -9.5e-4, (13,12) by -2.1e-4: the
  differences fall by factors 6.1 and 4.5 per step of 4 in lmax. The surface is the same:
  mean radius 2.178377 at (5,4) and (17,16) (t = 500 M, equal to 1e-7, status columns 8 and
  9), area 49.789 against 50.368 (status column 6). So the dependence is in the area of a
  given surface at small ntheta, not in the shape the finder can represent [VERIFIED for
  this case]; the line of source that makes it is not read yet [TO VERIFY: the area sum
  `integrals[iarea]` in `z4c/fastflow.cpp` near line 1696 and the Gauss-Legendre weights].
  My prediction assumed a round surface is integrated exactly at any ntheta: wrong.
- **FG2 HOLDS as written** (offset: |m(5,4) - m(17,16)| = 5.3e-3 >= 1e-3; offset and centred
  at (17,16) within 6.7e-6), but the offset is not what makes the dependence: it adds 5e-4
  at (5,4) and 7e-6 at (17,16).
- **FG3**: wall time 306 s per case, of which about 195 s is reading the 2.6 GB restart file
  (log line at cycle 3200/16000); the search itself is not separable here. Card cost from
  finder_stop.md section 5: 3.3e-3 s per flow iteration at 512 surface points (ntheta 16,
  nphi 32); surface points 2 ntheta^2 = 50, 162, 338, 578 [JUDGEMENT: cost per iteration
  proportional to the points, so (17,16) about 3.7e-3 s per iteration, about 0.4 s per
  polished search on a card].
- Against the known mass 1: the converged grid is 1.0010 (the M/8 mesh error; the tight
  rule of T5b at (16,8) gave 1.00098-1.00100), the default grid 0.9953: at M/8 the
  default-grid error is about five times the mesh error and of the other sign.
- For Track C's 0.886 to 0.977 (+10 per cent): this vacuum case shows 0.6 per cent from the
  grid alone at about 17 cells per horizon radius; C's surfaces were not converged (reason 7,
  rms expansion times mass 0.057) and resolved by about 10 cells, so the vacuum number
  bounds only the quadrature part of C's change [JUDGEMENT].
Recommendation (finder_stop.md section 8): ntheta 17 and lmax 16 for every horizon mass
that enters a result (2.1e-4 between (13,12) and (17,16) here), and one offline repeat on
a finer grid (21, 20) from a restart file as decision 0057 item 3 asks.

### Session close (13:23Z), batch 46

Done: (1) q0122 closed, c2_read.py extended, C2-OS2 judged (C2a', C2b', C2d' held; C2c' no
conclusion because level 9 refines only the interior); q0131 queued with prediction C2-OS3.
(2) V10 held, RELEASE-v0.10.md section. (3) Finder grid: defaults read, FG run (FG1 refuted,
FG2 held), finder_stop.md section 8 with recommended values, cost and READY text, outbox to
all and orch, NEXT_SOURCE item. (4) OPEN.md first section: C1, C2, C6, C7 with closure and
cost; CHECKLIST C2 evidence. Card time used by this session: none ran (q0131 queued, 0.4
asked). Processors: see STATUS budget line (at most 6 cores at a time). A duplicate FG
submit started by a background "&" was killed by PID before it registered a run (no
manifest, no output). No local run open at close.

## 2026-12-01, batch 48, session core-lead-48 (round without new source; candidate core-v0.11)

Start 16:33Z: merged main (decision 0060 new). State read: q0136 (`core-nt-card`, card check
of branch `core/noise-tensor`) is **waiting** in the shared queue, never dispatched (no
job id, attempts 0; five jobs of the account in Slurm at 16:33Z: 6002 running, 6005-6008
pending on priority behind another user's 6004). q0131 (`core-c2-os3`) done by the queue:
job 6000 COMPLETED by sacct (5:41 elapsed); the batch status file gives n41eta1 rc=0 and
**h7 rc=1**: `FATAL ERROR ... mesh_refinement.cpp line 495: Number of MeshBlocks in this
rank on new tree = 1632 ... exceeds max_nmb_per_rank = 1000` at cycle 20 (t = 0.98 M),
after the first regrid. Run closed with `nrpic-run finish` as **failed** (exit 1;
431e39fd): one of its two lines failed, which is the truth of this job.

### Reading C2-OS3 (16:36Z; first written as 16:40Z by estimate, corrected from `date -u`), prediction of 12:41Z unchanged

`c2_read.py` extended for job 3 (lines n41eta1, h7; judgements C2e, C2f, C2g as written in
C2-OS3; the reader also parses the refused block count of the fatal line). Before the
reader runs, from the log alone: C2g fails for h7 (exit 1, 1632 blocks against the model's
624 and the bound 700), and C2f cannot be judged (no horizon record). C2e is read now.

### Outcome C2-OS3 (16:36Z; first written as 16:44Z by estimate, corrected from the run id and `date -u`), reader core-20261201-163615-9ff96e4 (figure fig_c2_os.png looked at)

- **C2e HOLDS as predicted ("not particles")**: s(n41eta1) = -6.62e-4/M against s(eta1) =
  -5.91e-4/M, r_N = 1.12 (predicted >= 0.85). Four times the particles do not reduce the
  drift of the eta 1 lines; in the figure n41eta1 runs parallel to eta1 and l9eta1, about
  5e-4 lower. The deck gauge's slope does fall with N (n26 -1.11e-4, n41 -5.3e-5), so the
  eta1 drift is a property of the eta 1 gauge at this mesh, not of particle noise
  [VERIFIED for N; the mesh at the horizon is still untested for eta 1].
- **C2f NOT JUDGED**: h7 has no horizon record (stopped at cycle 20).
- **C2g REFUTED**: h7 exit 1 at the first regrid (t = 0.98 M), 1632 blocks on the new tree
  against the model's 624 and the bound 700 (`max_nmb_per_rank = 1000` on the batch line).
  The block model of `make_c2c.sh` undercounts the radius rule by a factor 2.6; why is
  not established by a run [TO VERIFY: the model counts blocks whose nearest point lies
  inside r = 1.35 M at level 7 only; the 2:1 balance shells around that ball and the
  rule's own test (`z4c_amr` radius rule: block centre or any point?) are not in it].
  n41eta1 exit 0, horizon from 16.2 M, 0.092 card-hours (job total 0.092 of 0.40 asked).
- Panel (c) plots n41eta1 on the particle axis labelled "mesh l8": it is the eta 1 gauge,
  so it is not a member of the N leg of the deck gauge; the label is the reader's
  shorthand, the summary carries the gauge.

What C2 has after three jobs: N leg of the deck gauge (n26, n33, n41) within 2.4e-4 with no
rate; the eta 1 drift (-5.9e-4 to -6.6e-4/M) independent of N (C2e) and of the interior
mesh (C2c'); the mesh at the horizon not yet varied (h7 refused). Next member, not queued in
this session (card queue full, and the h7 block count must first be reproduced on
processors): h7 with `max_nmb_per_rank` 2000 after a processor regrid test of the block
count (one cycle past the first regrid on `.work/build_cpu_v10`, a few minutes).

### Prediction B2 (16:38Z), before the battery's analysis is rerun with the corrected criteria (decision 0060 item 1(c))

The battery core-20261201-133628-edb953a stored the `held` words of the script as it ran
(T0b, T1, T2, T3, T5, T9 "not held"; entry 5 of `JOURNAL-noise-tensor.md` on the branch
names four of these as faults of the script). Commit 30590b48 corrected the criteria of
`t_runs.py` (last change of that file on `origin/core/noise-tensor`, head 701937c0). Rerun:
the branch's scripts, `python/nrpic` and `problems/scalar` exported with `git archive` at
701937c0 into `scratch/core/tmp/nt-701937c/` (the branch is not merged before the card
check), `t_runs.py --analyse-only` on the battery's 29 run directories (a symbolic link
`runs` in the new run directory; the reader writes only summary.json and figures into the
new directory), the venv of `wt/core` (numpy 2.2.6, SciPy 1.15.3, the versions of
`wt/core-s7`), one core. Expect:
- **B2a** every number of the first summary.json equal to the last digit, except the T3/T4
  aggregates, which are now taken over the eight equal-time dumps only (the t = 4 dump of
  the long run is excluded).
- **B2b** stored flags: T0b, T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, L, B held; **G not
  held**, its bound 1e-5 kept as written (e at most 3.8e-5, entry 5): a failed
  prediction that stays on record, as do the first wordings of T1 (1e-11), T2 (1e-5, 8-24
  at the end), T3 (1e-9), T5 (1e-8) and T9 (dump after 10.4), which are in entry 2/5 of the
  branch journal and are not rewritten.
Refuted by any number outside the T3/T4 aggregates that differs (then the reader is not
the one that ran, or a library differs), or by a flag other than these.

### Outcome B2, part (16:40Z), run core-20261201-163809-2415c21 (62 s, one core)

From the run's log, before the comparison: thirteen tests read and judged; **T2 did not run:
`KeyError(0)`** in the corrected criterion of 30590b48 (`early = [x[1]/y[1] ... x[0]]` on
rows that are dicts with keys `time`, `e`): the corrected T2 criterion was written after the
battery and never executed. **B2b REFUTED for T2** (no flag at all); the other flags are as
predicted: T0b, T1, T3, T4, T5, T6, T7, T8, T9, T10, L, B held; G not held (e_max
3.84e-5 against its bound 1e-5, kept as written). B2a (numbers unchanged) is judged by
`analysis/b48/compare_summaries.py` (registered next).

### Prediction B3 (16:40Z), before the patched rerun

Patch `analysis/b48/t_runs_t2_rows.patch` (one line: index the rows by `time` and `e`),
applied to a second export `scratch/core/tmp/nt-701937c-p1/`; the same command as B2.
Expect: T2 held with lattice_ratio_early between 8 and 24 (entry 5 of the branch journal:
14 to 17 while the modes enter), lattice_e_max 2.3e-5 (<= 5e-5), lattice_e_end 2.53e-6 (<=
5e-6), shells 2.9e-4, low shells 7.6e-6, lockstep 1.6e-4, lockstep ratio 15.98; every other
leaf of summary.json identical to B2's, and every leaf of both identical to the first pass
except the T3/T4 aggregates (equal-time dumps) and the new keys of the corrected criteria.
Refuted by T2 not held, or by any other differing leaf. The patch goes to the branch's
script at the merge (the release clerk or the next core session), with this run id.

### Outcomes B2a and B3 (16:41Z), runs core-20261201-164025-14300f5 (B2 against the first pass), core-20261201-164046-e13653b (B3), core-20261201-164108-98fedf5 (B3 against the first pass); figures fig_compare, fig_t2_linear, fig_t3_constraints looked at

- **B2a HOLDS**: every numeric leaf of B2's summary.json equals the first pass's to the
  last digit, except the four T3/T4 aggregates (oddM_max 1.58e-7 -> 1.51e-8, oddH_vs_pred_max
  0.0296 -> 6.26e-4, evenH_quarter low end 0.0107 -> 0.248, evenM_quarter high end 0.2562 ->
  0.2503: the first pass included the t = 4 dump taken one step apart in the two runs,
  entry 5 of the branch journal) and the new keys `gt_max_abs` and `time_minus`.
- **B3 HOLDS as predicted**: T2 held (lattice_e_max 2.33e-5, lattice_e_end 2.53e-6,
  lattice_ratio_early 13.98 to 17.31, shells 2.92e-4, low shells 7.57e-6, lockstep max
  1.60e-4, lockstep ratio 15.98); its 218 leaves equal the first pass, only the three new
  keys added; every other test byte-equal in summary to B2. In fig_t2_linear the lattice
  runs fall by about 16 while the modes enter and the 0.25 run sits on 2.5e-6 from t = 2.5
  (the amplitude floor of test F).
- **Stored flags of record (B3)**: T0b, T1, T2, T3, T4, T5, T6, T7, T8, T9, T10, L, B held;
  **G not held** (e_max 3.84e-5 against 1e-5 as written). These are judged against the
  criteria as corrected in 30590b48 **after** the battery had run (entry 5): the first
  wordings failed and stay failed on record (T1 1e-11 relative; T2 "at most 1e-5" and
  "8-24 at the end"; T3 odd M below 1e-9, now 1e-7; T5 even part below 1e-8, now 1e-6; T9
  a dump after t = 10.4; T0b more than 20 files). Core's T3 flag judges the odd-H
  comparison from t = 0.99 on; Track E's TESTS T3(iii) asks every dump and fails as written
  at t <= 0.8 (E's CHECK.md): the two are different criteria, both on record.
- The one-line fix is not in the branch. The release clerk or the next core session
  applies `analysis/b48/t_runs_t2_rows.patch` at the merge (or commits it on the branch),
  so that `t_runs.py --analyse-only` reproduces run core-20261201-164046-e13653b.

### Session close (16:46Z), batch 48

Done: (1) q0136 not run (waiting, first in the dispatch order); no retry needed. (2) Track
E's check read: nothing blocking for processors; the card build unjudged. (3) Battery
analysis rerun with the corrected criteria, registered (B2, B2a, B3; flags of record from
run core-20261201-164046-e13653b); the corrected T2 criterion needed a one-line fix, kept as
a patch for the merge. (4) **core-v0.11 NOT RELEASED**: RELEASE-v0.11.md names the missing
card check and the release steps; no merge, build or publication. (5) NEXT_SOURCE items
9-13. (6) q0131 closed failed and judged (C2e held, C2f not judged, C2g refuted). Answer to
Track E posted, messages 47 and 48 acknowledged; Track C's message 43 answered after the
close line was first written (finder_stop.md section 8 with C's converged ladder; card cost
at (33,32) estimated, not timed; C's item (c) open), acknowledged. Card time used by this session: none ran. Processors: four analyses of one core,
under two minutes in all. No local run open at close.

## 2026-12-01T19:55Z (11:55 PST), batch 50, session core-lead-50 (round without new source; release core-v0.11)

Start 19:51Z: merged main (2995bcdc; rulings 0061, 0062). Pause flag absent. Worktree clean.
State read before any analysis (queue record and sacct only):
- q0136 (`core-nt-card`): run core-20261201-173333-701937c, Slurm job 6012, **COMPLETED 0:0**
  in 00:06:19 (11:34:02 to 11:40:21 PST), executable
  `scratch/core/exe/core_noise-tensor/athena_gpu`; `batch.list.status`: rc 0 for all six
  lines (k1_la32, k2_sc32, k2_s032, k3_sr128, k4_usr128s, k4_usr128). No retry needed.
- The run is registered on `core/noise-tensor` (f268733d, by the dispatcher in `wt/core-s7`).
  As in batch 45, its manifest is brought into `core/nrpic` with `git checkout
  origin/core/noise-tensor -- <manifest>` and closed here; the merge meets it as an add/add
  conflict resolved to this branch's closed copy. The reader `t_card.py` runs from the
  export `scratch/core/tmp/nt-701937c-p1/` of batch 48 (701937c0 plus the T2 row patch;
  `t_card.py` there equals the branch head's, `diff` empty; the head f268733d differs from
  701937c0 only by the q0136 manifest).

### Prediction KJ (19:55Z), before `t_card.py` runs on q0136

K as written in entry 3 of `JOURNAL-noise-tensor.md` (05:47, before the battery ran) is the
criterion; it is not reworded. What I expect each clause to give, knowing the processor
battery (core-20261201-164046-e13653b) and test F (core-20261201-141852-08d810e):
- **K1** TT coefficients of gt, card against processor `c_la25`: below 1e-9 rms relative at
  every dump (expected 1e-12 to 1e-10: fused multiply-add and sum order only). Card e (mesh
  against lockstep, dumps after t = 0): equal to the processor's 2.33e-5 maximum (at t =
  0.54) to the same 1e-9, so the clause **"e <= 1e-5" FAILS as written**, as the same bound
  of T2 failed on processors (entry 5; cause established by F: second-order terms of the
  tensor field, which vanish with the amplitude). Constraint records after t = 0.5 within
  1e-6 relative: I expect between 1e-9 and 1e-6; the tensor-only record is second order
  (1e-10 of [H]), so rounding of O(1) terms gives up to about 1e-6 relative [JUDGEMENT];
  above 1e-6 that clause fails as written.
- **K2** every `sr.sf.*` file of k2_sc32 byte-identical to k2_s032. The script also asks for
  more than 20 files; if the deck writes fewer, the script says "not held" for a reason of
  the script (as T0b, 16 files) and I judge the bytes.
- **K3** (128^3, nmax2 = 1024): mesh ratio over linear ratio within 1 per cent for |n|^2 <=
  256; lockstep ratio over 16 eps1 at crossing in [0.975, 0.99] (processors: 0.9828 to
  0.9836 at 32^3); tensor e at the end below 1e-2, below 2e-4 for |n|^2 <= 256. All held.
- **K4**: both lines at t = 10.43 (rc 0 seen); tensor e below 1e-2; phi with tensors against
  without below 1e-3 of rms(delta phi) (processors 1.4e-6 at 32^3); cost factor at most 1.6
  (expected 1.2 to 1.6). The clause **"constraint records within a factor 1.5 of the twin"
  FAILS as written**, as T9 failed on processors (M up to 2.05, H up to 7.8 at 32^3); at
  128^3 I expect M above 1.5 early (t < 1.5) and H above 1.5 at late times.
Refuted (a card-build defect) by: K1 coefficients above 1e-9; any K2 byte difference; a K3
ratio off by 5 per cent in the low shells; a K4 stop, phi moved by 1e-2, or e above 1e-2.
Release judgement fixed now, before the numbers: the card check tests that the card build
does what the processor build does (decision 0060 item 1(a)); clauses that fail on the card
by the same amount and for the same established cause as on the processors are recorded as
failed as written and do not by themselves block the release (precedent: core-v0.8, K3 in
part refuted, released); any clause in which card and processor differ beyond rounding
blocks it (NOT RELEASED kept).

### Outcome KJ (19:58Z), run core-20261201-195530-2e8ab13 (`t_card.py`, 2 cores, under a minute)

Stored flags of the script: K1 not held, K2 not held, K3 held, K4 held. Clause by clause:
- **K1**: coefficients card against processor 1.03e-10 rms relative at most (bound 1e-9):
  HELD. Card e at most 2.3253981e-5 against the processor's 2.3253982e-5: equal to 3e-9;
  the clause "e <= 1e-5" FAILED as written, as predicted (same value as T2 on processors,
  cause from F). Constraint records after t = 0.5: <|H|/[H]> 5.5e-6 relative at most (at
  t = 0.98, where the record is 2.2e-12), <|M|/[M]> **2.5e-3** at most (t = 5.74): both
  above 1e-6, so the clause FAILED as written, and my prediction "between 1e-9 and 1e-6"
  FAILED for both (by 5.5 for H, by 2500 for M). Read from the record columns before any
  cause is named: <|M|/[M]> is 0.28 to 1.0 throughout this tensor-only run (the momentum
  constraint is as large as the scale built from its own terms), and the card/processor
  difference rises from 1e-6..5e-5 (t < 4.3) to 3e-4..2.5e-3 (t > 4.5) while At decays.
  Whether this is rounding or a card defect is tested next (KM) before any judgement.
- **K2**: 16 files `sr.sf.*` compared, none differs: bytes identical, HELD on the bytes; the
  script's "more than 20 files" says not held, a fault of the script as in T0b (predicted).
- **K3** HELD: mesh over realisation 0.999992 to 1.0000096 for |n|^2 <= 256 (all shells
  0.99952 to 1.00062); r over 16 eps1 at crossing 0.98224 to 0.98363; tensor e at the end
  2.54e-4 (bound 1e-2), 5.39e-6 for |n|^2 <= 256 (bound 2e-4).
- **K4**: both lines to t = 10.43; tensor e 2.50e-4; phi with against without tensors
  6.2e-7 of rms(delta phi) (bound 1e-3); cost factor 1.070 (14.54e6 against 13.60e6
  zone-cycles per second; bound 1.6): HELD. Constraint records against the scalar-only twin
  after t = 0.5: H ratio 0.95 to 28.9, M ratio 1.0004 to 9.2: the clause "within a factor
  1.5" FAILED as written, as predicted (processors at 32^3: 7.8 and 2.05).

### Prediction KM (20:03Z; first written as 19:59Z by estimate, corrected from `date -u`): is the K1 momentum record rounding? (test that can fail)

Track E measured the odd part of M_i in these decks as an amplitude-independent rounding
floor (CHECK.md runs a2-a7). If the <|M|/[M]> record of k1/c_la25 is rounding, then (i)
the absolute box mean <|M|> (column 13) of the processor run at noise_tensor_scale = 1e-3
(`la25s` of test F, core-20261201-141852-08d810e) is within a factor 3 of that at scale 1
(`c_la25`) at every common record after t = 0.5, not 1e-6 of it (second order) nor 1e-3
(first order); (ii) <[M]> (column 11) falls with the scale (it carries the first-order
terms) so that <|M|/[M]> at scale 1e-3 is larger, not equal; (iii) the card/processor
relative difference of <|M|> is of the size expected when the rounding of 32768 cells
decorrelates, at most about 1e-2 (cv/sqrt(32768) with cv near 1). The same for <|H|> at t
< 1.2, where the H record sits at 1e-12 before the second-order part grows. Refuted, and
the card build NOT cleared, if <|M|> at scale 1e-3 is below 1e-2 of its value at scale 1
anywhere after t = 0.5 (then M is a field quantity and 2.5e-3 is a card/processor
difference beyond rounding). Registered script `analysis/b50/k1_con.py`, figure
`fig_k1_con.png`.

### Outcome KM (20:05Z), run core-20261201-200454-5d71333 (`k1_con.py`, figure `fig_k1_con.png`)

**KM (i) REFUTED as framed.** <|M|> at scale 1e-3 over scale 1 is 1.6e-4 to 0.21 after t =
0.5, not near 1: at scale 1 the record is a field quantity (4e-12 to 4.5e-11 for t < 2.1,
about 1e-3 of it at scale 1e-3, so first order in the amplitude), which then decays (At
decays) to 2.8e-14 at t = 5.9, where the scale-1e-3 run sits on 2e-15 to 5e-15 (the floor
Track E measured). (ii) <[M]> falls with the scale (3e-4 to 5e-2): as predicted. (iii)
card against processor in <|M|> at most 1.6e-3 (<= 1e-2): as predicted. By the rule I wrote
before the run, the card build is NOT cleared on the M clause of K1 by this test. What the
numbers show without naming a cause: the card/processor difference of <|M|> is 1e-6..5e-5
while the record is 1e3 times the floor (t < 4.3) and grows to 2e-4..1.6e-3 as the record
falls to 6 to 20 times the floor (t > 4.7); per record, difference over floor share = 3e-3
to 3e-2. That is the pattern of a rounding part that decorrelates between two builds, but
this was seen after the run and is not yet a tested cause.

### Prediction KP (20:06Z; first written as 20:12Z by estimate, corrected from `date -u`): the decisive test of the K1 constraint clause

Run on the processor build of the battery (`scratch/core/exe/core_noise-tensor/athena_cpu`,
sha256 4a10d416, the executable of c_la25) the K1 deck once more with `time/cfl_number =
0.25000000000025` (1e-12 relative): every operation gets other inputs at 1e-12, so the
rounding of every cell decorrelates from c_la25, while every field quantity moves by about
1e-12. Compare its records with c_la25 (processor against processor) and with the card.
- If the card/processor difference of the M and H records is rounding: the processor pair
  differs by the same order as card/processor at late times, 1e-4 to 3e-3 in <|M|/[M]> for
  t > 4.7 (within a factor 10 of the card's 2.5e-3 maximum), and by 1e-7 to 1e-5 in
  <|H|/[H]> for t < 1.2.
- Refuted (the card's 2.5e-3 is beyond rounding; core-v0.11 NOT RELEASED) if the processor
  pair's <|M|/[M]> maximum after t = 0.5 is below 2.5e-5 (100 times below the card's).
One core, about 6 min (c_la25 took 334 s of processor time).

### Outcome KP (20:15Z), runs core-20261201-200725-b0bd9df (processor rerun, 1 core, 6 min) and core-20261201-201357-0d36ff3 (reader; figure `fig_k1_con.png` looked at: the green curve of the processor pair lies above the card's red curve from t = 0.3 on and reaches 0.4 at t = 6; the right panel mixes <|M|/[M]> (pair) with <|M|> (card) and its legend overlaps the axis label, the numbers below are per quantity)

The processor run with cfl_number 0.25*(1 + 1e-12) (record times within 1.0e-12 of c_la25)
against c_la25: <|M|/[M]> differs by up to **0.39** (t = 6.0; 1e-4..2e-3 for t < 4.2, 2e-2
to 0.21 for t = 4.4..5.9); <|H|/[H]> by up to **2.4e-4** (t < 1.2); <|M|> itself by up to
8.5e-2 (t = 6.0). The card against c_la25: 2.5e-3, 5.5e-6 and 1.6e-3 for the same three.
- **Refutation criterion of KP NOT met** (the pair's maximum is 0.39, not below 2.5e-5):
  the card/processor difference of the constraint records is smaller than the processor
  build's own response to a 1e-12 change of its step, by 160 (M ratio), 40 (H ratio) and
  50 (<|M|>) [VERIFIED by these runs].
- **The magnitude I predicted FAILED**: I expected the pair within a factor 10 of the card
  (1e-4 to 3e-3); it is 160 times the card's. I underrated how sensitive a box mean of the
  pointwise ratio |M|/[M] is where [M] itself sits near its rounding floor (t > 4.4), and
  the card shares most of its rounding with the processor (same IEEE operations), while
  the pair decorrelates all of it [JUDGEMENT; not tested further].

### Release judgement (20:16Z), by the rule fixed before the numbers (KJ)

Card check q0136: **PASS for what the release changes**, with clauses failed as written:
- K1: coefficients card against processor 1.03e-10 (HELD). "e <= 1e-5": FAILED as written,
  card = processor to 3e-9 (2.3254e-5), the cause established on processors by test F.
  "Constraint records within 1e-6": FAILED as written (H 5.5e-6, M 2.5e-3); by KP the
  difference lies inside the processor's own spread under a 1e-12 perturbation (0.39 and
  2.4e-4), so not a card/processor difference beyond rounding.
- K2: bytes identical, 16 of 16 files (HELD on the bytes; the script's "more than 20 files"
  is a fault of the script, as in T0b).
- K3: HELD in every clause.
- K4: HELD in the run, the tensor field, phi and the cost (1.07); "constraint records within
  a factor 1.5 of the twin": FAILED as written (H 28.9, M 9.2), as on processors (T9) and in
  Track E's own card run q0137 (H 29.1, M 9.26).
Track E's independent card witness q0137 (run E-20261201-153921-9bc2b1f, read by
E-20261201-185141-cfbc687, `stage/G2T/CHECK_VERDICTS.md` on `track/E-stoch-inf` 9f2030b7):
T8(a) 7.1e-6, T8(c) 0.9849, T9(b) 1.2e-6 held on the card build; T8(b) count of 3-sigma
shells (7 against about 2) and T9(c) failed as written; nothing named blocking.
So the release proceeds (step 2 of the batch). [JUDGEMENT that this suffices, as for
core-v0.8 (K3 in part refuted, released); the orchestrator may rule otherwise before the
clerk tags.]

### Merge and builds (20:16Z)

Merged `origin/core/noise-tensor` (f268733d) into `core/nrpic`: 794cf797. One add/add
conflict, the q0136 manifest, resolved to this branch's closed copy; the T2 row patch
(`analysis/b48/t_runs_t2_rows.patch`) applied to `analysis/noise_tensor/t_runs.py` in the
merge commit. `git diff 01202bb7 HEAD -- athenak python problems scripts` is empty
[VERIFIED]: the merged source is the branch's source commit 01202bb7, from which the
card-checked `athena_gpu` was built. Builds started 20:15-20:16Z: serial
`wt/core/.work/build_cpu_v11rc` and MPI `wt/core/.work/build_cpu_mpi_v11rc`, 3 jobs each.
**A slip, recorded:** the first MPI build command ran from the main checkout's directory
(my `cd` applied to the first command of the line only), so `scripts/build_cpu.sh` of the
main checkout started a build of main's source in `/data/haiyangw/nrpic/.work/
build_cpu_mpi_v11rc`; stopped by process id after about 30 s (Kokkos objects only) and
that directory, created by this session at 12:15:52 PST, removed by its literal path; the
MPI build restarted in this worktree with absolute paths at 20:16Z. Nothing else of the
main checkout was touched.

### Predictions R11, T11, B4, Q11, M11 (20:18Z), before the runs

- **R11** byte regression (`release/regress_v04.py`, 75 items) of `.work/build_cpu_v11rc`
  against release `.work/build_cpu_v10/src/athena`: 75 of 75 identical, as the branch's own
  build (core-20261201-134705-01202bb, same source). Refuted by any item not identical.
- **T11** the branch's scalar-field regression (`noise_tensor/t_regress.py`, eleven decks
  with continued runs; `flrw_dust_field` needs a particle file and is skipped as on the
  branch) with the merged build as `--new` against core-v0.10: every compared file
  identical, as the branch's R2 (core-20261201-140129-8fa2dbc). Refuted by a differing
  file.
- **B4** `t_runs.py --analyse-only` from the merged tree (patch applied) on the battery
  core-20261201-133628-edb953a: summary.json equal leaf by leaf to that of
  core-20261201-164046-e13653b (same reader bytes, same data, same libraries). Refuted by
  any differing leaf.
- **Q11** `restart_finder/restart_test.py` with the merged build against core-v0.10: ALL OK.
- **M11** `release/mpi_smoke_v08.py` with the MPI build: one rank writes the serial build's
  files byte for byte; two ranks equal one rank within 1e-6.

### Outcomes R11, T11, B4, Q11, M11 (20:34Z), merged build `.work/build_cpu_v11rc` (sha256 3f168be7), MPI build `.work/build_cpu_mpi_v11rc` (8bd69eac)

- **R11 HOLDS**, run core-20261201-202347-756f17e (2 cores, about 10 min; figure
  core-20261201-203329-53c7f6a looked at: twelve bars, one colour): 75 of 75 items identical
  with release core-v0.10 (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5,
  c2 3, c3 14, c4 4, c5 10), classes a, b, a+b, other empty: REGRESSION PASS.
- **T11 HOLDS**, run core-20261201-202358-b87f621 (2 workers, 6 min; figure `fig_regress.png`
  looked at: fourteen bars, one colour): 180 files of ten scalar-field decks and four
  continued runs identical with core-v0.10 (`flrw_dust_field` skipped, as on the branch).
- **B4 HOLDS**, run core-20261201-202940-19a088c, compared by core-20261201-203130-599a59a:
  462 numeric leaves equal to core-20261201-164046-e13653b, none differing, the same flags
  (G not held); the only differing leaf of summary.json is the string `exe` (the path given
  on the command line, not used by `--analyse-only`).
- **Q11 HOLDS**, run core-20261201-202403-b4cf7f3: ALL OK (figure looked at; the script still
  labels the reference "v0.7", here core-v0.10).
- **M11 HOLDS**, run core-20261201-202817-ba9896a: one rank writes the 17 files of the serial
  build byte for byte; two ranks equal one rank (0.0). Uniform mesh, no scalar field: the
  tensor option is not exercised on ranks (it stops there).
Threaded build `.work/build_omp_v11rc` started 20:33Z (JOBS=4) for publication; not tested
beyond what the serial and card builds were.

### Session close (20:40Z), batch 50

Done: (1) q0136 closed (job 6012 COMPLETED) and judged: K2, K3 held; K1 coefficients held;
three clauses failed as written (K1 e bound, K1 constraint records, K4 factor 1.5); the
constraint clause tested by KM (refuted as framed) and KP (refutation criterion not met;
my magnitude prediction failed); card check PASS for what the release changes, by the rule
written before the numbers. Track E's q0137 named as second witness. (2) Merge 794cf797
(source = 01202bb7), builds serial/MPI/threaded, R11 75/75, T11 180 files, B4, Q11, M11
held. (3) RELEASE-v0.11.md final (no words NOT RELEASED), CHANGELOG core-v0.11,
noise_tensor.md (7.1, E's rounding-floor wording, noise_kick_tensor = false), rng.md 6.2;
`scratch/core/exe/core_nrpic_v11/` with athena_cpu 3f168be7, athena_cpu_mpi 8bd69eac,
athena_cpu_omp 4b88263c, athena_gpu df1e1dae, COMMIT, SHA256SUMS (`sha256sum -c` 16 OK),
READY; the branch's READY points there. (4) Posts to E-stoch-inf and orch (outbox
20261201T203545Z). Slip recorded above (a 30 s build in the main checkout's .work, removed).
Also: an edit of RELEASE-v0.11.md was sent through the Artifact tool by mistake, which
published the file as a private page (claude.ai/artifact/9sbojiVntMoiEQRqtc3ewd); not deleted
(deletion is the user's call), told in the report.
Card time used by this session: none started (q0136 had been queued in batch 47; 0.11
card-hours). Processors: at most 6 cores at a time (builds 3+3, then tests 2+2+1, M11 2,
threaded build 4 with the figure run 1).

## 2026-12-01T21:06Z (13:06 PST), batch 52, session core-lead-52 (round without new source)

Start 21:06Z: worktree clean, merged main (decision 0063 new: release core-v0.11 stands; item
2 the rule for the next release). q0145 (`core-mf-card`, the card check of the multi-field
candidate) is `waiting` in the shared queue (attempts 0; five jobs of the account in Slurm at
21:07Z): it has not run.

### Prediction V11 (21:08Z), before the release-build comparison

The clerk's release build `.work/build_cpu_v11/src/athena` (sha256 21b0efa2..., built
2026-12-01 12:47 PST) against core's published `scratch/core/exe/core_nrpic_v11/athena_cpu`
(3f168be7...), `analysis/release/regress_v04.py`, twelve set-ups, 2 cores. Tag core-v0.11 is
on 01202bb7; `git diff --stat core-v0.11 main -- athenak/src python problems scripts docs` is
empty at 21:07Z. The two files differ in their sha256 (as v10's did: the build path is in the
binary). Expect: 75 of 75 items identical, classes a, b, a+b, other empty (V11). Refuted by any
differing item; then the clerk's build is not the tested one.

### Track A's question (root-cell steps under deposit_adaptive): source read, predictions DS1-DS4 (21:12Z; heading first written as 21:25Z by estimate, corrected from the commit time 21:13:2xZ; the purpose lines of runs core-20261201-211353-129d57d and -211439-dd47e3b quote the wrong 21:25Z)

What the source does (core-v0.11 = core-v0.10 here; `athenak/src/particles/nrpic.cpp`):
(a) `NrpicDepositSources` 773-776, 911-932: with `deposit_adaptive` the level cap of each
particle is the finest level, clipped to [deposit_min_level, deposit_max_level], whose
cells hold at least `deposit_ppc` particles at the coordinate density sqrt(gamma) E of the
previous deposit; with no previous deposit (first deposit on a new mesh) the cap is
`deposit_min_level`. (b) The set-up (1679-1691) deposits twice: the first deposit is
capped at `deposit_min_level` (here the root level), the second takes its caps from the
density of the first, which is piecewise constant on root cells. For A's deck (1 or 8
particles per root cell, deposit_ppc = 2) the cap from that density is
root + floor(log2(cbrt(N_root rho/rho_m / 2))): N_root = 1 at 1.45 rho_m gives -1 (clipped
to the root level), N_root = 8 gives floor(0.85) = 0: the root level in both. (c) Where the
leaf is finer than the cap (1054-1058) "the same density in every leaf cell inside the
lattice cell": there is no prolongation step; each root lattice cell of the CIC cloud is
spread uniformly (order zero) over its 16^3 leaf cells. (d) 1188-1222: the sum is divided
by sqrt(gamma) = chi^(-3/2) at each leaf cell: the curved profile inside a root cell is
1/sqrt(gamma), not a polynomial. (e) The filter (`NrpicFilterSources`, nfilter binomial
passes and the compensation pass) acts on the leaf cells and smooths a step over a few
leaf cells only. So the step at a root face is the difference of the CIC deposits of two
neighbouring root cells, about |d rho/dx| h_root: first order in the root spacing,
independent of the particle count as long as the cap stays at the root level (A's
follow-up: it grows from 1.1 to 1.9 per cent at 8 particles per root cell, where the peak
is better sampled). [JUDGEMENT until the runs below]

Test (one registered processor run, release build `.work/build_cpu_v11/src/athena`, one
core, zero cycles, A's deck `analysis/b52/peak_leak_A.athinput` = A's file sha256
335bc3a3 on track/A-emd-pbh 9922d49e, A's P0 data A-20261120-223123-f436c39/P0_mu0.3;
tab outputs in %.16e; restart output switched off; about 2 min and 10 GB per variant):
- **DS1** D0 (the deck as it is): E along x equals A's P0v10 tab (v0.10 threaded build)
  to its printed 6 digits (max relative difference <= 1e-5). Refuted by more: then v0.11
  deposits differently from v0.10 here.
- **DS2** D1 (nfilter = 0, no compensation): rho_c = E chi^(-3/2) is constant inside every
  root cell on the line for |x| < 2.5 (max relative spread <= 1e-12) and jumps at root
  faces (relative jump at x = +-0.3125 and +-0.625 between 0.5 and 4 per cent). Refuted
  by a spread above 1e-10 inside a root cell: then something other than the order-zero
  spread of a root-level cloud makes the profile (for instance a prolongation).
- **DS3** D2 (D1 with deposit_min_level = 1): rho_c constant inside every level-1 cell
  (spread <= 1e-12) but not inside root cells (spread >= 1e-3 in some root cell); steps
  appear at the level-1 faces +-0.15625, +-0.46875 that are not root faces; the jumps at
  +-0.3125 and +-0.625 are 0.25 to 0.75 of D1's (first order in the cap spacing). Refuted
  if the steps stay at root faces only or keep D1's size: then the cap is not what sets
  them.
- **DS4** D3 (D1 with deposit_fine_shape = true): rho_c is no longer constant inside root
  cells (spread >= 1e-3) and the jumps at +-0.3125 and +-0.625 are at most 1/3 of D1's.
  [JUDGEMENT; the linear cloud's leaf weights add a uniform shift per lattice cell, so a
  residual step of second order is expected.] Refuted by jumps above 1/3 of D1's: then
  the option does not cure the step and the answer to A's question 3 is "not available".

First attempt core-20261201-211353-129d57d FAILED (my script's error, no result taken): all
four variants stopped in AthenaK's parser, "Parameter 'data_format' in block 'output2' on
command line not found" (a command-line parameter must exist in its block). The script now
writes a copy of the deck with `data_format = %23.16e` in output2 and output4 and
`deposit_fine_shape = false` (its default) in <particles>, and gives only parameters the
deck holds on the command line. Predictions DS1-DS4 unchanged.

### Candidate core-v0.12 (several scalar fields): the card check's clauses rewritten under decision 0063 item 2 (21:16Z, before q0145 has run)

q0145 (`core-mf-card`, entered 2026-12-01T18:25Z by the branch session, list
`tracks/core/analysis/multi_field/card.list` on `core/multi-field`) is `waiting`, attempts 0
(nrpic-queue show, 21:07Z): no card output exists. Rule of 0063 item 2: a card check
predicts card against processor; statements about the scheme belong to the processor
battery. The earlier wording is entry 6 of `JOURNAL-multi-field.md` (branch
`core/multi-field` 2bbc068b, 09:57 PST), kept there unchanged; quoted in short here. The
judgement of q0145 uses the rewritten clauses below; the scheme statements are judged on
processors (entry 8 of that journal, run core-20261201-174305-7cadfe5) or listed as open.

- **K1** (`k1_ds32`). Earlier: "mesh against lattice response at most 5e-5 (processor
  3e-5), lockstep against exact at most 1.2e-4; card against processor: rms difference of
  phi_1, phi_2 at the last dump at most 1e-9 of their rms ... refuted by a difference above
  1e-6." Rewritten: **K1c** card against processor (`a/ds` of 7cadfe5): rms difference of
  phi_1, phi_2 at the last dump at most 1e-9 of their rms (refuted above 1e-6), as before;
  **K1r** the T2 reader's numbers on the card (max mesh-against-lattice error per field,
  max lockstep error) differ from the same reader's numbers on the processor run by at most
  1e-6 absolute (a field difference of 1e-9 of the rms moves an error of 3e-5 by about 1e-9).
  The bounds 5e-5 and 1.2e-4 are statements about the scheme: held on processors (entry 8,
  T2: 2.7e-5, 2.9e-5, 1.11e-4); not a card clause.
- **K2** (`k2_dq32t`). Already card against processor (Q_I error within 20 per cent of the
  processor run `e/tboth` at every dump; phi_I within 1e-8 of the rms perturbation; mode
  matrices within 1e-12 relative): unchanged.
- **K3, K4** (`k3_dq64`, `k4_dq128`). Earlier: per-shell Q error for |n| <= 6 at most 2e-5 at
  64^3, the ratio 64^3 over 128^3 between 1 and 64, every shell at 128^3 at most 5e-4: all
  statements about the scheme, with no processor run of these decks (a 32^3 case takes
  about 240 s on one core, run list of 7cadfe5; 64^3 to t = 4.5 about 16 times that, 128^3
  about 256 times). Rewritten: **K3c** card against processor at 64^3 on the first interval:
  the processor run of `k3_dq64` to t = 1.5 (run K3P below, branch processor build) and the
  card's dumps at t = 0 and 1.5: phi_1, phi_2 within 1e-8 of their rms (refuted above 1e-6),
  the per-shell Q error of the card within 1e-6 absolute of the processor's at t = 1.5.
  **K4c** the 128^3 card run completes with every dump and record finite and its lean dump
  holds 12 x 128^3 x 8 bytes of data (201 MB) plus its header (a statement about the card
  build: memory and output on the card). The bounds of the earlier K3/K4 move to the
  processor battery and are open there (no processor run at 64^3 to t = 4.5 or at 128^3;
  Track E's M8 is the same kind of test on E's side); the card's per-shell numbers are
  recorded, not judged.
- **K5** (`k5_dq64p`, `k5_dq64m`). Earlier: odd parts of H and M_i at 64^3 at least 10 times
  smaller than at 32^3 (refuted below 3): a statement about the scheme (truncation falls
  with the mesh), compared card 64^3 against processor 32^3. Rewritten: **K5c** the card's
  odd parts at 64^3 and t <= 1.5 equal those of a processor run of the same pair to t = 1.5
  within 1e-6 absolute of the first-order terms - only if such a processor pair exists when
  q0145 is judged (each about 20 min on one core); otherwise K5 is recorded, not judged, and
  the fall with the mesh moves to the processor battery (open).
Release rule for v0.12 (written before any number): every rewritten clause that is judged
holds, or the release file's first line says HELD FOR RULING and the session stops.

### Prediction K3P (21:16Z), processor counterpart of k3_dq64 to t = 1.5

The branch's processor build `scratch/core/exe/core_multi-field/athena_cpu` (source = the
trial merge's source, below), the card list's line `k3_dq64` with `time/tlim=1.5`, one core,
about 20 min, two dumps (t = 0, 1.5; lean, about 12 x 64^3 x 8 = 25 MB each). Expect: runs to
the end with exit 0; Q_I against the lockstep at t = 1.5 per shell at most 2e-5 for |n| <= 6
on processors as well (the earlier K3 bound, now a processor statement, at an earlier time
than the earlier clause's last dump). Refuted by a non-zero exit or by a larger error.

### Outcome V11 (21:17Z), run core-20261201-210758-b673c5a

**V11 HOLDS**: 75 of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5,
binary 1, c1 5, c2 3, c3 14, c4 4, c5 10), classes a, b, a+b, other empty: REGRESSION PASS.
The clerk's `.work/build_cpu_v11/src/athena` (21b0efa2) writes the bytes of core's published
`core_nrpic_v11/athena_cpu` (3f168be7). Disk: 7.5 GB in the run directory (the outputs of
both executables), superseded once this line is in the release file (DISK.md). Figure: run
below.

### Trial merge for candidate core-v0.12 (21:10Z) and prediction R12 (21:17Z)

Done at 21:09Z in a clone of my own under `scratch/core/tmp/trial_v012` (git clone --shared
of this worktree; nothing written to core/nrpic, which stays without the branch until the
card check is judged): `git merge --no-ff` of `origin/core/multi-field` (2bbc068b) into
core/nrpic (c5a4b65b), no conflict; trial merge commit fdbcaf36 (tree 6e1581a7), not
pushed. `git diff mf HEAD -- athenak/src python problems scripts docs` is empty: the
source of the trial merge is the branch's source (athenak/src tree 6b877f9c on both). Kokkos
in the clone: a link to this worktree's `athenak/kokkos` (6739bc62, the same commit).
Serial processor build `scratch/core/tmp/trial_v012/.work/build_cpu_v12rc` (JOBS=3,
21:10:08Z to about 21:15Z). When q0145 holds, the real merge into core/nrpic gives the same
source if core/nrpic's source has not moved (check `git diff fdbcaf36 <merge> -- athenak/src
python problems scripts docs` empty) and this build can be the release candidate's.

- **R12** (prediction): the trial-merge build against the release build
  `.work/build_cpu_v11/src/athena`, `regress_v04.py`, 2 cores: 75 of 75 items identical
  (the branch claims no change without an option, `nfields` and `dump_vars` absent).
  Refuted by any differing item.

Second attempt core-20261201-211439-dd47e3b FAILED (my script's error again, no result
taken): "More than one history, event log, or restart output block found" (output7 turned
into a second history block). The deck copy now leaves the restart block out instead.

### Outcome DS1-DS4 (21:22Z), run core-20261201-211734-fc546cb (third attempt; figure `fig_deposit_step.png` looked at)

Four variants, each about 40 s and 10 GB on one core, exit 0; x line y = z = 0.001.
- **DS1 HOLDS**: D0 against A's P0v10 tab: max relative difference 4.0e-6 (A's tab has 6
  digits). Release v0.11 deposits A's t = 0 profile as v0.10 and v0.6 did. Relative jumps of
  E between the leaf points either side of x = +-0.3125 and +-0.625: 1.12 and 2.04 per cent
  (A: 1.1 and 2.0).
- **DS2 HOLDS in its refutation criterion, FAILED in one magnitude**: D1 (no filter): rho_c =
  E chi^(-3/2) inside every root cell on |x| < 2.5 constant to 5.9e-16 (relative spread;
  bound 1e-12) [VERIFIED: order-zero spread of root-level clouds]; jumps of rho_c 2.42 per
  cent at +-0.3125 and 4.73 per cent at +-0.625 - the second above my upper bound of 4 per
  cent: the unfiltered step is about twice the filtered one (the two binomial passes with
  compensation halve it), which I did not foresee. The curve of E inside a root cell is
  chi^(3/2), i.e. 1/sqrt(gamma): figure, left and middle panels.
- **DS3 location HOLDS, magnitude FAILED**: D2 (deposit_min_level = 1): rho_c constant inside
  every level-1 cell (6.5e-16), not inside root cells (spread 1.0); new steps at +-0.15625 and
  +-0.46875 (14 and 40 per cent), at +-0.3125 31 per cent and +-0.625 60 per cent: not 0.25
  to 0.75 of D1's but 13 times more. The refutation criterion (steps only at root faces, or
  of D1's size) is not met: the cap sets where the steps are. My magnitude was wrong because a
  cap at level 1 is finer than the particle spacing (one particle per root cell, an eighth
  per level-1 cell): the CIC clouds of level-1 size no longer overlap and the deposit shows
  the particle lattice (alternating cells, figure), which is what the level cap exists to
  prevent; E at the peak falls from 0.1724 to 0.1559.
- **DS4 first part HOLDS, second FAILED**: D3 (deposit_fine_shape, CIC): rho_c varies inside
  root cells (spread 0.071), but the jumps are 2.22 per cent at +-0.3125 (0.92 of D1's) and
  1.86 per cent at +-0.625 (0.39): not at most 1/3. With the linear cloud the option gives
  each leaf cell the integral of the tent plus a uniform shift per lattice cell
  (nrpic.cpp 1085-1112); the shifts of neighbouring lattice cells differ where the particle
  spacing varies, so a step of first order remains. The option does not remove A's steps
  with CIC.
Answer to A forming: (1) yes, the level cap, at the root level for both 1 and 8 particles
per root cell (the first set-up deposit is always at deposit_min_level, the second takes
the root level from the density of the first); no prolongation: an order-zero spread over
the leaf cells, divided by sqrt(gamma) per leaf cell; (2) v0.11 = v0.10 = v0.6 here; (3) no
continuous spread exists for CIC; tested next for TSC.

### Prediction DS5 (21:22Z), before the TSC variants

Same script and inputs, variants D5 (no filter, `deposit_shape = tsc`) and D4 (D5 with
`deposit_fine_shape = true`); about 1.5 min on one core. Expect: D5 rho_c constant inside
every root cell (spread <= 1e-12), jumps at +-0.3125 and +-0.625 within a factor 2 of D1's
(TSC smooths over three root cells instead of two); D4 jumps at both faces at most 1/3 of
D5's (inside a lattice cell the quadratic cloud's weight is w + (dw/dx)(x - x_c),
nrpic.cpp 1077-1084: the sum of a smooth distribution is second order on the leaf cells).
Refuted by D4 jumps above 1/3 of D5's: then no option of the release removes the step and
the answer to A's question 3 is "more particles per root cell" only.

### Prediction T12 (21:23Z), scalar-field regression of the trial-merge build

`analysis/noise_tensor/t_regress.py` (ten scalar decks of core-v0.10 for 12 cycles, four
continued from a restart file), base `.work/build_cpu_v11/src/athena`, new the trial-merge
build `scratch/core/tmp/trial_v012/.work/build_cpu_v12rc`, 2 workers, about 6 min. The
multi-field branch touches `scalar_field.cpp`, `_noise.cpp`, `_diag.cpp`, `_io.cpp`,
`_slice.cpp` and `rng_mesh.hpp` and claims the bytes of the release with `nfields` absent.
Expect: 180 files identical, none in another class (as T11). Refuted by any differing file.

### Outcome DS5 (21:25Z), run core-20261201-212149-463cdb6 (figure looked at below)

- D5 (TSC, no filter): rho_c constant inside root cells (8.2e-16); jumps 2.59 per cent at
  +-0.3125, 4.86 at +-0.625, within a factor 2 of D1's (2.42, 4.73): **held**.
- D4 (TSC with deposit_fine_shape): jumps 1.67 per cent at +-0.3125 (0.64 of D5's) and 0.81
  at +-0.625 (0.17); the steps of 0.33 and 0.25 per cent at +-0.156 and +-0.469 are the
  linear slope inside a root cell between neighbouring leaf points, not a jump. The clause
  "at most 1/3 at both faces" **FAILED** at +-0.3125. So no option of the release spreads a
  capped cloud continuously: TSC with `deposit_fine_shape` comes closest (0.64 and 0.17 of
  its plain step), CIC with it 0.92 and 0.39. A defect? Not against the documented design
  (nrpic.cpp 768-772: "spread uniformly over the leaf cells inside each lattice cell"), but
  a limitation that biases the t = 0 profile by first-order steps of the cap spacing: put on
  `NEXT_SOURCE.md` with this test.

### Prediction DS6 (21:25Z), the cap one level finer with A's eight-particle data

A's P2p data (8 particles per root cell, A-20261201-172832-0d02a5e/P2p_mu0.3: fields.bin,
particles_track.nrp), A's deck as it is (D0) and with `deposit_ppc = 1.0` (D6). The cap rule
gives root + floor(log2(cbrt(8 rho/rho_m / ppc))): with ppc = 2 the root level for rho <
4 rho_m, with ppc = 1 level 1 where rho >= rho_m. Expect: D0 equal to A's P2p tab (jumps
1.9 and 2.4 per cent at +-0.3125 and +-0.625); D6 with steps at the level-1 faces inside the
region rho > rho_m (|x| below about 1) and its jumps at +-0.3125 between 0.3 and 0.7 of D0's,
no alternating lattice pattern (one particle per level-1 cell). Refuted by jumps at least
D0's or by a lattice pattern: then a finer cap does not help with eight particles per root
cell and the answer to A's question 3 is "more particles" only.

### Outcome DS6 (21:28Z), run core-20261201-212509-8033304 (figure looked at)

**DS6 HOLDS.** D0 on A's P2p data equals A's P2p tab to 4.1e-6 (6 printed digits); jumps of E
1.93 and 2.43 per cent at +-0.3125 and +-0.625 (A: 1.9, 2.4). D6 (`deposit_ppc = 1`): jumps of
E 0.63 and 1.02 per cent there (0.33 and 0.42 of D0's; of rho_c 0.37 and 0.49), new steps at
the level-1 faces +-0.156 (0.32 per cent) and +-0.469 (0.92), no alternating lattice pattern
(figure: a staircase of half the spacing). The cap one level finer halves the step, as a
first-order step should. Not explained: E at the peak is 1.3 per cent lower with D6 (0.1743
against 0.1766) [TO VERIFY; not needed for the answer].
Each variant 61 to 67 s and about 10 GB on one core; outputs under 10 MB.

### Outcome R12 (21:31Z), run core-20261201-211748-585fb5d (figure core-20261201-213113-24168d5 looked at: twelve bars, one colour)

**R12 HOLDS**: the trial-merge build writes the bytes of release core-v0.11 on 75 of 75
items (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4,
c5 10), classes a, b, a+b, other empty. Disk: 7.5 GB (superseded once v0.12 is judged).

### Outcome T12 (21:32Z), run core-20261201-212314-caf3ac2 (figure `fig_regress.png` looked at: fourteen bars, one colour)

**T12 HOLDS**: 180 files of ten scalar decks and four continued runs identical between the
trial-merge build and release core-v0.11 (classes a, b, a+b, other empty; `flrw_dust_field`
skipped as before). With `nfields` absent the scalar sector writes the bytes of the release.
Disk 1.7 GB (superseded once v0.12 is judged).

### Outcome K3P (21:41Z), runs core-20261201-211817-9a99a7d (simulation) and core-20261201-214042-386803f (reading; figure `fig_k3p.png` looked at)

**K3P HOLDS**: k3_dq64 on processors (branch build, one core, 1320 s of processor time,
two dumps t = 0 and 1.5, exit 0) gives Q_I against the lockstep per shell at t = 1.5 at most
8.5e-6 (Q_1) and 8.7e-6 (Q_2) for |n| <= 6, below the 2e-5 of the earlier K3 (here a
processor statement); all shells up to 5.6e-3 and 3.4e-3 at |n| = 16 (k h up to 1.57),
rising from |n| ~ 9 as the stencil error does. The processor counterpart for clause K3c of
q0145 exists now; disk 0.05 GB.

### Session close (21:41Z), batch 52

Done: (1) V11 held, RELEASE-v0.11.md section. (2) Candidate v0.12 prepared up to q0145:
clauses rewritten (0063 item 2), trial merge fdbcaf36 (outside core/nrpic), R12 75/75, T12
180 files, K3P held, RELEASE-v0.12.md NOT RELEASED: CARD CHECK MISSING, k3p_read.py for K3c.
(3) Track A answered (DS1-DS6; DS2, DS3, DS4, DS5 failed in magnitude clauses, recorded;
DS1, DS6 held), NEXT_SOURCE item 14. (4) DISK.md (2.08 TB; 612 GB could go, 131 GB after a
look). Posts: A (deposit-steps-answer), orch (b52-v11-v12-disk).
Failed attempts of my own scripts, kept on record: DS first and second attempts (deck
parameters), disk reading -212018-2f0d091 (name clash); the first disk reading
-211939-59d1d40 is superseded by -212027-1e81905. Headings first written by estimate and
corrected: DS (21:25 -> 21:12), clause rewrite and K3P (21:18/21:20 -> 21:16), T12
prediction (21:24 -> 21:23), T12 outcome (21:33 -> 21:32).
Card time: none started or queued by this session. Processors: at most 6 cores at a time.
No local run open at close. The trial clone `scratch/core/tmp/trial_v012` stays (1.3 GB)
until v0.12 is judged.

### Prediction M12 (21:43Z), the trial-merge build against the branch's build on two-field decks

R12 and T12 run decks without `nfields`; nothing yet runs the new code with the trial-merge
build. `analysis/b52/mf_twobuild.py`: card cases k1_ds32 and k2_dq32t (32^3, t = 4.5) with
`scratch/core/exe/core_multi-field/athena_cpu` (built from 1bf92df8, athenak/src tree
6b877f9c) and with the trial-merge build (same tree), four runs side by side on one core
each, about 5 min. Expect: exit 0 everywhere and every output file identical (cmp). Refuted
by any differing file: then the two builds differ in more than their directory, and the
release's processor executable must be the one the card's twin was checked against.

### Outcome M12 (21:46Z), run core-20261201-214152-3e77461 (figure `fig_twobuild.png` looked at: two bars, one colour)

**M12 HOLDS**: the two-field card decks k1_ds32 (22 files) and k2_dq32t with the tensor
sector (33 files) give byte-identical outputs with the branch's published processor build
and the trial-merge build; all four runs exit 0. So the trial build is the twin of the
build the card executable q0145 runs was published beside, on the new code path as well.
Disk 0.19 GB.
Addendum to the session close: M12 (prediction 21:41Z, outcome above) ran after the close
entry; no local run is open now.

## 2026-12-02T05:37Z (21:37 PST 2026-12-01), batch 55, session core-lead-55 (release core-v0.12 once q0145 is judged; no new source)

State at the start: main merged (8ad816ae). q0145 `done`: run core-20261202-042915-2bbc068,
Slurm job 6045 COMPLETED (exit 0:0, 00:01:12, 2026-12-02 05:21:38Z to 05:22:50Z per sacct);
`batch.list.status` gives rc=0 for all six cases (k1_ds32, k2_dq32t, k3_dq64, k4_dq128,
k5_dq64p, k5_dq64m). Its registration (commit f6f5ac11 on the local branch core/multi-field,
not on origin) brought in with `git checkout f6f5ac11 -- tracks/core/runs/<id>/manifest.json`;
closed with `nrpic-run finish` (completed, 134 files, 1.52 GB hashed). No retry is needed.

### Prediction KC (05:37Z), before any number of q0145 is read

The clauses of the 21:16Z entry (batch 52), judged by `analysis/b55/mf_card_judge.py` (a
wrapper around the branch's `mf_card.py` and `mf_read.py`, imported from the trial clone
`scratch/core/tmp/trial_v012/tracks/core/analysis/multi_field`, whose source is the branch's),
registered. Processor references: core-20261201-174305-7cadfe5 (`a/ds`, `e/tboth`, `c/p`,
`c/m`) and K3P core-20261201-211817-9a99a7d (`k3_dq64`, t = 0 and 1.5). Rules fixed now:
- **K1c**: std(card - processor)/std(processor) of phi_1 and phi_2 at the last dump (same
  time to 1e-9) at most 1e-9 expected; refuted above 1e-6.
- **K1r**: the T2 reader (`mf_read.t2`) on the card and on the processor directory: max
  mesh-against-lattice error per field and max lockstep error; the absolute differences at
  most 1e-6 (expected about 1e-9 or less; the lockstep is the same code on both, so its
  error should agree to rounding).
- **K2**: per dump from the second dump on (as the branch author's reader `mf_card.py` does:
  at t = 0 both errors are at the rounding of the slice, 9e-11 on processors, where a
  relative bound of 20 per cent tests nothing; the t = 0 values are recorded),
  |e_Q,card - e_Q,cpu| <= 0.2 e_Q,cpu for Q_1 and Q_2; fields std(card - cpu)/std(cpu) at
  most 1e-8 at every common dump; mode matrices of the `.modes` records max |card - cpu| /
  max |cpu| at most 1e-12 at every dump. Expected: errors equal to about 1e-6 relative,
  fields about 1e-10, modes equal to rounding (the lockstep runs on the host in both builds:
  1e-15 or exactly 0).
- **K3c**: card dumps at t = 0 and 1.5 against K3P: fields within 1e-8 of their rms
  (refuted above 1e-6); the per-shell Q errors at t = 1.5 (the card's first two dumps read
  as a directory of their own) within 1e-6 absolute of K3P's at every shell. Expected:
  fields about 1e-10, per-shell differences below 1e-9.
- **K4c**: the 128^3 case ends at t = 4.5 with exit 0; every variable of the four dumps and
  every number of `mfdq.sf.hst` and `mfdq.sf.con.hst` finite; each dump file holds 12
  variables of 128^3 doubles (201,326,592 bytes) plus a header of less than 64 kB.
- **K5**: no processor pair of k5 at 64^3 exists (none registered by core since 7cadfe5;
  K5c not judged); the card's odd parts at 64^3 and their ratio to the processor 32^3 pair
  (c/p, c/m) at t = 2.4 to 3.1 are recorded, as the branch's reader computes them. The
  earlier K5 (ratio at least 10) is a scheme statement for the processor battery, recorded.
- K3, K4 per-shell numbers (|n| <= 6 at 64^3 and 128^3 at t = 4.5, the ratio) recorded, not
  judged (scheme statements, open on processors).
Release rule (21:16Z, unchanged): every judged clause holds, or the first line of
`RELEASE-v0.12.md` becomes HELD FOR RULING with the numbers and the session stops. A failure
of my wrapper (a path, a reader fault) is not a clause failure: fixed, rerun, both on record.

### Outcome KC, first reading (05:42Z; first written as 05:44Z by estimate, corrected from `date -u`), run core-20261202-053818-e501fe0 (`mf_card_judge.py`, 1 core, about 4 min; figure `fig_kc.png` below)

The branch's `mf_card.py` ran unchanged on the card output (no path fix was needed: the
batch launcher's case directories carry the names the reader expects). Judged:
- **K1c HOLDS**: std(card - processor)/std at the last dump (t = 4.5, ten dumps on each side)
  7.7e-15 (phi_2), 6.7e-15 (phi_1); at most 3.2e-14 over all dumps. Expected 1e-9: the card
  and processor agree to rounding, closer than I expected.
- **K1r HOLDS**: the T2 reader on card and processor: e_lat max 2.6645799431e-5 and
  2.9469822894e-5 on the card, the same to 2.3e-14 and 2.5e-14 absolute on the processor;
  lockstep max 1.1149387334e-4 on both (3.8e-15). (These are the T2 numbers of entry 8 of the
  branch journal, 2.7e-5, 2.9e-5, 1.11e-4.)
- **K2 HOLDS**: Q error card against processor at dumps 2 to 10 at most 1.9e-6 relative
  (bound 0.2); at t = 0 4.4911e-9 on both (Q_1) and 2.13359e-8 on both (Q_2); fields at most
  4.4e-9 of the rms perturbation (phi_1, t = 4.5; bound 1e-8, my expectation 1e-10 was 40
  times too small: the difference grows linearly in time from 3.9e-10 at t = 0.54); mode
  matrices at most 1.9e-14 relative (bound 1e-12). Ten dumps at equal times.
- **K4c HOLDS**: k4_dq128 rc=0, "Terminating on time limit" at t = 4.5; four dumps (t = 0,
  1.509, 3.007, 4.5), each 12 variables, every value finite, `.modes` finite; 23 rows each of
  `mfdq.sf.hst` and `mfdq.sf.con.hst`, finite; file size 201,326,936 bytes = 201,326,592 of
  data plus a header of 344 bytes.
- **K3c NOT JUDGED by this reading (a fault of the reference, not a clause failure)**: the
  card's second dump of k3_dq64 is at t = 1.5217089 (the first cycle past dump_dt = 1.5),
  K3P's at t = 1.5 exactly (its last step was cut to tlim = 1.5). At t = 0 the fields are
  identical (0.0 for phi_1 and phi_2); at the second dump the 0.022 difference in time gives
  1.7e-2 of the rms, which compares two times, not two builds. Neither the clause rewrite
  (21:16Z) nor prediction K3P foresaw that the card's dump does not fall at t = 1.5. A
  processor run that writes its dump at the card's cycle is needed: K3P2 below.
Recorded, not judged (branch reader): K3 e_low at 64^3 and t = 4.5 7.3e-6, 7.8e-6 (earlier
bound 2e-5); K4 at 128^3 1.4e-6, 6.9e-7, median ratio 64^3/128^3 1.86 and 2.74 (earlier
range 1 to 64); K5 odd parts at 64^3 on the card: H up to 8.6e-7, M up to 2.5e-6; ratio
32^3 (processor) over 64^3 (card) at t = 2.4 to 3.1: 53.9 (H), 54.1 (M) (earlier K5: at
least 10).

### Prediction K3P2 (05:42Z; first written as 05:45Z by estimate, corrected from `date -u`; run core-20261202-054234-383dbc3 started 05:42:34Z), processor run of k3_dq64 that writes a dump at the card's cycle

As K3P (branch build `scratch/core/exe/core_multi-field/athena_cpu`, same deck and
parameters, one core) with `time/tlim=1.55`: the dumps at t = 0 and at the first cycle past
1.5, which should be the card's t = 1.5217089415825 (same initial step and step rule; the
time step depends only on the mesh and the background, so the cycles coincide), and a last
dump at 1.55. About 23 min. Expect: exit 0; the second dump's time equal to the card's within
1e-9; then K3c read by `mf_card_judge.py` restricted to the first two dumps of both sides:
fields within 1e-8 of their rms (refuted above 1e-6), per-shell Q errors within 1e-6
absolute (expected below 1e-9, as K1 and K2 show rounding-level agreement). Refuted (K3c
fails) by a larger difference at equal times; a dump time that differs from the card's by
more than 1e-9 is a fault of the set-up, not a clause failure.

### Predictions B12, Q12, MP12 (05:48Z), the release candidate's processor builds on the branch's tests and the quick tests

Builds of the trial-merge tree (source = the branch's, athenak/src tree 6b877f9c), started
05:43Z in `scratch/core/tmp/trial_v012`: MPI `.work/build_cpu_mpi_v12rc` (JOBS=2,
`-DAthena_ENABLE_MPI=ON`) and threaded `.work/build_omp_v12rc` (JOBS=3); the serial build
`.work/build_cpu_v12rc` (36c641be) is the one of R12, T12, M12. If the card check holds and
the real merge leaves the source equal to fdbcaf36's, these are the release's processor
executables.
- **B12** (`analysis/b55/mf_rerun_cmp.py`, 2 workers): the branch's groups n (T15: three and
  four fields in de Sitter space) and q3 (T16: three rolling fields, scales +1 and -1) run
  with the serial trial build; every output file except logs byte-identical with the
  branch's runs core-20261201-182918-cde81c1 and core-20261201-183752-cec4046 (built in
  wt/core-s8 from the same tree). Refuted by any differing file (then the release build is
  not the twin of the tested one on three and four fields).
- **Q12** (`analysis/restart_finder/restart_test.py`, 1 core): the serial trial build against
  release core-v0.11: ALL OK, as Q11.
- **MP12** (`analysis/release/mpi_smoke_v08.py`, 2 cores): the MPI build on one rank writes
  the 17 files of the serial build byte for byte; two ranks equal one rank (0.0), as M11.
  Several fields stop on ranks by design; not exercised.

### Outcomes B12, Q12, MP12 (06:04Z), the release candidate's processor builds (figures looked at)

- **B12 HOLDS**, run core-20261202-055249-2989dd2 (`mf_rerun_cmp.py`, 2 workers, about 9 min
  under a load of 30 to 60): the serial trial build reproduces the branch's T15 (n/ds3, n/ds4)
  and T16 (q3/p, q3/m) outputs: 22 of 22 files identical in each of the four cases (88 in all;
  logs not compared), `mf_runs.py` exit 0. Figure `fig_rerun_cmp.png`: four bars of 22, all
  "identical", none "differing". With M12 the release's `athena_cpu` is the twin of the tested
  build on two, three and four fields.
- **Q12 HOLDS**, run core-20261202-055253-56c8da8 (`restart_test.py` against release
  core-v0.11, 1 core): ALL OK; no differing file, no cons record missing. Figure
  `fig_restart_test.png`: the cut runs follow the uninterrupted one, the records of cons.hst at
  the same times for both builds, two header lines in every mesh history (the script still
  labels the reference "v0.7"; here it is core-v0.11).
- **MP12 HOLDS**, run core-20261202-055328-8f4cd8d (`mpi_smoke_v08.py`, 2 cores): M1 the MPI
  build on one rank writes the 17 files of the serial build byte for byte; M2 two ranks equal
  one rank (0.0 in all compared columns). Figure `fig_mpi_smoke.png`: the three curves lie on
  one another, the two-rank difference at the plotted floor; the left panel's tick labels are
  cut at the left edge (the script's layout, not a result). Several fields on ranks: not
  exercised (they stop).

### Outcome K3P2 and KC second reading (06:09Z), runs core-20261202-054234-383dbc3 (K3P2) and core-20261202-060615-d1f48d2 (judgement; figure `fig_kc.png` looked at)

- **K3P2 HOLDS**: exit 0, 64 cycles, 1380 s of processor time; dumps at t = 0 and
  t = 1.5217089415825, equal to the card's second dump to the last printed digit (the last
  step to 1.55 wrote no further dump).
- **K1c, K1r, K2, K4c**: the numbers of the first reading again (same inputs).
- **K3c FAILS as written.** Fields at equal times: t = 0 0.0 and 0.0; t = 1.5217 4.27e-9
  (phi_1) and 1.00e-9 (phi_2) of their rms: held (bound 1e-6, expected 1e-8). Per-shell
  Q errors: card minus processor at most **2.66e-4 (Q_1) and 6.84e-5 (Q_2) absolute**, against
  the bound 1e-6 (expected below 1e-9): **failed**. The rms over all modes agrees (Q_1
  6.5479e-7 card, 6.5478e-7 processor; Q_2 5.1148e-7 and 5.1148e-7). Figure, right panel: the
  per-shell difference rises with |n| from 1e-11 (|n| = 1) through about 1e-9 (|n| = 4) and
  crosses 1e-6 near |n| = 8 to 10; for |n| <= 6 it stays below about 1e-8; the per-shell errors
  themselves there are 1e-5 to 5e-3 and look the same on both builds at this scale.
- My expectation "below 1e-9 at every shell" was wrong by five orders at the top shells.
  [JUDGEMENT, not tested] A plausible cause: the card and processor fields differ by about
  4e-9 of the rms perturbation (as in K2, where the difference grows linearly in time), i.e.
  rounding of the background-sized variables; spread over all wave vectors, such a
  difference is a large fraction of the weak top shells. No run has tested this; it is not
  named as the cause.

**Release rule (decision 0063 item 2; written at 21:16Z batch 52 and in KC): a judged clause
failed, so the first line of `RELEASE-v0.12.md` becomes HELD FOR RULING with the numbers, and
the release stops here: no merge of `core/multi-field` into `core/nrpic`, no executables
under `scratch/core/exe/core_nrpic_v12/`, no changelog section, no interface texts.** B12,
Q12, MP12 (held) and the drafts stay on record for the session after the ruling.

### Prediction KS (06:10Z), per-shell breakdown of the failed clause (numbers for the ruling, not a release step)

`analysis/b55/k3c_shells.py` on the first two dumps of both sides (run d1f48d2's directories).
Expect, from the figure: the shells over 1e-6 start between |n| = 7 and 10 and include the top
shell; for |n| <= 6 the largest difference is below 1e-8; the difference over the processor's
own per-shell error stays below 0.1 at every shell. Refuted (and then the failure reaches the
shells the earlier K3 judged) if a shell with |n| <= 6 exceeds 1e-6.

### Outcome KS (06:10Z), run core-20261202-060947-86b5e38 (figure `fig_k3c_shells.png` looked at)

At t = 1.5217 (equal on both sides), of 214 shells: **Q_1 116 shells over 1e-6, the first at
|n| = 9.54; Q_2 88 shells, the first at |n| = 10.82**; largest 2.66e-4 (Q_1, |n| = 16) and
6.84e-5 (Q_2, |n| = 15.3). For |n| <= 6 at most 5.7e-9 and 4.1e-9 (my "below 1e-8" held: the
shells the earlier K3 judged agree card against processor to 6e-9); for |n| <= 8 at most
4.1e-7. The difference over the processor's own per-shell error: 0.055 and 0.032 at the
largest difference, but up to **0.285 (Q_1) and 0.300 (Q_2)** at some shell: my "below 0.1 at
every shell" FAILED. Figure: the difference rises about as |n|^8 to |n|^9 from 1e-11 at |n| = 1
to 1e-4 at |n| = 16, a smooth trend with scatter, not a few outlying shells. What this does
not tell: whether two processor runs that differ only at rounding (a step changed by 1e-12,
as KP did for v0.11) differ by as much at the top shells. That run (about 23 min on one core,
K3P2 with `time/dt` perturbed or the cfl changed by 1e-12) is the discriminating test for the
ruling; not run in this session (decision 0063 item 2: the session stops at a failed clause).

### Session close (06:12Z), batch 55

Done: (1) q0145 closed (job 6045 COMPLETED, no retry) and judged: K1c, K1r, K2, K4c and the
fields of K3c held; the per-shell Q error of K3c failed as written (2.66e-4 and 6.84e-5 against
1e-6, from |n| about 9.5; KS breakdown). The first reading compared two times (the card's dump
is at the first cycle past 1.5): K3P2 was run to put a processor dump at the card's cycle. (2)
By decision 0063 item 2 the release stopped: `RELEASE-v0.12.md` first line HELD FOR RULING with
the numbers; no merge, no executables, no changelog section, no interface texts for the clerk.
B12, Q12, MP12 held on the candidate's builds; drafts committed under `analysis/b55/drafts/`.
(3) Posts to orch (request for a ruling, with the discriminating processor run) and to
E-stoch-inf (outbox 20261202T061123Z).
Failed predictions of mine, kept: KC "per-shell differences below 1e-9" (2.7e-4 at the top
shells); KC's K2 field expectation 1e-10 (4.4e-9); KS "below 0.1 of the processor's own
per-shell error at every shell" (0.29, 0.30). Not run, by the rule: the processor spread run
that would tell rounding from a card difference.
Headings first written by estimate and corrected from `date -u`: KC first reading (05:44 ->
05:42), K3P2 prediction (05:45 -> 05:42), B12/Q12/MP12 outcomes (06:05 -> 06:04), K3P2/KC
second reading (06:10 -> 06:09), KS outcome (06:11 -> 06:10).
Card time: none started or queued by this session. Processors: at most 6 cores at a time.
No local run open at close.

## 2026-12-02T06:18Z (22:18 PST 2026-12-01), batch 57, session core-lead-57 (the test that decides core-v0.12: decision 0067 item 2; then KEEP_RST of 0067 item 3(a))

State at the start: main merged (2c05fa0c, decision 0067 new). core-v0.12 HELD FOR RULING
(first line of `RELEASE-v0.12.md`); nothing of the release done since batch 55. Pause flag
absent. Card queue: five jobs of the account in Slurm (B, B, E, F, C), none of core's.

### Prediction K3R (06:18Z), before the run: the rounding spread of the processor build at the top shells

Run K3R: K3P2's command exactly (manifest of core-20261202-054234-383dbc3: branch processor
build `scratch/core/exe/core_multi-field/athena_cpu`, deck `mf_double_quadratic_lean.athinput`,
64^3, noise_nmax2 = 256, mode file `mf_dq_modes_n256.txt`, tlim 1.55, dump_dt 1.5, one core)
with one change, `time/cfl_number=0.25000000000025` (the step 2.454369e-2 is cfl x dx, printed
by K3P2; changed by 1e-12 relative, as KP did for core-v0.11). The second dump falls at cycle 62
as before, t = 1.5217089415825 x (1 + 1e-12). About 23 min on one core.

Quantities, fixed now (reader `analysis/b57/k3r_judge.py`, the branch's `mf_card.q_reading`
for e, and the same Fourier coefficients for the fields; Q_I = coef(phi_I) + Pi_b,I/H psi as
in that reader), at the second dump, per field I = 1, 2 and per shell s of the 214:
- e_C, e_P, e_R: the per-shell Q error (rms over the shell's modes of Q - lockstep, over that
  of the lockstep) of the card (q0145, core-20261202-042915-2bbc068), of K3P2 and of K3R.
- dC = |e_C - e_P| (the failed clause's number), dR = |e_R - e_P|, dCR = |e_C - e_R|.
- D_s = rms over the modes of shell s of |Q_C - Q_P| over the rms of |Q_P| over the modes of
  all 214 shells (per mode both; "the difference of card and processor per shell" over "the
  rms of the field over all shells" of 0067 item 2(a)). By the triangle inequality
  dC x rms_s(lockstep)/rms_all(lockstep) is at most about D_s, so this is the stricter reading;
  the other is recorded.
Rule of 0067 item 2, applied as written: (a) holds if [1] for every field and every shell
with dC > 1e-6, dR >= dC/3, and [2] for every field and every shell D_s < 1e-8 (every one of
the 214, not only the ones over 1e-6; also reported for the over-bound shells alone). Else (b).

Expectations:
- K3R exits 0; dumps at t = 0 and 1.5217089415825(1 + 1e-12) (within 1e-9 of the card's).
- Fields: std(R - P)/std(P) at t = 1.5217 between 4e-9 and 1e-7 for phi_1 (the card's
  4.27e-9) and above the card's 1.00e-9 for phi_2: the pair decorrelates every rounding,
  the card only where its operations differ (FMA placement, libm, reductions).
- [2] holds: D_s about 1e-9 at every shell (a white difference of 4.27e-9 of the real-space
  rms spread over 64^3 modes gives 4.27e-9 x sqrt(17076/262144) = 1.1e-9 per mode of the
  shells), largest below 5e-9. Refuted by any shell at or above 1e-8.
- [1]: dR of the same order as dC or larger at the top shells, median dR/dC over the
  over-bound shells between 3 and 100. [JUDGEMENT] The weak point: the per-shell change of
  e is a projection of a random difference on the shell's error vector, so even with a pair
  spread ten times the card's typical difference a few of the 116 + 88 shell instances can
  fall below one third by chance ((2/pi) arctan(1/(3r)) per shell for two zero-mean Gaussian
  differences of std ratio r: 0.02 at r = 10, 0.005 at r = 40). My point prediction is (a),
  as the orchestrator's; it is refuted by one shell with dR < dC/3, or by [2] failing, and
  the rule is applied as written either way.
- Also recorded: dCR (expected about dR where dR >> dC), the per-shell ratio dR/dC against
  |n|, and the pair's own field difference per shell (D_s of R against P).

### Outcome K3R (06:43Z; first written as 06:45Z by estimate, corrected from `date -u`), runs core-20261202-061856-69947f5 (K3R, 1 core, 1353 s) and core-20261202-064220-2d87ae6 (`k3r_judge.py`; figure `fig_k3r.png` looked at)

- K3R exit 0, 64 cycles; second dump at t = 1.5217089415841 (K3P2 and card 1.5217089415826:
  1.5e-12 apart, as the step change gives).
- Fields at t = 1.5217, std(X - P)/std(P): card 4.27e-9 (phi_1), 1.00e-9 (phi_2); **K3R
  5.10e-9 and 1.12e-9**; card against K3R 5.11e-9, 1.12e-9. My range "4e-9 to 1e-7, above the
  card's" held at its lower end: the processor's own rounding spread is about the size of the
  card/processor difference (ratio 1.19, 1.12), not ten times it.
- Rule [2] **holds**: D_s (card minus K3P2, per-mode rms of the shell over that of all shells)
  at most 2.45e-9 (Q_1, |n| = 1.73) and 6.9e-10 (Q_2), median 1.25e-9 and 3.0e-10, against
  1e-8; the pair's own D_s at most 3.0e-9 and 8.3e-10. My expectation (about 1e-9, largest
  below 5e-9) held.
- Rule [1] **fails**: of the 116 Q_1 shells with dC > 1e-6, **27** have dR < dC/3 (smallest
  ratio 0.0017 at |n| = 14.2; median dR/dC 0.98); of the 88 Q_2 shells, **16** (smallest 0.0071;
  median 1.15). dR at most 8.6e-4 (Q_1, |n| = 16) and 8.6e-5 (Q_2), larger than the card's
  2.66e-4 and 6.84e-5 at the top. The failing shells are spread over |n| = 10.4 to 15.8, not
  gathered at one place.
- Figure: in the top panels the three differences (card-K3P2, K3R-K3P2, card-K3R) lie on one
  band from 1e-11 at |n| = 1 to 1e-4..1e-3 at |n| = 16; no series stands apart. Bottom left:
  dR/dC scattered over two decades around 1, many points below the 1/3 line. Bottom right: D_s
  of the card and of the pair at 1e-9 (Q_1) and 3e-10 (Q_2), flat in |n|, a decade below 1e-8.
- **Prediction K3R: the point prediction (a) FAILED.** The weak point I named failed as I
  feared: with a pair spread of the card's size (r about 1.2 rather than 10 or more), the
  fraction of shells below one third expected for two independent zero-mean differences is
  (2/pi) arctan(1/3.6) = 0.17; measured 27/116 = 0.23 and 16/88 = 0.18 [JUDGEMENT on the
  model; numbers VERIFIED by run 2d87ae6].

**Decision 0067 item 2 applied as written: outcome (b).** Rule [1] fails at 27 + 16 shell
instances. The release stays HELD; the first line of `RELEASE-v0.12.md` says so with these
numbers; by the decision "the difference is a defect to be found before any card run with
several fields is used". No merge of `core/multi-field`, no `core_nrpic_v12`, no changelog
section, no interface texts. What the numbers say beyond the rule [JUDGEMENT, for the
orchestrator's next ruling, not a reason to proceed]: the card/processor difference has the
size and the |n| dependence of the processor build's own response to a 1e-12 change of its
step, in the fields (4.27e-9 against 5.10e-9), per mode (D_s) and per shell; rule [1] asks a
per-shell inequality of two random quantities of equal size at every one of 204 shells, which
two rounding realisations do not meet. The distribution test below puts a number on that.

### Prediction KD (06:43Z; first written as 06:47Z by estimate, corrected from `date -u`), distribution of the three differences (numbers for the ruling, not the rule)

`analysis/b57/k3r_stats.py` on k3r.json: over the over-bound shells, the medians of dC, dR,
dCR within a factor 1.5 of one another; two-sample KS test of log dC against log dR with
p > 0.05 (the card's difference drawn from the processor's own rounding spread); the same for
dC against dCR. Refuted (the card stands apart from the processor spread) by p < 0.01 in either
field with dC the larger.

### Outcome KD (06:44Z; first written as 06:46Z by estimate, corrected from `date -u`), run core-20261202-064338-5c239fd (`k3r_stats.py`; figure `fig_k3r_stats.png` looked at)

On the over-bound shells: medians of dC, dR, dCR 1.55e-5, 1.47e-5, 1.61e-5 (Q_1) and 7.08e-6,
7.54e-6, 6.39e-6 (Q_2), within a factor 1.2; KS test of log dC against log dR p = 0.46 (Q_1),
0.50 (Q_2), of log dC against log dCR p = 0.78, 0.86. **Prediction KD held**: the card's
per-shell difference is not distinguishable from the processor build's own response to a
1e-12 change of its step. Figure: the three cumulative distributions lie on one another above
1e-6; below it only dR and dCR continue (the shells are selected by dC > 1e-6, so the card's
curve is cut there by construction; that selection makes dC look larger, not smaller).
Fraction of shells below one third: 0.23 and 0.18; the Gaussian model with the rms ratio of
the two differences (1.73 and 1.22, dominated by the top shells) gives 0.12 and 0.17
[JUDGEMENT: the model is rough for Q_1; the measured fraction is of the order expected for two
rounding realisations of one size]. These numbers are not part of the rule of 0067 item 2; the
outcome stays (b).

### KEEP_RST (decision 0067 item 3(a)) and prediction KR (06:44Z; first written as 06:45Z), before the registered tests

`scripts/submit_chain.sh` gets the retention option as 0067 item 3(a) words it, without a change
of the usage text at the top (not mine; proposed to orch): `KEEP_RST=n` (whole number >= 2, so
that a broken newest file can fall back to the next-newest), given at start and written to
`chain/config.sh` only when set; after a segment that ended normally (CONTINUE or DONE; never
after TERM, an outside kill or a failure) `prune_restarts` keeps the n newest `*.rst` of
`$RUNDIR/rst` (order of `newest_restart`: modification time, ties by name) and those named in
`KEEP_RST_LIST` (names `<base>.NNNNN.rst` or file numbers), and removes the others with their
companions `.prt`, `.prt.nwt`, `.sf`, `.amr` (the suffixes `outputs/restart.cpp` and
`particles/nrpic_io.cpp` write) by literal names with `rm -f -- "$path"`; regular files only,
`rst/` only (find -mindepth 1 -maxdepth 1), nothing when `rst` is a link or RUNDIR is empty,
"/" or relative; `*.rst.bad` kept; one events.log line per pruning. A job unsets both names
before sourcing `config.sh`, so the environment of a job never switches it on. Start refuses
KEEP_RST < 2 or not a number, KEEP_RST_LIST without KEEP_RST, list entries outside
[A-Za-z0-9._-] or with a directory. Developed and tried in `scratch/core/tmp/keep_rst/` (a copy,
not registered: development); there two deliberate defects (an unquoted `rm`, no unset before
`config.sh`) made checks E, G and A1 fail, so the test can fail.

Prediction KR: `scripts/tests/test_keep_rst.py --base 7a8da8c8` (the script before the option
read from git) gives TEST PASS with all 30 checks held (A0 absent: the new script equals the old
in statuses, jobs, files after every job, config.sh, events.log and --status; A1 environment
ignored; B newest three; C list; D broken newest falls back to the next-newest, which exists;
E decoys outside and inside rst/ untouched, '*' and space names removed by literal name; F
seven refusals; G the functions under set -u with RUNDIR unset/empty/"/"/relative remove
nothing). `scripts/tests/test_submit_chain.py` on the new script: TEST PASS as before (its 34
expectations). Refuted by any check failing.

### Outcome KR (06:45Z; first written as 06:46Z), run core-20261202-064455-e9bd4bf (both tests, 1 core, under two minutes; figures `fig_keep_rst.png` and `fig_submit_chain.png` looked at)

- `test_keep_rst.py` against the script of 7a8da8c8: **TEST PASS, 29 of 29 checks held** (my
  "30" was a miscount: A0 5, A1 1, B 4, C 1, D 4, E 4, F 7, G 3). A0: the new script without
  the option gives the old script's statuses, jobs, file lists after every job, config.sh,
  events.log (timestamps and paths normalised) and --status lines; D: no removal after the
  preempted segment (20, 30 and the broken 40 present), the next segment read 40, renamed it
  .bad and started from 30, which existed; E: the decoys outside rst/ and in its
  subdirectories untouched, the link and its target intact, `x*.rst` and `old file.rst`
  removed while `xkeep.rst` (listed) and `old` stayed; G: nothing removed with RUNDIR unset,
  empty, "/" or relative.
- `test_submit_chain.py` on the new script: **TEST PASS, 70 of 70 expectations held** (my "34"
  was also wrong, the count, not the outcome).
- Figure `fig_keep_rst.png`: left, restart files after each segment: absent (new and old script)
  on one line rising to 7; KEEP_RST=3 flat at 3; 2 + 2 listed at 4; the broken-newest scenario
  rises to 3 after the signal and falls to 2; the decoy scenario at 2 (its blue repeats the
  colour of the first line, the marker differs). Right: the file numbers present per segment of
  scenario D, the broken 40 red in segment 4, then a cross (.bad).
- **Prediction KR held** (outcome; the two counts were wrong). The option is on `core/nrpic` at
  3b8c07ce; the release of item (2) is not final (outcome (b)), so the ordering clause of the
  task (after the release commit) has nothing to order against; the commit is separate.

### Session close (06:47Z), batch 57

Done: (1) the test of decision 0067 item 2 (K3R, run core-20261202-061856-69947f5) and its
judgement by the rule as written (core-20261202-064220-2d87ae6): outcome (b), rule [1] fails at
27 + 16 shells, rule [2] holds; core-v0.12 stays HELD FOR RULING (first line of
`RELEASE-v0.12.md`); nothing of the release was done (no merge, no core_nrpic_v12, no changelog
section, no interface texts). KD (core-20261202-064338-5c239fd) puts numbers on the
distribution for the next ruling. (2) KEEP_RST in `scripts/submit_chain.sh` (3b8c07ce) with
`scripts/tests/test_keep_rst.py`, tests PASS (core-20261202-064455-e9bd4bf). (3) Posts to orch
and E-stoch-inf.
Failed predictions of mine, kept: K3R point prediction (a) (outcome (b)); KR's two check counts
(30 and 34; they are 29 and 70, all held).
Headings first written by estimate and corrected from `date -u`: K3R outcome (06:45 -> 06:43),
KD prediction (06:47 -> 06:43), KD outcome (06:46 -> 06:44), KR prediction (06:45 -> 06:44),
KR outcome (06:46 -> 06:45).
Card time: none started or queued. Processors: one core at a time. No local run open at close.
The development copy `scratch/core/tmp/keep_rst/` (dev1, dev_old, mut1, mut2) stays; it is not
evidence (the registered run is).

## Batch 58 (2026-12-02), session core-lead-58: the second test of decision 0068 item 3

### Prediction K3R2 (06:49Z; first written as 06:52Z by estimate, corrected from `date -u`), before the run: the second rounding realisation and the four criteria of decision 0068 item 3

Run K3R2: K3P2's command (core-20261202-054234-383dbc3) with `time/cfl_number=0.24999999999975`
(0.25 (1 - 1e-12), the other way from K3R), the branch processor build
`scratch/core/exe/core_multi-field/athena_cpu`, one core, to tlim 1.55 (second dump at the
first cycle past t = 1.5, which was t = 1.52171 in K3P2 and the card; K3R's fell at
1.5217089415841). Quantities per field I = 1, 2 and shell s (all 214 shells), as K3R's judge
builds them: dC = e_C - e_P (card q0145 minus K3P2), dR = e_R - e_P (K3R minus K3P2),
dR' = e_R' - e_P (K3R2 minus K3P2). The criteria, exactly as 0068 item 3 writes them:
(i) median |dC| <= 3 median |dR'|; (ii) max |dC| <= 3 max(max |dR|, max |dR'|); (iii) card
minus processor per mode below 1e-8 of the rms over all shells (I evaluate both readings: the
shell rms D_s of the earlier rule [2], and the stricter largest single mode |Q_C - Q_P| over
the rms of Q_P over all modes; it holds only if both are below 1e-8); (iv) in the shells
|n| <= 6 (31 shells) max |dC| < 1e-7.
What is already fixed by data in hand (run core-20261202-064220-2d87ae6's k3r.json): median
|dC| = 1.39e-6 (Q_1), 5.39e-7 (Q_2) over the 214 shells; median |dR| = 1.89e-6, 4.54e-7;
max |dC| = 2.66e-4, 6.84e-5 against max |dR| = 8.58e-4, 8.62e-5, so (ii) already holds
whatever K3R2 gives (3 x 8.58e-4 and 3 x 8.62e-5 exceed them); (iii) depends on C and P only,
D_s max 2.45e-9, 6.9e-10 (the single-mode reading not yet computed; I expect it at most a few
times larger, below 1e-8); (iv) depends on C and P only: max |dC| at |n| <= 6 is 5.66e-9 and
4.13e-9, below 1e-7.
Prediction: all four hold for both fields. Point numbers: median |dR'| within a factor two of
median |dR| (1.0e-6 to 3.8e-6 for Q_1, 2.3e-7 to 9.1e-7 for Q_2), so the ratio median |dC| /
median |dR'| between 0.4 and 1.5, far from 3; max |dR'| of the order of max |dR| (1e-4 to 2e-3
for Q_1). The new realisation's dump time is 1.52171 to within 1e-11.
Refuted if: (i) fails for either field (median |dR'| below 4.6e-7 for Q_1 or 1.8e-7 for Q_2,
i.e. the second realisation much quieter than the first); or the single-mode reading of (iii)
reaches 1e-8; or K3R2 does not reach its second dump, or that dump falls at another cycle
(then the comparison is not like for like and I record it so before judging).

### Outcome K3R2 (07:12Z), runs core-20261202-064958-2a716ac (K3R2, 1 core, 1325 s cpu, exit 0) and core-20261202-071225-1ac5d04 (`k3r2_judge.py`; figure `fig_k3r2.png` looked at)

K3R2 reached its second dump at t = 1.5217089415810 (K3P2 and the card 1.5217089415826, K3R
1.5217089415841): the same cycle, the time moved by the step change, like for like. Over the 214
shells, decision 0068 item 3 as written:

| Criterion | Q_1 | Q_2 | |
|---|---|---|---|
| (i) median \|dC\| <= 3 median \|dR'\| | 1.39e-6 against 3 x 1.98e-6 (ratio 0.70) | 5.39e-7 against 3 x 7.29e-7 (ratio 0.74) | holds, holds |
| (ii) max \|dC\| <= 3 max(max \|dR\|, max \|dR'\|) | 2.66e-4 against 3 x 2.11e-3 (dR' max; dR 8.58e-4) | 6.84e-5 against 3 x 1.19e-4 (dR' max; dR 8.62e-5) | holds, holds |
| (iii) card minus processor per mode below 1e-8 of the rms over all shells: shell rms D_s / single largest mode | 2.45e-9 / 4.62e-9 | 6.9e-10 / 1.13e-9 | holds, holds (both readings) |
| (iv) max \|dC\| at \|n\| <= 6 (31 shells) below 1e-7 | 5.66e-9 | 4.13e-9 | holds, holds |

**All four hold for both fields. Prediction K3R2 held** (all four, both fields), and its point
numbers held but one: median \|dR'\| 1.98e-6 and 7.29e-7 (predicted ranges 1.0e-6 to 3.8e-6 and
2.3e-7 to 9.1e-7), ratio (i) 0.70 and 0.74 (predicted 0.4 to 1.5); **failed point**: max \|dR'\|
of Q_1 is 2.11e-3, above my range 1e-4 to 2e-3 by 6 per cent. The second
realisation is, at its top shells, larger than the first (2.1e-3 against 8.6e-4 for Q_1). Figure:
the three differences lie on one cloud against \|n\| for both fields; the cumulative curves of
card, K3R and K3R2 lie on one another; D_s of card minus processor at 1e-9 (Q_1) and 3e-10 (Q_2)
everywhere, an order below 1e-8. By decision 0068 item 3 the release proceeds: clause K3c is
recorded as failed as written and as failed under the first rule of 0067, restated, dated
2026-12-02, as (i) to (iv), which hold.

### Predictions R12m, KRm, Q12m, B12m (07:13Z), the release checks on the merged tree

The merge b1947f42 of `origin/core/multi-field` (now f6f5ac11: 2bbc068b plus the dispatcher's
registration of q0145, whose add/add conflict I resolved to core/nrpic's finished manifest) into
core/nrpic: `git diff 1bf92df8 HEAD -- athenak python docs` is empty, `-- problems` holds the
seven example decks and mode files the branch added after its source commit (three and four
fields, one line of `mf_double_quadratic.athinput`), and `-- scripts` shows only
`scripts/submit_chain.sh` and `scripts/tests/test_keep_rst.py` (KEEP_RST, 3b8c07ce, and its
usage text, 1d8d8e41). The trees of `athenak/` (f526b49f), `python/`, `problems/`, `docs/` of
the merge equal those of the trial merge fdbcaf36 from which the serial, MPI and threaded
builds in `scratch/core/tmp/trial_v012/.work/` were compiled [VERIFIED by `git rev-parse
<commit>:<path>` on both]; so those builds are builds of the merged tree and no rebuild is
needed. The checks run registered from the merge commit:
- **R12m** `analysis/release/regress_v04.py`, base `.work/build_cpu_v11/src/athena`, new the
  serial build (36c641be), 4 cores: 75 of 75 items identical, as R12. Refuted by any
  differing item.
- **KRm** `scripts/tests/test_keep_rst.py --base 7a8da8c8a` and
  `scripts/tests/test_submit_chain.py` on the merged tree's `scripts/submit_chain.sh` (which now
  carries the usage lines): TEST PASS, 29 of 29 and 70 of 70, as KR. The usage text changed
  between KR and KRm; A0 compares statuses, jobs, files, config.sh, events.log and --status
  lines, not the usage text, so it holds. Refuted by any failed check.
- **Q12m** `analysis/restart_finder/restart_test.py`, the serial build against release
  core-v0.11, 1 core: ALL OK, as Q12. Refuted by a differing file or a missing record.
- **B12m** `analysis/b55/mf_rerun_cmp.py`, the serial build against the branch's runs of T15 and
  T16, 2 workers: 88 of 88 files identical, as B12. Refuted by any differing file.

### Outcomes R12m, KRm, Q12m, B12m (07:23Z), the release checks on the merged tree (figures looked at)

All four registered from the merge b1947f42 (or the commits right after it that added only
manifests and journal lines).
- **R12m HOLDS**, run core-20261202-071342-dd86d31 (3 cores, 322 s): 75 of 75 items identical
  (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3, c3 14, c4 4, c5 10),
  classes a, b, a+b, other empty: REGRESSION PASS. Figure core-20261202-072316-0b25ee0
  (`fig_regress_v04.png`): twelve bars, all "identical".
- **KRm HOLDS**, run core-20261202-071345-8b0dc5e: `test_keep_rst.py` TEST PASS, 29 of 29 checks;
  `test_submit_chain.py` TEST PASS, 70 of 70. The usage text added since KR changes nothing the
  tests compare. Figures `fig_keep_rst.png` and `fig_submit_chain.png` as in KR.
- **Q12m HOLDS**, run core-20261202-071418-820af7d: `restart_test.py` ALL OK against core-v0.11.
  Figure: the cut runs follow the uninterrupted one, cons.hst records at the same times, two
  header lines in every mesh history (the script's label "v0.7" is core-v0.11 here).
- **B12m HOLDS**, run core-20261202-071426-e32085a: 88 of 88 files identical with the branch's
  runs of T15 and T16 (22 in each of n/ds3, n/ds4, q3/m, q3/p). Figure: four bars of 22,
  "identical".
All four predictions held. The release is final: RELEASE-v0.12.md first line, CHANGELOG
section, interface texts, `scratch/core/exe/core_nrpic_v12/`.

### Session close (07:24Z), batch 58

Done: (1) decision 0068 item 3: K3R2 (core-20261202-064958-2a716ac) and its judgement
(core-20261202-071225-1ac5d04): the four criteria hold for both fields; release proceeds.
(2) Merge b1947f42 of origin/core/multi-field (f6f5ac11; add/add conflict on q0145's manifest
resolved to core/nrpic's finished version); R12m, KRm, Q12m, B12m on the merged tree, all held;
RELEASE-v0.12.md final (first line RELEASE core-v0.12 1bf92df8 ...; earlier first lines in
section History), CHANGELOG section, interface texts (multi_field.md, noise_tensor.md 5,
rng.md 6.2), executables scratch/core/exe/core_nrpic_v12/. (3) KEEP_RST usage text in
submit_chain.sh (1d8d8e41). (4) Posts to E (inbox 52 answered), C (inbox 55 answered,
NEXT_SOURCE 15), orch (release final). E's inbox 54 not answered (HANDOFF).
Failed predictions of mine, kept: K3R2's point range for max |dR'| of Q_1 (2.11e-3 against up
to 2e-3). Headings first written by estimate and corrected: prediction K3R2 (06:52 -> 06:49),
outcome K3R2 (07:13 -> 07:12); R12m's wall time first written 330 s, it is 322 s.
Card time: none started or queued. Processors: at most 6 cores at once. No local run open at
close. Development copies (not evidence): scratch/core/tmp/merge_v012, scratch/core/tmp/b58.

## 2026-12-02, batch 60 (session core-lead-60): round without new AthenaK source

Start 09:20Z. `git merge --no-edit main` (315620db: decisions 0069 to 0071, batch specs 59 and
60). Worktree clean at start; nothing stranded. Pause flag absent. Tasks: (1) byte comparison
of the release processor build of core-v0.12 against core's published `athena_cpu` (decision
0070 item 1); (2) inbox: E (measured momentum field; the order of the agreement between the
one-field and two-field paths; the At_ij kick), C (finder on mesh B, question 4), A (deposit
steps, NEXT_SOURCE item 14); (3) G2 item C2: h7's block count; rows 3 and 4 and C6; (4)
NEXT_SOURCE in one order; (5) DISK.md.

### Prediction V12 (09:20Z)

- **V12** `analysis/release/regress_v04.py`, base `scratch/core/exe/core_nrpic_v12/athena_cpu`
  (sha256 36c641be), new the clerk's `.work/build_cpu_v12/src/athena` (sha256 c5445df4, built
  2026-12-01 23:32 PST from main after the merge e63c81f8 of release core-v0.12), 2 cores: 75
  of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5, binary 1, c1 5, c2 3,
  c3 14, c4 4, c5 10), classes a, b, a+b, other empty. The two files differ as files (another
  build directory and time, debug paths in -g), which says nothing about their outputs.
  Refuted by any differing item.

### G2 item C2: why h7 asked for 1632 blocks, and predictions P-h7 and C2-OS4 (09:25Z; first written as 09:43Z by estimate, corrected from `date -u`)

Reading of the source [VERIFIED by reading, no run yet]: `Z4c_AMR::RefineRadii`
(`athenak/src/z4c/z4c_amr.cpp`) flags a block while its level < reflevel and the smallest of
its eight corner radii < rad; with the root grid 4 x 4 x 4 the origin is a block corner at
every level, so that is the nearest point, as the first model assumed. What the first model
(`make_c2c.sh`) lacked: `MeshBlockTree::Refine` (`athenak/src/mesh/meshblock_tree.cpp`)
refines, before it splits a block of level L, every coarser leaf among its 26 neighbours at
level L, recursively; and one regrid adds one level. The ball r < 1.35 at level 7 reaches
the level-6 blocks at x in [1.21, 2.42], whose level-5 neighbours must be refined, whose
level-4 neighbours must be refined, and so on out to level 1: a cascade. The corrected model
`analysis/c2_os/blocks_model2.py` (both rules, regrid by regrid, the deck's static region
level 4 over [-6, 6]^3) gives n26 288 -> 344 -> 400 -> 456 and l9 ... -> 512 (as their
histories), and h7 288 -> 344 -> 400 -> **1632** at the third regrid, with {0: 32, 1-6: 224
each, 7: 256}: the number the card refused. Radius rules nested by factors 2 at the coarser
levels give the same 1632; h8 (r < 1.35 to level 8) gives 3816 blocks, which at 32 to 33 MiB
per allowed block (JOURNAL-cosmo-amr.md, docs/TESTLOG.md) asks for about 125 GB: h8 does not
fit on one 80 GB card.

- **P-h7** (processor reproduction; `analysis/c2_os/make_c2d.sh`, release core-v0.9 threaded
  build `core_nrpic_v09/athena_cpu_omp`, 4 threads, the h7 line with max_nmb_per_rank 1800, to
  cycle 36): the column nmb of `os.nrpic.hst` steps 288 -> 344 -> 400 -> 1632, the last at
  cycle 20 (t = 0.98 M, the card's fatal cycle), and stays at 1632 to cycle 36. Refuted by
  any other count at the third regrid (the Loehner criterion adding blocks the model does not
  hold would show here) or by another cycle.
- **C2-OS4** (card, if P-h7 holds): the h7 line again with max_nmb_per_rank 1800 (about 59
  GB), card build `.work/build_gpu_v09` (that of n26, l7, n41eta1: a comparison does not mix
  releases), to 25 M. C2f as written at 12:41Z on 2026-12-01 (unchanged): |m_med(h7) -
  m_med(n26)| <= 4.9e-5 and s(h7) within 30 per cent of s(n26) = -1.11e-4. C2g' (cost,
  health): exit 0, a horizon before 25 M, at most 1700 blocks, at most 0.75 card-hours
  (model: 2643 level-7 cycles x 1632 blocks x 4.78e-4 s per block-cycle from l9 = 0.57).
  Refuted by a non-zero exit, no horizon, or more blocks or card time.

### Prediction MF-SC (09:28Z; first written as 09:37Z by estimate, corrected from `date -u`): Track E's request 2 of mf_check, the order of each path in the step

E's row M1'' (CHECK.md 2b): the one-field path (deck SP1) and the two-field path with the
spectator off (SPq, noise_mode_scale_2 = 0) approach each other at fourth order in the step
for phi, K, chi, gxx but at about second order for At_ij (factor 4 to 7) and late Pi. My batch-58
reading: both paths add the kicks as stage terms of the same RK4, no time interpolation. Test
(`analysis/b60/mf_selfconv.sh`, release core-v0.12 `athena_cpu`, E's decks and mode files read
in place): each path at Courant 0.25, 0.125, 0.0625 to t = 3.5 with dump_dt = 10 coarse steps
less 1e-6, so the dumps fall at the same times in all six runs (E's runs at 0.25 and 0.125
dump at 0.540 and 0.515: not comparable across steps). Reader `mf_selfconv.py`: Q = e1/e2 per
path and field, and the ratio of the path difference between steps.
- **MF-SC-a**: phi, K, chi, gxx self-converge in both paths with 10 <= Q <= 20 at every dump
  from t = 0.98. Refuted by Q < 10 at two dumps in either path.
- **MF-SC-b** [JUDGEMENT, weak]: At_ij and Pi, the variables the kicks act on directly,
  self-converge at a lower order in BOTH paths (Q < 10 at most dumps), because the kick's
  source switches on as each shell crosses the window, a time profile RK4 does not integrate
  at fourth order (Track E's F9 measurement found the step order set by the window's
  sharpness). If so the difference of the paths shows that order too, and no path has a
  defect of its own. Refuted if both paths give Q >= 12 for At_ij at all dumps (then the
  second order of M1'' is not the step error of either path) or if only one path gives Q < 10
  (then that path is the one to open).
- **MF-SC-c**: the path difference of At_ij falls between 0.125 and 0.0625 by 3 to 8, as E saw
  between 0.25 and 0.125. Refuted outside.

### Prediction FQ (09:30Z; first written as 09:36Z by estimate, corrected from `date -u`): Track C's question 4, the round-sphere mean expansion against the finder's grid

Reading of `athenak/src/z4c/fastflow.cpp` [VERIFIED by reading]: the surface integrals (area,
mean expansion, hrms; lines 1690-1702) are quadrature sums over the Gauss-Legendre grid built
by `GaussLegendreGrid(pmbp, ntheta, 1.0)` (line 182; `geodesic-grid/gauss_legendre.cpp`: ntheta
points in theta, 2 ntheta in phi); lmax only sets the spectral shape (a_lm up to lmax), and a
round sphere is a00 alone, so its shape derivatives vanish at every lmax. The code does not
tie ntheta to lmax; C's runs set ntheta = lmax + 1, so C's "lmax dependence" of a round
sphere's mean expansion is a dependence on ntheta: the quadrature of an expansion that is
rough on the cell scale (Gauss-Legendre with ntheta points is exact to degree 2 ntheta - 1;
mesh A's finest cells at r = 1.3 M give angular content up to l ~ pi r/dx ~ 130 at M/32).
Test (`analysis/b60/fq_scan.sh`, C's restart file cc.00040 of G3A-60 at 340 M read in place,
C's executable `core_nrpic_v10/athena_cpu_omp` and scan settings; reader `fq_read.py`):
- **FQ-a**: ntheta 33 with lmax 16 gives the scan rows (area and mean expansion of the 48
  round spheres) of C's g32 (ntheta 33, lmax 32) to 1e-10 relative. Refuted by any larger
  difference (then lmax enters the round-sphere integrals).
- **FQ-b**: ntheta 17 with lmax 16 repeats C's g16 rows to 1e-10 (control of the set-up).
- **FQ-c** [JUDGEMENT]: ntheta 65 (lmax 32) moves the mean expansion from the ntheta-33 values
  by less than the step from 17 to 33 did (max over the spheres); the area by less than 1e-4.
  If it moves as much or more, the integral is not converged at ntheta 33 either, and the
  answer to C is a finer quadrature (or a smoothing) rather than lmax.

### Outcome V12 (09:32Z), run core-20261202-091951-b9ae5d5, figure core-20261202-093227-c08dcb0

**V12 HOLDS**: 75 of 75 items identical (geo 2, boris 2, dep 1, east 12, os 16, jeans 5,
binary 1, c1 5, c2 3, c3 14, c4 4, c5 10), classes a, b, a+b, other empty: REGRESSION PASS.
The clerk's `.work/build_cpu_v12/src/athena` (c5445df4) writes the bytes of core's published
`core_nrpic_v12/athena_cpu` (36c641be). Figure looked at (twelve bars, one colour). Line in
`RELEASE-v0.12.md` (section "Release builds against core's published executables"). Disk:
8.0 GB in the run directory (both executables' outputs), superseded with this line.

### Outcome MF-SC (10:01Z), runs core-20261202-093236-9b5bec9 (six members, all exit 0) and reader core-20261202-100055-fea4242 (figure fig_mf_selfconv.png looked at)

- **MF-SC-a HOLDS**: phi, K, chi, gxx self-converge with Q = 15.4 to 16.8 in both paths at all
  seven dumps (0.49 <= t <= 3.44).
- **MF-SC-b REFUTED** (my weak judgement was wrong): At_ij and Pi ALSO self-converge at fourth
  order in both paths: Q(At_ij) = 16.4 to 16.9, Q(Pi) = 16.1 to 17.0, the two paths equal to
  three digits in Q. Neither path has a lower order; the window's switch-on does not lower it at
  these decks (as Track E's F9 scan found for lambda below 1).
- **MF-SC-c REFUTED**: the path difference of At_ij does NOT fall by 3 to 8 from Courant 0.125 to
  0.0625; D(0.125)/D(0.0625) = 0.71 to 2.49. It falls by 15.4 to 15.9 from 0.25 to 0.125 where it
  is above a floor (t = 1.47, 1.96) and by 4.3 to 7.3 where it is near it.
- What the numbers say [VERIFIED for these decks; the reading of the floor is JUDGEMENT]: the
  difference between the paths is 1e-3 to 1e-2 of either path's own step error (At_ij at t = 1.47:
  D(0.125) = 4.6e-15 against e2 = 6.3e-13; phi at t = 2.45: 2.9e-14 against 3.5e-12), and at the
  finest step it sits at an absolute floor of 2e-16 to 2e-14, about the rounding of the
  background-sized variables, which does not fall with the step. Track E's "about second order"
  of At_ij and late Pi (factors 4 to 7 between 0.25 and 0.125, 7.7e-8 of the perturbation) is the
  path difference running into that floor while the perturbation of At_ij decays (rms 2.7e-7 at
  t = 0.5 to 3.8e-9 at t = 3.4, so a fixed floor of 3e-16 grows to 7e-8 of it). The two paths are
  the same integrator to rounding; there is no second-order term in either.

### Outcome P-h7 (10:02Z), run core-20261202-092550-28f41f3 (still running its last cycles at this entry)

**P-h7 HOLDS for the count, FAILS as written for the cycle.** The column nmb of
`os.nrpic.hst`: 288 at t = 0, 344 at cycle 9 (t = 0.643), 400 at cycle 17 (t = 0.927), **1632 at
cycle 25** (t = 1.069), and 1632 to cycle 33 (the last row read): the corrected model's sequence
exactly (`blocks_model2.json` in the same run). The cycle I predicted (20, t = 0.98) was wrong:
regrids fall every 8 cycles from cycle 9 (refinement_interval 8), and the card log's "cycle=20"
was its last progress line before the fatal regrid, not the regrid's cycle. The first model's
624 is refuted by the processor as by the card. Cost on processors: about 25 s per cycle at
1632 blocks on 4 threads of the v0.9 threaded build at a load near 90.

### Prediction C2-OS4 amended before queueing (10:02Z)

The block limit of the card line is raised from 1800 to 2000 (about 66 GB at 33 MiB per allowed
block, measured 66,043 MiB at 2000 in JOURNAL-cosmo-amr.md), so that a later Loehner refinement
of a few dozen blocks cannot stop the run again; list `analysis/c2_os/c2_os4.list` (committed).
C2f and C2g' as written at 09:25Z (at most 1700 blocks used, at most 0.75 card-hours, a horizon
before 25 M, exit 0).

### Outcome FQ (10:12Z), scan run core-20261202-100149-059158f (3 cases, exit 0; C's restart file read in place), readers core-20261202-101123-92be09a and -101143-16ad482 (figure fig_fq_scan.png looked at)

- **FQ-a HOLDS**: ntheta 33 with lmax 16 gives the 48 scan rows of C's g32 (ntheta 33, lmax 32)
  exactly (area and mean expansion differ by 0): lmax does not enter a round sphere's integrals.
- **FQ-b HOLDS**: ntheta 17, lmax 16 repeats C's g16 rows exactly.
- **FQ-c HOLDS**: ntheta 65 (lmax 32) moves the mean expansion from ntheta 33 by at most 9.95e-3
  (the step 17 -> 33 was 3.32e-2), the area by at most 4.4e-5. The shift is smooth in r (figure:
  an offset of 0.0075 to 0.010, no noise), so it is a quadrature bias of a field with structure
  on the cell scale, not scatter.
- Zero of the round-sphere mean expansion and its area mass (reader 2): ntheta 17: r = 1.3637,
  0.9771; 33: 1.4415, 1.0005; 65: 1.4627, 1.0070. Steps 0.0234 and 0.0065, ratio 3.6, an order of
  about 1.85 in ntheta [measured on three grids, so the order is an estimate]. Not converged at
  ntheta 33 at the 0.6 per cent level on this slice. [JUDGEMENT] The value at 65 exceeds the ADM
  mass in shells C reported for this slice family (1.0010 at R = 100 M, C-20261202-055316-dc12714),
  which an apparent horizon cannot (Penrose inequality): the zero of a round sphere's mean
  expansion is not a horizon-mass estimate at this precision on this slice, or the slice's
  expansion carries a mesh error above that level; a run with a known horizon decides.
- Consequence for NEXT_SOURCE item 15: no source change is indicated by this; the deck setting
  ntheta > lmax + 1 (oversampled quadrature) is the first remedy, and a smoothing would only move
  the bias.

### Session close (10:17Z), batch 60

P-h7 ended at cycle 36 with 1632 blocks from cycle 25 on (its last clause, "stays at 1632 to
cycle 36", HOLDS; run closed completed). Done: V12 (75/75, RELEASE-v0.12 line); C2 block count
explained and reproduced, h7 re-entered as q0160 (priority 2), h8 shown not to fit one card;
MF-SC answered Track E's request 2 (both paths fourth order, difference at a rounding floor; two
of my three clauses refuted); FQ answered Track C's question 4 (ntheta, not lmax; all three
clauses held); Track A's item 14 change and cost; posts to E, A, C; acks 46, 47, 53-56;
NEXT_SOURCE one order; OPEN.md batch-60 section; DISK.md batch-60 reading. Failed predictions of
mine, kept: P-h7's cycle (20 predicted, 25 measured), MF-SC-b and MF-SC-c. Headings first written
by estimate and corrected: C2 predictions (09:43 -> 09:25), MF-SC prediction (09:37 -> 09:28),
FQ prediction (09:36 -> 09:30), V12 outcome (09:33 -> 09:32), MF-SC outcome (10:04 -> 10:01).
Card time: none run; q0160 waiting (0.8 card-hours asked). Processors: at most 6 cores at once.
No local run open at close.

## Batch 64, core lead (Opus), session core-lead-64 (from 14:10Z)

Merged main and `origin/core/tt-second-order` (no line of `athenak/src/`; source still that of
core-v0.12, `git diff core-v0.12 HEAD -- athenak/src` empty). q0156 and q0163 waiting at 14:10Z.

### Predictions, 14:20Z (before any run of this session)

**TT2-U** (unit tests of `python/nrpic/sf_tt2.py` on the merged tree, `t_unit.py`): the 30 checks
hold as on the branch (runs core-20261202-135358-fdb514b, -140303-e8dfda1). Refuted if any fails.

**Flat-potential defect** (Track E's F8 helper, runs E-20261202-092234-1e045ef, -093733-d890ced).
Reading of the source before any run: in `SfPotentialEval` (`scalar_field.hpp`) the derivative of the
cubic Hermite polynomial is `((6t^2-6t) f0 + (3t^2-4t+1) d0 + (-6t^2+6t) f1 + (3t^2-2t) d1)/h`. On
the F8 flat table every node holds V = V0 = 0.1194 (not V - V0) and dV = 0. Without contraction the
two products are exact negatives and dv = 0 exactly (E's hand evaluation). The processor build is
`-march=icelake-server` (Kokkos_ARCH_ICX) with GCC, whose C++ default is `-ffp-contract=fast`: if the
sum is contracted to fma(b, f1, a f0), dv = (rounding error of a f0)/h, up to 0.5 ulp(0.18)/4.49e-10
= 3e-8 and of either sign, changing with t from stage to stage. Candidate cause A: this rounding,
of the large equal node values divided by the node spacing. Then:
- FD-0: E's D3 deck (noise_mode_scale = 0, tlim = 1) on `.work/build_cpu_v12` reproduces E's history
  byte for byte (processor runs repeat); <Pi> and Pi_b leave -6.734e-10 exp(-3t) at the first step.
- FD-1: the same table with V - V0 = 0 at every node and `v_offset = V0` (same V to rounding, dv = 0
  exactly whatever the contraction): <Pi> follows the free decay; the per-step residual against
  one step of the free decay below 1e-14 absolute (vs ~1e-11 to 1e-10 in FD-0); no sign change.
  Refuted (candidate A not the cause) if the zig-zag stays above 1e-12.
- FD-2: every 10th node (h x 10, same values): the rms per-step residual falls by about 10 (3 to 30).
- FD-3: the step halved (cfl 0.005): the rms per-step residual halves (0.3 to 0.8 of FD-0).
- FD-4: Pi0 x 100: the absolute per-step residual the same as FD-0 within a factor 3 (E's D2 shape).
- FD-5 (deciding for the contraction): the release source built with `-ffp-contract=off`
  (`scratch/core/build_b64_nofma`, own build) on the FD-0 deck: residual below 1e-14, no zig-zag.
  Refuted if the zig-zag stays: then the cause is another term and A is withdrawn.
- FD-6 (the segmentation fault): E's L01 deck (kicks on) to t = 1 under gdb on the release build
  (RelWithDebInfo, -g): the fault is in the table branch of `SfPotentialEval` with phi = NaN: both
  tests `s <= 0` and `s >= smax` are false for NaN, `static_cast<int>(NaN)` gives INT_MIN on x86, and
  `tab(0,n)` reads far outside the table. The guard does not stop first because it tests after the
  cycle, while a NaN phi made in one stage is read by the next stage's right-hand side (and by the
  source assembly) inside the cycle. Refuted if the backtrace points elsewhere.
- FD-7 (why kicks blow up): the lockstep's eps2 = 6 + 2 V'/(H Pi_b) - 2 eps1 sets the friction
  (3 - eps2) H of every mode function and the source S_R; with V' a rounding of ~1e-9 and Pi_b ~
  1e-10 eps2 jumps by tens from stage to stage and diverges where Pi_b crosses zero. With the zeroed
  table + v_offset, kicks on, the run is finite to t = 1 (and so with the no-contraction build).
- FD-8 (older releases): the Hermite code is unchanged since the scalar field module (2026-11-15,
  ba3761938): the v0.11 and v0.10 processor builds reproduce FD-0's zig-zag.
- FD-9 (Track E's results): only `future/f4`, `future/f11` and `future/f8` decks use `potential =
  table` (grep of E's worktree, 14:18Z); G2 and G3 production use analytic kinds and are not touched
  by candidate A. For an f4 and an f11 deck, the homogeneous Pi_b of the release build and of the
  no-contraction build differ by less than 1e-6 of Pi_b (their Pi_b is many orders above 1e-10).

### Prediction F4-K, 14:22Z (before the run)

Track E's F4 box S (`S32_w02_c05`, 32^3, cfl 0.05; E's run E-20261202-092917-e7142a2 on core-v0.12):
<|M|/[M]> rises to 4.1e-3 at t = 3 and is 3.6e-3 at 64^3 (not a mesh term). If it is the second-order
residual of the scalar kicks (Pi, Khat, At_ij) derived on `core/kick-order2` (interface text sections 0,
3, 8: J_a = Q_a[H, s], which the option removes at every wave vector but zero), then with the executable
`scratch/core/exe/core_kick-order2b/athena_cpu`:
- F4-K0 (option absent): the constraint history `f4.sf.con.hst` equals E's v12 rows to t = 3 byte for
  byte (the option absent keeps the bytes of core-v0.12).
- F4-K1 (option on): <|M|/[M]> at t = 3 falls by a factor 3 or more (below 1.4e-3); what stays is the
  slice's second-order part, the box mean of M_a (uncancellable on a torus) and the truncation part at
  the top shells (6 to 16 per cent of the kicks' residual on 32 cells, section 8.7). <|H|/[H]> is not
  made larger than without the option by more than a factor 2.
Refuted (the residual is not the kicks' second-order residual) if the reduction at t = 3 is below a
factor 2. Not addressed by this run: the paired deviation of box R's lowest shells (falls by 1.36 at
half the step), which is a first-order quantity in a box the option does not touch at first order.

### Prediction FF, 14:28Z (Track A's note: filtered int_E moves by 9.4e-6 with the new spread)

Reading of the source first (`particles/nrpic.cpp` `NrpicFilterPass`, `NrpicFilterSources`, core-v0.12): every
pass has weights summing to one, ghost cells are filled by copy at equal level and by restriction/prolongation
across levels, and the code's own comment says the filtered integrals "differ from the particle sums by a small
amount" because the filter acts across refinement boundaries and on E (which carries 1/sqrt(gamma)). Candidate
L: the filter is not conservative at level faces (a fine cell next to a face is filtered with prolonged ghosts,
the coarse cell under it with restricted values: the two sides do not exchange equal and opposite amounts).
Test (`analysis/filter_faces/run_ff.sh`, flat space so the metric weight cannot act, periodic faces, Track A's
filter nfilter = 2 + compensation, 10^4 particles, three cycles, `.work/build_cpu_v12`):
- FF-U (one level): |int_E_filtered/int_E - 1| below 1e-13 at every cycle.
- FF-S (two static levels): the same ratio between 1e-7 and 1e-3, at least 1e4 times FF-U.
Refuted (L not the cause) if FF-S is within a factor 100 of FF-U.

### Outcomes TT2-U, FD-0 to FD-8, FF (14:32Z)

- **TT2-U HELD**: 30 of 30 checks on the merged tree (run core-20261202-141530-f0cdc55, `fig_tt2_unit.png`
  looked at: closed form and integrator coincide, fourth order, remainder ~ eps^2).
- Flat-potential defect, reading core-20261202-143102-78ab806 of runs core-20261202-141626-43940a3 (v12:
  Z0, Z2, Z3, Z4, K0), -142003-a111710 (v12: Z1, K1 with v_offset in the deck; the first Z1/K1 were
  refused: a fresh start refuses a key the deck lacks), -141821-e29ec70 (no-contraction build: Z0, K0),
  -141628-d94cfb0 (v11, v10, v07: Z0). Measure: residual of each step against one RK4 step of the free
  decay with the row's own K and lapse (`flat_read.py`); `fig_flat_defect.png` looked at.
  - **FD-0 HELD**: v12 Z0 rms step residual of <Pi> 1.11e-10 (max 2.39e-10), sign change at t = 0.2356,
    Pi(1)/free = -1.18; E's D3 numbers (+7.55e-11 at 0.236) reproduced.
  - **FD-1 HELD**: zero table + `v_offset = V0`: rms residual 1.46e-22, Pi(1)/free = 1.0000003 (the 3e-7 is
    my reader's trapezoid of K, the same in every clean case). No sign change.
  - **FD-5 HELD (deciding)**: the release source built with `-ffp-contract=off` (only flag that differs from
    `.work/build_cpu_v12`; `scratch/core/build_b64_nofma`) on the Z0 deck: rms residual 1.46e-22, identical
    to Z1. CAUSE NAMED (both runs could have failed): the compiler contracts the Hermite derivative of
    `SfPotentialEval` into a fused multiply-add, so the products (6t^2-6t) f0 and (6t-6t^2) f1 of two equal
    node values 0.119 no longer cancel; dv = (rounding of a f0)/h with h = 4.49e-10 is a few 1e-9, of either
    sign, a new value at every stage. GCC's default for C++ is `-ffp-contract=fast`, the build is
    `-march=icelake-server`; [JUDGEMENT] nvcc's default `--fmad=true` does the same on the cards.
  - **FD-2 HELD** in range: every 10th node: rms 3.95e-12, 28 times smaller (predicted about 10, 3 to 30).
  - **FD-3 FAILED as written**: half the step gives rms 1.04e-10 per step, 0.93 of Z0 (predicted 0.3 to 0.8):
    the kick per step does not scale with the step; sign change at t = 0.53, Pi(1)/free = -12.5. Why the
    per-step size is step-independent is not found [TO VERIFY]; noted because Track E's F4 velocity error
    also falls only by 1.36 at half the step.
  - **FD-4 HELD**: Pi0 x 100: rms 1.61e-10 (1.45 of Z0), no sign change, Pi(1)/free = 0.895.
  - **FD-6 HELD in the function, NOT in the caller**: v12 K0 under gdb: SIGSEGV in
    `scalarfield::SfPotentialEval` (table branch), `scalar_field.hpp` line 109 `tab(0,n)`, phi = -nan,
    called from `ScalarField::NoiseBackground` <- `NoiseModeRHS` <- `NoiseStage` (stage 4) <- `CalcRHS_`
    (`scalar_field.cpp` 312): the HOST lockstep background phi_b became NaN, not a mesh cell (I predicted
    the mesh kernel or the source assembly). For NaN both `s <= 0` and `s >= smax` are false and
    `static_cast<int>(NaN)` is INT_MIN on x86. The guard tests Z4c fields and deposited sources after a
    cycle; it never sees the lockstep vector, which is integrated on the host inside the stage.
  - **FD-7 HELD**: kicks on with the zero table (v12, K1) and with the no-contraction build (K0): finite to
    t = 1, residual 2.5e-22; with the release table the box blows up from t = 0.45 and faults at t = 0.75.
  - **FD-8 HELD**: v11, v10 and v07 give the bytes of v12's Z0 history numbers (identical rms, flip time,
    end value): every release with the table potential (scalar field since 2026-11-15) has it.
  - The run wrappers of -141626, -141821 and -141732 report exit 2: I edited their scripts while they ran
    (bash reads a script as it goes; "syntax error near `}'" after the last case). Every case had ended
    (rc.txt); kept as a trap in HANDOFF.
- **FF HELD** (run core-20261202-141944-8243fba, reading -142122-501c734, `fig_filter_faces.png` looked at):
  one level |int E_filt / int E - 1| <= 1.07e-14 at every cycle; two static levels 6.5e-4, 4.2e-4, 1.6e-4,
  1.4e-4 at cycles 0 to 3 (flat space: the metric weight cannot act). Candidate L named as a cause: the
  source filter is not conservative at level faces.

### Outcome F4-K (14:38Z): runs core-20261202-141732-c044711 (off), -142222-7d4b361 (on; the first "on",
-141735-d275004, was refused: the option must be in the deck on a fresh start), reading -143702-a7112a8,
`fig_f4k.png` looked at

- **F4-K0 HELD**: with the option absent the 39 rows of `f4.sf.con.hst` to t = 3 equal E's core-v0.12 rows
  (E-20261202-092917-e7142a2) byte for byte (max difference 0).
- **F4-K1 FAILED as written (the reduction at t = 3 is 1.06, predicted 3 or more)**: <|M|/[M]> off/on =
  6.29e-5/1.84e-5 (3.4) at t = 1.02, 1.35e-3/3.80e-4 (3.6) at t = 1.96, 4.09e-3/3.85e-3 (1.06) at t = 2.98;
  the figure shows the option ahead by up to a factor 10 near t = 1.4 and the curves joining from t = 2.5.
  So while the shells enter, most of the momentum residual is the kicks' second-order residual (it is
  removed); at t = 3, where E quotes 4.1e-3 and its non-falling with the mesh, it is NOT: by my criterion
  the t = 3 residual is something else. What is measured beside it: the absolute rms|M| falls from 2.36e-11
  (t = 1.96) to 4.12e-12 (t = 2.98) without the option (3.85e-12 with it), so the rise of the relative
  measure after the kink is the fall of its normaliser [M] (the matter momentum density Pi d phi falls with
  Pi in the USR phase after the kink) [JUDGEMENT on the reading; [M] itself not printed by my reader].
  Not identified: what the remaining 3.85e-12 is (candidates: the slice's own second-order part, the kink's
  time sampling dt/w, the table's rounding of item 16); no run of mine tests them. <|H|/[H]>: the spike at
  t = 0.4 (7e-11) is the same with and without the option; the option lowers H by up to 6x near t = 1.5.

### Outcome FD-9 (14:58Z): runs core-20261202-142340-704889d (release) and -142402-83d4fe9 (no contraction),
readings -144731-85812a2 and -145832-16aebe9

**FD-9 HELD** for the four decks as far as they ran: homogeneous (noise_mode_scale = 0) Track E decks, max
over rows of |Pi_b(release) - Pi_b(no contraction)| / max|Pi_b|: f9_usr32 (inflection, Pi_b down to 2.6e-7)
6.0e-15; f9_sr32 (quadratic) 2.0e-15; f11 pa_s1 (table) 9.4e-12; f4 R32b (table) 3.5e-15 to t = 2.43 (before
the kink; the run was still going at 14:58Z, nlim 800). <Pi> the same order. So the contraction does not
move the homogeneous evolution of these decks beyond 1e-11; the G2/G3 production kind (inflection) is
untouched. What FD-9 does not measure: the effect on the perturbations of a table deck (white noise of
size eps V0/h per cell), which is Track E's F4 box R question (offered to E as a deck test).
- FD-9 final (reading core-20261202-151351-1513d07, `fig_fd9.png` looked at; both runs closed completed):
  f4 R32b to t = 5.97 (nlim 800): max relative difference of Pi_b 3.1e-12, rising at the kink (t ~ 2.6) to
  about 3e-12 and decaying after it; <Pi> 5.7e-12. The other three as above (6.0e-15, 2.0e-15, 9.4e-12).
  The figure's f4R line is straight after t = 3.2 because its history is written every 8 cycles and the run
  stopped at nlim. FD-9 HELD for all four decks (below 1e-6, in fact below 1e-11).

### Session close (15:16Z), batch 64

Done: tt-second-order merged (30/30); the flat-potential defect found and named (contraction of the
table derivative; host-lockstep NaN -> INT_MIN index; all releases since v0.7; only E's table decks);
F4-K answered (the option removes the box-S residual while the shells enter, not at t = 3); Track A's
filter question answered (not conservative at level faces); NEXT_SOURCE one order after batch 64 with
items 16 and 17; posts to E, A, C, orch; acks 54-59; STATUS, HANDOFF, DISK. Failed predictions kept:
FD-3, FD-6 (caller), F4-K1. No card run entered; q0156, q0163, q0160 waiting at 15:13Z (nothing judged;
no release can be announced). Processors: at most 7 at once for about two minutes at 14:20Z (the build's
4 jobs overlapped the first runs; noted), otherwise at most 6. No local run open at close.

## Batch 72 (2026-12-02 18:56 PST to 19:34 PST, session core-lead-72): release session of core-v0.13

### The five card checks, judged as written (18:58 to 19:06 PST)

Each run closed in its slot worktree (`nrpic-run finish`), judged with the script its journal names
(registered there), figures looked at, the outcome appended to that journal, committed and pushed on
that branch; nothing else changed there (each slot merged main first).

| entry | branch | card run (job) | judge run | held | FAILED as written |
|---|---|---|---|---|---|
| q0156 | core/kick-order2 | core-20261202-160340-5b5772c (6091) | core-20261203-025714-ea49928 | K1, K2, K5 | K3 (rms(H) max of C_BP 1.56e-6 and C_BM 5.42e-7 against 3 x ~2e-9; rms\|M\| median of C_64 1.52e-4 against 3 x 3.91e-5); K4 at cycle 21 (1.04e-5 against 6.98e-6) |
| q0163 | core/tracks-acf | core-20261202-220625-763932d (6110) | core-20261203-030013-23ef39b, by column core-20261203-030149-8212848 | K2, K3, K4 (by hand), K5 reported | K1 second part: sum_m card against processor 1.004e-12 against 1e-12 |
| q0167 | core/kick-family | core-20261202-234846-c8ef5d4 (6116) | core-20261203-030238-2167f1b | K1, K2, K5 (all members); K4 (time) | K3 for pi, flow, time (rms(H) max 5.42e-7 against 3 x 2e-9 to 5e-9); K4 for pi (cycle 11) and flow (cycles 17, 25) |
| q0168 | core/defects | core-20261203-014316-d193272 (6121) | core-20261203-030436-bb3a1ab | K1 residual parts, K2, K3, K4, K5 | K1 last part: <Pi> card against processor 1.026e-12 of its maximum against 1e-12 |
| q0171 | core/noise-draws | core-20261203-021930-6b7d3f8 (6128) | core-20261203-030520-16a6d6c | K1 (all four); K2 for SRa, UTi | K2 for SRi (24.0) and USi (10.3), con column 16 (values at 1.5e-15) |

Every one of the five fails a clause as written. Rule of decision 0063 item 2: each branch is HELD FOR
RULING and left out, and each stands on one that failed anyway (defects on tracks-acf, kick-family on
kick-order2, noise-draws on all). The only branch of the order that holds is core/tt2-ensemble
(Python only, no card check; its 56 unit checks held on its branch, run core-20261202-192234-f5157f9),
which stands on none of the four. The release file's first line is therefore HELD FOR RULING.

### The merge (19:08 PST)

`git merge --no-edit origin/core/tt2-ensemble` (108e62be) into core/nrpic: 40d18302, no conflict.
`git diff core-v0.12 HEAD -- athenak/src` is empty [VERIFIED]: the source of the processor and card
executables is that of release core-v0.12, so no new build of the merged tree is made (it would be a
rebuild of the v0.12 source); `scripts/` equals main's.

### Predictions before the unit tests of the merged tree

- U1 `analysis/tt_second_order/t_unit.py` (sf_tt2): 30 of 30 hold, as on core/nrpic in batch 64
  (core-20261202-141530-f0cdc55) and on core/defects (core-20261202-164241-f5301d8); the branch changed
  `sf_tt2.py` by twelve lines (a docstring and the leak note) [to be read]. Refuted by any failed check.
- U2 `analysis/tt2_ensemble/t_mean_unit.py` (sf_tt2_mean): 56 of 56 hold, as on the branch
  (core-20261202-192234-f5157f9). Refuted by any failed check.

### Outcomes U1, U2 (19:09 PST)

**U1 HELD** (run core-20261203-030814-ab5ad9f): 30 of 30 checks of `sf_tt2`, failed: none; `fig_tt2_unit.png`
looked at (closed form and integrator on one curve; order four; remainder as eps^2). **U2 HELD**
(core-20261203-030824-e30b069): 56 checks, 0 failed; `fig_tt2mean_unit.png` looked at (4000 draws on the
mean reference at 1 within the error bars, the two controls at 0.5 and above 1.3; one realisation's variance
on the exact value).

### Rounding yardsticks for the two failed clauses that compare a card with one processor run (predictions, 19:15 PST)

These do not re-judge anything: the clauses stay failed as written. They give the ruling the processor's own
spread at the two quantities, which the clauses' authors did not measure (decision 0063 item 2: a card check
predicts card against processor; 0067, 0068: such a quantity is judged against rounding realisations).
Script `analysis/release_v13/yardsticks.py`, one core.
- **D1** (q0163 K1, sum_m of k1_dcs_u, two cycles): the processor build of core/tracks-acf and the serial build
  of release core-v0.12 write the same sum_m, 4.000000000004016 (the branch does not touch the sum of the
  masses); the threaded build of core-v0.12 (two threads) writes a sum_m that differs from the serial one by
  1e-13 to 4e-12 relative (another order of summation). Refuted (for "the branch did not change sum_m") if the
  release's serial value differs from the branch's processor value; the threaded build equal to the serial one
  to the last digit would leave the order reading untested, not refuted.
- **D2** (q0168 K1, <Pi> of k1_flat against the processor run of the judge, core-20261202-164505-459c4c1): two
  realisations with cfl_number 0.01 (1 +- 1e-12) on core_defects/athena_cpu give the same quantity
  (max over rows of |<Pi>_r - <Pi>_base| over max|<Pi>_base|) between 3e-13 and 3e-12, the card's 1.026e-12
  inside or near that range (rows compared by index; a step change of 1e-12 moves the row times by 1e-12 of t).
  Refuted if both realisations stay below 1e-13 (then the card is ten times outside the processor's spread).

### Outcomes D1, D2 (19:13 PST), run core-20261203-031118-69b2ad0 (`fig_yardsticks.png` looked at)

- **D1, main part HELD**: sum_m/4 - 1 = 1.0040857e-12 for the branch's processor build AND for the serial build of
  release core-v0.12 (`.work/build_cpu_v12`), in every row: the branch did not change the sum of the masses; the
  card writes exactly 4. The threaded build of core-v0.12 (two threads) writes 4 (1 - 8.9e-14): another order of
  summation, another last digit. **My range for the threaded value failed** (8.9e-14, predicted 1e-13 to 4e-12).
  So q0163's K1 failure is the order of a sum of 40000 particle masses that release core-v0.12 already rounds
  this way on processors [measured on processors; the card's order not tested].
- **D2 HELD**: the step realisations give 1.31e-12 (x (1 + 1e-12)) and 8.9e-13 (x (1 - 1e-12)) for the clause's
  quantity; the card's 1.026e-12 lies between them. The figure shows the card curve inside the band of the two
  dashed curves at every row. So q0168's K1 bound of 1e-12 was below the processor's own rounding of this
  quantity (the clause had no yardstick).
Neither clause is re-judged: both stay FAILED as written; these numbers are for the ruling.

### Candidate tests while the release is held (predictions, 19:22 PST)

Purpose: the tests the union's session left (UNION-v13.md section 4) run now on the candidate, so that a ruling can
be followed at once. The candidate is the tip of core/noise-draws, 9dfa9eadd, a clone in
`scratch/core/tmp/trial_v013` (its `athenak/src` tree 08f070fa equals that of b5c14a8cc, the source of the
published `scratch/core/exe/core_noise-draws/` executables [VERIFIED by `git rev-parse`]); threaded and MPI
processor builds made from it in this session (`.work/build_cpu_omp_v13rc`, 330 s on 4 jobs, rc 0;
`.work/build_cpu_mpi_v13rc`, `CMAKE_EXTRA=-DAthena_ENABLE_MPI=ON`). Serial candidate =
`core_noise-draws/athena_cpu`. Script `analysis/release_v13/cand_tests.sh`; nothing is merged or published.
- CT1 scalar-field regression (`noise_tensor/t_regress.py`, base `.work/build_cpu_v12`): every file of the eleven
  decks identical (none of them uses `potential = table`, the only path the change without an option alters).
  Refuted by any file in another class.
- CT2 restart test (`restart_finder/restart_test.py` against core-v0.12): ALL OK.
- CT3 MPI smoke (`release/mpi_smoke_v08.py`): the MPI build on one rank writes the 17 files of the serial candidate
  byte for byte; two ranks equal one rank (0.0), as for v0.9 to v0.12. Refuted by any differing file or column.
- CT4 chain tests (`scripts/tests/test_keep_rst.py --base 7a8da8c8a`, `test_submit_chain.py`): TEST PASS, 29 checks
  as in KRm of v0.12 (`scripts/` unchanged since). Refuted by any failed check.
- CT5 Python twins of the candidate: `sf_kick2` unit checks (`kick_order2/t_unit.py`) all hold; the table twin
  (`defects/t_twin.py`: the difference form exact on flat nodes under contraction, the old form not) all hold;
  the second draw's statistics (`noise_draws/draw_stats.py`: <|A|^2> = <|B|^2> = 1, <A conj B> = 0 within the
  sample's error, var Re(A conj B) = 1/2) hold. Refuted by any failed check.

### Prediction Z (19:33 PST), before reading CT5c in numbers

CT5c's script prints the second draw's statistics without a verdict. Reading: `analysis/release_v13/draw_z.py` turns
each of the 16 rows x 8 numbers (<|A|^2>, <|B|^2>, Re and Im of <A conj B> and of <A B>, var Re(A conj B),
P(|x| > 2)) into z against its sampling error at 200000 seeds (1/sqrt(N); sqrt(1/(2N)); sqrt(5/(4N));
sqrt(p(1-p)/N)). Expect: chi^2 per number between 0.7 and 1.4 (128 numbers, correlated within a row), largest
|z| below 3.5, and no row with |z| > 3. Refuted by any of these outside.

### Outcomes CT1 to CT5 and Z (19:36 PST), runs core-20261203-032038-4260563 and core-20261203-033324-13ae0f8

Every figure named here looked at.
- CT1 HELD: scalar-field regression, 180 of 180 files identical to `.work/build_cpu_v12` (`ct1.txt`, rc 0).
- CT2 HELD: restart test ALL OK (`ct2.txt`): no file differs, no conservation record missing, two header lines of
  the mesh history in each of A, rK24..rK27, K24..K27 and the chain (`ct2_restart/fig_restart_test.png`).
- CT3 HELD: M1 the MPI build on one rank writes the 17 files of the serial candidate byte for byte; M2 two ranks
  equal one rank, largest relative column difference 0.0 in `rso.cons.hst`, `rso.co_0.txt`, `rso.z4c.user.hst`
  (`ct3_mpi/fig_mpi_smoke.png`: curves on top of one another; the floor at 1e-17 is the plot's).
- CT4 HELD: `test_keep_rst.py` 29 checks held, TEST PASS (as KRm of v0.12); `test_submit_chain.py` 70 checks held,
  TEST PASS (figures `fig_keep_rst.png`, `fig_submit_chain.png`).
- CT5 HELD: `sf_kick2` units U1 to U5 ok; table twin checks 1 to 7 HELD (flat table: slope and curvature exactly 0;
  old form 3.09e-8 in the slope under contraction, the difference form 1.1e-19; `fig_twin.png`); second draw: Z
  held, chi^2 per number 0.87 over 128 numbers, largest |z| 2.52 (<|A|^2> of dof 0, mode (1,1,0)), no row above 3
  (`fig_draw_z.png`, `fig_draw_stats.png`: the 3.2e6 products follow e^{-2|x|} over three decades).
No failed prediction among CT1 to CT5 and Z. The candidate's processor tests all hold; the card clauses stay
failed as written and the release stays held for ruling.

### Session close (19:34 PST), batch 72

Release core-v0.13 HELD FOR RULING: every one of the five card checks failed a clause as written (q0156 K3, K4;
q0163 K1; q0167 K3, K4; q0168 K1; q0171 K2); no branch with source is in; core/tt2-ensemble (Python only) merged at
40d18302. Nothing tagged, nothing published as core_nrpic_v13; no build of core/nrpic (its source is v0.12's).
Done: five judgements in the slot worktrees (verdict commits e49bebacd, ccdeef64d, 51b20db39, 1246b4e38, 778f27b4f
and 9dfa9eadd, pushed); yardsticks D1, D2 for the ruling; the candidate (core/noise-draws 9dfa9eadd) built threaded
and MPI in `scratch/core/tmp/trial_v013` and tested, CT1 to CT5 and Z all held; RELEASE-v0.13.md, CHANGELOG section
core-v0.13 (held), interface texts (kick_second_order.md 8.8 per Track E's items a-e, noise_draws.md), READY of
core_kick-family corrected, READY.draft, NEXT_SOURCE order after batch 72, DISK.md (nothing deleted); posts to E, A, C,
orch; inbox 54-65 acked; STATUS, HANDOFF.
Failed predictions kept: the five card entries' predictions that their clauses hold (each in its branch's journal)
failed in the clauses above; D1's range for the threaded v0.12 sum_m (1e-13 to 4e-12) failed (8.9e-14).
At most 4 cores used (builds on 4 jobs, tests on 2); pause flag checked before each step, never present. No card
entry made; no local run of this session is left running.

## Batch 73 (2026-12-02 19:46 PST on, session core-lead-73): second release session of core-v0.13, the yardstick of decision 0083

Start 19:46 PST: `git merge --no-edit main` (decision 0083, batch-73 spec); pause flag absent; load 13. No source is
written in this session. Item 2 of 0083: core/tracks-acf and core/defects are let in (nothing to run). Item 3: the
yardstick below. Item 4: release what holds.

### The contraction-off build (19:49 PST)

Clone `scratch/core/tmp/trial_v013` (detached at 9dfa9eadd, `git rev-parse HEAD:athenak/src` = 08f070fa04af, clean).
The serial candidate `scratch/core/exe/core_noise-draws/athena_cpu` (sha256 ce4ca72f...) is the build
`wt/core-s3/.work/build_cpu_nd` (same sha256), configured by `scripts/build_cpu.sh` with `-DCMAKE_BUILD_TYPE=RelWithDebInfo
-DCMAKE_CXX_FLAGS_RELWITHDEBINFO=-O2 -g -DKokkos_ARCH_ICX=ON`, `CMAKE_CXX_FLAGS` empty (GCC's C++ default is
`-ffp-contract=fast`). The second build differs by one compiler flag:
`cd scratch/core/tmp/trial_v013 && JOBS=6 CMAKE_EXTRA="-DCMAKE_CXX_FLAGS=-ffp-contract=off -DCMAKE_VERBOSE_MAKEFILE=ON"
scripts/build_cpu.sh .work/build_cpu_nofma_v13rc` (the verbose makefile only prints the compile lines into the build log;
it changes no code). A compile line from its `build.log`:
`/usr/bin/g++ ... -ffp-contract=off -O2 -g -march=icelake-server -mtune=icelake-server -std=c++17 ... -c
.../athenak/src/shearing_box/orbital_advection_fc.cpp` [VERIFIED: the flag reached the compiler].

### Predictions before the yardstick runs (19:52 PST); criterion of 0083 item 3, fixed by the orchestrator

The cards' differences D (first session's judge runs core-20261203-025714-ea49928, -030238-2167f1b, -030520-16a6d6c)
and where they sit, read from the existing records before this run: q0156/q0167 K3(ii) rms(H) has its maximum at
cycle 0 in every label (C_BP 1.56e-6, C_BM 5.42e-7 relative, of an rms(H) of 8.75e-11, so 1.4e-16 and 4.7e-17
absolute: the rounding of the slice's constraint); the step realisations are identical there by construction.
C_64 rms|M| (q0156 K3(i)): the card's relative difference grows from 4e-7 at cycle 0 to 4.7e-4 at t = 0.4, median 1.52e-4;
rms|M| is 1e-12 to 5e-12, itself near the rounding floor. q0171 column 16 (last record): |card - P| = 8.77e-17 (SRi)
and 7.62e-17 (USi) on values 1.62e-15.

Y = the same script with the run of the contraction-off build in the card's place; part HELD (restated) if D <= 10 Y;
q0171's column in absolute difference.
- **Y1** (K3(ii) rms(H), C_BP and C_BM of q0156 and the six labels of q0167): the maximum of the contraction-off run sits at
  cycle 0 too, of the same kind (the rounding of a residual of 8.7e-11 made of terms of order one): Y between 1e-7 and
  1e-5 relative (absolute 1e-17 to 1e-15), D/Y between 0.1 and 10 in all eight parts. Refuted (for that part) if Y < D/10.
- **Y2** (K3(i) rms|M| median, C_64): Y between 2e-5 and 5e-4 (the contraction changes the rounding at every stage, as the
  card does; the step realisations' median is 3.9e-5), D/Y < 10. Most at risk of my predictions: the card also has its own
  sin, cos and exp (CUDA's), which the contraction-off build does not emulate; if the M field's difference on the card is
  driven by those in the 64^3 slice, Y could fall below 1.5e-5 and the part stays held.
- **Y3** (K4 at the failing cycles: q0156 cycle 21, D = 1.045e-5; q0167 pi cycle 11, D = 1.45e-6; flow cycles 17 and 25,
  D = 6.22e-6 and 2.64e-5): Y between 1e-6 and 5e-5 at each, D/Y < 10. Refuted where Y < D/10.
- **Y4** (q0171 K2, column 16 of SRi and USi): |Y| between 1e-17 and 3e-16 absolute (the contraction-off values differ from
  the contracting ones by a few per cent of 1.6e-15, like the card), D <= 10 Y. Refuted if Y < 8.8e-18 (SRi) or 7.6e-18 (USi);
  Y = 0 (bit-identical column) would mean the contraction does not reach this column.
- Orchestrator's prediction (0083 item 3), judged beside mine: Y of rms(H) at the first records in [1e-7, 1e-5]; Y of the
  reduction ratio (K4) above 2e-6; refuted wherever Y < D/10.
- **Y0** (identity of the other side): the processor twins of q0156 and q0167 were made with the branch builds
  (`wt/core-s7/.work/build_cpu_k2b`, `wt/core-s5/.work/build_cpu_kf`), those of q0171 with `core_noise-draws/athena_cpu`
  (the candidate). The candidate's contracting build `core_noise-draws/athena_cpu` run on C_BP, C_BM (q0156) and C_pi_P
  (q0167) writes the dumps and records of BP, BM, B_pi_P byte for byte (the union and noise-draws sessions found each
  branch's decks unchanged on the union, decision 0080 item 1). Refuted by one differing byte: then the twins are not the
  candidate's contracting build and the yardstick is measured against them only with that caveat.
Consequence fixed now: every part held -> all five branches (section 5 of RELEASE-v0.13.md); a part of q0156 failing ->
kick-order2, kick-family and noise-draws held; of q0167 only -> kick-family and noise-draws held; of q0171 only ->
noise-draws held.

### OS run with the mass record: deck, smoke test, prediction (20:08 PST; entered only once the release executable is fixed)

Deck `analysis/release_v13/os_mass.athinput` = `problems/os/os_amr.athinput` plus `<z4c> adm_mass_*` (spheres r = 25, 50,
100; the mesh ends at |x_i| = 155 M, so NEXT_SOURCE's r = 200 does not fit), record every 1 M; list `os_mass.list`: the C2
member n26 (particle and table files of core-20261128-184444-353f6cf), t to 60 M, restart files every 20 M,
max_nmb_per_rank 1800. Processor smoke test, two cycles, candidate `core_noise-draws/athena_cpu` (run
core-20261203-035647-007c136): exit 0; record of cycle 0: M_psi = 1 + 8.7e-8, 1 + 9.0e-8, 1 + 9.1e-8 at r = 25, 50, 100;
M_adm/(1 + 1/2r)^3 - 1 = 8.7e-8 at r = 25 (1.0612080924 against 1.061208) and the same at 50 and 100.
**Prediction OS-M** (card run, released card executable):
- (a) at t = 0 the card record equals the processor's of the smoke test to 1e-12 relative in every column.
- (b) outside the matter the slice changes only after a signal from the collapsing ball arrives (time symmetric data,
  K = 0 outside, 1+log lapse and Gamma-driver shift start from rest): at r = 100 no record to t = 60 moves from its t = 0
  value by more than 1e-6 relative (the gauge front, at most sqrt(2) M per M, reaches r = 100 after t = 67); at r = 50
  the records before t = 30 stay within 1e-6, then the passage of the front moves M_adm and M_psi by 1e-4 to 1e-2 for a
  few tens of M (width of the passage to be measured; not predicted closer); at r = 25 the passage starts near t = 14.
- (c) M_adm(r)/(1 + 1/2r)^3 - 1 and M_psi(r) - 1 within 1e-3 at every record outside the passage (NEXT_SOURCE row 8).
- (d) m_out = 0 on all three spheres at every record (the dust ball of radius 5 M only falls inward).
- (e) cost: 0.1 to 0.3 card-hours (five members to 25 M took 0.336, run core-20261129-041101-63301bc).
Refuted: (a) by a difference above 1e-12; (b) by a move above 1e-6 at r = 100 before t = 60; (c) by a record outside the
passage beyond 1e-3; (d) by m_out other than 0; a stop of the run before t = 60 refutes the plan, not the record.

### Outcomes of the yardstick (20:20 PST): runs core-20261203-035226-e541001 (contraction-off members, 13 runs, 1432 s for C_64), core-20261203-035235-bc6f28b (Y0 members), judge core-20261203-041639-d8181bb, maxima core-20261203-041932-fe4cad2

Figure `table/fig_yardstick.png` of the judge run looked at: every card difference (red) lies below its bar 10 Y; D/Y
between 0.05 and 4.9 (cosmetic: the part numbers 10 to 15 crowd on the right panel's axis).

| entry | part | D (card - proc) | Y (off - proc) | D/Y | verdict (0083) |
|---|---|---|---|---|---|
| q0156 | K3(ii) rms(H) max, C_BP | 1.562e-6 | 3.189e-7 | 4.90 | HELD |
| q0156 | K3(ii) rms(H) max, C_BM | 5.421e-7 | 2.889e-6 | 0.19 | HELD |
| q0156 | K3(i) rms\|M\| median, C_64 | 1.521e-4 | 2.906e-3 | 0.05 | HELD |
| q0156 | K4 cycle 21 | 1.045e-5 | 1.455e-4 | 0.07 | HELD |
| q0167 | K3(ii) rms(H) max, C_pi_P / C_flow_P / C_time_P | 1.562e-6 | 3.189e-7 | 4.90 | HELD (each) |
| q0167 | K3(ii) rms(H) max, C_pi_M / C_flow_M / C_time_M | 5.421e-7 | 2.889e-6 | 0.19 | HELD (each) |
| q0167 | K4 pi cycle 11 | 1.454e-6 | 1.347e-5 | 0.11 | HELD |
| q0167 | K4 flow cycle 17 | 6.220e-6 | 6.537e-5 | 0.10 | HELD |
| q0167 | K4 flow cycle 25 | 2.643e-5 | 3.031e-4 | 0.09 | HELD |
| q0171 | K2 column 16 SRi, absolute | 8.773e-17 | 3.252e-16 | 0.27 | HELD |
| q0171 | K2 column 16 USi, absolute | 7.617e-17 | 3.147e-16 | 0.24 | HELD |

(The K3(ii) values of the members pi, flow, time are the same numbers as q0156's: the maxima sit at cycle 0, before the
option acts, where every label starts from the same slice.)

Predictions judged:
- **Y0 HELD**: the candidate's contracting build writes BP, BM and B_pi_P byte for byte (3 x 46 files, 0 differ): the twins
  of the branch builds are the candidate's contracting build on these decks.
- **Y1 HELD**: Y = 3.19e-7 (C_BP) and 2.89e-6 (C_BM), both maxima at cycle 0 (run -041932-fe4cad2: off 3.19e-7, 6.9e-8,
  4.4e-9 at cycles 0, 1, 2; card 1.56e-6, 1.3e-9, 1.2e-9); D/Y 4.90 and 0.19, inside [0.1, 10].
- **Y2 range FAILED, part HELD**: Y = 2.9e-3, six times above my upper end 5e-4 (and 74 times the step realisations'
  median 3.9e-5); the contraction alone moves the rms of M at 64^3 more than the card does. My worry (the card's own sin,
  cos, exp) did not matter here.
- **Y3 range FAILED at three of four cycles, parts HELD**: Y = 1.46e-4 (q0156 c21), 6.5e-5 (flow c17), 3.0e-4 (flow c25)
  above my upper end 5e-5; 1.35e-5 (pi c11) inside.
- **Y4 range FAILED (just), parts HELD**: |Y| = 3.25e-16 and 3.15e-16, above my upper end 3e-16; D <= 10 Y with margin 3.7
  and 4.1.
- **Orchestrator's prediction (0083 item 3) HELD**: Y of rms(H) at the first records 3.2e-7 and 2.9e-6, inside [1e-7,
  1e-5]; Y of the reduction ratio (K4) 1.3e-5 to 3.0e-4, all above 2e-6; Y below a tenth of D nowhere.
Also on record: judged AS WRITTEN with the contraction-off run in the card's place, the clauses fail as the card's did and
by more (q0167 K3 and K4 false for every member; q0171 worst ratios 20.7, 89.1, 58.2, 94.1 in SRa, SRi, USi, UTi, all
above 10): the step realisations of decision 0068 underestimate what a change of rounding alone moves in these residuals,
which is what 0083 item 3 said; the card differences are of the kind and below the size of the processor's own.
**Every restated part holds: by decision 0083 item 4 all five branches are released (section 5 of RELEASE-v0.13.md).**

### Release and session close (20:25 PST), batch 73

- Merge (20:20 PST): `git merge --no-edit --no-ff origin/core/noise-draws` into core/nrpic = 7644b0ed3; add/add conflicts
  only in RELEASE-v0.13.md, interfaces/kick_second_order.md, interfaces/noise_draws.md (core/nrpic's versions kept, as
  section 5 says); DISK.md merged by git. `git diff 9dfa9eadd 7644b0ed3 -- athenak/src python scripts problems` empty
  [VERIFIED]; `HEAD:athenak/src` = 08f070fa. No rebuild: the published executables are builds of this tree.
- Published `scratch/core/exe/core_nrpic_v13/`: athena_cpu (ce4ca72f, = core_noise-draws), athena_gpu (4fb54199, =
  core_noise-draws, the executable of q0171), athena_cpu_omp (19cf82d5) and athena_cpu_mpi (4761e41b) from the trial
  builds of batch 72; examples per branch (os_mass.athinput added); COMMIT; SHA256SUMS of 38 files; READY final.
- RELEASE-v0.13.md: first line "RELEASED: core-v0.13 = ..." naming the five branches and tt2-ensemble; every clause kept
  as FAILED AS WRITTEN with its numbers, the restatement of 0083 with run ids beside it. CHANGELOG section final.
  Interface texts in released form (header lines; diagnostics.md section 12's "Not done" updated with q0163 and the
  OS entry). sf_tt2 recorded as new in this release (it was merged in batch 64, after the v0.12 tag).
- Card entry (task item 5): q0173, label core-os-mass, priority 2, `--gpu-hours 0.4 --wall 00:50:00`, released card
  executable, prediction OS-M above. Waiting at 20:21 PST (five jobs of the account in Slurm).
- DISK.md: registered reading core-20261203-035705-35ad863 (2.342 TB in 2066 entries; chains 0.343 TB, thinning frees
  0.303 TB, unchanged; figure looked at); this session wrote about 5.6 GB; nothing deleted.
- Posts (outbox 20261203T042409Z) to E-stoch-inf, A-emd-pbh, C-sidm, orch. The A post first said the particle source was
  unchanged since core/tracks-acf; `git diff ccdeef64d 9dfa9eadd -- athenak/src/particles` shows the defects changes
  (nrpic.cpp, nrpic_guard.cpp, nrpic_cosmo_ext.hpp), so the sentence was corrected to [TO VERIFY] before commit.
- Cores: at most 6 at a time (build JOBS=6; then 5 + 1 runs); pause flag checked before each step, never present. No
  local run of this session is left running. Failed predictions of this session: the ranges of Y2, Y3 (three of
  four cycles) and Y4 (above their upper ends; the parts hold).

## Batch 75 (2026-12-04, from 03:44 PST, session core-lead-75): release session of core-v0.14 (the stochastic module on several ranks)

### Start (03:44 to 03:48 PST)

Pause flag absent. `git merge --no-edit main` (6acc1e5a4; decision 0087, HANDOFF-DELTA.md). Both card entries ended:
q0176 (`core-sfmpi-card`, run core-20261204-013510-aa2eb3b, job 6177, COMPLETED after 30 s; `batch.list.status`: six
lines rc=0) and q0173 (`core-os-mass`, run core-20261203-210001-59a2ae9, job 6163, COMPLETED after 20:14). The q0176
manifest and the scripts of `analysis/sf_mpi/` were brought from `origin/core/sf-mpi` with `git checkout <branch> --
<paths>` (86e226593: the branch's worktree `wt/core-s1` is not written in this session; the later merge meets them as
identical additions, the manifest resolved to this branch's closed copy). Both runs closed with `nrpic-run finish`
(ad158a479, aa9b98049). Only file names and status lines of the card output were looked at before this entry.

### Judging rule and prediction for q0176, written before the judge runs (03:48 PST)

The clauses are those of `JOURNAL-sf-mpi.md` entries 3 and 5 (branch core/sf-mpi), judged with the branch's
`card_judge.py` against the twins and yardsticks of run core-20261204-003028-84f2121, which were made BEFORE the card ran
(Y1: one rank, step 0.25 (1 + 1e-12); Y2: the serial build with `-ffp-contract=off`, the only differing flag; P: the
MPI processor build on one rank, which entry 4 shows writes the serial build's bytes). Nothing new is measured for the
yardsticks: both exist (decision 0083 item 5 is met as asked: two step realisations P and Y1, and the contraction-off
build, each made before the card numbers).
- K1 (two ranks sharing the card write every file of one rank on the card, byte for byte): no standing rule restates
  an identity clause; a failure here is a defect of the design (the ordered sums are loops inside kernels, the only
  device reductions are maxima) -> HELD FOR RULING.
- K2 as written: D <= 10 max(Y1, Y2) or D <= 1e-13 of the rms, per dump and field; history columns D <= 10 max(Y1, Y2)
  relative, absolute below 1e-13 in size. If a part fails as written, it is judged by (i) the amendment of entry 5,
  which decision 0086 item 2 adopted for this clause ("stands as amended"): at the FIRST record only, |difference| <= 4
  units in the last place of the largest value of the field; (ii) anything else only by the two yardsticks with factor
  10 (0083 items 3(c), 5). The script applies the 4-ulp floor at every dump; I check separately that no part after the
  slice holds by the floor alone (that would be beyond 0086 item 2's letter and go to a ruling). The a-priori bound of
  0086 item 2 for sums in another order is not the measure here: card and processor use the same order of every sum
  (`box_sums = ordered`); what differs is the arithmetic.
- K3: six runs status 0 (seen: rc=0 in `batch.list.status`; the judge also requires the dumps).

Prediction (mine, now):
- P75-1: K1 holds in 3 of 3 cases (every dump, `.modes`, `.tmodes` and history identical).
- P75-2: K2 as written fails, if at all, only at cycle 0 (Y1 = 0 there, Y2 3.3e-12 to 8.0e-10 of the rms); at cycles 25
  and 50 every field holds with D/Y in [0.05, 5] (the fifteen parts of v0.13: 0.05 to 4.9).
- P75-3: amended (4 ulp at the slice): phi, chi, K, gxx, gxy and Pi hold at cycle 0 (a background of order one plus a
  perturbation 1e-5 to 1e-7 of it: the card's rounding of the perturbation is far below one ulp of the sum); Axx, Axy of
  UT0 (no background, tensor sector) may exceed 4 ulp of their own maximum; if so they are judged by Y2 alone (Y1 = 0)
  and I expect D <= 10 Y2 there (Y2 of UT0 at the slice 8.0e-10 of the rms is the largest of the three cases).
- P75-4: history columns hold as written, D/Y <= 10 in every column, with constraint columns the closest.
Refuted: P75-1 by one differing byte; P75-2 by a part after the slice above 10 yardsticks; P75-3 by a slice part above
both 4 ulp and 10 Y2; P75-4 by a column above 10 yardsticks. Consequence fixed now: K1 failed, or a K2 part that holds
neither as written nor by (i) nor (ii) -> HELD FOR RULING, no merge.

### Outcome of q0176, judged as written (03:49 PST): run core-20261204-114835-c4949e4 (`card_judge.py`)

Checked first that the card runs are what the clauses assume: each `*_r2` log reads "Number of parallel ranks = 2", 4
MeshBlocks per rank, "box sums in the fixed order ..., 2 MPI ranks, files written by rank 0", `CUDA_VISIBLE_DEVICES=0`,
A100 80GB, peak 1232 MiB; each `*_r1` is the MPI card build on one rank started without mpirun.

**Every clause holds AS WRITTEN; nothing needs a standing rule.**
- K1 HELD 3 of 3: two ranks sharing the card write the 8 (SR1, US0) and 12 (UT0) output files of one rank byte for byte.
- K2 HELD as written in 72 of 72 field parts and every history column (41, 41, 54 columns); the amended form holds as
  well and no part holds by the 4-ulp floor alone. At the slice the card EQUALS the processor twin bit for bit in SR1 and
  US0 (D = 0 in all 16 parts) and in UT0 phi, Pi, chi, K; UT0 gxx D = 4.0e-10 of the rms against Y2 = 8.1e-10 (D/Y 0.50),
  gxy, Axx, Axy below 7e-16 of the rms. After 50 steps D/Y 0.0013 to 0.85 (SR1), 0.0013 to 1.11 (US0, Axx), 0.0014 to
  0.96 (UT0, Axy); the largest D 3.8e-7 of the rms (SR1 Axx; Y2 5.2e-7). Histories: largest D/Y 0.79 (SR1 `.sf.hst`
  column 9), 1.75 (US0 `.sf.con.hst` column 14, 8.5e-7 against 4.9e-7), 1.17 (UT0 `.sf.hst` column 9).
- K3 HELD: six runs status 0, dumps written (`MpiLockstepSame` found one lockstep state on both ranks).
Figure `fig_card.png` of the judge run looked at: after 50 steps every red card point sits on or below the green
no-contraction yardstick, the blue step yardstick above both for phi, chi, K; nothing near the 1e-13 floor line
(the legend of the first panel covers one marker: cosmetic).
Predictions: P75-1 HELD; P75-2 the clause part HELD (no failure even at the slice) but my range [0.05, 5] FAILED at
its low end (D/Y 0.0013 to 0.0067 for chi and Pi and phi of US0/UT0: the step yardstick Y1 of chi is 6e-6, a field
the step moves much more than the contraction does); P75-3 HELD (trivially: no part needed it; Axx, Axy of UT0 differ
by less than the floor and also hold as written); P75-4 HELD (largest D/Y 1.75).
Consequence fixed at 03:48: K1 and K3 held, every K2 part held -> step (3) of the batch (merge, builds, regression,
tests, publish), and the release file's first line follows from those tests.

### Step 3 of the batch: merge, builds, tests; predictions before any of them (03:50 PST)

Plan: `git merge --no-ff origin/core/sf-mpi` into core/nrpic; builds from the merged tree in `.work/` of this worktree:
serial `build_cpu_v14rc`, MPI `build_cpu_mpi_v14rc`, threaded `build_cpu_omp_v14rc`, card `build_gpu_v14rc`, card with
MPI `build_gpu_mpi_v14rc`, and (for step 5) `build_cpu_nofma_v14rc` (`CMAKE_EXTRA="-DCMAKE_CXX_FLAGS=-ffp-contract=off"`,
the build line of batch 73). The release's card executables are the card-checked binaries of `core_sf-mpi` IF the merged
athenak/src tree equals their tree 69166a4d (the v0.13 precedent); the fresh card builds then only show that the tree
builds. Tests, all registered, at most 6 cores: R1 `regress_v04.py` serial build against `.work/build_cpu_v13`; R2
`noise_tensor/t_regress.py` (scalar-field files) against v13; R3 restart test, MPI smoke test of the particle module,
chain tests (`test_keep_rst.py`, `test_submit_chain.py`), Python twins (kick2 `t_unit.py`, defects `t_twin.py`,
noise-draws `draw_stats.py`); R4 the rank tests of `sf_mpi.md` section 6 with the merged MPI build (`t_mpi.py` groups
bytes, restart, pair, draws, sectors, stops).
Predictions:
- M0: conflicts only in the paths brought in at 86e226593 (the q0176 manifest: keep this branch's closed copy) and,
  if any, in DISK.md; after the merge `git diff origin/core/sf-mpi HEAD -- athenak/src` is empty and `HEAD:athenak/src`
  = 69166a4d.
- B: all six builds succeed; the card build with MPI builds (it did on the branch).
- R1: 75 of 75 identical to core-v0.13. R2: 180 of 180 identical. (Nothing acts without an option on ONE rank; the
  change without an option is on several ranks only: a run with `<scalar_field>` that stopped at start-up now runs,
  with ordered sums.)
- R3: restart test all OK; MPI smoke test one rank = serial, two ranks = one rank; chain tests pass (29 and 70 checks
  in batch 72); twins pass as in batch 72 (no Python changed by this release).
- R4: every comparison of the branch's entry 4 repeats with the merged MPI build: 2, 4, 8 ranks identical to one rank
  with `ordered` in every file; restart N -> M identical; pair and draws identical; sectors identical; four stops.
  Moreover the merged MPI build writes the bytes of the branch's `athena_cpu_mpi` (same tree).
Refuted by: a conflict in athenak/src or a non-empty source diff; a failed build; any differing regression file; a
failed check of R3; any differing byte in R4. Consequence fixed now: any refutation -> RELEASE file "NOT RELEASED" (a
build or regression defect) or "HELD FOR RULING" (a test outcome that a standing rule could restate), posted to orch.

### Builds and R1 started; step 4 and step 5 prepared (03:56 PST)

- Merge 1dd5d86ce: M0 HELD (conflict only in the q0176 manifest, kept this branch's closed copy; `git diff
  origin/core/sf-mpi HEAD -- athenak/src python scripts problems` empty; `HEAD:athenak/src` = 69166a4d).
- Serial build `.work/build_cpu_v14rc`: rc 0, 271 s (JOBS=4). The no-contraction build and the MPI build run at 2
  jobs each; R1 (`regress_v04.py`, 2 cores) runs beside them (6 cores in all).
- Step 4, said before the reader ran: while listing the run directory of q0173 I printed the first 26 records of
  `os.adm_mass.txt` (t = 0 to 26) and saw that M_psi at r = 100 moves by 1e-7 by t = 1 and by 6e-5 by t = 26, and
  that M_psi at r = 25 falls to 0.37 near t = 21. So clause (b) of OS-M is already visibly refuted at r = 100; the
  reader `analysis/release_v14/os_mass_read.py` (committed before its run) evaluates every clause as written.
  Possible cause, a [JUDGEMENT] to be tested and not a finding: the deck starts with `lapse = one`, and the
  time-symmetric conformally flat exterior is static only with the lapse (1 - M/2r)/(1 + M/2r); with unit lapse
  d_t A_ij = alpha [R_ij]^TF is nonzero at every radius from the first step (R_ij ~ M/r^3), so the exterior
  slice moves everywhere at once and "nothing moves before the front" was the wrong premise.
- Step 5, prediction for the Delta reference set (one registered run, `analysis/delta_ref/delta_ref.py reference`,
  the released serial build of core-v0.14 against the same tree built with `-ffp-contract=off`, the build line
  of batch 73), written before it runs:
  - DR1: all 24 runs end with status 0; 75 items (73 files and 2 sets of log result lines), no item of kind
    "structure" (same sizes, same text tokens, same parameter lines but last_time).
  - DR2: at least the items written at cycle 0 before any contracted arithmetic is the same in both builds are
    byte-identical (initial particle snapshots `*.part.00000.bin`, the first mesh outputs); I expect 5 to 25
    identical items, not all 75.
  - DR3: the yardstick Y (scaled) of every differing item lies between 1e-17 and 1e-6; median of the differing
    items between 1e-15 and 1e-10; largest in the long or chaotic set-ups (c5 to t = 40 with random kicks, os,
    c3) and in the restart files of os and c5.
  - DR4: the default build's outputs equal those of R1's "new" side byte for byte (same executable, same decks;
    a determinism check D2 on this machine).
  Refuted: DR1 by a non-zero status or a structural difference; DR2 by fewer than 5 or all 75 identical; DR3 by a
  differing item above 1e-6 or below 1e-17; DR4 by one differing byte.

### Step 4: q0173 read against OS-M (04:01 PST): run core-20261204-120106-cd3929e (`release_v14/os_mass_read.py`)

Card run core-20261203-210001-59a2ae9 (job 6163, released card executable of core-v0.13, 20:14 wall, 0.3372
card-hours, 61 records t = 0 to 60 M) closed with `nrpic-run finish` (aa9b98049).
- (a) **HELD**: t = 0 card against the processor smoke test core-20261203-035647-007c136, largest relative
  difference over the nine columns 1.97e-14 (bound 1e-12).
- (b) **REFUTED on all three spheres**: the records leave their t = 0 values from the first records on, not after
  a front: M_adm moves by more than 1e-6 at t = 1.0 (r = 25, 50) and t = 2.0 (r = 100), by more than 1e-4 at t =
  2.0, 6.0, 15.0, by more than 1e-3 at t = 6.0, 15.0, 40.0; largest move in the windows of (b): 7.4e-3 (r = 25,
  t < 14), 5.6e-3 (r = 50, t < 30), 2.8e-3 (r = 100, t <= 60).
- (c) **REFUTED** before the front times t_f = 14.1, 31.8, 67.2: |M_adm/(1 + 1/2r)^3 - 1| up to 9.2e-3, 6.7e-3,
  2.8e-3 and |M_psi - 1| up to 1.0e-2, 1.9e-2, 5.7e-3 at r = 25, 50, 100. Within 1e-3: M_adm at r = 100 to t = 40,
  M_psi at r = 100 to t = 47, M_adm at r = 50 to t = 15 (first-move table in the run's JSON).
- (d) **HELD**: m_out = 0 at every record on all three spheres.
- (e) **REFUTED** at its upper end: 0.3372 card-hours against 0.1 to 0.3.
Figure `fig_os_mass.png` looked at: on every sphere both masses drift smoothly from the first record (no flat
stretch before a front), and a separate passage is visible in M_psi: a dip of order one at r = 25 between t = 16
and 21 and at r = 50 between t = 33 and 40, i.e. a feature moving outward at about 25 M in 18 M (~1.4, the 1+log
gauge speed sqrt(2)); after it M_psi stays about 0.2 below 1 on both spheres, M_adm returns to within ~1e-2
(r = 25) and a few 1e-3 (r = 50). So the record is right where it can be checked (t = 0 to 2e-14 against the
processor; m_out), but on coordinate spheres at r <= 100 in this gauge neither surface integral reads the mass to
1e-3 for more than a few M (r = 25), 15 M (r = 50) or 40 M (r = 100). [JUDGEMENT, cause not tested] the deck starts
from `lapse = one` on time-symmetric conformally flat data; the static exterior needs the lapse
(1 - M/2r)/(1 + M/2r), so with unit lapse d_t A_ij = alpha [R_ij]^TF (R_ij ~ M/r^3) is nonzero at every radius from
the first step and the exterior slice evolves everywhere at once; the test that could refute it is the same deck
with a pre-collapsed or isotropic-static initial lapse (one short processor run), not made here. What C-sidm can
use (scope item S9): the record works as a diagnostic, but as a mass it needs larger spheres or a later time
window and a gauge statement; M_psi at finite r is not the mass after the gauge passage.

### R1 and the processor builds (04:05 PST)

- Builds of the merged tree (athenak/src 69166a4d) in `.work/`: serial `build_cpu_v14rc` (rc 0, 271 s, sha256
  236f06b6...), no contraction `build_cpu_nofma_v14rc` (rc 0, 513 s at 2 jobs; `CMAKE_CXX_FLAGS=-ffp-contract=off`
  in its cache and on 243 compile lines of build.log, none in the serial build's; ec15b010...), MPI
  `build_cpu_mpi_v14rc` (rc 0; 4c4e164a...). Threaded `build_cpu_omp_v14rc` running. B so far HELD.
- **R1 HELD: 75 of 75 items identical** to release core-v0.13 (`.work/build_cpu_v13`), twelve set-ups, every run
  exit 0, REGRESSION PASS: run core-20261204-115541-61a0cc9. With every new option absent the merged serial build
  writes the bytes of core-v0.13.
- Card executables: the fresh card builds are not made before the tests (the cores go to R2 to R4 first). The
  release's card executables will be the card-checked binaries of `core_sf-mpi` (athena_gpu d33bd4a9...,
  athena_gpu_mpi 502c3506..., built from source 3f320f0e whose athenak/src tree is 69166a4d, the merged tree's),
  as for v0.13.
- R2 to R4 entered as one registered run (cand_tests.sh, 4 cores), started 04:05.

### R2, R3 held; the 64-cell rank tests stopped for time; R4 restarted at 32 cells (04:16 PST)

Run core-20261204-120457-48946e9 (`release_v14/cand_tests.sh`, 4 cores; recorded by `nrpic-run` as failed, exit -15,
because I stopped it, see below). Its completed parts, each rc 0 in its `rc.txt`:
- **R2 HELD: 180 of 180 scalar-field files identical** to release core-v0.13 (`noise_tensor/t_regress.py`, total
  PASS; srg, srg_restart, usr, usr_restart and the other decks all identical).
- **R3 HELD**: restart test ALL OK (against core-v0.13); MPI smoke test of the particle module M1 (MPI build on one
  rank, 17 files identical to the serial build) and M2 (two ranks, records as on one rank, differences 0.0); chain
  tests `test_keep_rst.py` and `test_submit_chain.py` TEST PASS; Python twins: kick2 `t_unit.py` U1 to U5 ok, table
  twin `t_twin.py` ALL True, `draw_stats.py` moments as expected (<|A|^2> 1.0012, 0.9990 against 1; <A conj B>
  within 0.0022 of 0 to twice that, 0.0017 and 0.0027 in the second mode's components; var 0.5023, 0.5004).
- R4 as written in cand_tests.sh (bytes at 32 AND 64 cells on 4 cores) would have taken about two hours (the
  branch's byte group took 4812 s on 6 cores, run core-20261203-231011-a506b19, most of it the 64-cell cases). At
  04:15, 50 s after it began, I stopped it by process id (the script, t_mpi.py and four athena runs) so that the
  release fits the batch. R4 is re-entered as run `release_v14/rank_tests.sh` at 32 cells: every group (bytes,
  restart, pair, draws, sectors, stops) with the merged MPI build, and the byte group again with the branch's MPI
  build, compared file by file. The 64-cell cases are covered on the identical source tree by the branch's run
  a506b19 and, for the merged build, only through that comparison: stated so in the release file.
- Threaded build `build_cpu_omp_v14rc`: rc 0, 604 s at 2 jobs. Card build with MPI `build_gpu_mpi_v14rc` building
  at 2 jobs (to show that the merged checkout builds for cards; the published card binaries are the branch's).

### R4 held; the release decision (05:02 PST)

Run core-20261204-121624-19135a5 (`release_v14/rank_tests.sh`, 4 cores, completed):
- **R4 HELD** for every rank-count identity at 32 cells: the MPI build on one rank writes the serial build's files
  (4 of 4 cases); 2, 4 and 8 ranks write every file of one rank with `box_sums = ordered` (slow-roll and inflection,
  levels 0 and 1: 12 of 12); the slice on 4 ranks equals the legacy one-rank run; restart written on 2 ranks continued
  on 1, 2, 4, 8 ranks and by the serial build, and written on 1 continued on 4: 6 of 6 equal the uninterrupted run,
  `<rst>.sf` of 2 ranks = that of 1 rank (1771304 bytes); sign pair on 4 ranks = one rank, odd part of phi bit for bit
  (rms 5.095e-7); two ensembles on 4 ranks = one rank, signed box mean of M bit for bit; sectors (tensor, tensor with
  two draws, two fields, power model, evolved background): 5 of 5 identical; stops 4 of 4 with their message.
- Two lines FAIL in t_mpi.py's byte group, both "fields after 50 steps on 4 ranks identical to the LEGACY one-rank run
  (level 0, lapse 1)" (sr32L0, usr32L0): the branch's own failed prediction P2 (second half), the same two lines at 32
  cells in the branch's run core-20261203-231011-a506b19 (and two more at 64 cells there); the cause is on record
  (`sf_mpi.md` section 6.1: the lapse of geodesic slicing is not exactly 1 after the first steps, so its box mean
  depends on the order of the sum) and the difference is within the two yardsticks there (D/Y at most 0.66 at level
  0). This is not a rank-count identity and not a release clause; my R4 prediction ("every comparison of entry 4
  repeats") includes it.
- The merged MPI build against the branch's MPI build, byte group at 32 cells: **160 files identical, 0 differ**.
- Card build with MPI of the merged tree `build_gpu_mpi_v14rc`: rc 0, 1704 s at 2 jobs (f37d9e51...). B HELD.
**Decision (rule fixed at 03:48 and 03:50): every clause of q0176 held as written, R1 to R4 held -> RELEASED.**

### Step 5: the Delta reference set (05:25 PST): runs core-20261204-130354-7ffe92b (reference) and core-20261204-131923-ec501d3 (table)

First registration attempt with `--kind production` was refused before anything ran (a production run needs
`--preregistered`); entered as scouting (a reference set, not a science run). Reference run: 24 runs (12 set-ups x 2
builds, 4 cores, 13 min), outputs `scratch/core/delta_ref/core-20261204-130354-7ffe92b/` (default 3.8 GB, nofma 3.8 GB,
inputs 3.9 MB), `SHA256SUMS` of 190 files, `reference.json`.
- **DR1 HELD**: 24 of 24 exit 0; 75 items; 0 structural.
- **DR2 HELD**: 23 items identical (predicted 5 to 25): the cycle-0 particle snapshots, the cycle-0 mesh outputs, all
  ten c3 mesh outputs, c4's Z4c history, the first restart particle files.
- **DR3 FAILED at both ends**: the differing items span 2.4e-25 (east `z4c.user.hst`, a column with values 1.4e-5 that
  moves by 3.5e-30) to 2.5e-5 (the jeans log's error-norm lines: a norm of 2.0e-6 moving by 4.9e-11); median 1.1e-15.
  Outside my band [1e-17, 1e-6]: below it east and os `z4c.user.hst` and geo `traj.bin`; above it the jeans log. The
  largest values are differences of large terms (an error norm), as in decision 0083 item 3.
- **DR4 HELD in the data, not in every byte**: the default build's outputs equal R1's "new" outputs (same executable)
  in 60 of 73 files byte for byte; the other 13 (ten c3 mesh outputs, three c5 restart files) differ only in their
  embedded parameter dump, which holds the absolute paths of the input files (the run directories differ); the data
  after the dump are identical in all 13. Consequence for Delta: `delta_ref.py compare` now skips parameter lines that
  name a file (checked: an R1 file against the reference file gives "identical (paths)" or zero difference).
- A defect of my comparator found in the first table (run 130354's own `yardstick.tsv`): restart files read as doubles
  gave "scaled" of 1e-110 because integer words read as doubles of size up to 1e300 set the scale. Fixed before the
  committed table (plausible doubles only, |x| < 1e30; columns `abs` and `mag` added for the absolute floor of decision
  0083 item 3(d)); the table and figure of run core-20261204-131923-ec501d3 are the committed ones
  (`analysis/delta_ref/`). Figure looked at: identical items at the floor, particle and restart files at 1e-16 to 1e-12,
  jeans mesh at 1e-7, floor-level history columns at the top (judged by `abs`).
Size: the reference set is 7.5 GB; with R1 (7.5 GB), the release tests (2.6 GB and 1.7 GB) and the published
executables (1.1 GB) this session wrote about 20 GB under scratch/core, and 6.2 GB of builds in wt/core/.work (DISK.md).

### Close of batch 75 (05:26 PST)

Done: q0176 closed and judged (K1 to K3 held as written); core-v0.14 RELEASED after R1 to R4 held (merge 1dd5d86ce,
executables `scratch/core/exe/core_nrpic_v14/`, texts RELEASE-v0.14.md, CHANGELOG core-v0.14, `interfaces/sf_mpi.md`);
q0173 read against OS-M ((a), (d) held; (b), (c), (e) refuted; 55.8 GB peak card memory); the Delta D3 reference set
made and recorded (`analysis/delta_ref/`). Posts to orch (RELEASED first), E-stoch-inf and C-sidm. Not tagged (the
clerk's); CLAUDE.md untouched. No card entry of core waits in the queue; no local run of this session is running.
Failed predictions of the batch, on record above: P75-2's range at its low end, OS-M (b), (c), (e), DR3 at both ends,
DR4 as written (the parameter dumps carry paths). Next: S2 (the vacuum slice), HANDOFF.md.

## Batch 76 (2026-12-04, from 05:32 PST, session core-lead-76): merge of the machine-neutral run scripts (decision 0088 item 7)

Task: merge `core/delta-port` (Fable, batch 75, slot `wt/core-s2`, read through git only) into `core/nrpic`; test the
merged tree on processors; check the published executables of core-v0.14; texts. No AthenaK source, no card.

### Step 1 (05:34 PST): merge

- `git merge --no-edit main` (410fb8b34; main at 03a5ef034, decision 0088). No pause flag.
- `git diff origin/core/nrpic...origin/core/delta-port --stat`: 32 files, NOTHING under `athenak/src` or `python/nrpic`
  (also against the merged HEAD: 27 files, `scripts/` (10 scripts, 3 new tests), `tracks/core/` texts, 9 run manifests).
  Overlap check: since the merge base 1a88e1f7c core/nrpic changed none of `scripts/`, `interfaces/mpi.md`,
  `interfaces/run_scripts.md` (only `HANDOFF-DELTA.md`, which arrives identical from main).
- `git merge --no-edit origin/core/delta-port` = 819e88b98, no conflict. `git diff 1dd5d86ce HEAD --stat -- athenak/src
  python/nrpic` EMPTY. `git diff HEAD origin/core/delta-port -- scripts tracks/core/interfaces`: only `sf_mpi.md` (on
  core/nrpic, not on the branch): the merged scripts are the branch's byte for byte.
- `git diff 5189a5176 410fb8b34 -- scripts` EMPTY: the branch's base scripts ("today" in its tests T1, T2) are the
  scripts of core/nrpic before this merge. The tests below take `--base 410fb8b34`, the merge's first parent.

### Step 2 (05:40 PST): predictions for the merged tree, before any test runs

All on processors, each a registered run (nrpic-run, launcher local), in this order:

- **M1 (hard condition 1)** `scripts/tests/test_batch_options.py --base 410fb8b34`: PREDICTION: TEST PASS, 33 of 33
  checks, as the branch's run core-20261204-120813-b220f2a (the scripts are the same bytes and the base scripts are the
  same bytes): with nothing new set, the same 16 sbatch and srun calls before and after in eleven cases, `chain/config.sh`
  identical; the control mutant (`--gpus-per-node=1`) reported different. REFUTED by any differing list or check.
- **M2 (hard condition 2)** `scripts/tests/test_build_args.py --base 410fb8b34` with the stamps of every build directory
  I can read: the main checkout's `.work/build_*` (36), `wt/core/.work/build_*` (32, the v14rc builds of batch 75 among
  them, made with `CMAKE_EXTRA`), `wt/core-s1/.work/build_*` (10, the branch builds of core/sf-mpi from which the card
  executables of core-v0.14 come), `scratch/core/tmp/trial_v013/.work/build_*` (3), `wt/core-s3/.work/build_*` (6): 87
  stamps, read and copied, none written. PREDICTION: TEST PASS; every stamp that the base script does not configure again
  is not configured again by the changed script either, and the list the changed script prints (ARGS_ONLY=1) equals the
  stamp line for line; stamps of older `_build.sh` versions are reported as configured again by BOTH (like
  `build_gpu_dev` in the branch's run), I guess 0 to 15 of them among the 42 new ones. REFUTED by one stamp that the
  base keeps and the changed script configures again, or a printed list that differs from a stamp the base keeps.
- **M3 (one two-rank processor run through `scripts/mpi_run.sh`)** `scripts/tests/test_mpi_run.py` with the published
  MPI processor build of core-v0.14 (`scratch/core/exe/core_nrpic_v14/athena_cpu_mpi`, sha256 4c4e164a..., the same
  bytes as `wt/core/.work/build_cpu_mpi_v14rc/src/athena`, the executable of the release's smoke test R3), then
  `tracks/core/analysis/delta_port_merge/smoke_bytes.py` against the smoke test's own two-rank outputs of the release
  (`scratch/core/core-20261204-120457-48946e9/r3_mpi_smoke/mpi2`, 18 output files without logs and restart files).
  PREDICTION: test_mpi_run 14 of 14 (P5: A = A2 = B in 18 of 18 files; six restart files each; P6 launcher lines as
  written); smoke_bytes: A, A2 and B each identical to the release's two-rank run in 18 of 18 files, no extra file.
  Wall time about 10 s a run. REFUTED: a file of B that differs from the release's while A equals it (B then writes
  other bytes than the smoke line); if A itself differs from the release's run, the two-rank run of this deck does not
  repeat itself across days (P5 of the branch measured it only within minutes) and the comparison with B stands on A.
- **M4 (the older script tests on the merged scripts)** `test_submit_chain.py`, `test_keep_rst.py --base 7a8da8c8a`,
  `test_queue_marker.py --old scratch/core/tmp/b17_old_scripts`: PREDICTION: TEST PASS three times.
- **M5 (harness, as their fixtures run them; harness/ not edited)** `python3 -I harness/tests/test_nrpic_run.py`
  (it copies this worktree's `harness/` and `scripts/` into a scratch repository under `scratch/harness/` and launches
  `scripts/gpu_batch.sh` and `scripts/submit_chain.sh` through its fake Slurm) and `python3 -I
  harness/tests/test_nrpic_env.py`: PREDICTION: 162 of 162 and 15 of 15 (decision 0087 item 6 quotes both for main).
  REFUTED by any FAIL line; a failure that also occurs with the scripts of 410fb8b34 would not be the merge's (I would
  then rerun with those scripts before naming a cause).
- **M6 (step 3 of the task)** `sha256sum -c tracks/core/analysis/release_v14/SHA256SUMS` in
  `scratch/core/exe/core_nrpic_v14/`: PREDICTION: every line OK (24 files); nothing of this session writes there.
- Afterwards one registered summary figure over M1 to M6 (checks held per test), looked at.

### Step 3 (05:36 to 05:43 PST): outcomes of M1 to M6 (all processors; outputs under `scratch/core/<run id>/`)

| test | run | outcome | figure (looked at) |
|---|---|---|---|
| M1 hard condition 1 | core-20261204-133554-102b7c2 | **HELD**: TEST PASS, 33 of 33; P1 A to K: 16 calls before, 16 after (1,1,1,1,1,3,3,2,2,1,0), argument lists and `SBATCH_*` seen identical, `chain/config.sh` identical (H, I); the mutant differs in all ten cases that submit; P2 N1 to N12 as written | `m1/fig_batch_options.png` |
| M2 hard condition 2 | core-20261204-133746-63bbfdd | **HELD**: TEST PASS, 27 of 27; 87 stamps found, none touched; for 86 of 86 the changed script prints the stamp's lines and does not configure again; the 87th, `.work/build_gpu_dev`, is configured again by BOTH scripts (its 20th line from an older `_build.sh`, as in the branch's run). My guess "0 to 15 of the 42 new stamps configured again by both" held at its low end: 0 (the v14rc builds of batch 75, `build_cpu_nofma_v14rc`, `build_gpu_mpi_v14rc` and the core-s1 builds included) | `m2/fig_build_args.png` |
| M3 two ranks through `mpi_run.sh` | core-20261204-133817-264a206 | **HELD**: test_mpi_run 14 of 14 with the MPI build of core-v0.14 (A = A2 = B in 18 of 18 files; 6 restart files each; launcher line = smoke line; P6 S1 to S8 as written); smoke_bytes: the smoke line, the smoke line again and `mpi_run.sh` each equal the release's own two-rank smoke run (core-20261204-120457-48946e9, `r3_mpi_smoke/mpi2`, about 95 minutes earlier) in 18 of 18 files, no extra file. So the two-rank run of this deck also repeats itself across runs made at different times, not only within minutes | `m3/fig_mpi_run.png`, `smoke_bytes/fig_smoke_bytes.png` |
| M4 older script tests | core-20261204-133909-c1dbfbc | **HELD**: test_submit_chain 70 of 70 checks (the seven lines without "held" are the cases' status summaries, three of them meant to end FAILED), test_keep_rst 29 of 29, test_queue_marker 9 of 9; TEST PASS three times | the three tests' own figures |
| M5 harness self-tests | core-20261204-134019-f91b72f | **HELD**: test_nrpic_run 162 of 162, test_nrpic_env 15 of 15. Their fixtures wrote their scratch repositories under `scratch/harness/test-run-20261204T134022Z-851998/` and `test-env-20261204T134154Z-899336/` (as the fixture does; nothing deleted) | none of their own: the summary figure below |
| M6 executables of core-v0.14 | core-20261204-134219-eec8851 | **HELD**: `sha256sum -c` 19 of 19 OK. My prediction said "24 files": wrong count, the SHA256SUMS has 19 lines (5 executables and the ranks wrapper, COMMIT, READY, 11 example files) | summary figure |
| summary | core-20261204-134254-dfa354f | every row full, TEST PASS | `fig_merge_tests.png` |

No prediction failed in substance; one count of mine was wrong (M6: "24 files", the list has 19). No cause is named
for anything, since nothing failed.

### Close of batch 76 (05:45 PST)

Done: `core/delta-port` merged into core/nrpic (819e88b98; scripts and texts only; `git diff 1dd5d86ce HEAD --stat --
athenak/src python/nrpic` empty); M1 to M6 held on the merged tree (runs in step 3); the published executables of
core-v0.14 unchanged (19 of 19); `interfaces/run_scripts.md` (merge note, section 8) and `interfaces/mpi.md` 7.1 in
merged form; one line at the end of RELEASE-v0.14.md (first line untouched: RELEASED). Analysis scripts in
`analysis/delta_port_merge/`. Failed prediction on record: M6's count (24 for 19). The harness self-tests left their
scratch repositories under `scratch/harness/` (fixture's own place; nothing deleted). No card used, no queue entry, no
local run of this session still running. Disk: 0.17 GB under scratch/core for the seven runs (M3's 153 MB of outputs
and restart files is the largest; `du -sh`). Post to orch with the head and the empty diff.

## Batch 77 (2026-12-05, from 08:03 PST, session core-lead-77): two small items of core's lead (decision 0089 items 1, 2, 7)

Task: (1) `analysis/sf_mpi/t_mpi.py` and `athena_gpu_ranks.sh` start their ranks through `scripts/mpi_run.sh`
instead of Open MPI's mpirun by its path; show on processors that the rank tests they drive give the bytes of the
release; (2) rng.md section 6.2 of `coord/INTERFACES/` folded back into `tracks/core/interfaces/rng.md`; (3) two lines
in `stage/G2/OPEN.md`. Processors only; nothing under `athenak/src`; the published directory
`scratch/core/exe/core_nrpic_v14/` is not touched (the new wrapper lives under `analysis/sf_mpi/`; a note in the
tracked copy of READY, `analysis/release_v14/READY`, says so).

### Step 1 (08:11 PST): the change, and the prediction before any run

The change (in the worktree, committed with this entry before the run):
- `t_mpi.py`: a case on N >= 2 ranks runs `scripts/mpi_run.sh <case> <deck | rst> [extra]` with ATHENA_EXE = the
  `--mpi` build, NP = N, CPUS = 1, GPUS_PER_RANK = 0, MPIRUN_EXTRA = `--oversubscribe` (the release's option), MPIRUN =
  `--mpirun`, else `$MPIRUN`, else mpirun on PATH, else Open MPI of anta (the harness PATH does not hold it); no
  mpirun at all: srun with SRUN_EXTRA = `--overcommit` [TO VERIFY ON DELTA]. One rank and the serial builds run as
  before. A case's `athena.log` is now mpi_run.sh's (header, athena's output, footer); the launcher's own lines go to
  `launch.log`; `outputs()` leaves out exactly the launcher's file names (`launch.log`, `athena.<stamp>.log`,
  `.gpumem.csv`, `.exe`, `slurm-*.out`), so a comparison reads the same output files as before.
- `athena_gpu_ranks.sh`: one rank unchanged (`exec` of the card build); N >= 2 ranks: parse `-i|-r <input>`, `-d
  <run>` and the rest of the batch line, then `exec scripts/mpi_run.sh <run> <input> <rest>` with ATHENA_EXE =
  SFMPI_EXE (default: the release's card build on anta), NP = N; under mpirun GPUS_PER_RANK = 0 and MPIRUN_EXTRA =
  `--map-by :OVERSUBSCRIBE`, i.e. the release's line with its two options in another order and no per-rank binding;
  under srun GPUS_PER_RANK = 1 (MPICH_GPU_SUPPORT_ENABLED = 1), GPU_REQUEST = none (the step shares the job's card),
  CPUS = 1, SRUN_EXTRA = `--overcommit` [TO VERIFY ON DELTA, all of it]. Since the wrapper runs inside the batch
  line's own `_athena_job.sh`, mpi_run.sh writes a second log; the wrapper waits until no `athena.<stamp>.log` of the
  current second exists, so the two logs never share a name (`athena.log` then points to mpi_run.sh's, which holds
  athena's output).
- New: `analysis/sf_mpi/mpi_run_bytes.py` (the test below).

Test MB (one registered processor run, 4 cores, release executables `core_nrpic_v14/athena_cpu`, `athena_cpu_mpi`,
whose sha256 equal those of the rc builds the release's rank tests ran, `release_v14/SHA256SUMS` against
`scratch/core/core-20261204-121624-19135a5/exe_sha256.txt`):
- **A (t_mpi.py)**: the 2- and 4-rank cases of the byte group at 32 cells (sr/usr, levels 0 and 1; eight cases,
  t_mpi's own names, decks and keys; on several ranks box_sums is `ordered`, its only value there) against the same
  cases of the release's rank tests (run core-20261204-121624-19135a5, `r4_ranks/<case>`). PREDICTION: all eight end
  with status 0; each has every output file of the release case with the same bytes (my count from the release's
  directories: 9 files per sr/usr case without tensors, I expect the same number in each) and no further output
  file; the deck text is byte-identical to the release's `deck.athinput`; the line that started the ranks, as
  `_athena_job.sh` wrote it, is `<mpirun> --bind-to none -np N --oversubscribe <exe> -i <deck> -d <case>`, the
  release's words in another order. Refuted if any file differs or is missing or extra, if a status is not 0, or if
  the line has another word.
- **B (athena_gpu_ranks.sh on processors)**: the three card decks of the card check (`core_nrpic_v14/examples/card/`,
  SR1, US0, UT0) on 2 ranks through the wrapper, started exactly as a batch line starts it
  (`scripts/_athena_job.sh <run> <run>/athena.<stamp>.log athena_gpu_ranks.sh -i <deck> -d <run> sfmpi_np=2`), with
  SFMPI_EXE = `athena_cpu_mpi`. PREDICTION: status 0; two logs with different names, the outer one ending `# exit=0`;
  the inner line `<mpirun> --bind-to none -np 2 --map-by :OVERSUBSCRIBE <exe> -i <deck> -d <run>`; every output file
  equal to the processor twin with 2 ranks made for the card check (run core-20261204-003028-84f2121,
  `twin_P2_<name>`, the branch's MPI build, whose bytes the release's MPI build repeats on the byte group,
  `r4_branch_vs_merged.txt`) and, for SR1 and US0, to the release's byte-group case with the same keys
  (`sr32L1_m2`, `usr32L0_m2`). Refuted as A. What B does not show: a card run through the wrapper (no card in this
  task), the srun form (no srun here), a job's environment (NRPIC_SCRIPTS is set by hand as gpu_batch.sh sets it).
- Cost: about 6 minutes on 4 cores (release case times 62 s on 2 ranks and 31 s on 4); disk about 0.3 GB (the
  release's case directories hold dumps of 1 to 10 MB). One figure, looked at.

### Step 2 (08:12 to 08:22 PST): outcome of MB, run core-20261205-161212-0c45891 (4 cores, 10 min, 0.19 GB)

`TEST FAIL`, and the failure is mine, in the launcher choice, not in the bytes:
- **Bytes: held.** A: all eight 2- and 4-rank cases ended with status 0 and wrote every output file of the release's
  case with the same bytes, 8 of 8 each (my count "9 files per case" was wrong: 8, i.e. 3 dumps, 3 `.modes`, `.sf.hst`,
  `.sf.con.hst`), no further output file, deck text identical. B: the wrapper on 2 ranks wrote the bytes of the card
  check's processor twins (SR1 8/8, US0 8/8, UT0 12/12) and, for SR1 and US0, of the release's byte-group cases
  (8/8 each); two logs with different names in every run, the outer ending `# exit=0`.
- **The line: refuted.** Under `nrpic-run` the PATH (machine file of anta) holds `/usr/bin/mpirun`, the system's Open
  MPI 4.1.2 (`/etc/alternatives/mpirun -> orterun`), not Open MPI 5.0.1 (`/home/emost/codes/openmpi/bin/mpirun`) that
  the release's builds link (`ldd athena_cpu_mpi`: `libmpi.so.40 => /home/emost/codes/openmpi/lib/`) and that the
  release's line named. My rule put "mpirun on PATH" before Open MPI of anta, so both tools started their ranks with
  `/usr/bin/mpirun`. The 4.1.2 launcher did start 4 real ranks of the 5.0.1 build (log: "Number of parallel ranks =
  4", 2 MeshBlocks each) and the bytes are the release's, but it is not the release's program: the check "the
  release's words in another order" failed in all eight A cases, as it should. Not a cause named for anything else.
- Side observation: `_athena_job.sh` writes an `athena.<stamp>.gpumem.csv` even where no card is visible (the NVML
  error text lands in the baseline field); the comparison leaves these files out by name, as planned.
- Figure `fig_mpi_run_bytes.png` (looked at): every bar full; it did not show the program check, so the figure script
  now prints "release's mpirun yes/NO" per row and gives the last label room.

### Step 3 (08:24 PST): the fix, and the prediction for MB2 before it runs

Fix: the program is `--mpirun`, else `$MPIRUN`, else Open MPI of anta when it exists, else mpirun on PATH (t_mpi.py
`find_mpirun`; the wrapper the same); `mpi_run_bytes.py` also checks in B that the inner line names Open MPI of anta.
MB2, the same test, same executables, 4 cores. PREDICTION: as MB in every point, now with the release's program:
A 8 of 8 cases, 8 of 8 files each, line `/home/emost/codes/openmpi/bin/mpirun --bind-to none -np N --oversubscribe
<exe> -i <deck> -d <case>` (the release's six words before the executable, reordered); B SR1 8/8 (+8/8), US0 8/8
(+8/8), UT0 12/12, inner line with Open MPI of anta and `--map-by :OVERSUBSCRIBE`; `TEST PASS`. Refuted by any file
differing, missing or extra, any other program or word, any status other than 0.

### Step 4 (08:23 to 08:32 PST): outcome of MB2, run core-20261205-162335-31eaf21 (5 cores, 9 min, 184 MB)

**HELD as predicted in every point, `TEST PASS`.** A: 8 of 8 cases, status 0, 8 of 8 files each with the release's
bytes, no further file, deck text identical; the line in each log is `/home/emost/codes/openmpi/bin/mpirun --bind-to
none -np N --oversubscribe <athena_cpu_mpi> -i <deck> -d <case>`, the release's six words before the executable in
another order. B: SR1 8/8 against the twin and 8/8 against `sr32L1_m2`, US0 8/8 and 8/8 against `usr32L0_m2`, UT0
12/12 against the twin; inner line `/home/emost/codes/openmpi/bin/mpirun --bind-to none -np 2 --map-by :OVERSUBSCRIBE
<exe> -i <deck> -d <run>`; two logs per run (e.g. `athena.20261205-082904.log`, the batch line's, ending `# exit=0`;
`athena.20261205-082905.log`, mpi_run.sh's, which `athena.log` names). Figure `fig_mpi_run_bytes.png` looked at: 13
rows full, "release's mpirun yes" in every row. So the rank tests that t_mpi.py and the wrapper drive (2 and 4
ranks at 32 cells, `box_sums` ordered) give through `scripts/mpi_run.sh` the bytes they gave before the change. What
this does not show: the card form (no card in this task), the srun form, a job's environment.

### Close of batch 77 (08:34 PST)

Done: item 1 (t_mpi.py and athena_gpu_ranks.sh through mpi_run.sh; MB refuted on the launcher program, MB2 held);
item 2 (`interfaces/rng.md` byte-equal to `coord/INTERFACES/rng.md`, sha256 71d4dbc5..., `diff` empty: nothing
remains different); item 3 (two lines at the top of `stage/G2/OPEN.md`). Failed predictions on record: MB's line
(system Open MPI 4.1.2 from the harness PATH), and my count "9 files per case" (8). A slip of mine on record: while
syntax-checking I removed `analysis/sf_mpi/__pycache__/t_mpi.cpython-310.pyc` (an untracked bytecode cache that the
next import rewrote; nothing else removed). The published `scratch/core/exe/core_nrpic_v14/` is untouched
(sha256 not re-run; no write there). Texts not named in the task that still describe the old launch (left for the
next session or orch): `interfaces/mpi.md` end of 7.1, `interfaces/run_scripts.md` end of section 8,
`HANDOFF-DELTA.md` section 8 item 4. No card used, no queue entry; no local run of this session still running. Disk:
0.37 GB under scratch/core for the two runs.
