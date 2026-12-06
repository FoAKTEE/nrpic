# What core's G2 still lacks

Seven states: the state after release core-v0.12 (2026-12-02, batch 60, first section), the state after release core-v0.6 (2026-11-21, batch 4a:
the gate as a whole and the defects found since), the release candidate core-v0.7
(2026-11-24: restart defects, the mitigation status of `lapse_leak_hole`, what level 2
of the stochastic backreaction does not support), the release candidate core-v0.6, the
release core-v0.5, the release core-v0.4, and the list written after the wave-1
integration (2026-11-15, below, with its numbering kept; items that a release changes
are named in the section of that release).

## Release core-v0.14 and the port to Delta (2026-12-05, batch 77, session core-lead-77): two lines

- **Closed by core-v0.14** (`RELEASE-v0.14.md`): the "several MPI ranks" left open by core-v0.11 to v0.13 for the scalar field and its stochastic sources (slice, kicks at noise levels 0 and 1, tensors, two draws, two fields, dumps, restarts N to M), byte-identical over 1, 2, 4, 8 ranks with `box_sums = ordered` (core-20261204-121624-19135a5; card check q0176 held as written); one rank keeps the bytes of v0.13 (75 of 75, core-20261204-115541-61a0cc9), so no ladder verdict and no CHECKLIST line changes (still FAIL: C1, C2, C6, C7); its rank tools start their ranks through `scripts/mpi_run.sh` from batch 77, with the release's bytes (run core-20261205-162335-31eaf21).
- **Left untested by the port to Delta** (nothing has run there): the five [TO VERIFY ON DELTA] marks of `interfaces/run_scripts.md` (section 1: two; sections 2, 3 and 4: one each; section 8 repeats that they stand), the fifteen marks of `scripts/README.md`, "Other machines" (fourteen table rows and one sentence), the srun forms of `analysis/sf_mpi/t_mpi.py` and `athena_gpu_ranks.sh` (batch 77), and the port tests D1 to D10 of `HANDOFF-DELTA.md` section 6, D7 and D9(d) among them.

## State after release core-v0.12 (2026-12-02, batch 60, session core-lead-60): C2 explained and re-entered; what rows 3 and 4 and C6 still cost

**Is G2 met? No.** `CHECKLIST.md` unchanged: 14 PASS, 4 FAIL (C1, C2, C6, C7). No release since
core-v0.10 changed a ladder verdict (v0.11 and v0.12 add options of the scalar-field sector
only and keep every other output byte for byte: V11, V12). Card time of G2 since batch 46:
q0131 (0.092 card-hours, job 6000). Costs are [JUDGEMENT] unless a run is named.

1. **C2, three-way convergence on the Oppenheimer-Snyder collapse.** The member h7 (the horizon
   on level-7 cells everywhere) was refused at the first regrid that reaches level 7: 1632
   MeshBlocks against `max_nmb_per_rank = 1000` (q0131, run core-20261201-134102-a16646b).
   Cause [VERIFIED by reading and by run P-h7, core-20261202-092550-28f41f3]: the first block
   model lacked the 2:1 rule of `MeshBlockTree::Refine` (a block is split only after every
   coarser leaf among its 26 neighbours has been split, recursively); the ball r < 1.35 at
   level 7 reaches level-6 blocks whose coarser neighbours must split, out to level 1. The
   corrected model (`analysis/c2_os/blocks_model2.py`) gives 288 -> 344 -> 400 -> 1632 and the
   processor run gives the same counts at the regrids of cycles 9, 17 and 25. h7 is re-entered
   with `max_nmb_per_rank = 1800` (about 59 GB on the card) on the same card build as its
   partners (`.work/build_gpu_v09`): queue entry q0160 (priority 2, prediction C2-OS4 in
   `JOURNAL.md`), about 0.6 card-hours (model 0.57). **h8 does not fit on one card**: the model
   gives 3816 blocks (about 125 GB at 32 to 33 MiB per allowed block of 16^3), and a half-size
   root box still 3368. So the mesh leg at the horizon on one card is l7 (horizon on level 6)
   and h7 (level 7): ratio 2, two members. What closes C2 then, one of: (a) a ruling that the
   mesh leg at the horizon may be two members plus the interior-refined members n26 and l9
   (horizon across the level 6/7 face) as a check, with the particle leg (n26, n33, n41) and the
   gauge leg as they stand; (b) h8 on two cards with the MPI build (about 2.7 card-hours;
   the level faces between ranks are not corrected for the compensated deposit, NEXT_SOURCE
   item 8 of the new order, so the deck must run without `deposit_comp_c` there, which changes
   the member); (c) a different third member that fits: none found by the model. I propose
   (a) to orch after h7 is read. The gauge leg (eta1 drift independent of N: C2e of C2-OS3)
   still needs either h7 with eta 1 (another 0.6 card-hours) or the boundary leg of batch 46
   (about 0.2 card-hours).
2. **C1 and C7, ladder row 3 (oblate and prolate collapse)**: unchanged since batch 46. Prolate:
   a Richardson reading of the two resolutions (no card, 30 min) and a ruling that two suffice.
   Oblate: merge `core/oblate` (tip 4f01a81f; about 1.5 h of processors, no Fable), M/4 and M/8
   again on the merged card build (0.56 card-hours, core-20261119-144923-1a7c274), M/16 a chain
   of about 4 card-hours. Total about 4.6 card-hours and 2.5 h of lead time.
3. **C1 and C7, ladder row 4 (cluster stability threshold)**: unchanged since batch 46: (a) the
   drift-rate reading of the existing fates (no card, 1 h), (b) one control at y_c = 0.755 with
   4 x 10^4 particles on M/8 to 300 M (about 1 card-hour), (c) P14 in `row4_fate.py` (20 min),
   (d) note section III D (30 min).
4. **C6, reproducibility package**: unchanged: one `nrpic-stage verify` with the rerun on a clean
   export (about 1 h of processors, no card) and orch's waiver line for the four runs whose
   branch executables were republished after the run, and for row 4's pre-program directory.

**Can the package go to its gate review after one more card job?** No. After h7 (q0160) the
package still lacks: the ruling on C2's mesh leg (or h8 on two cards), row 3 (about 4.6
card-hours and the oblate merge), row 4 (b) (about 1 card-hour), and C6 (orch's waiver). The
nearest point at which a gate review makes sense is after h7, the row-4 control and the oblate
merge with its M/4 and M/8: about 2.2 card-hours and one lead session, with row 3's M/16 and
C2's third mesh member stated as open with a ruling asked for. Which single card job comes
first: h7 (entered in this session), because it decides whether the two-member mesh leg at the
horizon converges at all.

## State after release core-v0.10 (2026-12-01, batch 46, session core-lead-46): the four failing items, what closes each, what it costs

**Is G2 met? No.** `CHECKLIST.md`: 14 PASS, 4 FAIL (C1, C2, C6, C7; C12 passed in batch 45).
Card budget of G2: 21.49 used, 18.51 left of 40 card-hours (`nrpic-run budget`, 2026-12-01,
before q0131). C1 and C7 fail on the same two ladder rows (C7 = "all of C3 passed", C3 being
the ladder; C1 = the code paths pass their tests of section 10): closing rows 3 and 4 closes
both. Costs are [JUDGEMENT] unless a run is named.

1. **C1 and C7, ladder row 3 (oblate and prolate collapse).** Closes when: prolate has a
   deficit estimate from its two resolutions (M/16 and M/8: largest M_AH 0.967, 0.957,
   horizon at 32.00 and 32.25 M, wave 2) and a ruling that two resolutions with a falling
   deficit suffice; oblate exists in a release (branch `core/oblate`, tip 4f01a81f, not
   merged) and has M/4, M/8 and M/16 on that release with a falling horizon-mass deficit.
   Cost: Richardson reading of prolate, no card, 30 min; merge of the oblate branch (merge
   main, its tests T1 and T2, byte regression of 75 items, publish), about 1.5 h of
   processors, no Fable; M/4 and M/8 again on the merged card build, 0.56 card-hours
   (core-20261119-144923-1a7c274); M/16, about 4 card-hours by the factor 8 from M/8, a
   chain. Total about 4.6 card-hours and 2.5 h of lead time. Queue: nothing (the merge
   comes first; `NEXT_SOURCE.md` item 7).
2. **C1 and C7, ladder row 4 (cluster stability threshold).** Closes when the bracket
   (0.7175, 0.726875) by the 300-M rule is read by a criterion that does not depend on the
   window, and the late drift of the central lapse is named as particle noise or scheme.
   Cost: (a) drift-rate reading of the fates that exist (`windows_50M` of
   `row4_fate.json`), no card, 1 h; (b) one control at y_c = 0.755 with 4 x 10^4 particles
   on M/8 to 300 M, about 1 card-hour (0.64 card-hours per 300 M at 10^4 particles, runs
   core-20261126-021633-50968b9, core-20261126-110234-a72e07c); (c) P14 in `row4_fate.py`,
   20 min; (d) note section III D, 30 min. Total about 1 card-hour and 2.5 h. Queue:
   nothing yet; (a) first, since it may change what (b) must show.
3. **C2, three-way convergence on one coupled set-up (Oppenheimer-Snyder, row 2).** State
   after two jobs (reader core-20261201-123725-1e1c64f, `JOURNAL.md` outcome C2-OS2):
   particle leg n26/n33/n41 (9328, 18853, 36137 particles) agrees within 2.4e-4 in the
   median M_AH/M over 18-25 M, without a rate; mesh leg l7/n26 differs by 4.9e-5, but
   num_levels 9 refines only the interior (level 9 covers |x_i| < 0.61 M, the horizon has
   mean coordinate radius 1.27 M), so no mesh member yet halves the cells AT the horizon;
   gauge leg: shift damping 1 drifts -5.9e-4 per M against -1.1e-4 with the deck's 2, the
   same with the interior refined, starting before excision. Closes when: (i) a mesh
   sequence with the horizon on levels 6, 7 and 8 (l7, h7, h8: the radius rule
   `z4c_amr radius_1_rad = 1.35`) contracts, and (ii) the gauge leg either contracts (the
   eta1 drift falls with N or with the horizon's cells) or is replaced, by ruling, with a
   boundary leg whose outer face is in causal contact with the horizon within 25 M (a box
   of half-width about 20 M). Queued: **q0131** (core-c2-os3, priority 2, 0.4 card-hours:
   n41eta1, h7; prediction C2-OS3). Then h8 (model 1240 blocks, about 0.87 card-hours to
   25 M: a chain or tlim 22 M) and, if n41eta1 does not reduce the drift, h8eta1 (the same
   cost). Total about 2.2 card-hours and 1.5 h of reading; a boundary leg instead of h8eta1
   about 0.2 card-hours.
4. **C6, reproducibility package.** Closes when `nrpic-stage verify` with the rerun passes
   on a clean export, every run is closed, and the pre-program directories of rows 2 and 4
   are either waived by orch or replaced by registered reruns. Since batch 45 row 2's deck
   has registered reruns at N on core-v0.9: n26 of core-20261129-041101-63301bc (first
   horizon 16.39 M, M_AH/M 1.00035 at the first and 0.99969 at the last find before 25 M,
   both inside the 6.3e-4 of the row's record) [JUDGEMENT: enough to retire row 2's
   pre-program directory; orch decides]. Open still: four runs whose branch executables were
   published again after the run (core-20261124-130250-0a4a7cb, core-20261125-001339-5005deb,
   -001824-536b23f, -003008-668d147: a waiver line as for decision 0023 item 5), and row 4's
   pre-program directory. Cost: one verify with the rerun, about 1 h of processors, no card;
   a waiver line from orch (asked again in this batch's outbox).

Order by cost against effect: C6 (no card, 1 h, plus orch's line), row 4 (a) (no card,
1 h), C2 (q0131 queued; h8 next), row 4 (b) (1 card-hour), row 3 (merge, then about 4.6
card-hours). All four together: about 7.8 card-hours of the 18.5 left, and about 9 h of
lead time over two or three batches.

## State after release core-v0.9 (2026-11-28, batch 42, session core-lead-42): what G2 lacks, item by item, and what each costs

**Is G2 met? No.** `CHECKLIST.md`: 13 PASS, 5 FAIL (C1, C2, C6, C7, C12), unchanged by
core-v0.8 and core-v0.9 (no release changed a ladder verdict). Card budget of G2: 20.72
used, 19.18 left of 40 card-hours (`nrpic-run budget`, 2026-11-28). Costs below are
[JUDGEMENT] unless a run is named.

1. **Ladder row 3, oblate and prolate collapse (C1, C7): PARTIAL.**
   - Prolate: horizon at the paper's 32 M at M/16 and M/8 (32.00, 32.25 M), largest M_AH
     0.967 and 0.957, the deficit falling with resolution; a third resolution needs more
     than one card (wave 2, `verify/LADDER.md` row 3). Cost: no third resolution on one
     A100; what remains is a reading of the two (a Richardson estimate of the deficit, no
     card, about 30 min) and a ruling that two resolutions with a falling deficit suffice
     for the row.
   - Oblate: no component in any release. The branch `core/oblate` (tip 4f01a81f,
     2026-11-20) is not merged; its card run core-20261119-144923-1a7c274 took 0.557
     card-hours for M/4 and M/8 to 55 M (first horizon 41.875 M at M/8, not judged by the
     lead). Cost: the merge by the lead (merge main, T1, T2, byte regression 75 items,
     publish; about 1.5 h of processors, no Fable), the M/4 and M/8 runs again on the
     merged build (0.56 card-hours), a third resolution M/16 for convergence (about 4
     card-hours by the factor 8 from M/8, a chain). Queue: nothing yet (the merge comes
     first; `NEXT_SOURCE.md` item 7).
2. **Ladder row 4, cluster stability threshold (C1, C7): PARTIAL.** Bracket
   (0.7175, 0.726875) by the 300-M rule (`verify/LADDER.md` row 4, fourth reading);
   beyond the window every model from 0.605 to 0.73625 collapses by 421 M, and 0.755
   survives 600 M while its central lapse drifts (50-M means of alpha_c/alpha_c^eq 0.858
   member, 0.802 control at 550-600 M; fates core-20261128-021941-61b61a1). What it lacks
   and what each costs:
   (a) a criterion that does not depend on the window: a drift-rate reading of the fates
   runs that exist (`windows_50M` of `row4_fate.json`), no card, about 1 h;
   (b) the cause of the drift, particle noise or scheme: one control at y_c = 0.755 with
   4 x 10^4 particles on M/8 to 300 M, about 1 card-hour (0.64 card-hours per 300 M at
   10^4 particles, runs core-20261126-021633-50968b9 and core-20261126-110234-a72e07c; the
   particle share of the cost is not measured), or first Track C's controls at 10^4 and
   10^6 (reading, no card);
   (c) P14 (joins) in `row4_fate.py`, about 20 min; (d) the fourth reading in note section
   III D and `fig_row4_m8.py`, about 30 min. Queue: nothing this batch.
3. **Three-way convergence on one coupled set-up (C2): FAIL.** Each direction exists on a
   different set-up (`verify/figs/convergence_three_way.png`). Chosen now: the
   Oppenheimer-Snyder collapse of row 2 (exact solution; 0.088 card-hours to 25 M,
   regression O core-20261115-065901-3629622). First job queued in batch 42 (priority 2,
   entry q0114, label core-c2-os1): N/4, N, 4N (2176, 9328, 36137 lattice particles), one level fewer, shift
   damping 1 instead of 2, about 0.5 card-hours; set-up run core-20261128-184444-353f6cf,
   prediction C2-OS (`JOURNAL.md` entry of 18:47Z). Then: one level more (num_levels 9;
   cost from the first job's timing, 0.3 to 1.4 card-hours) and a reader of M_AH and the
   formation time against the exact solution (about 1 h, no card).
   Update 2026-11-29 (batch 45): q0114 ran (job 5812, 0.34 card-hours; run
   core-20261129-041101-63301bc, reader core-20261129-085040-37eeb02). N/4 stopped at 6.55 M
   on the block limit (3200 > 640: the Lohner criterion refines most of the domain with a
   quarter of the particles); N and 4N, and one level fewer, agree within the finder's
   scatter (a few 1e-4 in M_AH/M); the gauge leg (shift damping 1) drifts by -6e-4 per M and
   ends 5.5e-3 below, 30 to 70 times the mesh leg. C2a not judged, C2b refuted on the last
   find and held on the median, C2c and C2d refuted (`JOURNAL.md` 2026-11-29T08:50Z). Second
   job q0122 (priority 2): 2N in place of N/4, one level more, and one level more with
   damping 1 (does the drift fall with the mesh?); prediction C2-OS2. The reader must be
   extended to the lines n33, l9eta1 and to a slope over 18-25 M before it reads q0122.
4. **Reproducibility package (C6): FAIL.** Last verify (batch 11, clean export of
   c4a041dc) failed only on runs still open then; those chains are closed now (q0030-q0033,
   q0059). Cost: one `nrpic-stage verify` with the rerun on a clean export (processors,
   about 1 h, no card); the pre-program directories of rows 2 and 4 (inventoried by sha256,
   `verify/preprogram/README.md`) need a waiver line from orch or a rerun of those rows on a
   release (the C2 job above reruns the row-2 deck at N on core-v0.9).
5. **Package documents (C12): FAIL.** No REVIEW.md (the lead's reviews are in
   `RELEASE-v0.4.md` to `RELEASE-v0.9.md` and merge commits) and no SCOPE.md (core's scope is
   sheet 9.3 and charter item 1). Cost: about 30 min, no card.

Order by cost against effect: C12 and C6 (no card, about 1.5 h together), C2 (queued,
then one more job), row 4 (a, c, d without a card; b about 1 card-hour), row 3 (the oblate
merge, then about 4.5 card-hours).

Found in batch 42 (not gate items, but defects of the release): a non-finite Lorentz
factor in the deposit writes NaN into E and S_ij silently and the guard does not test the
sources (Track A's coarse member; runs core-20261128-183043-e270622,
core-20261128-184203-896492d); a run with `deposit_adaptive` is not continued exactly from
a restart file (test RS, run core-20261128-184151-393d854, reader
core-20261128-185441-e0bfaae: E_max 22 per cent off at the first row; without the adaptive cap
round-off). Both in `NEXT_SOURCE.md`
items 1 and 2.

## Release core-v0.8 (2026-11-26, batch 27): what it closes and what it adds

- Closes restart defects a (conservation record) and b (repeated history headers) of
  core-v0.7 on one rank (items a and b of the core-v0.7 section below). Also closes Track
  F's W2 (tracker file of a continued run).
- New limit found by its card check (run core-20261126-070946-7971fde, judged by
  core-20261126-114747-a6f2385): the finder rule `mass_tol` 1e-5 without polishing gives
  other masses on a card than on processors (up to 8.8e-6, and a different accept at two of
  sixteen searches); with 100 polishing iterations they agree within 2.2e-16
  (`finder_stop.md` section 6). Not a defect of the release; a reason to switch polishing on.
- Not done: stop on the residual, guard relative to the last radius, the conservation record
  on several ranks, Track D's long card test of the guard (`CHANGELOG.md`, core-v0.8).
- Gate G2 as a whole: unchanged by this release (first section below).

## State after release core-v0.6 (2026-11-21, batch 4a, session core-lead-6; items u, v and the products of item 4 brought up to date in batch 8, session core-lead-8; item 2 and item 4 in batch 10a, 2026-11-23, session core-lead-10a, and in batch 11, 2026-11-24, session core-lead-11)

**Is G2 met? No.** Criteria of the core sheet (brief 9.3, "G2: all of C3 passed,
core-v0.1 released") and of every track's G2 (charter 9.2), item by item in
`CHECKLIST.md`. What is missing, in the order it blocks:
1. Ladder row 3 (oblate and prolate collapse) is PARTIAL. Prolate: horizon at the
   paper's 32 M at two resolutions (32.00 M at M/16, 32.25 M at M/8), largest M_AH
   0.967 and 0.957, the deficit falling with resolution but 3 per cent left; a third
   resolution needs more than one card (`verify/LADDER.md`, row 3, wave 2). Oblate: no
   oblate component in any release; the component and first collapse runs exist on the
   unmerged branch core/oblate (`REQUESTS_WAVE3.md` W27), so the row has no released
   evidence.
2. Ladder row 4 (cluster stability threshold) is PARTIAL. The fates of the five models
   agree with the paper. The M/4 bisection of wave 2 gave no bracket (the M/4 mesh pushes
   clusters outward, Track C's drift package). On cells of M/8 against unkicked controls,
   by the rule written before the runs (JOURNAL 2026-11-21T20:26Z): level 1 (batch 10a,
   run core-20261123-020318-e952741) bracketed between 0.680 and 0.755; level 2 (batch 11,
   fates of all six models core-20261124-130055-9fc9901): 0.69875 member and control
   collapse (244.25 M, 259.75 M), 0.7175 both collapse (294.25 M, 293.5 M), 0.73625 stays
   (D = +0.0014). **Collapse within 300 M on M/8 with 10^4 particles is bracketed between
   y_c = 0.7175 and 0.73625** (`verify/LADDER.md` row 4). What is still missing for the
   row: (a) whether the bracket is a stability threshold or the 300-M window: the
   surviving pairs drift inward steadily, member and control alike (50-M means of
   alpha_c/alpha_c^eq fall to 0.933 at 0.73625 and 0.964 at 0.755 by 250-300 M), and near
   the bracket the kick no longer matters; level 3 tests it (0.726875 member and control
   to 600 M; the 0.73625 and 0.755 pairs continued from their 300-M restarts to 600 M;
   chains core-20261124-130310-597d9ca to -130406-09319a0, 11.82 card-hours asked,
   predictions P10-P15 in the journal entry 2026-11-24T13:05Z); if they collapse, the
   cause of the drift (mesh, particle noise, deposit) becomes the item, and the criterion
   of the row has to be one that does not depend on the window; (b) the threshold, or the
   drift rate, at a second cell size or particle number (nothing is converged); (c) the
   growing central-lapse oscillation of the surviving pairs is not explained.
3. Three-way convergence (C2): each direction is shown on a different set-up
   (`verify/figs/convergence_three_way.png`: H-norm of the cluster against N, the
   expanding ball against the cell size, gauges and boundary on the ball); no single
   coupled set-up is converged in all three, and the cluster's fate is not converged in
   the mesh (item 2).
4. Products (brought up to date in batch 8): the working note exists and passed its
   checker (`note/`, C15); the fresh-context verifier's report is in (`VERIFIER.md`,
   C16, a sample of fourteen claims; its five text defects are corrected); the
   architecture schematic is redrawn for core-v0.6 (C14). The six row-4 chains of batch 5
   are closed (batch 10a), and so are the six level-2 chains (batch 11); the six level-3
   chains queued in batch 11 are open runs, which the run check of the clean-export
   verify (C6) counts until they are closed; also open: the ladder rows 2 and 4 rest in part on pre-program directories, now named and
   inventoried by sha256 (`verify/preprogram/README.md`) but without manifests.

What is met: rows 1 and 2 PASS (geodesics, Oppenheimer-Snyder; `verify/LADDER.md`),
core-v0.1 to core-v0.6 tagged, constraints behave, minimal full-GR kinetic runs,
constraint-norm figures, a slice mosaic with zoom boxes (`verify/figs/prolate_mosaic.png`),
the ladder schematic, failed runs on record.

**Defects found since release core-v0.6, first for core-v0.7:**
- p. **Relaxed lapse in vacuum around a black hole** (decision 0022 item 3; Track D,
  package g2runs): with `<z4c> lapse_leak = 0.5` the horizon of a vacuum-bubble
  puncture shrinks in coordinates (1.40 to 0.875 M; 2.20 M without the option) and its
  mass grows late, by [-5.6e-4, +1.27e-3] over 100-199.5 M against [-4.8e-5, +2.0e-5]
  without the option (V-1GB against V-1B, faces at +-384 M, M/8; run
  D-20261121-125909-06f856e, analysis D-20261121-144657-cf510fc, slice mass
  D-20261121-150025-05937b2: M_H 1.00266 at 200 M) [numbers of Track D, not recomputed
  by core]. With dust outside the bubble (ES-1GB) +4.2e-3 by 188 M. The term
  `d_t alpha += -(alpha/T) max(ln(alpha/alpha_0), 0)` acts wherever alpha > alpha_0,
  matter or not (`z4c/z4c_gauge_ext.hpp` line 19) [VERIFIED by reading]. Consequence:
  `lapse_leak` is not usable around a black hole until fixed; gate-G2 null tests run
  without it (decision 0022). Fix and test: `REQUESTS_WAVE3.md` W24.
- q. Card checks of core-v0.6: the merged card executable PASSED its check (job 4800,
  `RELEASE-v0.6.md`); item l of the candidate's section is closed. The release builds
  of the main checkout against the candidate: `RELEASE-v0.6.md`, section "Release
  builds against the candidate".
- r. Not in core-v0.6, for core-v0.7: core/clump-table (equilibrium clumps with
  momentum, executables with READY since 2026-11-21 13:52Z) and core/oblate (W26, W27).
- s. Open limits of the initial-data solver after its second pass: items f to h below
  and `REQUESTS_WAVE3.md` W28.
- t. Lockstep record of the scalar field's mode functions carries RK4's phase error at
  the top shells (k^5 dt^4/600; 2.55e-3 for the top shell at 256^3; Track E, runs
  E-20261121-090057-19571c7, E-20261121-103157-96fee1d) [numbers of Track E]; not
  blocking for E's gate (k <= 32 dk); W25, core-v0.8.
- u. **Restarts are exact only for periodic set-ups and for the particle state**
  (fresh verifier, `VERIFIER.md` V6; decision 0027 item 3; added in batch 8). On the
  release processor executable of core-v0.6 a periodic Z4c run with 4096 particles
  restarted at cycle 10 of 20 repeats its restart data, trajectories, histories and
  snapshot byte for byte; an Oppenheimer-Snyder run with Z4c, static refinement and
  outflow faces restarted at cycle 3 of 6 repeats the particle state exactly and the
  histories within 5e-13, but 64 per cent of the float64 words of the mesh state in the
  restart file at cycle 6 differ (median relative 2.8e-13, 99th percentile 1.7e-7)
  (runs core-20261121-213713-952a0c4, comparison core-20261121-215228-d1f36f4). Core's
  caveat of core-v0.5 (`interfaces/mpi.md` row 4: the mesh restart path refills the
  ghost cells on the outer boundary, 1e-9 there, 1e-10 in the history after one step;
  runs core-20261119-160230-a2f1cf7, -160823-0e90ab7) is the same limit on one rank.
  Consequence: a chained asymptotically flat run (ladder row 4 on M/8; Track C and D
  chains) repeats only up to the growth of round-off; statements about it are made on
  quantities that are stable under round-off, and a convergence series compares runs of
  the same segmentation where it can (decision 0027 item 3). Which part of the restart
  path differs (ghost refill at outflow faces, prolongation at level boundaries, or both)
  is not separated by a run [TO VERIFY]; a fix that refills the ghosts as the running
  step does is for core-v0.7 (no item number yet; byte test: the os set-up of V6).
- v. **Step limit with a Gamma-driver shift** (decision 0027 item 2; Track A's request
  `periodic-gamma-driver-step`, triaged as `REQUESTS_WAVE3.md` W31; added in batch 8):
  the step limit, `dt_lightspeed` included, counts the speed of light only, and the
  shift goes unstable at the grid scale above dt/dx = 0.685 (Track A's stability
  analysis with the code's stencils, RK4 and dissipation 0.5; runs
  A-20261121-212800-d7f31a4, -212941-9e68be1, -220510-6c46032, -212853-4a52dea; numbers
  of Track A, not recomputed by core). Rule until then: `cfl_number` at 0.6 or below
  with a Gamma-driver shift (CLAUDE.md, Machine; `cosmo_amr.md` section 2.4). Item for
  core-v0.7: the gauge speeds and the stability bound of RK4 with Kreiss-Oliger
  dissipation in the step limit, as an option, with A's minimal input as its test.

Every other known defect is in the sections below, newest first: core-v0.6 items a to
o, core-v0.5 items b to m, core-v0.4, and the list of 2026-11-15.

## Release candidate core-v0.7 (2026-11-24): branches left out, items changed, defects

**Branch left out of core-v0.7**: core/oblate (oblate collapse of the verification
ladder), not ready: tip 4f01a81f of 2026-11-20, no commit since; it holds neither
release core-v0.5 nor a READY for a merged state. Nothing of it is in the source of the
candidate. core/noise-level2, core/step-limit, core/gauge-2 and core/clump-table passed
the maintainer's review and are merged (`tracks/core/RELEASE-v0.7.md`); the byte
regression against core-v0.6 passes with them (run core-20261125-023046-30aba6c).

Items of the lists below that core-v0.7 changes:
- "core/clump-table left out" (section of core-v0.6): merged. Its card check M2, open
  since 2026-11-21, was judged at the merge and holds (run
  core-20261125-021225-382dbc7).
- The step limit of the gauge sectors (decision 0027 item 2; rule "cfl_number at 0.45
  or below" of CLAUDE.md): `<z4c> dt_gauge` enforces the bound; without it the code now
  warns at start-up. The rule stays for runs without the option.
- Preempted runs (decision 0032 item 2): a restart file is written on SIGTERM.

Defects and limits of core-v0.7 itself (found by the packages or at the merge):
- a. **Restart defect 1** (found by package step-limit; older than this release:
  release core-v0.6 does the same, reference case R2 of run
  core-20261124-234903-61e194c): the conservation record `<basename>.cons.hst` loses one
  record when a run is continued from a restart file written one or two cycles before
  the record is due, because the deposits of the cycles before are not in the restart
  file. Reproduced with the candidate: case S2 of the quick test (run
  core-20261125-023641-7a1c47d) lacks the record at t = 1.6875 in the continued run;
  every other output of that case is byte-identical. The state of the run is not
  affected (last restart file and `.prt` companion identical bit for bit). Not fixed in
  core-v0.7; **CLOSED on one rank by release core-v0.8** (2026-11-26): fixed on branch
  core/restart-finder (processors: run core-20261125-142556-a424739, Q8 run
  core-20261126-024518-e1e16dc; card, and a card continuing a processor restart file: run
  core-20261126-070946-7971fde, judged by core-20261126-114747-a6f2385). Still open on
  several ranks: the block is not written there and only the record due two cycles after
  the restart is recovered (from the source; not tested on several ranks). A restart file
  written by core-v0.7 still loses that one record when continued by core-v0.8.
- b. **Restart defect 2** (same package, also in core-v0.6): the mesh history file
  (`<basename>.z4c.user.hst` and the other histories written by the mesh) gets its
  header lines again at every continuation (two header lines against four in cases S1
  and S2); the data lines are identical. Readers must skip comment lines anywhere in
  the file. Not fixed in core-v0.7; **CLOSED by release core-v0.8** (2026-11-26; same
  branch and runs as item a; a run continued with `-r` writes no header when the history
  file exists and is not empty). Files written by earlier releases keep their repeated
  headers, so readers still skip comment lines anywhere.
- c. **`lapse_leak_hole` is a mitigation, not a cure** (decision 0025 item 3). The defect
  it addresses stands: on a slice whose vacuum has diverging normal observers around a
  hole (Einstein-Straus bubble) `lapse_leak` stretches the coordinates of that vacuum
  and the horizon shrinks in the coordinates (0.78 to 0.88 M after 200 M at T = 2 M),
  with a late drift of its mass. With `lapse_leak_hole = 16` (vacuum, 200 M, cells M/8,
  card job F of the package): mass drift over 100 to 199.5 M inside [0, +2.1e-4]
  against [-5.6e-4, +1.26e-3] for the first pass and [-4.8e-5, +2.0e-5] for plain
  1+log; the horizon radius is steady near 1.6 M until about 110 M and then falls again
  at -3.5e-3 per M: the shrinking is delayed by about 100 M, not stopped, and the level
  of plain 1+log is not reached [numbers of the package, `cosmo_gauge.md` section 9,
  not rerun by me]. Not tested: runs longer than 100 M on the Einstein-Straus data,
  other radii than 6 M (no help) and 16 M, several trackers, a moving hole, several
  ranks, a tracker placed where a hole will form. A cure (a gauge that does not hold
  the vacuum lapse above its reference) does not exist in the code; runs with the
  relaxed lapse around a hole beyond about 200 M at cells of M/8 are not covered
  [JUDGEMENT from the package's one 200 M run].
- d. **Level 2 of the stochastic backreaction, what it does not support**
  (`noise_level2.md` sections 10 and 12): (i) refined meshes: `noise_mode_eq = mesh` and
  `noise_level = 2` stop on a mesh with more than one level; (ii) several ranks: the
  scalar field refuses them, as before; (iii) a lapse that varies in space, and a
  shift: NOT TESTED (window, H, eps1, eps2 and the kick factors are uniform, from box
  means; the tests have a lapse of 1 and a lapse a(t) that depends on time only); (iv)
  the power model of the noise; (v) kick factors local in space are not implemented;
  (vi) with every kick off a non-finite mesh R is reported at the next dump and does
  not stop the run (`<z4c_guard>` tests the spacetime fields only). The three readings
  of the Laplacian differ at the order of level 2 itself (0.20 and 0.27 per cent of the
  level-2 effect): which one arXiv:2512.14649 means is a reading of its text, not a
  test. `noise_background_eq = evolved` is not tested in the inflection case or at
  256^3. The cost of level 2 at 256^3 after the review is not timed on a card (R5,
  q0035).
- e. Step limit `dt_gauge`: tested on flat space, on Track A's uniform reproducer and
  refined periodic deck, all on processors. Not tested: punctures, horizons,
  `shift_eta_profile`, rk3, nghost 2 and 3 in runs of the code, adaptive refinement,
  several ranks, any card run of the final build (q0036). With `lapse_leak_hole` the
  bound counts the relaxation of the lapse also where the option has switched it off
  (the kernel does not know the weight): the bound is then smaller than needed there
  [JUDGEMENT from the formula; one run, x_holedt of the quick test, status 0, the limit
  never set the step at cfl_number 0.25]. A sector that is not evolved (geodesic
  slicing, zero shift) prints the largest float as its bound (1.7e+39 cells in the
  level-2 example): cosmetic. `dt_gauge` is off when absent: a deck with `cfl_number`
  above the bound still runs into the instability, with a warning.
- f. Stop on SIGTERM: tested on one rank, serial and threaded at one thread, periodic
  boxes with and without particles. Not tested: several MPI ranks (the reduction ran
  on one rank only, in the regression of the MPI build), a card, the companions `.amr` and `.sf` of a restart file,
  asymptotically flat set-ups (whose restart is exact only up to round-off, CLAUDE.md),
  a real preemption by Slurm. A run signalled during a cycle that takes longer than the
  grace period of the batch system (30 s on anta) is killed without a restart file.
- g. Chain script: the script of core-v0.6 with an executable of core-v0.7 ends a
  chain FAILED when the executable is signalled from outside the job (changelog, run
  scripts, item 5). Tested with fakes only.
- h. Table clusters with momentum (`moving_clusters.md` section 8): cross terms of
  several bodies are not solved; a cluster beside a puncture has data and no evolution;
  the binary is not shown to be circular (separation falls 1.2 per cent in 125 M); the
  non-conformally-flat part at O(v^2) and the Lorentz contraction are left out; several
  ranks, the threaded build and adaptive refinement not run; the card tests TC, TE, TF
  of the package ran with correction tables written before a generator fix. The branch
  was merged from a core-v0.5 base: with `id_solve` its example gets the far field of
  core-v0.6 and was run once (converges; no reference for the changed bytes).
- i. Card checks at the time of writing: the merged card executable has NOT run on a
  card (queue entry q0039, 22 cases); the card runs of the reviewed level-2 build
  (q0035) and of the step-limit build (q0036) wait as well. `RELEASE-v0.7.md`, section
  "Card checks pending", has the commands that judge them.
- j. Combinations: level 2 with `dt_gauge`, and `lapse_leak_hole` with `dt_gauge`, ran
  once each on processors (status 0, finite). Nothing else of the four branches was run
  together, and none of them with adaptive refinement or several ranks.
- k. As for core-v0.6: the capability tests of the packages and the verification
  ladder were not rerun on the merged executables; the release rests on the byte
  regression, on one example per branch against the branch's own executable, and on
  the packages' tests of their branch builds.
- l. Carried from core-v0.6 unchanged: items a to k and m to o of its section below.

## Release candidate core-v0.6 (2026-11-21): branches left out, items changed, defects

**Branches left out of core-v0.6**, with the reason:
- core/clump-table (equilibrium clumps with momentum from tables): not closed when the
  candidate was built. Its session was running tests at 2026-11-21T12:57Z (tip
  16cce79e, a registered run of that minute); the executables under
  `scratch/core/exe/core_clump-curvature/` are those of the first pass of 2026-11-15.
- core/oblate (oblate collapse of the verification ladder): not closed. Its tip
  4f01a81f is of 2026-11-20 14:33 PST, does not hold release core-v0.5 (`git merge-base
  --is-ancestor c3eb42e0 core/oblate` fails) and its READY of 2026-11-19 describes
  executables older than core-v0.4.
Nothing of either is in the source of the candidate. core/newton-2, core/z4c-faces and
core/id-solver-2 passed the maintainer's review and are merged
(`tracks/core/RELEASE-v0.6.md`); the byte regression against core-v0.5 passes with them
(run core-20261121-130202-7cf7db8).

Items of the lists below that core-v0.6 changes:
- "the initial-data solver on uniform meshes without punctures" (carried from
  core-v0.4): answered by core/id-solver-2 (static refinement, punctures of `nrpic_cf`),
  with the limits f to h below.
- "core/newton-2, core/z4c-faces, core/id-solver-2 unfinished" (section of core-v0.5):
  merged.
- 15 of 2026-11-15 (never-set restart bytes): unchanged since core-v0.4 (zero); asked
  again by package newton2 because its pre-merge build was older than core-v0.4.

Defects and limits of core-v0.6 itself (found by the packages or at the merge):
- a. Five things change in runs with `id_solve = true` without an option
  (`CHANGELOG.md`, section core-v0.6), first the far field at the faces: a solved
  initial slice on a mesh with no periodic face is not the slice core-v0.5 made (psi by
  1e-8 to 1.5e-6, W of moving matter by 2.7e-3 of its maximum); `id_far = robin` gives
  the old bytes for matter at rest. Decided by the maintainer (journal, 12:55Z).
- b. Faces options (`z4c_faces.md`): the faces still reflect. Expanding ball, mean |H|
  in r < 8 at t = 16: 1.69e-2 stock, 2.12e-3 with the full set, 3.9e-5 with the faces at
  twice the distance; the face layers stay 30 (vacuum puncture) to 100 (boosted) times
  above the truncation level of a mesh with distant faces [numbers of the package].
- c. Faces options: no constraint-absorbing treatment of Theta that works
  (`sbc_theta = cpbc` and `nonwave` gain nothing; leave it at `sommerfeld`); the damping
  options of the package were unstable in the ball and are removed (a non-zero
  `sbc_damp_gam` or `sbc_damp_theta` stops the run). `sbc_speed = metric` is the tested
  choice; in the vacuum puncture it is 3 per cent worse than unit speeds at t = 12.
- d. Faces options: r in every formula is the distance from the origin of the mesh; a
  far field centred elsewhere, a face through the origin (division by r = 0, not
  guarded), a mesh that is not a cube, faces nearer than 16 M, reflect, inflow or user
  faces beside outflow faces, matter near a face, adaptive refinement at a face, restart
  with the options, several ranks and the threaded build are not tested.
  `sbc_variant = nonwave` only together with `ghost_falloff = true` and
  `extrap_order = 4` (on linear stock ghosts it doubles the layer of a boosted puncture).
- e. Whole-mesh constraint norms with stock outflow faces are set from the first step
  by the monitor reading linearly extrapolated ghost cells; judge initial data by the
  region norms (`<particles> region_dcycle`), not by whole-mesh norms.
- f. Solver, vector part with `id_vector_residual = code` on a refined mesh: the
  monitor of the momentum constraint stalls at level boundaries (max|M| 2.0e-2 on the
  refined torus against 2.6e-4 uniform) [package].
- g. Solver, punctures: with momentum or spin the error of u has a floor set by the
  distance R of the faces, 2.7e-4 (16 m/R)^2 for P = 0.5 m, whatever the cell size;
  M_psi of the far-field line is not the ADM mass; three-puncture data have no
  independent reference; use `id_residual = stencil`, or `code` with
  `id_puncture_radius >= 3` [package].
- h. Solver: no far field on a mesh with some periodic faces; more than one rank stops
  with a message; trial metrics that are not conformally flat are refused; adaptive
  refinement after t = 0 and `id_solve` with `<amr_criterion0> method = user` not run.
- i. Fourier solver of the Newtonian mode: uniform periodic mesh in one pack, cell
  numbers with the factors 2, 3, 5, 7, MeshBlocks stay power-of-two cubes; not tested
  above 384^3 or with unequal cell sizes and moving particles. Group histories: at most
  eight groups; a group cut by the periodic wrap not tested.
- j. Newtonian mode, property of the scheme: a cold lattice with fewer than one
  particle per cell and direction, commensurate with the mesh, is pushed as a whole by
  the self-forces of its particles (momentum change 2.1e-3 M v at one particle per
  eight cells, 1.15e-2 with a lattice of two cells, against 1e-5 with one particle per
  cell and direction), on uniform meshes too [package newton2, tests T6, T6b, T6c].
  Sample matter with at least one particle per cell and direction of the finest level.
- k. Newtonian mode on refined meshes: one static level tested; a ball crossing the
  level boundary keeps momentum to 5e-5 M v and energy to 4e-4, five times the uniform
  coarse mesh; which term gives the drift is not separated.
- l. Card checks at the time of writing: see `RELEASE-v0.6.md`, sections "Card check";
  a row marked PENDING there is a job that had not run when the release file was
  written.
- m. Combinations: the faces options with a solved puncture ran (8 steps, finite, the
  record of the solve unchanged); nothing else of the three branches was run together,
  and none of them with adaptive refinement, threads beyond the solver's tests, or
  several ranks.
- n. As for core-v0.5: the capability tests of the packages and the verification
  ladder were not rerun on the merged executables; the release rests on the byte
  regression, on one example per branch against the branch's own executable, and on
  the solver's regressions M1 and R2 repeated byte for byte.
- o. Carried from core-v0.5 unchanged: items b to m of its section below.

## Release candidate core-v0.5 (2026-11-21): branches left out, items changed, defects

**Branches left out of core-v0.5: none of the four offered.** core/scalar-3,
core/build-openmp, core/cosmo-amr and core/mpi passed the maintainer's review and are
merged (`tracks/core/RELEASE-v0.5.md`); the byte regression against core-v0.4 passes
with them (run core-20261121-063859-e410ee3). Not part of core-v0.5 because they are
not finished (for core-v0.6): core/id-solver-2 (refined meshes and punctures in the
initial-data solve), core/clump-table (equilibrium clumps with momentum from tables),
core/newton-2 (Newtonian mode, second pass), core/oblate (oblate collapse of the
ladder), core/z4c-faces (outer faces of Z4c). Nothing of them is in the source of the
candidate.

Items of the lists below that core-v0.5 changes:
- 11 of 2026-11-15 (run continues when the state is non-finite): answered by the guard
  `<z4c_guard>`, on by default (exit status 3).
- 12 of 2026-11-15 (step ignores the lapse): answered by `<z4c> dt_lightspeed`.
- d of core-v0.4 (`hmean_tol` in a cosmological box): unchanged in the source; the
  reason of a failed search is now in `<basename>.horizon_status_<n>.txt`
  (`<fastflow> diagnostics`), and the example inputs set 1e30.
- "the particle module is single-rank" (core-v0.4, last paragraph of its changelog
  section): answered by core/mpi, with the limits below.

Defects and limits of core-v0.5 itself (found by the packages or at the merge):
- a. Five things act without an option (`CHANGELOG.md`, section core-v0.5): the guard
  stops a Z4c run with non-finite fields with exit status 3; the summary file of the
  horizon finder and the tracker file lie in the `-d` directory; surface points and
  tracker positions are mapped into a periodic box; `nrpic_cosmo` enrols a refinement
  function; a run on several ranks is no longer refused at once. None changes a byte
  of the twelve regression set-ups; the second moves files of every run that is started
  outside its run directory with `-d`.
- b. `athena_cpu_omp` (threaded build) does not give the bytes of the serial build, at
  one thread either: 44 of 75 regression items differ at rounding level (run
  core-20261121-070623-077b056; module histories 1.2e-15, constraint statistics up to
  1.4e-10). With the flags of the serial build (`OMP_OPT=debug`) the nine set-ups
  without Z4c are identical and the three with Z4c still differ at rounding (run
  core-20261121-071842-f5a8b56): no threaded build is a reference for byte comparisons.
- c. Several ranks, options that stop the run with a message: `pusher = newton`,
  `collisions`, `test_kick`, `curv_dt` (package), `removal_record`, `acc_nsphere`,
  `peri_count`, `perturb_gamma`, `id_solve`, `region_dcycle`, `deposit_fine_shape`
  (added at the merge). Tracks C (collisions), D (accretion diagnostics, Newtonian
  mode) and the initial-data solver therefore stay on one rank.
- d. Several ranks, horizon finder: with deposit, at four cells per horizon radius, the
  finder returns different surfaces on 1, 2 and 4 ranks from identical fields (masses
  1.02456, 1.02604, 1.02449; journal of package mpi, entry 27), and the particles
  removed inside the horizon then differ (43 against 41 of 2000). On ONE rank a change
  of the finder's flow constant by 1e-13 changes the same search by 4.8e-3 in the
  smallest radius and the removed number from 43 to 41 (run
  core-20261120-223502-f9a2c02 of the package, its log read by the lead; the package
  has not written the outcome). So excision by a horizon is not reproducible between
  rank counts where the finder's flow does not converge; with a converged finder it
  was identical (test particles around a moving puncture, entry 26).
- e. Several ranks: the constraint statistics `cstat.hst` differ by 8.5e-10 in the
  largest relative Hamiltonian constraint between 1 and 2 ranks of the cluster test
  (module history 4.6e-13); not tested on several ranks: tracers, clumps with
  momentum, the gauge options of core-v0.4, the scalar field, `<particles_amr>`, the
  guard; MPI with threads; a card build with MPI (the package's build ran two ranks on
  one card; its two-card job 4733 is not judged; no MPI card executable is published
  with core-v0.5).
- f. `deposit_fine_shape`: no limiter (negative leaf-cell energy in sparse regions,
  -0.10 of E_max for random particles with the linear cloud); one rank only. The
  executables that package cosmo-amr published on 2026-11-19 (source 3c44b74) deposit
  the linear cloud with a discontinuity; core-v0.5 has the corrected form (1548d49).
- g. Deposit on refined meshes with quadratic or cubic clouds placed on the level of
  their particle's MeshBlock: a uniform lattice is not uniform across a level boundary
  (35 and 15 per cent in E; found by package cosmo-amr, T3c, also in the releases
  before). Use `deposit_shape = cic` on refined meshes, or one level for every cloud.
- h. Adaptive refinement in `nrpic_cosmo`: no sub-cycling (one global step); the source
  filter acts at the cell size of each level; after the first regrid of Track A's S1
  data the largest relative constraint is about twice that of the unrefined run with
  either spreading; restarts on refined meshes agree to round-off, not bit for bit;
  the horizon surfaces found in the scouting run lie in a region that violates the
  constraints at order one (no horizon in a state that satisfies them is shown).
- i. Threads: adaptive refinement, restarts of refined meshes and of collisional runs,
  and the kernels release core-v0.4 added have not been run under threads; gas
  self-gravity and the Newtonian mode depend on the thread count through the plain sum
  of `Multigrid::CalculateAverage` (the package's diagnostic patch is not in the tree).
- j. Scalar field: nothing at 256^3; one seed; Track E's criterion A4 as written cannot
  be met at four cells per shortest wavelength (first-order part of the constraints,
  `scalar_field_3.md` section 4); two unexplained departures under `lapse_kdriver` and
  `lapse_harmonic = 0.05`.
- k. Carried from core-v0.4 unchanged: d (`hmean_tol`), e (the particle restart file
  stores the previous sources for all `max_nmb_per_rank` MeshBlocks), f (the comment in
  `particles.hpp`: no source of this release touched that line; the source commit of
  the candidate could have corrected it and I did not, to keep the merges free of
  edits that no branch made), g (id_solve), h (clumps with momentum).
- l. Requests of package cosmo-amr to the lead that are NOT done in this release: an
  excision threshold relative to the mean lapse (`alpha_exc` is absolute); a tolerance
  of the finder on the mean expansion; a particle restart file that holds only the
  MeshBlocks that exist.
- m. The release drivers ran five example inputs against the branch executables, the
  two examples of package mpi on 1 and 2 ranks against the package's runs, thirteen
  runs of the threaded deposit, and nine short cases on a card
  (`RELEASE-v0.5.md`); the capability tests of the packages and the verification ladder
  were not rerun on the merged executables. Example inputs of the READY that no run of
  the merged executables has started: `punc_box16`, `mpi_box_periodic`,
  `mpi_cluster_smr`, `mpi_cluster_amr`, `mpi_puncture_exc`, `mpi_two_card_triple`, and
  `peak_amr.athinput` at its own resolution (the 32^3 deck of T9 was run).

## Release candidate core-v0.4 (2026-11-21): branches left out, items changed, defects

**Branches left out of core-v0.4: none.** All seven wave-2 source branches passed the
maintainer's review and are merged (requests-b, gauge, scalar-2, clump-curvature,
id-solver, requests-adf, collisions-2; `tracks/core/RELEASE-v0.4.md`); the byte
regression against core-v0.3 passes with them (run core-20261120-221607-4985804).
Not part of core-v0.4 by plan (decision 0019 item 4): the nine wave-3a branches
(cosmo-amr, id-solver-2, clump-table, scalar-3, z4c-faces, newton-2, build-openmp,
mpi, oblate), which go into core-v0.5.

Items of the 2026-11-15 list that core-v0.4 changes:
- 6 (collision energy at the particles' metric): answered by `<particles> coll_energy =
  particle` (sum M H kept to 6.3e-17 over 5104 collisions of a Z4c cluster on a card,
  run core-20261119-143232-4d1e995, analysis core-20261120-220159-7418482). Open: a
  residual of one sign from the root tolerance (+1.2e-20 of sum M H per collision).
- 7 (lapse front from a sharp surface): answered by `<z4c> lapse_leak` (tests L1 to L3,
  ES of package gauge). Open: the choice of T per problem; periodic boxes of Track A.
- 9 (one shift_eta for all punctures): answered by `<z4c> shift_eta_profile`. Open: more
  than two holes, widths other than 2 on a pair, the paper's factor on kappa_1.
- 15 (36 never-set restart bytes): fixed (zero); regressions against core-v0.3 still
  mask them, regressions against core-v0.4 need no mask.
- 11 and 12 (run continues when the state is non-finite; step ignores the lapse): NOT
  in core-v0.4; package cosmo-amr of wave 3a has both (core-v0.5).

Defects and limits of core-v0.4 itself (found by the packages or at the merge):
- a. No two new capabilities were run together. The quick tests show that each branch
  keeps its own bytes in the merged executable; combinations (id_solve with moving
  clumps, coll_energy with lapse_leak, accretion diagnostics with collisions, tracers
  with the perturbing force) are untested.
- b. Four corrections act without an option and change outputs of existing inputs
  (restart header bytes, `last_time` of final outputs, tracers with m = 0 on the mesh
  metric, the oblique linear wave); `CHANGELOG.md` section core-v0.4 lists them. A track
  that compares against a core-v0.3 run must expect them.
- c. On a card, collisional runs without the new options differ from core-v0.3 at
  rounding (same pairs, momenta 2e-14): no byte regression of collisions on cards.
- d. `<fastflow> hmean_tol_<n>` (default 100) is compared with the surface integral of
  the expansion: in a cosmological box every search ends at its first iteration
  [reported by package cosmo-amr, runs core-20261120-220816-09f6f79 and
  core-20261120-222814-0b2b259; not rechecked by the lead]. Workaround: 1e30.
- e. The particle restart file stores the previous-sources array for all
  `max_nmb_per_rank` MeshBlocks (2.2 GB per file at a limit of 2000) [same package].
- f. Comment only: `particles.hpp`, `NrpicCollideOptions::ext` says history columns 32
  to 35; they are 32 to 36. Left as it is so that the published executables match the
  source commit; to be corrected with the next source change.
- g. id_solve: uniform meshes, one rank, no punctures; the vector part has a closure
  error of about one per cent at the faces; `id_vector_residual` defaults to stencil,
  which is not the recommended mode.
- h. Clumps with momentum: Gaussian components only; the sum of the particles'
  covariant momenta drifts by 1.6 per cent in 2 M (1.3 without the curvature), cause
  unknown.
- i. The release drivers (`tracks/core/analysis/release/`) ran fifteen example inputs
  against the branch executables on processors and eleven short cases on a card; the
  capability tests of the packages and the verification ladder were not rerun on the
  merged executables. Ten example inputs named in the READY were started by no run of
  the merged executable (list in `RELEASE-v0.4.md`).

## State 2026-11-15, after the wave-1 integration

Branches: all six wave-1 branches are merged into core/nrpic; none stays unmerged.

## Gate criteria (core sheet, charter 9.3: "all of C3 passed, core-v0.1 released")

1. **Tags.** core-v0.1 (7daed19), core-v0.2 (52c44eb), core-v0.3 (609a875) are proposed
   (`verify/RELEASE.md`, `CHANGELOG.md`), not created: the orchestrator's step.
2. **Ladder row 3, oblate and prolate collapse: PARTIAL.** One resolution of the prolate
   run (horizon at 32.00 M as in the paper, mass peaks at 0.9666 and falls); no second
   resolution, no oblate run. Earlier prolate run: 0.48 card-hours.
3. **Ladder row 4, cluster threshold: PARTIAL.** Fates of all five models agree with the
   paper; collapse times 1.4 to 1.75 times later (191.0, 104.3 M against about 109, 73 M,
   main.tex 1138); the threshold is not located as a number; the growing oscillation of
   the stable model is unexplained. A bisection in y_c with the current lattice and
   filter is the first wave-2 run.
4. **Three-way convergence (charter 9.2) for the coupled module** in particle number,
   mesh and gauge or boundary: shown piecewise (dust collapse particle number at fixed
   mesh, expanding ball in mesh, Newtonian collapse in mesh), not as one study.
5. **Figures of 13.4**: no ladder schematic, no slice mosaic with zoom boxes, no working
   note under `tracks/core/note/`; no verifier report (VERIFIER_REPORT.md) by an agent that
   did not produce the results.

## Large defects found in this wave (not fixed in this session)

6. **Collision energy at the particles' metric** grows by 1e-9 to 1e-8 per collision in a
   potential (cell-frame conservation only); about 5 percent of the rest mass for 1e4
   particles colliding 1e3 times each at 2 M cells. Decision needed: smaller cells, or a
   pair-energy correction with the metric at each particle (`interfaces/collisions.md`
   section 9).
7. **Lapse front from a sharp surface** (expanding ball): 1+log, conformal-time lapse and
   fixed lapse all fail in some case (`JOURNAL-id.md` entries 3-8 and the lead entry).
   Candidates not tried: `lapse_kdriver`, `lapse_volume`, a driver towards dust slicing,
   a wider smooth edge.
8. **Mesh-metric reconstruction depends on the MeshBlock edge** (1e-13): stochastic
   decisions can differ between layouts. A tested patch exists
   (`notes/rng_gather_experiment.diff`, run core-20261115-124953-8e05112); applying it moves
   existing results by 1e-13 and needs new baselines.
9. **One `shift_eta` for all punctures**: the tracker of a heavy hole stays behind (9.1
   times slower at shift_eta = 20); needed before Track F's mass-ratio-10 passage.
10. **Horizon masses of the light holes** in the three-hole run rise by 1.3 and 1.5 percent
    in 16 M in vacuum at cells of m/8; no convergence series of an evolved multi-hole run.
11. **Run continues with status 0** when the state is non-finite or all particles are
    removed (id package, run core-20261115-044359-aef2f7b).
12. **Time step ignores the lapse** (`z4c_newdt.cpp`): coordinate light speed 2.35 with
    1+log in an expanding region.

## Smaller items

13. id analysis `test2_evolution.py --prefix t3` crashes on a run without particles;
    T2d (interior rms of H) and T3 outcomes are not written (`JOURNAL-id.md`, lead entry).
14. The release executables of the main checkout are older than core-v0.2 (processor:
    no `damp_ch_chipow`, `damp_kappa_gam`); `scripts/_build.sh` records only the Kokkos
    commit. After the tag, the executables named in CLAUDE.md should be the core-v0.3
    builds (outbox to orch).
15. Restart headers carry 36 never-set bytes (`Mesh::mesh_indcs`); every byte regression
    masks them. Initialising them changes existing restart files.
16. Run-id clocks differ: the verify suite names runs in local time (PST), runreg and
    run_registered in UTC.
17. The verify figure of the dust collapse shows one point at t = 25 M where the lapse
    differs from the earlier run by about 1e-5 (end of the record); the judge compares
    only before the first horizon, so it is not explained.
18. Not exercised by any test: scalar-field outflow and reflecting boundaries, any new
    capability on refined meshes beyond one smoke run each, adaptive refinement, MPI.
19. Docs outside core's OWNERSHIP were changed by the merged branches (`docs/FORMATS.md`,
    `docs/RNG.md`, `docs/COLLISIONS.md`); the audit reports them (outbox to orch).
20. Four versions of `analysis/id/test2_numbers.json` above 1 MB remain in the history of
    core/id-extrinsic (now merged); the tip holds the gzip copy only.
