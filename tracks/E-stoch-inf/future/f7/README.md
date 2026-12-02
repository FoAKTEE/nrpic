# future/f7: estimators of non-Gaussianity, verified on maps with a known answer; first readings (F7, decision 0058)

Helper package of Track E, batch 59 (2026-12-02), processors only, 0 card-hours. Plan of record: `../PLAN.md` section F7
(criteria F7-a to F7-d); kb survey F7 (`git show origin/kb/main:tracks/kb/future_work/SURVEY.md`, lines 241-275).
Predictions and outcomes: `JOURNAL.md` (entry 1 predictions; 2 test outcomes; 3 follow-up tests and the G3 reading;
4 the tensor reading). Card proposals for the lead: `CARDS.md`.

**Decision 0069.** Every number below is a statistic of zeta (or h) beyond first order, read from runs made with the
first-order kick. It depends on the second-order completion of the kicks, which the first-order formalism does not fix;
kick2/dn_pairs of this round measures by how much. Where this matters it is said beside the number.

## Files

| Path | What |
|---|---|
| `bispec.py` | the estimators: binned FFT bispectrum of a lattice field on the lattice's own closed triangles; local template from Wick's theorem with the discrete power (exact at first order in b); Gaussian variance per bin triple; inverse-variance combination, subsets (squeezed, equilateral, USR legs) and the chi^2 of one constant (shape); one-point f_NL^(1pt) = (5/18) S_3 and the mirrored-pair regression; Gaussian, local and gradient maps; TT projector (continuum or stencil k-hat); tensor S_hhh = sum tr(H1 H2 H3) and mixed S_zzh = sum H3_ij d_i Z1 d_j Z2; the exact mixed template for h = c TT[d z d z] (Heron, separable); phase-randomised surrogates |
| `test_estimators.py` | tests T1-T10 (journal entry 1) and, with `--followup`, T2b, T9b, T10b (entry 2) |
| `read_g3.py` | reading R1: the saved zeta and R^NR maps of the 128 mirrored G3 pairs (`--replot` redraws from the json) |
| `read_tensor.py` | reading R2: tensor and mixed bispectra of the 128^3 tensor runs against zero, with surrogates |
| `read_g3_tensor.py` | reading R2b: the induced TT field of the mirrored scalar-only G3 boxes (even and odd parts) |
| `CARDS.md` | what a production measurement needs, entries proposed to the lead (none entered) |

## Results (each with its run; figures looked at)

| Item | Result | Run |
|---|---|---|
| T1 FFT sum = brute-force triangle sum | 1.3e-14 | E-20261202-125756-0cd295d |
| T2/T2b null maps, error model | scatter / Gaussian error median 0.96; 64 maps -0.30 +- 0.15 (-1.95 s.e.; 16 maps alone -2.04 s.e.) | 125756-0cd295d, 130501-2637420 |
| T3 F7-a as written (16 maps, f_NL 2.5, 10, 50) | mirrored pairs: 2.497 +- 0.007, 9.989 +- 0.028, 50.05 +- 0.14 (hold); unpaired: -2.06, -2.1, -1.8 s.e., all from the same null offset of the shared Gaussian maps | 125756-0cd295d |
| T5 G3 regime (sigma 0.494, a = 6.647e-3) | 0.011065 +- 0.000031 against 0.011078 | 125756-0cd295d |
| T6 one-point against bispectrum | one-point MORE precise for the amplitude (sd 0.55 against 1.1 per map): prediction refuted; the binned bispectrum is for shape | 125756-0cd295d |
| T7 shape test | local maps chi^2/dof 130/128; gradient term 56874/128 | 125756-0cd295d |
| T8 TT projector | scalar part left 1.5e-16, idempotent, traceless, transverse | 125756-0cd295d |
| T9/T9b mixed estimator, exact template | planted response 0.9962 +- 0.0031 (64 maps); null -0.0003 +- 0.0019 | 130501-2637420 |
| T10/T10b tensor estimator, Monte-Carlo template | linear coefficient 0.9935 +- 0.0042; a cubic term -0.0275 c^2/c1^2 explains the 2 c1 departure | 130501-2637420 |
| **R1: G3 zeta, bispectrum f_NL** | **0.011074 +- 0.000009** over 129 configurations (s.e. over 128 pairs); gate's quadratic coefficient (5/3) a_zeta = 0.011078 (-0.4 s.e.); one-point 0.011077 | E-20261202-130356-ab71a7a |
| R1 shape | chi^2 of one constant 120/128 (per-configuration precision 0.44 per cent): local; squeezed 0.011098 +- 0.000032, equilateral 0.011069 +- 0.000012, USR legs (|n| >= 13) 0.011067 +- 0.000010 | 130356-ab71a7a, figure 131136-d7ed58a |
| R1 the state at N_f (-R^NR) | -0.000505 (= -(5/3) a_R), non-local: chi^2 12964/128, squeezed 0.90 and the most squeezed 0.6-0.9 of the combined value; the end-surface map gives 0.01158, map + state = 0.011075 | 130356-ab71a7a |
| R1 against the exact expectations | sharp-end USR f_NL = 5/2 (2604.00978v3 main.tex L1074-1078; 1712.09998v2 nonattr7.tex L224-225, L615): measured value 226 times smaller; smooth end (1712.09998v2 L124-125, L689-697): f_NL ~ 5 eta_0/12, 0.0098 with eta_0 = eps2 at N_f [JUDGEMENT], 12 per cent below; the delta-N formula of L689-690 is what the end-surface map evaluates | - |
| R2 tensor-on boxes (SR128T, SR128Th, USR128T, USR128Th) | <hhh> and <zeta zeta h> consistent with zero against 16 phase-randomised surrogates (e.g. USR128T chi^2 19.1/28 and 61.3/55); a part of h of the form c TT[d zeta d zeta] below 0.4 per cent of rms h (3 s.e.) | E-20261202-131108-3ef2d53 |
| R2 scalar-only USR128S | TT field rms 3.2e-12 with a mixed bispectrum of the pattern TT[d zeta d zeta], c = (1.107 +- 0.031)e-15 (36 s.e.), the same with both projectors; <hhh> chi^2 834/28 | E-20261202-131108-3ef2d53 |
| R2b 16 mirrored scalar-only G3 pairs | even part c = (1.0916 +- 0.0023)e-15 (zeta), (1.0907 +- 0.0023)e-15 (-R), pair scatter 0.85 per cent; odd part (-0.9 +- 1.7)e-18; <hhh> even chi^2 159835/28, odd 31.7/28; shape departs from the template by about 10 per cent (weighting test) | E-20261202-132436-e4f97f4 |

Decision 0069 for R2/R2b: the consistent kick leaves the TT field unchanged within rounding (0069 item 2), so the
induced TT statistics are the least completion-exposed numbers here; they are still read with the first-order kick,
and the TT gauge (geodesic slicing) is not mapped to a published convention (0069 item 2(e)).

Decision 0069 for R1: the map's part (0.01158) does not depend on the kick's second-order completion; the state's part
(-0.000505, 4.5 per cent of zeta's) does, and its non-local shape is a statement about the first-order kick only.

## F7-a as written, and the locators

- F7-a (PLAN.md F7: "recovers f_NL of a local map ... for f_NL in {2.5, 10, 50} within 2 standard errors over 16 maps"):
  HOLDS with mirrored pairs at all three amplitudes; with single (unpaired) maps it fails narrowly at 2.5 and 10 (-2.06,
  -2.1 s.e.) because the 16 Gaussian maps shared by all amplitudes carry a -0.54 +- 0.27 null fluctuation; 64 null maps
  give -0.30 +- 0.15 (-1.95 s.e.), and for a Gaussian field the estimator's mean is zero by symmetry.
- Read at the lines by this package: 2604.00978v3 main.tex L728-762 (one-point f_NL, "diagnostic") and L1062-1090 (5/2
  for modes exiting in USR); 1712.09998v2 nonattr7.tex L124-126, L224-225, L600-618, L680-697 (fetched with
  nrpic-fetch-arxiv this session; kb-data/raw/arxiv/1712.09998/v2/src). NOT read at the lines by this package (taken from
  the kb survey F7, its [VERIFIED] labels): Maldacena astro-ph/0210603v5 L534-547, L1934-1954, L2005-2071; 2412.19731v1
  results.tex L364-367, L401, L409 and summary.tex L19-22; 2502.06783v3 L598.

## How to rerun

From the worktree, with the track's venv (`harness/bin/nrpic-env create --no-kokkos` if `.venv` is missing):

```
harness/bin/nrpic-run submit --kind scouting --gate G3 --launcher local --package tracks/E-stoch-inf/future/f7 --cores 4 \
  --purpose "..." -- bash -c 'F7_WORKERS=4 python3 tracks/E-stoch-inf/future/f7/test_estimators.py "$NRPIC_RUN_DIR" \
  --spec-dir /data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261127-232843-3bf1357 --seeds 16'
# follow-up: ... test_estimators.py "$NRPIC_RUN_DIR" --followup --first-run <dir of the first test run>
# R1: ... read_g3.py "$NRPIC_RUN_DIR" --read <each G3 reading dir, as in run E-20261202-130356-ab71a7a's manifest> --procs 2
# R2: ... read_tensor.py "$NRPIC_RUN_DIR" --case LABEL=<dump> [--diff LABEL=<dumpT>,<dumpS>] --surrogates 16
# R2b: ... read_g3_tensor.py "$NRPIC_RUN_DIR" --read <G3 reading dirs> --pairs 0-15 --procs 2
```

The exact commands are in the manifests `tracks/E-stoch-inf/runs/<run id>/manifest.json`. Cost: tests 5 min on 4 cores;
R1 5 min on 4 cores (reads 4 GB of saved maps); R2 about 15 min on 6 cores (reads five 0.37 GB dumps).

## Requests

- core: none needed for this package. For CARDS.md E-f7-kick128 the option `noise_kick_consistent` must be released and
  card-checked (decision 0069 item 2(f)); for E-f7-usr256 a lean dump with `alpha` among `dump_vars`, which already exists.
- lead of E: (1) enter or reorder CARDS.md entries; (2) when q0152-q0154 are read by g3's reader with `--save-fields`, run
  `read_g3.py` on them (no card time) for the mesh dependence of R1; (3) the lean 256^3 deck of round1 lacks `alpha` and
  has nmax2 = 1024, so it cannot serve E-f7-usr256 unchanged.
- kb: a published 3D-lattice bispectrum (not one-point) of zeta in a USR model with a smooth end, if one exists, to
  compare R1 with (none at the survey's locators; MODAL is announced in 2412.19731 summary.tex L19-22 for tensors only).
