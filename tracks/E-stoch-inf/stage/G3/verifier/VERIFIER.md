# Fresh verifier of G3, Track E: verdict (batch 53, 2026-12-01)

Decisions 0016, 0061 item 6, 0064 item 3. The verifier produced nothing of what it checks and worked from the
artefacts: the member dumps and logs, the per-mode lockstep records, the reference sample arrays, the importance-
sampling JSON, the note's ledger. Own reader and own map (`vlib.py`), tested on an analytic field before use.
Predictions and outcomes in order: `JOURNAL.md` entries 1-6. Every number below carries its run id.

## 1. Verdict in brief

- The statistic is reproduced from the dumps with an independent reader and an independent map. Zeta of all 288
  boxes (256 baseline, 32 level 2) agrees cell by cell with the track's saved zeta to the float32 rounding of the
  saved files (max 1.23e-7, rms <= 1.26e-8 in every box; E-20261201-232801-d2ee631). The pairing is right.
- (V) is reproduced and FAILS as written: +0.30 +- 0.06 per cent, 5.4 combined s.e. by my errors (5.0 by the lead's).
  The NR error is right: the measured pair-to-pair scatter of the box variance (0.378 per cent) equals the Gaussian
  prediction from the run's own lattice spectrum (0.389 per cent).
- (T) is reproduced: every item within 3 combined s.e.; my values equal the ledger's to its digits for the lattice
  side, with small differences on the reference side of F_+(3) (row 166/167).
- A4, A5, level 2 and the R39 numbers are reproduced.
- New, and the first thing the reviewer should weigh: with the same random numbers the box variance falls by
  0.055 per cent from 128^3 to 160^3 (seed 0, s = 1 and s = 1/2 alike), and the box's excess over its own linear
  lattice sum is first order in the amplitude (E-20261201-233212-8685893). The (V) excess therefore rests on one
  mesh, and one mesh step moves it by about a fifth of itself (one combined s.e. of (V)). R39 places the excess
  inside the reference's coarse-graining dependence; the mesh moves the lattice side by a comparable fraction. Neither
  identifies its cause.
- Not done (said plainly in section 7): my own one-patch integrator (V4 of VERIFIER_LIST), the importance sampler
  (its numbers are read from the track's JSON), G3-C and G3-R (V9), the A8 record (ledger row 180).

## 2. What was run

| Run | What | Outcome |
|---|---|---|
| E-20261201-230955-627cf32 | reader on an analytic wave field, release processor build core-v0.7, NRSFDMP1 and NRSFDMP2, eight blocks | max error phi 5.6e-17, Pi 2.9e-15; a block shift would show 0.02 (V-P1 holds) |
| E-20261201-232801-d2ee631 | inventory; zeta, R^NR, d phi, d Pi of 288 boxes; DOP853 spot checks; cell-by-cell against the track's zeta | 7680 spot cells, max 2.3e-11 e-folds; track zeta within 1.23e-7 everywhere (V-P2..V-P4 hold) |
| E-20261201-234450-f747891 | (V), (T), A4, A5, level 2, R39 from the boxes and the reference samples; five figures | section 3 |
| E-20261201-234650-5dc8b71 | rows 172, 173, 175 and nu = 4 against the importance-sampled reference | section 5 |
| E-20261201-233212-8685893 | box variance over its lattice sum against amplitude (128^3, s = 1, 1/2, 1/4) and mesh (160^3) for seed 0 | section 4 |
| E-20261201-231202-9226135, E-20261201-231210-e5a5ee8, E-20261201-232614-f6fff2d | smoke tests: one failed (restart logs), one stopped (DOP853 crawled), one completed | on record, JOURNAL entry 3 |

My map: zeta = -1/2 ln(chi/<chi>) + DN(phi, v) - <.>, v = Pi/(-K/3), DN by classical RK4 in N on a 28 x 12 Chebyshev
grid over each box's (phi, v) rectangle, crossing of phi_e by Hermite interpolation; checked per box against DOP853 in
cosmic time. phi_e from my own background integration of the deck's (phi0, pi0). V'/V in factored form (JOURNAL
entry 3: the expanded form cancels to 1e-7 of its terms at the inflection point's double root; harmless for G3).

## 3. Verdict per item beside the lead's

| Item | Lead (EVIDENCE.md, ledger) | Verifier | Verdict |
|---|---|---|---|
| Inventory and pairing (A5) | 128 pairs, 256 boxes; 16 level-2 pairs | 128 seeds 20262000-127 with both signs; 16 level-2 pairs; members differ only in rng_seed and noise_mode_scale (one deck copy, two override sets that change only the dump layout); 23 doubled members with equal sha256 | reproduced; pairing right |
| Table map (V1) | spot check <= 5.9e-9 on every member | my map on all 288 boxes, not one: max 1.23e-7, rms 1.26e-8 against the saved float32 zeta (the half-ulp of float32 at the largest zeta is 1.2e-7) | reproduced on every member |
| (V) first clause | +0.00303 +- 0.00060, 5.0 s.e., FAILED | +0.00302 +- 0.00056, 5.4 s.e. (reference s.e. 4.5e-4 by 100 batch means; the lead uses the Gaussian 5e-4) | reproduced; FAILS as written |
| (V) second clause (< 0.01) | holds | holds | reproduced |
| NR over the lattice sum | 1.00157 +- 0.00033 | 1.00151 +- 0.00033 over each box's own lockstep sum at N_f; 1.00157 over the reference's sum at N_e (the two sums differ by 6.3e-5; [JUDGEMENT] the linear evolution from N_f to N_e, up to 5.8e-5 per mode in the reference JSON) | reproduced; the ledger should say which sum |
| Errors of (V) | pair s.e. | measured relative s.d. of the pair variance 0.00378 against the Gaussian prediction 0.00389 from the lattice spectrum; mirroring does not reduce it (both members share the Gaussian part) | the errors are right |
| (T) skewness | 0.01971 +- 0.00001 vs 0.01985 +- 0.00088 (-0.2) | 0.019713 +- 0.000007 vs 0.01985 +- 0.00089 (-0.15) | reproduced |
| (T) excess kurtosis | 0.0004 +- 0.0007 vs 0.0015 +- 0.0015 (-0.6) | 0.0004 +- 0.0007 vs 0.0015 +- 0.0015 (-0.7) | reproduced, pull -0.7 not -0.6 |
| (T) F_+(3), F_-(3) | -1.7, +1.2 s.e. | -1.86, +1.12 (reference F_+(3)/Q(3) 1.106 from the pooled 8e6 direct paths; the ledger 1.104) | reproduced with another number; I did not find which reference sample gives 1.104 |
| (T) F_+(4), F_-(4) against importance sampling | -0.1, +0.8 | -0.08, +0.78 (reference values read from the track's tilt JSON, E-20261125-160658-855db8c, not recomputed); against direct sampling -1.5, -0.6 | reproduced given the track's IS numbers |
| (T) A(3), A(4) | 0.0860 vs 0.0996 (-2.1); 0.204 vs 0.2095 (-1.7) | 0.08597 vs 0.1003 (-2.1); 0.2045 vs 0.2095 (-1.73) | reproduced |
| A4 state at N_f | +0.00303 +- 0.00060 (d phi), +0.00288 +- 0.00060 (d varpi); skewness within 0.22 s.e. | +0.00302 +- 0.00056, +0.00287 +- 0.00056; skewness pulls +0.18, +0.21; unit map on the box means 2e-10 (phi) | reproduced |
| A5 even part | a_zeta 6.647e-3 (sd 8.1e-8), a_R 3.01e-4 (sd 8.0e-8); mirroring gain 40.4 | 6.6467e-3 (sd 8.0e-8), 3.009e-4 (sd 8.0e-8); gain 40.4 (ratio of standard errors, 256 single boxes over 128 pairs) | reproduced |
| Level 2 (16 pairs) | variance +2.56e-4; skewness +1.81e-4 +- 1.7e-6; F_pm(3) at most 1.1 per cent per pair | +2.56e-4 +- 1.3e-6; +1.81e-4 +- 1.7e-6; F_+(3) +0.29 +- 0.08 per cent, at most 1.12 per cent per pair; rms(zeta_L2 - zeta_L0) 0.048-0.049 sigma_lin | reproduced |
| R39 | D = +0.00315 +- 0.00018 (17.6 paired s.e.); 0.05: +0.00037 +- 0.00006; skewness -0.00016 +- 0.00045 | var(0.1)/var(0.01) - 1 = +0.00316 +- 0.00019 (delta method; batch means 0.00020), +0.00315 in units of the lattice sum; 0.05: +0.00037 +- 0.00007; skewness -0.00016 +- 0.00041; path correlation 0.993 | reproduced; s.e. 5 per cent larger |

Is the pairing right: yes (V-P2). Are the errors right: the NR errors yes (measured scatter = Gaussian prediction
within 3 per cent); the reference variance error is between 4.5e-4 (batch means) and 5e-4 (Gaussian formula), which
moves (V) between 5.0 and 5.4 s.e.; it fails either way.

Could R39 have come out otherwise: in principle yes (rule (a) of g3 entry 20 refutes coarse-graining if D < 0.0014 or
below three paired s.e.; at sigma = 0.05 the paired D is only 0.00037). In practice the outcome was foreseeable: entry
20 quotes, before the paired run, the unpaired values 0.99855 (0.01) and 1.0025 (0.1), i.e. D about +0.004; my
unpaired cross-check from the independent streams gives +0.0039 +- 0.0008. Rule (b) has two clauses. The first
(D >= NR excess minus its error) holds. The second ("NR inside the range the reference spans over sigma in [0.01,
0.1]") holds only for the composite reference, pooled 8e6 at 0.01 plus the paired D (NR - ref(0.1) = -0.00014 +-
0.00059). On the paired run's own three values (0.99684, 0.99721, 0.99998 of the lattice sum, each +- 0.0012 unpaired)
NR (1.00157 over the same sum) lies 1.3 unpaired errors ABOVE the top. "Consistent within errors" is supported;
"lies within" is stronger than the paired run alone shows. [JUDGEMENT]

## 4. New finding: the box variance depends on the mesh (V-P11, V-P12; run E-20261201-233212-8685893)

Seed 20262000, E_s = pair mean of var(zeta)/sigma_lin,s^2 - 1, same random numbers on both meshes and at every s:

| | s = 1 | s = 1/2 | s = 1/4 |
|---|---|---|---|
| 128^3 (G3-C dumps) | 2.713e-3 | 2.649e-3 | 2.633e-3 |
| 160^3 (G3-R dumps) | 2.162e-3 | 2.098e-3 | - |

- The excess over the lattice sum is first order in the amplitude: only 8.6e-5 of it scales with s^2. [VERIFIED]
- From 128^3 to 160^3 it falls by 5.51e-4 at s = 1 and at s = 1/2 alike. [VERIFIED, one seed, two meshes]
- The 128-pair mean excess over the lattice sum is +0.151 per cent; one mesh step removes 0.055 per cent of it. With
  the order 5 of the G3-R factor the 128^3 discretisation part would be about 0.08 per cent, with order 2 about 0.15
  per cent, i.e. between half and all of the lattice-side excess. [JUDGEMENT: the order is not measured]
- Consequence: (V) at 128^3 fails by 0.30 +- 0.06 per cent; the mesh dependence is of the size of one combined s.e.
  per mesh step. A statement that the lattice variance differs from one-patch delta N needs the mesh limit first.
  Figure `fig_resolution_amp.png` (looked at): two parallel lines in s^2, 0.55e-3 apart.

## 5. Table XVII (ledger "Tail statistics", 22 rows, run E-20261201-190515-3c07e93) against my numbers

| Row | Ledger | Verdict |
|---|---|---|
| 161 pairs and boxes | 128, 256 | reproduced |
| 162 (V) | 3.03e-3 +- 6.0e-4 (5.0) | reproduced with another error: 3.02e-3 +- 5.6e-4 (5.4) |
| 163 NR and ref over lattice sum | 1.00157 +- 0.00033; 0.99855 +- 0.00050 | reproduced (1.00157 over the reference's sum at N_e, 1.00151 over the box's own; 0.99856 +- 0.00045) |
| 164 skewness | 0.01971 +- 0.00001; 0.01985 +- 0.00088; -0.2 | reproduced |
| 165 excess kurtosis | 0.0004 +- 0.0007; 0.0015 +- 0.0015; -0.6 | reproduced with another number: -0.7 |
| 166 F_pm(3)/Q(3) | 1.087, 0.915; 1.104, 0.904 | lattice reproduced; one patch 1.106, 0.904 |
| 167 F_pm(3) in s.e. | -1.7, 1.2 | reproduced with another number: -1.9, 1.1 |
| 168 F_pm(4)/Q(4) | 1.234, 0.815; 1.235, 0.807 | lattice reproduced; one patch read from the tilt JSON (1.235, 0.807), not recomputed |
| 169 F_pm(4) in s.e. | -0.1, 0.8 | reproduced given the tilt JSON |
| 170 A(3) | 0.0860 +- 0.0002; 0.0996 +- 0.0064; -2.1 | reproduced (one patch 0.1003 +- 0.0067 from my pooled sample) |
| 171 A(4) | 0.204 +- 0.003; 0.2095 +- 0.0007; -1.7 | reproduced given the tilt JSON |
| 172 skewness of R^NR | 0.00089 +- 0.00000 | reproduced (0.000892 +- 3.4e-7) |
| 173 mirroring gain | 40.4 | reproduced (40.4 as a ratio of standard errors; 57.2 as a ratio of standard deviations) |
| 174 a_zeta, a_R | 6.647e-03 (sd 8.1e-08); 3.01e-04 (sd 8.0e-08) | reproduced |
| 175 even part of F(3) | 0.172 +- 0.001 | reproduced (0.1723 +- 0.0007) |
| 176 R39 | +0.00315 +- 0.00018 (17.6); skewness -0.00016 +- 0.00045 | reproduced with another error: +0.00315 +- 0.00019 (16.2); -0.00016 +- 0.00041 |
| 177 level 2 | +2.56e-04; +1.81e-04 +- 1.7e-06 | reproduced |
| 178 A4 variances | +0.00303 +- 0.00060; +0.00288 +- 0.00060 | reproduced (+0.00302, +0.00287, +- 0.00056) |
| 179 A4 skewness | +0.0002 (+0.2); +0.0002 (+0.2) | reproduced (+0.00015 (+0.18); +0.00019 (+0.21)) |
| 180 A8 record | 2.8e-06, 5.0e-05; 2.5e-06, 4.3e-05 | NOT CHECKED |
| 181 G3-C factors | 8.4e-04, 6.8e-04 | NOT CHECKED |
| 182 G3-R | 3.12; 2.63 | NOT CHECKED |

Nothing reproduced contradicts the ledger. Rows 162, 165, 167, 176 carry a different last digit of an error or pull;
row 166's one-patch F_+(3) is 1.106 in my reading against 1.104.

## 6. What the package may claim, and what not

Rests on one seed set (20262000-20262127, one realisation per seed and sign), one mesh (128^3; the 160^3 check of
section 4 and G3-R use seed 0 only), one box and band (L = 2 pi, |n|^2 <= 1024), one window in the code (sigma = 1),
one card build (core-v0.7), geodesic slicing, one reading time N_f = N* + 10 and one end surface N_e = N* + 15, one
one-patch integrator (step 2e-3, its lattice density of states). Every G3 statement does.

May claim [VERIFIED from the artefacts]:
- the tail shape items of (T) agree with one-patch delta N of the same band within three combined s.e. at 128^3,
  with errors stated (the ledger and the note carry them);
- the lattice zeta is positively skewed in every box (all 256 single-box skewnesses between 0.0086 and 0.031), with a
  quadratic coefficient a_zeta = 6.647e-3 that is the same in every pair to 1.2e-5 of itself;
- level 2 changes the statistics by the amounts of rows 177 (the note's "at most one per cent in any pair" should
  read 1.1 per cent: 1.12 per cent measured);
- (V) fails as written, stated as failed (EVIDENCE.md, OPEN.md, CHECKLIST C3/C7, the note: "The difference stands as
  a failure of the variance criterion as written") - correctly;
- the variance excess sits in the state at N_f (A4), not in the map shared by reading and reference.

May not claim:
- that the lattice and one-patch delta N differ in the variance, or that they agree in it: the 128^3 excess changes by
  a fifth of itself per mesh step (section 4), and the reference moves by the same amount between sigma = 0.01 and 0.1;
- that the excess "is" the coarse-graining dependence of the reference: R39 shows the reference is not unique at this
  level, not that the lattice corresponds to sigma near 0.1 (the code's window is sigma = 1; the reference's change
  is steep, 0.037 per cent at 0.05 and 0.316 per cent at 0.1, so no extrapolation to 1 is meaningful);
- anything about the variance or the tails beyond 128^3, this band, this box, geodesic slicing.

Before a variance statement (agree or differ) is made: (a) the box variance in the mesh limit, at least a third mesh
or pairs at 160^3 and 192^3 with the same random numbers (paired, so a few seeds suffice: the mesh change is first
order and seed-independent to the extent the per-mode error is); (b) the reference's sigma -> 0 limit and its step
dependence (dN) on the same paired streams; (c) the two sides' deviations from the common linear lattice sum
(+0.15 per cent lattice, -0.14 per cent one patch) each explained or bounded.

## 7. Not done

- V4 of VERIFIER_LIST: an own one-patch integrator with >= 1e6 paths. I read the track's sample arrays (columns
  documented in `ref_spec.py`) and recomputed every statistic from them; I did not regenerate them.
- The importance-sampled nu = 4 reference: its F values are taken from the track's tilt JSON, not recomputed.
- V9 (G3-C three-amplitude factors, G3-R departure factors), ledger rows 181-182; the A8 record, row 180.
- The note's sentence "field and momentum stay correlated as in one patch, to 3e-6 of one": the box correlation was
  not computed (the reference's correlation was).

## 8. What the gate reviewer should open first

1. Section 4 here and `scratch/E-stoch-inf/E-20261201-233212-8685893/fig_resolution_amp.png` with
   `resolution_amp.json`: the mesh dependence of the box variance at fixed random numbers.
2. `scratch/E-stoch-inf/E-20261201-234450-f747891/fig_v_variance.png` and `stats.json` key "V", "R39": the (V)
   failure, its errors, and the reference ladder 0.01 / 0.05 / 0.1.
3. `g3/JOURNAL.md` entry 20 (rule P20-5 (a)-(c), written with the unpaired D about +0.004 already known) beside entry
   21 (rule (b) met through the composite reference), and the note's sentence "The lattice variance lies within this
   coarse-graining dependence of the reference".
4. `fig_t_pulls.png`, `fig_onepoint.png` (same run): (T).

## 9. Requests

- To the lead of E: (1) state the mesh dependence of section 4 beside (V) and R39 in EVIDENCE, OPEN and the note, and
  drop or qualify "lies within" (section 3, last paragraph); (2) ledger row 163: name the lattice sum (reference at
  N_e or box at N_f); (3) note, Sec. "What the comparison does not yet cover": "at most one per cent" -> 1.1 per cent;
  (4) decide whether a paired 160^3 (and 192^3) set of a few seeds is queued to bound the mesh part of (V) before the
  gate review signs a variance statement (a card request for orch, not made here).
- To core: none. Remark only: the expanded dV/dphi of the inflection potential (scalar_field.hpp) loses about seven
  digits at the inflection point's double root (JOURNAL entry 3); irrelevant at G3's precision.
