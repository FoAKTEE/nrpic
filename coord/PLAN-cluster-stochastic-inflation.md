# Stochastic inflation in full general relativity: where we stand, the questions that matter, and a plan for a larger cluster

Written 2026-12-03 by the orchestrator of the nrpic program, at the user's request, for use on a
cluster with more resources than the two shared A100 cards of `anta`. Source of every number: a
run id, a decision of `coord/DECISIONS/`, or a source line read by the knowledge base; estimates
are marked [ESTIMATE] and are to be re-measured on the new machine before they are relied on.
Code state: release `core-v0.13` (tag on 7644b0ed3).

**Update 2026-12-06** (decision 0091). (1) The constraint-solved slice passed its card check
as written and an independent check by Track E (its own constraint evaluation; the K_0 shift
predicted from the mode file alone to 3e-9 of its value at 32 cells and 1e-6 at 64); it goes
into release `core-v0.15`.
(2) The published practice on the zero-point energy (22 sources read): lattice codes leave
it in the expansion rate, numerical-relativity codes solve the constraints at linear order
only and leave it as a constraint violation; none subtracts it or prints its size. We keep
it in the mean expansion and state the shift. (3) The band rule touches the SIZES quoted for
the second-order ambiguity (finding F2) and the per-cell constraint numbers, which came from
bands at 0.5 of Nyquist and above; P1 re-measures them at a resolved band: P1 is now 192^3
(192 members) and 256^3 (32 members), 54.9 card-hours and 0.52 TB. The net momentum of
finding F1 is a box mean and is not touched.

**Update 2026-12-05** (decision 0090). Source item S2 was run and its premise is refuted:
the first-order violation of the momentum constraint in the vacuum-slice form is NOT in the
initial slice. It is the truncation error of the evolution for modes above about 3/8 of the
Nyquist wave number (0.2 of its terms with a band to 3/4 of Nyquist, 8e-3 at 3/8, 2e-4 at
3/16; it converges away with the mesh at a fixed band). Consequences: (1) every member of P2
and P3 ends its band at 3/8 of Nyquist, so 512 cells hold 0.22 to about 21 reference wave
numbers (the peaks at 4.2 and 5.3 are inside) and the published band to 45 would need about
1100 cells; section 3's limit 2 and the row S2 below are superseded by this. (2) What S2
did deliver, on branch `core/vacuum-slice` and not released: `<problem> slice_constraints =
solved`, a non-linear solve of both constraints at the start (Hamiltonian residual 2e-6 to
1e-13); it matters at large amplitude and resolved bands. (3) Two things no slice can fix
and that a paper must state: with one draw per pair the net momentum of a realisation
leaves 41 per cent of the momentum-constraint residual (finding F1 again; with two draws
about 1 per cent), and the zero-point energy of the populated modes gravitates (a shift
of the mean expansion that grows as the fourth power of the cut-off; 0.8 per cent
extrapolated to 512 cells, not run).

**Update 2026-12-04** (decisions 0087, 0088). (1) The cluster is NCSA Delta; the migration
handoff is `HANDOFF-DELTA.md` at the root of the repository, and it replaces section 6 below.
Delta's A100 cards hold 40 GB (ours 80 GB). (2) MEASURED card memory of a stochastic box
(Track E, run E-20261204-120352-9b9e4da): 1057 MiB + 1139 bytes per cell, about 140 doubles a
cell with ghost zones and Runge-Kutta registers. The estimate of this file (60 variables,
64 GB at 512^3) was low by a factor 2.3: the table of section 3 is corrected. A 512^3 box
(143 GiB) fits no single card of Delta and needs several cards with MPI. (3) Source item S1
is released as `core-v0.14` (several MPI ranks; card check held as written). The consistent
kicks still need one rank, so P1's 512^3 members with them cannot run yet (new item S6).
(4) Costs re-made by Track E from measured members (`tracks/E-stoch-inf/future/delta/PLAN.md`):
P1 at 128^3 and 256^3 together 26 card-hours and 0.26 TB; P4 (10080 boxes) 354 card-hours
and 1.69 TB. Where the text below gives other numbers for these, these hold.

**Update 2026-12-03 evening** (decision 0086). (1) A literature search outside the corpus
(`tracks/kb/novelty_f1f2/NOVELTY.md`, 35 queries listed there) changes what is new in F1 and
F2: the mechanism of F1 and its cure are known from lattice codes of preheating, and the
general statement behind F2 is close to published; what was not found is their form in the
numerical-relativity prescription and in the constraints, and the measured sizes. The rows
below are corrected; an earlier version of this file called both "not found in our corpus",
which was a search miss (two of the papers were in the corpus). (2) Source item S1 is
written on a branch: the stochastic module runs on several ranks (section 3, limit 1).

## 1. The question of the field

One question, four parts. This section is the orchestrator's reading [JUDGEMENT], from general
knowledge and the program's corpus of about 780 papers; it is not a systematic review (the
knowledge base can write one with locators).

**Given an inflation model, what is the abundance of primordial black holes?** The abundance is
exponentially sensitive to the tail of the distribution of the curvature perturbation, which is
where perturbation theory fails. It decides whether asteroid-mass black holes can be the dark
matter, whether the pulsar-timing background can be scalar-induced gravitational waves without
overproducing black holes (this hinges on non-Gaussianity), and what LISA should expect.

1. **The non-perturbative tail of zeta.** Stochastic delta-N predicts exponential tails. Its
   premises in an ultra-slow-roll phase are disputed: the separate-universe approximation, the
   choice of the coarse-graining scale, the statistics of the noise, the momentum constraint.
   The two papers this program reproduces (arXiv:2401.08530 "paper A", arXiv:2512.14649
   "paper B") put the stochastic sources into full numerical relativity to test exactly this.
2. **Self-consistency of single-field ultra-slow-roll models.** The "one-loop" debate: do the
   enhanced small-scale modes react back on large scales? Analytic work now leans to "large
   scales are protected"; non-perturbative checks exist only as lattice calculations of the
   inflaton WITHOUT gravity (arXiv:2410.23942, arXiv:2506.11795: 512^3 points). No full-GR,
   constraint-satisfying test exists in our corpus. [Citations of the analytic debate are to
   be located by the knowledge base; none is quoted here from memory.]
3. **Induced gravitational waves beyond the Gaussian, perturbative kernel.** The kernel is
   mature (arXiv:1804.08577). A lattice calculation with the full non-Gaussianity has just
   appeared (arXiv:2604.03628); its inflation stage has no metric perturbations.
4. **From zeta to black holes.** Thresholds depend on the profile and on non-Gaussianity; for
   large zeta a second type of collapse appears. Paper B's own model has a peak curvature
   power of order one (1.15 at k = 170 a*H*, `tracks/E-stoch-inf/future/f1_kernel/`).

## 2. What this program has established (2026-12-01 to 12-03)

Evidence labels: [V] verified by a run in which it could have failed and checked by a second
agent; [V1] verified by runs, second-agent check still owed; [J] judgement.

| # | Statement | Evidence | Label |
|---|---|---|---|
| F1 | Paper B and the draw recipe it cites prescribe ONE complex draw per pair of opposite wave vectors with a complex mode function. A realisation that follows it carries a net field momentum: the box mean of the momentum density is 0.49 to 0.60 of its local size at the papers' coarse-graining parameter, and the momentum constraint has a homogeneous residual equal to 8 pi times it. Two independent draws per pair remove it; power spectra and one-point moments are unchanged. | source lines in `tracks/kb/lead_b68/DRAWS.md`; formula and Monte Carlo (kb run kb-20261202-201348-3b45c32); simulation: 23 standard deviations from zero over eight seeds with one draw, zero with two (core-20261202-211943-2cbd81b); Track E's own readers: 51 standard errors (stage/DRAWS.md) | [V1] |
| F2 | The first-order stochastic formalism does not fix second-order quantities. With kicks of the momenta only, the constraints leave one free scalar function; the papers' long-wavelength system fixes it only after three choices (slicing, the variable that carries the noise, background or local coefficients), on which the two papers differ as printed. The transverse-traceless field does not depend on the choice. Measured change of the skewness coefficient of zeta: 3.7e-4 (proper time against equal e-folds), 4.4e-3 (paper B's level 2 against level 0, one seed), 2.9 per cent (completions that only satisfy the constraints). | decisions 0069, 0075, 0076; `coord/INTERFACES/kick_second_order.md`; independent derivation and check `tracks/E-stoch-inf/kick2/{check,family_check}/CHECK.md` | [V] for the algebra and the numbers at 32^3, band \|n\| <= 8 only |
| F3 | The early ultra-slow-roll one-point widths of paper B are NOT reproduced within the realisation scatter: below all sixty seeds (rank test p = 0.033). The shape is reproduced. Our initial slice carries half or more of the early variance; the cause is open. | `tracks/E-stoch-inf/repro/seeds/`, decision 0079 item 4, 0081 item 3 | [V1] |
| V1 | The second-order transverse-traceless field of the full-GR simulation equals second-order perturbation theory per wave vector to the rounding of the run (correlation >= 0.9999998 for \|n\|^2 <= 16 on 32 and 64 cells; scalar sector alone and both sectors), using sign pairs of runs, which also remove the first-order stencil leak exactly. | `coord/INTERFACES/tt_second_order.md`; independent check `tracks/E-stoch-inf/tt2/check/CHECK.md` | [V] |
| V2 | Ensemble-mean reference of the second-order tensor power in the code's, the Poisson and the flat gauge; eight seeds of sign pairs agree with it on 14 of 14 shells. One pair of runs fixes a shell's power only to 20 to 71 per cent; the low shells of a vacuum-initialised lattice grow as about the fifth power of the ultraviolet cut. | `coord/INTERFACES/tt_second_order_mean.md`, decision 0078 | [V1] |
| R1 | Reproduction of paper B: spectra and first-order quantities reproduced; real-space amplitudes after a factor (2 pi)^(3/4) traced to two lines of the cited recipe; figures 1 to 6 remade at its noise level 2; the second-order Hamiltonian plateau lies between our Z4c and BSSN runs. Local non-Gaussianity of our G3 maps 0.011074 +- 0.000009, of which the end-surface map carries all but 4.5 per cent. | `tracks/E-stoch-inf/repro/`, working note `repro/note/manuscript/main.pdf` (45 pages), gates G2, G2T, G3 in `coord/GATES.md` | [V] |
| L1 | Inconsistencies found in the literature at their source lines (an a^-2 missing in a mode equation of paper A; a factor in a printed function of a radiation-era paper; a review's tail formulae about four times the kernel; two different printed coefficients in one paper). | kb claims 990-1031 | [V1]; nothing is said about any authors' code; contacting authors is the group's decision |

What is and is not new in F1 and F2, after the search of 2026-12-03 (verdict PARTLY for both;
a second reader of the search is still owed):

- F1, already stated elsewhere: one travelling wave per mode "is equivalent to choosing a
  preferred direction" and the cure is a left-moving plus a right-moving wave with independent
  phases (lattice codes of preheating: arXiv:2006.15122, arXiv:2102.01031, arXiv:0809.4904);
  only the real part of the cross-spectrum of field and momentum noise is classical noise, the
  imaginary part is the commutator (arXiv:2008.07497, arXiv:1703.00447, arXiv:2303.17375).
  Not found: that the numerical-relativity prescription of the stochastic sources uses the
  one-sided form, the net momentum and the homogeneous momentum-constraint residual this gives
  in general relativity with their sizes, and the link between the two literatures.
- F2, close to stated in general form: the formalism is justified at linear order only
  (arXiv:2605.00476, arXiv:2611.15050); the choice of calculus and of the time variable
  (arXiv:1506.04732, arXiv:1806.10126, arXiv:2411.12465); the slicing of the noise
  (arXiv:1905.06300, arXiv:2107.12735). Not found: the statement in the constraints of general
  relativity (one free function, three choices, the transverse-traceless part unaffected) and
  the measured sizes on the skewness.

Not established: any new prediction of a black-hole abundance or of a gravitational-wave
spectrum; F2 at production band and mesh. A paper from F1 and F2 is therefore a paper on what
the published numerical-relativity prescription does in practice and how large the choices
are, citing the above, not a paper that announces the mechanism.

## 3. What the code can do now, and its limits that a cluster meets first

Release `core-v0.13` (AthenaK with Z4c, Kokkos; `CLAUDE.md` table "What exists"):
scalar field(s) with the stochastic sources of the two papers (scalar and tensor sectors, noise
levels 0 to 2, two to four fields, table potentials), the initial slice `id = stochastic`,
the kicks consistent at second order (`noise_kick_consistent = true | k | pi | time`), the
one-draw and two-draw ensembles (`noise_draws = pair | independent`), lean dumps, exact
restarts on periodic boxes, and Python references that predict a run mode by mode
(`python/nrpic/sf_tt2.py`, `sf_tt2_mean.py`, `sf_kick2.py`).

Limits, in the order a cluster will hit them:

1. **The stochastic module runs on ONE rank (one card), uniform periodic mesh.** Several ranks
   and refined meshes stop with a message for every option of `<scalar_field> noise`. A 256^3
   member fits one A100; 512^3 does not by Track E's estimate (about 60 double-precision
   variables per cell with Runge-Kutta storage, 64 GB, plus mode tables) [ESTIMATE]. Without
   multi-rank support a cluster only gives MORE members, not LARGER boxes.
   STATE 2026-12-03: written on branch `core/sf-mpi` (not yet released; its card check q0176
   has not run): on 2, 4 and 8 ranks every output file equals that of one rank byte for byte
   with the new `<scalar_field> box_sums = ordered` (slice, kicks at noise levels 0 and 1,
   tensor sector, two draws, two fields; restart written on N ranks continues on M); speed-up
   1.96, 3.99, 5.74 on 2, 4, 6 ranks at 64 cells on processors. Still stopping on several
   ranks: the consistent kicks, the mesh mode equation and noise level 2, refined meshes.
   Tested by nobody: several cards (the card build with MPI compiles and links; it has not
   run), and more than 8 ranks.
2. **No constraint-satisfying vacuum slice.** The lattice-type initial condition (every mode in
   its vacuum state, no kicks; our "F6 form") violates the momentum constraint at first order
   (0.35 and 0.20 of its norm) and the Hamiltonian constraint at large amplitude (decisions
   0077 item 4, 0078 item 3). It is needed for questions 2 and 3.
3. **No reheating and no radiation era.** The step from zeta to black holes (question 4) is
   outside the code; the radiation-era response of the induced waves is done as analysis of the
   curvature map with exact transfer functions (decision 0077 item 2).
4. Not yet built or checked: two draws at noise level 2; the second-agent checks of the
   two-draw source, of the ensemble-mean reference and of the induced-wave kernel script.

Measured costs on an A100 (to be re-measured): a 128^3 member of the G3 deck 0.08 card-hours;
a 256^3 member 0.6 to 0.72 card-hours; a 16-variable lean dump at 256^3 2.15 GB. Cost per
member scales as N^4 at fixed box and time span (cells times steps) [ESTIMATE]:

| mesh | memory (60 variables) | card-hours per member (A100-class) | lean dump (16 variables) |
|---|---|---|---|
| 256^3 | 18.8 GiB (measured; this table said 8 GB) | 0.54 to 0.72 (measured) | 2.15 GB (measured) |
| 512^3 | 143 GiB (from the measured fit; this table said 64 GB) | about 9 | 18 GB |
| 1024^3 | 1140 GiB (from the fit; this table said 515 GB) | about 140 | 147 GB |

## 4. Programs for the cluster, in the order proposed

Every run set gets its prediction written before it runs and a second agent's check before a
note cites it (the rules of `CLAUDE.md`). Card-hours are A100-class [ESTIMATE].

**P1. What the first-order formalism leaves open at second order (a paper from F1 and F2).**
Goal: the size of the ambiguity on the statistics people quote (skewness, local f_NL, tails,
momentum constraint, isotropy), at production band and mesh, for the two papers' set-ups.
Runs: 128^3, 16 seeds x 2 signs x {one draw, two draws} x {k, time, pi} = 192 members (about
20 card-hours); 256^3, a subset of 32 members (about 22); one 512^3 sign pair per ensemble for
the band (4 members, about 40, needs item S1 below or an 80 GB card). Processors: the existing
references. Total about 100 card-hours, 1 TB. Needs: the owed second-agent checks; two draws at
level 2 (source). This program does not depend on the larger boxes and can start at once.

**P2. A full-GR test of the back-reaction of enhanced small-scale modes on large scales.**
Goal: in an ultra-slow-roll model with a peak of tree-level power 1e-3 to 1e-2 (the models of
arXiv:2410.23942 / 2604.03628, whose backgrounds we have reconstructed and checked against the
published data package: tree-level peak within 0.22 per cent), measure the change of the
long-mode curvature power against the linear prediction as a function of the peak amplitude,
with gravity and the constraints, and compare with the published gravity-free lattice numbers
(lattice peak 0.95e-3 at 4.23 reference wave numbers for the mild model, 1.66e-3 at 5.27 for
the model with large non-Gaussianity, against tree level 1.00e-3 and 0.99e-3). Our advantage:
amplitude pairs and sign pairs at identical random numbers remove sample variance from the
difference, which a single lattice run cannot. Runs: 512^3 (the published resolution; band
0.22 to 45 reference wave numbers), 4 amplitudes x 4 seeds x 2 signs = 32 members, about 320
card-hours, 2.5 TB lean; a 1024^3 set of 4 members, about 680 card-hours, for the mesh leg.
Needs: S1 (several ranks) and S2 (vacuum slice with the constraints); the kicked (stochastic)
twin of each model runs today at 256^3.

**P3. Induced gravitational waves, reproduced like for like.** The two models of
arXiv:2604.03628 at its own 512^3: the curvature spectra, the inflation-era tensor power in the
flat gauge (our ensemble-mean reference predicts what a lattice of given cut-off must show),
and the radiation-era spectrum as the response to our curvature maps. 2 models x 4 seeds x 2
signs = 16 members, about 160 card-hours. Needs S1, S2. The published inflation-era tensor
arrays have an unexplained normalisation (a factor 1e7 from the paper's figure): amplitudes are
compared only after that is understood from the code paper (arXiv:2506.11797).

**P4. Tails.** The G3 statement (tail shape of zeta in ultra slow roll against one-patch
delta N, a null result of stated precision, variance excluded) rests on 288 boxes at 128^3.
A cluster gives 1e4 boxes for about 800 card-hours, and the compaction function on the maps;
it does not give collapse to black holes (limit 3 of section 3).

**The other tracks** gain directly where the particle module already runs on several ranks
(release `core-v0.5`): Track F's finest pair mesh did not fit one card (4248 to 4612 MeshBlocks
against about 3000); Track C needs more particles per cell (its "threshold" at fixed end time
measures deposit noise, decision 0082); Track A needs its spherical member at eight and more
particles per root cell; Track B a 512^3 population member.

Order of magnitude for a first allocation: 1500 to 2500 card-hours of 80 GB cards and 10 TB of
scratch for P1 to P3 [ESTIMATE].

## 5. Source work that must precede the large runs (core's list, Fable sessions)

| # | Item | Why | Size [ESTIMATE] |
|---|---|---|---|
| S1 | The stochastic module on several ranks and cards: mode synthesis per MeshBlock (the sums are over global modes evaluated at local coordinates, so they are local), global box means for the lockstep background, the same random streams on every rank (counter-based: no state), dumps and restart per rank; byte-equality of one rank against several as the test | larger boxes than one card; everything in P2, P3 | two source sessions and a card check on two cards |
| S2 | The vacuum slice (every lattice mode, no kicks) with the linear momentum constraint satisfied and the Hamiltonian constraint solved for the gradient and tensor energy on the periodic box | P2, P3, the published lattice set-up of arXiv:2412.19731 | one to two source sessions |
| S3 | Two draws at noise level 2 (mesh mode equation) | P1 for paper B's own setting | one session |
| S4 | The stencil leak inside the per-realisation reference; the second-order scalar sector per pair of modes | closing V1, V2 above \|n\|^2 = 16 | one session |
| S5 | (other tracks) the source filter conservative at refinement faces; the guard on the scalar field's own variables | Tracks C and A; robustness | one session |
| S6 | The kicks consistent at second order on several ranks (their Fourier solve over the whole box; today the option stops there) | P1's 512^3 members; any box above about 500^3 with `noise_kick_consistent` (decision 0088 item 3) | one source session |

A reheating stage (a radiation fluid coupled to the field) would be a new capability of the
code and is NOT proposed here; it is the user's decision whether question 4 is in scope.

## 6. Moving to the cluster: checklist and what is needed from the user

To be told by the user: card type and memory, cards per node and nodes available, scheduler
and wall-time limit, the allocation in card-hours, scratch quota and purge policy, compiler,
CUDA (or other back end) and MPI versions, whether MPI is card-aware, whether outbound network
(git, Drive) exists on login nodes, and whether the agent sessions may run on the cluster or
only batch jobs are submitted there while the orchestration stays on `anta`.

Steps (each with its test):

1. Clone the repository with the tag `core-v0.13`; `git submodule update --init` for Kokkos.
   Build processor, card and MPI executables with the scripts of `scripts/` adapted to the
   machine (a new `harness/env/machines/<name>.sh` beside `anta.sh`).
2. Processor build: the 75-item byte regression against the reference outputs
   (`tracks/core/analysis/release/regress_v04.py`). A different compiler or architecture will
   NOT be byte-identical: then the criterion is the two yardsticks of decision 0083 item 5
   (two step realisations and a build without floating-point contraction).
3. Card build: the five card-check lists of release v0.13
   (`tracks/core/analysis/{kick_order2,kick_family,tracks_acf,defects,noise_draws}/card.list`)
   judged with their scripts against the processor twins, with the same two yardsticks.
4. Measure, do not assume: memory and seconds per cycle of the G3 deck at 128^3 and 256^3 on
   one card; the largest box one card holds; MPI weak scaling of Z4c alone on 2, 4, 8 cards.
5. Harness: `nrpic-run` launchers assume Slurm, the partition `preempt` and one-hour jobs with
   chains; the queue cap of five jobs is a rule of `anta` only. Adapt the launcher and keep the
   registration of every run (manifest with command, commit, checksums).
6. Data: restarts are exact on periodic boxes, so a run started on `anta` can be continued on
   the cluster with the same release (same source tree) up to rounding of the build.
7. Start P1 at once (needs no new source); S1 and S2 in parallel; P2 and P3 after their tests.

## 7. Risks and open points, stated plainly

- F1 and F2 are PARTLY known (section 2): the search found the mechanism of F1 in the lattice
  literature and the general statement of F2 in recent work. The search itself still needs a
  second reader, and the user's reading comes before any claim in a paper.
- Second-agent checks are owed for the two-draw source, the ensemble-mean reference, the
  induced-wave kernel script and the reading of the published data package.
- The back-reaction effect of P2 may be at the per-cent level or below at the published
  amplitudes; the paired design is what makes it measurable, and its sensitivity is to be
  computed from 256^3 kicked runs before the 512^3 set is committed.
- Every cost in sections 3 and 4 is scaled from 256^3 on an A100 and from one-rank runs.
- `/data` on `anta` is 95 per cent full (3.9 TB free on 2026-12-03); nothing is deleted without
  the user's word; the lists are in `tracks/*/DISK.md`.

## 8. Where things are

- Decisions: `coord/DECISIONS/0057` to `0084` (this period); gates: `coord/GATES.md`.
- Interfaces of the released options: `coord/INTERFACES/` (`kick_second_order.md`,
  `noise_draws.md`, `tt_second_order.md`, `tt_second_order_mean.md`, `table_potential.md`,
  `noise_tensor.md`, `multi_field.md`).
- Release: `tracks/core/RELEASE-v0.13.md`, `tracks/core/CHANGELOG.md`, executables on `anta`
  under `.work/build_{gpu,cpu}_v13` and `scratch/core/exe/core_nrpic_v13/`.
- Track E (branch `track/E-stoch-inf`): working note `tracks/E-stoch-inf/repro/note/`, the
  scope of the induced-wave reproduction `future/plan/sigw/SPEC.md`, the reconstructed models
  `future/sigw_prep/`, what depends on the ensemble `stage/DRAWS.md`, the paper-gate list
  `stage/G4/PLAN.md`.
- Knowledge base (branch `kb/main`): `tracks/kb/lead_b68/DRAWS.md`, `lead_b69/PACKAGE.md`,
  `gauge_tt2/`, `tensor_sota/`, `future_work/`.
- Core's source order: `tracks/core/NEXT_SOURCE.md` (branch `core/nrpic`).
