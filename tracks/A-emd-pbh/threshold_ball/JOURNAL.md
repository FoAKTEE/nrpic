# JOURNAL of threshold_ball (A-emd-pbh)

## Entry 1, 2026-11-21 12:40 PST (lead of batch 5; committed 12:41:43 as c48bd33b, first submission 12:41:49): predictions before any card run

Design: DESIGN.md (design run A-20261121-202520-3164672, data run A-20261121-202812-cae4436,
smoke tests A-20261121-203156-d094c56 failed: `diagnostics` not declared in the decks, then
A-20261121-203211-6d3ce73 exit 0 on both decks with every option; the finder exits a failed
search after 2 flow iterations, "mean radius neg").

Measures (as conv_ball, compare.py of runs_ball with `--gauge leak --leak 8 --nest 32:<1/h_f>`):
ddet = proper time of the tracked particles at the finder's mean radius at first detection minus
the exact tau_AH of the shell there; dmmed = median over detections of the finder's irreducible
mass against the exact horizon mass of the same slice; BH = horizon found in at least three
consecutive searches spanning at least 5 M_AH, and every later search finds it.

Predictions (each with what refutes it):

- T1 (BH side, mesh B: delta_c = 1.0, 0.7, 0.5, 0.45, 0.42). Each forms a persistent apparent
  horizon before its tlim. |ddet| <= 0.2 M for delta_c >= 0.7 and <= 0.5 M for 0.42-0.5 (the
  horizon has about 8 cells of M/32 across its coordinate radius at 0.42 against 13 at 1.5; conv_ball
  B gave +0.068 M at 1.5). |dmmed| <= 5e-3 for delta_c >= 0.7 and <= 1e-2 below (conv_ball B
  2.1e-3 at 1.5). Refuted by a member without a persistent horizon by tlim, or by errors above
  these bounds.
- T2 (late side, mesh B: 0.40, 0.35, 0.20). No search succeeds before the tracked particles at
  the core edge reach proper time 45 (no false horizon in the expanding or turning ball); 0.40
  then forms its horizon before tlim 54 (exact 46.415), 0.35 before tlim 62 (exact 54.980); 0.20
  forms none to t = 70 and its core edge is contracting at t = 70 (exact turnaround 55.568).
  Refuted by any detection with particle proper time below 45, or by a missing horizon of 0.40
  or 0.35 by tlim.
- T3 (bracket). The code's bracket at t_end = 45 in the invariant measure equals the exact one,
  A_c(45) in (0.40, 0.42], with the BH member's horizon at proper time 43.66 +- 0.5 and the late
  member's at 46.42 +- 0.5. Refuted if either member lands on the other side of 45.
- T4 (meshes at the bracket). Mesh A (M/16; about 4 cells across the horizon's coordinate radius)
  finds no persistent horizon for 0.42 or 0.40 before tlim [JUDGEMENT; BH-1 at uniform M/8 with
  3.4 cells found none, run A-20261119-144419-13d5601]. Mesh C (M/64) finds the horizon of 0.42
  with |ddet(C)| <= |ddet(B)|/2 and |dmmed(C)| <= |dmmed(B)|/2. Refuted by a persistent horizon on
  A, or by C not halving B's errors.
- T5 (conv_ball C-R1.25, core_gauge, as conv_ball's C with the 1.25 ball). ddet within 0.02 M and
  dmmed within 1e-3 of conv_ball's C (0.017 M and 2.1e-4; README of conv_ball), i.e. the ball
  radius does not change the finest-mesh errors. Refuted by larger differences.
- T6 (health and cost). Every member ends at tlim (Slurm state COMPLETED, chain status DONE,
  no guard stop); the L2 norm of H outside the horizon stays below 0.1 of that of 16 pi E (the BH
  criterion of SCOPE section 3). Mesh B on the core-v0.6 card build costs 0.25-0.40 s per cycle
  (core_gauge B 0.262 s with outer 16 M). Refuted by a guard stop, a constraint ratio above 0.1,
  or a cost outside that band (the cost is read from the first B chain before the others run).

Gauge note (decision 0025 item 3): the members are collapse runs with M/32 or finer at the centre
and stop 4-8 M after the exact tau_AH, far short of the late vacuum drift of the relaxed lapse
(about a hundred M); they keep lapse_leak = 8 as conv_ball. No null test or long run around an
existing black hole is in this queue.

## Entry 2, 2026-11-21 12:45 PST: submissions

Sequencer started 12:41:49 (pid 2666191, state scratch/A-emd-pbh/sequencer_threshold/). Queue
line 3 -> B-d0.42, run A-20261121-204149-c48bd33, Slurm 4838 (chain, MAX_SEGMENTS 2, v0.6
executable confirmed in chain/config.sh); line 4 -> B-d0.40, run A-20261121-204250-0bf45c7,
Slurm 4845. Both PENDING behind other owners' jobs at 12:44. The rest of the queue (lines 5-13)
waits for the sequencer. Outcomes go into entry 3 onward; how to read them: HANDOFF.md of the owner.

## Entry 3, 2026-11-24 13:00Z (lead of batch 11): state of the scan; continuation of C-d0.42

All twelve queue lines (3-13) were submitted by the sequencer, which ended normally on
2026-11-23 10:40 PST ("queue finished; exit"). Chains DONE at tlim: lines 3, 4, 6-12. Line 5
(A-d0.42 and A-d0.40, batch A-20261121-235851-d2200d7): both members exit 3 (guard stop), read
in entry 4. Line 13, C-d0.42 = A-20261122-173202-f98c79f: cut by preemptions (nine SIGTERMs on
2026-11-23; segments 12-14 each restarted from t = 40 and were killed before t = 42), closed as
FAILED with MAX_SEGMENTS = 14 reached, at t = 41.99 of 51; newest restart `rst/ball.00017.rst`
(t = 40). No guard stop or non-finite field in any segment log. Continued in place, not repeated:
same run directory, executable (cmp-identical to the v0.6 card build), deck and arguments,
MAX_SEGMENTS 21, restart cadence dt 4 -> 2 by `output2/dt=2.0` (cadence only). Prediction T4
for mesh C stands as written in entry 1.

## Entry 4, 2026-11-24 13:20Z (lead of batch 11): outcomes T1-T6 (analysis A-20261124-131120-5c974ce)

Runs closed with nrpic-run finish (DONE at tlim): lines 3, 4, 6-12; line 5 (A-mesh batch
A-20261121-235851-d2200d7) failed, both members exit 3 at the guard. Analysis: `scripts/analyse.py`
(around `compare_tb.py`, a marked copy of conv_ball's compare.py that keeps every line output and
reads chain logs), registered as A-20261124-131120-5c974ce; table `threshold.md`, verdicts
`threshold.json`, figures `fig_threshold_outcome.png` and `fig_threshold_slice_or_finder.png`
(both looked at). ddet = proper time of the tracked particles at the finder's radius at first
detection minus the exact tau_AH of the shell there; dmmed = median over detections of
m_irr/m_exact(slice) - 1.

| member | exact tau_AH | persistent from t | tau_det | ddet | dmmed | s/cycle |
|---|---|---|---|---|---|---|
| B-d1.00 | 15.386 | 17.000 | 15.513 | +0.126 | -3.8e-4 | 0.304 |
| B-d0.70 | 23.405 | 25.250 | 23.472 | +0.059 | -1.9e-3 | 0.313 |
| B-d0.50 | 35.160 | 37.188 | 35.131 | -0.040 | -9.4e-3 | 0.321 |
| B-d0.45 | 40.054 | 42.250 | 40.117 | +0.043 | +1.9e-3 | 0.324 |
| B-d0.42 | 43.656 | 45.875 | 43.686 | +0.015 | +2.8e-3 | 0.324 |
| B-d0.40 | 46.415 | 48.625 | 46.402 | -0.045 | +3.2e-4 | 0.323 |
| B-d0.35 | 54.980 | 58.312 | 54.929 | -0.142 | +2.4e-3 | 0.327 |
| B-d0.20 | 114.574 | none to 70 | - | - | - | 0.333 |
| A-d0.42 | 43.656 | none (guard 47.92) | 43.442 | -0.232 | -3.8e-2 | 0.090 |
| A-d0.40 | 46.415 | none (guard 50.66) | 46.103 | -0.331 | -4.6e-2 | 0.089 |
| C-R1.25 | 9.551 | (no status file) | 9.603 | +0.040 | -1.2e-4 | 1.868 |

- T1 HOLDS: every B member with delta_c >= 0.42 forms a persistent horizon (found in every
  search from its first detection on, no isolated finds before it); |ddet| 0.126 and 0.059 for
  1.0 and 0.7 (bound 0.2), 0.040, 0.043, 0.015 for 0.50-0.42 (bound 0.5); |dmmed| 3.8e-4 and
  1.9e-3 (bound 5e-3), 9.4e-3, 1.9e-3, 2.8e-3 (bound 1e-2; 0.50 is close to its bound).
- T2 HOLDS: no detection with particle proper time below 45 in 0.40, 0.35, 0.20 (earliest
  46.40 and 54.93); 0.40 and 0.35 form persistent horizons before tlim (coordinate 48.6 and
  58.3; 0.35 had 14 isolated finds between 57.3 and 58.3, all after proper time 54.9); 0.20 has
  none to t = 70 and its core edge has turned around (701 tracked core particles past their
  maximum radius) and is contracting at t = 70. The turnaround proper time of 0.20 is read 4.3 M
  late on average against the exact 55.57: the maximum of R(tau) is flat there and the
  three-record parabola is ill-conditioned [JUDGEMENT; not used for any verdict].
- T3 HOLDS: the code's bracket at t_end = 45 in the invariant measure equals the exact one,
  A_c(45) in (0.40, 0.42]: tau_det 43.686 (exact 43.656) and 46.402 (exact 46.415), both within
  0.05 of the exact values (bound 0.5).
- T4: mesh A finds no persistent horizon for 0.42 or 0.40, as written, but not for the reason I
  gave: A FOUND the horizon (three searches each, first at t = 45.625 with tau_det 43.44,
  ddet -0.23; and 48.375, ddet -0.33) and then both runs stopped at the guard (non-finite Z4c
  fields in whole MeshBlocks of level 4, first at (-0.44, -0.44, -1.44), 2.3 M after first
  detection; alpha_min jumped 0.26 -> 0.69 in the last step; 61,032 of 77,704 particles excised by
  then). My reason (about 4 cells across the horizon's coordinate radius cannot hold a horizon)
  is REFUTED; the prediction's outcome holds only because the runs died. The guard stop is a
  failed run; its cause is not named (no run has tested one). Mesh C half: C-d0.42 is still
  running (continued in place, entry 3), not judged.
- T5 PARTLY REFUTED: C-R1.25 dmmed -1.2e-4 against conv_ball C -2.1e-4 (within 1e-3, holds),
  but ddet +0.040 against +0.017, a difference of 0.024 > 0.02. The ball radius changes the
  finest-mesh first-detection time by more than predicted (conv_ball's mesh-B legs differ by
  -0.003 at R 1.25 and +0.040 at R 1.35; README of conv_ball).
- T6 PARTLY REFUTED: all eight B members ended at tlim without a guard stop; cost 0.30-0.33 s per
  cycle on mesh B (band 0.25-0.40, holds); C-R1.25 1.87 s (model 2.25). Refuted: (i) both A members
  stopped at the guard; (ii) the constraint ratio ||H||/||16 pi E|| over the mesh line outside
  the finder's radius is 0.11-0.21 at t = 0 and 0.3-3 during every run (largest 1.6-5.9 per
  member; threshold_series.json), never below 0.1 (panel d). The criterion of SCOPE section 3 was set without a
  measurement; the data's own t = 0 value already exceeds it (deposit noise of PCS clouds without
  filter against the table metric [JUDGEMENT]). Kept as written; the G2 package asks orch to rule.

Slice or finder (verify_bh's open point, [TO VERIFY] since batch 5): on the B members the finder's
m_irr at first detection equals the mass of the slice's own outermost marginally trapped sphere on
the mesh line (Misner-Sharp mass, 2m/R = 1 with K_T > 0) within 0.3-1.5 per cent (0.70: 3.4 per
cent), and both sit above the exact mass of the shell at their radius by up to 4-7 per cent at the
first detection of the threshold members and settle within 1 per cent within about 1 M (figure
slice_or_finder). So the first-detection excess is carried by the slice, not added by the finder
[VERIFIED for the B members, line outputs every 0.25 M; the line time is up to 0.25 M after the
finder's]. On mesh A the finder drifts 4-5 per cent below the line's mass after first detection.

## Entry 5, 2026-11-24 13:35Z: predictions G1-G3 for the A-mesh guard stop (processors, before the runs)

A-d0.42 (mesh A, M/16) stopped at the guard at t = 47.92, 2.3 M after its first detection
(entry 4). Its restart file at t = 44 (`A-d0.42/rst/ball.00011.rst`, 248 MB, 344 MeshBlocks of
8^3 cells) lets the processor build repeat the last 4 M cheaply (threaded release v0.6, 4
threads, tlim 48.5). Three runs from that restart:
- G1 repeat, deck as on the card: the guard stops the run at t = 47.9 +- 0.2 with non-finite
  Khat/A_ij in whole MeshBlocks [JUDGEMENT: the blow-up grows from the fields, not from card
  round-off]. Refuted by a run that reaches 48.5, or stops more than 0.2 away.
- G2 `z4c/lapse_leak = 0` from t = 44 (decision 0025 item 3 forbids the relaxation around an
  existing black hole; here it acts through and after horizon formation): if the relaxation
  term is the cause, G2 reaches 48.5. I expect it NOT to be the cause (lapse_leak x dt = 0.125,
  far below the bound 2.5 of periodic_diag U8/U9), so G2 stops like G1 [JUDGEMENT].
- G3 `particles/alpha_exc = 0.3` (particles excised earlier, before the lapse collapses
  steeply): if the abrupt excision near the horizon on the coarse mesh is the cause, G3 reaches
  48.5. I expect G3 to stop like G1 as well; the jump of excisions in the guard step (1,784
  particles) looks like a consequence of the non-finite lapse, not its cause [JUDGEMENT].
If all three stop at ~47.9, no named candidate is the cause and the line outputs of G1 (tab every
0.25) locate the growth; if G1 does not repeat, the card failure was not deterministic and the
A members are rerun on the card.

## Entry 6, 2026-11-24 13:45Z: prediction K for the constraint norms on three meshes (before the analysis)

G2 items C3 (constraints behave) and C12 (constraint norms against time) have no evidence yet.
`scripts/constraint_conv.py` reads the volume L2 norms of H and M (z4c history) and the cstat
mean |H| of conv_ball's A, B, C (delta_c = 1.5; one particle per finest cell on every mesh) and of
the threshold pair. Prediction K [JUDGEMENT]: before the horizon (t <= 10) ||H||_2 falls from A to
B to C, at an order between 0.5 and 2 (the metric error falls at second order, the deposit noise
per cell does not fall at fixed particles per cell); ||M||_2 likewise; the threshold members'
||H||_2 stays within a factor 3 of conv_ball B at equal mesh until their horizons form. Refuted by
a norm that grows from A to C at any t <= 8, or by an order below 0.3 at t = 8.

### Entry 6 outcome (run A-20261124-132249-2e6b5f2, fig_constraint_conv.png looked at): K REFUTED

||H||_2 does not fall with the mesh before t ~ 6: orders A->B, B->C are -0.09/-0.24 at t = 1,
-0.18/-0.13 at t = 2, -0.08/+0.01 at t = 4 (the norm grows slightly from A to C: refuted as written);
it falls only late, 0.47/0.46 at t = 8 and 0.04/0.76 at t = 10. ||M||_2 at t = 0 GROWS with the mesh
(12.5, 21.4, 39.1: order -0.8), then falls weakly (1.0/0.58 at t = 8). cstat mean |H| is flat to
t ~ 5 (2.05e-2 on all three at t = 2) and falls at order 0.35-0.5 from t = 8. The threshold
members' norms stay bounded (0.06-0.2) until their collapse, then jump at the horizon (interior
included). Reading [JUDGEMENT, to be tested]: at one particle per finest cell on every mesh, the
constraint norms are set by the deposit noise per cell, which does not fall with the mesh; the
truncation part shows only late. The test that can refute it is the particle-number leg at fixed
mesh (entry 7).

## Entry 7, 2026-11-24 13:50Z: prediction K2 (particle-number leg of the constraint norms, before the analysis)

conv_ball has A with 1, 8 and 64 times the particles (A, A-N8, A-N64) and B with 1 and 8 (B, B-N8).
K2: at fixed mesh, ||H||_2 and ||M||_2 at t = 1-6 fall with the particle number roughly as
N^(-1/2) (a factor 2-3.5 per factor 8) [JUDGEMENT: deposit noise]. Refuted if the factor per x8 is
below 1.5 at t = 2 and 4 on both meshes (then the noise is not the particles' and the constraint
floor has another cause).

### Entry 7 outcome (run A-20261124-132342-d5dc06e, fig_constraint_conv.png panel d looked at): K2 REFUTED

At fixed mesh the norms do not fall with the particle number before t ~ 6: the factor per x8
particles is 1.01-1.06 at t = 1, 1.02-1.10 at t = 2, 1.03-1.20 at t = 4 (A x1->x8, A x8->x64, B
x1->x8, for H and M), 1.08-1.38 at t = 6; only at t = 8 does it reach 2.2-3.3 (x1->x8; x8->x64
still 1.1). So the early constraint floor (t ~ 1-6) is neither mesh truncation (entry 6) nor
particle noise: it is fixed in physical space and does not fall with either resolution
[VERIFIED for these three meshes and three particle numbers]. Candidate, not tested: the
top-hat data's density jumps at R1 and R2 (data set 3 has unsmoothed edges; a jump gives a
constraint residual that refinement does not remove), with the momentum constraint at t = 0
GROWING with the mesh (order -0.8) as a jump would. The test that can refute it: the same member
with smoothed edges (prep_bh.py --edge-w) on two meshes. Not run this session.

## Entry 8, 2026-11-24 13:55Z: prediction T7 (C-d0.40, the late member on mesh C), before the run

Where the finite-duration threshold lies on each mesh, from tau_det interpolated linearly in delta_c
to 45 (entry 4 numbers): exact 0.4103; mesh B 0.4103 (43.686 at 0.42, 46.402 at 0.40); mesh A
0.4083 from the first detections of the guard-stopped members (43.442, 46.103). Mesh C has only
0.42 (running). Needs: the nestC lattice of delta_c = 0.40 (data run on processors, prep_scan.py
--only dc0p4C) and a C chain to t = 54 (about 9 card-hours; queue_b11 line 2).
T7: C-d0.40 forms no horizon before particle proper time 45 and a persistent one with tau_det =
46.415 +- 0.1 (B: -0.013); with C-d0.42 the interpolated threshold on C is 0.4103 +- 0.0005.
Refuted by a detection with proper time below 45, or tau_det outside the band.

## Entry 9, 2026-11-24 13:50Z: prediction K3 (where the early constraint floor sits), before the analysis

Entries 6-7 leave two candidates for the floor that falls with neither mesh nor particle number:
(a) the density jumps of the compensated top hat (core edge at rbar ~ 2.65, compensation edge
~ 3.88, matter edge 4.25 M); (b) the static refinement boundaries, fixed in physical space on every
mesh of the series (|x| = 1, 2, 4, 8, 16 M). conv_ball's C had its largest line |H| at t = 0 at
r = 1.016 (C_numbers.json of A-20261121-120257-a2eb839), next to the finest level's boundary.
K3 [JUDGEMENT]: on the x line of B-d0.42, A-d0.42, B-d1.00 and C-R1.25 (every line kept by
compare_tb), the location of the largest |H| for 0.5 <= t <= 6 lies within one local cell of a
refinement boundary in most outputs (b), not at the jumps (a). Refuted if most peaks sit within
0.1 M of the jump radii instead. The analysis cannot refute both; a peak elsewhere (e.g. the
centre) names neither.

### Entry 9 outcome (run A-20261124-134637-bd0d6eb, fig_hpeak.png looked at): K3 REFUTED, neither candidate

Of 23 line outputs per member in t 0.5-6, the largest |H| sits within 1.5 local cells of a
refinement boundary in 0-3 and within 0.1 M of a density jump in 0-3 (B-d0.42: 0 and 0; A-d0.42: 3
and 3; B-d1.00: 2 and 1; C-R1.25: 1 and 2). Before t ~ 2 the peak lies between the core edge and
the matter edge (x 1.5-3.9, mostly in the compensating shell), from t ~ 2.5 at the centre (x < 1.6). The
|H| profile is broad and noisy (1e-2 to 1e-1 over x < 5 at t ~ 2, ~1e-2 at t ~ 5) rather than
spiked at any radius. So the early floor is not localized at the refinement boundaries nor at the
jumps; its cause is not named. Next test that can name one: the floor's dependence on the time
step at fixed mesh and particles (cfl 0.25 against 0.125) and on the source options
(source_extrap off), one short card batch each to t = 6.

## Entry 10, 2026-11-24 14:00Z: prediction K4 (time step and source extrapolation), before the runs

Member A of conv_ball (data set 3, delta_c = 1.5, nest16_L16, one particle per finest cell),
release v0.6 processor build, t = 0 -> 6, three runs: K4-ref (deck as is, cfl 0.25), K4-dt
(cfl_number 0.125), K4-src (particles/source_extrap = false). Mesh refinement A->B->C halves the
step with the cell and left the floor unchanged (entry 6), so [JUDGEMENT]:
- K4a: K4-dt's ||H||_2 at t = 2, 3, 4, 5 within 10 per cent of K4-ref (the step alone is not the
  floor). Refuted by a change above 10 per cent.
- K4b: K4-src's within 10 per cent of K4-ref as well. Refuted by a change above 10 per cent (then
  the extrapolated source is implicated).
- K4c: K4-ref repeats conv_ball's card member A (A-20261121-075926-d10c2c1/A, core_gauge
  build) to within 5 per cent in ||H||_2 at t = 2-5 (different build and card vs processor).
If K4a and K4b hold, the floor is independent of mesh, particle number, step and source timing,
which points at the initial data or the gauge, the next two candidates.

### Note to entry 4 (run A-20261124-140131-48c636c, fig_threshold_interp.png looked at)

The threshold on each mesh by linear interpolation of tau_det to 45 (no prediction; arithmetic on
entry-4 numbers): mesh B 0.41033, exact 0.41026 (difference 7e-5); mesh A 0.40829 (from first
detections of the guard-stopped members, difference -2.0e-3). Card time of the eleven closed scan
runs and P0L (manifests at finish): 7.32 card-hours in all (B members 0.25-0.83 each, C-R1.25 2.02,
A batch 0.16, P0L 0.77).

### Entry 5, partial outcome (run A-20261124-132016-ecf12c3, still running when the pause flag was found at 06:18 PST)

- G1 HOLDS: the processor restart from t = 44 stops at the guard at exactly t = 47.921875, cycle 3067,
  first non-finite cell MeshBlock 31 (level 4) at (-0.4375, -0.4375, -1.4375), as on the card: the
  blow-up is deterministic in the fields, not card round-off [VERIFIED].
- G2 (lapse_leak = 0 from t = 44): stops at the guard too, but 0.5 M later (t = 48.42, cycle 3099) and
  first at another place (MeshBlock 79, level 5, (0.031, -0.219, -0.219), near the centre). The
  relaxation is not the cause of the blow-up; it moves it [JUDGEMENT]. My "stops like G1" holds
  for the stop, not for time and place.
- G3 (alpha_exc 0.3): running (t = 45.9 at 06:19); read `G3/athena.log` and `G3/ball.guard.txt`, then
  `harness/bin/nrpic-run finish A-20261124-132016-ecf12c3`.
Entry 10 (K4) was NOT started: the pause flag appeared first. Start it with
`harness/bin/nrpic-run submit --kind scouting --gate G2 --package tracks/A-emd-pbh/threshold_ball --launcher local --cores 6 --parent A-20261121-075356-1ad4c81 --purpose "threshold_ball K4 (entry 10)" -- bash tracks/A-emd-pbh/threshold_ball/scripts/k4_floor.sh '$NRPIC_RUN_DIR'`
then k4_compare.py on its directory (registered).

## Entry 11, 2026-11-25 03:55 PST (lead of batch 17): judging C-d0.42 (T4, mesh-C half), before the analysis

C-d0.42 = A-20261122-173202-f98c79f ended DONE at tlim 51 (chain events.log: segment 17, job 5216,
"finished: time=5.100000e+01 cycle=13056", 2026-11-24 14:39 PST; queue entry q0012 done); closed with
`nrpic-run finish` this session. Judged against entry 1 as written, nothing changed: BH = found in at
least three consecutive searches spanning at least 5 m_AH and in every later search (dispersal = no
such run of searches by tlim); T4 mesh-C half: |ddet(C)| <= |ddet(B)|/2 = 0.0075 M and |dmmed(C)| <=
|dmmed(B)|/2 = 1.4e-3 (B-d0.42: +0.015, +2.8e-3, entry 4); refuted by C not halving B's errors. Also
read, no bound set before: T1's bounds for 0.42 (|ddet| <= 0.5, |dmmed| <= 1e-2), T6 (end state,
guard, constraint ratio, cost against the C-R1.25 1.87 s per cycle). Seen before the analysis (raw
status file, no measure computed): the finder's first success on C is at coordinate t = 45.906 (B:
45.875) and 163 of 1119 searches succeed. Analysis: `scripts/analyse.py --member C-d0.42 --member
B-d0.42` (registered below). Mesh-C bracket: C-d0.42 alone gives only the upper end (tau_det < 45
or not); the lower end needs C-d0.40 (queue q0014, prediction T7 of entry 8).

### Entry 11, note before the common-window measurement (no prediction: the figures were seen first)

fig_threshold_slice_or_finder.png and C-d0.42_horizon.png of A-20261125-115027-17b419e (looked at)
show that dmmed is taken over different windows on the two meshes: the exact same-slice mass exists
only where the tracked particles cover the horizon's shells (C: t 46.1-47.2 and 50.9-51, inside the
first-detection transient; B: 47.1-47.2, 48.2-48.8, 50.5-51). `scripts/t4_common.py` measures on the
line times both meshes share after t = 46.75 (line Misner-Sharp mass against the exact shell mass)
and compares the finder masses of C and B directly. This is a measurement to replace a median over
unequal windows; it is not a test of T4, which stays judged as written.

### Entry 11 outcome (analysis A-20261125-115027-17b419e, common window A-20261125-115550-fe60ff1; fig_threshold_slice_or_finder.png, C-d0.42_horizon.png, fig_t4_common.png looked at)

(A-20261125-115530-a4f7dcd, the first run of t4_common.py, returned NaN for C and the spacing of
the finder rows instead of the search interval: a defect of the script, fixed and rerun; kept on record.)

| member | persistent from t | tau_det | ddet | dmmed (unequal windows) | line MOTS vs shell, t >= 46.75 (median abs) | search interval | s/cycle | cr_max |
|---|---|---|---|---|---|---|---|---|
| B-d0.42 | 45.875 | 43.686 | +0.0153 | +2.8e-3 (n 21) | 5.2e-3 (18 times) | 0.0625 | 0.324 | 1.56 |
| C-d0.42 | 45.906 | 43.705 | -0.0135 | +2.36e-2 (n 37) | 2.1e-3 (16 times) | 0.03125 | 2.198 | 1.94 |

- Outcome by the rule: C-d0.42 forms a BLACK HOLE (found in every one of the 163 searches from
  t = 45.906 to 51, no isolated finds before; 5.1 M of searches, more than 5 m_AH = 2.0). Its
  tau_det 43.705 < 45, so on mesh C the member 0.42 lies on the BH side at t_end = 45 as on B and in
  the exact solution: the upper end of the bracket holds on mesh C, A_c(45) <= 0.42 [VERIFIED]. The
  lower end on C needs C-d0.40 (not run).
- T4 mesh-C half REFUTED as written: |ddet(C)| = 0.0135 against the bound 0.0075 (|ddet(B)| = 0.0153;
  the sign flips), and dmmed(C) = +2.36e-2 against the bound 1.4e-3. Neither error halved.
  Reading [JUDGEMENT]: (i) ddet on B is already below one search interval in proper time (0.0625 in
  coordinate time between searches on B), so the prediction asked for a halving below the
  resolution of the measure; (ii) dmmed is a median over the times where the exact same-slice mass
  exists, which differ between the meshes (C: inside the first-detection transient, 46.1-47.2;
  B: later), so the two medians do not measure the same thing. On the times both meshes share after
  t = 46.75 the line MOTS mass against the exact shell mass is 2.1e-3 on C against 5.2e-3 on B
  (ratio 0.41, a factor 2.4) and the finder masses of C and B agree within 3.3e-3 (after 46.75; 1.4e-2
  at the transient near 46.3). This is a measurement made after the figures were seen, not a
  prediction that held.
- Also read: C's first detection carries a larger excess over the exact shell mass at its radius
  than B's (+11.6 per cent against +2.1 per cent; line MOTS at t = 46: 8.5 against 0.6 per cent),
  falling below 1 per cent by t = 46.75. The excess is in the slice, as on B (finder and line MOTS
  agree). Cause not named.
- T6 for C: DONE at tlim 51, no guard stop, 2.20 s per cycle (C-R1.25 1.87), constraint ratio up to
  1.94 (> 0.1, as every member: C3 stays FAIL).
- Slice measures do halve: core trapping dtau mean -0.096 on C against -0.209 on B; turnaround
  dtau mean -0.027 against -0.054 (compare logs of A-20261125-115027-17b419e).

### Entry 8, withdrawn before its run (2026-11-25 04:20 PST, lead of batch 17)

Queue entry q0014 (a-cd040, C-d0.40 on mesh C, 14 card-hours asked) is removed from the shared
queue unrun: no item of stage/G2/CHECKLIST.md waits for the lower end of the mesh-C bracket (C7
passes on conv_ball; the bracket on mesh B equals the exact one, entry 4; C-d0.42 holds the upper
end on C, entry 11). T7 stays on record as a prediction not tested. The data set dc0p4C
(A-20261124-133456-2d00507) is kept for a later bracket-convergence run (G3 if wanted).

### Entry 5, outcome of G3 and of the whole test (batch 17; analysis A-20261125-120158-b76bfe3, fig_guard_g123.png looked at)

- G3 (particles/alpha_exc = 0.3 from the t = 44 restart) REFUTES my expectation "stops like G1": it
  reaches tlim 48.5 without a guard stop ("Terminating on time limit", athena.log), 0.58 M past G1's
  stop (47.92) and past G2's (48.42). So excising the particles earlier, while the lapse is still 0.3,
  removes the blow-up on mesh A at least to t = 48.5 [VERIFIED for this one restart; whether it cures
  or only delays it is not known beyond 48.5]. The abrupt excision near the collapsing lapse is now a
  candidate cause of the guard stop that a run could have refuted and did not [JUDGEMENT].
- In none of the three variants is the horizon persistent on mesh A: found in 5 (G1), 6 (G2), 9 (G3) of
  32-36 searches after t = 44, intermittently, first at 45.625 in all; G3's last success is 47.75 and
  every later search fails ("iteration limit reached without convergence of the mass"). The masses of
  the successful searches FALL with time (G3: 0.389 at 45.75 to 0.363 at 47.75), which an apparent
  horizon's area should not do: on M/16 the finder does not hold the horizon even where the run stays
  finite (as entry 4 saw: 4-5 per cent drift below the line mass).
- Consequence for the scan: mesh A stays outside the threshold bracket (T4's A half holds only as
  "no persistent horizon"); a mesh-A rerun with alpha_exc 0.3 would not give a persistent horizon by
  this evidence. Not queued.

### Entry 10, started (batch 17, 2026-11-25 04:05 PST)

K4 runs as A-20261125-120525-8fb946e (processors, detached, 6 cores: three members of 2 threads, v0.6
threaded build, tlim 5 as in k4_floor.sh; entry 10 names t = 2-5). Predictions K4a-K4c stand as
written. Judge with `scripts/k4_compare.py` on its directory (registered) after
`harness/bin/nrpic-run finish A-20261125-120525-8fb946e`.

## Entry 12, 2026-11-25 07:10 PST (lead of batch 19): answers to the fresh verifier of C18, predictions before the analysis

The verifier (stage/G2/VERIFIER-C18.md) reproduces classification, detection times and the bracket and does
not reproduce the mass medians of B-d0.42, B-d0.40, B-d0.35, C-d0.42 and conv_ball A. Decision 0040 items 2-3:
answer with a registered analysis; read found / not found only from horizon_status_0.txt. Script
`scripts/c18_answer.py` (all 15 members): status-file searches and persistence, stale summary rows, the finder
mass against three exact masses on the slice (committed smoothed sign change "lead"; shell of the outermost
trapped tracked particle "last"; the next tracked particle outward "next"), ddet under four interpolations.
Predictions [JUDGEMENT], written before the run:
- P12a: every persistence time of the READMEs and every classification is reproduced from the status files,
  and every BH member is found in every status row from its persistence start. Refuted by one difference.
- P12b: the committed convention over the rows the committed analysis used reproduces every README median to
  2e-4 (the READMEs were written from it).
- P12c: the README medians lie inside the bracket [median vs next, median vs last] for every member (the
  committed sign change is interpolated between those two particles). Refuted by a README median outside it;
  the verifier reports exactly that for B-d0.42, B-d0.40, B-d0.35, so P12c is at risk.
- P12d: ddet spread across the four interpolations at first detection is below 0.04 M on B and up to 0.1 M on
  C-d0.42 (verifier 5e). Refuted by a spread outside that.

K4 (entry 10) is judged after this entry with `scripts/k4_compare.py`; predictions K4a-K4c stand as written.
Note on naming: decision 0039 item 2(c) calls K4 "the test of the smoothed edge". K4 is not that test: it
varies the time step and the source extrapolation on the unsmoothed top hat (entry 10). The smoothed-edge
test (entry 7's candidate) has not been run.

### Entry 12 outcome (analysis A-20261125-151126-7f79a83; fig_c18_mass_bracket.png looked at; first attempts A-20261125-150848-401a271 and A-20261125-150943-69ea256 failed on a member without a status file and in the figure, kept on record)

- P12a HOLDS: every classification and persistence time is reproduced from horizon_status_0.txt, and every BH
  member is found in every search from its persistence start (B-d1.00 ... B-d0.40 from their first find; B-d0.35
  first find 57.3125, 14 isolated finds, persistent from 58.3125; C-d0.42 163 of 936 unique searches, all from
  45.90625; entry 11's "1119" counted rows repeated by restarts). conv_ball A, B, C and C-R1.25 have no status
  file (made before `<fastflow> diagnostics`); their summaries contain no repeated rows. A-d0.42 and A-d0.40:
  3 finds each, 16 of 19 summary rows are repeats of the last surface.
- P12b HOLDS: the committed convention over the rows the committed analysis used reproduces every README median
  (to 1e-5). For A-d0.42 those rows were 17 of which 14 were repeats: its -3.8e-2 is withdrawn (true finds: the
  committed convention -2.1e-2; bracket [-2.6e-2, -0.8e-2]); A-d0.40's -4.6e-2 likewise (bracket [-4.5e-2, -2.7e-2]).
- P12c REFUTED: the README medians lie OUTSIDE the bracket [median vs next particle, median vs outermost trapped
  particle] for cb-A (7.4e-3 vs [5.1e-3, 7.2e-3]), B-d0.42 (+2.8e-3 vs [-5.6e-3, -0.5e-3]), B-d0.40 (+3.2e-4 vs
  [-9.6e-3, -3.7e-3]), B-d0.35 (+2.4e-3 vs [-7.7e-3, +0.5e-3]), C-d0.42 (+2.36e-2 vs [-4.2e-3, +5.9e-3]) and both A
  members. The running median of 9 places the trapped surface inside the outermost trapped tracked particle where
  tau_p - tau_AH is noisy (near threshold and in C-d0.42's first-detection transient), lowering the exact mass.
  My brackets agree with the verifier's to 6e-4 (B-d0.42 [-5.4e-3, -0.05e-3], C-d0.42 [-3.9e-3, +6.5e-3]): the
  verifier's numbers stand, the README's near-threshold medians do not. The bracket width (median 1.1e-3 to
  9.9e-3 relative) is the resolution of this diagnostic; READMEs corrected to the brackets.
- P12d REFUTED: the ddet spread over the interpolations at the first find is up to 0.27 M on B (B-d0.40, counting
  the two bracketing particles) and 0.12 M on C-d0.42; over the three interpolations alone 0.02-0.08 M on B,
  0.058 M on C-d0.42, 0.001 M on conv_ball C. conv_ball's ddet orders become 1.2-1.5 (A->B) and 1.75-2.1 (B->C).
- T4 (entry 11) stays FAILED as written: |ddet(C-d0.42)| = 0.0135 (v2), 0.0133, 0.044 against 0.0075 under every
  interpolation; its mass half cannot be judged (bracket width 9.7e-3 > bound 1.4e-3).
- Time measure: at B-d0.42's first detection (coordinate 45.875) the core edge reads 43.76 M, the finder radius
  43.69 M, the outer comoving layers 46.52 M (verifier 46.50). The threshold is stated in the core edge's proper
  time (= synchronous time of the exact solution); read in the outer layers' time the code's bracket would move
  to (0.42, 0.45]. CHECKLIST C1 now names this.

### Entry 10 outcome, K4 (run A-20261125-120525-8fb946e finished; analysis A-20261125-150851-5545f8e, fig_k4.png looked at)

- K4a HOLDS: ||H||_2 of K4-dt (cfl 0.125) within 0.2 per cent of K4-ref at t = 1-5 (ratios 1.000, 1.000, 0.998,
  0.998, 0.998).
- K4b HOLDS: K4-src (no source extrapolation) within 0.8 per cent (1.000, 0.999, 1.007, 1.000, 1.008).
- K4c HOLDS: K4-ref (processors, v0.6 threaded build) equals conv_ball's card member A to 1e-3 at t = 1-5.
- ||H||_2 rises from 2.2 at t = 0 to 11 at t = 0.25 and falls to 0.5-0.9 by t = 2-5 in all four; ||M||_2 falls
  from 12.5. The floor is independent of mesh (entry 6), particle number (entry 7), location (entry 9), time step
  and source timing (this entry) [VERIFIED on member A]. Remaining candidates named in entry 10: the initial data
  (the top hat's density jumps, whose residual does not fall with the mesh) or the gauge.
- K4 is NOT the smoothed-edge test that decision 0039 item 2(c) refers to; that test has not run. Item C3 stays
  FAILED as written. Next test (prediction to be written before it): data set 3 with smoothed edges (prep_bh.py
  --edge-w) on meshes A and B, initial slice and t <= 5 on processors, ratio of section 3 at t = 0 and the norms.

## Entry 13, 2026-11-25 08:05 PST (lead of batch 20): the smoothed-edge test for C3 (decision 0040 item 6), before any run

What `prep_bh.py --edge-w` smooths [VERIFIED, conv_ball/scripts/prep_bh.py lines 45-70, expball/expball/model.py
lines 120-150]: only the OUTER edge of the ball (the C^4 taper at R_b; data set 3 already has half width
w = 4.25 - 4.0816 = 0.168 M). The density jumps of the compensated top hat at R1 (core edge) and R2 (end of
the underdense shell) are untouched by it. A test of "the floor comes from the density jumps" therefore needs
the core profile smoothed as well: expball's SmoothTopHat (C-infinity step of Delta from R1 to R2). At
delta_c = 1.5 with R1 = 0.65 R_b and R2 = 0.95 R_b that profile needs negative density in the step (expball
raises); R1 = 0.40 R_b is admissible (lowest local contrast -0.896). prep_bh.py gets `--profile smooth_tophat`
(this session; no breaks are declared for it). Members (delta_c = 1.5, H R_b = 0.7, M = 1, one particle per
finest cell, decks nest16_L16 = mesh A and nest32_L16 = mesh B, core-v0.7 threaded processor build):
- W ("--edge-w" literally): data set 3's top hat with outer half width w = 0.918 M (rm = 5.0; jumps kept);
- S (smoothed): smooth_tophat, R1 = 0.40 R_b, R2 = 0.95 R_b, the same outer taper (rm = 5.0).
Runs: the t = 0 slices of W and S on A and B; S on A evolved to t = 5 (two threads; K4-ref took 6923 s to
t = 5, so this session reads t <= ~2 and the next one the rest); S on B evolved as far as two threads allow
(read at the end of this session; it may be continued). Reference top-hat numbers: K4-ref
(A-20261125-120525-8fb946e, mesh A, processors) and conv_ball's card member B (line ratio at t = 0: 0.22 on
A, 0.11-0.20 on B, verifier VERIFIER-C18.md).

Prediction C3S [JUDGEMENT; a jump in rho and K_L leaves an O(1) residual on a band one cell wide, whose L2
norm falls only as dx^(1/2) for H and grows as dx^(-1/2) for M; smooth data should converge at the scheme's
order where resolved]:
- (a) t = 0: the section-3 line ratio ||H||/||16 pi E|| of S is below 0.1 on A and on B and falls from A to B
  by a factor of at least 2. Refuted by a ratio >= 0.1 on either mesh, or a fall by less than 1.5.
- (b) t = 0: W's ratio stays within 25 per cent of the top hat's on the same mesh (the outer edge is not the
  floor). Refuted by W below 0.75 of the top hat's.
- (c) t = 0: the volume ||M||_2 of S falls from A to B (the top hat's grew at order -0.8, entry 6). Refuted by
  growth.
- (d) evolution on A: S's line ratio stays below 0.1 at every output read (t <= 5 when complete) and its
  ||H||_2 is below K4-ref's by a factor of at least 3 at t = 1 and 2. Refuted by a ratio >= 0.1 at any output
  or a factor below 3.
Consequences fixed now: if (a), (c) and (d) hold, the floor of the top-hat members is named as the density
jumps (on the outputs read), and the review is asked to judge G2's constraint item on smoothed members as
0039 item 2(c) says; if (a) or (d) fails, the floor is not the jumps, and C3 goes to the review with the
failure on record.

### Entry 13, amendment 08:12 PST (before any AthenaK run; the data run A-20261125-160221-b68396f FAILED)

The data run failed for both members: expball requires the core support inside the envelope, R2 <= R_b - w
(model.py line 317). So `--edge-w` on data set 3 (R2 = 0.95 R_b) is bounded by w <= 0.05 R_b = 0.204 M, against
0.168 M already: member W cannot be built, and prediction (b) is withdrawn untested (on record). Members now:
- S1: smooth_tophat, R1 = 0.40 R_b, R2 = 0.95 R_b, outer edge as data set 3 (rm = 4.25, w = 0.168 M): the inner
  jumps removed, the outer edge kept (on mesh A the edge at 4.25 M lies where cells are M/2, so w = 0.168 M is
  a third of a cell there, close to a jump);
- S2: smooth_tophat, R1 = 0.30 R_b, R2 = 0.80 R_b, outer half width w = 0.80 M (`--edge-w 0.8`, rm = 4.882):
  both smoothed (R1 = 0.40 with R2 = 0.80 needs negative density).
Predictions (a), (c) now apply to S2 (both edges smooth) and are stated for S1 as well; (d) applies to S2.
Added: (e) S1's t = 0 ratio lies between the top hat's and S2's; if S1 is as low as S2, the inner jumps carried
the floor, if S1 is as high as the top hat, the outer edge did. Refuted only in the sense that it names which.

### Entry 13, first outcome at t = 0 (data A-20261125-160436-462452d, runs A-20261125-160633-594a474 phase 1, analysis A-20261125-160849-8c01b54, fig_edge.png looked at)

Line ratio ||H||/||16 pi E|| at t = 0 (top hat / S1 / S2): mesh A 0.278 / 0.185 / 0.134; mesh B 0.174 / 0.146 / 0.116.
- (a) REFUTED: S2 (both edges smooth) stays above 0.1 on both meshes and falls from A to B by 1.15 only.
- (c) HOLDS, strongly: volume ||M||_2 of S2 falls from 3.64e-2 (A) to 6.1e-4 (B), a factor 60, while the top
  hat's grows (12.5 to 21.4); S1 (outer edge kept) 2.91 to 0.66. The momentum-constraint floor at t = 0 IS the
  jumps (inner and, above all, the outer edge) [VERIFIED on two meshes].
- (e) S1 lies between the top hat and S2 on both meshes: the inner jumps carry 0.09 of A's 0.278, the outer edge
  0.05, and 0.13 (A) / 0.12 (B) remain with smooth data.
- Volume ||H||_2 at t = 0: top hat 2.18 / 0.86 (A / B), S2 0.31 / 0.12: smoothing lowers it 7 times, and both fall
  by 2.5 from A to B.
- Where the remainder sits (panel c, t = 0, x line): |H| ~ 1e-8 inside the finest level (x < 0.9) on both meshes,
  a spike of ~1e-1 at the finest level's boundary (x = 1), and 1e-2 to 1e-1 on the levels of spacing >= M/8
  (x > 1 on A, x > 2 on B), for the top hat and for S1, S2 alike. Cause not named.
(d) waits for S2-A's evolution (running). S1-A's evolution is stopped by hand (PID 2597153, at its first cycles,
08:10 PST) to free one core for test D below; S1's t = 0 slices are kept.

### Entry 13, prediction D (before the runs): is the t = 0 remainder the deposit's or the metric's?

S2's slice on mesh A (nlim = 0) three more times: D-cic (deposit_shape = cic, no cloud compensation:
deposit_comp_c = deposit_comp_c2 = 0), D-pcs0 (pcs without compensation), D-ref (as S2-A0, a repeat).
[JUDGEMENT] If the remainder on the coarse levels is the deposit's (the cloud of one particle per local cell),
changing the cloud or switching off its compensation changes the line ratio by more than 30 per cent and |H| on
x in [1.2, 4] by more than a factor 2; if it is the metric side (table interpolation, finite differences of psi on
cells of M/8 to M/2), both stay within 10 per cent. D-ref repeats S2-A0 to 1e-12 (processors are reproducible).
Refuted (for the deposit reading) by changes below 10 per cent; neither reading named for 10-30 per cent.

### Entry 13, outcome of test D (run A-20261125-161039-cb046d7, fig_edge_d.png looked at): the deposit reading HOLDS

- D-ref repeats S2-A0 exactly (ratio 0.13381 both): processors reproducible, as predicted.
- D-cic (CIC, no compensation): line ratio 0.0064 at t = 0 (0.048 of S2-A0's 0.134); rms of H on x in [1.2, 4]
  0.052 of S2-A0's; inside the finest level |H| ~ 5e-10. D-pcs0 (PCS without compensation): ratio 0.089 (0.67),
  coarse rms 0.61. Both changes exceed 30 per cent: the remainder at t = 0 is the deposit's [VERIFIED, mesh A, t = 0].
- Where (panel b): the PCS deposit (with and without compensation) puts spikes into 16 pi E at the boundary of the
  finest level (x = 0.9-1.3: 0.33 to 0.61 against the smooth 0.44) and wiggles at x = 2 and 2.4; CIC is smooth
  there. Level boundaries sit at the same physical radii on every mesh of the series, which is why this part of
  the floor did not fall with the mesh (entry 6) or with the particle number (entry 7).
So at t = 0 the C3 floor is the density jumps of the top hat PLUS the PCS cloud at the refinement boundaries;
smooth data with a CIC cloud meet the bound by a factor 16 on mesh A. Whether that holds during the evolution is
test F.

### Entry 13, prediction F (before its runs): smooth data with the CIC cloud, evolved

S2 with `deposit_shape = cic`, `deposit_comp_c = deposit_comp_c2 = 0` (everything else as conv_ball's decks), meshes
A (to t = 5, one thread) and B (t = 0 slice, then to t = 1, two threads); S2-B with PCS (two threads, at cycle 0)
is stopped by hand to free its cores (PID 2597154, 08:12 PST); S2-A with PCS continues (the PCS twin of F on A).
[JUDGEMENT] F1: S2-cic's line ratio at t = 0 is below 0.02 on A and on B and falls from A to B. F2: on A it stays
below 0.1 at every output to t = 5, with ||H||_2 at t = 1 and 2 at least 3 times below K4-ref's and below the PCS
twin S2-A's. Refuted by a ratio >= 0.02 at t = 0, a rise from A to B, or any output >= 0.1 (F2). If F1 and F2 hold
(F2 is read by the next session), C3's floor is named: the top hat's jumps and the PCS cloud at level boundaries,
and the review is asked to judge C3 on smooth members with the CIC cloud (0039 item 2(c)); a change of the
deposit is then a request to the review, not a bound moved.

### Entry 13, outcome F1 (run A-20261125-161154-62ce3dc phase 1, analysis A-20261125-161248-eecc672, fig_edge.png looked at): HOLDS

S2 with the CIC cloud at t = 0: line ratio 6.36e-3 (A) and 5.78e-4 (B), a fall by 11 (order 3.5); volume ||H||_2
1.79e-3 to 1.09e-4 (16.4, order 4.0); volume ||M||_2 as with PCS (3.64e-2, 6.1e-4: the momentum constraint does not
see the cloud at t = 0). Smooth data with the CIC cloud meet the bound by factors 16 (A) and 170 (B) and converge
at fourth order at t = 0 [VERIFIED, two meshes]. F2 (evolution) runs: S2c-A to t = 5 (1 thread), S2c-B to t = 1
(2 threads), the PCS twin S2-A to t = 5 (2 threads); first reading of S2-A (PCS) to t = 0.25: ratio 0.134 -> 0.08,
volume ||H||_2 0.31 -> 0.7 (the top hat's goes 2.2 -> 12 in the same transient).
Judgement of C3 under decision 0039 item 2(c), as far as this session can: the floor of the top-hat members comes
from the density jumps and from the PCS deposit at the refinement boundaries, not from the evolution scheme
[VERIFIED at t = 0 on meshes A and B; F2 decides for t <= 5]. C3 stays FAILED as written for the members run so far.
If F2 holds, the review is asked to judge G2 on smooth members with the CIC cloud; the scan itself would have to be
rerun with them before G3 (the top-hat threshold scan carries the PCS floor).

### Entry 13, outcome F2 on mesh A so far (partial reading A-20261125-165215-e3fe168 of runs still going; fig_edge.png looked at): REFUTED

S2 with CIC on M/16 (S2c-A, read to t = 1.25): line ratio 0.0064 (t = 0), 0.050 (0.25), 0.098 (0.5), 0.097 (0.75),
0.129 (1.0), 0.156 (1.25): above 0.1 from t = 1. F2 is refuted on its first clause. Its other clauses hold so far:
volume ||H||_2 at t = 1 is 0.038, 57 times below K4-ref's (2.20) and half the PCS twin's (0.076). The PCS twin S2-A
rises to 0.53 at t = 4 (0.62 by 4.75), above the top hat's 0.39-0.45 there. So the evolution itself builds a
residual of order 0.1-0.6 of the source within one to five M on M/16, whatever the data and the cloud; the initial
data and the deposit set only the t = 0 value. Whether this part falls with the mesh is what S2c-B (M/32, to t = 1)
tells; it was at t = 0.08 when this was written. No cause is named for the growth.
C3 under 0039 item 2(c): the smoothed members do NOT meet the bound during the evolution on M/16; unless S2c-B shows
the violation falling with the mesh at a rate that would meet 0.1 on a mesh the track can run, the review decides
with the failure on record. "A violation that does not fall with the mesh is a defect to be explained": the
mesh leg (S2c-B) is the deciding run.

## Entry 14, 2026-11-25 18:21 PST (lead of batch 23): the mesh leg of the smoothed-edge test, prediction before S2c-B is read

S2c-B (S2, CIC cloud, mesh B = M/32) ended at t = 1 (run A-20261125-161154-62ce3dc, exit 0 at 10:59 PST; its
outputs after t = 0.08 have not been read). S2c-A (M/16) line ratios from A-20261125-165215-e3fe168: 0.050 (t = 0.25),
0.098 (0.5), 0.097 (0.75), 0.129 (1.0). Reading: `edge_compare.py` with the same extras (registered), the x-line
ratio of SCOPE section 3 and the volume norms.
Prediction G [JUDGEMENT]: the residual the evolution builds is truncation error of the smooth solution, so it falls
with the mesh: S2c-B's line ratio at each of t = 0.25, 0.5, 0.75, 1.0 is at most half of S2c-A's (order >= 1),
and below 0.1 at t = 1. Refuted if B/A > 0.5 at any of the four times (then the growth does not fall with the mesh
at first order: under 0039 item 2(c) a defect to be explained, not a bound to move). If the order is >= 1, C3 is
stated as "the smoothed member converges during the evolution, at order p, and meets the bound on M/32 to t = 1";
the bound on M/16 stays violated and G2 is judged by the review on that record.

### Entry 14, outcome G (S2c-B closed with A-20261125-161154-62ce3dc; analysis A-20261126-022624-c663e0f, fig_edge.png looked at): REFUTED

Section-3 x-line ratio, S2 with the CIC cloud, M/16 (S2c-A) against M/32 (S2c-B):
t = 0: 0.0064 / 0.00058 (B/A 0.091, order 3.5); 0.25: 0.0502 / 0.0178 (0.354, 1.5); 0.5: 0.0978 / 0.0467 (0.477, 1.07);
0.75: 0.0966 / 0.0761 (0.788, 0.34); 1.0: 0.1294 / 0.1011 (0.781, 0.36). Volume ||H||_2: 0.25: 0.0552 / 0.0030 (order
4.2); 0.5: 0.0415 / 0.0067 (2.6); 1.0: 0.0383 / 0.0203 (0.92). G's first two times hold; from t = 0.75 the line ratio
falls only at order ~0.35 and S2c-B is at 0.101 at t = 1: G is REFUTED. The figure shows S2c-B catching up with S2c-A
by t = 1, and on M/16 every member (top hat, PCS twin, CIC) converging to the same 0.4-0.6 by t = 3-5, whatever the
data and the cloud.
C3 under 0039 item 2(c): the violation the evolution builds falls with the mesh, but at order ~0.35 against the
scheme's 4; extrapolated, 0.1 at t = 4-5 would need a mesh more than a hundred times finer. It is a defect to be
explained, not a bound to be moved. C3 stays FAILED; the gate review decides with the failure on record. Not named:
the cause. Untested candidates [TO VERIFY]: the particle sampling at fixed particles per cell (the top hat's floor
was flat in particle number at t <= 4, K2; the smooth CIC member's was not tested), the outer taper, the gauge
(1+log with Gamma-driver) in the matter region. The next test that could fail is the particle-number leg of S2c-A
(x8 particles, M/16, to t = 2, processors, about 3 h on one core): prediction first, next session.

## Entry 15, 2026-11-25 18:52 PST (lead of batch 23): the particle-number leg of the smooth CIC member, before any run

Why: the residual the evolution builds on the smooth CIC member falls with the mesh at order ~0.35 only (entry 14).
0039 item 2(c) asks whether it falls "with the mesh or with the particle number". S2c-A and S2c-B both have one
particle per cell of their local level (nestA, nestB: SUB = 1), so a sampling (shot-noise) part of the deposited source
would not fall with the mesh at fixed particles per cell.
Run (processors, detached; script `scripts/edge_n8.sh`): data S2 on lattice nestA8 (SUB = 2: eight particles per
cell, conv_ball's A-N8 lattice) with prep_bh.py as edge_data.sh; member S2c-A8 = S2c-A with that lattice (mesh M/16,
CIC, no compensation, release v0.6 threaded build as S2c-A), t = 0 slice and evolution to t = 2, two threads.
S2c-A's line ratio for comparison (A-20261126-022624-c663e0f): 0.0064 (t = 0), 0.050, 0.098, 0.097, 0.129 (t = 1),
0.192 (1.5), 0.245 (2.0).
Prediction H [JUDGEMENT]: the floor is not sampling noise (the top hat's was flat in particle number at t <= 4, K2):
S2c-A8's line ratio at t = 1, 1.5 and 2 lies within 20 per cent of S2c-A's (0.103-0.155, 0.154-0.230, 0.196-0.294),
and its t = 0 ratio changes by less than a factor 2 from 0.0064. Refuted if the ratio at t = 1-2 falls by a factor
1.5 or more (then a sampling part is named as a candidate, to be tested at x64); a rise by more than 20 per cent is
also a refutation (then x8 adds a defect of its own). Read with edge_compare.py --extra S2c-A8=<run>/S2c-A8.

### Core's answer on the PCS deposit at refinement boundaries (received 2026-11-25 18:46 PST; core run core-20261126-022953-21b8455)

Core: a property of the deposit rule, not a coding defect [core's VERIFIED: code equals an emulation of the
documented rule to 1.1e-15]. A uniform lattice does not stay uniform across a level face (TSC +18.75/-12.5 per cent,
PCS +20.8/-14.6/-12.5 per cent in the first cells); CIC at cell centres is exact on both levels (our factor of
twenty at t = 0); the compensation enlarges the PCS error 1.8-fold and is not conservative across a level face
(+0.13 per cent of the mass; core NEXT_SOURCE item 0b); a level cap does not make it exact (one particle per local
cell has a seam that any cloud wider than its cell sees). Recommendation: CIC without compensation for the initial
slice. This explains the t = 0 floor of entry 13 (test D); it does not explain the evolution's floor (entries 13, 14),
which no cloud removed. For entry 15 (x8 particles, CIC): with SUB = 2 the lattice still changes spacing at the faces;
CIC clouds lie within their cells, so no seam term is expected at t = 0 [JUDGEMENT].

### Entry 15, outcome H (S2c-A8 closed completed with A-20261126-024922-97a2f14; analyses A-20261126-212216-967f547 and, with the members drawn, A-20261126-212340-4ea9fb2; fig_edge.png of the second looked at)

Section-3 x-line ratio ||H||/||16 pi E||, S2 with the CIC cloud on M/16, one particle per local cell (S2c-A) against
eight (S2c-A8): t = 0: 0.0064 / 0.0609; 0.25: 0.050 / 0.055; 0.5: 0.098 / 0.122; 0.75: 0.097 / 0.108; 1.0: 0.129 /
0.140 (+8 per cent); 1.5: 0.192 / 0.195 (+2); 2.0: 0.245 / 0.256 (+4). Volume ||H||_2 at t = 0, 1, 2: 0.0018 / 0.0193,
0.0383 / 0.0412, 0.0824 / 0.0656.
- The evolution clause of H HOLDS: at t = 1, 1.5 and 2 the x8 ratio lies within 20 per cent of S2c-A's (inside
  0.103-0.155, 0.154-0.230, 0.196-0.294); it neither falls by 1.5 nor rises by more than 20 per cent. In the figure
  (panel a) the green x8 curve lies on the yellow x1 curve from t = 0.5 on.
- The t = 0 clause is REFUTED: the ratio rises 9.6-fold (0.0064 -> 0.0609), not "less than a factor 2". Panel (c)
  shows where: S2c-A80's residual is ~1e-5 inside the ball (x < 0.9), where S2c-A0's is ~1e-10; it is not at a level
  face. Reading [JUDGEMENT]: the data are solved for the density at cell centres; eight CIC sub-particles at h/4
  from the centres deposit the density smoothed by O(h^2) (szekeres entry 8, P22: (3/32) h^2 d^2/dx^2), so the source
  differs from the solved one inside the matter. The prediction leaned on core's "no seam term is expected at t = 0"
  and missed the interior smoothing term. By t = 0.25 the two members agree to 10 per cent: the evolution erases it.
C3 under decision 0043 item 1(a), the cause of the floor: the run that could have shown a sampling part did not
(x8 particles leave the evolution's floor unchanged to 2-8 per cent at t = 1-2), so particle sampling at fixed
particles per cell is EXCLUDED as the cause. The mesh leg (entry 14) gave order ~0.35 only. No run has shown the
cause: the floor is stated as UNEXPLAINED. Candidates left untested [TO VERIFY]: core's two deposit defects at level
faces (the compensation pass not conservative across a level face, 0.13 per cent of a line sum; deposit_fine_shape
with CIC not inert there; decision 0043 item 1(a)), the outer taper, the gauge in the matter region. Core fixes the
two defects in a source session after 2026-11-27 (decision 0043 item 4); C3 is retested on the fixed build then
(S2c-A and S2c-B on M/16 and M/32 to t = 1, the same reading). C3 stays FAILED as written.

## Entry 16, 2026-11-26 15:37 PST (lead of batch 31): C3-F, the constraint floor in the first 0.25 M, before any run

Gate G2 is NOT passed (decision 0047); condition (a) asks for the cause of the floor. The gate review (section 5, item
1) lists, first, H written every cycle over the first 0.25 M of S2c-A. Read before writing this: S2c-A's volume history
(A-20261125-161154-62ce3dc, ball.z4c.user.hst) has H-norm2 1.79e-3, 5.52e-2, 4.15e-2, 3.00e-2 at t = 0, 0.25, 0.5,
0.75 (a thirty-fold rise in 16 cycles, then a decay) and M-norm2 3.64e-2 at t = 0 (twenty times H), 1.72e-2 at 0.25.
Run C3-F: S2c-A exactly as edge_cic.sh ran it (v0.6 threaded build, one thread, deck nest16_L16, CIC, S2 data of
A-20261125-160436-462452d, lattice nestA) to t = 0.25 with the history and the con/tmunu x-line tables every cycle
(dt = 0.015625 = the step). Reader: scripts/c3_first_step.py (section-3 line ratio as edge_compare.py; the same line
ratio for the momentum constraint, ||M_x|| / ||8 pi S_x||; volume norms from the history).
- CF0 The rerun repeats S2c-A at t = 0.25 to the printed digits (processor runs are byte-reproducible with the same
  build and thread count). Refuted otherwise (then nothing below is read against S2c-A).
- CF1 At t = 0 the momentum constraint on the x line is small against its source, ||M_x|| / ||8 pi S_x|| < 0.1 (the
  format-2 table carries the exact extrinsic curvature of the expanding ball; H at t = 0 is 0.0064 of its source).
  Refuted if >= 0.1: then the data violate the momentum constraint at t = 0 and the floor has a candidate cause that
  does not depend on the mesh (data, not evolution).
- CF2 The volume H-norm2 rises smoothly over the 16 cycles (cycle 1 below 0.01, about linear in t), not as a jump in
  the first step (at least half of the rise, H-norm2 >= 0.028, at cycle 1 or 2). A jump would place the cause in a
  mismatch at t = 0 of data, source or gauge that the first update exposes; a linear rise places it in a source term
  of the evolution equations acting from t = 0 (for example a momentum-constraint violation, CF1).
Neither outcome names the cause alone; the reading goes to core with the deposit-fix retest (decision 0047 item 2(a)).

### Entry 16, outcome C3-F (run A-20261126-234222-dbf8624 completed, 16 cycles, 251 s on one core; reader A-20261126-234642-8a4784b; fig_c3_first_step.png looked at) - 15:48 PST

- CF0 HOLDS: at t = 0.25 the rerun equals S2c-A to the printed digits (line ratio 0.05018, |H| 3.979e-2, |M_x| 1.763e-2,
  volume H-norm2 5.52260e-2).
- CF1 REFUTED as written, and the prediction's normalization was wrong: the deposited S_x on the x line is exactly zero
  at t = 0 (the dust is at rest in the data's coordinates), so ||M_x||/||8 pi S_x|| is undefined at t = 0 (1118 after
  one step, 6.0 at t = 0.25, 3-4 from t = 0.5 to 5). The momentum residual at t = 0 (volume 3.64e-2, twenty times H) is
  NOT a data mismatch in the continuum: it falls 60-fold from M/16 to M/32 (S2c-B: 6.11e-4; same history files,
  A-20261125-161154-62ce3dc). Panel (c): at t = 0 it sits at x ~ 1.5-5 with alternating sign (the taper and level faces
  [JUDGEMENT on the figure; not localized by a run]).
- CF2 HOLDS: no jump in the first step. Volume H-norm2 per cycle: 1.79e-3, 6.61e-3, 1.50e-2, 2.28e-2, 2.70e-2 (cycle 4),
  then DOWN to 1.68e-2 (cycle 8) and up again to 5.55e-2 (cycle 15); M-norm2 falls from 3.64e-2 to 1.05e-2 (cycles 5-6)
  while H rises, and rises while H falls: the t = 0 momentum residual is converted into H over ~0.06 M and the two
  exchange with a period of ~0.2 M (constraint propagation).
Reading [JUDGEMENT, from this run and the two history files]: the early rise of H (t < 0.5) is the propagation of the
t = 0 momentum residual and converges fast (M(0) 60-fold, H(0.25) 18-fold from M/16 to M/32: 5.52e-2 to 3.00e-3). The
floor that fails C3 is a different component: on M/32 H grows steadily from 3.0e-3 (t = 0.25) to 2.0e-2 (t = 1) while
the initial transient has died, and A and B differ by only 1.9 at t = 1. So the cause of the floor is NOT in the initial
slice; it is a source acting during the evolution (deposit, gauge or their coupling), consistent with K4 (step and
source timing excluded) and K3 (not localized). The test that separates deposit from gauge next [TO VERIFY]: the same
member with the particles frozen (or test particles: zero_mass) is not a constraint test; instead a member with the
1+log lapse and Gamma-driver shift replaced by geodesic slicing and zero shift to t = 1 on M/16 and M/32 (where the
exact solution is known on the comoving slice), the cheapest run that could exonerate or convict the gauge.
C3 stays FAILED as written; this narrows the cause but does not name it (decision 0047 item 2(a)).

## Entry 17, 2026-11-26 15:51 PST (lead of batch 31): C3-G, the smooth member with the gauge frozen, before the run

C3-F placed the floor in a source acting during the evolution. Szekeres dust in geodesic slicing (particles at rest on
their cells, no gauge dynamics) converges at second to fourth order in H (szekeres entries 11-14), the ball in 1+log
with a Gamma-driver shift does not. Run C3-G: S2c-A exactly as C3-F (v0.6 threaded build, deck nest16_L16, CIC, S2
data, lattice nestA) to t = 1 with the gauge frozen: lapse_oplog = 0, lapse_advect = 0, lapse_leak = 0 (the lapse stays
at its table value), shift_Gamma = 0, shift_eta = 0, shift_advect = 0 (shift stays zero); four threads; outputs every
0.25 as in S2c-A. Reader: c3_first_step.py against S2c-A.
- G1 If the floor is made by the gauge dynamics or by particles moving across cells (both absent or much reduced when
  the slice follows the dust), the x-line ratio at t = 1 falls below 0.05 (S2c-A: 0.129) and the volume H-norm2 at
  t = 1 below 1.5e-2 (S2c-A: 3.83e-2). Prediction [JUDGEMENT]: it does fall, to below 0.05, because Szekeres in the same
  code and the same deposit converges.
- Refuted if the ratio at t = 1 stays within 30 per cent of 0.129 (then neither the gauge nor the motion across cells
  makes the floor, and the deposit/source coupling of a static particle set or the evolution system itself is left).
A fall does not separate gauge from motion across cells; a second member (frozen lapse, live shift) would.

### Entry 17, outcome C3-G (run A-20261126-235005-d58354f completed, 64 cycles, 247 s on four threads; readers A-20261126-235421-58014f6 and, with profiles, A-20261126-235445-452a93a; fig_c3_first_step.png looked at) - 15:58 PST

- G1 REFUTED: with the lapse frozen at its table value and the shift zero, the x-line ratio at t = 1 is 0.210 (S2c-A:
  0.129), i.e. 62 per cent HIGHER, outside the 30 per cent band and in the wrong direction; per 0.25: 0.072, 0.087,
  0.151, 0.210. The volume H-norm2 grows to 0.65 at t = 1 (S2c-A 0.038). The deposited S_x on the line stays at round-off
  (M_x/8 pi S_x ~ 5e14): the particles stay at rest on the grid, as in the Szekeres runs.
- Panel (d) at t = 1: on the x line |H| inside the matter (x < 5) is 1e-3 to 1e-2 in both members, about the same
  profile; the larger volume norm of the frozen member is not on the line [JUDGEMENT on the figure; where it sits off the
  line is not read].
Reading [JUDGEMENT]: neither the gauge dynamics (1+log, Gamma-driver, lapse relaxation) nor the motion of particles
across cells makes the floor on the line: it is there with the particles at rest and the gauge frozen. What differs from
the Szekeres runs, which converge with particles at rest: the nested refinement levels inside the matter, the vacuum
exterior with its outer boundary, and the ball's edge. The next test that could fail is therefore the gate review's
third: a member without level faces in the matter (frozen gauge keeps it cheap on processors), prediction first.
Figure defect noted: the four-panel layout crowds the titles and legends (readable; not a data defect).
C3 stays FAILED as written.

## Entry 18, 2026-11-27 16:42 PST (lead of batch 34): what C3-G could not separate, which tests can, and OH before it runs

Re-reading C3-G (entry 17) before any new run. With the lapse frozen at its table value and the shift zero, the
particles stayed at rest on the grid (deposited S_x at round-off), so the deposited source per coordinate volume did
not change, while the geometry (gamma_ij, K_ij) kept evolving under it. That is a consistent Einstein-dust state only
if the table lapse is geodesic and the code divides the fixed coordinate density by the current sqrt(gamma) at every
step; any inconsistency between the frozen matter and the evolving metric (for example the lapse of the table not
being exactly geodesic for the dust, or the source taken against a metric of another time) makes the Bianchi identity
fail, and the constraints then grow by construction. So C3-G's floor (0.21 at t = 1) is what the test makes whatever
the cause, and it could not exonerate the gauge, the motion across cells or anything else: its "neither ... makes
the floor" (entry 17 reading, decision 0047 item 6) is WITHDRAWN as a reading [JUDGEMENT; the outcome numbers stand].
Tests that can separate causes:
1. OH, offline H on the x line from the run's own adm (gamma_ij, K_ij) and tmunu (E) tables under spherical
   symmetry (the ball is spherical; the line runs at y = z = h/2 of each level): separates "the fields violate the
   constraint" from "the diagnostic (con_H from the Z4c variables, Theta, the timing of E) reports a violation the
   fields do not have". No new run: existing tables of S2c-A (M/16) and S2c-B (M/32), A-20261125-161154-62ce3dc.
2. A member with the matter inside one refinement level, with live gauge and moving particles (the real dynamics),
   against its nested twin at the same finest spacing: separates the level faces (core's two deposit defects, and
   the ripple core says stays) from everything else. Cheap only at a coarse finest spacing (the matter reaches
   r = 4.9, so one level over |x| < 8 at M/4 is 64^3 cells); not run this session (time), specified here.
3. Core's faces-finder build (deposit fixes at level faces, branch core/faces-finder, scouting) on S2c-A/S2c-B:
   separates the two fixed defects from the rest; processors, prediction first, next session.
4. Geodesic slicing with LIVE particles (lapse 1, shift 0, particles pushed): a consistent gauge in which the dust
   stays comoving if the data are comoving; exonerates or convicts the 1+log/Gamma-driver gauge.
Prediction OH [JUDGEMENT]: on the x line, in the matter away from level faces (0.15 < r < 4.5, two cells off each
face), H_off = 3R + K^2 - K_ij K^ij - 16 pi E recomputed from the tables (fourth-order local fits within each level)
agrees with the code's con_H: at t = 0.5, 0.75 and 1.0 the rms of (H_off - con_H) is below 0.3 x the rms of con_H on
both meshes, and the reader's own error (read from t = 0, where con_H is ~1e-10 inside the ball) is below 0.1 x the
rms of con_H at t = 1. Then the floor is in the fields. Refuted if H_off is below 0.3 x con_H (rms) at t >= 0.5 on
both meshes while the reader check at t = 0 passes: then the diagnostic is implicated (the history norm and the
line ratio report a violation the ADM fields do not carry). Undecided if the reader error at t = 0 exceeds 0.1 x
con_H(t = 1).

### Entry 18, a reading made while testing the OH reader (16:45 PST), and prediction OB before its run

While testing offline_h_line.py (first attempt, unregistered, scratch/A-emd-pbh/tmp/oh_test: mesh A NaN at the first
row, mesh B reader error 6.5e-4 at t = 0, i.e. about half of con_H at t = 1, so OH as specified is UNDECIDED on B and
the reader needs a fix before it is registered) I split the section-3 line ratio (edge_compare.py's weight x^2 dx over
0 < x < 16) into r < 4.5 (matter), 4.5-6.5 (edge, taper) and > 6.5 (vacuum). Read from the registered tables of
A-20261125-161154-62ce3dc (to be re-run as a registered analysis, R-split): at t = 1 the matter part is 0.059 (M/16)
and 0.016 (M/32), falling at order 1.9; the vacuum part is 0.092 and 0.099, not falling; on M/32 at t = 1 the vacuum
part is 0.099 of the 0.101 total, almost all of it at 13 < x < 16, next to the outflow faces at |x| = 16; on M/16 at
t = 5 the vacuum part is 0.57 of the 0.60 total, spread over 10 < x < 16. The vacuum part is 1e-17 at t = 0 and
present at 13-17 by t = 0.25, before anything from the ball (r = 4.9) could reach it at the gauge speeds: it enters
at the outer faces. Candidate named for the floor of the line ratio [JUDGEMENT until OB runs]: the outflow (copy)
outer boundary of the Z4c fields at |x| = 16 in the vacuum exterior of the expanding ball, weighted by x^2 in the ratio;
inside the matter the residual converges.
Prediction OB [JUDGEMENT]: S2c-A rerun on the deck nest16_L32 (outer faces at |x| = 32; levels inside |x| < 16 equal
to nest16_L16's, so the same table and particle file; release v0.6 threaded build as S2c-A, two threads (byte-identical to four is not required), live gauge,
to t = 2) gives, on 0 < x < 16 with the same weight and normalization: the part 13 < x < 16 below 0.1 x S2c-A's at
t = 1 and 2 (S2c-A: 0.083 + 0.038 at t = 1); the matter part (x < 4.5) within 25 per cent of S2c-A's (0.059 at t = 1,
0.076 at t = 2); and the total over 0 < x < 16 below 0.5 x S2c-A's (0.129, 0.245). Refuted if the 13-16 part at
t = 1 is above 0.5 x S2c-A's: then the vacuum violation is made in the exterior mesh itself (coarse levels, the face
at 7.8, the gauge), not at the outer faces. If OB holds, the SCOPE section-3 ratio as computed so far measures mainly
a boundary artefact far from the matter, and the remedy to test next is the outer faces (L32 or core-v0.6's
`ghost_falloff`/`sbc_variant = nonwave`), not the deposit; the matter part still has to be shown below 0.1 at
detection in the bracket members.

### Entry 18, outcome R-split (run A-20261128-004947-8fc6ba9, completed; fig_ratio_split.png looked at) - 16:52 PST

The reading above, now registered and extended to the bracket members (whole-line weight x^2 dx, E over the same line;
the squares of the four parts add to the square of the total; the gate review's ratio "outside the finder radius" at
detection is a different normalization and is not recomputed here):
- S2c-A (M/16, outer faces 16): total 0.129 / 0.245 / 0.601 at t = 1 / 2 / 5, of which the outermost cells (13-16)
  0.091 / 0.214 / 0.486 and the vacuum 6.5-13 0.014 / 0.040 / 0.306; matter (x < 4.5) 0.059 / 0.076 / 0.171.
- S2c-B (M/32): total 0.101 at t = 1, outermost cells 0.099, matter 0.016, edge 0.012. The matter part falls from M/16
  to M/32 by 3.7 at t = 1 (order 1.9); the outer part does not fall (0.091 -> 0.099).
- C3-G (frozen gauge): matter 0.174 at t = 1 (three times S2c-A's 0.059): the frozen test raises the residual in the
  matter, as entry 18 argued it must.
- B-d0.42, B-d0.40 (top hat, PCS, mesh B, outer faces 32, the bracket members): matter 0.13 at t = 0 (the top hat and
  the PCS seam, entry 13), then 0.05-0.33; the outermost cells (13-32) dominate from t ~ 3 to ~42 with 0.5-1.4 of the
  whole-line E norm (yellow curves), and fall to 0.07-0.14 at t = 45 only because E rises in the collapsing core.
Reading [JUDGEMENT; OB is the run that can refute it]: the line ratio that fails SCOPE section 3 in every member is
dominated during the evolution by a constraint violation in the outermost cells next to the outflow faces, which does
not converge with the mesh; inside the matter the smooth CIC member converges (0.059 -> 0.016 at t = 1) and stays far
below 0.1 on M/32, while the top-hat PCS bracket members carry their own matter residual of 0.1-0.3. Two separate
failures, then: the outer faces (all members) and the data/deposit of the top-hat PCS members (known since entry 13).
Figure note: the y-axis label is clipped at the left edge (cosmetic).

### Entry 18, prediction LF before its run (16:52 PST): the matter inside one level (U4) against a level face in it (N4)

The gate review's third cheap test, made consistent (live gauge, moving particles). Data S2 (smooth top hat, R1 = 1.22,
R2 = 3.27, taper to rm = 4.88; prep_bh.py as edge_data.sh) on two new decks with the same root and outer faces as
nest16_L16: U4 = one level of cells M/4 over [-8, 8]^3 (the matter inside one level); N4 = M/4 over [-4, 4]^3 and M/2
over [-8, 8]^3 (one level face at |x| = 4 in the taper). Lattices one particle per local cell (prep_bh.py --custom,
new). CIC, no compensation, v0.6 threaded build, to t = 2 (scripts/lf_run.sh). Read with ratio_split.py (bands with an
extra edge at 3.5: cells of the two members are identical for |x| < 4, so the band x < 3.5 compares the same
discretization, and any difference there is made by the face at 4 or carried in from it).
Prediction LF [JUDGEMENT]: the level face does not make the matter residual: at t = 0.5, 1 and 2 the part of the line
ratio from x < 3.5 in N4 lies within 30 per cent of U4's; the outermost-cell part (13-16) of both lies within 30 per
cent of each other (same root and faces). Refuted if N4's x < 3.5 part exceeds U4's by a factor 2 or more at any of the
three times (then a face in the matter contaminates the interior, and core's deposit fixes at faces are the next
retest). What a hold does not show: the size of the residual at M/4 against M/16; the band 4-4.5 differs in cell size
between the members and is reported, not judged.

### Entry 18, outcome OH (run A-20261128-005454-eb7b26b, completed; fig_offline_h.png looked at) - 16:56 PST

Reader fixed before the registered run (rows shared by two level segments took the spacing across the face; rows next
to the axis origin dropped). Over 0.15 < r < 4.5, rms over the line rows:
- reader check at t = 0: rms(H_off - con_H) 7.9e-4 (M/16) and 1.5e-4 (M/32), against rms con_H 8.4e-4 and 7.0e-5.
  The reader is accurate to 1e-7 in the uniform core but not where the smooth step R1-R2 sits on the coarse levels
  (largest differences at r = 2.6-3.1, cells 0.125-0.25): quartic fits on five rows are worse there than the code's
  stencils.
- t = 1: rms con_H 3.6e-3 (M/16), 1.3e-3 (M/32); rms H_off 4.6e-3, 3.6e-3; rms of the difference 6.7e-3, 2.7e-3.
Judgement against OH as written: the agreement clause (difference < 0.3 x con_H at t = 0.5-1) is REFUTED on both
meshes (ratio 0.9-1.9), and the reader clause (reader error at t = 0 below 0.1 x con_H(t = 1)) FAILS (0.22 on M/16,
0.11 on M/32), so by the rule written before the run OH is UNDECIDED: the spherical reduction of a line cannot tell
a diagnostic defect from grid-scale structure that the particle source puts into the fields after t = 0 (not
spherical at the grid scale, and seen differently by quartic fits and by the code's 3D stencils). Both H_off and
con_H are of the same size (1e-3 to 1e-2 in the matter) and of the order 1e-2 of 16 pi E; neither shows a matter
residual near 0.1. Not done: the gate review's 3D version (dump of gamma_ij, K_ij, E with ghost cells, the same
stencil offline). Since con_H is computed from the ADM variables with K = Khat + 2 Theta (athenak/src/z4c/z4c_adm.cpp
lines 230-233 and 484-487), the same formula as the tables, a disagreement in 3D would have to be a stencil or a
timing difference; after R-split this test bears only on the matter part, which converges.

### Entry 18, outcome OB (run A-20261128-004659-f512816 completed, 128 cycles, 1182 s on two threads; reader A-20261128-010702-44edae6; fig_ratio_split.png looked at) - 17:08 PST

S2c-A on nest16_L32 (outer faces at 32) against S2c-A (faces at 16), the same weight and normalization over 0 < x < 16:
- part from 13 < x < 16: 0.0003 / 0.0005 at t = 1 / 2 against 0.091 / 0.214: below 0.1 x S2c-A's. HOLDS (a factor 300-400).
- matter (x < 4.5) 0.0590 / 0.0759 and edge (4.5-6.5) 0.0689 / 0.0809: equal to S2c-A's to the printed digits (the faces
  at 16 cannot reach x < 13 by t = 2). HOLDS.
- total over 0 < x < 16: 0.092 / 0.117 against 0.129 / 0.245: below 0.5 x at t = 2, NOT at t = 1 (0.71 x). REFUTED at
  t = 1 as written: at t = 1 on M/16 the matter and edge parts alone give 0.091.
- over L32's whole line (to 32) the outer part comes back, smaller: 0.017 / 0.052 at t = 1 / 2 (cells 13-32, from the
  faces at 32), total 0.093 / 0.128.
Named [VERIFIED by a run that could have failed: the refutation clause, 13-16 part above 0.5 x S2c-A's, did not
occur]: the component of the line ratio that does not converge with the mesh enters at the outflow outer faces of the
Z4c fields and grows inward from them; moving the faces moves it. What remains at M/16 is the matter (0.06-0.08) and
the edge/taper (0.07-0.08) parts, both of which fall with the mesh (S2c-B at t = 1: 0.016 and 0.012). So on M/32 at
t = 1, without the outer-face part, the ratio would be ~0.02 (from S2c-B's parts; not a run). For the bound of SCOPE
section 3 at detection (t ~ 44-46 in the bracket members) the outer faces need a remedy that does not grow over 45 M:
a larger box only delays and dilutes it (L32 already: 0.5-1.4 in the bracket members), so the remedy to test is the
outer-face options of core-v0.6 (question to core in the b34 outbox), then smooth CIC bracket members on two meshes.
C3 stays FAILED as written for the members on record.

### Entry 18, outcome LF (run A-20261128-005331-874ec88 completed: N4 276 s, U4 1280 s on one thread each; reader A-20261128-011717-7db1434 after A-20261128-011658-019b3f8 failed on a fifth band colour, kept; fig_ratio_split.png looked at) - 17:19 PST

Line-ratio parts, U4 (matter inside one level of M/4) against N4 (level face at |x| = 4 in the taper), same weight:
- x < 3.5 (identical cells in both): t = 0.5: 0.0400 / 0.0387 (N4/U4 0.97); t = 1: 0.0240 / 0.0367 (1.53); t = 2:
  0.0145 / 0.0353 (2.43). LF is REFUTED at t = 2 (factor >= 2) and outside its 30 per cent band at t = 1: with the face
  in the matter the interior residual stays at 0.035-0.04, without it it falls from 0.042 to 0.015 between t = 0.25 and 2.
- 4.5-6.5 (M/2 cells in N4, M/4 in U4): N4 0.069 / 0.084 at t = 1 / 2, U4 0.009 / 0.027. N4's numbers equal S2c-A's edge
  part to two digits (0.0689 / 0.0809; nestA has the same levels outside |x| > 2), so the edge part of the M/16 members
  is the taper on the M/2 level, not a property of the finest level.
- outermost cells (13-16): U4 0.100 / 0.199, N4 0.091 / 0.222: the outer-face part, as in every member with faces at 16.
Named, by a run that could have failed [VERIFIED for M/4, one data set, t <= 2]: a level face inside the matter (with
the coarser cells beyond it) keeps the interior residual from decaying, by a factor 2.4 at t = 2; the face cannot be
told apart from the coarse cells beyond it by this pair. Together with OB: the ball's failing ratio is made of (i) the
outer-face part (does not converge; dominant from t ~ 1), (ii) the taper on the coarse level (converges; 0.07-0.08 on
M/16, 0.012 on M/32), (iii) a matter part that a level face in the matter keeps up (core's two deposit fixes at faces
are the next retest; the ripple core says stays is a candidate for (iii)). C3 stays FAILED as written.

### Entry 18, prediction FR before its run (17:20 PST): the outer-face options of core-v0.6 on S2c-A

OB named the outer outflow faces as the source of the non-converging part. The remedy that keeps the box: core-v0.6's
face set (coord/INTERFACES/z4c_faces.md section 4: extrap_order 4, ghost_falloff, sbc_variant nonwave, sbc_speed
metric; core measured, for its own ball at t = 8, the whole-box mean |H| 3.5 times below the stock faces and 1.7 times
above faces at 32). Run FR: S2c-A on nest16_L16 with that set, v0.6 threaded build, four threads, to t = 2
(scripts/fr_run.sh); read with ratio_split.py against S2c-A and S2c-AL32.
Prediction FR [JUDGEMENT]: the 13-16 part falls by a factor >= 3 against S2c-A's (0.091 / 0.214 at t = 1 / 2) but stays
more than 10 times above S2c-AL32's (0.0003 / 0.0005); the matter part (x < 4.5) within 25 per cent of S2c-A's (0.059 /
0.076). Refuted if the 13-16 part at t = 2 is above 0.5 x S2c-A's (the options do not help this data), or if the
matter part moves by more than 25 per cent (then the options reach the interior by t = 2, which they cannot at light
speed from 16, and something else changed).
FR's first run A-20261128-011804-365c88b FAILED at start (exit 1, 0 s): "Parameter 'extrap_order' in block 'z4c' on
command line not found" - overrides cannot create parameters. Deck decks/nest16_L16_fr.athinput carries the set; rerun.

### Entry 18, outcome FR (run A-20261128-011908-0e41713 completed, 128 cycles, 508 s on four threads; reader A-20261128-012759-577c95b) - 17:29 PST

S2c-A with the core-v0.6 outer-face set (faces at 16) against the stock faces at 16 and at 32, 0 < x < 16:
- 13-16 part: 0.0009 / 0.0031 at t = 1 / 2 (stock 0.091 / 0.214; faces at 32: 0.0003 / 0.0005): a fall by 100 / 69.
  The first clause (factor >= 3) HOLDS; the second ("more than 10 times above the faces at 32") is REFUTED on the good
  side (3 and 6 times).
- matter 0.0590 / 0.0759, edge 0.0689 / 0.0809: unchanged. HOLDS. Total 0.092 / 0.117, as with the faces at 32.
Reading [VERIFIED to t = 2 on M/16]: the face set removes most of the outer-face part over the first 2 M; core measured
for its own ball that the set's interior gain shrinks with time (8 times below stock, 55 times above faces at 32 at
t = 16), so for detection at t ~ 44-46 the bracket members need both: the face set and faces as far out as the cost
allows, and the outer part read per region at detection. Next (cards): smooth CIC members at the bracket on M/16 and
M/32 with the face set and faces at 32, to the horizon, the section-3 ratio at detection split by region.

## Entry 19, 2026-11-27 23:35 PST (lead of batch 40): FC, does the outer-face part converge with core-v0.6's face set? Prediction before the run

State: OB (faces at 32) and FR (core-v0.6 face set at 16) both cut the outer-face part of the section-3 line ratio
(entry 18), and the stock part does not converge (S2c-A -> S2c-B: 0.091 -> 0.099 at t = 1, every cell halved; checked
this session in conv_ball/decks: nest16_L16 root 32^3 over [-16, 16], nest32_L16 root 64^3, so the outermost cells ARE
halved in that pair). Core's answer (outbox 20261128T021000Z, item 4) names the number that decides decision 0048
item 5: the face part at two meshes with the set on. A full-mesh pair to t = 45 does not fit processors (S2c-B alone:
9987 s to t = 1 on two threads). The band 13-16 is causally cut off from the matter (r < 4.9) until t ~ 5.7 even at
the 1+log gauge speed sqrt(2), so a pair with COARSE inner levels and every cell halved measures the same face part
cheaply. Run FC (scripts/fc_run.sh, decks nest4_L16_fr, nest8h_L16, nest8h_L16_fr; v0.6 threaded build as LF and FR;
CIC, no compensation; to t = 1, line tables every 0.25):
N4F = LF's N4 (root dx 1, M/2 to 7.8, M/4 to 3.9; LF's table and nest4 lattice) + face set; N8 = every cell of N4
halved, stock; N8F = N8 + face set. Stock partner at dx 1: LF's N4 (A-20261128-005331-874ec88/N4). Reader: a new
registered script face_conv.py (absolute ||H|| per band with the weight x^2 dx, the E norm, the ratio, the factor
between the two meshes) and ratio_split.py.
Predictions [JUDGEMENT]:
- FC0 (control of the proxy): the 13-16 band of N4F equals FR's (S2c-AFR, same root and level-1 cells near the
  faces) within 10 per cent in absolute ||H|| at t = 0.5, 0.75, 1; the 13-16 band of N8 equals S2c-B's within 10 per
  cent at the same times. Refuted otherwise: then the inner levels reach the face band and the proxy pair does not
  stand for the full meshes.
- FC1 (stock, the known non-convergence repeated): ||H||(13-16) of N4 over N8 at t = 1 lies in [0.8, 1.25].
- FC2 (the question): with the set, the factor F = ||H||(13-16, N4F) / ||H||(13-16, N8F) at t = 1 lies in [1.0, 2.5]:
  the set lowers the level but what is left converges at first order at best (a radiative condition that does not
  preserve the constraints puts an O(1) violation in at the continuum level; the fall-off fill with the stock powers
  is a first-order error where the power is wrong). Refuted toward a cure if F >= 3 (near second order: then the
  non-converging part of the scope's ratio was the stock face treatment, and the set with refinement removes it);
  refuted toward no gain from refinement if F < 1.0. Undecided in (2.5, 3).
What FC does not show: anything after t = 1 (core measured the set's gain shrinking with time in its own ball); the
matter and taper parts (coarse here by design, not read); faces at 32 with the set.

## Entry 20, 2026-11-27 23:55 PST (lead of batch 40): RT2a, the retest of decision 0047 item 2(a) on core-v0.9, prediction before it is queued

State: OB named the outer outflow faces as the place where the non-converging part of the line ratio enters
(entry 18, VERIFIED by a run that could have failed); FC (entry 19) is still running. core-v0.9 is released
(scratch/core/exe/core_nrpic_v09, REGRESSION and CARD CHECK PASS; core's outbox 2026-11-28 to A): its deposit fixes
change every refined run with compensation from the first deposit, i.e. every bracket member of this scan.
Members: the bracket member d0.42 (top hat, PCS with compensation, data A-20261121-202812-cae4436/dc0p42, the lattices
nestA and nestB at one particle per local cell, so fixed sampling) on mesh A (nest16_L32_fr, M/16) and mesh B
(nest32_L32_fr, M/32): the decks of the scan with outer faces at 32 PLUS core-v0.6's outer-face set (extrap_order 4,
ghost_falloff, sbc_variant nonwave, sbc_speed metric) and region norms (outside r = 4.25, outside 13, outside the
found horizon, every 16 cycles); overrides as B-d0.42 (A-20261121-204149-c48bd33); card build of core-v0.9; to
t = 51. Old values (v0.6, stock faces at 32): B-d0.42 exact tau_AH 43.656, first find 43.686, first persistent
detection 45.875, line ratio outside the finder radius at detection 1.11 (GATE_REVIEW line 63); A-d0.42 no
persistent detection before its guard stop at 47.92 (first find 43.442). Mesh C (8.6 card-hours on v0.6) is not
queued now: A at t = 45.875 and B at its detection give the mesh pair at fixed sampling at the time that counts.
Readers: threshold_ball/scripts/analyse.py (detection rule, ratio outside the finder radius) and ratio_split.py
(--xmax 32, bands 4.25, 6.5, 13) at B's detection time, on both members, plus the region.hst columns.
Predictions RT2a [JUDGEMENT]:
- R1: B-F reaches t = 51 without a guard stop; its first finder find lies within 0.2 of 43.686 and its persistent
  detection within 0.5 of 45.875 (the faces cannot reach the collapse; the deposit fix changes the source by a few
  1e-4 of the mass at level faces). Refuted otherwise.
- R2: at B-F's detection the line ratio outside the finder radius is between 0.1 and 0.5: cut at least threefold
  from 1.11 (the outer part), but above the bound, because core measured the face set's gain shrinking with time (8x
  at t = 16 in its ball) and the top-hat PCS members carry a matter part of 0.05-0.33 (entry 18, R-split). Refuted
  toward a PASS of 0047 2(a) on mesh B if below 0.1; refuted toward "the face set does not help over 45 M" if above
  0.5.
- R3: at t = 45.875 the matter part (x < 4.25) of A-F is at least 1.5 times B-F's (it converges), while the part
  13-32 is within a factor 1.5 between A-F and B-F (it does not). Refuted otherwise.
Condition (a) is met by this pair only if R2 is refuted toward a pass on B-F AND A-F's ratio at the same time is
higher than B-F's. Cost [JUDGEMENT from A-20261121-204149-c48bd33, 0.59 card-hours to t = 51, and A-d0.42's share of
0.16]: about 0.2 + 0.7 card-hours with the extra ghost exchanges; chain caps 0.5 and 1.2.

### Entry 19, outcome FC (run A-20261128-073120-9feebf2 completed, N4F 1 thread, N8 2, N8F 3 threads, 1873 s; reader A-20261128-080645-b3c9c7c; fig_face_conv.png looked at) - 00:08 PST

Absolute ||H|| on 13 < x < 16 (weight x^2 dx), factor coarse/fine:
- FC0 HOLDS: N4F equals FR (S2c-A with the set) within 1e-3 at t = 0.25-1, and N8 equals S2c-B within 1e-4: the band
  13-16 is set by the outer cells and the faces only, so the coarse-inner pair stands for the full meshes.
- FC1 HOLDS: stock, N4/N8 = 0.74 / 0.70 / 0.79 / 0.92 at t = 0.25 / 0.5 / 0.75 / 1 (= S2c-A/S2c-B to the digits): the
  face part does not fall when every cell is halved; it is 10-30 per cent LARGER on the finer mesh.
- FC2 REFUTED toward "no gain from refinement": with core-v0.6's face set the part is about 100 times smaller
  (5.2e-4 at t = 1 on dx 1, 6.3e-4 on dx 0.5, against 5.4e-2 and 5.9e-2 stock) but the factor N4F/N8F is 0.87 / 0.64 /
  0.70 / 0.82: it does not converge either; it too grows on the finer mesh.
Named [VERIFIED for t <= 1, one data set, pair of meshes differing in every cell]: the part of the section-3 line
ratio that enters at the outer outflow faces does not converge with the mesh, with or without the face set; the set
lowers it about 100-fold over the first M, faces moved from 16 to 32 300-fold (OB). This is the continuum-level
inconsistency of a boundary condition that does not preserve the constraints, not a truncation error; mesh
refinement cannot remove it, only its size relative to the matter part can be made small (distance, the set) or the
ratio can be read where it is not (inside a radius, or excluding the outer cells). Consequence for 0047 item 2(a):
a ratio over the whole line to the outer face cannot "fall with the mesh" in any member with outflow faces; what can
fall is the matter part. Which of the two the bound applies to needs a ruling (outbox to orch). RT2a (entry 20)
measures how small distance plus the set make the face part by t ~ 46.

## Entry 21, 2026-11-28 08:10 PST (lead of batch 41): RT2a-A ended at the guard; what is read from it, predictions before any reading

State (read before any number of the member was computed): q0108 (A-F = A-20261128-081045-1e001cd, mesh A, faces at
32 + core-v0.6 face set + region norms, core-v0.9 card build) ended FAILED: the chain's segment 4 (job 5678) stopped
at the NRPIC guard at t = 48.140625, cycle 3081 (ball.guard.txt): non-finite Khat, A_ij, Theta in 47 MeshBlocks, chi
and alpha in 10; first such cell MeshBlock 31 (level 4, dx 0.125), cell (4,4,4), position (-0.4375, -0.4375,
-1.4375); 16632 particles left, 61072 excised. Not a set-up error: the segments 1-3 were cut by SIGTERM and continued
from their restart files as designed, segment 4 ran from t ~ 4 to 48.14 in 4 min 20 s. The v0.6 member A-d0.42
(stock faces at 32) stopped at the guard at t = 47.92, cycle 3067, at the SAME first cell (entry 5, G1, repeated on
processors). So the stop repeats the known mesh-A blow-up after collapse, 0.22 M (14 cycles) later. The stop lies
after the reading time of RT2a (B's detection, 45.875), so the member's data at the reading time exist. Closed with
nrpic-run finish (0.091 card-hours). q0109 (B-F) waits in the shared queue (five jobs of other owners in Slurm).
Predictions [JUDGEMENT], before the reader runs:
- RA1 (face set over 45 M on mesh A): on the x line at t = 45.75 and 46.0 the part 13-32 of A-F's ratio is at least
  3 times smaller than A-d0.42's (same mesh, stock faces at 32, v0.6). Refuted if less than 3 times smaller.
- RA2 (the interior is not what the face set changes): the part x < 4.25 of A-F is within a factor 1.5 of A-d0.42's
  at the same times (the v0.9 deposit fix moves the source by ~1e-4 of the mass). Refuted otherwise.
- RA3 (the bound on mesh A): the region ratio of A-F over the whole exterior the run has at t ~ 45.875 (outside the
  found horizon if the finder holds one then, otherwise outside r = 4.25 as the stand-in, said which) is above 0.1:
  mesh A is the coarse member, and the matter part of the top hat alone was 0.05-0.33 (entry 18). Refuted (a pass on
  the coarse mesh) if below 0.1.
- GA (smallest reproducer of the stop on processors): the v0.9 threaded processor build continued from A-F's last
  restart file before the stop (rst/ball.00015.rst, t = 48.0, 9 cycles before), 4 threads, to tlim 48.5, stops at the
  guard at t = 48.140625 +- 0.0157 (one cycle) with the first non-finite cell in MeshBlock 31 at (-0.4375, -0.4375,
  -1.4375). Refuted if it reaches 48.5 or stops at another cell: then the card stop was not deterministic in the
  fields. A hold makes a 9-cycle processor reproducer for core.

### Entry 21, outcomes (reader A-20261128-160831-6fd1da1, rt2a_read.py, fig_rt2a.png looked at; reproducer A-20261128-160727-0d75d4e) - 08:12 PST

- GA HOLDS [VERIFIED]: the v0.9 threaded processor build (4 threads) continued from RT2a-A's restart file at t = 48.0
  stops at the guard at t = 48.140625, cycle 3081, first non-finite cell MeshBlock 31 (level 4) at (-0.4375, -0.4375,
  -1.4375), 317832 non-finite values: the card stop to the cycle, the cell and the count, in 9 cycles and ~48 s of
  wall time. The blow-up is deterministic in the fields on the release build with faces at 32 and the face set; it
  is the mesh-A blow-up of entry 5 (v0.6, stock faces: t = 47.92, same cell), 0.22 M later. It sits at r = 1.56 inside
  the collapsing matter on a level-4 block (dx 0.125), when 61072 of the 77704 particles are excised - not at the
  outer faces. The candidate named in entry 5 (G3: excising the particles while the lapse is 0.3 removed the stop to
  48.5 on v0.6) stands untested on v0.9. Reproducer for core: `scripts/ga_repro.sh` (input rst/ball.00015.rst of
  A-20261128-081045-1e001cd). The queue entry q0108 is marked done: its chain cannot pass the guard, and its reading
  time (45.875) was reached.
- RA1 HOLDS: the x-line part 13-32 of A-F is 0.086 / 0.097 at t = 45.75 / 46.0 against A-d0.42's 0.549 / 0.703 (v0.6,
  stock faces at 32): 6.4 and 7.3 times smaller. The face set keeps working over 45 M on mesh A (core measured 8x at
  t = 16 in its own ball; FR 70-100x at t <= 2).
- RA2 REFUTED at t = 45.75, holds at 46.0: the part x < 4.25 is 0.286 against 0.454 (factor 1.59 > 1.5) and 0.474
  against 0.546 (1.15). The v0.9 member's interior part is lower than v0.6's at 45.75; whether that is the deposit fix
  at level faces or the run-to-run spread of card deposits is not separated (one member each).
- RA3 HOLDS (no pass on the coarse mesh): region norms of A-F. Rows where the finder holds no horizon (45.5, 45.75,
  46.25: whole box) give 0.10, 0.175, 0.174. The row at t = 46.0 holds the found horizon (radius 0.170, finds at
  45.75, 45.875, 46.0; then 46.25 and 46.875 only: no persistent detection on mesh A, as on v0.6): the ratio over the
  exterior is 0.907, parts inner (horizon to 4.25) 0.890, middle (4.25-13) 0.085, outer (13-32) 0.150.
  What sets it [VERIFIED as arithmetic on the region columns]: at that row 95.3 per cent of ||16 pi E|| lies inside
  the found horizon (exterior ||E|| / whole-box ||E|| = 0.047), so the exterior ratio divides the H outside by the
  E of the few particles still outside. The outer part in units of the whole-box E is 0.0071, the same as at 45.75
  (0.0076): the faces did not change at detection; the normalisation did. At t = 47.0 (horizon 0.147) the exterior
  ratio is 1.25.
Bearing on decision 0051 item 4 (read as written: the whole exterior at detection): on mesh A the bound is missed by
a factor 9 at the first row that holds a horizon. The outer-face part alone (0.150) is above 0.1 at that row, because
of the normalisation: faces at 32 with the set give 0.0071 of the whole-box E, and the bound asks it to be below 0.1
x 0.047 = 0.0047 of it. So the outer part must fall by a further factor ~1.5-2 (distance of the faces: a member with
faces at 64, or a coarser outer level) and the inner part (0.89) by a factor ~9 with the mesh: mesh B (q0109)
measures the first factor of that. If the inner part falls at second order, mesh B gives ~0.22 and mesh C ~0.06.
R1-R3 of entry 20 wait for q0109 (B-F, waiting in the shared queue).

## Entry 22, 2026-11-28 21:54 PST (lead of batch 44; time corrected from a mistyped 22:05): RT2a-B ended; predictions before any number of it is read

State (read before any number of the member was computed): q0109 (B-F = A-20261128-164121-9ce7b8a, mesh B, faces at
32 + core-v0.6 face set + region norms, core-v0.9 card build) completed: chain/STATUS DONE, segments 1 and 2 cut by
SIGTERM (jobs 5710, 5725 PREEMPTED) and continued from their restart files (rst/ball.00004.rst, ball.00009.rst), the
last job 5734 COMPLETED at t = 51.0, cycle 6528; closed with nrpic-run finish (0.6172 card-hours, 895 files hashed).
The deck has no deposit_adaptive (nest32_L32_fr.athinput: deposit, PCS, compensation only), so the restart defect of
decision 0054 item 2 does not touch this chain; what a continuation with outflow faces and refinement changes is the
round-off of the Z4c mesh state (CLAUDE.md, machine section).
Correction of a premise, from the decks (before any reading): the older bracket members A-d0.42 and B-d0.42 had their
outer faces at 32 already (decks nest16_L32, nest32_L32: x1max = 32); faces at 16 were the conv_ball members (S2c-A,
S2c-B, decks nest*_L16) and OB moved them 16 -> 32 at t <= 1 only. RT2a therefore adds the face set at the same
distance as the older bracket members; it does not double their distance. A domain leg at 64 is what would.
New registered reader rt2a_judge.py (uses rt2a_read.read_region and analyse.searches/persistence; nothing else new):
detection by the rule of entry 1 (m_AH 0.390), the region ratio as written over the exterior, and each part also in
units of the whole-box ||16 pi E|| at the same time and at t = 0 (decision 0052 item 3).
Predictions [JUDGEMENT], beside R1-R3 of entry 20 (which stand as written):
- RB4 (0051 item 4 as written): at B-F's first region row that holds a found horizon at or after its persistent
  detection, the ratio over the exterior is above 0.1: condition (a) NOT met on mesh B. Expected 0.2-1.0 (the
  exterior E is a few per cent of the box once the matter is inside). Refuted toward a pass if below 0.1.
- RB5 (whole-box units, same row; 0052 item 3): the exterior ||H|| over the whole-box ||16 pi E|| at that time lies
  below A-F's 0.043 (t = 46.0) by a factor >= 1.5; against the whole-box ||16 pi E|| of t = 0 it is LARGER than
  against that of the same time (the matter term grows as the ball collapses). Refuted otherwise.
- RB6 (inner part, horizon to 4.25, at t = 46.0 on both meshes, whole-box units of that time): A-F 0.0418 (0.890 x
  0.047) falls to B-F by a factor between 1.5 and 4.5 (first to second order). Refuted toward non-convergence if
  below 1.5; toward better than second order if above 4.5.
- RB7 (outer part 13-32, whole-box units, t = 46.0): B-F equals A-F's 0.0071 within a factor 1.5 (the face part does
  not converge with the mesh: FC), and stays above the 0.1 x (exterior E / box E) that the bound would need of it.
  Refuted if B-F's outer part is below 0.0071/1.5.

### Entry 22, outcomes (reader A-20261129-055646-5ed9a78, rt2a_judge.py, fig_rt2a_judge.png looked at) - 21:58 PST (time corrected from a mistyped 22:12)

B-F (A-20261128-164121-9ce7b8a): 468 searches, 81 finds, first find = persistent detection at t = 45.9375 (no
isolated find before), last search 50.94; the horizon held to t = 51 (r_h 0.168-0.171). A-F: 5 finds, no persistent
detection (entry 21). Box ||16 pi E|| at t = 0: 3.169 (A), 3.131 (B).
- R1 PARTLY REFUTED: no guard stop, t = 51 reached (holds); persistent detection 45.9375, within 0.5 of 45.875
  (holds); the first find is 45.9375, not within 0.2 of 43.686 (REFUTED: the v0.9 finder makes no early isolated
  find on this member; the v0.6 member's first find at 43.686 is not repeated).
- R2 REFUTED (above the band): the x-line ratio outside the finder radius at the line output nearest detection (t =
  46.0, r_h 0.167) is 0.688, against (0.1, 0.5). The written branch "the face set does not help over 45 M" does NOT
  follow: the line part 13-32 is 0.047 (A-d0.42 stock: 0.70 at 46.0); what stays above 0.5 is the matter part
  (x < 4.25: 0.47).
- R3 REFUTED on both clauses as written (x line): matter part A/B = 0.286/0.366 = 0.78 (45.75) and 0.474/0.474 =
  1.00 (46.0), not >= 1.5; part 13-32 A/B = 0.086/0.043 = 2.0 and 0.097/0.047 = 2.1, not within 1.5. The line
  normalises by the line's own E, which is larger on the finer mesh; in region norms at a common normaliser (box E
  at t = 0) the outer part A/B is 1.15 at every row 40-48 (clause 2 holds there) and the inner part A/B is below 1.5
  everywhere (clause 1 refuted there too).
- RB4 HOLDS: at B-F's detection row (t = 46.0) the ratio over the exterior as written is 0.977 (inner 0.972, middle
  0.033, outer 0.085). It stays 0.43-0.58 at every row from 46.25 to 51. Condition (a) as written is NOT MET on mesh B.
- RB5 first clause REFUTED: in units of the box E at the same time the exterior ||H|| is 0.068 on B against 0.043 on
  A (larger on the finer mesh); second clause holds: against the box E of t = 0 it is 0.373 (box E grew 5.45x).
- RB6 REFUTED toward non-convergence: inner part in box-E(t) units at t = 46.0: A 0.0420, B 0.0681 (B/A 1.62). Over
  the whole window, in units of the box E at t = 0 (one normaliser for both): B/A = 0.96-1.14 at t = 40-41, 0.66-0.84
  at 41.5-44.75, 1.0-2.5 at 45-46 (collapse not resolved; detection times differ). Effective order <= 0.6 where it
  falls at all. The part inside does not fall with the mesh at fixed sampling as decision 0051 item 4 requires.
- RB7 first clause HOLDS (outer part B/A 0.835 at 46.0 in box-E(t) units; 0.87-0.88 at every row 40-48 in box-E(0)
  units: it does not fall with the mesh); second clause REFUTED at the detection row (outer over the exterior 0.085
  < 0.1, because B's exterior holds 7.0 per cent of the box E against A's 4.7), holds from 46.25 on (0.11-0.20).
What the readings add [VERIFIED as arithmetic on the region columns of the two runs]:
- After t = 47.1 the found horizon on B excises the matter inside it: the box E falls to 0.19-0.39 of its t = 0
  value and the exterior holds 50-97 per cent of it. From then on the denominator does NOT vanish, and the exterior
  ratio is still 0.43-0.58 (inner part 0.39-0.54, outer 0.17-0.20, middle 0.06-0.07). The large ratio at detection
  is the vanishing denominator (0052 item 3); the ratio after excision is not.
- Against the box E of t = 0 the exterior ||H|| on B is 0.075-0.102 from t = 46.75 to 51 (outer part 0.033-0.036
  of it, growing by 0.0003 per M): about the bound, in a normalisation the scope did not write.
- The outer-face part at faces 32 with the set is 0.029-0.035 of the box E(0) on both meshes from t = 40 to 51 and
  falls by 0.88 from A to B: no convergence (FC repeated at late time). The bracket members all had faces at 32
  (entry 22 premise): its dependence on the distance at late time is unmeasured (OB: 16 -> 32 cut it 300-fold at t <= 1).
Judgement of (a) under 0051 item 4: NOT MET on either leg. Inside: the part does not fall with the mesh at fixed
sampling (orders 0-0.6 between M/16 and M/32; C3's earlier mesh leg gave ~0.35 at t = 1 on the smoothed member).
Outer faces: falls neither with the mesh (expected) nor yet shown with distance. Card-hours: 0.6172.

## Entry 23, 2026-12-01 04:39 PST (lead of batch 46): DL, the domain leg of condition (a) with the outer faces at 64; predictions before the smoke test and before it is queued

Why: decision 0056 item 3 approves, on the release with the restart fix, the domain leg with faces at 64 (the bracket
members all had faces at 32, entry 22 premise) and the bracket pair with a smooth profile. The outer part of the
exterior ratio (13 to the faces) was 0.029-0.035 of the box ||16 pi E|| of t = 0 on both meshes from t = 40 to 51 and
did not fall with the mesh (entry 22); whether it falls with the distance of the faces at late time is unmeasured.
Deck: decks/nest64f_L32_fr.athinput = nest32_L32_fr (mesh B) with the root over [-64, 64]^3 in cells of 2 M and one
more static level, so that inside [-32, 32]^3 the cells are those of mesh B one level up (400 leaf MeshBlocks against
344). Same data (bracket member d0.42, top hat, PCS with compensation, nestB lattice), same overrides as RT2a-B (q0109),
release core-v0.10 card build; no deposit_adaptive (restarts exact up to Z4c round-off with outflow faces). Finder grid
ntheta 16, lmax 8 (deck). Reader: rt2a_judge.py as in entry 22 (region norms are proper-volume L2 integrals, so the
box ||16 pi E|| is the same integral on both domains: E vanishes outside the matter).
- DL0 (processor smoke test, scripts/dl_smoke.sh, release v0.10 serial build, 3 cycles) [JUDGEMENT]: the deck parses,
  400 leaf MeshBlocks, finite first steps, dt equal to mesh B's; con_H, con_M on the x line at t = 0 equal RT2a-B's
  (card build, faces at 32) inside |x| < 32 to round-off (max |diff| <= 1e-10 of max |ref|). Refuted otherwise (the
  data or the mesh would differ inside, and DL would not isolate the faces).
- DL1 (outer part, the leg of 0051 item 4) [JUDGEMENT]: the region part outside r = 13 in units of the box ||16 pi E||
  of t = 0 is at most 0.016 at every row of t = 40-48 (0.029-0.035 with faces at 32: at least halved when the faces move
  twice as far, as a violation made at the faces with a 1/r tail would). Refuted if it is above 0.024 at most rows of
  t = 40-48 (then the outer part is not mainly made at the faces: the outgoing pulse on the coarse levels or the level
  faces; the next test is then the coarse-level resolution, not the distance).
- DL2 (the interior is not the faces' business): persistent detection within 0.5 of 45.94 (RT2a-B); area mass at
  detection within 1 per cent of RT2a-B's on the same finder grid; the part from the horizon to 4.25 within 10 per
  cent of RT2a-B's at the rows 40-46 in box-E(0) units. Refuted if not (then the faces reach the collapse).
- DL3 (where the signal comes from, x line, con tab): over 13 < |x| < 32 the rms of con_H at t = 20 and 30 is at least
  2 times lower than RT2a-B's (with faces at 64 nothing from the faces reaches |x| < 32 before t ~ 32/sqrt(2) ~ 23 at
  the gauge speed of 1+log, and |x| < 13 before ~36). Refuted if within 1.5 at t = 20 (then the 13-32 violation is
  made inside, not at the faces).
- Condition (a) as written: DL is predicted NOT to meet it either (the inner part was 0.972 of the 0.977 at
  detection on mesh B); DL tests the outer leg only.
Cost: RT2a-B 0.617 card-hours x 400/344 = ~0.72 (cap 1.2).

### Entry 23, outcome DL0 (smoke run A-20261201-123921-551e8f4, completed, 3 cycles, 488 s on one core) - 04:52 PST

DL0 HOLDS: the deck parses on release v0.10 (no unknown parameter), 400 leaf MeshBlocks (56 per level 0-5, 64 on
level 6), finite steps to cycle 3, dt = 7.8125e-3 as RT2a-B's first segment (chain/seg001.job5710.a1.log). On the x line
at t = 0: con_H max |diff| 3.0e-12 against max |ref| 0.085 (3.5e-11 relative), con_M 5.2e-16 (<= 1e-10 relative) over
the 224 common points |x| < 32; outside 32, |con_H| <= 4e-20 (vacuum). Not predicted, seen: con_Mx differs by up to
4.0e-9 (1.6e-7 of max |ref|) at |x| = 29.5-31.5 only, the cells whose stencils reached RT2a-B's ghost fill at its faces;
inside 29 the two agree to round-off. The domain leg changes the faces and nothing else inside. Queued next.

## Entry 24, 2026-12-01 04:55 PST (lead of batch 46): FG, the ball's horizon mass on a finer angular grid (decision 0057 item 3), prediction before the run

Every horizon mass of the ball members was found on the deck grid ntheta 16, lmax 8 (nest*_fr decks). Decision 0057
item 3 asks for one offline repeat on a finer grid from a restart file. scripts/fg_offline.sh: RT2a-B's restart file
rst/ball.00012.rst (t = 48, horizon held since 45.94 at area mass 0.394 near t = 47.6, ball.horizon_summary_0.txt),
release v0.10 processor build, two members (16/8 and 32/16) for two cycles with a search every cycle, flow settings of
the deck.
- FG [JUDGEMENT]: the 16/8 member repeats the run's mass at t = 48 within 1e-3; the 32/16 mass differs from the 16/8 one
  by less than 1 per cent (a nearly round surface, r_h 0.168-0.171; Track D measured 1.8e-4 for a puncture, Track C
  0.886 -> 0.977 from lmax 4 to 16 for a distorted surface). Refuted if the difference exceeds 1 per cent: then the
  ball's detection rule (m_AH >= 0.390) and every ball mass are re-read on the finer grid.

### Entry 24, first attempt FAILED (run A-20261201-125540-b9fe3fd, stopped by the lead) - 04:59 PST

The script took rst/ball.00012.rst for t = 48 by counting files every 4; the headers (time at byte 232 after
"<par_end>\n") say 00012 is t = 40 (the chain wrote two extra files when it was preempted: 00004 at 15.5, 00009 at
30.77; 00014 is t = 48). From t = 40 to tlim 48.02 would have taken ~1000 cycles (~40 h on one core); both processes
were stopped by process id (SIGTERM, exit 143, restart files written into the run directory only). Kept on record as
failed; the script now reads 00014 (t = 48) and runs again as a new registered run, prediction FG unchanged.

### Entry 24, outcome FG (run A-20261201-125919-3034cec, completed; reader fg_read.py A-20261201-131253-0e37274; fig_fg.png looked at) - 05:13 PST

FG HOLDS on both clauses. From rst/ball.00014.rst (t = 48), every search found (status column 3 = 1, three searches
per member): the 16/8 member gives 0.39475150 at t = 48 against the card run's own 0.39475150 (difference 3.9e-9);
the 32/16 member gives 0.39484105, larger by 2.3e-4 relative (8.96e-5 M), at the three times 48.0-48.016 alike; the
mean radius moves from 0.16844 to 0.16846. The ball's horizon masses on the deck grid are good to ~2e-4 relative:
far below the bracket widths of the threshold scan and the m_AH >= 0.390 rule (decision 0057 item 3 met for the
ball; quote "ntheta 16, lmax 8; 32/16 larger by 2.3e-4 at t = 48 on RT2a-B").

## Entry 23, 2026-12-02 06:15 PST (lead of batch 64): DL ended; state before any number of it is read

q0140 (DL = A-20261202-102910-0e8d04c, ball d0.42, mesh B one level up inside |x| < 32, outer faces at 64, release
core-v0.10 card build) chain/STATUS DONE in ONE segment (job 6072, 04:09-04:51 PST, t = 51.0 at cycle 6528, the cycle
count of RT2a-B; never continued). Read against DL1-DL3 and the condition-(a) clause of entry 23 as written (04:39 PST
2026-12-01). Reader: rt2a_judge.py with members B-F (RT2a-B, A-20261128-164121-9ce7b8a) and DL; DL3 (line rms of
con_H over 13 < |x| < 32 at t = 20 and 30) is not in that reader and is computed by a new registered script
dl_line_rms.py. Condition (a) is stated in every normalisation the track has used: (1) as written, exterior ||H|| over
the exterior ||16 pi E|| at the first region row with a found horizon at or after persistent detection; (2) exterior
||H|| over the whole-box ||16 pi E|| at the same time; (3) over the whole-box ||16 pi E|| of t = 0; (4) the parts inner
(horizon to 4.25), middle (4.25-13), outer (13 to the faces) in each; (5) the x-line ratio outside the finder radius.

### Entry 23, outcomes DL1-DL3 (run A-20261202-102910-0e8d04c, job 6072, 0.7003 card-hours, never continued; readers A-20261202-141538-e0e59ca rt2a_judge.py and A-20261202-141656-539be16 dl_judge.py + dl_line_rms.py; fig_dl_judge.png and fig_dl_line_rms.png looked at) - 06:18 PST
- DL1 HOLDS: the region part outside r = 13 in units of the box ||16 pi E|| of t = 0 is 0.0084-0.0110 at all 65 rows of
  t = 40-48 (none above 0.016), against RT2a-B's 0.0289-0.0337 at the same rows: 2.6 to 4.0 times smaller when the
  faces move from 32 to 64 (3.6 at the detection row). On DL it FALLS with time (0.011 -> 0.008 over 40-51) where on
  RT2a-B it grows (0.029 -> 0.036). The outer leg of 0051 item 4 is now shown: the outer part falls with the distance
  of the faces, faster than the factor 2 of a 1/r tail.
- DL2 HOLDS: first and persistent find at 45.9375 on both (468 searches, 81 finds each); area mass at the first find
  0.387865 against 0.387859 (1.4e-5); inner part (horizon to 4.25) in box-E(0) units DL/RT2a-B = 1.0000-1.0001 over the
  49 rows of t = 40-46. The faces do not reach the collapse.
- DL3 REFUTED as written at t = 20: the x-line rms of con_H over 13 < |x| < 32 is 3.06e-4 on DL against 3.09e-4 on
  RT2a-B (ratio 1.007; refuted if within 1.5). At t = 30 the ratio is 1.49 (1.37e-4 against 2.03e-4). So on the line,
  the violation between 13 and 32 is made inside at t <= 20 (the outgoing matter/gauge pulse and the level faces; the
  figure shows both profiles equal there except within ~5 M of RT2a-B's face) and the faces' share arrives after
  t ~ 25, as the signal-speed estimate of the prediction said; by t = 40-48 the faces' share dominates the region
  part (DL1).
- Condition (a) on DL, every normalisation the track has used (detection row t = 46.0, r_h 0.168):
  (1) as written (exterior ||H|| / exterior ||16 pi E||): 0.9730 (RT2a-B 0.9765): NOT MET; inner 0.9723 (unchanged),
  middle 0.0311, outer 0.0232 (RT2a-B 0.0845). (2) over the box ||16 pi E|| at t = 46.0: 0.0681 (0.0684). (3) over the
  box ||16 pi E|| of t = 0: 0.371 (0.373); outer part 0.0089 (0.0323). (5) x-line ratio outside the finder: 0.679
  (0.688). After the horizon has excised the matter (rows 46.75-51): as written 0.40-0.55 (0.43-0.58); box-E(t)
  0.014-0.52; box-E(0) 0.077-0.097 (0.083-0.103), of which inner 0.075-0.095 and outer 0.008-0.009 (0.033-0.036).
  Judgement under 0051 item 4: the OUTER leg holds (falls with the faces' distance); the INNER leg does not (the part
  inside 4.25 is identical on DL and RT2a-B and did not fall with the mesh, RB6). (a) as written stays NOT MET; in the
  box-E(0) normalisation after excision DL sits below 0.1 at every row, a normalisation the scope did not write.
