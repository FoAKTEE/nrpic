# Independent review of Track C's G3 scope (before production)

Reviewer: helper session of owner C-sidm, batch 44, 2026-11-29 (06:31-07:05 UTC). I wrote none of
the scope, the decks, the step-1a runs or their reader. Object: `scope/SCOPE_G3.md` as the lead
left it on 2026-11-29 (section 0 dated, amendments proposed), against decision 0048 item 1 and the
reservations of `stage/G2/GATE_REVIEW.md`. Predictions were committed before my calculations
(88e66f8ca, `JOURNAL.md` entry 1); outcomes, including the failed ones, are in entry 2.

My registered runs (processors, no card time):
- C-20261129-064237-835af04: my own reader of the four step-1a members (status, summary and
  particle history files; restart rule; inputs checked by sha256), figure `fig_sr_read.png`.
- C-20261129-064444-2cc77e7: my own static Einstein-Vlasov solver for the truncated
  Maxwell-Boltzmann family (tested on b = 1) and static collision estimates for the Knudsen scan,
  figure `fig_sr_equil.png`.
- Two failed attempts of the reader, C-20261129-064128-7adb325 and -064147-ea7fd87 (a wrong
  self-test expectation; a figure import), kept on record.
Both figures were looked at; what they show is stated where it is used.

**Verdict: do not queue the production set (step 2) as written. Change the three blocking items
B1-B3 first; run 1c' and the unstable member of 1c before anything else of step 1, because they
decide whether the scan's statistic measures anything.**

## 1. What the step-1a members show (my reading, run C-20261129-064237-835af04)

| Member | Fate to 600 M | Lapse | Block means of alpha_c - alpha_c(0) |
|---|---|---|---|
| G3A-C, 0.5404 unkicked | 0 of 600 searches found (all "mean radius negative") | alpha_min >= 0.648 | [-0.0009, +0.0109]: up to +0.011 at 250 M, back to -0.0009 at 490 M |
| G3A-52, 0.52 kicked | 0 of 600 found | >= 0.649 | [-0.0091, +0.0130]: minimum 110 M, maximum 310 M, minimum 550 M (period about 420-440 M) |
| G3A-56, 0.56 kicked | 0 of 600 found | >= 0.626 (187 M) | [-0.0150, +0.0223]: minimum 190 M, zero near 370 M, maximum 550 M (period about 750 M); minus the control [-0.024, +0.023] |
| G3A-60, 0.60 kicked | first found 233.0 M, then 367 of 367 found to 599 M | marker 0.3 at 224.79 M | falls block by block from the start: -0.011 at 70 M, -0.034 at 150 M (e-folding about 73 M), then collapse |

G3A-60's horizon: M_irr/M_ADM = 0.5616 at t_H, 0.8710 at t_H + 50, 0.8857 at t_H + 100, largest
0.8860 at 345 M, 0.8817 at 599 M; search-to-search jitter 3e-6, scatter about a smooth curve 9.5e-6
(relative). Residual sqrt(<H^2>) M_irr (fastflow.cpp:1690, :993): 0.110 at t_H, lowest 0.050 near
240 M, then rising monotonically to 0.087 at 599 M. Excised rest mass: 0.184 of sum m at t_H, 0.9735
at t_H + 50, 0.99807 at t_H + 100, 0.999994 at 600 M [VERIFIED, all from the run above]. Every
number of the lead's section 0 that I recomputed agrees to its printed digits.

My own solver (run C-20261129-064444-2cc77e7; test: the b = 1 maximum at y0 = 0.334032, the value
of arXiv:2009.08163 and the G2 verifier) puts the first maximum of E_b = 1 - M/M0 of the b = 0.1
family at Z(0) = 0.540413, E_b = 0.0351789, R/M = 20.440, K = 142.60 [VERIFIED: equal to the
track's numbers]. The members lie below the maximum by 2.71e-5 (0.52), 2.38e-5 (0.56), 9.49e-5
(0.58) and 2.10e-4 (0.60).

**Is a bracket located?** At seed 1 on mesh A, yes: (0.56, 0.60), width 0.04, the bound of F1.
The binding-energy maximum does not locate this family's threshold: 0.56 is as close to the maximum
in E_b as 0.52 on the stable side, and it turns the kick back [VERIFIED for one seed and mesh].
From the three kicked members, the squared pulsation frequency (2 pi/P)^2 is 2.2e-4 at 0.52 and
7.0e-5 at 0.56, and omega^2 is about -1.9e-4 at 0.60 (growth) (e-folding 73 M between 70 and
150 M); interpolated, it crosses zero near Z(0) = 0.57-0.585 [JUDGEMENT: quarter periods read from
20 M block means, three points, linear in Z]. So 0.56 sits close to the threshold, and its stability
on mesh A rests on less than one period (750 M against a 600 M run; its maximum is two blocks before
the end).

**Can the remaining members fail?** Yes, and the one most likely to is the stable member 0.56 on
mesh B. In G2 the finer mesh made the unstable King member collapse 13.6 per cent earlier and the
stable member pulsate more slowly (maximum at 470 against 370 M; GATE_REVIEW section 2), which that
review read as a threshold moving toward the stable side under refinement [JUDGEMENT of that review]. Scaled the same way, 0.56 on mesh B reaches its maximum
near 700 M, after tlim (finding S1). The 0.60 members (seeds 2 and 3, mesh B) can fail only by not
collapsing, which a 73 M e-folding time and 367 M of margin make unlikely [JUDGEMENT].

## 2. Findings, ranked

### Blocking

**B1. The statistic is not an estimator yet: on the one run whose answer is known it reads 11 per
cent low, and the proposed acceptance rule would refuse every surface it found.**
Evidence (C-20261129-064237-835af04): in the collisionless U member practically every particle is
excised (0.99807 of the rest mass at t_H + 100, 0.999994 at 600 M), so the converged collapsed fraction is 1 up to radiation in
a nearly spherical collapse; the horizon reads 0.8857 at t_H + 100 and never exceeds 0.8860, while
its own search-to-search scatter is 1e-5. The deficit is systematic. The residual of every accepted
surface lies between 0.050 and 0.110, so the amendment "from core-v0.9 on, decks set
`trapped_tol_0 = 0.05`" (section 0) would refuse all of them (reason 7, finder_box.md section 3) and
make every collapse on mesh A "undecided" under H1. The track's own interface note says to set the
tolerance several times the floor of a converged surface of the run (finder_box.md:213-217); that
floor is not measured. Against this, the effect the scan looks for is of a few per cent (B2). The
amendment to K1 ("if it stays below 0.95 on B, K1 becomes a statement of the measured value")
converts a criterion that fails into a statement after the data, the kind of rewording that
decision 0047 item 1 refused for Track A ("would reword the gate, and is not done").
Proposed wording (section 4, statistic; K1):
- "Primary statistic: the rest-mass fraction swallowed, f_0(t) = m_excised(t)/sum m(0) (history
  column 18), read at t_H + 100 M and at 600 M, with the rest mass outside and its energy
  distribution from the particle snapshot nearest t_H + 100. M_irr(t_H + 100)/M_ADM is a second
  reading, quoted with its residual; it enters a claim only after K1."
- "K1 (estimator test, before step 2): on the collisionless U member, 1 - M_irr/M_ADM at
  t_H + 100 and the residual both decrease from mesh C to A to B, and 1 - M_irr/M_ADM on mesh B is at
  most 0.6 of its value on mesh A (0.114). Refuted: M_irr is not used for any number of G3; f_0 alone
  carries the scan, and the deficit goes to core as a defect."
- "trapped_tol_0 is set after 1c and 1c' to three times the median residual of the found surfaces
  of the collisionless U member on mesh B; no deck of G3 sets 0.05 before that."

**B2. The science criterion cannot fail and has no expectation to compare with; the track's own
earlier runs predict the outcome for S, and the Kn grid misses where it changes.**
K3 is a decision rule (claim a dependence or report a null), and K4 has no refutation. Neither
states what is expected. Two pieces of evidence give an expectation:
- The decisive runs of wave 3 (decisive/README.md:100-119, analysis C-20261121-062412-7473ef1): a
  King b = 1 model far on the stable side (y0 = 0.26) collapses at Kn = 1 in 100.5 M after 23.9
  collisions per particle and contracts at Kn = 10; CC2 collapses at Kn = 10 after 2.89. The lead's
  judgement there: collisional collapse is set by gravothermal contraction, in collisions per
  particle, not by the distance from the relativistic onset. So S = 0.56 is expected to collapse at
  Kn = 1 and 0.3 regardless of which side of the collisionless threshold it lies on, and "models on
  both sides of the threshold" lose their meaning below Kn ~ 10 [JUDGEMENT from those runs].
- My static estimate (C-20261129-064444-2cc77e7): at Kn_c = 1 a particle of the b = 0.1 model
  collides 0.074-0.090 times per M on average (0.36-0.45 per M at the centre), so at Kn = 10 it
  collides 2.1 times by 233 M (U) and 4.7 times by 600 M (S), a central particle about 25 times. Of
  the collision products 2.5 per cent (mass-weighted) end above the truncation energy E0 and 0.6
  per cent at the centre are unbound. For U at Kn = 10, where the core is optically thin to them
  (lambda_c = 10 H_c), the static production by t_H + 100 is 0.018 of M0 unbound and 0.069 above E0.
  Below Kn ~ 1 the static numbers (0.18 and 0.61 unbound at Kn = 1 and 0.3) overstate the escape,
  because products re-collide in the core [JUDGEMENT].
So the expected change of the collapsed fraction of U at Kn = 10 is a decrease of order 0.02-0.07,
smaller than the 0.114 deficit of B1, and the fate of S is expected to change between Kn = infinity
and Kn = 10 (S collects 4.7 collisions per particle by 600 M at Kn = 10, CC2 collapsed after 2.89),
where the grid (infinity, 10, 1, 0.3) has no member [JUDGEMENT, static estimate and one precedent].
Proposed wording (section 4 and K3, K4):
- "Clock: collisions per particle (history of the collision counts), not Kn alone."
- "Expectation [from C-20261129-064444-2cc77e7 and the decisive runs]: f_0(U, Kn = 10) - f_0(U,
  infinity) lies in [-0.10, -0.005]; S collapses at Kn = 1 and 0.3 (as D3 did), and its fate changes
  between Kn = infinity and Kn = 10. K3 is refuted if f_0(U, 10) - f_0(U, infinity) is positive by
  more than 3 sigma, or if S does not collapse at Kn = 1."
- "Add Kn = 30 for S (and for U if the budget allows), so that the change of fate is bracketed in
  Kn and in collisions per particle."

**B3. C1 fails by construction at N = 1e6 and would stop the scan for a defect that does not
matter to it.**
Evidence: expected collisions in (0, t_H] at N = 1e6 are 1.0e6 (U, Kn = 10), 1.0e7 (Kn = 1), 3.5e7
(Kn = 0.3), and over 600 M for S 2.4e6 to 7.9e7 (C-20261129-064444-2cc77e7). The G2 shortfall of
about one per cent in two of six members (z = -3.34 and -3.83 at N = 1e5, VERIFIER.md:223-225) then
gives |z| = 10 to 89. The window (0, t_H] also contains the 8 M after the lapse marker (t_H - t_marker
= 8.2 M in G3A-60), where G2 counted 10-20 per cent fewer collisions than expected (z = -16 to -35,
VERIFIER.md:220-225; the rejected pairs account for it). C1's refutation clause ("investigated before
more collisional runs") would therefore fire in the first collisional member. A one per cent error
of the rate is a one per cent error of Kn, irrelevant on a grid with factors of three to ten.
Proposed wording: "C1: per member, counted plus rejected collisions over (0, t_marker] against the
code's expectation sum_P, |ratio - 1| <= 0.02; z is reported, not judged; the ratio over (t_marker,
t_H] is reported separately. Refuted: a ratio outside 0.98-1.02 in any member; then the rate is
investigated before more collisional runs."

### Should change

**S1. Order of step 1 and F1's stable clause.** Run 1c' (0.60 on mesh C, 0.7 card-hours) and the
0.60 member of 1c (mesh B, 4.0) first: they decide B1 and cost 4.7. Then 0.56 on mesh B with tlim
800 M (about 8.5 card-hours from the 6.38 of 600 M, C-20261126-121449-1d37e77), or change F1's
clause "with an interior maximum after the kick" to "with an interior minimum followed by a rise of
at least half its depth before tlim". As written, F1 fails on mesh B for a stable 0.56 whose maximum
falls near 700 M (section 1), a failure of the cut and not of the fate. Then 1b.

**S2. Drop the optional 0.58.** It lies at or just past the interpolated zero of omega^2 (section
1); a kicked member there is likely neither to turn back nor to collapse within 600 M, i.e. to be
"undecided" for 2.7 card-hours.

**S3. The domain leg cannot fail for U.** The faces are at 512 M (decks: `x1min = -512`); the
fastest characteristic speed of the 1+log and Gamma-driver system far out is sqrt(2) [BACKGROUND],
so nothing generated at the faces reaches the centre before 362 M, while U's statistic is read by
t_H + 100 = 333 M (earlier with collisions). Replace it by a second seed of one collisional member
(U at Kn = 1), which is what sigma_f needs (S6).

**S4. The particle-number leg is placed where it cannot fail.** At Kn = 1 on U a particle collides
up to about 21 times before t_H (static estimate with the collisionless t_H; fewer if collisions
hasten the collapse), while the finite-N relaxation that collapsed the controls needed 535 M
at N = 1e5 (GATE_REVIEW section 8) and does not show at 1e6 in 600 M. Run the N = 3e5 leg on S at
Kn = 10, where the fate is decided by a few collisions per particle (2.89 for CC2) and numerical
relaxation competes.

**S5. The slicing leg has never run through a collapse.** No deck under `tracks/` or `problems/` of
any worktree collapses to a horizon with `lapse_harmonic = 1` (the only one is Track B's periodic
shear box); harmonic slicing
is only marginally singularity-avoiding [BACKGROUND]. Smoke-test it on mesh C at Kn = infinity (0.60,
to 350 M, about 0.5 card-hours) before the Kn = 1 leg; read the statistic at its plateau (dM/dt below
1e-4 per M), not at coordinate t_H + 100, which is a different event in another slicing.

**S6. sigma_f is built from the wrong scatter.** sigma_seed from three seeds at Kn = infinity
measures sampling and finder scatter (M_irr jitter 1e-5; f_0 near 1 by construction), not the
stochastic scatter of collisional evaporation, which is what K3 needs. Take sigma_seed from two
seeds at the Kn where the claim is made (S3 frees the card time). Legs enter sigma_f through f_0 or
through the difference f(Kn) - f(infinity) on the same mesh; if the difference is the statistic (the
lead's proposal in section 0), each leg needs its collisionless twin, or the leg is stated as a
bound on f(Kn) only.

**S7. f_form = M_irr(t_H) should not be a statistic.** M_irr grows by 0.0295 per M at t_H (run
above) and the finder searches once per M, so the cadence alone moves it by up to 0.03; the time
and mass of the first marginally trapped surface depend on the slicing.

**S8. H1's window hides the only sign of the late defect.** Over [t_H + 100, 600] M_irr falls by
4.9e-3 (from its maximum at 345 M) while the residual rises from about 0.08 to 0.087; it is lowest,
0.050, near 240 M (fig_sr_read.png, bottom row). Keep [t_H,
t_H + 100] for the statistic, but record the late fall and the residual trend in every collapsed
member with a bound fixed now (fall below 1e-2 relative over 250 M), and report a member beyond it.

**S9. B1(c) of section 7 cannot be evaluated.** The z4c history of the decks holds only constraint
norms (`cc.z4c.user.hst` columns 1-11), and no evolution-time ADM mass exists in `athenak/src` (only
the initial-data code computes one); sum m W/psi is an identity of time-symmetric conformally flat
initial data, not an energy of the evolved system. As written the budget cannot fail. Either ask
core for ADM-mass surface integrals at a few radii (50, 100, 200 M) in the history, or compute them
offline from restart files at t = 0, t_H and 600 M, and say which.

**S10. The collision cell at Kn = 0.3.** lambda_c = 0.3 x 1.114 M = 0.33 M (run above) against
collision cells of M/4: 1.3 cells per mean free path at t = 0 and fewer as the core contracts. The
D2 f-leg showed the rate independent of the cell (C-20261124-130442-0819c88), not the transport;
at Kn = 0.3 say that heat transport below the cell is not resolved, or use M/8 collision cells in
the Kn = 0.3 members.

### Notes

- N1. F2 is decided (held); F3 is a reading by design; F4 can fail. The monoenergetic family (2b,
  12 card-hours, deck generator not written) does not gate b = 0.1 production in the wording of
  decision 0048 item 1, which ties the two meshes and three seeds to "that family" (b = 0.1)
  [JUDGEMENT on the wording; the orchestrator may rule]. Run it on mesh A only if card time is short.
- N2. The control is not a flat reference: it swings to +0.011 and back. The F1 band of +-0.03 keeps
  a margin of 0.008 for 0.56's own block means on mesh A.
- N3. The cost of a collisional member at N = 1e6 is assumed (3.5 card-hours). The first collisional
  member (S at Kn = 10, the weakest) measures it and the amended C1 before the others are queued.
- N4. SCOPE_G3 section 2a quotes H_c = 0.96 M for the b = 0.1 core; with the definition that labels
  the runs (v1^2 = p/rho_0, collide/SPEC.md:41-48) my solver gives H_c = 1.114 M at the maximum and
  reproduces K = 142.60 (C-20261129-064444-2cc77e7). The 0.96 belongs to another convention (the
  energy-density one, factor about 1.18); the scope should quote the one that sets sigma_m.
- N5. Two of the lead's statements I could not check: whether the late fall of M_irr is mass loss or
  finder degradation (needs the offline trapped-surface search, HANDOFF next action 2), and the size
  of round-off growth after the 10-11 restarts of each chain (not measured by anyone).

## 3. Each criterion: a number fixed in advance, and can it fail?

| Id | Number fixed | Can it fail as written? | Model test or reason |
|---|---|---|---|
| F1 | width <= 0.04; band +-0.03; interior maximum; three seeds; mesh B | yes, but the stable clause can fail for the cut on mesh B (S1) | 0.56 on mesh B |
| F2 | band +-0.03, no found horizon | decided: held | - |
| F3 | none (reading) | no, by design | - |
| F4 | opposite fates on A and B | yes | first paper's monoenergetic runs |
| H1 | five found searches; fall < 1e-3 over [t_H, t_H + 100] | the fate part yes; the monotonicity part hardly (accretion dominates the window; S8) | - |
| K1 | f_BH >= 0.95 | yes, and it already fails on mesh A (0.886); the amendment would remove it (B1) | collisionless U, answer known |
| K2 | each leg <= 0.03, > 0.10 no claim | N and domain legs hardly or not at all (S3, S4); slicing may fail for a code reason (S5) | - |
| K3 | 3 sigma_f | no: a decision rule without expectation (B2) | static evaporation estimate, decisive runs |
| K4 | none | no | D3 precedent |
| B1 | (a) 1e-12, (b) 1e-14, (c) 3 sd of the drift | (a) exact by construction; (b) only by a code defect; (c) cannot be computed (S9) | - |
| C1 | abs(z) <= 3 | fails by construction at N = 1e6 (B3) | G2 count test |

## 4. Budget and order (80 card-hours toward G3; 10.27 used, 69.7 left)

| Order | Run | Card-hours | Why first |
|---|---|---|---|
| 1 | 1c' 0.60 mesh C | 0.7 | trend of the M_irr deficit and residual (B1), cheapest |
| 2 | 1c 0.60 mesh B | 4.0 | K1 as an estimator test; unstable side of F1 on B |
| 3 | 1c 0.56 mesh B to 800 M | about 8.5 | the member most likely to end the bracket (S1) |
| 4 | 1b seeds 2, 3 of 0.56 and 0.60, mesh A | 10.8 | F1 |
| 5 | harmonic-slicing smoke test, 0.60 mesh C to 350 M | about 0.5 | S5 |
| 6 | S at Kn = 10 (first collisional member) | 3.5 assumed | cost, amended C1, the change of fate (B2) |
| 7 | U at Kn = 10, 1, 0.3; S at Kn = 30, 1, 0.3 | 21 assumed | the scan |
| 8 | legs: N = 3e5 on S at Kn = 10; collision step and slicing on U at Kn = 1; second seed of U at Kn = 1 | about 11 | S3, S4, S6 |
| 9 | 2b monoenergetic, mesh A | 6 | N1 |
| | sum | about 66 | reserve about 3.7 |

If the collisional members cost more than assumed, drop in this order: 2b, S at Kn = 0.3, the
collision-step leg. If 1c' and 1c show that the M_irr deficit does not fall with the mesh, the scan
still runs on f_0, and the deficit goes to core before any horizon mass is quoted.

## 5. What I did not check

The offline trapped-surface search on G3A-60's restart files; the cause of the M_irr deficit; the
deck generator of the monoenergetic family; the cost of collisional members at N = 1e6; the
transport at Kn = 0.3; anything of the heat reruns. My static collision estimates use the
equilibrium before any collapse and a velocity-independent cross-section with sigma_m = 142.60/Kn_c
for every member; they are orders of magnitude, not predictions of the runs.

**Verdict (repeated): change B1-B3 before step 2 is queued, and run 1c' and the 0.60 member of 1c
first.**
