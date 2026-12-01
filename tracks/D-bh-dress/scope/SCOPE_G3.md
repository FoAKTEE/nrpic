# SCOPE of Track D at G3: growth law and the dress profile (written before any G3 production run)

Owner D-bh-dress. Written 2026-11-27 by the lead of batch 34 under decision 0045 item 2, before any
production run of G3, for an independent review that reads it next. No production run is queued before
that review; the only card run of this session is the excision-guard test EG8 (scouting, `excguard/`,
queue entry q0085), which the decision puts first. Every number here carries its source (run id, file
and line, or decision); numbers not yet measured are labelled [JUDGEMENT] or [TO VERIFY]. Numbers in
the criteria are fixed by this text: a later change is a dated amendment below the text, with its
reason, and does not rewrite a criterion after a run has been read.

Sources: brief S4 (lines 394-405) and sheet 9.7 (lines 766-783); `scope/SCOPE.md` sections 1, 3, 5;
`stage/G2/GATE_REVIEW.md` section 5 (the reservations that are conditions here); `stage/G2/VERIFIER.md`
section 4; `coord/INTERFACES/finder_stop.md`; g2long JOURNAL entries 5, 6, 19, 24, 27.

## 1. Claims of G3

The sheet asks at G3 for "three-way convergence of the growth law and the spike profile; the upper limit
from the null test" (brief line 779). Decision 0045 item 2 names the growth law of a black hole fed by dark
matter and the profile of the dress it leaves. Three claims, in order of weight:

- **Claim G (growth law).** The apparent-horizon mass M_AH of a black hole of initial mass M fed by cold
  collisionless dust from the Hubble flow of the data ES-F (flux_tools/esf_data.py, data run
  D-20261121-203042-82deeec: plateau density rho0 = 3.71818e-6 M^-2, H = 5.58116e-3/M, shells with the
  Newtonian energy -M/R0, dust from 3-5 M to 52-60 M, M_tot = 3.7387 M) as a function of the proper time
  of the matter it swallows, converged in cell size (three members inside the convergent regime) and in
  particle number (three members), against the exact Lemaitre-Tolman-Bondi growth M_LTB(tau) = m(R0) at
  tau_H(R0) (`esf_growth.csv` of the data run). The scale factor of the unperturbed flow,
  a(tau) = (1 + 3 H tau / 2)^(2/3), relabels tau; the growth law is quoted as M_AH(a) beside the exact
  curve, the Newtonian cold-infall expectation (note eq. for M_ta, SCOPE section 4) and a
  Zel'dovich-Novikov-type fit (2608.13206, SCOPE section 5), the last two as comparisons, not criteria.
- **Claim D (dress profile).** The profile of the matter around the growing hole in the strong field,
  from 1.5 areal horizon radii to 40 M, at the times the runs reach, against the exact LTB profile of the
  same data. In this cold, spherical set-up every shell that turns around is captured (capture for
  L < 4M; note section II B and the secondary-infall baseline: "the black hole captures nearly all
  infalling matter" at the turnaround radii a full-relativity run reaches), so the dress the hole leaves
  at a given time is the profile of the shells still falling in; it is the strong-field profile that
  Newtonian dress calculations cannot give and that the exact solution can check. A bound, non-captured
  dress needs matter with angular momentum above the capture limit and new initial data; it is not part
  of this scope (section 8).
- **Claim N (null test, the sheet's upper limit).** The upper limit k_95 on a coupling exponent of a
  vacuum black hole (SCOPE section 3, wording of 3.6), read with the converged finder.

## 2. Set-up common to every G3 run (the conditions of decision 0045 item 2)

- Executable: release core-v0.8, `.work/build_gpu_v08/src/athena` (cards), `.work/build_cpu_v08/src/athena`
  (processor smoke tests and re-searches).
- Converged finder with its diagnostics in every run: `<fastflow> polish_iterations_0 = 100`,
  `mass_tol_0 = 1e-5`, `flow_iterations_0 = 400`, `diagnostics = true` (finder_stop.md sections 1, 2, 6:
  within 6.3e-9 of the tight rule on Track D's dumps, card and processors agree to 2.2e-16). Every horizon
  number is read with the status file: a search that is not found is dropped, never read from the
  repeated summary line. Angular grid `ntheta = 16, lmax = 8` in every member (the offset of this grid,
  -1.80e-4 to -1.85e-4 against ntheta 32/lmax 16 on the vacuum puncture [Track D runs
  D-20261124-130935-fdca920, D-20261124-140606-286a302], cancels between members and is carried as a bias
  against the exact solution; measured once more in G3 by a processor re-search of four restart files of
  G-8 at ntheta 32).
- Horizon excision on to the end: `ah_exc_factor = 0.8` with `ah_exc_max_growth = 10` at
  `initial_radius_0 = 0.8` (guard radius 8 M: core's advice is a guard radius about half above the
  largest coordinate radius expected, core outbox 2026-11-26 "v08-guard-and-polishing"; FK's smallest
  radius reached 4.53 M at 399.5 M, and G3 runs end at 400 M) if EG8's prediction E1 holds (EG8 tests
  the mechanism at factor 8); otherwise FK's remedy
  (`initial_radius_0 = 1.6`, guard 6.4 M with the default factor 4), which G2 verified (g2long entry 19:
  all 119848 removals by reason 3 to 399.5 M). A run in which a dust removal after the first 2 M of a
  segment is by reason 2 is flagged and its growth after that time is not counted.
- The horizon stays inside the finest level for the whole run, in every member: the finest level must
  cover a cube of +-6 M (FK's smallest horizon radius reaches 4.53 M at 399.5 M, g2long entry 19). This is
  true of the M/8 deck (64 blocks of 3 M on level 7, g2long entry 4). It is NOT true of G2's M/16 member
  FL16, whose level 8 covers +-3 M (64 blocks of 1.5 M): its horizon left level 8 near 200 M
  [JUDGEMENT from the radii; TO VERIFY by the block list and the summary radii of FL16]. G2's late M/16 -
  M/8 offset (+5.8e-4 mean over 250-299 M, GATE_REVIEW section 5 item 1) may come from it; G3's members
  are built so that it cannot.
- Gauge: plain 1+log lapse with the Gamma-driver shift (shift_Gamma 0.75), cfl 0.25, no lapse_leak
  (decision 0025 item 3); outer faces +-768 M; restart every 25 M (about 8 minutes of card time at M/8);
  tlim 400 M; data, tracers (tags 0-139, m = 1e-30) and outputs of ES-FL.
- Envelopes, not single samples: every comparison between members or with the exact solution is quoted
  as the maximum and the mean of the quantity over windows (50 M of coordinate time, or 10 M bins of
  tau_rem) together with its scatter, never as the value at a few named times.

## 3. Members (the ladder)

| Id | Mesh at the horizon | Particles | Change from G-8 | Purpose |
|---|---|---|---|---|
| G-8 | M/8 (ES-FL hierarchy, level 7 to +-6 M) | N (850724) | none (EG8's deck, tlim 400 M) | base member |
| G-12 | M/12: the whole hierarchy refined by 1.5 (root 144 cells over +-768 M, blocks of 24) | N | root nx 96 -> 144 | third mesh member inside the regime |
| G-16 | M/16: level 8 added over +-6 M | N | refined region of level 8 +-5.9 M | finest mesh member |
| G-8-4N | M/8 | 4N (3402632, data D-20261124-130942-29c5de2) | particle file | particle leg |
| G-8-16N | M/8 | 16N (about 1.36e7; data to be made by esf_data.py at lattice h/2.52) | particle file | particle leg |
| G-8-e1 | M/8 | N | `shift_eta = 1.0` (from 2.0) | gauge leg |
| V-8 | M/8 vacuum control (V-1L's deck with the converged finder, tlim 400 M) | 140 tracers | finder, diagnostics | finder floor on core-v0.8 |

Why M/12 and not M/32: a level 9 that holds the horizon to 4.5 M needs about 4096 blocks and four times
the steps of M/8, some 36 times its cost [JUDGEMENT from block counts], far beyond the allotment; M/4 is
outside the convergent regime (decisions 0039 item 4, 0041 item 4). With h = 1/8, 1/12, 1/16 the ratio of
successive differences is (1 - (2/3)^p)/((2/3)^p - (1/2)^p): 2.86 for p = 2, 1.96 for p = 1, 5.9 for p = 4.
G-12 refines every level, G-16 only the innermost; the two refinements differ away from the hole, which is
stated with the results (the growth is read at the horizon, inside the finest level of each).

Smoke tests on processors before any card run of a new deck (two cycles; the block count by level; the
finest level covers +-6 M; the finder found at t = 0 within 3e-4 of ES-F's 0.9915; for G-8-16N the memory
of the particle file and of the card). Cost of each new deck from its smoke test (zone-cycles per second
and blocks) before it is queued; a deck whose measured cost exceeds its cap below by more than 30 per cent
is not queued without an amendment.

## 4. Claim G: statistic, estimator, criteria, refutation

Statistic. For each removed dust particle (tags >= 140, reason 3) with proper time at removal tau_rem,
r(tau_rem) = M_AH(first found search at or after t_rem) / M_LTB(tau_rem) - 1 (G2's (iii), as
`g2runs/tools/esf_criteria.py` reads it, with the status file added).
Estimator. The median of r in 10 M bins of tau_rem with at least 20 removals (e_h(bin)), and its
envelope E_h = max over bins with tau_rem in [50 M, tau_end] of |e_h|. Second form, free of the removal
rule: Delta M_h(t) = M_AH(t) - M_AH(20 M) of the members, differences between members as window
envelopes (max |.| and mean over 50 M windows).

Criteria (fixed now):
- G3-G1 (accuracy). Every counted bin of every member at N or above within +-0.5 per cent
  (G2's band was +-1 per cent; with excision kept on FK's bins lay in [+0.162, +0.249] per cent, g2long
  entry 19). Refuted if a counted bin of any member is outside +-0.5 per cent; the growth law is then
  quoted at the G2 band only.
- G3-G2 (mesh convergence toward the exact solution). With the shell-lead correction of section 6
  applied, E_16 < E_12 < E_8 and the window means of e_h ordered the same way in at least 80 per cent of
  the 10 M bins after 100 M; the observed order from the three members p_G in [0.5, 4]. Refuted if the
  ordering fails or p_G is outside that range: then no order is claimed and the mesh error is quoted as
  the envelope of |e_8 - e_16|.
- G3-G3 (mesh convergence of the growth, free of the exact solution). The window envelopes of
  D_8,12 = Delta M_8 - Delta M_12 and D_12,16 = Delta M_12 - Delta M_16 after 100 M satisfy
  env(D_8,12) > env(D_12,16) in every 50 M window, with ratio within [1.5, 8]. Refuted otherwise.
- G3-G4 (particle number). At M/8 the window rms of M_AH(4N) - M_AH(16N) is below that of
  M_AH(N) - M_AH(4N) in every 50 M window after 50 M, ratio in [1.4, 3] (2 for noise falling as N^-1/2;
  G2 gave 1.9-3.1 for N/4, N, 4N, conv3 D-20261126-055249-505b079); the window means of e_h of N, 4N, 16N
  agree within 0.1 per cent. Refuted if the ordering fails in any window or the ratio leaves [1.2, 4].
- G3-G5 (growth law). The logarithmic slope s_h(a) = d ln M_AH / d ln a over windows of 0.1 in ln a of
  the finest member equals the exact s_LTB(a) within 0.03 in every window from tau = 50 M to tau_end, and
  the three mesh members' slopes are ordered toward it. Refuted if any window of G-16 misses by more than
  0.03.

## 5. Claim D: statistic, estimator, criteria, refutation

Statistic. The areal radius of labelled shells: every dust particle carries its Lagrangian label R0
(`esf_labels.npz` of the data run). At each snapshot (snap_dt 25 M) the particles of the run are binned
by label (bins of 1 M in R0 from 6 to 52 M); the coordinate radius of each is mapped to an areal radius
with the tangential metric of the z = 0 slice dump nearest in time (R = r sqrt(gamma_yy) on the x axis,
spherical symmetry [JUDGEMENT, checked by the same map on the y axis]); the proper time of the bin is that
of the tracers of the nearest label (trajmet index 12). The exact profile is the cycloid R(tau; R0) of
each shell. The dress profile is the enclosed rest mass outside the horizon,
m_d(< R) = sum of the rest masses of particles with areal radius between R_AH and R,
read against the exact m_d,LTB(< R) at the same proper times, and the density
rho(R) = dm_d / (4 pi R^2 dR) in logarithmic bins of R from 1.5 R_AH to 40 M.
Estimator. The ratio q(R, t) = m_d(< R) / m_d,LTB(< R) - 1 per bin and snapshot; its envelope over the
snapshots from 100 M to tau_end; the logarithmic slope of rho over 1.5 R_AH to 10 M and 10 to 40 M.

Criteria (fixed now):
- G3-D1 (accuracy). |q| <= 2 per cent in every bin with at least 400 particles, at every snapshot from
  100 M, at G-16 and at G-8-16N, with the lead correction of section 6 applied to the exact side. Refuted
  if a bin misses; the profile is then quoted with its measured offset.
- G3-D2 (convergence). The envelopes of q order as M/8 > M/12 > M/16 and N > 4N > 16N in each radial
  bin within 10 M of the horizon. Refuted if either ordering fails in more than one bin in five.
- G3-D3 (slope). The inner slope d ln rho / d ln R over 1.5 R_AH to 10 M of the finest member equals the
  exact one within 0.05 at every snapshot from 100 M. Refuted otherwise.
- The map from coordinate to areal radius is tested first on t = 0 data (areal radius of the data R0 to
  1e-3 relative, as the verifier's tangential-metric reading gave 2e-6 M, VERIFIER section 4.1); refuted,
  and Claim D not read, if it misses.

## 6. The lead of the shells (a bias carried in every profile read from removal times)

Known [VERIFIED for the tracers, VERIFIER section 4.1, run D-20261126-062436-72c04d3]: the numerical
shells run ahead of the exact LTB solution by about 0.2 per cent of their proper time at R0 = 28 M: 0.78 M
in ES-FL and FK (M/8, N), 0.55 M in FN4 (M/8, 4N), 0.40 M in FL16 (M/16, N); at R0 = 20 M 0.17, 0.10,
0.045 M; at R0 = 10 M below 0.01 M. It builds up around turnaround.

Estimator. Delta tau_lead(R0) = tau_exact(R; R0) - tau_run(R; R0) at the areal radius R = R_max(R0)/2 on
the way in, the median over the tracers of that label, with the scatter of the tracers; for R0 = 10, 20,
28 M in every member (the verifier's method: areal radius from the tangential metric along the trajmet
records, proper time index 12).
Carried as a bias. Every quantity read from removal times (r of Claim G, D4, the accreted-mass profile)
is shown twice, with tau_rem and with tau_rem + Delta tau_lead(R0) (interpolated in R0); the bias on r is
dM_LTB/dtau x Delta tau_lead / M_AH (about 6e-4 at M/8, N, VERIFIER section 4.1) and is quoted beside each
result. Claim D's exact side uses tau + Delta tau_lead in the same way.
Test that could show it does not converge (G3-L1). At R0 = 28 M: Delta tau_lead(M/8) > Delta tau_lead(M/12)
> Delta tau_lead(M/16) and Delta tau_lead(N) > Delta tau_lead(4N) > Delta tau_lead(16N), each step larger
than the combined tracer scatter. Prediction from the G2 numbers with first order in h at N: M/12 at
0.53 M (0.40 + 0.38 x (1/12 - 1/16)/(1/8 - 1/16)), refuted as convergent if G-12's value lies outside
[0.40, 0.78] M or if either ordering fails. If it fails, the lead is quoted as an unremoved systematic of
every profile, with its size at the finest member.

## 7. Claim N: the null test read with the converged finder

Statistic and estimator as SCOPE section 3.2 (Delta ln M_AH of the benchmark ES-1L minus its control
V-1L, converted to k(eps, a_f) and the upper limit k_95). The G2 floor with the production finder is
2.28e-4 at M/8 and 1.99e-4 at M/16; with the converged re-search at most 7.3e-5 (fp_analyse
D-20261124-172508-c847ee4). G3 reads the limit from re-searches with core-v0.8's polishing of the restart
files of ES-1L, V-1L (M/8) and their M/16 pairs, on processors (no card), every search with its status.
Criterion G3-N1: the converged difference stays below 1.0e-4 at every re-searched time from 100 M at both
meshes, and the two meshes give limits within a factor 2. Refuted if a re-searched difference exceeds
2.0e-4 (the floor is then not the finder's). Wording: SCOPE section 3.6, with "ordinary black holes".

## 8. What G3 does not claim, and why

- A bound, non-captured dress (the spike of brief S4 for warm or rotating matter). It needs shells with
  tangential speeds above about 4M/r_ta (note section II B), that is data with angular momentum whose
  constraints the format-2 table carries only through the energy density, a new data generator and a new
  reference (the probe-limit spike of D-pre-2 is for a fixed black hole). It is specified, with its own
  criteria and review, after Claim G and D are read: a dated amendment of this text, not a run of it.
- A gauge leg with another slicing. The relaxed lapse makes the horizon mass of a vacuum black hole grow
  and `lapse_leak_hole` is a mitigation, not a cure (`stage/G2/OPEN.md` section 2, CLAUDE.md release
  core-v0.7); harmonic or frozen slicing does not avoid the puncture singularity in the way 1+log does
  [BACKGROUND]. The gauge leg is therefore a change of the shift (G-8-e1, shift_eta 1 instead of 2) with
  the same slicing. Criterion G3-E1: the gauge-invariant quantities (e_h per bin, Delta tau_lead at
  R0 = 28 M, q of Claim D) of G-8-e1 differ from G-8's by less than G-8 differs from G-16 (window
  envelopes). Refuted otherwise; then the gauge dependence is quoted as a systematic at its size.
- Binaries of dressed black holes (with F, after G3).

## 9. Predictions written before the runs (refutations in sections 4-7)

P-G1: e_h of every member in [+0.05, +0.30] per cent before the lead correction, [-0.10, +0.25] after it.
P-G2: E_8 - E_16 about 0.1 per cent [JUDGEMENT from the lead's bias of 6e-4 and its halving at M/16].
P-D1: q within +-1 per cent at G-16 from 100 M except in the innermost bin, where the lead acts most.
P-L1: Delta tau_lead(R0 = 28 M): G-8 0.78 +- 0.1 M (as ES-FL and FK), G-12 0.53 +- 0.1 M, G-16 0.40 +- 0.1 M,
      G-8-4N 0.55 +- 0.1 M, G-8-16N 0.40 +- 0.15 M.
P-E1: G-8-e1 within half the G-8 - G-16 differences.
P-V1: V-8's horizon mass constant within 1e-4 from 20 to 400 M with the converged finder (G2's converged
      re-search: at most 7.3e-5).
P-C: costs within 30 per cent of section 10.

## 10. Card budget (60 card-hours toward G3, decision 0045) and order

Estimates [JUDGEMENT] from G2's measured costs: ES-FL 2.60 card-hours to 500 M (5.2e-3 per M), FN4 3.19
to 400 M, V-1L 2.24 to 500 M (EVIDENCE.md), and from block counts times steps for the new meshes (G-12:
about 3.4 times the blocks and 1.5 times the steps of M/8; G-16: about 2.5 times the blocks and twice the
steps). Every new deck's cost is measured on its smoke test before it is queued.

| Order | Run | Estimate | Cap |
|---|---|---|---|
| 0 | EG8 (scouting, queued q0085, 260 M) | 1.4 | 2.5 |
| 1 | G-8 (400 M) and V-8 (400 M) | 2.2 + 1.8 | 3 + 2.5 |
| 2 | G-16 (400 M) | 10 | 13 |
| 3 | G-12 (400 M) | 10.5 | 13 |
| 4 | G-8-4N, G-8-16N (400 M) | 3.2 + 5.5 | 4 + 7 |
| 5 | G-8-e1 (400 M) | 2.2 | 3 |
| - | reserve: preemption repeats and one rerun of a failed member | - | 12 |
| | total | 36.8 | 60 |

Re-searches of Claim N and the angular-grid measurement run on processors (at most 6 cores). Order: G-8
and V-8 first (cheap, the base of every comparison); G-16 before G-12 (if G-16 fails G3-G1, the mesh leg is
redesigned before the costlier half is spent); the particle leg after the mesh leg; the gauge leg last. Two
D jobs at most in the queue at once; priority 2 for the members, 5 for the reserve.

## 11. Amendments (dated; the text above is kept as written)

### Amendments of 2026-11-27 (lead of batch 35), before any G3 production run was queued or read

Reason: the independent review `g3/scope_review/SCOPE_REVIEW.md` (decision 0048 item 4: do not queue the
production set as written). The lead checked its three blocking findings with numbers of its own (package
`g3/amend`, JOURNAL entries 1-2, run D-20261128-020346-c4079e9, figure `check_review.png` looked at): B1
confirmed (G-16 as written 3648 blocks, 8.0 times G-8; G-12 2176 blocks with its finest level over +-4 M;
t = 0 finder masses 0.99152 at M/8 and 0.99981 at M/16); B2 confirmed (in FK's snapshot at 200 M the clock of
the nearest tracer label is off from the particles' own median by up to 12.5 M, and the particles of one
1 M label bin spread over 6.2 M of proper time); B3 confirmed for the written G3-G3 (pass probability 0.14
for a converging signal of 5.8e-4, independent Monte Carlo) and extended (the reviewer's amended form loses
all power if the difference noise has a 10 M correlation time). No G3 output had been read when this was
written; the only G3 card run in flight is the scouting test EG8.

**A1 (B1, S8, N4: members, decks, smoke test, excision, costs; replaces the rows G-12 and G-16 of the table
of section 3, the smoke-test paragraph of section 3, the excision item of section 2 and the cost lines of
section 10).**
- The mesh members are one family with G-8's block structure: 456 MeshBlocks, the same level extents
  (+-384, 192, ..., 12, 6 M), the finest level 7 over +-6 M, with blocks of 24, 36 and 48 cells on roots of
  96, 144 and 192 cells: cell size 1, 2/3 and 1/2 of G-8's at every radius (G-8, G-12u, G-16u; decks
  `g3/amend/decks/g3g8.athinput`, `g3g12u.athinput`, `g3g16u.athinput`, written by
  `g3/amend/tools/make_g3_decks.py`) [VERIFIED by `athena -m`, run D-20261128-020346-c4079e9]. Because the
  family is uniform, an observed order p is defined whenever both differences have one sign. G-12 and G-16
  as written are withdrawn (G-16: 3648 blocks; G-12: not a refinement of G-8, finest level +-4 M).
- FL16's level 8 covered +-3 M (512 blocks [VERIFIED, same run, deck g16r]) and the smallest horizon radius
  crossed 3 M at 191.25 M in FL16 and at 190.5 M in FK [VERIFIED, their horizon summaries]: section 2's
  [TO VERIFY] is settled; G2's late M/16 - M/8 comparisons after about 190 M mix the horizon's leaving of the
  finest level into the mesh difference.
- Smoke test (replaces section 3's paragraph): a deck with at most twice G-8's cells with ghost zones gets
  the processor smoke test of two cycles; a larger deck (G-12u: 2.6 times, G-16u: 5.4 times) gets instead a
  card timing run to 2 M (one job, cap 0.3 card-hours) with the same checks: the input starts and fits one
  card; the block count by level equals the `athena -m` count; the finder's search at t = 0 is found in the
  status file and its mass M_0 satisfies -1e-4 <= 1 - M_0 <= 1 - M_0(coarser member) (the exact horizon of
  the data is that of Schwarzschild of M = 1; G-8's offset is 8.5e-3, FL16's 1.9e-4); and the wall seconds
  per M of evolution are measured. The cost of the production member is the measured seconds per M times
  400 M (preemption overhead 15 per cent added).
- Excision in every G3 member: FK's remedy, `initial_radius_0 = 1.6` with `ah_exc_max_growth = 4` (guard
  radius 6.4 M), verified to 399.5 M (g2long entry 19: all 119848 dust removals by reason 3; the smallest
  horizon radius 4.53 M at 399.5 M). The option "factor 10 if EG8's E1 holds" is withdrawn: it would rest on
  an extrapolation from EG8's factor 8 (review S8), and it would hold the production base behind EG8, which
  stood at 120 M of 260 M at 17:52 PST with its chain preempted four times. EG8 continues as core's test of
  the guard and is judged by its own entry. The reason-2 flag rule of section 2 stays.
- z4c slices every 5 M in every G3 deck (review N4), so that every snapshot (every 25 M) has a slice at its
  time for Claim D's areal radius.
- Costs, estimated from the counts [JUDGEMENT, `check_review.json` key C1_blocks]: G-12u 8.8-10.4 and G-16u
  26-27 card-hours to 400 M; G-8 1.9-3.0. The full-time mesh leg (about 36) does not fit the allotment beside
  the particle and gauge legs. Rule: after the timing run T-16u, G-16u runs to t_16 = min(400 M, the time its
  measured cost reaches 20 card-hours); if t_16 < 400 M every criterion of the mesh leg is read on
  [50 M, t_16] for all three members and the result says so; t_16 below 200 M ends the full mesh leg as
  designed, and the lead asks the orchestrator for a ruling (more card-hours, or a leg to t_16) before G-16u
  is queued.

**A2 (B2, S7: Claim D; replaces section 5's heading, statistic, estimator and criteria D1-D3; the map test
stays).** Claim D is "the infalling matter in the strong field" (in cold spherical infall no bound dress
forms, section 1 and 8; the brief's spike question stays open at G3). Statistic: for every dust particle of
a snapshot, its areal radius R_p (coordinate radius mapped with the tangential metric of the z4c slice at the
same time) and its own proper time tau_p (snapshot format, docs/FORMATS.md, the last array); the timing
residual dtau_p = tau_p - tau_LTB(R_p; R0_p), the proper time at which the exact shell of its label has that
areal radius on the way in. No tracer clock is used. Estimator: the median of dtau_p in cells of R0 (2 M
bins) x R (1.2 R_AH-3 M, 3-6, 6-10, 10-20, 20-40 M), with bootstrap standard errors; cells with fewer than
200 particles are not read. D1: |median dtau| at the finest mesh member and at 16N below a bound D1* in every
read cell; D1* is fixed before any G3 card hour is read, by the same reader on G2's snapshots (FK, FN4, FNQ,
FL16 to 190 M), as twice the largest |median dtau| of FN4 (M/8, 4N) [processor work, section 4 of the review];
until then Claim D has no accuracy criterion. D2: in each read cell the medians fall from M/8 to M/16 and from
N to 16N by more than twice their combined standard error (this replaces G3-L1's orderings, A4). D3: the
density profile and its inner slope beside the exact ones with bootstrap errors, as a figure; not a pass/fail
number. Refuted: D1 if a read cell exceeds D1*; D2 if a cell's median grows with resolution by more than
twice its standard error.

**A3 (B3, S5: Claim G mesh criteria; replaces G3-G2 and G3-G3 of section 4).**
- G3-G2 (mesh, against the exact solution). Window means e-bar_h over 50 M of tau_rem with standard errors
  from the bin scatter, after subtracting the finder's converged vacuum offset at the same horizon
  resolution: the polished re-searches (processors) of the restart files of V-1L4, V-1L and V-1L16 give the
  offset of a hole of mass 1 at 4, 8 and 16 cells per M; the offset of a hole of mass M_AH on mesh h is read at
  M_AH/h cells per M, interpolated in log of cells per M [JUDGEMENT: the finder's error depends on the cells
  across the horizon]; the offset is quoted beside every e-bar_h. Converging if |e-bar_12 - e-bar_16| <
  |e-bar_8 - e-bar_12| and |e-bar_8 - e-bar_12| exceeds three standard errors in at least four of the six
  windows after 100 M (or of the windows up to t_16, A1); an order p quoted only if both differences have
  one sign in those windows. The mesh error of the growth law is max |e-bar_8 - e-bar_16|. Refuted if
  |e-bar_12 - e-bar_16| exceeds |e-bar_8 - e-bar_12| by three standard errors in any window.
- G3-G3 (mesh, free of the exact solution). Delta M_h(t) = M_AH(t) minus its mean over 20-40 M; the means over
  100 M to t_16 of D_8,12 and D_12,16; their ratio with a 90 per cent interval from surrogates of the measured
  difference noise. Before any mesh member is read, the power of "the interval lies in [1.2, 8]" for a
  converging signal of 1.2e-3 is computed on phase-randomised surrogates of the measured noise of G2's FK - FL16
  difference (50-190 M; its high-pass sd is 2.24e-4, `check_review.json` C5) and of G-8's own noise; if that power
  is at least 0.8 the statement is a criterion (refuted if the interval excludes [1.2, 8] and contains no value
  above 1), otherwise G3-G3 is reported as a measured ratio with its interval and is not a criterion, and the
  mesh convergence of the growth rests on G3-G2. My Monte Carlo gives 0.997 for white noise and 0.0 for a 10 M
  correlation time (run D-20261128-020346-c4079e9): the noise's spectrum decides, not the wording. Running the
  mesh members at 4N (review B3) is not adopted: it does not fit A1's budget [JUDGEMENT].
- V-8 is withdrawn (review S5: it feeds no criterion; P-V1 lapses). The vacuum offsets come from processor
  re-searches of existing restart files.

**A4 (S1-S4, S6: should-change items).**
- S1: G-8-16N costs 5.2 card-hours to 400 M from the matched pair FK/FN4 (2.70 + 15 x 0.163; EVIDENCE.md) and
  7.6 by the review's pairing (ES-FL scaled against FN4); cap 8; its smoke test checks the memory of the
  particle file and of the card.
- S2: G3-N1 becomes a reproduction check: "the release finder with polishing reproduces G2's tight re-search
  FP. The bound is k_max(h) = max over the re-searched times 100-300 M of |D_ES(t) - D_V(t)| / ln[a(t)/a(100 M)],
  a deterministic bound and not a 95 per cent limit, at M/8 and M/16; the quoted bound is the larger. It can
  fail only if the release finder differs from the tight one (refuted if a re-searched difference exceeds
  2.0e-4)". The words k_95 and "upper limit at 95 per cent" are not used at G3.
- S3: G3-G5's windows are fixed: consecutive windows of 0.1 in ln a starting at ln a(tau = 50 M); the clause
  "the three mesh members' slopes are ordered toward it" is removed.
- S4: the lead of the shells (section 6) is measured with every dust particle's own clock (A2's estimator) at
  R = R_max(R0)/2 and at 1.2 R_AH, with bootstrap standard errors; "scatter" in G3-L1 means two combined
  standard errors; G3-L1's prediction band for G-12u is kept ([0.40, 0.78] M at R0 = 28 M). The split of the
  lead into a step-size and a cell-size part (a G-8 at cfl 0.125) is not run at G3 [JUDGEMENT: budget]; with a
  uniform family both shrink together and the lead is called convergent in (h, dt) jointly.
- S6: G3-E1's bar is the particle-noise level: G-8-e1's window means of e_h within 3e-4 of G-8's in every 50 M
  window, and Delta tau_lead at R0 = 28 M within two combined standard errors; the leg is called "shift
  damping (slicing unchanged)".
- S7: Claim G's summary line reads "the code reproduces the exact LTB growth law"; the growth law is LTB's,
  and the Newtonian and Zel'dovich-Novikov curves are comparisons.

**A5 (order and budget; replaces the table of section 10).** Card-hours [JUDGEMENT; measured before each
production entry]:

| Order | Run | Estimate | Cap |
|---|---|---|---|
| 0 | EG8 (scouting, q0085, in flight; about 0.7 used to 120 M) | 1.4 | 2.5 |
| 1 | G-8 (400 M), after its processor smoke test | 2.7 | 3.5 |
| 1 | T-12u, T-16u (2 M timing runs) | 0.2 + 0.3 | 0.3 + 0.3 |
| 2 | G-16u (to t_16, A1) | 20 | 20 |
| 3 | G-12u (to t_16) | 9.5 | 11 |
| 4 | G-8-4N, G-8-16N (400 M) | 3.2 + 5.2 | 4 + 8 |
| 5 | G-8-e1 (400 M) | 2.7 | 3.5 |
| - | reserve: preemption repeats, one rerun | - | 6.9 |
| | total | 45.2 | 60 |

Two D chains at most in the queue at once; the single-job timing runs (cap 0.3 card-hours) are not counted.
Priority 2 for G-8 and the timing runs; the later members are queued only after the processor work of the
review's section 4 (reader of A2 on G2's snapshots, polished vacuum offsets, power of A3 on measured noise)
is committed.

Predictions for the amended criteria: `g3/amend/JOURNAL.md` entry 4 (written before any of them is read).

### Note under A1 of 2026-11-27 23:44 PST (lead of batch 40): t_16 is not fixed; the full mesh leg as designed ends

Measured (`g3/amend/JOURNAL.md` entry 7; timing run D-20261128-055309-41ea07a, reader D-20261128-074128-24b2565,
`timing_read.png` looked at): G-12u fits one card (69.0 of 80 GiB) at 73.8 s per M (3.81 times G-8's 19.4), 9.4
card-hours to 400 M by A1's rule; its t = 0 mass 0.99975 satisfies A1's rule. G-16u does NOT fit one card: the
run stopped at set-up (Kokkos could not allocate 10.74 GiB with 76.2 GB in use); the two measured peaks put it
at 132.6 GiB, 1.66 cards. Its cost at one card's speed would be 25.9 card-hours to 400 M (t_16 = 309 M at A1's 20).
A1's rule for t_16 < 200 M applies a fortiori: G-16u is not queued, and the orchestrator is asked for a ruling
(outbox 2026-11-28, `g3-mesh-leg-ruling`) among: (a) G-8 and G-12u only (11.9 card-hours; one difference, no
order); (b) (a) plus a coarser uniform member G-6u (root 72, blocks of 18; about 1 card-hour to 400 M by cells x
steps; a 2 M timing run first; the t = 0 horizon spans three cells, and M/4 lay outside the convergent regime at
G2); (c) G-16u on two cards, which needs a card build on two ranks from core (about 26-30 card-hours; t_16 = 309 M at
20); (d) M/16 by FL16's hierarchy (level 8 over +-3 M, 512 blocks, one card), read only to about 190 M, where the
horizon leaves level 8. Nothing of A2-A5 changes until the ruling; the processor work of A5 stays first.

### Amendment A6 of 2026-11-28 08:08 PST (lead of batch 41): the mesh leg by decision 0051 item 3

Reason: the ruling on the note under A1 (coord/DECISIONS/0051 item 3): no run on two cards; the leg is M/8 and M/12
and, if it qualifies, a coarser member at M/6. Written after G-8 was read for G3-G1 only (g3/amend entry 9: no
mesh statement can come from one member) and before any M/6 or M/12 card run. Replaces the G-16u parts of A1, the
form of G3-G2 and G3-G3 in A3 (for this ladder), the table of A5 and A5's queue rule; everything else stands.
Predictions: g3/amend entries 8 (processor checks of the M/6 decks, build identity) and 10 (card runs of A6).

**Members.** G-6u (M/6, root 72, blocks of 18; `g3/amend/decks/g3g6u.athinput`), G-8 (M/8, run
D-20261128-062142-c5666c4, read: entry 9), G-12u (M/12, root 144, blocks of 36; `g3g12u.athinput`), one family
of 456 blocks with G-8's level extents and cell size 4/3, 1, 2/3 of G-8's at every radius (block counts by
`athena -m`: run D-20261128-020346-c4079e9 for G-8 and G-12u, run D-20261128-160418-b618bff for G-6u). G-16u is
withdrawn (132.6 GiB, entry 7). Every member to 400 M; A1's t_16 lapses.

**Qualification of G-6u (fixed now).** Q1: the card timing run T-6u (`g3g6u_t2`, 2 M) finds the search at t = 0
(status file, found) and fits one card; the processor smoke test (entry 8, K2) is its twin. Q2: the null test at
M/6, N6-ES and N6-V (`n6es`, `n6v`: G2's ES-1L and V-1L at root 72 with blocks of 18, polished finder with
diagnostics, to 300 M), read as G2 read its pairs (g2long/tools/fp_analyse.py): D_X(t) = M_X(t) - M_X(100 M) at the
common search times, searches not found dropped; within the bound of criterion N (A4 S2) means |D_ES(t) - D_V(t)| <=
2.0e-4 at every common search time from 100 to 300 M; k_max(M/6) is quoted beside G2's. G-6u qualifies when Q1 and
Q2 hold; then it is queued (cap from T-6u's measured seconds per M x 400 M x 1.15) and three members give an order.
If Q1 or Q2 fails, G-6u is not run: the mesh error is the envelope of |e-bar_8 - e-bar_12| with no order.
In both cases FL16 (G2's refined M/16, level 8 over +-3 M, run D-20261124-172745-72472ed, unpolished finder) is shown
beside them on the windows with t_rem <= 190 M (its horizon leaves level 8 at 191.25 M, A1), with the
polished-minus-unpolished gap of entry 9 (6.5e-5 to 1.1e-4 there) quoted with it; a cross-check, not a criterion.

**G3-G2 for h = 1/6, 1/8, 1/12 (replaces A3's first item for this ladder; the vacuum offset rule of A3 stands, and
N6-V's own polished masses give the offset at M/6).** Window means e-bar_h over 50 M of tau_rem with standard errors
from the bin scatter; Delta_1 = e-bar_6 - e-bar_8, Delta_2 = e-bar_8 - e-bar_12, R = Delta_1 / Delta_2. For
e_h = C h^p, R = ((4/3)^p - 1) / (1 - (2/3)^p): 0.84, 1.00, 1.40, 2.69 for p = 0.5, 1, 2, 4. (A3's test |e_12 - e_16|
< |e_8 - e_12| has no counterpart here: with these steps the two differences are equal at p = 1.) Converging if
Delta_1 and Delta_2 have one sign, |Delta_1| and |Delta_2| exceed three standard errors, and R lies in [0.84, 2.69]
in at least four of the six windows after 100 M; p is then solved from the mean R over those windows, with the
interval from the windows' spread, and the mesh error of G-12u is |Delta_2| / (1.5^p - 1). Refuted if Delta_1 and
Delta_2 have opposite signs beyond three standard errors in any window after 100 M, or R leaves [0.84, 2.69] in three
windows or more: then no order is claimed, and the mesh error is max(|e-bar_6 - e-bar_12|, |e-bar_8 - e-bar_12|).
Without G-6u: the mesh error is max |e-bar_8 - e-bar_12| over the windows after 100 M, no order, no criterion.

**G3-G3 (replaces A3's second item for this ladder).** The means over 100-400 M of D_6,8 = Delta M_6 - Delta M_8 and
D_8,12 = Delta M_8 - Delta M_12 (Delta M_h(t) = M_AH(t) minus its mean over 20-40 M); the ratio with its 90 per cent
interval from phase-randomised surrogates of the measured noise; the band is [0.84, 2.69] (p in [0.5, 4]); the power
rule of A3 decides, before any of G-6u or G-12u is read, whether it is a criterion.

**Finest member.** G-12u takes the place of G-16 in G3-G5 (slope within 0.03), in Claim D's D1 (finest mesh member)
and D2 (medians fall from M/8 to M/12, and from M/6 to M/8 when G-6u runs), and in G3-L1 (lead at R0 = 28 M ordered
M/6 > M/8 > M/12; band for G-12u [0.40, 0.78] M kept; for G-6u above 0.78 M).

**Builds (one per family).** No G3 deck sets `deposit_comp_c` (default 0.0, athenak/src/particles/nrpic.cpp:99) or
`deposit_fine_shape`, so the changes of core-v0.9 without an option do not act on them (`filter_compensate = false`
is the source filter's compensation, not touched by v0.9). Check K3 (entry 8): the G-8 deck for two cycles with the
v0.9 processor build against S-G8 of v0.8, byte for byte. If K3 holds, the mesh family, the particle leg and the
gauge leg run on release core-v0.9 (`.work/build_gpu_v09/src/athena`) and G-8 (v0.8) belongs to the same family in
effect (identical bytes on processors; card runs differ run to run in any build). If K3 fails, every member compared
with G-8 runs on core-v0.8. The null family at M/6 (N6-ES, N6-V) runs on core-v0.9 both; it is compared with G2's
pairs only through k_max, not as a convergence series.

**Order and queue (replaces A5's table and its queue rule).** Card-hours [measured, or JUDGEMENT where marked]:

| Order | Run | Estimate | Cap |
|---|---|---|---|
| done | EG8 1.47, T-12u/T-16u 0.05, G-8 2.20 | 3.72 used | - |
| 1 | T-6u (2 M, one job) | 0.05 | 0.2 |
| 1 | N6-ES, N6-V (300 M, chains) [JUDGEMENT: 8-11 s per M] | 0.8 + 0.7 | 1.2 + 1.2 |
| 2 | G-12u (400 M, chain; measured 73.8 s per M, entry 7) | 9.4 | 11 |
| 3 | G-6u (400 M), only if it qualifies [JUDGEMENT until T-6u] | 1.2 | 2 |
| 4 | G-8-4N, G-8-16N (400 M) | 3.2 + 5.2 | 4 + 8 |
| 5 | G-8-e1 (400 M) | 2.7 | 3.5 |
| - | reserve: preemption repeats, one rerun | - | 24.9 |
| | total | 27.0 | 60 |

Three D chains at most in the queue while the null pair runs (two otherwise); single-job timing runs not counted;
priority 2. G-12u is queued now, before the processor work of A5 (the reader of A2 on G2's snapshots, the polished
vacuum offsets, the power of A3 on measured noise): no output of G-12u or G-6u is read for a criterion before that
work is committed, and no criterion changes after a member has ended (A5's rule protected exactly that; the queue's
waits of a day make holding the entry back cost the leg its time).

### Note under A6 of 2026-12-01 04:45 PST (lead of batch 46), before G-12u or G-8-4N is read: what A6's rule covers

T-6u (q0110, run D-20261129-010630-a0fa938) did not find the search at t = 0 on the card (reason 6, area mass
1.005330): Q1 fails, G-6u is not run, the null pair at M/6 is not queued. The ladder is G-8 and G-12u, no order.
A6's rule ("no output of G-12u or G-6u is read for a criterion before the processor work of A5 is committed") is
read item by item, with no criterion changed: G3-G1 and G3-G5 depend on none of that work and are read now; the
mesh error |e-bar_8 - e-bar_12| (no criterion without G-6u) uses A3's vacuum offsets, re-searched with the release
finder before the read (g3/amend entry 14, set P-vac); G3-G3 lapses for this ladder (it is defined by D_6,8 / D_8,12)
and D_8,12 is reported as measured; G3-L1, the per-particle lead and Claim D are not read from any G3 member until A2's
reader has run on G2's snapshots and D1* is committed. Every horizon mass of G3 is on the grid ntheta 16, lmax 8
(stated in every deck); one mass per mesh is repeated offline on finer grids (decision 0057 item 3; entry 14, set
P-grid).
