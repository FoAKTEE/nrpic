# g3/step2: step 2 of the amended G3 order (scope/SCOPE_G3.md section 14, A12)

Lead of batch 49 (2026-12-01). Predictions are written here before each run or entry; outcomes
after, failed ones included. `$S` = `/data/haiyangw/nrpic/scratch/B-emd-gw`. Reader of every
card member: `../step01/scripts/read_step1.py` (exact per-mode band, dumps by header time; RE-R
passed, B-20261201-124722-8226f3c), Newtonian wave reference `../step01/scripts/newton_wave.py`
read on ng = 128 (A12, R1).

## 2026-12-01 09:20 PST (labelled 09:22 at first; commit a2dadef13 at 09:21): predictions for the step-2 entries and the processor runs, before any of them

Card budget of this step: 2.3-3.4 card-h (A12 table); disk about 0.43 TB on /data
(/data at 94 per cent, 6.8 TB free at 09:18). Build `.work/build_gpu_v09` for every card entry.

### Entries queued now (data exist)

**L1** (0.014, 128^3, 8 ppc, volume lapse, driver eta 1; data B-20261124-135029-3fe13f6;
partner q0107 B-20261128-034731-640f4f4). 0.8-1.0 card-h (q0107: 0.774), about 85 GB.
- L1-a (item 7 L1): reaches a = 132 (t = 21.0) without a guard stop; expected t = 21.916 as L1'
  (1 ppc) and L0 (64^3, 8 ppc). REFUTED by a stop before a = 132.
- L1-b [JUDGEMENT]: R_l at 8 ppc (L1 against q0107, corrected exact band, equal a) equals R_l at
  1 ppc (L1' against gd1: 0.979, 0.968, 0.982, 0.999, 0.998, 1.000, 1.000 at a = 16, 25, 32, 49,
  64, 100, 132) within 0.003 at every epoch (the band moved by 1e-5 between 1 and 8 ppc in the
  conformal lapse, RE1). REFUTED above 0.01 at any epoch: then the lapse leg depends on the
  sampling and L2/L3 are re-judged at 8 ppc.
- L1-c (G3-5, A6): Mr at a = 132 lies within 0.04-0.10 (conformal lapse at 128^3/8 ppc: 0.057,
  B-20261128-183000-6803658; volume lapse at 64^3/8 ppc: 0.108, B-20261129-085851-76a4214).
  REFUTED above 0.10: then the trigger of item 5 (a 27-per-cell member) fires for the lapse leg.

**L4** (0.028, 128^3, 1 ppc, volume lapse, driver eta 1; data B-20261123-014850-7b7d986;
partners S-a at a and L1' at 2a). 0.2-0.3 card-h, about 45 GB.
- L4-a: reaches a >= 66 (t >= 14.25) without a guard stop; expected t = 21.916 as S-a. REFUTED by
  a stop before a = 66.
- L4-b [JUDGEMENT: where the two lapses differ is set by clustering, which follows the stage]:
  the slicing difference R_rel(volume) - R_rel(conformal), R_rel(volume) = L4(a)/[4 L1'(2a)] - 1
  and R_rel(conformal) = S-a(a)/[4 gd1(2a)] - 1, raw exact band, is at most 0.015 in size at every
  a = 16-66. The coordinate-time bracket of the check (R_l(0.014, a)/R_l(0.014, 2a) - 1 = 0.026,
  0.037, 0.020, 0.0005, 0.001 at a = 16, 25, 32, 49, 66) is what a lapse effect following
  coordinate time would give. REFUTED above 0.04 at any epoch: outside both pictures.
- L4's criterion of A5 ("the slicing difference of R_rel is below |Delta R|/3") is judged as
  written on the outcome; with |Delta R| = 0.004-0.026 on ng 128 it asks for a difference below
  0.001-0.009, and I expect it to FAIL at a = 16-32 at least once [JUDGEMENT]; a failure there
  only adds the slicing term to the threshold (no claim is made in any case, A12).

**M64a** (0.014, 64^3, 8 ppc, driver eta 1, conformal-time lapse; data
B-20261126-222552-2e44186, L0's data; partner gd1 B-20261124-210431-6bf48af at 128^3/1 ppc, the
same particle number). 0.05-0.15 card-h, about 11 GB.
- M64-a: reaches t = 21.916 without a guard stop (L0 did with the volume lapse).
- M64-b: h_B(64)/h_B(128) (raw exact band, equal a) within 0.90-1.10 at a <= 132 [JUDGEMENT: the
  256/128 change at 1 ppc was 1.1 per cent to a = 64 and 2.8 per cent to 132 (P4); a 64/128 change
  four times larger at second order is 4-11 per cent]. REFUTED outside 0.85-1.15 at any a <= 64.

### Entries queued when their data exist (predictions now)

**M64b** (0.028, 64^3, 8 ppc, as M64a; data from the processor run below; partner S-a).
- M64-a for 0.028: reaches a >= 66 without a guard stop. REFUTED by a stop before a = 66.
- M64-c (R3) [JUDGEMENT]: the mesh change of R_rel, R_rel(64^3 pair) - R_rel(128^3 pair S-a/gd1),
  is at most 0.02 in size at a = 16-49 and 0.04 at a = 66 (the two members' band changes are
  largely common at equal stage). REFUTED above 0.06 at any a <= 49: then e_M(0.028) dominates e
  and the bound X(a) is set by the mesh.

**A2** (0.028, 128^3, 8 ppc, driver eta 1; data B-20261201-124121-61d2b30 when it ends;
partners S-a for G3-1 and q0107 at 2a). 0.8-1.2 card-h, about 85 GB.
- A2-a (survival, A2): reaches a >= 66 without a guard stop. REFUTED by a stop before a = 66.
- A2-b (G3-1 at 0.028): h_B(8 ppc)/h_B(1 ppc) = A2/S-a within 0.99-1.01 at a = 49, 64, 100, 132
  (and at a <= 66 for R_rel). REFUTED outside 0.95-1.05.
- A2-c: R_rel(8 ppc pair A2/q0107) - R_rel(1 ppc pair S-a/gd1) at most 0.005 in size at
  a = 16-66. REFUTED above 0.02.

**S2a, S2b** (seed 2 at 0.014 and 0.028, 128^3, 1 ppc, driver eta 1; data from the processor runs
below; partners gd1, S-a and the Newtonian seed-2 pair).
- S2-a: S2a reaches t = 21.916, S2b reaches a >= 66, no guard stop.
- S2-b [JUDGEMENT]: R_rel^GR(seed 2) - R_rel^GR(seed 1) is 0.01-0.07 in size at a = 16-66 (the
  half-mode jackknife std of R^{N,wave}, 0.011-0.068, W-f), but Delta R(seed 2) - Delta R(seed 1)
  is smaller than that by at least a factor two at every a >= 25 (the realisation scatter is
  common to the GR and the Newtonian band). REFUTED if the Delta R scatter is not smaller than
  the R_rel scatter at a majority of the five epochs: then the seed scatter is not common and
  e_seed is as large as the R_rel scatter.

### Processor runs (started this session, detached; at most 6 cores with the running A2 data)

- **D64** (data of M64b): `run_gr_ic.sh 64 8 "--nc 3.2 --sigma1 0.028 --seed 1 --ppc 2 --outer 36"`,
  one core. D64-a: mesh_modes_kept 146, sigma1_realized 0.024686041063967625 within 1e-12
  relative (same modes as the 128^3 data); D64-b: max_hamiltonian_residual below 1e-10 and
  outer_last_change_of_psi below 1e-7; N_particles 2097152; D64-c: wall 1-4 h (0.014 at the same
  size: 3664 s, B-20261126-222552-2e44186). REFUTED by a memory failure or an unconverged outer loop.
- **D2a, D2b** (data of S2a, S2b): `run_gr_ic.sh 128 8 "--nc 3.2 --sigma1 0.014|0.028 --seed 2
  --ppc 1 --outer 36"`, one core each. D2-a: mesh_modes_kept 146; sigma1_realized(0.028)/
  sigma1_realized(0.014) = 2 within 1e-12; each realised value within 0.75-1.25 of its target
  [JUDGEMENT: 146 modes, seed 1 realised 0.882 of target]; D2-b: as D64-b; N_particles 2097152;
  D2-c: wall 0.5-3 h. REFUTED as D64.
- **NS2a, NS2b** (R2, the Newtonian seed-2 pair): `.work/build_cpu_v06/src/athena -i
  population/inputs/pop_newton128.athinput` with `particles/particle_file` the
  `particles_newton.nrp` of D2a, D2b (the seed-1 pair's command exactly), one core each, started
  when those files are complete. NS2-a: exit 0, wall 9-16 h each (seed 1: 12.6 h); NS2-b: the
  same number of snapshots as seed 1 within 2 per cent (340 and 233). Read by `newton_wave.py`
  (ng 64 and 128) into R^{N,wave}(seed 2) next session; e_seed by A12 R2.

## 2026-12-01 09:24 PST (labelled 09:27 before I read the clock; commit cf96c6dad): queued and started; M8 state; prediction for its early reading

Queued (priority 2, build v0.9, at 09:21): q0141 L1, q0142 L4, q0143 M64a. Waiting: five jobs of
the account in Slurm at 09:16 (6005-6009), two cards shared first-in first-out with another user.
Started on processors, one core each, detached: D64 B-20261201-172212-a2dadef, D2a
B-20261201-172248-c8a7ae6, D2b B-20261201-172303-098ca8d (with the A2 data
B-20261201-124121-61d2b30 still running: four cores).

M8 (q0127, B-20261201-143118-79d4c7a, chain, v0.9 card build, --gpu-hours 20), read from
`chain/events.log` at 09:17: segment 1 (job 6002) ran 07:44-08:34 PST, 50 min of the 1 h job,
t = 0 to 1.4375 (cycle 184 of about 2806, dt = 0.0078125), stopped at the wall clock and
resubmitted itself as job 6009 (pending, Priority). Peak card memory 40553 MiB = 39.6 GiB;
no guard file; three Z4c dumps (t = 0, 1, 1.4375); 70 GB on disk. At the rate of segment 1 the
member needs about 15 segments, about 12.7 card-h of compute (E2' 8.0-16.4) if the rate holds
as particles cluster [arithmetic]. K1's memory part (40-48 GiB) is FAILED AS WRITTEN at this
point by 0.4 GiB (not refuted; the refutation bound was 70 GiB); the peak of later segments is
read at the end.

Prediction for `scripts/read_m8.py` (raw exact band at the M8 dumps with t > 0, against q0060
and q0107, interpolated in a where the partner has no dump at that time) [JUDGEMENT]:
- M8-e1 (K2 early): M8/q0060 amplitude ratio within 1 +- 1e-3 at t = 1 and 1.4375 (a = 2.25,
  2.95; eight against one per cell at fixed mesh: 1e-5 at 128^3, RE1). REFUTED outside 0.98-1.02.
- M8-e2 (G3-2 early): M8/q0107 within 0.99-1.01 (the band is eight modes per axis on both
  meshes, early and smooth). REFUTED outside 0.97-1.03 (indicative only: G3-2 is judged at
  a = 64, 100, 132).

## 2026-12-01 09:26 PST (labelled 09:27 before I read the clock): outcome of the M8 early reading (B-20261201-172442-cf96c6d); a cause test, prediction first

Rows (raw exact band; m8_early.png looked at below):
- t = 1.0 (a = 2.25), every member at a dump of its own: M8/q0060 = 1.0000001 in amplitude,
  M8/q0107 = 1.0026. M8-e1 HOLDS and M8-e2 HOLDS at t = 1.
- t = 1.4375 (a = 2.95), M8's end-of-segment dump: M8/q0107 = 1.0046 (q0107 interpolated between
  its dumps at t = 1.25 and 1.5): M8-e2 HOLDS. M8/q0060 = 1.084 with q0060 log-interpolated in a
  between its dumps at t = 1 and t = 2 (its cadence is 1.0 in t): M8-e1 REFUTED as written
  (outside 0.98-1.02).
- Candidate cause [JUDGEMENT, untested]: the interpolation, not the member. The early band grows
  from zero (about t^2 at first, N6) and is not a power law in a over 1.0 in t; RE-R3 tested the
  interpolation only over 0.25 in t. Test (can fail), `read_m8.py --coarse`: q0107 at t = 1.4375
  interpolated from its own dumps at t = 1 and 2 only, against its neighbouring dumps (1.25,
  1.5). Prediction: fine/coarse amplitude ratio within 1.07-1.09 (= 1.084/1.0046 divided by the
  q0060/q0107 ratio at t = 1, 1.0026). REFUTED outside 1.05-1.11: then the 8 per cent is in M8 or
  q0060, not in the interpolation. Rule from now on (either way): K2 is read only at times where
  both M8 and q0060 have a dump (integer t), never interpolated.

## 2026-12-01 09:28 PST: outcome of the cause test (B-20261201-172707-e07b702; first attempt B-20261201-172638-cce6ad4 failed on my selection of integer-t dumps, header times are 0.25 n + 0.008, on record); Newtonian seed-2 pair started

- q0107 at t = 1.4375 from its neighbouring dumps (1.258, 1.508) against its dumps near integer t
  (1.008, 2.008): amplitude ratio 1.0773 (m8_coarse.png looked at). Prediction 1.07-1.09 HOLDS:
  the 1.084 of M8/q0060 at t = 1.4375 is the log-interpolation of q0060 over 1.0 in t at an epoch
  where the band does not grow as a power of a; with q0107 interpolated the same way its band is
  9.036e-9 against q0060's 9.008e-9 (0.15 per cent in amplitude). M8 and q0060 agree at their
  common dump t = 1 to 1.5e-7. Cause named after a run that could have failed. K2 is read at
  integer t only (rule of the 09:26 entry).
- NS2a/NS2b started now (one core each, build_cpu_v06, `pop_newton128.athinput`, the seed-1
  command), particles `particles_newton.nrp` of D2a/D2b (125 829 136 bytes each, written at 09:23,
  the size of seed 1's). Disk about 50 GB each (seed 1: 50 GB). Predictions NS2-a, NS2-b of the
  09:20 entry.

## 2026-12-02 01:37 PST (lead of batch 60): data and Newtonian seed-2 pair judged; A2 and the M64b/S2 batch queued; prediction for R^{N,wave}(seed 2)

Judged by `scripts/judge_data.py`, run B-20261202-093150-8d5e089 (judge_data.png looked at: every
residual far below its bound; J the one wall time outside its window):
- J1 HOLDS (146 modes; sigma1_realized equal to seed 1's 0.024686041063967625 to the last digit).
  J2 HOLDS (Hamiltonian 2.15e-11; momentum 5.616e-6, 0.33 per cent above the 1 ppc 5.598e-6).
  J3 HOLDS (16 777 216 particles; mass min/max over mean 0.99378/1.00463; outer change of psi
  9.1e-10). J4 FAILED AS WRITTEN, NOT REFUTED: 31 989 s = 8.9 h on one core against 4-8 h (refuted
  only below 2 h or by a memory failure); the 0.014 data at the same size took 19 820 s, so the
  0.028 data costs 1.6 times as much, which I did not foresee.
- D64-a HOLDS (146 modes, sigma1 equal to seed 1's to 2e-16); D64-b HOLDS (Hamiltonian 1.97e-12,
  outer 9.1e-10, 2 097 152 particles); D64-c HOLDS (4030 s).
- D2-a HOLDS: 146 modes; realised sigma1 0.015099 and 0.030199, ratio 2.0000000000 (within 1e-12);
  each 1.0785 of its target (seed 1: 0.882). D2-b HOLDS (Hamiltonian 2.1e-11 and 4.9e-11; outer
  7.5e-10 and 8.8e-10; 2 097 152 particles each). D2-c HOLDS (3088 s, 4198 s).
  Consequence [JUDGEMENT]: seed 2 carries 22 per cent more band amplitude than seed 1 at the same
  target; e_seed by A12 R2 therefore mixes realisation and realised amplitude. It is the scatter at
  fixed target sigma1, which is what the bound X(a) must carry; stated, not corrected.
- NS2-a HOLDS (exit 0; 13.1 h and 13.2 h on one core). NS2-b HOLDS: 351 snapshots each at the
  times of seed 1 exactly; 340 and 233 of them at t <= 21.2 and 14.5 (the numbers the 09:20 entry
  wrote are these counts).

Queued at 01:35 (priority 2, build v0.9): q0157 A2 (chain, --gpu-hours 2, 1-2 segments, about
85 GB) and q0158 M64b + S2b + S2a in ONE card job with launcher batch (list
`inputs/b60_m64b_s2.list`, --gpu-hours 0.75, about 101 GB). The batch launcher is a change against
the 09:20 plan: M8 and A2 hold the two chains decision 0064 item 6 allows this owner; the three
members need 2, 12 and 12 min on a card (M64a 2 min, L4 12 min). The run inside the job is the
same athena command with the same deck as the partners. Predictions A2-a..c, M64-a (0.028),
M64-c, S2-a, S2-b stand as written at 09:20.

Prediction for `scripts/wave_seed.py` on the seed-2 Newtonian pair (the check's own_wave.py,
unchanged, members replaced), before it runs [JUDGEMENT]:
- WS-a: self-test as for seed 1 (pure arithmetic, data-free); n_snap 340 and 233.
- WS-b: R^{N,wave}(seed 2) - R^{N,wave}(seed 1) on ng 128 (variant lin128) is between 0.005 and
  0.08 in size at a majority of a = 16-66 (the half-mode jackknife std of seed 1, 0.011-0.068,
  W-f, sets the scale). REFUTED if every difference at a = 16-66 is below 0.003 (then the
  realisation scatter of the reference is negligible and the jackknife overstated it), or if any
  exceeds 0.2 (then a defect, not scatter).
- WS-c: the analysis-mesh term of seed 2, R(ng 128) - R(ng 64), is at most 0.03 in size at every
  a <= 66 (seed 1: largest 0.022 at a = 66). REFUTED above 0.05.

## 2026-12-02 02:24 PST: outcome of the seed-2 Newtonian wave reference (B-20261202-093714-2f21ec1, closed)

- WS-a HOLDS: self-test 2.4e-14 (as seed 1); 340 and 233 snapshots read.
- WS-b HOLDS: R^{N,wave}(seed 2) - R^{N,wave}(seed 1) on ng 128 (lin128) = +0.054, +0.005, -0.018,
  +0.024, -0.040 at a = 16, 25, 32, 49, 66 (four of five in 0.005-0.08; none above 0.2). Seed 2
  itself: -0.289, -0.057, +0.052, -0.037, -0.030, +0.194, -0.011 at a = 4-66 (seed 1: -0.208, +0.012,
  -0.002, -0.042, -0.012, +0.170, +0.029). The realisation scatter of the reference is of the size of
  the step-1 |Delta R| (0.004-0.026): the Newtonian half of e_seed, |difference|/sqrt 2, is 0.038,
  0.003, 0.013, 0.017, 0.028 [arithmetic]. It is NOT e_seed (A12 R2 takes it on Delta R, which needs
  the GR seed-2 pair, q0158); whether the scatter is common to GR and Newton (S2-b) is open.
- WS-c HOLDS: the analysis-mesh term of seed 2, R(ng 128) - R(ng 64), is at most 0.0062 in size at
  a <= 66 (seed 1: 0.022 at a = 66), so the reference's mesh term of seed 1 at a = 66 is not
  generic [JUDGEMENT].
- Figure own_wave.png of the run looked at (below, in the review file).

## 2026-12-02 02:29 PST: outcomes of L1, L4, M64a (read_step2.py, B-20261202-101317-da7f190; runs closed first: L1 0.768, L4 0.206, M64a 0.038 card-h) and the error budget (B-20261202-102725-67ee797)

R5 was written into the scope (A13) at 01:39, before this reading. Figures step2.png and
budget.png looked at.
- L1-a HOLDS: last dump a = 143.0, no guard file. L1-b HOLDS: R_l(8 ppc) - R_l(1 ppc) at most 4.5e-6
  in size at a = 16-132 (R_l = 0.979, 0.968, 0.982, 0.999, 0.998, 1.000, 1.000 in both). L1-c HOLDS:
  Mr(a = 132) = 0.054 (0.04-0.10). So L2 (failed, not refuted) does not depend on the sampling.
- L4-a HOLDS: last dump a = 143.0, no guard. L4-b REFUTED at a = 16, failed as written: the slicing
  difference R_rel(volume) - R_rel(conformal) = +0.044, -0.014, +0.001, +0.006, +0.011 at a = 16, 25,
  32, 49, 66; bound 0.015 everywhere, refutation above 0.04 at any epoch; 0.044 at a = 16 is outside
  both pictures I wrote (coordinate-time bracket 0.026 there). Cause not named; no run of this
  session could have failed on a cause. At a = 4 the difference is -0.263 (outside the read range).
  A5's slicing criterion (difference below |Delta R|/3) FAILS at a = 16, 25, 49, 66 and holds at 32:
  my expectation that it fails at a = 16-32 at least once HOLDS. Consequence by the scope: no claim
  is made (A12), and the slicing term enters the bound; at a = 16 it is the largest term (0.044).
- M64-a HOLDS (t = 21.916, no guard). M64-b HOLDS: h_B(64^3, 8 ppc)/h_B(128^3, 1 ppc) at 0.014 =
  1.000 at a <= 32, 0.987 (49), 0.967 (64), 1.000 (100), 0.963 (132): inside 0.90-1.10.
- Error budget (budget.json; terms measured today, quadrature): e = 0.044, 0.021, 0.034, 0.009, 0.046
  at a = 16, 25, 32, 49, 66 against |Delta R| (ng 128, seed 1, 1 ppc) = 0.004, 0.017, 0.026, 0.009,
  0.023: |Delta R| <= e at every epoch (at a = 49 equal within rounding). Largest terms: slicing
  (0.044 at a = 16), the 0.014 half of the mesh change (0.033 at 32, 0.038 at 66), the reference's
  analysis mesh (0.022 at 66, seed 1). With the Newtonian seed scatter added as an indicative term,
  0.058, 0.021, 0.036, 0.019, 0.053. Missing: e_seed on Delta R (q0158), e_M(0.028) (q0158), e_N at
  0.028 (q0157), the Newtonian particle-mesh term (processors).
- Defect of my wave_seed.py figure: own_wave.py draws seed-1 overlays (the lead's RK4 squares, the
  GR crosses, Delta R = GR - lin64) into the seed-2 figure; only its own curves, the colored
  differences of panel 2 and the jackknife are seed-2 values. The JSON numbers used above are not
  affected. Fix (an option to drop the overlays) next session.

## 2026-12-02 15:05 PST (lead of batch 71): q0157 (A2) and q0158 (M64b, S2b, S2a) ended; prediction for the budget rerun, before any number is read

Both entries ended (q0157 chain STATUS DONE after two segments, jobs 6095 and 6104; q0158 one batch
job 6097, three members rc = 0). Closing them now (`nrpic-run finish`). The predictions A2-a..c,
M64-a (0.028), M64-c, S2-a, S2-b stand as written at 2026-12-01 09:20 and were confirmed at
2026-12-02 01:37; no new prediction is made for them. Reader: `scripts/read_step2b.py` (new, this
session; the step-1 reader's band and brackets unchanged; pairs as in the 09:20 entry).

Prediction for `scripts/budget.py` rerun with the three new terms (e_seed on Delta R by A12 R2;
the 64/128 change of R_rel by A12 R3 in place of the 0.014 half; the 8/1 ppc change of R_rel at
0.028 as e_N) [JUDGEMENT]:
- BU-a: e grows at every epoch (no term is removed except the 0.014 half, which the direct mesh
  change of R_rel contains); e lies within 0.02-0.10 at a = 16-66.
- BU-b: |Delta R| (ng 128, seed 1) <= e at every epoch (it held with the partial e of batch 60).
  REFUTED if |Delta R| > e at any epoch: then the bound X(a) is |Delta R| + e there, and the
  partial budget was not conservative.
- BU-c: the largest term at a >= 25 is e_seed or the mesh change of R_rel (seed scatter of the
  Newtonian reference 0.003-0.038 per epoch; mesh 0.014 half up to 0.038), not the particle term.

## 2026-12-02 15:27 PST: outcomes of A2, M64b, S2a/S2b (read_step2b.py, B-20261202-230725-1760ffc), the budget (B-20261202-232541-75df202) and G3-5 (B-20261202-232544-8eea4ec)

Figures step2b.png, budget.png, mr.png looked at; they show the numbers below. q0158 closed
(B-20261202-174402-1199833, 431 files, 105.6 GB hashed); q0157 (B-20261202-173156-90320c8) was being
closed while it was read (its chain STATUS DONE since 12:05; nothing writes into it); the reading
began before the checksums were taken, which I record as a departure from "close before analyse".
- A2-a HOLDS (last dump a = 143.0, no guard). A2-b HOLDS: h_B(A2, 8 ppc)/h_B(S-a, 1 ppc) =
  1.000001, 0.999996, 0.999990, 0.999989, 0.999996, 0.999883, 0.999412 at a = 16, 25, 32, 49, 64,
  100, 132 (G3-1 at 0.028 holds). A2-c HOLDS: R_rel(8 ppc) - R_rel(1 ppc) = -8.9e-6, -5.2e-6,
  +7e-7, +1.3e-5, -1.4e-5 at a = 16-66. e_N at 0.028 is 1e-5, as at 0.014 (RE1).
- M64-a (0.028) HOLDS (t = 21.916, no guard). M64-c FAILED AS WRITTEN at a = 66, NOT REFUTED: the
  64/128 change of R_rel = +0.0002, +0.0054, +0.0070, -0.0163, +0.0565 at a = 16, 25, 32, 49, 66;
  within 0.02 at a <= 49 as predicted, 0.0565 against 0.04 at a = 66 (refutation only above 0.06 at
  a <= 49). At a = 25 and 32 the direct change is 2.6 and 4.7 times smaller than the 0.014 half
  of batch 60 (0.014, 0.033): the two members' mesh changes are common at equal stage, as the
  JUDGEMENT of 09:20 said.
- S2-a HOLDS (both reach t = 21.916, no guard). S2-b FAILED AS WRITTEN, NOT REFUTED: R_rel(seed 2) -
  R_rel(seed 1) = +0.042, -0.0007, -0.022, +0.009, -0.039 (in 0.01-0.07 at 16, 32, 66 only);
  Delta R(seed 2) - Delta R(seed 1) = -0.012, -0.005, -0.004, -0.015, +0.0001: smaller than the
  R_rel difference at a = 16, 32, 66 (a majority: not refuted), but not by a factor two at a = 25
  and 49, where the R_rel difference itself is small. e_seed = 0.0084, 0.0037, 0.0026, 0.0104,
  0.0001. Delta R(seed 2) = -0.008, -0.023, -0.030, -0.006, -0.023 against seed 1's +0.004, -0.017,
  -0.026, +0.009, -0.023: the same sign and size at a = 25, 32, 66 in both seeds.
- Budget: e (measured terms, the direct mesh change in place of the 0.014 half) = 0.045, 0.017,
  0.011, 0.021, 0.062 at a = 16-66; e_conservative (the 0.014 half added as well) = 0.045, 0.022,
  0.035, 0.021, 0.073. BU-a FAILED: e fell at a = 25 and 32 (0.021 -> 0.017, 0.034 -> 0.011)
  because the direct mesh term is smaller than the half-estimate. BU-b REFUTED at a = 25 and 32:
  |Delta R| = 0.0175 and 0.0263 against e = 0.0170 and 0.0111 (1.03 e and 2.4 e); it holds at
  16, 49, 66, and against e_conservative at every epoch. BU-c FAILED at a = 25 (largest term the
  slicing, 0.014) and 32 (the reference's analysis mesh, 0.008); holds at 49 and 66 (mesh change).
  Consequence by A12: no claim; the statement becomes |Delta R| < X(a) with X(a) = |Delta R| + e
  where |Delta R| > e. [JUDGEMENT] The offset of -0.02 to -0.03 at a = 25-32, in both seeds and
  at 2.4 e at a = 32, is the one number the gate must now explain or bound; the term not yet
  measured is the Newtonian particle-mesh error of the reference (R1, 64^3 PM leg on processors),
  and the slicing term at a = 32 is 0.001 only. No cause is named: no run could have failed on one.
- G3-5 (mr.png): 8-per-cell members at a = 132: q0107 0.057, A2 0.058, M64b 0.077, M64a 0.103.
  M64a exceeds 0.10 by 0.003 at the end of its science window (its 0.014 member at 2a = 132 enters
  the a = 66 mesh term). One-per-cell members (outside the trigger of section 5, stated there):
  gd1 0.198, S2a 0.186, S-a 0.080, S2b 0.098 at a = 132; S2b 0.142 and S-a 0.160 at a = 66. The
  trigger's remedy (a 27-per-cell member at 128^3) does not address a 64^3 member: ruling asked.

Close of q0157 finished at 15:33 PST (B-20261202-173156-90320c8 completed, 0.8403 card-h).

## 2026-12-02 19:00 PST (lead of batch 72): M8 ended; how it is read, and the PM leg, before any number

M8 (q0127, B-20261201-143118-79d4c7a): chain/STATUS DONE at 17:41 PST, t = 21.916, cycle 2806
(chain/events.log, segment 17, job 6115); `nrpic-run finish` started 18:56 PST (hashing about
0.9 TB). Nothing below depends on the close: the chain wrote its last file at 17:41.

Predictions already on record and read now: K1-K3 (population/JOURNAL.md 2026-11-27 19:02),
G3-2 and E2' (2026-12-01 04:39), K2 at integer t only (09:26 entry above). How each is read:
- `read_m8.py --final` (registered): K2 = h_B(M8)/h_B(q0060), raw exact band |k| <= 8 k_f, at the
  common dumps t = 1..21 (a <= 132.25), never interpolated; G3-2 = h_B(M8)/h_B(q0107) at M8's
  integer-t dumps and its last dump (t = 21.916), q0107 log-interpolated over its 0.25 cadence
  (tested by RE-R3), judged at a = 64, 100, 132.25 (t = 14, 18, 21); K1 from the segment logs
  (gpu_mem_peak_MiB), `pop.guard.txt`, the end time and K_max (pop.cstat.hst column 5) after
  t = 9; G3-5 = Mr (column 16) at a = 132.
- `analyze_gr.py --equal-mass --halos-only` at t = 14, 16, 18, 20, 21 (a = 64, 81, 100, 121,
  132.25), the procedure of q0060's catalogue B-20261126-221911-a0531db, for K3 (counts above
  100 m_N, M8 against q0060 8, 13, 15, 15, 22; 2 sqrt(N) + 2 with N the q0060 count).
New prediction, written now, G3-5 for M8 [JUDGEMENT]: Mr(a = 132) between 0.03 and 0.07 (q0107,
the same sampling at half the cell, 0.057; at one per cell the 256/128 pair changed Mr by 0.18
against 0.20, GM4): HOLDS below 0.10; refuted above 0.10. Cost of the halo reading: 2^27 particles,
8 times q0060's; FoF pairs grow with the particles in halos, so 10-40 min per catalogue on one
core and 30-120 GB host memory per worker [JUDGEMENT]; if it cannot end inside this session it is
stopped with `nrpic-run stop` and K3 stays open (named in HANDOFF).

PM leg (decision 0082 item 2, approved; A12 R1): the reference's Newtonian particle-mesh term.
Deck `pop_newton128.athinput` unchanged but for the mesh on the command line (mesh/nx1..3 = 64,
meshblock/nx1..3 = 64): the same particles (128^3, the seed-1 `particles_newton.nrp` of each
amplitude), the same step dt = 0.015625 (only the force mesh changes), Fourier Poisson, build
`.work/build_cpu_v06` (the seed-1 pair's). R^{N,wave} needs both amplitudes (newton_wave.py reads
s014 to t = 21.2 and s028 to t = 14.5), so the leg is ONE registered run of TWO members, one core
each, in parallel: s014 to t = 21.916 and s028 to tlim = 14.75; the approval named "one core,
about thirteen hours": two cores for about 13 h replace one core for about 26 h [JUDGEMENT; told
to the orchestrator]. Disk: snapshots every 1/16, about 50 + 34 GB. Expectations:
- PM-a: both members start (64^3 Fourier mesh with 128^3 particles accepted: the TO VERIFY of
  A12 R1) and end with exit 0, 10-14 h wall (the seed-1 pair: 45262 and 45040 s on one core at
  128^3; the particle push dominates). Refuted if either stops on the mesh size.
- PM-b: e_pm = |R^{N,wave}(PM 64) - R^{N,wave}(PM 128)| on the analysis mesh ng 128 is of the
  size of the GR mesh term (64/128 change of R_rel, budget B-20261202-232541-75df202: 0.0002,
  0.0054, 0.0070, 0.016, 0.056 at a = 16, 25, 32, 49, 66): within a factor three of it at every
  epoch. Refuted outside a factor three at any of a = 25-66 (then the Newtonian and relativistic
  mesh errors are not the same quantity and e_pm is quoted alone).
- PM-c (the question of A12): with e_pm in quadrature e reaches |Delta R| at a = 25 (needs
  e_pm >= 0.006) and NOT at a = 32 (needs e_pm >= 0.024). Refuted if e_pm(a = 32) >= 0.024 (then
  no epoch has |Delta R| > e and X(a) = e) or if e_pm(25) < 0.006.
It is read by the session after it ends: `nrpic-run finish`, then `newton_wave.py` on the two
64^3 members (a `--members` switch to add), then `budget.py` with that term.

## 2026-12-02 19:07 PST: prediction for the budget with M8 beside it (budget_m8.py), before its run

M8 gives the 128 -> 256 mesh change of the 0.014 member at 8 ppc, the term A12 R3 had only as the
64 -> 128 change. `budget_m8.py` adds mesh014_256 = (1 + R_GR)|1/m(2a) - 1| (m = h_B(M8)/h_B(q0107) at
2a = 32, 50, 64, 98, 132) beside e, not into its definition. Prediction [JUDGEMENT; the m values are not
read yet]: mesh014_256 <= 0.01 at a = 16, 25, 32 (GM2 at one per cell gave 256/128 within 1.1 per cent
of one to a = 64) and <= 0.03 at a = 49, 66 (G3-2's band); smaller than the 64/128 0.014 half (0.0004,
0.014, 0.033, 0.0008, 0.038) at a = 25, 32 and 66, as a converging mesh error would be. |Delta R| stays
above e_m8 at a = 32 (needs a term >= 0.024). Refuted if the 256 term exceeds the 64/128 half at two
or more of a = 25, 32, 66 (then the mesh error does not fall with the cell) or if e_m8 covers a = 32.

## 2026-12-02 19:40 PST: outcomes of M8 (K1, K2, G3-2, E2', G3-5) and of the budget with M8; K3 not read

Runs: reader B-20261203-030511-ac62c8b (`read_m8.py --final`, closed; m8_final.png looked at: the three
band powers lie on one another from a = 2.25 to 143; the K2 ratio is a flat line at one; the G3-2 ratio
stays inside 0.98-1.03 and drops from 1.021 at a = 121 to 0.998 at a = 132 and 0.990 at a = 143; Mr of
M8 lies below q0107 and far below q0060). Its first try B-20261203-030023-2aa3b50 was stopped: the
memory-mapped cold reads ran at 1.3 MB/s per process (on record; the fix reads each dump sequentially
first). Budget B-20261203-033830-2d9aff0 (budget_m8.png looked at). Card time from sacct (ElapsedRaw of
the 17 jobs 6002-6115): 13.82 card-h.
- K1: peak card memory 40553 MiB = 39.6 GiB in all 17 segments: FAILED AS WRITTEN (40-48 GiB) by
  0.4 GiB, not refuted (bound 70 GiB). a = 143 reached (t = 21.916, cycle 2806) without a guard stop
  (no pop.guard.txt): HOLDS. K_max after t = 9 at most -8.6e-4 < 0: HOLDS.
- E2' (8.0-16.4 card-h, refuted above 20): 13.82 card-h, HOLDS.
- K2 (M8/q0060 band amplitude within 2 per cent at every common dump to a = 132): 21 common dumps
  t = 1..21, largest |ratio - 1| = 1.04e-4. HOLDS, by a factor 200 inside its band; eight against one
  particle per cell at 256^3 moves the band as little as at 128^3 (G3-1: 1e-5 to 6e-4).
- G3-2 (M8/q0107 within 0.97-1.03 to a = 132; refuted above 5 per cent at 64, 100, 132): 1.0119
  (a = 64), 1.0110 (a = 100), 0.9982 (a = 132.25); largest |ratio - 1| to a = 132 is 0.0212 (a = 121);
  0.9899 at the last dump (a = 143). HOLDS at every dump. The mesh error of the 0.014 band at 128^3 and
  8 ppc is at most 2.1 per cent in amplitude to a = 132 [VERIFIED by this run].
- G3-5 (Mr <= 0.10 at a = 132): M8 0.0404 (q0107 0.0568, q0060 at 1 ppc 0.177). HOLDS, and inside my
  prediction of 19:00 (0.03-0.07). The 8-per-cell constraint level falls by 1.4 from 128^3 to 256^3.
- K3: NOT READ. The catalogue run B-20261203-030028-e16f186 (friends-of-friends on 2^27 particles, two
  workers) had not finished one catalogue after 38 min (my cost prediction, 10-40 min per catalogue and
  30-120 GB per worker, failed: one worker at 88 GB); [JUDGEMENT, untested] the per-halo loop of
  analyze.halo_catalog scans all 1.3e8 labels once per halo. Stopped at the end of this session (below)
  if it has not ended; K3 needs a catalogue routine that sorts the labels once.
- Budget with M8 (prediction 19:07): mesh014_256 = 0.0001, 0.0054, 0.0113, 0.0127, 0.0013 at
  a = 16, 25, 32, 49, 66 (m(2a) = 1.0001, 1.0058, 1.0119, 1.0109, 0.9987). The part "<= 0.01 at a <= 32"
  FAILED AS WRITTEN at a = 32 (0.0113); "<= 0.03 at 49, 66" holds; smaller than the 64/128 half at
  a = 25, 32, 66 (0.0054 < 0.014, 0.0113 < 0.033, 0.0013 < 0.038): HOLDS, the mesh term of the 0.014
  member falls from 64->128 to 128->256 at those epochs (not at a = 49, where the 64/128 half was
  0.0008). e_m8 = 0.045, 0.018, 0.016, 0.025, 0.062: |Delta R|/e_m8 = 0.09, 0.98, 1.66, 0.34, 0.38.
  With the M8 term a = 25 is covered (0.98) and a = 32 is not (1.66 e_m8): as predicted; not refuted.
  [JUDGEMENT] The term is shown beside e, not inside A12's definition, which already holds the
  64/128 change of R_rel; whether the 128/256 change of the 0.014 member should replace or join it is
  for the gate review. The PM leg (running) is still the one unmeasured term of the reference.

## 2026-12-05 08:06 PST (lead of batch 77): PM leg ended; how it is read; K3 routine; predictions before any number

State read from the files: the PM leg B-20261203-030147-148a354 ended with `# exit=0 end=2026-12-03T13:20:42Z`
(run.log; s014 and s028 both exit 0; cpu 37108 s and 25085 s); its close (`nrpic-run finish`, 106 GiB)
was started 08:03:57 PST detached (log `$S/tmp/finish_pm.log`). M8's close ended (`finished
B-20261201-143118-79d4c7a: completed`, commit 90c67a4fa, pushed). PM-a can be judged now from the logs:
both members started on the 64^3 Fourier mesh with 128^3 particles and ended with exit 0, s014 in 10.3 h
wall (03:01:47Z to 13:20:42Z), s028 in 7.0 h of cpu: PM-a HOLDS (the 10-14 h was the leg's wall).

How e_pm is read (after the close, no number before it). Delta R in the budget is formed against the
check's reference `own_wave.py` (lin128, seed 1, B-20261201-141229-a17e8db); `wave_seed.py` runs that
reader unchanged on any pair of member directories (as for seed 2, B-20261202-093714-2f21ec1). So:
- reader 1 (the budget's): `wave_seed.py --s014 PM64/newton_s014_pm64 --s028 PM64/newton_s028_pm64`;
  e_pm = |R^{N,wave}_lin128(PM 64) - R^{N,wave}_lin128(PM 128, B-20261201-141229-a17e8db)| at a = 16, 25,
  32, 49, 66 (and the same on lin64 beside it).
- reader 2 (the task's): `newton_wave.py` (quasi-static source through the tensor equation, ng 64) with a
  new `--members` switch on the PM 64 pair, against its seed-1 run B-20261201-124716-b4fcace.
PM-b and PM-c stand as written on 2026-12-02 19:00. New, written now [JUDGEMENT]: PM-d, the two readers
give e_pm of the same size: reader 2's |dR_wave| within a factor 2 of reader 1's lin64 value at every
epoch where both exceed 0.002; refuted outside a factor 2 at two or more such epochs (then the reference
term depends on the reader and both are quoted). PM-e: the 64^3 force mesh softens the force below two
128^3 cells, so the PM 64 band power at 2a is LOWER than PM 128 for the 0.014 member at a >= 32 (both
members lose small-scale power; R = sqrt(P028/P014)/4 - 1 moves by less than either member) [JUDGEMENT];
refuted if the PM 64 band power of s014 at a = 64 exceeds that of PM 128.

K3 routine (`scripts/halo_sorted.py`): the labels are sorted once with a stable argsort, so each halo's
member array is the one `np.nonzero(lab == h)[0]` gives. Planted test first (110592 Poisson background
particles, clumps of 50, 150, 400, 1000, 3000 with sigma 0.02, the largest across two faces). Prediction:
(T1) old and new routine give identical catalogues, every field to the bit; (T2) four halos, the four
clumps of >= 100, each with >= 99 per cent of its planted particles and N at most planted + 5 (Poisson
neighbours inside b = 0.2 spacing), the 50-clump not a halo; (T3) new not slower than old. Refuted:
any field different (then the routine is not a drop-in and K3 is not run with it).
K3 run cost on M8, written now [JUDGEMENT]: the friends-of-friends step itself (cKDTree on 2^27 points,
pairs, connected components) 10-25 min and 60-100 GB per worker, the catalogue loop after the sort a
few minutes; five catalogues on 2 workers 40-90 min. Refuted if one catalogue takes over 60 min (then
the FoF step, not the loop, was the cost, and my judgement of batch 72 was wrong). K3 itself as written
on 2026-11-27 19:02 (population/JOURNAL.md): counts above 100 m_N of M8 against q0060 (8, 13, 15, 15, 22
at a = 64, 81, 100, 121, 132) within 2 sqrt(N) + 2.

## 2026-12-05 08:15 PST: outcome of the K3 routine test (B-20261205-160651-2cb5752, closed; halo_sorted_test.png looked at)

- T1 HOLDS: the old routine (`analyze.halo_catalog`) and `halo_catalog_sorted` give the same catalogue
  in every field to the bit (N, M, centre, r_half, sigma_v, GM/r, member tags; 4 halos, 5 groups of
  >= 32).
- T2 HOLDS: four halos at the four planted clumps of >= 100 (150 -> 149 members, 99.3 per cent of the
  planted ones; 400 -> 401; 1000 -> 1000; 3000 -> 3001 across two faces, centre within 1e-4); the
  50-clump is not a halo. The figure shows the four groups on the planted centres, the 3000-clump split
  over the x = 0/8 face as it should be.
- T3 HOLDS: 0.37 s against 3.42 s (the old call ran first and carried the start-up cost; the loop
  itself is not resolved at four halos).
The routine replaces the scan per halo only; the friends-of-friends step is unchanged. K3 on M8 started
08:10 PST with it (B-20261205-161002-ff96350, 2 workers, background).

## 2026-12-05 09:06 PST: K3 on M8, first try with the sort-once routine (B-20261205-161002-ff96350): four catalogues computed, the fifth lost; stopped; prediction for the second try

Outcome: four of five catalogues ended (2152, 1472, 3160, 3011 groups of >= 100 particles; FoF 488, 410,
613, 1058 s; the loop after the sort 10, 42, 11, 16 s). At about 08:52 one of the two pool workers
disappeared and the pool started a fresh one; the task it held was lost and `pool.map` waited for ever
(both workers idle: futex and pipe waits at 09:05). No catalogue was written: analyze_gr writes its
JSON only at the end. Stopped 09:05 (`nrpic-run stop`), closed as stopped. Cause NOT named: the
kernel log is not readable here; a memory kill is possible (worker RSS 17-29 GB, 104 GB free at 08:26
with other users' jobs) [JUDGEMENT, untested]. My cost prediction of 08:06 (FoF 10-25 min, loop a few
minutes, five catalogues 40-90 min on 2 workers) HELD for the four that ended (FoF 7-18 min, loop
under a minute); "refuted if one catalogue takes over 60 min" not reached. Batch 72's judgement (the
per-halo scan was the cost) is only partly right: the FoF step alone takes 7-18 min per catalogue.

Second try (now): two streams of one process each, every catalogue its own invocation with its own
output directory (t14 t18 t21 | t16 t20), so a lost worker loses one time only and every finished
catalogue is on disk. Prediction [JUDGEMENT]: each catalogue 8-20 min, both streams end within 60 min;
refuted (memory as the cause becomes likely) if a stream dies again. K3 itself stands as written
(population/JOURNAL 2026-11-27 19:02); read with `k3_judge.py` over the five directories.

## 2026-12-05 09:13 PST: outcomes of the PM leg (PM-a..e) and of the budget with e_pm (B-20261205-171234-35d33fc)

Runs, all closed: PM leg B-20261203-030147-148a354 (closed 08:27, 1042 files, 113 GB hashed); reader 1
`wave_seed.py` B-20261205-162823-384dc6d; reader 2 `newton_wave.py --s014 --s028` B-20261205-162828-75a7098
(newton_wave.png looked at: the PM 64 curves follow the PM 128 ones; R_wave 0.1575 at a = 49, 0.0593
at 66); budget B-20261205-171234-35d33fc (budget_pm.png looked at: the two references lie on one
another in panel 1; e_pm sits a factor 2.5-11 below the GR mesh term in panel 2; |Delta R|/e above one
at a = 25 (barely) and 32 in panel 3, the curves with and without e_pm on top of each other).
- PM-a HOLDS (both members ran on the 64^3 Fourier mesh with the 128^3 particles; exit 0; s014 10.3 h).
- e_pm (ng 128, the budget's reader) = 0.0001, 0.0013, 0.0014, 0.0065, 0.0109 at a = 16, 25, 32, 49, 66;
  on ng 64 and by reader 2 (identical to 5 digits) 0.0001, 0.0005, 0.0001, 0.0062, 0.0088.
- PM-b REFUTED: e_pm/(GR mesh 64/128 term) = 0.24, 0.20, 0.40, 0.19 at a = 25, 32, 49, 66: outside a
  factor three at a = 25, 32, 66. The Newtonian force-mesh error of the reference is 2.5-5 times smaller
  than the relativistic mesh error of R_rel; the two are not the same quantity, and e_pm is quoted alone.
- PM-c REFUTED by its first clause: e_pm(25) = 0.0013 < 0.006, so e_pm does not bring e up to |Delta R|
  at a = 25 (|Delta R|/e = 1.02 with e_pm; 0.98 only with M8's term beside it, as before). Its second
  clause holds: e_pm(32) = 0.0014 < 0.024; a = 32 is not covered.
- PM-d HOLDS: the readers agree on ng 64 at a = 49, 66 (the only epochs where both exceed 0.002).
- PM-e HOLDS: the s014 band amplitude at t = 14 (a = 64) on PM 64 is 0.9954 of PM 128.
- Budget: e with e_pm = 0.0450, 0.0171, 0.0112, 0.0223, 0.0625; with M8's term as well (e_m8_pm) 0.0450,
  0.0179, 0.0159, 0.0257, 0.0625. |Delta R| = 0.004, 0.017, 0.026, 0.009, 0.023, so |Delta R|/e = 0.09,
  1.02, 2.35, 0.38, 0.37 and |Delta R|/e_m8_pm = 0.09, 0.98, 1.66, 0.33, 0.37. Against the PM 64
  reference Delta R would read -0.019 and -0.028 at a = 25, 32 (same sign, slightly larger).
Reading as written (A12): "No relativistic departure is claimed from these runs, whatever they show."
With every measured term in, |Delta R| at a = 32 is 2.35 e (1.66 e with M8's term): a departure CANNOT be
claimed (A12 forbids it, and the terms not measured remain: the shift's presence after a ~ 30, CHECK.md
B2). The statement at a = 32 is the bound X(32) = |Delta R| + e = 0.037 (0.042 with M8's term).
What this rules out [JUDGEMENT]: the reference's own force mesh is not the cause of the a = 25-32
offset; the measured terms left that could be are none; unmeasured: the shift's share after a ~ 30 and
a second GR mesh member at 0.028 (M8b).

## 2026-12-05 09:28 PST: K3 read (catalogues B-20261205-170615-ba105f2, judgement B-20261205-172713-4efb7a1; k3.png looked at)

Second try: five catalogues in two single-process streams, 21 min, no worker lost; FoF 218-483 s, loop
5-14 s per catalogue. My cost prediction of 09:06 ("each 8-20 min") FAILED as written on the fast side
(3.7-8.3 min each); "both streams within 60 min, none dies" HELD. The judgement script's first try
(B-20261205-172713... preceded by B-20261205-172705-d50ba15) failed on a numpy bool in the JSON; fixed, rerun.
- K3 HOLDS as written: halos above 100 m_N, M8 (256^3, 8 ppc) against q0060 (256^3, 1 ppc): 9/8, 11/13,
  14/15, 8/15, 11/22 at a = 64, 81, 100, 121, 132; band 2 sqrt(N) + 2 = 7.7, 9.2, 9.7, 9.7, 11.4; at
  a = 132 the difference (11) sits just inside the band.
- The refutation K3 names (the 8-ppc counts rising past the band toward the 128^3 counts 11, 13, 24,
  31, 30) did not happen: the counts stay with q0060 or fall below it. As K3 was written, GM3's failure
  (256^3 fewer halos than 128^3) is then NOT a sampling effect of one particle per cell.
- Not predicted: M8's largest group is 6.1 and 6.0 (mass units of the catalogue) at a = 121, 132
  against 1.9 and 1.8 in q0060 (2.0 against 1.4 at a = 100). [JUDGEMENT, untested] At eight particles
  per cell friends-of-friends at b = 0.2 of the (eight times smaller) mean spacing links neighbouring
  halos through better-sampled bridges, so the counts above the limit fall at late times because groups
  merge in the catalogue, not because fewer halos form. A test: the same catalogue with b = 0.1 or a
  spherical-overdensity finder on M8 at a = 121 (processors, about 10 min); not run.
