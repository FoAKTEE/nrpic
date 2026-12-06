# Track C, gate G3: scope of the science runs (written 2026-11-28, before any production run)

Owner C-sidm. Written in batch 35 by the lead, after gate G2 was signed (coord/GATES.md,
2026-11-27, pass with reservations) and under decision 0048 item 1: the monoenergetic family and
the King family with b = 0.1 are the first step of G3; no production run of G3 on b = 0.1 models
starts before the bracket of that family is located at a million particles on two meshes with the
horizon finder of core-v0.8 and at least three seeds for the members next to the threshold; this
scope is reviewed independently before production; eighty card-hours toward G3. Only the members of
step 1a (section 2) are queued with this text; nothing of sections 4 to 7 runs before the review.
Labels as in the brief: [VERIFIED], [BACKGROUND], [JUDGEMENT], [TO VERIFY].

## 0. State after step 1a (added 2026-11-29, batch 44; the text below section 0 is the scope as written on 2026-11-28, amended only where an "Amended 2026-11-29" line says so)

Step 1a ran: four chains on the release card build of core-v0.8, N = 1e6, seed 1, mesh A (M/8),
600 M each, finder in every deck (queue q0096-q0099; runs C-20261128-074030-b15f0fe (0.5404,
unkicked control), -150913-51d43ec (0.52), -140309-671b7ff (0.56), -155317-6cf328f (0.60), all
kicked one per cent inward except the control). Reader `longruns/scripts/g3a_read.py`, registered
run C-20261129-062957-904ff3d; figure `fig_g3a.png` of that run, looked at.
None used `deposit_adaptive` (all four decks: `deposit_adaptive = false`); every chain was cut by
SIGTERM and continued from its restart files 10 to 11 times (restart written in about 1.2 s,
status 143; chain logs), which decision 0054 item 2 does not touch (that defect is the
`deposit_adaptive` restart); with refinement and outflow faces a continued run equals an
uninterrupted one only to round-off growth (CLAUDE.md, machine section) [VERIFIED for the
settings; the size of the round-off growth in these runs is not measured].

| Member | Z(0) | Fate to 600 M (finder status) | Lapse | Reading |
|---|---|---|---|---|
| G3A-52 | 0.52 kicked | no found search of 600 (all "mean radius negative") | alpha_min >= 0.649; block means in [-0.009, +0.013], turned back from the kick's contraction (minimum near 90 M) | stable |
| G3A-C | 0.5404 unkicked | no found search of 600 | alpha_min >= 0.648; block means in [-0.001, +0.011] | stable: F2 holds |
| G3A-56 | 0.56 kicked | no found search of 600 | alpha_min >= 0.626 (at 187 M); block means in [-0.015, +0.022], minimum near 190 M, then a rise to +0.022 at 550 M, slightly down at 590 M | stable to 600 M; predicted to collapse (G3A.3 refuted) |
| G3A-60 | 0.60 kicked | collapse: first found search at 233 M, then all 367 searches to 599 M found | marker 0.3 crossed at 224.8 M; alpha_min 0.020 at the end | horizon found 8.2 M after the marker |

What step 1a shows, for the review:
1. The bracket at N = 1e6, seed 1, mesh A is (0.56, 0.60): the threshold of the b = 0.1 family
   lies past its first binding-energy maximum (0.54041), as arXiv:2105.05556 allows for a
   core-halo family [BACKGROUND], and past the Juttner fluid onset 0.53306. The maximum
   (0.5404) lies on the stable side, outside the bracket (F3; my prediction of the bracket
   (0.52, 0.56) is refuted). The width 0.04 meets F1's bound; F1 still needs seeds 2 and 3 and
   mesh B.
2. The horizon of G3A-60: M_irr = (A/16 pi)^(1/2) = 0.562 M_ADM at t_H = 233 M, 0.871 at
   t_H + 50, 0.886 at t_H + 100 (largest 0.8860 at 345 M), 0.882 at 599 M. Non-decreasing over
   [t_H, t_H + 100]; afterwards it falls by 4.9e-3 (relative) to 599 M. 99.9994 per cent of the
   rest mass is excised by 600 M (six particles left). Two facts weigh on the G3 statistic:
   (a) M_irr stays 11 to 12 per cent below M_ADM = 1 although all matter fell in; the first
   paper's unstable monoenergetic runs reach M_AH/M = 1.0000 (SCOPE.md:96-100). Either the
   horizon of radius about 1.1 M coordinate (nine cells of M/8) is under-resolved, or energy is
   lost by excision or the outer faces [TO VERIFY by mesh B; no cause is named]. K1 (f_BH >= 0.95
   on mesh A) would fail as measured here. (b) The residual of the accepted surfaces,
   rms(H) M_irr = sqrt(hrms) M_irr from the summary file, is 0.110 at t_H, median 0.083, 0.087 at
   the end, above the 0.05 that the acceptance test `trapped_tol` of core-v0.9 is used with
   (coord/INTERFACES/finder_box.md section 3); the mean expansion, integral/(16 pi m), stays below
   1.3e-4 in magnitude. A v0.8 "found" means the mass rule only (finder_stop.md); whether these
   surfaces pass a trapped-surface test is [TO VERIFY] (next action 3 below). The fate is not in
   doubt (lapse, excised mass, 367 found searches in a row); the horizon mass to 1e-3 is.
3. The finder: no false acceptance in the three members without collapse (0 of 1800 searches
   found); first found search 8.2 M after the lapse marker; never lost once found.
4. Costs (manifests): G3A-C 2.62, G3A-56 2.63, G3A-52 2.66, G3A-60 1.80 card-hours (the last cheaper once its particles were excised); 9.73 together, against 10.8 reserved.

Amended 2026-11-29 (proposals for the review; nothing below is run before it):
- Section 2a, step 1b and 1c: "the two kicked members next to the threshold" are now 0.56 and
  0.60. Optional, before 1b: 0.58 (seed 1, mesh A, 2.7 card-hours) halves the bracket to 0.02.
- H1: the monotonicity clause is read over [t_H, t_H + 100 M], the window of the statistic
  f_BH = M_irr(t_H + 100)/M_ADM; a later fall is reported with its size (G3A-60: 4.9e-3 from
  345 to 599 M), not read as a finder defect. Every quoted horizon mass carries the residual
  rms(H) M_irr; from core-v0.9 on, decks set `trapped_tol_0 = 0.05`, and a member whose surfaces
  fail it is "undecided" until a finer mesh or the offline check of next action 3 decides.
- K1: before step 2, f_BH(Kn = infinity) of 0.60 is read on meshes A and B (1c) and C (1c');
  if it stays below 0.95 on B, K1 becomes a statement of the measured value and its mesh
  trend, and the collisional scan reads f_BH(Kn) - f_BH(infinity) on one mesh (a difference,
  less sensitive to an under-resolved horizon) [JUDGEMENT]; the review decides.
- Release: G3 runs that are queued after the review use the release in force then (core-v0.9, or
  core-v0.10 once its card check passes); none of them uses `deposit_adaptive`.

Next step of the bracket and its cost (from the G2 and step-1a manifests): 1b seeds 2 and 3 of
0.56 and 0.60 on mesh A, 4 x 2.7 = 10.8 card-hours (the seeds' particle files are processor
work, about 4 minutes each); 1c both members on mesh B, 6.4 (stable) + 4.0 (unstable); 1c' 0.60
on mesh C, 0.7; together 21.9 card-hours, 24.6 with the optional 0.58. The monoenergetic family
(2b, 12 card-hours) still needs its deck generator.

## 0b. Amended 2026-11-29 (batch 45), after the independent review

Sources: the review `g3/scope_review/SCOPE_REVIEW.md` (verdict: do not queue step 2 as written),
ruling coord/DECISIONS/0056 item 4, the offline finder search of this batch (runs
C-20261129-085915-d16e623 and C-20261129-090225-d2723cc, reader C-20261129-090346-4c3c299 (figure fig_offline.png), JOURNAL
2026-11-29T09:03Z and later). Nothing above is deleted; where a line of sections 0 to 11 is
replaced, this section says so, and the earlier wording stays where it is. Of the amendments
proposed in section 0 on 2026-11-29 (batch 44) two are WITHDRAWN: "decks set trapped_tol_0 =
0.05" (it would refuse every surface of step 1a: B1) and "K1 becomes a statement of the measured
value" (a rewording of a criterion that failed as measured: B1, decision 0047 item 1).

**K1 stays as written and stays failed.** K1 (section 5: f_BH(Kn = infinity) >= 0.95 for U on
mesh A, all three seeds) is FAILED as measured on seed 1: M_irr(t_H + 100)/M_ADM = 0.8857 (run
C-20261129-062957-904ff3d; recomputed by the review, C-20261129-064237-835af04). It is not
reworded and not re-read with another finder setting; a later reading with another angular grid
is a new measurement under a new criterion (K1b below), not K1.

**What the offline search shows (G3A-60, mesh A).** [VERIFIED by the runs above; numbers in
JOURNAL]
1. The in-run surface is reproduced exactly on the restart file at 340 M (area mass 0.8859434709).
2. With the start scan, round spheres (finder grid ntheta 5) are trapped out to r = 0.944
   (area mass 0.858) and not at r = 1.109 (0.900); the flow from the scan's start ends on the
   in-run surface. No trapped surface lies outside it on that grid.
3. No surface passes `trapped_tol_0 = 0.05` (nor 0.01): every search ends with reason 7, residual
   0.082 (240 M: 0.083; 600 M: 0.087).
4. The finder's angular grid moves the answer: ntheta 9, lmax 8 (the defaults are 5 and 4,
   fastflow.cpp:59-61) gives a surface of area mass 0.9417 at mean radius 1.237 with residual
   0.063, and round spheres trapped out to r = 1.109; ntheta 13, lmax 12 gives 0.9662 and
   ntheta 17, lmax 16 gives 0.9773 (residual 0.058, 0.057), not yet converged (steps 0.056,
   0.024, 0.011; about 0.986 by a geometric extrapolation [JUDGEMENT]). So the 0.886 of step 1a
   is mostly a property of the finder's default angular grid on this slice; prediction O.4
   (change below 2e-3) is refuted.
5. At 230 M no round sphere is trapped (reason 8) and no particle is excised; at 233 M the first
   surface is found and 0.190 of rest mass (18.4 per cent) is excised. Excision and the first
   trapped surface begin within 3 M of each other [the ntheta-5 grid; whether matter is removed
   outside every trapped surface is not decided by this].
Where the rest of the difference to 1 lies is not named: the finer-grid surfaces do not pass
0.05 either, the mass divided by (M_ADM = 1 of the table, `M_ADM = 1.0` in its header) is not
the measured mass of the evolved data (no surface integral exists: S9; core's source list,
ruling 0056 item 4), and mesh B (q0117) is the test of the mesh.

**B1 (estimator) answered.**
- Primary statistic of the scan: the rest-mass fraction swallowed, f_0(t) = m_excised(t)/sum m(0)
  (history column 18), read at t_H + 100 M and at 600 M, with the rest mass outside and its
  energy distribution from the particle snapshot nearest t_H + 100. It needs no horizon area.
  For G3A-60: 0.99807 at t_H + 100, 0.999994 at 600 M (review run).
- Second reading: M_irr from the restart files every 10 M with the finder on a converged angular
  grid (the grid chosen from O.7: the coarsest whose area mass is within 2e-3 of the next finer
  one), quoted with its residual. It enters a claim only after K1b.
- K1b (new, 2026-11-29; the estimator test, before step 2): on the collisionless 0.60 member,
  1 - M_irr(t_H + 100)/M_ADM on the converged angular grid falls from mesh C to A to B (G3M4,
  G3A-60, G3M16), and on mesh B it is at most 0.6 of its value on mesh A. Refuted: M_irr is not
  used for any number of G3; f_0 alone carries the scan, and the deficit goes to core as a defect
  together with the angular-grid finding.
- `trapped_tol_<n>` is set only after 1c and 1c', to three times the median residual of the found
  surfaces of the 0.60 member on mesh B on the chosen grid; no G3 deck sets 0.05 before that.
- The queued members q0116 (mesh C) and q0117 (mesh B) keep the finder of step 1a (default grid),
  so that the in-run readings of the three meshes are the same estimator; their restart files
  (every 10 M) are searched offline on the chosen grid as for G3A-60.

**What the science claim rests on.** The curve of G3 is f_0(Kn) - f_0(infinity) for U on one mesh
and seed, and the fate of S (found horizon or not, read on the converged angular grid offline
when the in-run grid is in doubt), each against the collisionless twin of the same model, seed
and mesh, with sigma_f as amended under S6. The irreducible mass of the horizon is a second
reading and enters only if K1b holds. If K1b fails the paper says so, and the horizon mass of
these runs is not quoted.

**B2 (expectation) answered.** Accepted as the review words it, with its numbers cited as the
reviewer's static estimate (C-20261129-064444-2cc77e7) and the decisive runs
(C-20261121-062412-7473ef1), not recomputed by me [JUDGEMENT on their weight]:
- Clock: collisions per particle (history of the collision counts), not Kn alone.
- K3b (new): f_0(U, Kn = 10) - f_0(U, infinity) lies in [-0.10, -0.005]; S collapses at Kn = 1
  and 0.3; its fate changes between Kn = infinity and Kn = 10. Refuted if f_0(U, 10) -
  f_0(U, infinity) is positive by more than 3 sigma_f, or if S does not collapse at Kn = 1.
  K3 as written (a decision rule) stays and is read as well.
- Kn = 30 is added for S (and for U if the budget allows), so that the change of fate is
  bracketed in Kn and in collisions per particle.

**B3 (C1) answered.** C1 has not been measured, so it is replaced before any data: C1b (new): per
member, counted plus rejected collisions over (0, t_marker] against the code's expectation
sum_P, |ratio - 1| <= 0.02; z is reported, not judged; the ratio over (t_marker, t_H] is
reported separately. Refuted: a ratio outside 0.98-1.02 in any member; then the rate is
investigated before more collisional runs. C1 as written in section 5 is superseded unread.

**The other findings.**
- S1: order adopted: q0116 and q0117 first (queued); then 0.56 on mesh B with tlim 800 M (about
  8.5 card-hours), F1 kept as written; then 1b.
- S2: the optional 0.58 is dropped.
- S3: the domain leg is replaced by a second seed of U at Kn = 1.
- S4: the particle-number leg (N = 3e5) runs on S at Kn = 10.
- S5: a harmonic-slicing smoke test of 0.60 on mesh C at Kn = infinity to 350 M (about 0.5
  card-hours) comes before the slicing leg; that leg is read at its plateau (dM/dt below 1e-4
  per M), not at coordinate t_H + 100.
- S6: sigma_seed comes from two seeds at the Kn where a claim is made; each leg enters through
  its difference with its collisionless twin, or is stated as a bound on f(Kn) only.
- S7: f_form = M_irr(t_H) is no statistic; t_H and M_irr(t_H) are reported, not judged.
- S8: the window [t_H, t_H + 100] stays for the statistic; every collapsed member also reports
  the late fall of M_irr and the residual trend, with the bound fixed now: a fall below 1e-2
  relative over 250 M; a member beyond it is reported as such.
- S9: B1(c) of section 7 cannot be evaluated as written (no evolution-time ADM mass in the
  history); it is "not evaluated" until core's surface integral exists (ruling 0056 item 4);
  (a) and (b) stand.
- S10: the Kn = 0.3 members use collision cells of M/8, and the note says that heat transport
  below the collision cell is not resolved.
- N1, ruling 0056 item 4: the monoenergetic family is located on mesh A with seed 1 first; a
  second mesh and more seeds only for its members next to the threshold, and only if the
  b = 0.1 family shows the location to move with the mesh by more than the width of the
  bracket. Its deck generator is still to be written.
- N4: section 2a's "H_c = 0.96 M" belongs to the energy-density convention; with the convention
  that sets sigma_m (v1^2 = p/rho_0, collide/SPEC.md:41-48) H_c = 1.114 M at the maximum, which
  reproduces K = 142.60 (review run C-20261129-064444-2cc77e7). K is unchanged.
- N3: the cost of a collisional member at N = 1e6 is measured on the first one (S at Kn = 10)
  before the others are queued.

Budget (80 card-hours toward G3; 10.27 used before this batch): queued now 1c' and 1c of 0.60
(q0116, q0117; 4.7 estimated). Then in the review's order (section 4 of SCOPE_REVIEW.md, with
2b on mesh A and seed 1 only): about 66 card-hours in all, reserve about 3.7.

## 1. The question and what G3 must deliver

The track's second measurement (SCOPE.md:58-59): the collapsed mass fraction f_BH = M_BH/M of a
self-interacting thermal core as a function of the central Knudsen number, converged in particle
number and collision step, for models on both sides of the collisionless threshold. The science
family is the truncated Maxwell-Boltzmann core of arXiv:2108.11967 with b = 0.1 (`tmb01`,
`models/model_set.py`), labelled by the central redshift Z(0). Its first maximum of the binding
energy lies at Z(0) = 0.54041, the fluid onset with the adiabatic index of a Juttner gas at
0.53306 (stable side, by 0.0074) and the onset with gamma = 1 + p/u at 0.63482 (models README,
runs C-20261115-165315-7b473b8 and C-sidm-20261115-120722-38ab057) [VERIFIED by those runs]. For a
core-halo family the collisionless onset can lie beyond the first maximum of the binding energy
(arXiv:2105.05556, cited in the note) [BACKGROUND], so the threshold of this family is measured,
not assumed.

Knudsen number (collide/SPEC.md:41-48): Kn_c = lambda_c/H_c with lambda_c = 1/(rho_0c sigma_m)
and H_c = (v1_c^2/(4 pi rho_0c))^(1/2); sigma_m = K/Kn_c with K = 142.6 for the b = 0.1 model at
the binding-energy maximum (verifier run C-20261115-170630-1037f6a) [VERIFIED by that run].

## 2. First step (decision 0048): the two brackets

### 2a. Thermal core b = 0.1

Models of the `tmb01` grid at N = 1e6, sampled with the stratified sampler of the equilibria
package and kicked inward by one percent of each particle's speed (threshold_scan/make_scan.py
`kick`, as every G2 bracket member): Z(0) = 0.52 (stable side), 0.5404 (unkicked control),
0.56 and 0.60 (past the maximum, below the gamma = 1 + p/u onset). Mesh A is the G2 mesh M/8 of
`longruns/inputs/A8N_*` (root 64^3 over +-512 M, cells of M/4 inside |x|_inf < 7.9 M, M/8 inside
3.9 M; the b = 0.1 core has H_c = 0.96 M, R = 20.4 M, SCOPE.md section 3.2). Mesh B is the G2 mesh
M/16 (level 8 inside 1.95 M) and, for the members next to the threshold only, mesh C = M/4 (no
level 7) for an order. Release core-v0.8 card build; cfl_number 0.25 as in G2 (below the bound 0.47 of the 1+log lapse; no dt_gauge, so the decks differ from G2's only in the model and the finder);
tlim 600 M; history every 0.25 M; restart every 10 M.

| Step | Members | Seeds | Mesh | Entries | Card-hours (each) |
|---|---|---|---|---|---|
| 1a | ctrl 0.5404; kicked 0.52, 0.56, 0.60 | 1 | A | 4 | 2.7 |
| 1b | the two kicked members next to the threshold found in 1a | 2, 3 | A | 4 | 2.7 |
| 1c | the same two members | 1 | B | 2 | 4.0 (unstable), 6.4 (stable) |
| 1c' | the unstable member of the two | 1 | C | 1 | 0.7 |

If 1a leaves 0.60 stable, the next members are 0.6348 and the gamma-onset side is scouted before
1b (the review decides; card-hours from the reserve). Costs are the G2 manifests at the same mesh
and N: 2.63, 2.62, 2.71 card-hours for 600 M on M/8 (C-20261126-020831-fabf2d7,
-130519-1a79a66, C-20261124-221122-928c9eb), 3.97 and 6.38 on M/16 (C-20261126-043714-8ea1c35,
-121449-1d37e77) [VERIFIED from the manifests]; b = 0.1 costs are [TO VERIFY] by 1a.

### 2b. Monoenergetic family (verification family, SCOPE.md section 3.1)

Members y_c = 0.70 (stable side) and 0.66 (unstable side) of the binding-energy maximum
y_c = 0.67961 (run C-sidm-20261115-115344-eb8b752), kicked inward, N = 1e6, seed 1, on meshes A
and B, tlim 400 M (the first paper's unstable models form a horizon before 200 M, SCOPE.md:96-100).
Deck generator from `python/nrpic/st_cluster.py` tables [TO VERIFY: not yet written]. Four entries,
about 12 card-hours. One seed per member: this family enters G3 as a cross-check of the method,
not as a science family (stage/G0 decision 1); the three seeds of decision 0048 apply to b = 0.1.

## 3. What a collapse is from now on

Every G3 deck carries the finder of core-v0.8 (`scratch/core/exe/core_nrpic_v08/READY`;
`coord/INTERFACES/finder_stop.md`):

```
<fastflow>
num_horizons        = 1         # 0 when absent: no finder (z4c/z4c.cpp:286)
find_every          = 32        # every 1 M at dt = M/32
mass_tol_0          = 1.0e-5
flow_iterations_0   = 400
polish_iterations_0 = 100
flow                = shear      # one key for all horizons (z4c/fastflow.cpp:68)
initial_radius_0    = 1.0
start_time_0        = 0.0       # default never (z4c/fastflow.cpp:177)
stop_time_0         = 1.0e4     # default -1, i.e. never (z4c/fastflow.cpp:179)
diagnostics         = true       # <basename>.horizon_status_0.txt
```

A run has collapsed when the status file reports a found surface (polished, mass rule 1e-5) and
the next four searches are found as well (H1). The lapse marker alpha_min = 0.3 stays in the
history as a second reading; a run that crosses the marker without a found horizon within 50 M is
"undecided", never "collapsed". Horizon masses are quoted with the residual of the mass rule, the
irreducible mass M_irr = (A/16 pi)^(1/2), and only from searches whose status is found.

## 4. Second step: collapsed mass fraction against the Knudsen number

Models: U, the first kicked member on the unstable side of the bracket of 2a, and S, the last on
its stable side (both seed 1, mesh A, N = 1e6). Knudsen numbers Kn_c = infinity (collisions off:
the first step's runs), 10, 1, 0.3 (sigma_m = K/Kn_c). Collision settings of the G2 series
(coll_energy = particle, collision cells of M/4, the D2 f-leg showed the rate independent of the
cell between M/8 and M/2: C-20261124-130442-0819c88).

Statistic: f_BH(Kn) = M_irr(t_H + 100 M)/M_ADM and f_form(Kn) = M_irr(t_H)/M_ADM, with t_H the
time of the first found horizon of H1 and M_ADM the mass of the initial table. For S the
statistic is the fate (found horizon or not by 600 M) and t_H.

Estimator and error: the value of the seed-1 member on mesh A; its error
sigma_f = (sigma_seed^2 + sum over legs Delta_leg^2)^(1/2), with sigma_seed the standard deviation
of f_BH over the three seeds of U at Kn = infinity (1b) and Delta_leg the difference of each
convergence leg of section 6. One seed per collisional member is a limitation of the budget,
stated as such [JUDGEMENT].

Reference: at Kn = infinity the collisionless member of the same model and seed; the first paper
finds M_AH/M = 1.0000 and 1.0001 at the end of its two unstable monoenergetic runs
(SCOPE.md:96-100, 2611.12831 tab_outcomes.tex:120-121) [VERIFIED by the G0 reading], so the
collisionless reference is expected near 1. At the fluid end the reference is stability only:
the Juttner onset 0.53306 lies on the stable side of the maximum, so a fluid at Z(0) = 0.52 is
stable and one at 0.56 unstable [VERIFIED, models README]. Literature comparison (brief gate G3): the
spherical Misner-Sharp fluid with heat flux of arXiv:2601.17117 gives the seed as a fraction of
the whole halo (SCOPE.md:30-36), not of a truncated core, so the comparison is of the trend with
the mean free path and of the sign of the change, not of the number [JUDGEMENT]; the
collisionless end is compared with arXiv:2009.08163 (every particle falls in) and the first
paper.

## 5. Criteria, with numbers fixed now, and what refutes each

| Id | Criterion | Refuted by, and then |
|---|---|---|
| F1 | b = 0.1 bracket located: members Z_lo < Z_hi of the grid with Z_hi - Z_lo <= 0.04, Z_lo stable (no found horizon, alpha_min > 0.3 to 600 M, 20 M block means of alpha_c - alpha_c(0) within +-0.03 with an interior maximum after the kick) and Z_hi collapsed (H1 before 600 M), in all three seeds on mesh A and in seed 1 on mesh B | any seed or mesh with the other fate: the bracket is not located; no production on b = 0.1; the review decides between a member in between, more particles or a wider bracket |
| F2 | the unkicked control at 0.5404 holds 600 M at N = 1e6 on mesh A (block means within +-0.03, no found horizon) | a collapse: finite-N decay at b = 0.1 even at 1e6; members are then read against the control's contraction as in G2 and this is a failure on record |
| F3 | reading, not a pass item: whether 0.5404 lies inside the bracket | either outcome is a result; prediction in JOURNAL before 1a |
| F4 | monoenergetic members 0.70 and 0.66 keep opposite fates on meshes A and B | equal fates: recorded failure; the family is dropped from the paper's verification table, the b = 0.1 step stands on its own |
| H1 | every collapse is a found horizon: five consecutive found searches, polished, mass rule 1e-5; M_irr non-decreasing within 1e-3 relative afterwards | a marker crossing without a found horizon within 50 M (undecided), or M_irr falling by more than 1e-3: finder or excision defect, reported to core, the run is not used |
| K1 | f_BH(Kn = infinity) >= 0.95 for U on mesh A, all three seeds | below 0.95: mass lost by excision or escaping envelope; the scan waits for its cause |
| K2 | each convergence leg of section 6 changes f_BH of U at Kn = 1 by at most 0.03 (absolute) | a leg above 0.03: its difference enters sigma_f; above 0.10: f_BH(Kn) is not claimed |
| K3 | a dependence on Kn is claimed only if \|f_BH(0.3) - f_BH(infinity)\| > 3 sigma_f | otherwise the result is "f_BH independent of Kn within sigma_f" (a null result, reported as such) |
| K4 | the fate of S at each Kn is read only from H1; t_H quoted with its seed and mesh envelope, no order from two meshes | - |
| B1 | whole-system budget, section 7 | as section 7 |
| C1 | collision count per member and window (0, t_H]: counted/expected with \|z\| <= 3 | \|z\| > 3 in more than one member: the rate in curved spacetime is investigated before more collisional runs |

## 6. Convergence legs that can fail

All at Kn = 1 on model U, seed 1, against the mesh-A member (one run each):

- particle number: N = 3e5 (cost about 1 card-hour);
- collision step: coll_pmax halved (the collision sub-steps double);
- slicing: harmonic lapse (`lapse_oplog = 0`, `lapse_harmonic = 1`) instead of 1+log, with
  cfl_number 0.25 below its bound 0.55 (coord/INTERFACES/step_limit.md); this leg can fail: the
  collapse time and the slice of the horizon change with the slicing, and f_BH must not;
- domain: outer faces at +-1024 M (root 128^3, same cells inside);
- mesh: three meshes C, A, B at Kn = infinity (steps 1b, 1c, 1c'); f_BH of U on the three
  either converges (|f_A - f_B| < |f_C - f_A|) or each difference is at most 0.03; collapse
  times are quoted as envelopes, no order is claimed from two meshes.

The shift-damping leg of G2 is not repeated (it could hardly fail, GATE_REVIEW section 4 C2).

## 7. Whole-system budget with the collisionless drift (B1)

Per collisional run, up to t_H: (a) rest mass sum m conserved to 1e-12 relative up to the first
excision (`*.cons.hst`); (b) the pairwise collision energy budget below 1e-14 of sum m H (G2:
2.8e-16 to 3.2e-16, C-20261124-130442-0819c88); (c) the drift of the total energy of the system,
the ADM mass at the outer extraction radius of the z4c history [TO VERIFY that the decks write
it; otherwise the particle sum sum m W / psi of the initial-data constraint, as in the G0 checks],
minus the same drift of its collisionless twin (same model, seed, mesh), lies within three times
the standard deviation of that drift over the three seeds of 1b. Refuted: collisions change the
system's energy beyond the collisionless drift; the scan stops and core is asked.

## 8. Card budget (80 card-hours toward G3, decision 0048)

| Item | Card-hours |
|---|---|
| heat reruns q0092, q0093 (decision 0048) | 0.6 |
| 1a (4 entries) | 10.8 |
| 1b (4) | 10.8 |
| 1c, 1c' (3) | 11.1 |
| 2b monoenergetic (4) | 12.0 |
| step 1 total | 44.7 |
| 4: U and S at Kn 10, 1, 0.3 on mesh A (6; collisional N = 1e6 cost [TO VERIFY], 3.5 assumed) | 21.0 |
| 6: legs N, collision step, slicing, domain (4) | 11.7 |
| step 2 total | 32.7 |
| reserve | 2.0 |
| sum | 80.0 |

Step 2 is re-costed from the measured cost of step 1 before it is queued; if it does not fit,
the order of dropping is: Kn = 10 of S, then the domain leg; the slicing leg and the particle
number leg stay.

## 9. Optional, only from the reserve or a later allotment

A second seed of the N = 1e4 control N4c and N6c continued to about 900 M (the verifier's test
of a logarithmic law, VERIFIER.md section 3); a second seed per collisional member.

## 10. Order of runs and stops

1. Batch 35: 1a (four entries, priority 2), predictions in JOURNAL before they are queued.
2. After 1a is read: 1b, 1c, 1c' (priority 2), predictions first; F2 decided.
3. 2b monoenergetic, as cards allow.
4. Independent review of this scope (decision 0048 item 1), with F1 and F2 known.
5. Step 2 (sections 4, 6, 7) only after the review and F1 passed.

## 11. What G3 claims, and what it does not

It claims the collisionless bracket of the b = 0.1 family at N = 1e6 with seeds and meshes, and
f_BH(Kn) for one model on each side with the errors of section 4. It does not claim real-core
Knudsen numbers (twelve to twenty orders below, note Sec. I), a located threshold inside the
bracket, or convergence of a collapse time in the mesh.

## 0c. Amended 2026-12-01 (batch 46): the converged finder grid, K1b in part, the new decks

Nothing above is deleted. [VERIFIED by the runs named; numbers in JOURNAL 2026-12-01]
- Converged grid by the rule of 0b: ntheta 33, lmax 32 (G3A-60, mesh A, 340 M: area mass 0.9982,
  1.0006, 1.0023 at lmax 28, 32, 36; steps 0.0025, 0.0016; runs C-20261201-125625-4f54979,
  -130613-5c0c582). The ADM mass of that slice in shells at 100-200 M is 1.0012 (run
  C-20261201-125719-05de10b; the table's M_ADM = 1 read back at t = 0).
- K1b, mesh A: 1 - M_irr/M_ADM at t_H + 107 on the converged grid = -0.0006: the step-1a deficit
  is the finder's grid. Mesh B (q0117): no flow with lmax >= 8 converges (reason 6) at 270 or 290 M
  (runs C-20261201-125618-d3f9ef5, -123803-2294019); the in-run lmax-4 reading is 0.8722 at t_H +
  100 (M16.2 refuted). Mesh C: q0123 continues q0116. K1b is open until B is read with a flow that
  converges (core asked, outbox 20261201T132107Z) and C has ended. Added the same day (OB.7, run
  C-20261201-131455-c5ea121): with flow_iterations_0 = 2000 the lmax-32 flow at 290 M meets the
  mass rule (reason 7, residual 0.059) with area mass 0.9642, while lmax 4 and 16 still stall.
  That one reading puts mesh B's deficit (0.036) above mesh A's (-0.0006) on the same grid: K1b
  as written fails on B unless a finer grid or a later time on B reads higher (not yet tested).
- trapped_tol: on mesh A the lmax 28-36 surfaces pass 0.05 (residual 0.050, 0.046, 0.041); it stays
  unset in decks until mesh B is readable (0b).
- New decks (make_decks_g3d.py): the 0.56 member on mesh B to 800 M and seeds 2, 3 of 0.56 and 0.60
  on mesh A, finder grid lmax 32 searching every 2 M (a fine-grid search costs host time).

## 0d. Amended 2026-12-02 (batch 56): mesh C out, K1b failed, F1 on mesh B pending

Nothing above is deleted. [VERIFIED by the runs named; numbers in JOURNAL 2026-12-02]
- Mesh C (M/4) does not collapse the 0.60 member in 600 M and holds no trapped round sphere at 340
  or 600 M (C-20261202-054425-1e35f25, -054027-d9e087b). Section 6's mesh leg "three meshes C, A,
  B" fails; M/4 leaves the series (it does not hold this core, as G1 found for King on M/4).
- K1b fails as written: C has no horizon, and B reads 0.036 below A at lmax 32 at t_H + 100. The
  tests FM and FV (C-20261202-055316-dc12714, -055741-b74fee2, -055700-272d9c8, -061412-8e5f5ae)
  place that difference in the mesh-B slice, not in the finder. By 0b, M_irr enters no G3 number;
  f_0 carries the scan.
- Seeds: 0.56 stable and 0.60 collapsed on mesh A in seeds 1 and 2 (C-20261202-061538-07ab5bb,
  -061318-0c96000); the in-run lmax-32 horizon of 0.60 seed 2 reads 1.0004 at t_H + 100.
- F1 on mesh B waits for q0132 (0.56 on B, running; a found horizon from 268 M in its status file).
  If it collapses, F1 fails on B as written and the review decides (section 5); proposal in
  stage/G3/OPEN.md: 0.52 on mesh B before any third seed or step 2.

## 0e. Amended 2026-12-02 (batch 60): F1 failed on mesh B; a bracket per mesh (decision 0069 item 3)

Nothing above is deleted. [VERIFIED by the runs named; numbers in JOURNAL 2026-12-02T09:40Z]
- G3M16-56 (0.56 on mesh B, q0132, C-20261201-175551-8a611f0) collapses: lapse marker 258.89 M, first
  found search 268.0 M, H1 met (reader C-20261202-093943-a7d61a7). The same member holds 600 M on mesh
  A in seeds 1 and 2. **F1 fails on mesh B as written** (section 5).
- Per decision 0069 item 3 the track states a bracket per mesh and claims no converged location:
  C (M/4): above 0.60 (0.60 stable to 600 M); A (M/8): (0.56, 0.60) in seeds 1 and 2; B (M/16): below
  0.56 (0.56 and 0.60 collapse), its lower end waits for the 0.52 member (q0155, G3M16-52, prediction
  Q52B, approved by 0069 item 3). No two successive meshes overlap. Until two successive meshes give
  overlapping brackets, no G3 statistic that depends on the threshold's location is stated; that
  includes the choice of "U" and "S" members for step 2 (section 4), which therefore waits.
- G2's King bracket (b = 1) was measured on M/8 and M/16 and is the same on both (JOURNAL
  2026-12-02T09:39Z): it meets the condition above and is not reopened by this finding [JUDGEMENT];
  "holds 600 M" there, as here, is stability to 600 M.
- Candidates for the mesh dependence (none named a cause; JOURNAL 2026-12-02T09:39Z with the cheapest
  refuting test of each): (a) cells across the core scale H_c (4.3, 8.7, 17.4 on C, A, B for 0.56);
  (b) the root-level cap of decision 0064 item 5 does not act (deposit_adaptive = false, cap at the
  leaf); level faces inside the matter remain; (c) the gauge; (d) the constraint residual and
  particles per central cell (about 100, 13, 1.6 on C, A, B). First processor test CT (JOURNAL
  2026-12-02T10:01Z; C-20261202-095208-d06a14f, reader -100050-d832c84): the deposited source at t = 0
  is the same on A and B to 1 per cent (CT.a refuted: (a) does not act through the initial source), no
  step at the level faces (CT.b holds), and |H| on B is about sqrt(8) times A's inside the M/16 region
  (deposit noise per cell; consistent with (d), not a cause).
- The chains of this track now keep only the restart files their plan names (`--keep-rst 3` with a
  list; DISK.md); the continuation wrappers pass the retention on.

## 0f. Amended 2026-12-02 (batch 63): seed 3 of 0.60 on A; test (d) entered; horizon mass with its quadrature; the mass record

Nothing above is deleted. [VERIFIED by the runs named; numbers in JOURNAL 2026-12-02T12:32Z and 12:48Z]
- G3A-60-s3 (q0135, C-20261202-062548-73b597c; reader C-20261202-123031-9ed870f) collapses: t_c 221.31
  M, t_H 230.0 M, H1 met. On mesh A the 0.60 member collapses in three seeds (t_c 221.31, 224.79,
  232.70 M); the 0.56 member holds 600 M in two (seed 3 not run). A's bracket stays (0.56, 0.60).
- Test (d) of decision 0072 item 3 is entered (q0164, G3A-56-N8: the 0.56 member on A at N = 125000,
  prediction QD). Its fate decides, with q0155, what the orchestrator rules G3 delivers (0072 item 3).
- Horizon masses of this family are quoted with the finder's quadrature (decision 0072 item 3): at
  t_H + 100 on A (C-20261202-123238-6ec5877) 1.0003 at ntheta 33, lmax 32 (trapped, rms(H) m 0.046) and
  1.0066 at ntheta 65, lmax 32 (not trapped to 0.05; above the slice's ADM mass, so not a horizon
  mass). Section 0b stands: M_irr enters no G3 number.
- S9 (B1(c)): core's record of the mass on coordinate spheres (branch core/tracks-acf, not released)
  read on processors through the collapse of q0135 (C-20261202-123238-6ec5877, reader -124746-a7801f4):
  M_psi at 100-200 M drifts by up to 5e-3 and is not an energy on these slices; M_adm(200)/(1 + M/400)^3
  stays within 1.1e-4 of 1 from 230 to 330 M (off by up to 1.3e-3 while a gauge front passes). Proposed
  (outbox 20261202T124935Z, request B; not in force until ruled): B1(c) evaluated, once the record is
  in a release, as the difference collisional minus collisionless twin of M_adm(200) every 1 M,
  windows of a gauge front's passage left out, after core's Oppenheimer-Snyder entry with the record
  calibrates it with a known mass. Until then B1(c) stays "not evaluated".
- Cause test CT2 (C-20261202-125201-313d543, reader -125622-7ab9313; JOURNAL 12:57Z): from the same
  source at t = 0, the 0.56 member's centre on B is denser than on A by 3, 5 and 12 per cent inside
  0.25 M at 50, 100 and 150 M, with no step at the level faces (under 0.6 per cent, smooth), and B's
  |H| about 4 times A's from 50 M on. Candidate (b) (level faces) is not supported through the
  evolution either; (a) and (d) both remain, and test (d) separates them.

## 0g. Amended 2026-12-02 (batch 71): test (d) read; candidate (d) carries the difference of the brackets; the filter at level faces

Nothing above is deleted. [VERIFIED by the runs named; numbers in JOURNAL 2026-12-02T23:07Z (predictions)
and 23:22Z (outcomes)]
- Test (d) of decision 0072 item 3 (q0164, G3A-56-N8, run C-20261202-165348-9a5f815, 1.40 card-hours;
  readers C-20261202-232055-43ff178, -232218-234ac53): the 0.56 member on mesh A with N = 125000 (the
  particles per finest cell of mesh B at N = 1e6) collapses: t_c 278.61 M, t_H 288.0 M, H1 met
  (156 found searches in a row to 598 M), in-run horizon 0.99967 at t_H + 100 (ntheta 33, lmax 32).
  The same member at N = 1e6 on A holds 600 M in seeds 1 and 2 (alpha_min >= 0.626). Prediction QD
  (stable, 55 per cent) is refuted; QD.2 (t_c later than B's 258.89 M) holds.
- Decision between the candidates, as decision 0072 item 3 set it out before the run: the fate of the
  0.56 member on mesh A changes with the particle number per cell alone, so candidate (d) (particles per
  cell, the deposit noise) carries the difference between the brackets of A and B, and the remedy is
  more particles on the finer mesh. The run does not exclude a smaller share of candidate (a) (the finer
  field): at equal particles per finest cell the member on A collapses 19.7 M later than on B, more than
  the spread of t_c over three seeds of 0.60 on A (11.4 M) [JUDGEMENT: one seed of each; not a
  measured difference]. Its central energy density stays with the full-particle members on A to about
  110 M and then follows B's course about 20 M behind it (C-20261202-232218-234ac53, CD).
- Reading [JUDGEMENT]: 0.56 and 0.60 both lie past the binding-energy maximum (0.5404), on the side the
  turning-point criterion calls unstable. On every mesh and particle number read so far the fate at 600 M
  is then a statement about how fast the unstable mode grows from the noise of the deposit, which falls
  with particles per cell (about 100, 13 and 1.6 in the central cell on C, A, B at N = 1e6; 1.6 on A at
  N/8). A bracket at a fixed end time is therefore not a converged threshold in any mesh, and the order
  C above A above B is the order of particles per cell. What would test it: t_c of one member against
  particles per cell at a fixed mesh (A at N/8 is read; A at N/2 or N/4 would add points), and the
  B member at 8 N if it fits a card. Not entered (decision 0080 item 4: no chain while four are in Slurm
  or waiting); proposed to the orchestrator.
- The third seed of the 0.56 member on A at N = 1e6 (request A of batch 63) is no longer wanted: it would
  only narrow a bracket at one noise level.
- Decision 0075 item 6 (the source filter is not conservative at faces between refinement levels;
  1.4e-4 to 6.5e-4 of the integral with two static levels in core's flat-space test): every deck of this
  track filters (nfilter 4 with compensation) on static refinement with level faces at 3.9 and 7.9 M
  inside the matter. Read from the particle histories (int_E_filtered / int_E - 1, runs
  C-20261202-232153-c8e80ab and -232218-234ac53): before t_c - 10 M the ratio fluctuates about zero
  within 1.8e-4 (A, N = 1e6, both seeds, 0-600 M), 2.3e-4 (B), 2.4e-4 (0.60 on A) and 4.6e-4 (A at
  N/8); within about 5 M of t_c it reaches -1.8e-3 to -2.1e-3 on every collapsing member; after the
  collapse the ratio of the particles left swings by up to 1. Statements that carry that size:
  (i) scope item S9, B1(c) (the energy drift, collisional minus collisionless twin): the deposited
  energy fluctuates by 1e-4 to 5e-4 of itself before collapse and by 2e-3 at it, larger than the
  1.1e-4 to which M_adm(200) held through the collapse of q0135 (scope 0f); B1(c) cannot be judged below
  that size, and the twin difference must be read outside the windows around t_c, or the filter must be
  conservative first (core's option of 0075 item 6) [JUDGEMENT]; (ii) the horizon masses quoted near
  t_H (within 10 M of t_c): their source carries the 2e-3 excursion, below the 6.3e-3 quadrature spread
  and the 5e-3 bound of H1, so no quoted horizon number changes its verdict; (iii) the cause tests CT and
  CT2 (source agreement of A and B to 1 per cent at t = 0; 3 to 12 per cent density differences): ten
  times larger than the filter's share, unaffected; (iv) the brackets per mesh and test (d): fates, not
  carried by a 1e-4 change of the source [JUDGEMENT]; (v) G2's signed statements (rest-mass conservation
  to 1e-12 is a particle sum, not the filtered field; the collision energy budget is pairwise): not
  carried. No cause is named for the excursion at t_c, when the matter is inside the finest level,
  away from the faces.

## 0h. Amended 2026-12-05 (batch 77): q0155 read; G3 as redefined by decision 0082 item 1(a): the collapse time against particles per cell on mesh A

Nothing above is deleted. [VERIFIED by the runs named; numbers in JOURNAL 2026-12-05T16:05Z (predictions) and
16:11Z (outcomes); the law and its numbers below are written before the runs they judge]
- q0155 (G3M16-52, 0.52 on mesh B to 800 M, C-20261203-024021-8922c3a; readers C-20261205-161012-6da7ff3,
  -161024-3e2472f; offline horizon at 800 M C-20261205-160519-1237419 on 33 and 65 angular points): no found search
  in 400, alpha_min >= 0.6416, central-lapse block means within +-0.016, no trapped round sphere offline at 800 M.
  Q52B holds. Decision 0082 item 1(a)'s test "a stable member stays stable" holds on mesh B at 1.6 particles per
  central M/16 cell to 800 M: below the binding-energy maximum (0.5404) the member is stable on A and on B.

What G3 delivers now (decision 0082 item 1(a), replacing the bracket per mesh of 0e as the G3 statement; sections
1-11 stand where they do not concern the threshold's location):
- Members: the b = 0.1 member 0.56 (past the maximum), kicked 1 per cent inward, on mesh A (M/8 finest, the decks of
  the series, release card build core-v0.10, finder ntheta 33, lmax 32 every 2 M), stratified sampler seed 1, at
  N = 125000 (N/8, read: q0164), 250000 (N/4, new), 500000 (N/2, new), 1e6 (N, read: seeds 1 and 2, 600 M). The
  sampler prints 42.2, 84.5, 169.0 particles per M/4 cell inside the core at N/8, N/4, N/2 (runs
  C-20261202-122420-072e792, C-20261205-160656-8c51476); particles per cell are proportional to N on a fixed mesh.
  New decks `longruns/inputs/G3A_tmb01_Z0p5600_N{250k,500k}_s1_kin.athinput` (make_decks_g3e.py --N; they differ
  from the N/8 deck in the particle file, its table and tlim 800 M alone).
- Statistic: t_c, the first linear crossing of alpha_min = 0.3 (g3a_read.py), with t_H (first of five consecutive
  found searches, H1) as its check; a member with no crossing is "stable to tlim" (no found search, alpha_min >
  0.3), a lower bound t_c > tlim.
- The law of decision 0082 (L1), with its numbers now: if the unstable mode grows as exp(s t) from an amplitude
  proportional to N^(-1/2), then t_c = t_0 + b ln N with b = 1/(2 s). The members already read fix
  b > (600 - 278.61) / ln 8 = 154.6 M (N/8 at 278.61 M; N holds 600 M in two seeds), i.e. s < 3.2e-3 per M. So L1
  requires t_c(N/4) >= 278.61 + 154.6 ln 2 = 385.8 M and t_c(N/2) >= 492.9 M (or stable to 800 M), and, when N/4
  and N/2 both collapse, equal steps: |[t_c(N/2) - t_c(N/4)] - [t_c(N/4) - t_c(N/8)]| <= 23 M (twice the spread
  11.4 M of t_c over three seeds of 0.60 on A, 0f). The alternative L2 (a secular, noise-driven drift whose time
  grows as N, as a relaxation time does): t_c - t_* proportional to N, steps doubling.
- Criterion of G3 (C-PPC): the statement is the table of fates t_c(N) at N/8, N/4, N/2 and N on mesh A, each with
  H1 or "stable to tlim", and the verdict on L1 by the numbers above: L1 is refuted if t_c(N/4) < 385.8 M (then L1
  through N/8 and N/4 puts t_c(N) below 600 M, against two seeds), or if the steps differ by more than 23 M, or if
  N/2 is stable to 800 M while L1 through N/8 and N/4 puts t_c(N/2) below 777 M. A collapse at larger N earlier
  than at smaller N by more than 11.4 M refutes "t_c grows with particles per cell" (and with it the reading of 0g).
- Cost (from measured runs): mesh A to 600 M took 2.63, 2.66, 2.56 card-hours at N = 1e6 (C-20261128-140309-671b7ff,
  -150913-51d43ec, C-20261201-222241-029f6b3) and 1.40 at N/8 (C-20261202-165348-9a5f815, collapsed at 279 M); a
  line through them, 1.23 + 1.37 N/1e6 per 600 M, gives 2.1 (N/4) and 2.6 (N/2) card-hours to 800 M if stable,
  less if they collapse; 3 requested each, about 3 and 4 segments of 50 min. G3 used 28.05 (+ q0155's, closing).
- Disk: restart files of mesh A are 1.11 GB each; with --keep-rst 3 and every third number named (0 to 90) about
  31 files, about 37 GB a member with snapshots (N/4 36 GB, N/2 39 GB) [ESTIMATE]; under 0.15 TB each.
- Order and stop: both chains at priority 5 with --keep-rst 3 (two chains of this owner at most). If N/4 collapses
  before 385.8 M, L1 is refuted whatever N/2 does, and N/2 is still read (it fixes the shape of t_c(N)). Delta:
  the whole series in one build to 1200 M, with 2N and 4N, is the run list `longruns/lists/delta_ppc.list`
  (STATUS.md); nothing of it runs from here.

## 0i. Amended 2026-12-06 (batch 78): q0181 read; the verdict on L1; N/2 partial

Nothing above is deleted. [VERIFIED by the runs named; JOURNAL 2026-12-06T13:54Z, 13:56Z (predictions), 14:04Z,
14:09Z (outcomes)]
- N/4 (q0181, C-20261205-162439-c71aa28; reader C-20261206-140312-6d89973): t_c = 300.54 M, t_H = 310.0 M (H1),
  horizon at t_H + 100 0.99951 (ntheta 33, trapped to 0.046; offline C-20261206-140233-9bfe1fb).
- L1 (section 0h) is REFUTED by its first clause: t_c(N/4) < 385.8 M. "t_c grows with particles per cell" holds.
- N/2 (q0182, C-20261205-162440-7a2af1e) PARTIAL to 783.19 M: no found search; continued to 800 M as q0185.
- What G3 states (criterion C-PPC, unchanged): the table of fates at N/8, N/4, N/2, N (stage/G3/OPEN.md) and the
  verdict on L1 above. The reading that replaces L1 [JUDGEMENT, not a criterion]: a member past the binding-energy
  maximum collapses in the first compression of its radial oscillation below a particle number between N/4 and
  N/2 on mesh A and survives it above; later compressions are not yet resolved (risk 44). No new law is written
  as a criterion before the Delta series, whose run list fixes its numbers before it runs.
