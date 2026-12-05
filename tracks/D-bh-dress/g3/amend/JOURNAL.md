# JOURNAL of package g3/amend (Track D): the lead's own check of the G3 scope review before the amendment

Owner D-bh-dress, lead of batch 35 (2026-11-27 evening). Purpose: decision 0048 item 4 and the review
`g3/scope_review/SCOPE_REVIEW.md` (verdict: do not queue the production set as written). The lead checks
the three blocking findings B1-B3 with numbers of its own, from the artefacts (decks, run outputs), with
code written here and not the reviewer's tools, and then amends `scope/SCOPE_G3.md` by dated amendments.

## Entry 1 (2026-11-27 18:03 PST, committed in c4079e991 before any run of this package): predictions and what refutes them

Tool: `tools/check_review.py` (one registered processor run, one core; `athena -m` of the processor build
of core-v0.8 for the mesh structure, then readers of registered outputs; one figure `check_review.png`).

C1 (B1, block counts, my own derivation). AthenaK refines by the 2:1 rule with every level at least one
block of its own size beyond the next finer region, aligned to the blocks of the coarser level. With blocks
of 24 cells and the ES-FL boxes (root 96 cells over +-768 M, `refined_region5` level 7 over +-1.5 M) every
level is 4 blocks wide and the inner 2^3 are refined: 7 x 56 + 64 = 456 blocks (G-8). A level 8 over +-5.9 M
makes level 8 8 blocks wide (+-6 M), and each coarser level must then be 8 blocks wide up to level 1:
7 x 448 + 512 = 3648 (G-16 as written). Level 8 over +-1.4 M (FL16's form) stays inside level 7: 456 - 8 + 64
= 512, level 8 over +-3 M. Blocks of 12 with level 8 over +-5.9 M (G-16b): the cascade stops at level 6:
4096 + 1216 + 296 + 5 x 448 + 448 = 8296. The uniform family (same physical boxes, cell size 2/3 and 1/2 of
G-8 everywhere): root 144 cells with blocks of 36 (G-12u) and root 192 with blocks of 48 (G-16u), each
456 blocks with G-8's level extents, finest dx 1/12 and 1/16 M, finest level +-6 M; root 144 with blocks
of 18: 3648 blocks with G-8's extents. Refuted if `athena -m` gives any other count or extent.
C2 (B1, the smoke rule). The finder at t = 0 (first record of the summaries): FK (M/8) 0.99152, FL16 (M/16)
0.99981 [both read at 18:01 PST, before entry 1 was committed, from the summaries of D-20261123-022725-a553496 and D-20261124-172745-72472ed];
the data's horizon is that of Schwarzschild of M = 1, so the offsets are -8.5e-3 and -1.9e-4, and the rule
"within 3e-4 of ES-F's 0.9915" rejects every finer deck. Refuted if a finer deck could land within 3e-4 of
0.9915 while converging toward 1, i.e. if FL16's t = 0 mass were within 3e-4 of 0.9915.
C3 (B2, the borrowed clock). In FK's snapshot at 200 M, dust particles binned by label R0 (1 M bins): the
spread (5-95 per cent) of their own proper times exceeds 2 M in the bins inside R0 = 30 M, and the median
of a bin differs from the proper time of the nearest surviving tracer label by more than 5 M in at least
one bin with 400 particles. Refuted if the spreads are below 0.5 M and the differences below 1 M in every
bin: then the tracer clock is harmless and B2's first point is wrong.
C4 (B3, power of G3-G3 as written). My own Monte Carlo (not tools/g3g3_power.py): finder samples every
0.5 M, noise per member of sd 3.9e-4 with correlation 0.83 between members (the reviewer's numbers from G2,
checked in C5), white and with a correlation time of 10 M; a converging signal e_h = C h^p with the M/8 -
M/16 difference A after 100 M; the anchor a single sample at 20 M. Prediction: at A = 5.8e-4 and p = 2 the
criterion as written ("env(D_8,12) > env(D_12,16) in every 50 M window, ratio in [1.5, 8]") passes with
probability below 0.3; the amended form (means over 100-400 M, anchor the mean over 20-40 M, a ratio whose
90 per cent interval lies in [1.2, 8]) has power above 0.5 at A = 1.2e-3. Refuted if the written form passes
with more than 0.5 at A = 5.8e-4.
C5 (the noise numbers themselves). High-pass residuals (minus a 20 M running median) of M_AH of FK (M/8, N)
and FL16 (M/16, N, same particle data) from 50 to 295 M: sd of each in [1e-5, 6e-4] and a correlation
between the two above 0.3. Not a criterion of the review; it says whether C4's inputs are in the right
range. Refuted if the correlation is below 0.3 (then the members' noise does not cancel in differences and
C4 is optimistic).
C6 (cost, an estimate and not a measurement). Two brackets for G-8's mesh cost to 400 M: 1.71 (the
reviewer's, from ES-FL and FN4) and 2.54 (mine: FK 2.70 minus one particle part of 0.163 from the matched
pair FK/FN4, EVIDENCE.md lines 59-61). The cost of a deck is G-8's mesh cost times its cells (lower) or
cells with ghost zones (upper) over G-8's, times the step ratio, plus the particle part times the step
ratio. Expected: G-16 as written 25-45 card-hours; G-12u 6-14; G-16u 18-42; G-16b 8-25.

## Entry 2 (2026-11-27 18:06 PST, committed in 50e2cb650): outcome of C1-C6 (run D-20261128-020346-c4079e9, figure looked at)

`check_review.json` and `check_review.png` in `scratch/D-bh-dress/D-20261128-020346-c4079e9/`.
- C1 held for every deck I predicted except one: g8 456, g16c 3648 (finest +-6 M), g16r 512 (+-3 M), g16b
  8296 (+-6 M), g12u 456 (dx 1/12, +-6 M), g16u 456 (dx 1/16, +-6 M), g12c 2176 (dx 1/12, +-4 M, the
  reviewer's G-12) [VERIFIED by athena -m]. FAILED prediction: g12s (root 144, blocks of 18) gives 2472
  blocks with the finest level over +-3 M, not 3648 over +-6 M: level 7 over +-1.5 M is aligned to level-6
  blocks of 3 M, so it covers +-3 M; I carried G-8's +-6 M over without the alignment. Not a candidate.
- C2 held: t = 0 masses FK 0.9915207, ES-FL 0.9915211, EG8 (polished) 0.9915147, FL16 0.9998147; offsets
  from 1 of -8.48e-3 (M/8) and -1.85e-4 (M/16). The written smoke rule rejects any M/16 deck.
- C3 held in its second part and in part in its first: FK at 200 M has dust only from R0 = 24 M out (inner
  labels swallowed); the 5-95 per cent spread of the particles' own proper times is 6.2 M (R0 25-26 M), 2.4 M
  (26-27 M) and 0.4-1.1 M at 27-30 M, so ">2 M in every bin inside 30 M" FAILED for 27-30 M; the
  nearest-tracer-label clock is off from the bin median by up to 12.5 M (R0 24-25 M, nearest label 28 M) and
  by 0.5-2 M across 27-52 M. The reviewer's "up to 15.4 M" is at other snapshots; same size.
- C4 held: the written G3-G3 passes a converging signal of A = 5.8e-4 with 0.14 (p = 2, white noise), 0.12
  (p = 2, 10 M correlation time), 0.10 and 0.09 (p = 1); the reviewer's 0.11-0.15 and 0.08-0.10 are
  reproduced by an independent model. The amended form has power 0.62 at A = 5.8e-4 and 0.997 at 1.2e-3 in
  white noise, but NONE (0.0 at 1.2e-3, 0.41 at 2.4e-3) with a 10 M correlation time: the anchor's noise
  (mean over 20-40 M) then dominates. The power of any G3-G3 form depends on the noise's correlation time,
  which must be measured before the criterion is fixed (amendment A3).
- C5: the high-pass residuals of M_AH (20 M running median removed) of FK and FL16 have sd 1.02e-3 and
  1.01e-3 with correlation 0.997; the high-pass sd of their difference is 2.24e-4, the model of C4 gives
  3.9e-4 x sqrt(2 x 0.17) = 2.27e-4. Prediction held. FL16 - FK is -1.1e-3 to -2.0e-3 over 50-295 M (panel d;
  FK starts the finder at 1.6 M, FL16 at 0.8 M; both unpolished), mean over 250-295 M -1.37e-3: the size of
  the reviewer's e_8 - e_16 = +1.48e-3 (B3).
- C6 (estimates): G-8 1.9-3.0 card-hours to 400 M; G-16 as written 25-37; G-12u 8.8-10.4; G-16u 26-27;
  G-16b 7.7-21; FL16's form 3.5-5.8 (+-3 M only). The particle part from the matched pair FK/FN4 is 0.163
  card-hours per N to 400 M (EVIDENCE.md: FK 2.70, FN4 3.19), not the reviewer's 0.37 (ES-FL at 500 M scaled
  against FN4): G-8-16N then costs 2.70 + 15 x 0.163 = 5.2 card-hours (reviewer 7.6, scope 5.5).

## Entry 3 (2026-11-27 18:06 PST, committed in 50e2cb650 before the runs): predictions for the smoke test of G-8 and the card timing runs of G-12u and G-16u

Decks `decks/g3g8*.athinput`, `g3g12u*`, `g3g16u*` (tools/make_g3_decks.py; diff against EG8: tlim 400 M,
initial_radius_0 1.6 with ah_exc_max_growth 4 (FK's guard radius 6.4 M), z4c slices every 5 M; G-12u root 144
and blocks of 36, G-16u root 192 and blocks of 48).
S-G8 (processors, `.work/build_cpu_v08/src/athena`, two cycles, one core): the input starts; the parameter
dump holds initial_radius_0 = 1.6, ah_exc_max_growth = 4, polish_iterations_0 = 100, diagnostics = true; the
status file has the search at t = 0 found; its mass equals EG8's polished t = 0 mass 0.9915147 within 1e-6
(polishing makes the start radius irrelevant). Refuted, and G-8 not queued, if the input fails, the search
is not found, or the mass differs by more than 1e-5.
T-12u, T-16u (cards, scouting, 2 M each, one job each, cap 0.3 card-hours each; they replace a processor smoke
test, which would take hours for these decks): the run starts and fits one card; the finder is found at t = 0
with masses 0.9990 +- 0.0007 (G-12u: offset -8.5e-3 (2/3)^5.5 from the M/8 and M/16 offsets) and 0.99981 +-
1e-4 (G-16u: FL16's resolution at the puncture); the measured wall seconds per M of evolution over G-8's (read
from EG8's segment logs) in [2.7, 6.6] for G-12u and [7.5, 21] for G-16u (C6's bounds widened by 30 per cent).
Refuted if a run does not fit a card, the search is not found, a mass falls outside its band, or a cost ratio
leaves its band; a cost above the band ends the full-time mesh leg as designed (amendment A1 then restricts it
in time).

## Entry 4 (2026-11-27 18:09 PST, committed in acee85249 before any amended criterion is read): predictions for SCOPE_G3 amendments A1-A4

- P-A1 (family): G-12u's and G-16u's timing runs fit one card; t = 0 masses as entry 3; T-16u's cost puts
  G-16u to 400 M at 18-30 card-hours, so t_16 lies in [270, 400] M [JUDGEMENT]. Refuted if t_16 < 200 M.
- P-A2 (Claim D): on G2's snapshots FN4's |median dtau| per read cell lies in [0.05, 1.0] M (the tracers' lead
  at R0 = 28 M is 0.55 M at 4N, VERIFIER 4.1), so D1* lands in [0.1, 2] M; D2 holds from M/8 to M/16 in at least
  four of five R cells (the lead fell from 0.78 to 0.40 M in G2). Refuted if FN4's medians exceed 2 M (the
  statistic then measures something other than the lead) or D2 fails in two cells or more.
- P-A3 (G3-G2): after the vacuum offset, e-bar_8 - e-bar_16 in [+2e-4, +8e-4] (the lead's part, review B3: about
  3e-4, plus the unpolished rule's 6e-5) and the three members ordered in at least four windows. Refuted if
  the offset-corrected difference changes sign between windows after 100 M.
- P-A3 (G3-G3 power): the phase-randomised surrogates of FK - FL16 noise give a power below 0.8 at 1.2e-3 (the
  difference has visible structure on 10-20 M scales in check_review.png panel d), so G3-G3 becomes a
  reported ratio. Refuted if the power is at least 0.8.
- P-A4 (S1): G-8-16N's measured cost within [4.5, 8] card-hours to 400 M.

## Entry 5 (2026-11-27 18:27 PST): outcome of S-G8 (run D-20261128-020622-50e2cb6, processors, one core, 1047 s)

HELD. The input starts; the parameters held by the restart file of cycle 0 are tlim 400, initial_radius_0 1.6,
ah_exc_max_growth 4.0, polish_iterations_0 100, diagnostics true; MeshBlock-cycles 912 = 456 x 2 (the count of
`athena -m`); the status file has the search at t = 0 found after 136 flow iterations (EG8's S1: 126 from
0.8 M), area mass 0.991514686070498, EG8's polished t = 0 mass 0.9915146860705 (difference about 1e-15,
prediction: within 1e-6). Two cycles, exit 0. No figure: the test checks integers, flags and one mass.
Core's message restart-parameters-and-finder-check item 3: no G3 deck sets `deposit_comp_c` or
`deposit_fine_shape` (grep of decks/*.athinput), so the candidate's deposit fixes do not touch these runs.
G-8 is queued next (priority 2, production, chain, cap 3.5 card-hours).

## Entry 6 (2026-11-27 23:40 PST, lead of batch 40, before the timing reader is run): what was seen, the reader

Seen before this entry (to close run D-20261128-055309-41ea07a): `batch.list.status` gives rc 0 for t12u and
rc 134 for t16u; sacct of job 5610 COMPLETED; t16u's log ends with "Kokkos ERROR: Cuda memory space failed to
allocate 10.74 GiB (label="dg")" after 456 blocks were set up (peak 76223 MiB); t12u's log, its peak (69043 MiB)
and the first line of its status file (found, mass 0.99975). The run was closed with `nrpic-run finish`
(status failed, exit 134 of the second member). Reader `tools/timing_read.py` (one registered processor run):
G-8's seconds per M from EG8's long segments, T-12u's from its log, the memory of the three decks with a line
through the two measured peaks, the cost to 400 M by A1's rule (seconds per M x 400 M x 1.15), and the checks
of entry 3 and P-A1 as written; one figure `timing_read.png`. What the reader cannot change is already plain:
T-16u does not fit one card, so entry 3's "fits a card" and P-A1 are refuted for G-16u before the reader runs.

## Entry 7 (2026-11-27 23:44 PST, lead of batch 40): outcome of T-12u and T-16u (run D-20261128-055309-41ea07a; reader runs D-20261128-074025-07d95a4, which found no G-8 segment through a parse defect, and D-20261128-074128-24b2565 after the fix; figure `timing_read.png` looked at)

Outputs: `scratch/D-bh-dress/D-20261128-074128-24b2565/timing_read.json`, `timing_read.png`.

T-12u (G-12u, root 144, blocks of 36):
- HELD: fits one card (peak 69043 MiB of 81920, 84 per cent); 456 blocks in eight physical levels (the `athena
  -m` count); the search at t = 0 found after 139 flow iterations; wall seconds per M 73.8 (2 M after a start-up
  of 12 s) against G-8's 19.4 (EG8's long segments, cpu seconds minus start-up over the span), ratio 3.81, band
  [2.7, 6.6]; A1's rule -1e-4 <= 1 - M_0 <= 8.5e-3 holds (1 - M_0 = 2.5e-4).
- FAILED: the mass band 0.9990 +- 0.0007 of entry 3. M_0 = 0.99975, 5e-5 above the band. The t = 0 offsets
  8.5e-3 (M/8), 2.5e-4 (M/12), 1.85e-4 (M/16 at the puncture, FL16) follow no power of h; my (2/3)^5.5 scaling
  was wrong. [JUDGEMENT: at t = 0 the horizon's coordinate radius is 0.5 M, four cells of M/8; the M/8 offset is
  a few-cell effect that has gone at M/12.] One search of the 2 M (t = 0.667 M) was not found (mean expansion
  above hmean_tol), as EG8's at t = 1.0 M.
T-16u (G-16u, root 192, blocks of 48): REFUTED, it does not fit one card. After the 456 blocks were set up,
  Kokkos failed to allocate 10.74 GiB (label "dg") with 76223 MiB in use; exit 134 at 3 s. The line through the
  two measured peaks (6.2 GiB fixed plus 1696 bytes per cell over the 456 blocks with ghost zones) gives 132.6 GiB
  for G-16u, 1.66 cards. The largest block of this family that fits one card at 97 per cent is 38 cells (M/12.7).
  [JUDGEMENT: 10.74 GiB is 18 doubles per cell of 456 blocks of 56^3, the metric derivatives that `metric_drvts =
  interpolant` keeps; dropping them alone would leave about 122 GiB.]
P-A1 REFUTED: G-16u's timing run does not fit; t_16 is not defined on one card. By A1, the full mesh leg as
  designed ends, and the orchestrator rules before G-16u is queued.

Cost of the mesh leg to 400 M by A1's rule (measured seconds per M x 400 M x 1.15): G-8 2.48 card-hours (q0100,
in Slurm), G-12u 9.43 (cap 11), G-16u 25.9 if it ran at one card's speed (cells x steps over G-8, times G-12u's
measured efficiency 0.98; on two cards the communication is not measured and adds to it). With G-16u at 400 M
the G3 total is about 51 card-hours (G-8 2.5, G-12u 9.4, G-16u 25.9, particle leg 3.2 + 5.2, gauge leg 2.7, EG8
1.5, timing 0.05), inside the 60; A1's cap of 20 card-hours for G-16u would stop it at about 309 M. The
obstacle is memory, not card-hours: no executable runs G-16u on this machine (one card per job; no card build on
two ranks is published). What is lost if the leg stays on one card: the M/16 member, and with it the third mesh
member that A3's G3-G2 order and G3-G3 ratio need; G-8 and G-12u alone give one difference and no order.

## Entry 8 (2026-11-28 08:03 PST, lead of batch 41, before the runs it predicts): ruling 0051 item 3; predictions for the M/6 checks, the build identity and the read of G-8

Ruling (coord/DECISIONS/0051 item 3): no run on two cards; the mesh leg is G-8 and G-12u and, if it qualifies,
a coarser uniform member G-6u (its timing run finds the horizon at t = 0 and a null test at M/6 stays within
the bound of criterion N); three members then give an order, otherwise the difference of the two finer members
is quoted with no order and FL16 (refined M/16, G2) stands beside them. Decks of A6 (tools/make_g3_decks.py,
function write_m6): g3g6u (root 72, blocks of 18; G-8's deck otherwise), g3g6u_t2 (tlim 2 M), n6es and n6v
(g2long's ES-1L and V-1L at root 72, blocks of 18, tlim 300 M, polished finder with diagnostics). The existing
decks are unchanged (git diff empty).

Seen before this entry: chain status DONE of q0100 (job 5691 COMPLETED, 400 M), sacct of its ten jobs (seven
PREEMPTED, three COMPLETED), and the last three lines of g3g8.horizon_status_0.txt and two of the summary (found;
area mass 1.4918 and smallest radius 4.528 M at 399.5 M). Nothing else of G-8's outputs. The radius at 399.5 M is
therefore not a prediction below.

Processor checks (tools/m6_smoke.py, one registered run, four cores, release core-v0.9 processor build):
- K1 (athena -m): g3g6u, n6es and n6v each 456 blocks in eight physical levels, finest dx 1/6 M over +-6 M (the
  uniform family's structure with blocks of 18; check_review's C1 rule). Refuted if any count or extent differs.
- K2 (two cycles each): every input starts, exit 0, 456 MeshBlocks. The search at t = 0 [JUDGEMENT; the horizon
  of the data is at coordinate radius 0.5 M, three cells of M/6]: found in g3g6u with area mass M_0 in
  [0.95, 0.9915] (further from 1 than G-8's 0.99151, since the offset falls with h: 8.5e-3 at M/8, 2.5e-4 at M/12);
  n6es and n6v found with masses equal to each other within 1e-6 (same puncture, the vacuum bubble out to 36 M).
  Refuted if a search at t = 0 is not found or a mass leaves its band. A not-found search at t = 0 on processors
  means the card timing run will not qualify G-6u either (processor and card finder agree to 2.2e-16 with
  polishing, finder_stop.md): G-6u is then not run, and the leg is the two finer members with no order.
- K3 (build identity): g3g8.athinput for two cycles with core-v0.9 gives every output of S-G8 (core-v0.8, run
  D-20261128-020622-50e2cb6, same command) byte for byte, the restart files included; at most the parameter
  block differs, if v0.9 records options with defaults. Reason: the deck sets neither deposit_comp_c (default
  0.0, athenak/src/particles/nrpic.cpp:99) nor deposit_fine_shape, and the three changes of v0.9 without an
  option act only with those or on a restart. Refuted if any output differs after its parameter block. If K3
  holds, the mesh family is one build in effect: G-8 (v0.8) beside G-12u and G-6u (v0.9). If K3 fails, G-12u and
  G-6u run on core-v0.8, the build of G-8 (one build per family).

Read of G-8 (run D-20261128-062142-c5666c4; reader tools/g8_read.py, one registered processor run, one figure):
- G3-G1 (scope section 4, fixed): every counted bin (10 M of tau_rem with at least 20 dust removals, tau_rem from
  50 M to the end) within +-0.5 per cent. Refuted if any bin lies outside.
- P-G1 (scope section 9): bins in [+0.05, +0.30] per cent before the lead correction, [-0.10, +0.25] after it.
- Sharper, from FK (the same deck without polishing: bins in [+0.162, +0.249] per cent, g2long entry 19) and EG8
  (polished, 0.18-0.25 per cent to 260 M, decision 0051 item 3): every bin in [+0.12, +0.30] per cent before the
  lead correction. Refuted if a bin lies below +0.10 or above +0.35 per cent.
- Lead carried as a bias (scope section 6): Delta tau_lead(R0) at M/8, N from the verifier's tracers (VERIFIER
  section 4.1: below 0.01, 0.17, 0.78 M at R0 = 10, 20, 28 M), linear between those points and two brackets
  beyond 28 M (held at 0.78 M; extrapolated with the 20-28 M slope). The shift of the bin medians from the lead
  correction, after tau_rem = 100 M, in [2e-4, 1.2e-3] (the verifier's 6e-4 at R0 = 28 M) for the held bracket.
  Not a criterion: the lead is measured per particle by A2's reader on G2's snapshots, which is not yet run.
- Excision (A1, section 2 flag rule): no dust removal by reason 2 after the first 2 M of a segment.
- Finder: at least 99 per cent of the searches after 2 M found (EG8's E4); G-8 minus FK at common search times
  20-399.5 M with median in [2e-5, 1.2e-4] (EG8's E3: polished minus unpolished).
- Slope s_8(a) = d ln M_AH / d ln a in windows of 0.1 in ln a from tau = 50 M (A4 S3) within 0.03 of s_LTB in every
  window. Information only: G3-G5 is read at the finest member.
- Cost: the sum of the elapsed times of the ten jobs in [1.9, 3.0] card-hours (entry 7: 2.48).
Claim D is not read from G-8: D1* is not yet fixed (A2).

## Entry 9 (2026-11-28 08:08 PST, lead of batch 41): outcome of the read of G-8 (run D-20261128-062142-c5666c4 closed by nrpic-run finish, 242 files, card-hours 2.1986 by sacct; reader D-20261128-160553-b500509 after D-20261128-160544-089d6f8 failed at a syntax error of the reader; figure g8_read.png looked at)

Outputs: `scratch/D-bh-dress/D-20261128-160553-b500509/g8_read.json`, `g8_read.png`. 119584 dust removals read
(R0 from 3.29 to 31.55 M, tau_rem to 492.3 M); the filtered summary dropped no row (every search after 2 M found).
- G3-G1 HELD: 45 counted bins from tau_rem = 50 M to the end, medians +0.172 to +0.254 per cent (limit +-0.5).
- P-G1 HELD: raw in [+0.05, +0.30] per cent; with the lead correction +0.115 to +0.241 per cent (held bracket) and
  +0.100 to +0.241 (extrapolated), inside [-0.10, +0.25].
- Entry 8's sharper band [+0.12, +0.30] per cent HELD (no bin below +0.10 or above +0.35).
- Lead bias: FAILED as predicted in size. The shift of the bin medians after 100 M is 1.05e-4 to 6.3e-4 (mean
  4.6e-4, held bracket; 1.05e-4 to 7.4e-4 extrapolated), not inside [2e-4, 1.2e-3]: the bins just after 100 M
  hold shells of R0 near 20 M whose lead is 0.17 M, which I did not weigh. The corrected medians fall with time
  (about +0.23 per cent at 50-130 M to +0.12-0.16 per cent after 300 M, panel b), the raw ones less (+0.24 to +0.20):
  the lead correction grows with R0 as the lead does. Not a criterion; A2's per-particle lead replaces the
  verifier's three tracer values when it runs.
- Excision HELD: all 119848 dust removals by reason 3 (FK: the same count to 399.5 M, g2long entry 19); no reason 2;
  smallest horizon radius 4.528 M and mass 1.4918 at 399.5 M (seen before entry 8, not a prediction).
- Finder HELD: 795 of 795 searches after 2 M found; t = 0 mass 0.99151469 (S-G8's 0.991514686, entry 5).
  G-8 minus FK: median 1.09e-4 in [2e-5, 1.2e-4] as written, BUT not constant (panel d): it rises nearly linearly
  from 6.5e-5 at 20 M to 1.6e-4 at 400 M and leaves the band after about 220 M, with a dip to -7e-5 at 38-50 M
  (its cause not read: a step of either finder; G-8's searches there are all found). Not predicted: the gap between the polished
  and the unpolished rule grows with the hole [JUDGEMENT: with the area, as the mass rule's stopping tolerance is
  relative]. Every G3 member uses the polished finder, so it does not enter member differences; it does enter
  any comparison with G2's unpolished FK, FN4, FNQ and FL16 (FL16's cross-check of A6 carries it).
- Slope (information): eight windows of 0.1 in ln a from tau = 50 M, |s_8 - s_LTB| at most 0.0027 (limit 0.03).
- Cost HELD: 2.21 card-hours from the segment logs, 2.20 by sacct, in [1.9, 3.0]; seven of ten jobs preempted.
Summary: at M/8 the code reproduces the exact LTB growth law to +0.17 to +0.25 per cent in every bin from 50 to
492 M of the swallowed dust's proper time, +0.10 to +0.24 per cent once the shells' lead is carried; the growth's
logarithmic slope agrees to 3e-3. One member: no mesh statement. Claim D not read (D1* not fixed).

## Entry 10 (2026-11-28 08:09 PST, lead of batch 41, before any of these runs is queued): predictions for the card runs of A6

Entries, all priority 2 (scope A6; queue ids in HANDOFF): T-6u (batch, one job, `decks/timing6.list`, cap 0.2),
N6-ES and N6-V (chains, caps 1.2 each), G-12u (chain, cap 11). Build: release core-v0.9 if K3 of entry 8 holds,
core-v0.8 otherwise (A6, builds).
- T-6u (Q1 of A6): starts and fits one card, peak memory in [12, 26] GiB (trap 33's line: 6.1 GiB plus 1696 bytes
  per cell over 456 blocks of 26^3 with ghost zones gives 18.8 GiB); 456 blocks; the search at t = 0 found, with the
  mass of the processor smoke test K2 within 1e-6 (the polished finder agrees between card and processors to
  2.2e-16, finder_stop.md); wall seconds per M of evolution in [6, 14] [JUDGEMENT: 0.32 of G-8's cells x steps on
  its mesh part of 17.9 s per M, blocks of 18 less efficient than 24 by up to 1.6, plus 1.1 s per M of particles], so
  G-6u to 400 M by A1's rule (x 1.15) in [0.8, 1.8] card-hours. Refuted if the search is not found (Q1 fails), the
  mass differs from K2's by more than 1e-6, or the seconds per M leave the band.
- N6-ES, N6-V (Q2 of A6): both reach 300 M, no guard file, exit 0; at least 99 per cent of the searches after 2 M
  found in each; t = 0 masses equal within 1e-6; max over common search times 100-300 M of |D_ES - D_V| in [3e-5,
  1.5e-4] [JUDGEMENT: G2's tight re-search at M/8 gave at most 7.3e-5, fp_analyse run D-20261124-172508-c847ee4; the
  production finder's floor was 2.28e-4 at M/8 and 1.99e-4 at M/16; M/6 resolves the vacuum hole with fewer cells,
  which moves both members alike]. Q2 holds (A6) if the maximum is at most 2.0e-4; refuted (and G-6u not run) above.
  Cost each in [0.4, 1.0] card-hours.
- G-12u: reaches 400 M inside its cap of 11 card-hours (measured rate 73.8 s per M: 8.2, 9.4 with A1's 15 per cent);
  every dust removal by reason 3; at least 99 per cent of the searches found; G3-G1 holds with raw bin medians in
  [+0.05, +0.25] per cent; the window means e-bar_12 below e-bar_8 in at least four of the six 50 M windows after
  100 M [JUDGEMENT: the lead falls with h, 0.78 M at M/8 to 0.53 M predicted at M/12]. Refuted for the direction if
  e-bar_12 exceeds e-bar_8 by three standard errors in any window after 100 M. No G-12u output is read for a
  criterion before the processor work of A5 is committed (A6).

## Entry 11 (2026-11-28 08:21 PST, lead of batch 41): the search at t = 0 at M/6 is not found; predictions for the smoke tests of the particle and gauge legs

Seen in the M/6 smoke tests of run D-20261128-160418-b618bff while it runs (the run is closed and its json read
in entry 12): the search at t = 0 is NOT found in any of the three M/6 decks. g3g6u (start 1.6 M): reason 6 (flow
iteration limit 400 reached without convergence of the mass), area mass 1.00533, mean radius 0.607 M, smallest
0.598 M. n6es and n6v (start 0.8 M): identical rows, reason 6, area mass 1.00092, mean radius 0.617 M. At M/8 the same
finder on the same data stops found after 136 iterations at 0.991515 (S-G8, entry 5). K2's prediction "found" is
REFUTED for all three; its "n6es and n6v equal" holds (identical rows). By entry 8 and A6, Q1 fails on processors:
the finder at M/6 cannot settle on the horizon of the data (coordinate radius 0.5 M, three cells), as M/4 lay outside
the convergent regime at G2. Consequence by A6: G-6u is not run; the null pair at M/6 is not queued (Q2 no longer
decides anything); the mesh error is the envelope of |e-bar_8 - e-bar_12| with no order, FL16 beside it. The card
timing run T-6u, the ruling's literal test, is queued once (one job, cap 0.2) so that the card's own search at
t = 0 is on record [JUDGEMENT: the same finder on a metric that differs at round-off will not converge either].
Not done: a retest with more flow iterations or another start radius at M/6; a setting chosen after seeing the
failure would not be the qualifying test the ruling names.

Next step the amended scope allows (A6 order 4-5): the particle leg G-8-4N and the gauge leg G-8-e1 (decks
`g3g84n`, `g3g8e1` from tools/make_g3_decks.py, function write_legs; the existing decks unchanged). Smoke tests
(tools/legs_smoke.py, one registered run, two cores, core-v0.9 processor build, two cycles each):
- S-4N: exit 0, 456 MeshBlocks, 3402632 particles read; the search at t = 0 found with area mass within 1e-9 of
  G-8's 0.991514686 (the metric data are the same table, `esf.tab` identical byte for byte; the particles do not
  enter the slice at t = 0); peak resident memory below 40 GiB. Refuted if any fails.
- S-e1: exit 0, 456 MeshBlocks, 850724 particles; the search at t = 0 identical to S-G8's row (shift_eta does not act
  before the first step). Refuted if the t = 0 row differs in any printed digit.
Card runs after them (if K3 holds, core-v0.9): G-8-4N to 400 M, cap 4 (FN4 cost 3.19 card-hours to 400 M at
release v0.6, EVIDENCE.md; prediction [2.6, 4.0]); G-8-e1 later (two D chains at most: G-12u and G-8-4N).

## Entry 12 (2026-11-28 08:25 PST, lead of batch 41): outcome of the A6 processor checks (run D-20261128-160418-b618bff, closed by nrpic-run, 88 files; m6_smoke.json read; no figure: integers, flags, masses, checksums)

- K1 HELD: g3g6u, n6es, n6v each 456 blocks (56 on each of levels 0-6, 64 on level 7), finest dx 1/6 M over +-6 M.
- K2: every input starts, exit 0, 456 MeshBlocks; the searches at t = 0 NOT found (entry 11: reason 6 at 400 flow
  iterations; g3g6u area mass 1.005330, n6es = n6v 1.000917). The "found" part is REFUTED; n6es = n6v holds.
- K3 HELD: all 20 compared outputs of the G-8 deck after two cycles with core-v0.9 are byte for byte those of S-G8
  with core-v0.8 (restart files of 2.63 GB, particle restart, slices, histories, finder files, removal record,
  trajectories); not even the parameter block differs. The t = 0 search: found after 136 iterations, area mass
  0.9915146860704984 in both.
Consequences (A6, fixed before): the mesh family, the particle leg and the gauge leg run on release core-v0.9 and
G-8 (v0.8) is one build with them in effect; G-6u does not qualify on processors (Q1); the null pair at M/6 is not
queued; T-6u is queued once as the ruling's literal test (entry 11); G-12u is queued (chain, cap 11).

## Entry 13 (2026-11-28 08:42 PST, lead of batch 41): outcome of the leg smoke tests (run D-20261128-162112-e80048d, closed by nrpic-run; legs_smoke.json read; no figure)

- S-4N: exit 0, 456 MeshBlocks, peak resident memory 31.4 GiB (below 40: held); the search at t = 0 found after 136
  iterations with area mass 0.9915146860704984, equal to G-8's in every digit (held). FAILED in letter: 3402772
  particles read, not 3402632; the difference is the 140 tracers (tags 0-139), which my number from the scope's
  table (dust only) left out [JUDGEMENT from the count; N's 850724 includes them].
- S-e1: exit 0, 456 MeshBlocks, 850724 particles, peak 31.0 GiB; the t = 0 search found with the same iterations,
  area, mass and radii as S-G8. FAILED as written ("identical in every printed digit"): the two expansion columns
  differ in the last two or three printed digits (mean -4.056480452900190e-02 against S-G8's ...370e-02; S-4N's
  ...131e-02), a relative 5e-14 to 7e-13; why shift_eta or the particle file reach them at t = 0 is not read.
  Masses and shapes are equal, which is what the legs compare.
Consequence: G-8-4N is queued (chain, cap 4, production, core-v0.9, priority 2); G-8-e1 waits (two D chains).

## Entry 14 (2026-12-01 04:40 PST, lead of batch 46, before any run named here and before G-12u or G-8-4N is read): state, the gauge leg, the v0.10 identity, the finder's angular grid, the vacuum offsets

Ended since entry 13 (seen: queue state `done`, chain/STATUS DONE of q0111 and q0112, sacct states, the T-6u
batch status file rc=0 and the first three rows of `t6u/g3g6u.horizon_status_0.txt`; nothing else of G-12u or
G-8-4N): q0110 T-6u (run D-20261129-010630-a0fa938, job 5785, 28 s), q0111 G-12u (D-20261129-020450-a57f69b),
q0112 G-8-4N (D-20261129-053913-b1e0fcb, job 5815 and its chain). T-6u's search at t = 0: NOT found, reason 6,
area mass 1.005330305 (entry 11's prediction "not found, as K2" holds; entry 10's "found" is refuted; Q1 of A6
fails on the card too). G-6u is not run and the null pair at M/6 is not queued (A6). Outcome of T-6u's other
items in entry 15.

Rule of decision 0057 item 3 (finder's angular grid). Every G3 deck states the grid explicitly: `<fastflow>
ntheta = 16, lmax = 8` (lines 137-138 of g3g8, g3g12u, g3g84n, g3g8e1, g3g6u(_t2), g3g16u(_t2)); n6es and n6v
the same [VERIFIED by grep]. Every horizon mass of G3 is read on that grid ("A16") unless a probe says otherwise.

Note on A6's rule "no output of G-12u is read for a criterion before the processor work of A5 is committed"
(written now, before the read; also as a dated note under A6 in SCOPE_G3): which reading needs which work.
- G3-G1 (accuracy, per member, fixed in section 4) and G3-G5 (slope at the finest member, A4 S3) need none of
  it: read this session.
- The mesh error |e-bar_8 - e-bar_12| (A6 without G-6u: no order, no criterion) needs A3's vacuum offsets:
  produced this session by polished probes (below) BEFORE the read, and quoted beside the raw difference.
- G3-G3 lapses without G-6u (A6 defines it by D_6,8 / D_8,12): D_8,12 is reported as measured; the power
  computation of A3 decides nothing for this ladder and is not run.
- G3-L1, the per-particle lead and Claim D (D1*, D2) need A2's reader on G2's snapshots, which is not run: none of
  them is read from G-12u or G-8-4N this session; the lead is carried only as G-8's bias brackets (M/8, N values
  of VERIFIER 4.1), an upper bracket for M/12 and 4N.
- G3-G4 needs 16N: the N - 4N difference is measured, not judged.

### Card entry: G-8-e1 (gauge leg; deck g3g8e1, smoke test S-e1 held in entry 13; chain, cap 3.5, production,
release core-v0.10 card build, priority 2)
- Reaches 400 M within the cap; cost in [1.9, 3.0] card-hours (G-8: 2.20).
- Every dust removal by reason 3 (no reason 2 after the first 2 M of a segment); no reason 5 (core-v0.10's removal
  of a particle without a finite Lorentz factor) and no `badmetric.txt`; no guard stop.
- At least 99 per cent of the searches after 2 M found; the search at t = 0 found with G-8's mass 0.9915146861.
- G3-E1 (A4 S6, the bin-median half): the 50 M window means of e_h (tau_rem from 50 M) within 3e-4 of G-8's in every
  window [JUDGEMENT: |difference| at most 1.5e-4: shift damping changes the coordinates, not the slicing; the
  scatter between two card runs of one deck is of the order of the N - 4N difference]. Refuted if any window
  differs by more than 3e-4. The lead half of G3-E1 waits for A2's reader.

### K4 (build identity of core-v0.10 on the G-8 deck; tools/k4_v10.py, one core, ~20 min)
The G-8 deck for two cycles with `.work/build_cpu_v10/src/athena` gives all 20 outputs of S-G8 (core-v0.8, run
D-20261128-020622-50e2cb6; identical to core-v0.9 by K3, entry 12) byte for byte, restart files included.
Reason: the deck has no `deposit_adaptive`, no particle without a finite Lorentz factor at t = 0-2 cycles, and
finite sources; tracks/core/CHANGELOG.md core-v0.10 "runs that keep the bytes of core-v0.9". Refuted if any output
differs after its parameter block; then G-8-e1 (queued on v0.10 now, before K4 ends) carries a build difference
and is stated so.

### Probes (tools/polish_probe.py; the v0.10 threaded processor build; each restart file continued one cycle,
the release finder with polishing and diagnostics, grids A16 = 16/8, A32 = 32/16, A48 = 48/24)
Set P-grid (0057 item 3): G-8 at 400 M (g3g8.00025.rst; A16, A32) and G-12u at 400 M (g3g12u.00026.rst; A16, A32,
A48). Set P-vac (A3's offsets, A4 S2's reproduction): V-1L4, V-1L, V-1L16 at 200 M (v1l4.00004, v1l.00005,
v1l16.00006; A16). Known before (FP, runs D-20261124-130935-fdca920 and -140606-286a302, the tight finder on these
dumps, read now from their probes.json): A16 masses 0.990906907, 1.000993357, 0.999797593; A32 - A16 = +1.80e-4,
+1.85e-4, +1.85e-4 at M/4, M/8, M/16.
- PR1 (reproduction): every probe exits 0 and is found (the old restart files of V-1L4/V-1L/V-1L16 load in v0.10
  [JUDGEMENT]); the A16 probes of G-8 and G-12u agree with the run's own polished masses extrapolated to the probe's
  time (one step after the file) within 5e-6; the vacuum A16 probes agree with FP's tight masses within 1e-6
  (polished vs tight 6.3e-9, finder_stop.md; the step differs between builds at round-off). Refuted if any exceeds
  1e-5. If an old file does not load, the vacuum offsets are FP's tight values (stated so).
- PR2 (grid): (A32 - A16)/M_AH in [+0.5e-4, +3e-4] at G-8 and at G-12u, the two within 5e-5 of each other (the
  angular error is the surface's, not the mesh's) [JUDGEMENT from FP's +1.8e-4 on the vacuum hole]; |A48 - A32|/M_AH
  below a third of |A32 - A16|/M_AH (the grid converges). Refuted if |A32 - A16|/M_AH > 1e-3 (then the grid is as
  large as half of G3-G1's bins and every G3 mass is re-read on A32) or the A48 step is not smaller.

### Read of G-12u and G-8-4N (tools/legs_read.py, written now, one registered processor run, one figure)
Predictions of entry 10 (G-12u) stand: reaches 400 M within 11 card-hours; every dust removal by reason 3; >= 99
per cent found; G3-G1 with raw bin medians in [+0.05, +0.25] per cent; e-bar_12 below e-bar_8 in at least four of
the six 50 M windows after 100 M (refuted for the direction if e-bar_12 exceeds e-bar_8 by three standard errors in
any). Added now:
- Mesh error raw max over windows after 100 M of |e-bar_8 - e-bar_12| in [1e-4, 8e-4] [JUDGEMENT: P-A3's [2e-4, 8e-4]
  for M/8 - M/16 scaled by 2/3 at first order, plus the finder's offsets]; with A3's vacuum offsets subtracted
  (offset read at M_AH/h cells per M, linear in log cells between 4, 8, 16, held beyond 16) the sign the same in at
  least four of six windows.
- Slope (G3-G5 at G-12u): every window within 0.03 of s_LTB (G-8: 0.0027).
- G-8-4N: G3-G1 holds, raw medians in [+0.05, +0.30] per cent; e-bar_4N below e-bar_N in at least four of six
  windows after 100 M (the lead at 4N 0.55 M against 0.78 M, VERIFIER 4.1), difference in [0, 4e-4]; the rms of
  M_AH(N) - M_AH(4N) at common search times in 50 M windows in [1e-5, 3e-4]; cost in [2.6, 4.0] (entry 11).
- FL16 (refined M/16, unpolished, G2) beside them on t_rem <= 190 M: its bins below G-8's [JUDGEMENT], a
  cross-check only.

## Entry 15 (2026-12-01 05:12 PST, lead of batch 46): outcomes of T-6u, K4, the costs, and the first probes

- T-6u (q0110, run D-20261129-010630-a0fa938, job 5785, closed by nrpic-run: 28 files): the search at t = 0 NOT
  found, reason 6 after 400 flow iterations, area mass 1.005330305 (K2 on processors: 1.005330, entry 12). Entry 11's
  prediction (not found) HOLDS; entry 10's "found" (Q1) is REFUTED on the card as on processors: G-6u is not run, the
  null pair at M/6 is not queued (A6). Other items of entry 10: 456 blocks (held); peak card memory 18183 MiB =
  17.8 GiB in [12, 26] (held); 48 cycles to 2 M in 19.7 s of loop time, 9.8 s per M in [6, 14] (held; G-6u would have
  cost about 1.3 card-hours to 400 M). The searches after t = 0 are found (0.667 M: 1.000133; 1.333 M: 0.994491):
  at M/6 the horizon is found once the slice has moved, but not on the data.
- Costs by sacct: G-12u (q0111) 8.547 card-hours over 11 jobs (one preempted) - entry 10's "inside the cap of 11,
  8.2-9.4" HOLDS; G-8-4N (q0112) 2.871 card-hours over 4 jobs - entry 11's [2.6, 4.0] HOLDS; T-6u 0.008. G3 total
  15.15 of 60 card-hours.
- K4 HELD (run D-20261201-124227-ba1334a, `k4_v10.json`): all 20 outputs of the G-8 deck after two cycles with
  core-v0.10 are byte for byte those of S-G8 (core-v0.8), restart files included; the t = 0 search found after 136
  iterations at 0.9915146860704984. So core-v0.8, v0.9 and v0.10 are one build on this deck; G-8-e1 (q0128) runs on
  v0.10 with no build difference to state. (The first submission D-20261201-124101-171bc5d was cut by a 60 s
  timeout I put on the submit call; it is on record as failed and its orphaned process was stopped by its pid.)
- PR1, vacuum (run D-20261201-125406-d4a8a2d, first probe): the core-v0.10 build continues V-1L4's restart file of
  2026-11-23 (exit 0) and the polished A16 search at 200 M gives 0.9909069134, FP's tight value 0.990906907 plus
  6.4e-9 (prediction: within 1e-6) - HELD for this probe.
- PR1, G-8 (run D-20261201-124242-d313a1c): the probe searches the slice of the file itself (status time 400.0, not
  one step later as I wrote), and G-8 has no search of its own at 400 M (its last is 399.5 M). The A16 probe gives
  1.4921610; G-8's own masses step by 1e-4 to 1.7e-3 per 0.5 M near 400 M (399: 1.4912841, 399.5: 1.4917973), so
  "within 5e-6 of the extrapolation" was not a test this file can pass or fail: NOT TESTABLE as written (my error:
  I did not look for the run's search times). G-12u has a search at 400.0 M on the same slice as its file: that
  probe is the reproduction test.
- PR2 at G-8 (400 M): A16 1.4921610, A32 1.4924496: (A32 - A16)/M_AH = +1.93e-4, inside [+0.5e-4, +3e-4] (held so
  far; G-12u and A48 pending).

## Entry 16 (2026-12-01 05:38 PST, lead of batch 46): outcome of the read of G-12u and G-8-4N (reader run D-20261201-133352-d1a0523 after both chains were closed by nrpic-run: G-12u 268 files, 188.7 GB, 8.547 card-hours; G-8-4N 214 files, 62.4 GB, 2.871 card-hours; `legs_read.png` looked at)

Outputs: `scratch/D-bh-dress/D-20261201-133352-d1a0523/legs_read.json`, `legs_read.png`. Vacuum offsets from the polished
A16 probes (run D-20261201-125406-d4a8a2d, all three found, exit 0): M_AH - 1 = -9.093e-3, +9.934e-4, -2.024e-4 at 4, 8,
16 cells per M; each within 7e-9 of FP's tight value (PR1 HELD for the vacuum: 6.4e-9, 6.1e-9, 7e-9).
- G3-G1 HOLDS at G-12u: 45 counted bins from 50 M to 494 M of tau_rem, medians +0.040 to +0.132 per cent (limit 0.5).
  Entry 10's band [+0.05, +0.25] per cent FAILED at its low end (the bins at 50-70 M lie at +0.040 to +0.05).
- G3-G1 HOLDS at G-8-4N: 45 bins, +0.217 to +0.244 per cent; entry 14's band [+0.05, +0.30] HELD.
- Direction of the mesh leg (entry 10): e-bar_12 below e-bar_8 in all 8 windows after 100 M (needed: four of six) -
  HELD; no window with e-bar_12 above e-bar_8. e-bar_8 / e-bar_12 = 2.1 to 3.5 per window.
- Mesh error (A6, no order, no criterion): max over the windows after 100 M of |e-bar_8 - e-bar_12| = 1.69e-3 raw
  (1.09e-3 to 1.69e-3 per window) and 9.9e-4 with A3's vacuum offsets subtracted (5.6e-4 to 9.9e-4); one sign in all
  windows (HELD). Entry 14's band [1e-4, 8e-4] FAILED: the raw difference is twice its top, the corrected one 1.2 times.
  What the difference is, read from panel (c) and G3-G3's form, not a criterion: M_AH(G-8) - M_AH(G-12u) sits at
  1.6-1.9e-3 from 20 to 400 M with no trend (window means 1.80e-3 at 50 M, 1.64e-3 at 350 M), and D_8,12 (growth after
  the 20-40 M mean) averages -2.7e-4 with sd 2.7e-4 over 100-400 M: the mesh difference is an offset of the horizon
  mass fixed in the first 20 M, not a difference of growth. [JUDGEMENT: the finder's and the mesh's error on the
  horizon of a hole resolved by 8 against 12 cells per M; the vacuum offset rule removes about 40 per cent of it.]
- G3-G3 lapses without G-6u (note under A6); D_8,12 = -2.7e-4 +- 2.7e-4 (mean, sd over 100-400 M) reported as measured.
- G3-G5 HOLDS at the finest member G-12u: |s_12 - s_LTB| at most 0.0044 in the eight windows of 0.1 in ln a (bound
  0.03); G-8 0.0027, G-8-4N 0.0008.
- Particle leg (entry 14), REFUTED in direction: e-bar_4N lies ABOVE e-bar_N in 7 of the 8 windows after 100 M, by
  1.8e-4 to 3.2e-4 after 200 M (three windows beyond three standard errors); I had predicted it below (smaller lead at
  4N) by 0 to 4e-4. The rms of M_AH(N) - M_AH(4N) in 50 M windows of t: 1.6e-4 (0-50 M) rising to 6.6e-4 (350-400 M);
  entry 14's band [1e-5, 3e-4] FAILED after 100 M. Its mean drifts to -2e-4 to -4e-4 after 150 M (4N above). Cause not
  named: no run here could tell particle noise of one card run from a systematic of N; G3-G4 needs 16N.
- Lead (carried, not a criterion): G-8's tracer brackets shift the window means by 1.3e-4 to 6.2e-4 after 100 M in
  every member (the same correction, an upper bracket for M/12 and 4N, whose leads were 0.53 and 0.55 M predicted
  against 0.78 M); A2's per-particle reader is not run.
- FL16 beside them (t_rem <= 190 M; unpolished, G2): window means +0.067 to +0.081 per cent at 100-250 M of tau, below
  G-8's as I expected and within 1e-4 of G-12u's; its 24112 removals by reason 2 (excision ended at 4 x its initial
  radius in G2) are counted with the horizon rule, as in G2.
- Excision and finder: every dust removal by reason 3 (G-12u 119680, G-8-4N 478984), none by reasons 2 or 5;
  1194/1194 and 795/795 searches after 2 M found; t = 0 masses 0.99974773 (G-12u) and 0.99151469 (G-8-4N).
- PR1 at G-12u (pgrid run D-20261201-124242-d313a1c): the polished A16 re-search of the 400 M restart file on processors
  gives 1.4906834150 against the card run's own search at 400 M, 1.4906829850: 4.3e-7 (prediction: within 5e-6) - HELD.
Summary: at M/12 the code reproduces the exact LTB growth law to +0.04 to +0.13 per cent in every bin from 50 to
494 M of proper time (M/8: +0.17 to +0.25; 4N at M/8: +0.22 to +0.24), the deviation falls by a factor 2-3.5 from M/8
to M/12, and the logarithmic slope agrees to 4e-3. The mesh error of the growth law at M/12 is at most |e-bar_8 -
e-bar_12| = 1.7e-3 (no order), an offset of the horizon mass set in the first 20 M.

## Entry 17 (2026-12-01 05:41 PST, lead of batch 46): outcome of the grid probes (decision 0057 item 3) - run D-20261201-124242-d313a1c closed by nrpic-run; figure run D-20261201-133715-bd0780f, `probe_fig.png` looked at

One slice per mesh (the restart file at 400 M) re-searched with the release finder (polish 100, diagnostics) on three
grids, processors (v0.10 threaded build), every search found, exit 0:
| member | (16, 8) | (32, 16) | (48, 24) |
|---|---|---|---|
| G-8 (M/8) | 1.4921609692 | 1.4924496011 | 1.4924894471 |
| G-12u (M/12) | 1.4906834150 | 1.4909787320 | 1.4910139520 |
- PR2 HELD: (A32 - A16)/M_AH = +1.934e-4 (G-8) and +1.981e-4 (G-12u), inside [+0.5e-4, +3e-4] and 4.7e-6 apart (bound
  5e-5); (A48 - A32)/M_AH = +2.67e-5 and +2.36e-5, below a third of the first step (the grid converges).
- Consequence: every G3 horizon mass on the deck grid (16, 8) lies 2.20e-4 (G-8) and 2.22e-4 (G-12u) below the (48, 24)
  value, the same at both meshes to 3e-6. The grid offset therefore cancels in the mesh difference e8 - e12 and in every
  member difference; against the exact solution it RAISES each deviation by about 2.2e-4 (G-8 bins +0.19 to +0.27 per
  cent, G-12u +0.06 to +0.15 per cent on the converged grid): G3-G1 holds on the finer grid too [from the table; the
  bins themselves were not re-searched]. Core's numbers on V-1L (outbox 2026-12-01 13:22Z, run core-20261201-125949-0be431b)
  agree in sign and size.
- PR1 at G-12u HELD (entry 16: 4.3e-7). PR1 for the vacuum HELD (6.4e-9, 6.1e-9, 6.8e-9 against FP's tight values).

## Entry 18 (2026-12-02 01:20 PST, lead of batch 60, before the read of G-8-e1): q0128 ended; the reader; predictions added for the comparison with the other two legs

State, seen before writing this (no output of G-8-e1 read): q0128 `done`; chain/STATUS DONE; three segments, jobs 5999
(50:06, to 153.75 M), 6008 (50:07, to 306.31 M), 6017 (31:24, tlim 400 M) by sacct and chain/events.log, so 2.19
card-hours [VERIFIED from sacct elapsed]; run D-20261201-134058-85c7b81 (50 GB) is being closed by `nrpic-run finish`.
Two corrections to entry 14 before the read: (a) the deck's header line says "core-v0.9"; the run used
`.work/build_gpu_v10/src/athena` (manifest `code.exe`, `core_tag` core-v0.10); K4 (entry 15) makes v0.8 = v0.10 on this
deck, so nothing changes, but the header is stale and stays (the deck is an input with a checksum). (b) entry 14's
reason "shift damping changes the coordinates, not the slicing" is not exact: the deck has `lapse_advect = 1.0`, so
the 1+log lapse is advected by the shift and a different shift changes the slicing too. The prediction is kept as
written; only its stated reason was too strong.

Reader: `g3/amend/tools/gauge_read.py` (written now; legs_read.py's `read_member` and `pair` per member, members G-8,
G-8-e1, G-12u, G-8-4N, the same vacuum-offset probes D-20261201-125406-d4a8a2d), one registered processor run, one
figure `gauge_read.png`. Entry 14's predictions stand unchanged (400 M within the cap 3.5; cost in [1.9, 3.0]; every
dust removal by reason 3, none by 2 after the first 2 M of a segment, none by 5, no badmetric.txt, no guard stop;
>= 99 % found after 2 M; t = 0 found at 0.9915146861; G3-E1 bin-median half: |e-bar_8 - e-bar_8e1| <= 3e-4 in every
50 M window of tau_rem from 50 M, expected <= 1.5e-4). Added now, the comparison with the legs measured in entry 16:
- P-E1b: in every window after 100 M the gauge difference |e-bar_8 - e-bar_8e1| is below a third of the mesh difference
  |e-bar_8 - e-bar_12| of the same window (1.1e-3 to 1.7e-3, so below 3.7e-4 to 5.6e-4). Refuted if any window is not.
- P-E1c: the rms of M_AH(G-8) - M_AH(G-8-e1) at common search times in 50 M windows of t lies at or below the particle
  leg's rms (G-8 minus G-8-4N, 1.6e-4 rising to 6.6e-4) in at least six of the eight windows [JUDGEMENT: both contain
  the scatter of one card run against another; the particle leg adds a systematic of N]. Refuted if it lies above in
  three or more.
- P-E1d: the growth difference after the 20-40 M mean (the form of G3-G3, as D_8,12 = -2.7e-4 +- 2.7e-4 in entry 16)
  has |mean| <= 2.7e-4 over 100-400 M. Refuted if larger.
- G3-G1 holds at G-8-e1 (every 10 M bin within +-0.5 %; bins in [+0.15, +0.30] % as G-8's +0.17..+0.25 %).
The lead half of G3-E1 is not read (A2's per-particle reader is not run).

## Entry 19 (2026-12-02 01:24 PST, lead of batch 60, before any of these runs): G-8-16N - data, deck, smoke test; predictions

Order of SCOPE_G3 section 3 with A4 S1 and the processor rule of section 3 ("smoke tests ... for G-8-16N the memory of
the particle file and of the card; cost of each new deck from its smoke test before it is queued").
- Data D16 (flux_tools/esf_data.py --hp 0.3968503 --rbar_max 1340; h_p = 16^(-1/3) M, as 4N's 0.62996 = 4^(-1/3); one
  core): exit 0; dust particles 13.6e6 +- 2 per cent (4N: 3402632 dust; x4 = 13.61e6), plus 140 tracers; esf.tab byte
  for byte equal to the N data's (D-20261121-203042-82deeec) and to 4N's (the table does not depend on h_p);
  esf_growth.csv equal to N's; wall time below 10 min (4N: 65 s); particle file about 1.1 GB (4N: 283 MB directory).
  Refuted if the table or the growth file differ, or the count leaves the band.
- Deck g3g816n (make_g3_decks.py, new option --only16n): G-8's deck with the D16 particle file, nothing else changed;
  finder grid (16, 8) kept ON PURPOSE (decision 0059 item 1: a member compared with older ones keeps their grid; it is
  read against G-8 and G-8-4N); release core-v0.10 (K3, K4: v0.8 = v0.9 = v0.10 bytes on this deck; v0.11 and v0.12
  are not tested on it, so the leg stays on the build of its partners) [JUDGEMENT].
- Smoke S-16N (legs_smoke.py --decks g3g816n --exe .work/build_cpu_v10/src/athena; two cycles, one core): exit 0, 456
  MeshBlocks, 13.6e6 + 140 particles read; the t = 0 search found after 136 iterations at 0.9915146860704984 (the
  particles do not enter the slice at t = 0); peak resident memory below 40 GiB (N 31.0, 4N 31.4 GiB: about 0.16 kB
  per particle, so about 33 GiB). Refuted if any fails.
- Card memory (estimate, not a criterion of this test): G-8 peaked at 30381 MiB and G-8-4N at 30905 MiB on the card
  (chain gpumem records of D-20261128-062142-c5666c4 and D-20261129-053913-b1e0fcb): 215 bytes per added particle,
  so G-8-16N about 33.1 GiB on an 80 GB card [from the two records].
- Card run G-8-16N (only after S-16N holds; chain, production, cap 8, priority 5 with --keep-rst 3 under decisions
  0064 item 6 and 0070: longer than four card-hours): cost in [4.5, 8] card-hours (P-A4; G-8 2.20 and G-8-4N 2.87 give
  +0.26 per million particles, so about 5.5) in about 7 segments of 50 min; disk about 0.1 TB (G-8-4N: 62 GB with every
  restart file kept). The readings and their criteria are those of section 4 with A4 (G3-G1 per bin; G3-G4: rms of
  M_AH(4N) - M_AH(16N) below that of N - 4N in every 50 M window after 50 M, ratio in [1.4, 3], window means of N, 4N,
  16N within 0.1 per cent). [JUDGEMENT, written now: entry 16 found e-bar_4N above e-bar_N by 2-3e-4 late and the N - 4N
  rms rising to 6.6e-4; if that is run-to-run scatter, G3-G4's ordering can fail in single windows; I do not change the
  criterion.]

## Entry 20 (2026-12-02 01:45 PST, lead of batch 60): outcome of G-8-e1 (q0128) and of the 16N data

G-8-e1 closed by `nrpic-run finish` (D-20261201-134058-85c7b81: 206 files, 52.9 GB, 2.1936 card-hours by sacct over
jobs 5999, 6008, 6017). Read with `tools/gauge_read.py`, run D-20261202-094032-e24dab7 (`gauge_read.json`,
`gauge_read.png` looked at). Against entries 14 and 18:
- Run items HELD: 400 M within the cap (3 segments); cost 2.19 in [1.9, 3.0]; every dust removal by reason 3 (120088),
  none by 2 or 5; no badmetric or guard file; 795 of 795 searches after 2 M found; t = 0 found at 0.991514686070499
  (G-8: ...0989).
- G3-G1 holds at G-8-e1: 45 bins, +0.186 to +0.342 per cent (entry 18's band [+0.15, +0.30]: FAILED at the top, 0.342).
- G3-E1 (A4 S6, bin-median half): REFUTED. |e-bar_8 - e-bar_8e1| is 4.2e-4 (50 M), 0.4e-4 (100 M), then 4.0e-4,
  7.0e-4, 8.6e-4, 9.9e-4, 9.8e-4, 9.7e-4, 8.7e-4 in the windows from 150 to 450 M, each beyond three standard errors;
  bound 3e-4, expected <= 1.5e-4. The shift-damping member lies ABOVE G-8 (further from the exact law) from 150 M on.
  The vacuum-offset correction and the tracer lead change these by less than 2e-6.
- P-E1b REFUTED: the gauge difference is below a third of the mesh difference only at 100 and 150 M; from 200 M it is
  53 to 80 per cent of |e-bar_8 - e-bar_12| (largest ratio 0.80 at 400 M). It stays below the mesh difference in every
  window: section 8's original form of G3-E1 ("G-8-e1 differs from G-8 by less than G-8 from the finer member") HOLDS
  with G-12u as the finer member (A6), ratios 0.02-0.80. A4 S6's bar governs: G3-E1 is refuted, and by section 8 the
  gauge dependence is quoted as a systematic at its size, at most 1.0e-3 of the window means at M/8.
- P-E1c REFUTED: the rms of M_AH(G-8) - M_AH(G-8-e1) lies above the particle leg's in 7 of 8 windows of t. It is not
  scatter: the difference is a smooth drift (panel c) from +3e-4 at 20-50 M through 0 at 60 M to -1.6e-3 at 200 M and
  -2.0e-3 at 300-400 M, where it levels off (window sd 1e-4).
- P-E1d REFUTED: growth difference after the 20-40 M mean -1.90e-3 +- 0.47e-3 over 100-400 M (mesh leg -2.7e-4, particle
  leg -2.4e-4).
What the files show beside it [VERIFIED from the two horizon summaries]: with shift_eta = 1 the horizon's coordinate
radius is about half of G-8's - 1.26 against 2.11 M at 50 M, 1.62 against 3.07 M at 200 M, 2.18 against 4.52 M at 399 M
- so at M/8 it spans 17 cells of radius instead of 36 at the end. The masses at 399 M: 1.493368 (e1) and 1.491284 (G-8).
[JUDGEMENT, not a named cause: the gauge leg changes the coordinate size of the horizon and with it the cells across it,
so part or all of the difference may be mesh error carried by the gauge; entry 18's note that `lapse_advect = 1` lets
the shift change the slicing is the other candidate. A run that could tell them apart: G-12u-e1 (shift_eta 1 at M/12,
about 8.5 card-hours) - if the difference is mesh error through the coordinate size, |e-bar_12 - e-bar_12e1| falls by
the factor 2-3.5 seen from M/8 to M/12; if it is the slicing, it does not. Not entered: section 8 asks only that the
systematic be quoted; the run is proposed to the orchestrator.]

16N data D-20261202-092427-3136ab0 (entry 19, D16): exit 0 in 110 s; 13613248 dust particles and 140 tracers (band
13.6e6 +- 2 per cent: HELD); esf.tab byte for byte equal to N's and 4N's, esf_growth.csv equal to N's (HELD); the
particle file 817 MB and the directory 1.22 GB (my "about 1.1 GB" was for the directory: held in substance); the data
figure looked at (profiles as N's). Deck g3g816n written (`make_g3_decks.py --only16n`), differing from g3g84n only in
its header, basename and particle file (diff read). Smoke S-16N running (D-20261202-092657-5d187c5).

## Entry 21 (2026-12-02 01:57 PST, lead of batch 60): outcome of S-16N; G-8-16N entered

S-16N (D-20261202-092657-5d187c5, closed by nrpic-run, 23 files; legs_smoke.json read; no figure: integers, flags, one
mass): exit 0; 456 MeshBlocks; 13613388 particles read (13613248 dust + 140 tracers); the t = 0 search found after 136
iterations at 0.9915146860704984, G-8's mass in every digit; peak resident memory 32.98 GiB (prediction about 33, bound
40). Every item of entry 19 HELD. Wall time 28 min for two cycles on one core (S-4N: 20.4 min). Output sizes: restart
file 2.63 GB + particle restart 1.09 GB; particle snapshot 0.98 GB (17 of them at the deck's 25 M cadence).
Card memory: entry 19's estimate (about 33 GiB of 80) stands; not measured on a card.
G-8-16N entered in the shared queue (chain, production, release core-v0.10 card build, cap 8 card-hours, priority 5
and `--keep-rst 3` because it is longer than four card-hours: decision 0064 item 6, decision 0070; no restart file is
named for keeping - the readers use the finder, removal and snapshot files, and a finer-grid probe uses the last file,
which the rule keeps). Predictions: entry 19 (cost [4.5, 8], about 5.5 in about 7 segments; G3-G1 and G3-G4 as section 4
with A4). Disk: about 36 GB with the retention (17 snapshots 17 GB, three restart pairs 11 GB, slices and histories
about 8 GB), about 100 GB without it.

## Entry 22 (2026-12-02 02:35 PST, lead of batch 61, before the run): G-12u-e1, the gauge leg on M/12 (decision 0072 item 4)

Ruling 0072 item 4: G3-E1 stays FAILED as written and is quoted as a systematic of 1.0e-3 at M/8; the member that
separates mesh error carried by the coordinates from a change of slicing is approved as a chain at priority 5 with
retention. Deck `decks/g3g12ue1.athinput` (`tools/make_g3_decks.py --only12ue1`): G-12u's deck with shift_eta 1.0
instead of 2.0, the one change of G-8-e1 (diff read: header, basename, shift_eta; against g3g8e1 only header, basename,
root 144 and blocks of 36). Finder grid (16, 8) as G-12u (decision 0059 item 1). Executable: release core-v0.9 card
build, G-12u's own, so the decisive pair G-12u / G-12u-e1 has no build difference (K3, K4: v0.8 = v0.9 = v0.10 bytes on
the G-8 deck; Delta_8 already pairs v0.8 with v0.10). No processor smoke test: the deck is G-12u's (ran to 400 M,
8.55 card-hours, D-20261129-020450-a57f69b) with the one-line change whose smoke S-e1 held at M/8 (entry 13) and which
left the cost unchanged there (G-8-e1 2.19 against G-8 2.20) [JUDGEMENT].

Quantities (reader: a copy of tools/gauge_read.py with a member G-12u-e1, after `nrpic-run finish`): window means e-bar
of e_h in 50 M windows of tau_rem; Delta_h(w) = e-bar_{h,e1}(w) - e-bar_h(w) (shift_eta 1 minus 2) at h = 8, 12;
r(w) = Delta_12(w) / Delta_8(w); q(w) = e-bar_12(w) / e-bar_8(w), the factor by which the mesh error itself falls from
M/8 to M/12. Measured (run D-20261202-094032-e24dab7, gauge_read.json):
| window (M) | 150 | 200 | 250 | 300 | 350 | 400 | 450 |
|---|---|---|---|---|---|---|---|
| Delta_8 | +4.04e-4 | +6.97e-4 | +8.60e-4 | +9.86e-4 | +9.84e-4 | +9.72e-4 | +8.66e-4 |
| q | 0.298 | 0.360 | 0.324 | 0.327 | 0.387 | 0.425 | 0.469 |
Decisive windows: the six from 200 to 450 M (|Delta_8| >= 7e-4, at least 4 of its standard errors).
Resolution: sigma(Delta_12) about 8e-5 (standard errors of G-12u's window means 5.5e-5 to 7.4e-5, 1.4e-4 at 450 M),
so sigma(r) about 0.1; the run-to-run scatter of two card runs of one deck is not measured [TO VERIFY] and would add
to it.

- Reading A, mesh error carried by the coordinates (shift_eta 1 halves the horizon's coordinate radius, so the same
  mesh resolves it with half the cells): Delta_12 falls with the mesh as the error itself, r(w) about q(w), i.e.
  Delta_12 = +2.5e-4 to +4.1e-4. A HOLDS if the median of r over the six windows is at most 0.60 and r <= 0.75 in at
  least five of six. (A median below 0.15 is A in a stronger form: the gauge difference converges faster than the
  error; stated so.)
- Reading B, a change of slicing (lapse_advect = 1: the shift moves the 1+log slicing, and the horizon on another slice
  differs by an amount the mesh does not remove): r about 1, Delta_12 = +7.0e-4 to +9.9e-4. B HOLDS if the median of r
  is at least 0.75 and r >= 0.60 in at least five of six windows.
- Each reading is REFUTED as the whole cause by the other's condition. Median r in (0.60, 0.75), or neither count met:
  MIXED; both parts quoted per window, the slicing part S(w) = (Delta_12 - q Delta_8) / (1 - q) and the mesh part
  Delta_8 - S. Median r above 1.33, or Delta_12 of the opposite sign to Delta_8 in three or more of the six windows:
  NEITHER reading; candidates then (not named before a run that could fail): card run-to-run scatter, the finder.
- My expectation [JUDGEMENT]: A, median r in [0.3, 0.6]. For: the sign of Delta_8 is that of a coarser mesh (e1 lies
  further above the exact law, as G-8 above G-12u), and G-8-e1's horizon spans 17 cells of radius against G-8's 36.
  Against: the mesh difference is an offset of M_AH set in the first 20 M (entry 16) while Delta_8 is a drift growing
  from 150 to 300 M; and a plain cells-per-radius scaling would put e-bar_8e1 at 4 to 9 times e-bar_8 (measured: 1.4
  times). I give B or MIXED about one chance in three.
Other items, each refuted outside its band:
- Run: reaches 400 M within the cap (12 card-hours, 12 segments); cost in [7.5, 10.5] card-hours (G-12u 8.55 in 11
  segments); every dust removal by reason 3, none by 2 after the first 2 M of a segment, none by 5, no badmetric or
  guard file; >= 99 % of the searches after 2 M found; the t = 0 search found at G-12u's 0.99974773 within 1e-9 (same
  data; the shift damping acts only in the evolution).
- Horizon coordinate radius (minimum radius of the last search near 399 M): G-12u-e1 / G-12u in [0.40, 0.60] (M/8:
  2.183 / 4.528 = 0.48).
- M_AH(G-12u-e1) - M_AH(G-12u) at 300-400 M of t: A about +0.7e-3 to +0.9e-3 (q times G-8-e1's +2.0e-3), B about +2.0e-3.
- G3-G1 at G-12u-e1: every 10 M bin within +-0.5 %; bins in [+0.03, +0.25] % (A: about +0.07..+0.13 %, B: +0.14..+0.19 %).
- G3-G5 at G-12u-e1: |s - s_LTB| <= 0.03 per window.
Later readings and the restart files they need (the retention keeps the newest three and these):
- R1 the reader above: horizon summary and status files, removal record, histories; no restart file.
- R2 polished finder probes (tools/polish_probe.py) on grids (16,8), (32,16), (48,24) of the 400 M slice: the LAST
  restart file (kept by KEEP_RST), beside the 400 M files of G-12u, G-8, G-8-e1 (all kept; every file of those chains
  exists): whether the finder's angular truncation differs between the gauges (the e1 surface is half the coordinate
  size), a third candidate for Delta and the cheapest test of it.
- R3 the same at a slice in the growth phase of Delta, 200 M. In G-12u's chain 200 M was rst 00013 (27 files; segment
  ends at 1, 4, 6, 9, 11, 14, 16, 19, 22, 24, from chain/events.log); the numbers move with the segmentation, so
  KEEP_RST_LIST = 12,13,14 (of three consecutive files at least one is a 25 M output between 175 and 225 M, a time
  G-12u, G-8 and G-8-e1 also have).
Card-hours: cap 12, expected about 8.5; G3 then 17.34 used + 8 (q0159 cap) + 12 = 37.3 at most of 60. Chains of this
owner: q0159 (waiting) and this one = two, the limit. Disk: a restart pair is 6.90 GB (G-12u: 6.84 GB rst + 0.07 GB
prt); at rest at most six pairs (three newest + three named) = 41 GB, up to three more during a segment before the trim
= 62 GB, plus 2.2 GB of snapshots, slices and histories (G-12u without rst/): at most about 65 GB, below the 0.3 TB
bound (without retention it would be about 190 GB, as G-12u).

## Entry 23 (2026-12-05 08:10 PST, lead of batch 77, before any output of G-8-16N or G-12u-e1 is read): state, reader, card-hours, and the prediction for R2

State, seen before writing this (no horizon, removal or snapshot file of either run opened): q0159 and q0161 `done`;
both chain/STATUS DONE (tlim, 400 M). By sacct [VERIFIED]: G-8-16N (D-20261203-023747-73b83c7) jobs 6134, 6155, 6164,
6172, 6179, 6186 (PREEMPTED after 9:01, the chain's SIGTERM path wrote a restart and resubmitted), 6196: 18465 s =
5.13 card-hours in 6 counted segments + 1 cut attempt; entry 19's cost [4.5, 8] (about 5.5 in about 7) HELD.
G-12u-e1 (D-20261203-222421-27e4f97) jobs 6167 ... 6232, eleven, 6183 PREEMPTED after 24:44: 30334 s = 8.43 card-hours
in 11 jobs; entry 22's cost [7.5, 10.5] and cap 12 HELD. G3 total 17.34 + 5.13 + 8.43 = 30.90 of 60. Both runs are
being closed by `nrpic-run finish` (16N first, then e1); nothing is read before each close ends.
Restart files kept (headers read): G-8-16N rst 00020-00022 (350, 375, 400 M); G-12u-e1 rst 00012-00014 (178.25, 200.0,
218.06 M; the named three) and 00024-00026 (375.0, 376.77, 400.0 M). R2/R3 partners confirmed by header: g3g8e1.00018 =
400 M, g3g8e1.00009 = 200 M, g3g8.00016 = 200 M, g3g12u.00013 = 200 M (g3g8.00025 and g3g12u.00026 = 400 M, entry 17).

Reader: `tools/g4r_read.py` (written now; legs_read.read_member per member; members G-8, G-8-4N, G-8-16N, G-12u,
G-8-e1, G-12u-e1; vacuum offsets from D-20261201-125406-d4a8a2d as before), one registered processor run, figures
`g4_read.png` (G3-G4) and `gauge12_read.png` (r per window). It applies entry 19/21 (G3-G4 as SCOPE_G3 section 4 with
A4 S1) and entry 22 exactly as written; no criterion or band is changed here. Added (not criteria): the standard
deviation of each mass difference about its window mean beside the rms, and sigma(r) from the window standard errors.

R2 (entry 22's later reading; polished probes on grids A16 = (16,8), A32 = (32,16), A48 = (48,24) of the 400 M slices of
G-8-e1 (g3g8e1.00018) and G-12u-e1 (g3g12ue1.00026), processors, polish_probe.py, the v0.10 threaded build as entry 17;
the base-gauge partners g3g8.00025 and g3g12u.00026 were probed on all three grids in entry 17 and are not rerun).
Prediction [JUDGEMENT: the angular truncation is set by the horizon's shape in angle, which the coordinate size does
not change much]: every probe found, exit 0; (A48 - A16)/M_AH at each e1 slice in [1.5e-4, 3.0e-4] and within 5e-5 of
its base gauge's (2.20e-4 at M/8, 2.22e-4 at M/12, entry 17), so the finder's grid moves M_AH(e1) - M_AH(base) by less
than 1e-4 of 2.0e-3 (M/8) and is not a candidate for Delta; (A48 - A32) below a third of (A32 - A16). Refuted if
either e1 offset differs from its base gauge's by more than 1e-4 (then at least that part of Delta is the finder's grid
and the gauge differences are re-read on A48). Reproduction: where the run has its own search at exactly 400.0 M,
the A16 probe agrees with it within 5e-6.
R3 (the same at 200 M on g3g8e1.00009, g3g12ue1.00013, g3g8.00016, g3g12u.00013: twelve probes, about 1.5 hours on 6
cores) is NOT run in this session (time); it follows only if R2 or the r reading leaves the finder open.

## Entry 24 (2026-12-05 08:29 PST, lead of batch 77): outcomes of G-8-16N (q0159), G-12u-e1 (q0161) and R2 at M/8

Closed by `nrpic-run finish` before any read: G-8-16N D-20261203-023747-73b83c7 (196 files, 27.32 GB, 5.1292
card-hours by sacct over 7 jobs); G-12u-e1 D-20261203-222421-27e4f97 (226 files, 43.79 GB, 8.4261 card-hours over 11
jobs). Read with `tools/g4r_read.py` (entry 23), run D-20261205-162620-187076f (`g4r_read.json`; figures `g4_read.png`
and `gauge12_read.png`, both looked at). Peak card memory from the log footers: D-20261205-161441-3a3bfd8
(`gpumem.png` looked at): G-8-16N 33009 MiB, G-12u-e1 69043 MiB.

G-8-16N against entries 19 and 21 (and SCOPE_G3 section 4 with A4 S1):
- Run items HELD: 400 M reached in 6 counted segments plus one cut attempt (cost 5.13 in [4.5, 8], about 5.5 predicted);
  every dust removal by reason 3 (1916224), none by 2 or 5, no badmetric or guard file; 795 of 795 searches after 2 M
  found; t = 0 found at 0.9915146860704989 (G-8's value in every digit).
- G3-G1 HOLDS at 16N: 45 bins, +0.228 to +0.246 per cent.
- G3-G4 HOLDS AS WRITTEN: rms(4N - 16N) below rms(N - 4N) in all 7 windows of t after 50 M (1.10e-4..2.23e-4 against
  2.86e-4..6.60e-4); ratio 2.38 to 3.84 (median 2.96), inside the refutation band [1.2, 4] in every window; window means
  of e_h of N, 4N, 16N within 3.7e-4 (bound 1e-3). Entry 19's predicted band [1.4, 3] FAILED in three windows (150 M
  3.14, 200 M 3.21, 250 M 3.84): the noise falls faster than N^-1/2 there. The standard deviations about the window
  means give the same ratios (2.3 to 3.3), so the ordering is not carried by an offset alone.
- What the window means show (not a criterion): e-bar rises with N and converges: late (tau >= 200 M) N 0.195-0.210 %,
  4N 0.224-0.232 %, 16N 0.230-0.240 %; |e_4N - e_16N| 0.4e-4 to 1.2e-4 against |e_N - e_4N| 1.7e-4 to 3.2e-4 (ratio 2.4
  to 4.3). Entry 16's "4N above N late" is confirmed and continues to 16N by a smaller step: a systematic of N that
  converges, not scatter alone. The particle-number error at N is about 3e-4 of the window means; at 4N about 1e-4.

G-12u-e1 against entry 22, AS WRITTEN:
- Run items HELD: cost 8.43 in [7.5, 10.5]; 11 jobs (one preempted) within the cap 12; every dust removal by reason 3
  (119896), none by 2 or 5; no badmetric or guard file; 1194 of 1194 searches after 2 M found; t = 0 mass equal to
  G-12u's (0.999747733976307, difference 0).
- Radius ratio HELD: minimum radius at 400 M 2.1746 (e1) / 4.5211 (G-12u) = 0.481 in [0.40, 0.60] (M/8: 0.482).
- G3-G1 HOLDS (45 bins, -0.025 to +0.049 per cent); entry 22's band [+0.03, +0.25] per cent FAILED (below it).
- G3-G5 HOLDS: largest |s - s_LTB| 0.0028.
- The decisive reading: Delta_12 = e-bar(G-12u-e1) - e-bar(G-12u) is NEGATIVE in all six windows 200-450 M (-4.36e-4,
  -5.23e-4, -5.95e-4, -6.81e-4, -7.88e-4, -7.87e-4, each beyond 4 standard errors), while Delta_8 is positive (+6.97e-4
  .. +9.86e-4). r = Delta_12/Delta_8 = -0.63, -0.61, -0.60, -0.69, -0.81, -0.91 (sigma 0.10-0.31), median -0.66.
  Delta_12 has the sign opposite to Delta_8 in six of six windows: by entry 22's rule the outcome is NEITHER. Reading A
  (r about q = 0.32-0.47) REFUTED; reading B (r about 1) REFUTED. My expectation (A, median r in [0.3, 0.6]) FAILED.
- M_AH(G-12u-e1) - M_AH(G-12u) over 300-400 M of t: -2.86e-4 (sd 0.6e-4); entry 22's A (+0.7e-3..+0.9e-3) and B
  (+2.0e-3) both FAILED. At M/8 the same difference is +2.02e-3 (this reader, as entry 20): the horizon-mass part of the
  gauge difference falls from +2.0e-3 to -2.9e-4 between M/8 and M/12, by a factor 7 and with a change of sign.
- Observed and not yet a cause [JUDGEMENT]: at M/12 the window-mean difference (-4e-4 to -8e-4) is two to four times the
  relative horizon-mass difference (-2.9e-4 / 1.49 = -1.9e-4). The window means pair M_AH at the removal time with
  M_LTB at the removed particle's proper time, so they carry the moment of removal as well as the horizon mass; with the
  horizon's coordinate radius halved by shift_eta 1, the excision radius (0.8 of it) and with it the removal moment
  change with the gauge. A run that could fail on this: A2's per-particle reader (lead dtau_p at removal) on G-8,
  G-8-e1, G-12u, G-12u-e1 - it splits each Delta into a removal-moment part and a horizon-mass part. Entry 22's two
  other candidates stay named: card run-to-run scatter (not measured; each window is beyond 4 standard errors of the
  bin scatter, but two card runs of one deck were never compared) and the finder (R2, below).
- Consequence for G3-E1 (already FAILED as written, ruling 0072 item 4): the gauge systematic is not a mesh error that
  falls as q, and its sign at M/12 is opposite; quoted as measured: |Delta_8| <= 9.9e-4 at M/8, |Delta_12| <= 7.9e-4 at
  M/12 (window means after 150 M), horizon-mass part 2.0e-3 (M/8) and 2.9e-4 (M/12).

R2 at M/8 (run D-20261205-160825-465898a, g3g8e1.00018 at 400 M, v0.10 threaded build, every probe found, exit 0):
A16 1.494148672, A32 1.494424941, A48 1.494453638; (A48 - A16)/M_AH = +2.04e-4 against the base gauge's +2.20e-4
(entry 17): in [1.5e-4, 3e-4] and 1.6e-5 apart (bound 5e-5): HELD at M/8; (A48 - A32) = 2.9e-5, below a third of
(A32 - A16) = 2.76e-4: HELD. The finder's angular grid moves M_AH(e1) - M_AH(G-8) by 2.4e-5 of 2.0e-3: not a candidate
at M/8. The M/12 half (g3g12ue1.00026, run started 08:26 PST) is read in entry 25 or by the next session.

## Entry 25 (2026-12-05 08:57 PST, lead of batch 77): outcome of R2 at M/12; the finder grid is not a candidate at either mesh

R2 at M/12: run D-20261205-162551-a00a5dd (g3g12ue1.00026 = 400.0 M by header; v0.10 threaded build, 3 jobs x 1
thread, 29-30 min each; every probe found, exit 0): A16 1.490457959, A32 1.490736182, A48 1.490764222. Figure and
table: r2_fig.py, run D-20261205-165659-f19f26e (`r2_fig.png` looked at: the two e1 curves lie on each other, as do
the two base-gauge curves). Against entry 23:
- (A48 - A16)/M_AH = 2.054e-4, in [1.5e-4, 3e-4]; G-12u's 2.217e-4 differs by 1.6e-5 (bound 5e-5): HELD. At M/8 the
  same difference is 1.6e-5 (entry 24): the e1 offset is smaller by the same 1.6e-5 at both meshes.
- (A48 - A32) = 2.8e-5, below a third of (A32 - A16) = 2.78e-4: HELD.
- Reproduction: the run's own search at 400.0 M gave 1.4904575459 (g4r_read); the A16 probe 1.4904579588: 4.1e-7
  (bound 5e-6): HELD.
Consequence: on the converged grid the gauge differences of the horizon mass change by -1.6e-5 x M_AH = -2.4e-5 at
both meshes, against +2.0e-3 (M/8) and -2.9e-4 (M/12): the finder's angular truncation is not a candidate for the
gauge difference. R3 (200 M) is not run: entry 23 tied it to R2 leaving the finder open, and R2 closes it at 400 M on
both meshes. Of entry 22's candidates the card scatter (not measured) and, added in entry 24, the removal moment remain.
