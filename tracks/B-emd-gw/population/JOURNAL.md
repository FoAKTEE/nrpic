# JOURNAL of the population package (B-emd-gw, wave 3a, 2026-11-19)

Helper package: design of the G3 science run of Track B (the stochastic GW background of a
halo population in a small box) and a Newtonian-mode scouting run. Predictions are written
here before the runs, outcomes after them (including failed predictions). Units G = c = 1,
H = 1 and a = 1 at the start, lengths in initial Hubble radii, conformal time t with
a = (1 + t/2)^2.

## Entry 1 (06:33 PST): set-up and predictions, before any run

Sources read for the design (locators in `README.md` and `DESIGN.md`): arXiv:2312.12499
(main.tex: spectrum 581-594, Press-Schechter 595-613, A_s^(7/4) 621-639, k_NL and
k_cross 643-673, resolution and box table 176-203, fit 237-242, caution above the
light-crossing frequency 235, 251), arXiv:2212.00425 (main.tex: S_k method 219-288,
box 213, threshold Delta^2 = 0.1 at 319, rho_GW ~ a^3.78 at 314), arXiv:2403.15126
(sigma range 276, monochromatic peaks 295, sigma^(7/2) 1031), arXiv:2605.04487 (sigma at
the reference epoch 1126-1136), the wave-1 baseline (`../baseline/BASELINE.md`), the
wave-2 review (`../stage/REVIEW-wave2.md`), `coord/INTERFACES/newtonian_mode.md`,
`cosmo/ic/random_field.py`, `cosmo/ic/make_field.py`.

Fiducial field (scripts/make_ic.py): early-matter-era growing mode of a scale-invariant
curvature spectrum, P_delta(k, a = 1) = 2 pi^2 (4/25) A_s k (Delta^2 ~ k^4), sharp cut at
k_c = nc 2 pi/L with nc = 3.2 (twenty cells per cut wavelength at 64 cells, the rule of
`cosmo/README.md`), L = 4, rms delta_N at a = 1 sigma1 = 0.0562 (spherical collapse of a
1 sigma peak at a = 1.686/0.0562 = 30), end a = 100 (t = 18). For this band-limited
spectrum gamma = sigma1^2/(sigma0 sigma2) = sqrt(32)/6 = 0.943 and R_* = 2/k_c [JUDGEMENT,
arithmetic]; the BBKS peak density (BBKS eq. 4.3 with the function f of eq. A15, computed
in this session, not a registered run) gives 16.5 maxima in the box for nc = 3.2 (16.0
above nu = 1, 9.8 above nu = 2, 1.9 above nu = 3) and 32 for nc = 4.

Smoke tests of my scripts (not results, outputs in `scratch/B-emd-gw/tmp/pop_smoke16`):
make_ic.py at 16 cells with --gr ran (constraint solve converged); the Newtonian input ran
16 steps at 16 cells.

Predictions for the Newtonian runs (release core-v0.3 processor build, 64 cells, one
particle per cell unless said; halos = friends-of-friends groups with linking length 0.2
of the mean particle spacing and at least 100 particles):

- P1 (fiducial, seed 1). The first halo forms between a = 8 and a = 20; at a = 30 there
  are between 6 and 25 halos. Refuted if no halo exists at a = 20 or more than 40 at a = 30.
- P2. At a = 100 there are between 3 and 20 halos and the largest holds between 2 and 25
  per cent of the box mass (mergers along the k^4 spectrum: M_* grows as a^(3/2) once
  the cut scale is nonlinear [JUDGEMENT]). Refuted outside these ranges.
- P3. Seeds 2 and 3 give halo counts at a = 30 within a factor 2 of seed 1 (the expected
  number of maxima is 16.5; Poisson scatter about 4).
- P4. Amplitude doubled (sigma1 = 0.1124): the halo count against a follows that of the
  fiducial run at a/2 within a factor 1.5 (collapse time scales as 1/sigma1 in linear
  theory [BACKGROUND]).
- P5. 32 cells, same modes (the cut lies below the 32-cell Nyquist frequency): the halos
  above 300 particles of the 64-cell run at a = 30 have a counterpart (centre within one
  32-cell spacing) in the 32-cell run, at least 70 per cent of them. Masses of matched
  halos agree to 30 per cent.
- P6. nc = 4 (16 cells per cut wavelength): about twice as many halos at a = 30 as the
  fiducial (ratio between 1.4 and 3).
- P7. Layzer-Irvine constant (history column 8 against a |W|) holds to 1e-2 of max a|W| to
  a = 100 in every run. Refuted above 1e-2.
- P8 (signal). The quadrupole-formula (TT-stress) GW energy of the box, computed from the
  snapshots with the method of arXiv:2212.00425 (S_k, kinetic plus gravitational stress),
  rises steeply while halos form and is within a factor 30 of the semi-analytic estimate
  sum over halos of F M R_L^7 (2 alpha)^(7/2) (baseline model A, F about 0.1, per halo
  from its Lagrangian patch) times the redshift factor; I expect it ABOVE that estimate
  (the baseline stops at the first axis crossing; violent relaxation adds up to ten,
  2403.15126 line 312). Refuted if below the estimate by more than 3 or above by more
  than 30.
- P9 (scaling of the signal with amplitude). Between sigma1 = 0.0562 and 0.1124, the
  emitted energy at equal number of collapsed halos scales as sigma1^(7/2) within a
  factor 2 (single-patch law, `../baseline/BASELINE.md` section 2, T6).

Predictions for the relativistic initial data (make_ic.py --gr, 128 cells): the constraint
solve converges (outer change of psi below 1e-9) for L = 4 and L = 16; max|psi_N| grows as
L^2 at fixed nc (0.02 at L = 4, about 0.35 at L = 16 [JUDGEMENT, the potential of the
growing mode is (3/2) delta/k^2]).

Predictions for the card timing runs (relativistic, production configuration, release
card build): 128^3, one particle per cell: 4.5e6 zone-cycles per second within 30 per cent
(SCOPE.md section 9: 4.47e6 to 5.7e6 measured for the cosmo/ problems); 256^3, one particle
per cell: between 3e6 and 6e6 zone-cycles per second and below 60 GB of card memory.
Refuted outside these ranges.

## Entry 2 (06:38 PST): first fiducial run stopped, resubmitted cheaper

Run B-20261119-143348-728c0e5 (fiducial, step 1/64, Poisson solve to rounding) was stopped
by me after 32 cycles: 6 s per cycle on the loaded machine (load average 148 on 144
cores), 1.9 h projected for the 1152 steps. Resubmitted with the solver tolerance
`newton_mg_tol = 1e-6` (core measured positions within 3.4e-9 and an unchanged energy
error at a third of the V cycles, coord/INTERFACES/newtonian_mode.md section 5.8), the
step 1/32 (still below a tenth of the halo dynamical time 0.1 sqrt(a) [JUDGEMENT]) and
`newton_cfl = 0.25` as an additional limit inside halos. The predictions of entry 1 stand
unchanged for the new runs. The owner's processor allotment (16 cores, 13 busy with the
other helpers) and the two queued card jobs of B-emd-gw (Slurm 4635, 4637) limit this
package to processors and to a few cores at a time: no card job is submitted by me.

## Entry 3 (07:43 PST): runs finished so far; the per-halo quadrupole reworked

Finished: fiducial B-20261119-143828-0ef9b5b (577 cycles, 3396 s on one core), seed 2
B-20261119-143832-85cbe25 (3425 s), 32 cells B-20261119-145324-525e4fd (227 s). Running:
amplitude doubled B-20261119-145328-4b3663f, nc = 4 B-20261119-145715-b18561e.

The first analysis of the 32-cell run (B-20261119-153509-02a921f) gave a per-halo
quadrupole-formula energy (halos of the last snapshot tracked back) of Omega = 1.9e-4,
four orders above the box TT measure: an artefact. Cause, found by printing the particle
extent and Q(t) (not a registered run): the Lagrangian regions of the a = 100 halos span up
to half the box (the largest holds 6.6 per cent of the mass), so unwrapping about one
particle fails, and the constant anisotropy of a Lagrangian region in the Hubble flow
alone contributes -Qc(t0) a^(-5/2) to d^3Q/dT^3 (derived: for Q = a^2 Qc, a = s^2,
s = 1 + t/2, d^3Q/dT^3 = -Qc/s^5). The analysis now takes the halos of a = 20 (compact
regions), follows them to a = 30, unwraps about the periodic centre of mass, removes the
constant term (Q = a^2 (Qc(t) - Qc(t0))) and differentiates in conformal time with the
chain rule. The fiducial analysis started with the old code (B-20261119-153724-a6f1ab5)
was stopped and is resubmitted with the new one. A check of the new code on the 32-cell
outputs (not registered, scratch/B-emd-gw/tmp/analyze) matched the seven halos of a = 20
to maxima of the initial field within 0.02 to 0.16 (comoving) and gave energies 1.3 to
240 times the baseline of the matched maximum; the registered numbers follow.

## Entry 4 (07:57 PST): outcomes of P1-P9

Runs: Newtonian fid B-20261119-143828-0ef9b5b, seed 2 B-20261119-143832-85cbe25, 32 cells
B-20261119-145324-525e4fd, amplitude doubled B-20261119-145328-4b3663f (stopped by me at
a = 57, past the a = 50 that P4 and P9 need), nc = 4 B-20261119-145715-b18561e. Analyses:
A-fid B-20261119-154315-c55b30f (fid, seed2, n32; GW of fid at 64^3), A-amp2
B-20261119-154447-99fa502, A-nc4 B-20261119-155537-d49f8f1, comparison
B-20261119-155621-68170ca (`results/compare.json`, `figs/pop_compare.png`). Figures
`figs/pop_halos_fid.png`, `pop_density_fid.png`, `pop_gw_fid.png`, `pop_compare.png`
looked at (the a = 5 density panel shows a moire of the particle lattice against the
128-bin projection, cosmetic).

- P1 HOLDS (at the upper edge): first halo (>= 100 particles) at a = 9.0; 25 halos at
  a = 30.1 (predicted 6 to 25).
- P2 REFUTED as written, by one halo: 21 halos at a = 100 (predicted 3 to 20); the largest
  holds 0.4705 of 7.639, 6.2 per cent (predicted 2 to 25). The count plateaus at 18 to 28
  from a = 25 on: new halos keep forming while others merge; my mass-function argument
  (M_* ~ a^(3/2)) did not account for the continued formation of cut-scale halos.
- P3 HOLDS: seed 2 has 25 halos at a = 30 as seed 1 (identical count, by chance).
- P4 HOLDS except at one epoch: amp2 at a against fid at 2a: counts 1/1, 9/14 (ratio 1.56,
  outside the 1.5 predicted), 14/14, 25/25, 26/25, 21/22, 19/18, 23/23, 26/28, 21/21; the
  largest mass and the collapsed fraction agree to 1 to 4 per cent from a_fid = 20 on
  (`compare.json` P4). The Newtonian evolution depends on sigma1 a only, to the halo-count
  noise.
- P5 REFUTED as written: 11 of the 16 halos with >= 300 particles at a = 30 (69 per cent,
  predicted >= 70) have a 32-cell halo within one 32-cell spacing; the 5 without are the
  smallest (M = 0.009 to 0.020), below the 32-cell detection limit of 100 particles
  (M = 0.023) that I did not account for. Every 64-cell halo above that limit is matched,
  masses within -24 to +12 per cent.
- P6 HOLDS (at the edge): 35 halos at a = 30 with nc = 4 against 25 (ratio 1.4, predicted
  1.4 to 3). The BBKS ratio of the maxima is 1.95; mergers and the 100-particle limit
  (cut-scale halos of nc = 4 are half as massive) reduce it [JUDGEMENT].
- P7 HOLDS: Layzer-Irvine constant within 4.7e-4 to 8.4e-4 of max a|W| in all five runs.
- P8 SPLIT. The box measure (TT stress, junk and near field removed) against the baseline
  sum of design.json: 2.2, 10, 5 and 12 times above it at a = 10, 15, 20, 30 (inside the
  predicted window), then 206 and 775 times at a = 50 and 100 (outside: the baseline stops
  at each first crossing and decays as 1/a; the box keeps radiating after collapse:
  Omega_rad 1.2e-7 at a = 50, 3.0e-7 at a = 70, 2.3e-7 at a = 100). The per-halo
  quadrupole formula during formation (the ten largest halos of a = 20, followed to
  a = 30) is 3.4 to 2760 times the baseline energy of the matched maximum (median of the
  eight matched within 0.1: about 300); refuted for six of them. Sum over those halos
  Omega = 2.3e-7 at a = 30, 19 times the box measure at that time. [JUDGEMENT on the
  cause, not tested: at a >= 30 the halo dynamical wave number 9.4/sqrt(a) (design.json
  k_dyn) approaches the box fundamental 2 pi/L = 1.57; the box holds no mode at the
  frequency of most of the halo emission, which the isolated-source formula counts.]
- P9 HOLDS: at equal stage (amp2 at a against fid at 2a) the radiated box measure is 8.0
  to 18.7 times larger for a_fid = 10 to 100 (predicted 2^(7/2) = 11.3 within a factor
  2), the near field 6.1 to 11.1 times (predicted 8); `figs/pop_compare.png` middle panel:
  the rescaled curves lie on each other after a = 10. The sigma^(7/2) law of the emitted
  energy holds in the Newtonian box with the post-collapse emission included.
- Near field: Omega_qs = 1.17e-8 at the first snapshot (design formula: 1.18e-8, the
  (20/3) source at a = 1), 4.95e-7 at a = 20 (twice the linear 1.18e-8 a), then 3.6 to
  3.8e-7 to a = 100 (a third of the linear extrapolation).

## Entry 5 (07:58 PST): prediction P10 before the box-scaling analysis

The Newtonian problem is invariant under x -> lambda x, p -> lambda p, m -> lambda^3 m at
fixed t, so the fiducial run also stands for the boxes L = 8 (lambda = 2) and L = 2
(lambda = 1/2); `scripts/analyze.py --lscale` applies the scaling to the snapshots. Only
the GW wave equation (light speed, the box modes k = 2 pi n/L) breaks it.

- P10a (exact): the per-halo quadrupole sum scales by lambda^7 (2.3e-7 -> 3.0e-5 at
  lambda = 2) and the near field by lambda^6 (3.65e-7 -> 2.34e-5 at a = 100) to rounding.
- P10b: at lambda = 2 the radiated box measure grows by MORE than 2^7 = 128 at a >= 30
  (the halo wave number 9.4/sqrt(a) stays above the fundamental 0.785 to a = 143, so more
  of the emission lands on box modes), at most by 128 x 19 (the per-halo/box ratio at
  L = 4, a = 30). Refuted if the ratio is at or below 128 at a >= 30.
- P10c: at lambda = 1/2 (fundamental 3.14, above 9.4/sqrt(a) from a = 9) the radiated
  measure falls by more than 2^7 for a >= 15. Refuted if it falls by 128 or less.

Note (07:59 PST): the clock times in the headers of entries 1 to 5 were first written
wrong (estimated, not read); corrected to the commit times of each entry (`git log`).
The order of predictions and runs is unchanged and is the commit order.

## Entry 6 (08:06 PST): outcomes of P10 and I1

P10 (analyses A-fid-L8 B-20261119-155808-0942d44 and A-fid-L2 B-20261119-155838-4f1954f
against A-fid):
- P10a HOLDS: per-halo quadrupole sum 2.342e-7 (L = 4) -> 2.998e-5 (L = 8, ratio 128.0)
  and 1.830e-9 (L = 2, ratio 1/128); near field 3.651e-7 -> 2.337e-5 at a = 100, ratio 64.00
  at every a (printed digits).
- P10b REFUTED in part: the radiated measure grows by 221, 200, 137 at a = 30, 40, 50
  (more than 128, as predicted) but by 113 and 124 at a = 70 and 100 (less than 128); at
  a = 15 and 20 by 243 and 270. The box-fundamental argument accounts for the excess
  before a ~ 50 at most; the late emission scales like the quadrupole law. The per-halo
  sum is 11 times the box measure at a = 30 for L = 8 (19 for L = 4), so the gap between
  the isolated-source formula and the box is not mainly the box fundamental.
- P10c HOLDS: from L = 4 to L = 2 the radiated measure falls by 292, 275, 171, 177, 185,
  177, 166 at a = 15, 20, 30, 40, 50, 70, 100 (more than 128 everywhere).

I1 (relativistic initial data, run I-gr B-20261119-154528-9306cb1, stopped by me during
L = 16): L = 4 HOLDS (outer change 5.5e-10 < 1e-9, Hamiltonian residual 5.1e-11, momentum
4.3e-6, max|psi_N| 0.0221, 209 s); L = 8 REFUTED (18 outer iterations, the limit of
make_field.build, ended at a change of 1.8e-6 with contraction 0.81 per iteration;
Hamiltonian residual 1.1e-11, momentum 5.1e-5; max|psi_N| 0.0883 = 4.0 times L = 4, the L^2
scaling holds); L = 16 REFUTED (overflow in the conformal-factor powers of cosmo_id.py
lines 192-233 in the first outer iteration, NaN; stopped after 2 outer iterations, each
running its 60 inner iterations on NaN). The predicted |psi_N| ~ 0.35 at L = 16 is where
the tool fails.

DESIGN.md rewritten with these results: the recommendation moved from a scan in L to a
scan in amplitude at L = 8 (section 3), because the Newtonian problem depends on sigma1 a
only (P4) and the radiated box signal follows sigma^(7/2) (P9), while a smaller box loses
part of the radiation (P10b, P10c) and a larger one fails at the initial data (I1).

## Entry 7 (08:12 PST): reruns for the figures; state at the end of the package

The design rerun B-20261119-160611-3ef806d and the L = 8 analysis rerun
B-20261119-160632-e1a1d05 rewrote `results/design.json` and `results/analysis_fidL8.json`
byte for byte (git shows no change); only the figures changed (box ticks; data-driven
limits, the first L = 8 figure had cut the curves above 1e-5). Figures looked at.

Not done (also in README.md and DESIGN.md section 10): card timing at 128^3 and 256^3
(owner at its two card jobs), a full-GR run of this box, relativistic data at L = 8 with
more outer iterations or lower amplitudes, Newtonian runs at 128 and 256 cells.

## 2026-11-21 12:52 PST (lead of batch 5): first full-relativity run of the box; predictions

Written before either run. Aim (decision 0025 item 4): the first full-GR population run of
DESIGN.md section 8 ("scouting of the scan"), sigma1 = 0.028 at L = 8, nc = 3.2, seed 1,
128^3, one particle per cell, to a = 143. sigma1 = 0.028 first because the 64^3 data at
sigma1 = 0.056, L = 8 did not reach the outer tolerance (I1 above) and section 10 expects
0.028 to converge.

Step 1, initial data (processors, `scripts/run_gr_ic.sh 128 "8" "--nc 3.2 --sigma1 0.028
--seed 1 --ppc 1"`, one thread). Predictions: outer change of psi below 1e-9 within the 18
outer iterations of make_field.build; Hamiltonian residual below 1e-10; max|psi_N| about
0.044 (0.0883 of I1 at sigma1 = 0.056 times 1/2, linear in the amplitude; the 128^3 field
shares every mode below the cut with 64^3, so the mesh changes it little); wall time 30-90
min (209 s at 64^3, L = 4, times about 10 for 8x the cells, more outer iterations at L = 8)
[JUDGEMENT]. Refuted if the outer iteration stalls above 1e-7 or gives NaN; then the GR run
is not submitted and the amplitude is halved again.

Step 2, GR run (card, chain, release core-v0.6 executable, deck `inputs/pop_gr_run.athinput`,
submitted by the sequencer of `../cards/` once step 1 has converged and a card slot of the
owner is free). Predictions [JUDGEMENT]:
- G1. The run reaches a = 143 (t = 21.916) without a guard stop; card time 0.2-0.6 h (model
  0.18 card-h of DESIGN.md section 7 plus the dumps: 88 double-precision Z4c dumps of about
  0.35 GB and 22 particle snapshots).
- G2. Mean relative Hamiltonian violation (cstat Hr_mean) below 1e-2 to a = 30 and below 5e-2
  to a = 143 (one particle per cell; the pancake reached 0.0075 at its five dumps after
  crossing with one per cell, ledger row 59); refuted above 0.1 or if it grows without bound.
- G3. Halos: by the sigma1 a scaling (P4), the GR box at a = 2 a_N resembles the Newtonian
  L = 8 run at a_N (fidL8, analysis_fidL8.json): halo counts at a = 60 within the count noise
  of those at a_N = 30, the largest mass within 10 per cent. Relativistic corrections at
  Phi_vir ~ 0.03 are of that order or smaller.
- G4. The TT strain at the box modes is dominated by the near field until a ~ 100 (section
  6 at L = 8), and its rms grows at least as fast as a over 30 <= a <= 143.

Queued behind it (same entry, written before any run): the second amplitude of the scan,
sigma1 = 0.014 (initial data started by the sequencer when the first data are done; GR run
when they have converged). Predictions: data converge faster than at 0.028 (max|psi_N| about
0.022); the GR run behaves as G1-G2 with smaller violations; by the sigma1 a scaling its box
at a = 143 resembles the 0.028 box at a = 71.5 and the Newtonian fidL8 box at a_N = 36
(halo counts within the count noise); G4 with the strain smaller by roughly the square of the
amplitude ratio at equal stage [JUDGEMENT].

## 2026-11-22 17:48 PST (lead of batch 10a): outcome of step 1; why no GR run went to the cards

Outcome of step 1 (initial data, runs B-20261121-202946-ec4a156 for sigma1 = 0.028 and
B-20261121-211707-d795743 for sigma1 = 0.014; numbers from `gr_L8_n128/id.json` and
`make_ic.log` of each):
- sigma1 = 0.028: outer change of psi 3.25e-7 after the 18 outer iterations of
  make_field.build (contraction about 0.66 per iteration from outer 8 to 17, still falling,
  no floor); Hamiltonian residual 2.4e-11; momentum residual 5.6e-6; max|psi_N| 0.0440; wall
  2665 s. Prediction "outer change below 1e-9" REFUTED; "Hamiltonian residual below 1e-10"
  HOLDS; "max|psi_N| about 0.044" HOLDS; wall time within 30-90 min HOLDS. By the rule written
  before the run (change above 1e-7), its GR run was not submitted and the amplitude halved.
- sigma1 = 0.014: outer change 7.3e-8 (below the sequencer's 1e-7, above the 1e-9 I had
  expected), Hamiltonian residual 6.1e-12, momentum 6.7e-7, max|psi_N| 0.0220 (prediction
  "about 0.022" HOLDS; "converges faster" HOLDS: 7.3e-8 against 3.25e-7 after 18 iterations).

Why no card job of this owner since 2026-11-21 22:23 (found from `cards/queue.json`,
`cards/sequencer.py` and `scratch/B-emd-gw/sequencer/state.json`): the sequencer is alive
(pid 2548041) and was doing what the queue says. Entry `pop_s028_gr` needs
outer_last_change_of_psi < 1e-7 and never got it (3.25e-7); card entries are submitted in the
order of the file, so `pop_s014_gr`, whose data meet every condition, waits behind it for
ever; a blocked condition writes nothing to the log. Not the allotment (B had about 3.5 of the
6 card-hours asked left) and not the card queue (no job of B queued).

Correction (this session, before the queue edit): `pop_s014_gr` moves to the front, and a
re-solve of the sigma1 = 0.028 data with 36 outer iterations (`make_ic.py --outer 36`, new
option, same seed) goes behind it, with `pop_s028_gr` reading the re-solved data. The
0.028 data of the first run stay on disk unused.

Predictions for the re-solve, written before it runs [JUDGEMENT]:
- R1. Outer iterations 0-17 print the same digits as the first run (one thread, same input).
- R2. The change falls below 1e-7 by outer 21 and to between 1e-11 and 1e-8 at outer 35
  (contraction 0.6-0.8); Hamiltonian residual below 1e-10 at every outer iteration.
- R3. Wall time 60-100 min on one thread.
Refuted if R1 differs (the solve is not repeatable), if the change stalls above 1e-7 (a floor:
then the sequencer leaves `pop_s028_gr` unsubmitted and the scan continues at 0.014 and
0.007), or on NaN.
The GR-run predictions G1-G4 of the entry of 2026-11-21 12:52 stand for both amplitudes, and
for 0.014 the companion paragraph under them; card time 0.2-0.6 h each (unchanged step count:
same mesh and cfl_number = 0.25, zero shift, no lapse_leak, decisions 0025 item 3, 0027 item 2).

## 2026-11-24 05:15 PST (lead of batch 11): outcomes known before any analysis; predictions for it

Runs read (closed by the sequencer, which then found its queue empty and exited on 2026-11-23
06:55): pop_s014_gr = B-20261123-014847-f295ab4 (Slurm 4921, one segment, 11:12, DONE at
t = 21.916, a = 143.0, cycle 1421); pop_s028_ic2 = B-20261123-014850-7b7d986 (processors);
pop_s028_gr = B-20261123-035002-bcc82bd (Slurm 4941 preempted after 3:10 and resubmitted by the
chain as 4961, which restarted from rst t = 4 and stopped after 2:57 with exit status 3).

Outcomes read from logs and history files (no analysis code yet):
- Re-solve R1 HOLDS (outer iterations 0-17 print the same digits as the first run: `diff` of
  the 18 lines empty). R2 HOLDS: change 7.03e-8 at outer 21; the solve reached its 1e-9
  tolerance at outer 33 (9.1e-10) and stopped there; Hamiltonian residual at most 5.2e-11.
  R3 HOLDS: 4005 s (67 min). max|psi_N| 0.0440 as before.
- G1 for sigma1 = 0.014 HOLDS for the end point (a = 143 without a guard stop); its cost
  prediction 0.2-0.6 card-h FAILS on the low side (0.19 card-h by Slurm accounting).
- G1 for sigma1 = 0.028 FAILS: the guard stopped the run at t = 9.086 (a = 30.7, cycle 599):
  11 non-finite values in one cell (MeshBlock 5, cell (63, 0, 19), position (7.969, 0.031,
  5.219), next to the periodic faces x = 8 and y = 0), with chi = -20.4 and alpha = -230 there,
  6036 particles excised (lapse and horizon excision are off in the deck: alpha_exc = -1,
  ah_exc_factor = -1). `pop.cstat.hst`: K_max turned positive at a = 24.9 and rose to +0.198 at
  a = 30.1; alpha_min fell from 18.5 (a = 22.5) to 14.0 (a = 30.1) while alpha_max = a;
  Hr_max reached 1.6 at a = 19 and stays at 1.7. In the 0.014 run K_max stays negative to the end
  (-9.2e-4 at a = 140.7), and alpha_min/alpha_max is 0.80 at a = 61.8, the same stage by the
  sigma1 a scaling. No cause is named here.
- G2 for 0.014: Hr_mean 1.6e-4 at a = 28.8 (below 1e-2) and 2.85e-2 at a = 140.7 (below 5e-2):
  HOLDS, growing monotonically (1.2e-4 at a = 26, 2.0e-3 at a = 51, 1.8e-2 at a = 97) but slower
  at the end. For 0.028 Hr_mean 4.75e-3 at a = 30.1: the first half HOLDS. Not predicted, on
  record: the mean relative momentum violation Mr_mean grows to 0.20 at a = 143 (0.014) and
  0.053 at a = 30 (0.028).
- The history files of the 0.028 run hold the rows of the preempted segment twice (restart at
  t = 4): any reader keeps the last row of each time.
- Seen during a timing test of the reader (t = 10, a = 36, 0.014): flat TT strain of the
  conformal metric, rms over the box 1.81e-4 raw, gauge piece G_tot 2.5e-5, corrected 1.81e-4.

Predictions for the analysis `scripts/analyze_gr.py` (written before it runs) [JUDGEMENT]:
- A1 (design, near field). The near-field energy of the metric's TT strain,
  Omega_qs = (a/(32 pi rho_c)) sum_k k^2 |h^TT_k|^2 (the measure of analyze.py applied to the
  metric), follows the design's linear value scaled to this box, 1.18e-8 a x 2^6 x
  (0.014/0.0562)^4 = 2.9e-9 a, within a factor 1.5 for 5 <= a <= 40 (junk below 10 per cent of it
  after a = 5, DESIGN.md 5(d)), on the corrected and the raw strain alike. Refuted outside.
- A2 (near-field dominance, G4 made quantitative). Mode by mode over |k| <= 8 k_f, the metric's
  corrected TT strain and the weak-field quasi-static strain S^TT/k^2 computed from the GR run's
  own particles (S = 16 pi rho_c v v/a + 4 dPhi_N dPhi_N, analyze.py) correlate with
  coefficient above 0.9 for 5 <= a <= 100, and their rms agree within 30 per cent. Refuted if
  the coefficient falls below 0.7 before a = 100.
- A3 (G4 growth). The rms of the corrected TT strain grows at least as fast as a^1/2 (the
  strain itself, h ~ Phi^2 is constant in linear theory, rising once halos form) and
  Omega_qs at least as fast as a over 30 <= a <= 143. [G4's "rms grows at least as fast as a"
  read as the energy measure, which is what DESIGN.md section 6 tabulates.]
- H1 (halos, G3). With a common mass limit (100 particles of the Newtonian fidL8 run = 800 of
  this run), the count of FoF halos at a matches fidL8 at a_N = a x 0.014/0.0562 within
  2 sqrt(N) + 2 for a = 49, 64, 81, 100, 121, and the largest mass within 25 per cent
  (resolution: 32 against 64 cells gave -24 to +12 per cent, P5); the five largest fidL8
  halos at a_N = 30 have a GR counterpart within 0.25 (two fidL8 spacings) at a = 121.
- H2. The first FoF group of 100 or more particles of this run appears at 25 <= a <= 45
  (first halo at a = 36 by the scaling with a mass limit eight times higher; here earlier).
- Z (the 0.028 stop, a diagnosis from the run's own dumps, no cause named): the NaN cell lies
  within 0.5 of the densest particle concentration of the last snapshot (a halo at the
  corner of the box), and the largest K of the last dumps sits there. Refuted if the stop
  occurs away from every halo (then a boundary or block-face defect becomes the first
  candidate to test).

## 2026-11-24 05:48 PST (lead of batch 11): Newtonian reference at the same resolution; predictions

The comparison of H1 maps a 128^3 GR box onto the 64^3 Newtonian fidL8 box by two scalings
(box and amplitude); a reference with the GR runs' own Newtonian particles removes both. Card
batch `inputs/batch_newton128.list`: deck `inputs/pop_newton128.athinput` (release core-v0.6 card
build, Fourier Poisson solver, spectral symbol, step 1/64, snapshots every 1/16), particles
`particles_newton.nrp` of the GR initial-data runs (same delta0 and modes as the GR runs),
sigma1 = 0.014 and 0.028, L = 8, 128^3, one per cell, to a = 143. Analysis afterwards with
`analyze.py` (halos, box GW measure at ng = 64) and a halo-by-halo comparison with the GR runs.

Predictions [JUDGEMENT], written before the job is queued:
- N1. Both cases reach t = 21.916 with exit 0; the job uses below 0.5 card-h (about 1400 Fourier
  steps of 0.05-0.1 s with 2.1e6 particles, newtonian_mode.md 7.11, plus 351 snapshots of 126 MB).
- N2 (GR against Newton, same particles and mesh, sigma1 = 0.014). FoF halo counts (>= 100
  particles) at a = 49, 64, 81, 100, 121 equal within 2 sqrt(N) + 2; the ten largest Newtonian
  halos at a = 121 have a GR halo within 0.1 (1.6 cells), with |M_GR/M_N - 1| below 5 per cent
  in the median (relativistic corrections of order Phi ~ 0.01 at this amplitude, plus the
  different force: Z4c fourth-order differences against the spectral Poisson solve). Refuted if
  the median exceeds 10 per cent or a count differs by more than the band.
- N3 (amplitude scaling at 128^3). Newtonian 0.028 at a against Newtonian 0.014 at 2a: halo
  counts within 2 sqrt(N) + 2, largest mass within 5 per cent, for a = 25 to 71.
- N4 (signal). The quasi-static measure Omega_qs of the Newtonian particles equals that of the GR
  particles (analyze_gr.py) within 10 per cent at every common snapshot; the radiated box measure
  of the Newtonian 0.014 run at a = 120 equals the fidL8 value at a_N = 30 times 4.014^(-7/2)
  within a factor 2 (P9's sigma^(7/2) at equal stage; 64^3 against 128^3 particles).

## 2026-11-24 05:58 PST (lead of batch 11): outcomes of the full-GR analysis; the 0.028 stop

Analysis run B-20261124-131918-e71996f (`analyze_gr.py`, both GR runs; JSON complete, figure step
failed on a keyword clash) and its figure/summary run B-20261124-133150-e9ef701 (`--from-json`).
The first attempt B-20261124-130512-d39dae4 failed on the 0.028 run's last dump (written at the
guard stop, its blocks do not tile the box); now skipped. Figures `figs/pop_gr_constraints.png`,
`pop_gr_halos.png`, `pop_gr_gw.png`, `pop_gr_stop.png` looked at; numbers `results/analysis_gr.json`.
[VERIFIED by these runs]

sigma1 = 0.014 (to a = 143):
- A1 HOLDS for 5 <= a <= 30, FAILS from a = 36: Omega_qs of the gauge-corrected metric strain over
  the design's 2.9e-9 a is 1.00 (a = 4.0), 1.09, 1.13, 1.12, 1.11, 1.13 (a = 20.3), 1.21 (25.0),
  1.37 (30.3), then 1.68 (36.1; raw 2.0) and 3.3 (42.3). The departure starts when the first halo
  forms (H2). The design's linear near-field estimate is confirmed in full GR to 9-13 per cent for
  6 <= a <= 20.
- A2 FAILS in part: the corrected strain and the particles' S^TT/k^2 over |k| <= 8 k_f correlate
  at 0.961 (a = 6.3) to 0.998 (a = 25-42), 0.978 (64), 0.946 (72), then 0.899 (81), 0.818 (90),
  0.707 (100); rms ratio (metric/particles) 0.63 (a = 6.3), 0.77 (9.0), 0.83-0.90 (12-42),
  0.95-1.19 (49-100). Above 0.9 only to a = 72 (predicted to 100), and the rms is outside 30 per
  cent at a = 6.3 (the strain is still building up from zero, conformally flat start). Its stated
  refutation (below 0.7 before a = 100) is not reached: 0.707 at a = 100.1.
- A3: Omega_qs grows by 2640 from a = 30.3 to 132.3 (a by 4.4): HOLDS. The rms of the corrected
  strain grows by 1.97 (a^(1/2) would give 2.09): FAILS, narrowly. G4 read as the strain rms: fails;
  as the energy: holds; "near field dominates until a ~ 100": holds to a ~ 80 by the correlation.
- Not predicted, on record: after the halos form the corrected metric energy leaves the particles'
  near field far behind (Omega 3.2e-4 against 5.7e-7 at a = 132), while the strain over
  |k| <= 8 k_f stays within 1.4 of it: the excess sits at high k. The spatial-gauge piece G_tot
  becomes as large as the raw strain (rms 1.21e-3 against 1.09e-3 at a = 132). Whether the high-k
  excess is radiation, a gauge remainder or mesh-scale error (Mr_mean reaches 0.20) is not
  established [TO VERIFY]; no radiated-energy number of the GR box is claimed.
- H1 HOLDS: halos above 100 fidL8 particle masses, GR (a) against fidL8 (a_N): 3/3 (49.1/12.5),
  11/14 (64.1/15.0; stage 6 per cent apart), 16/14 (81.1/20.0), 24/25 (100.1/25.2), 29/25
  (121.1/30.1), all inside 2 sqrt(N) + 2; largest mass +2.8, +13, -5.4, -7.1, -5.6 per cent; the
  five largest fidL8 halos at a_N = 30.1 have GR counterparts at 0.012-0.071 with masses 0.94-1.05
  of theirs.
- H2 HOLDS: no group of 100 particles at a = 30.3, one (M = 0.074) at a = 36.1.
- G2 (Hr_mean 1.6e-4 at a = 29, 2.85e-2 at a = 141) and G3 (counts inside the band at stages
  25-33) hold, as recorded in the 05:15 entry and in H1.
- Companion paragraph: corrected strain rms of 0.028 at a over 0.014 at about 2a: 4.1 (a = 9.0),
  4.2 (12.3), 3.8 (25.0): the square of the amplitude ratio at equal stage HOLDS.

sigma1 = 0.028 (stopped at a = 30.7):
- A1-type check: corrected Omega_qs over its design value (2.9e-9 a x 16) 1.03 (a = 4.0), 1.14,
  1.21, 1.25, 1.36 (16.0), 1.89 (20.3). At equal stage it departs earlier than 0.014 (1.37 at a = 30
  is stage 7.6; 0.028 reaches 1.36 at stage 4.0).
- Halos at a = 30.3 (stage 15.1): 6 against fidL8's 14 at 15.0 (inside the band), largest mass
  0.6565 against 0.6558.
- Z HOLDS: the stop cell lies 0.088 from the densest cloud-in-cell cell of the box at t = 9.0
  (rho/rho_bar = 1583 at 128^3) and next to the largest K of the last good dump (K = 0.265 at
  (0.031, 0.094, 5.281), across the face x = 8|0). K_max of the box: 0.0027 (t = 8.0), 0.012,
  0.025, 0.057, 0.265 (t = 9.0); the smallest lapse within two cells of the stop cell fell from
  18.5 (t = 7.5) to 13.5 (t = 9.0) while the box mean is about a = 30. In the 0.014 run at the same
  stage (a = 50-62) K stays negative everywhere and (K - K_bar)/|K_bar| stays below 0.4.
  [BACKGROUND] the cosmology extension's large-amplitude run (delta = 0.05) failed in the same way
  at a = 17.2 (`cosmo/TESTLOG.md` lines 1844-1852: non-finite metric determinant around the
  overdensity), and in conformal-time slicing a homogeneous collapsing region reaches its crunch
  in finite coordinate time [JUDGEMENT, arithmetic: alpha = a_local, dt = dtau/a_local, a_local ~
  (tau_c - tau)^(2/3) makes the integral finite]. No cause is named.

What would tell the candidates apart, and what is queued (card list `inputs/batch_stop028.list`,
four restarts from the run's restart file at t = 8 to t = 10, the release v0.6 card executable):
the stop is a property of the continuum slice in the collapsing core (then a smaller step does
not move it), of the time step (the 0.014 run has sqrt(2) more steps per halo dynamical time at
equal stage), or of the slicing condition (then a slicing that collapses the lapse faster where
K > 0 passes). Predictions [JUDGEMENT], written before the job is queued:
- X0 (same parameters): the stop recurs at t = 9.09 +- 0.05. Refuted if X0 passes t = 9.3 (then the
  stop depends on round-off, card runs with deposit are not byte-reproducible).
- X1 (cfl 0.125): stops within 0.1 of X0. Refuted if it passes t = 9.3 (then the step is implicated).
- X2 (Gamma-driver shift from t = 8): stops within 0.2 of X0 (the shift does not change the slicing).
  Refuted if it passes t = 9.5.
- X3 (f = 1, step by the light speed): passes t = 9.3 and reaches t = 10 (in a contracting region
  this slicing collapses the lapse with the volume); the background lapse grows as a^3 there, so
  the mean scale factor at t = 10 is about 46 rather than 36 [arithmetic]. Refuted if it stops
  before t = 9.3.
- Card time below 0.3 h for the four (130 to 400 steps each at 0.47 s).

## 2026-11-24 06:10 PST (lead of batch 11): mesh and particle legs of the GR box; predictions

The 0.014 box is the first population run in full GR; G2 item C2 asks for convergence in mesh and
particle number of what the track uses, and the late-time growth of the metric's high-k TT energy
and of the constraint means (05:58 entry) needs a run in which a numerical origin could show.
Queued through `../cards/queue.json` (sequencer): initial data at 128^3 with 8 particles per cell
(`--ppc 2`) and at 256^3 with one per cell (both `--outer 36`, same seed and modes), then their GR
chains with the release v0.6 card executable, deck `inputs/pop_gr_run.athinput` (cfl 0.25, zero
shift, no lapse_leak), the 256^3 chain with Z4c dumps every 0.5. Then the analysis with
`analyze_gr.py` against the 128^3, one-per-cell run B-20261123-014847-f295ab4 (base). Also queued:
`analyze.py` on the Newtonian reference when its card job ends (N1-N4 of the 05:48 entry).

Predictions [JUDGEMENT], written before anything is queued:
- I3. Both initial-data solves reach an outer change below 1e-7 with a Hamiltonian residual below
  1e-9 (the 128^3 solve reached 7.3e-8 in 18 outer iterations); the 256^3 solve takes 3 to 8 hours
  on one thread.
- M1 (256^3). The run reaches a = 143 without a guard stop. Refuted by a stop; then it is compared
  with the 0.028 stop (same halo, stage, K_max history).
- M2. Halo counts above 100 masses of the 128^3 particles (800 of the 256^3 particles) equal the
  base's within 2 sqrt(N) + 2 at a = 64-132, the largest mass within 10 per cent.
- M3. The corrected TT strain over |k| <= 8 k_f stays within 5 per cent of the base's rms to
  a = 50 and within 20 per cent to a = 132; the high-k excess of Omega_qs after a = 50 changes by
  more than a factor 2 with the mesh (a mesh-scale numerical origin). Refuted for the second part
  if Omega_qs at a = 132 agrees with the base within 30 per cent.
- M4. Hr_mean at a = 141 is at least two times smaller than the base's 2.85e-2.
- Q1 (8 per cell). The run reaches a = 143; Mr_mean at a = 141 is at least two times smaller than
  the base's 0.20 (particle noise feeds the momentum constraint) and the high-k excess of
  Omega_qs after a = 50 is at least two times smaller. Refuted if either ratio is below 2.
- Q2. Halo counts and largest masses as in M2, the masses within 5 per cent.
- Card time: 8 per cell 0.3-0.8 card-h; 256^3 2.5-4 card-h (DESIGN.md section 7: 2.9 by the
  rate model).

## 2026-11-24 06:25 PST (lead of batch 11): shell spectra of the GR box's TT energy; prediction

`scripts/fig_gr_spectra.py` plots the per-shell Omega_qs of the corrected metric strain and of the
particles' S^TT/k^2 (both already in `results/analysis_gr.json`) at a = 9, 25, 49, 81, 121.
Prediction [JUDGEMENT]: at a >= 81 the excess (ratio metric/particles above 3) begins above
|k| = 16 k_f, and more than half of the corrected Omega_qs sits above shell 16 (the mesh-scale
half of the spectrum, Nyquist at 64 k_f). Refuted if the ratio exceeds 3 at |k| <= 8 k_f, or if
less than half of Omega sits above shell 16 at a = 121.

Outcome (run B-20261124-134953-18618df, `figs/pop_gr_spectra.png` looked at) [VERIFIED by it]:
- REFUTED in its first part: at a = 81 and 121 the per-shell ratio metric/particles passes 3 at
  |k| = 5 and 4 k_f (12 at a = 49), not above 16; it rises to about 1e3 near 30-40 k_f. HOLDS in
  its second part: 82 and 87 per cent of the corrected Omega_qs lie above shell 16 at a = 81 and
  121 (60 per cent at a = 49, none at a <= 25).
- At a = 9 and 25 the metric follows the particles to |k| = 10-30 k_f; above that the particles'
  spectrum flattens (shot noise of one particle per cell in the cloud-in-cell estimate) while the
  metric falls by orders of magnitude: the early rms ratio 0.63 (A2) is the particles' noise, not
  the metric.
- [JUDGEMENT, not tested] the excess after halo formation, 1e3-1e4 times any Newtonian box
  measure scaled to this amplitude, is more likely the coordinates of the zero-shift slice
  following the normal observers into the halos (a gauge effect beyond the second-order G_tot)
  than radiation. A run in which it could fail: the same box with a Gamma-driver shift (queued
  below).

## 2026-11-24 06:30 PST (lead of batch 11): gauge leg of the GR box; prediction

`pop_s014_gr_gd` (sequencer, card chain, release v0.6): the 0.014 box from the same initial data
to a = 143 with the Gamma-driver shift of first_source's second-gauge run (shift_Gamma 0.75,
shift_eta 1, shift and lapse advection 1; cfl 0.25 <= 0.6, decision 0027 item 2), same slicing.
It is also the gauge leg of G2 item C2 for the population box. Predictions [JUDGEMENT]:
- GD1: reaches a = 143 without a guard stop; card time 0.2-0.5 h.
- GD2: halo counts and largest masses as in the zero-shift run (counts within 2 sqrt(N) + 2, the
  largest mass within 5 per cent at a = 64-132): the shift changes coordinates, not physics.
- GD3: the corrected TT strain over |k| <= 8 k_f within 20 per cent of the zero-shift run's to
  a = 100; above 16 k_f the corrected Omega_qs at a = 121 at least ten times smaller than the
  zero-shift run's 2.3e-4 (the excess is coordinate motion). Refuted if it agrees within a factor
  3 there (then the excess is not a spatial-gauge effect: mesh or physics, for the legs to decide).

Figures redrawn (06:55): `pop_gr_halos`, `pop_gr_stop` with shorter labels and wider spacing from
the same JSON (run B-20261124-135404-ca06d42; looked at, labels no longer cut). The mosaic with the
full colour range of K (B-20261124-135412-ab31dae) washes the plane out, so the package keeps the
first drawing (B-20261124-133709-85c4be7, 99.5 per cent range, saturated in the core) and the
script returns to that range.

## 2026-11-24 09:29 PST (resumed lead session, batch 11b): Newtonian reference moved to processors; prediction

The cards are held by another user's priority job until about the morning of 2026-11-25
(decision 0032 item 2), so card job 5167 (B-20261124-131438-5d7e049) would wait about a day. The
Newtonian reference needs no card: the release core-v0.6 processor build
(`.work/build_cpu_v06/src/athena`, one thread; the Fourier solver is not tested with the threaded
build, READY of core_nrpic_v06) runs the same deck `inputs/pop_newton128.athinput` with the same
particle files, one registered local run per amplitude (`newton_s014`, `newton_s028`), one core
each. When both have started cleanly, card job 5167 is stopped and the sequencer's analysis entry
points at the two processor runs. Nothing else changes; N2-N4 (05:48 entry) stand as written.

Prediction [JUDGEMENT], before the runs: N1p. Both reach t = 21.916 (a = 143) with exit 0; each
takes 0.5 to 3 hours on one core (about 1400 steps; a 128^3 Fourier solve and 2.1e6 particles
per step at 1-6 s) plus 351 snapshots of 126 MB. Refuted by a non-zero exit or more than 5 hours.

09:37 (same session): both processor runs started cleanly (2097152 particles read, snapshots
00000-00002 written). Measured rate: one snapshot (four steps) every 132 s, 33 s per step on one
core, so about 13 h per run for 1400 steps: the time part of N1p ("0.5 to 3 hours", refuted above
5 hours) will FAIL; the cause of the slow step (the Fourier solve on one core of the -O2 -g
reference build, or the particles) is not tested. Kept anyway: the cards are held until about the
morning of 2026-11-25 and the result arrives before that. Card job 5167 was cancelled before it
started (`nrpic-run stop`, then `finish`, which records it as failed with exit 1: it never ran);
its slot goes to the gauge leg pop_s014_gr_gd through the sequencer.

## 2026-11-25 04:00 PST (lead of batch 17): outcomes of X0-X3 and GD1; predictions for two continuations

Queue entries q0004 (gauge leg, run B-20261124-210431-6bf48af, Slurm 5208), q0005 (X0-X3,
B-20261124-210432-6c4d005, Slurm 5209) and q0006 (particle leg, B-20261124-223926-33194d9, Slurm
5222, 5231, 5238) ended overnight. `nrpic-run finish` of the three was started before any analysis;
the hashing of 45-62 GB per run takes longer than this session, so the analyses below were started
while it ran (they only read the run directories). [VERIFIED by the runs named]

X0-X3 (analysis run B-20261125-115619-ad8b3f4, `scripts/analyze_stop028.py`, figure
`figs/pop_stop028.png`, looked at):
- X0 HOLDS: the guard stop recurs at t = 9.08646 (cycle 599), the base run's time and cycle to
  every printed digit; K_max, chi_min, Hr_mean of X0 equal the base's at every history row
  (K_max 0.1984 at t = 8.977). The restart repeats the run here, although card runs with deposit
  are not promised to repeat.
- X1 HOLDS: half the step stops at t = 9.07865 (cycle 667), 0.008 before X0; K_max 0.227 at
  t = 8.993. The step is not what stops the run.
- X2 REFUTED (predicted: stops within 0.2 of X0, refuted if it passes 9.5): with the Gamma-driver
  shift (0.75, eta 1, advection 1) from t = 8 the run reaches t = 10 (a = 36) with exit 0; the
  largest K of the box turns negative within 0.25 of the restart (-0.011 at t = 8.48) and stays
  negative (-0.0032 at t = 9.98) where the zero-shift run climbed to +0.2; the smallest lapse rises
  (22.1 at t = 9.98) where it fell to 14. The price: Hr_mean 1.0e-2 at t = 8.98 against 4.7e-3 of
  X0 at the same time, 2.1e-2 at t = 9.98, Mr_mean 0.21. With a run in which it could have failed:
  the zero shift is implicated in the stop of the 0.028 core at t = 9.09 (its coordinates follow
  the collapse); whether the shifted run lasts to a = 143 is not known.
- X3 NOT RUN (exit 1 at start): `Parameter 'dt_lightspeed' in block 'z4c' on command line not
  found`: a restart accepts on the command line only parameters its stored input has, and the base
  deck had no `dt_lightspeed`. A setup error of this lead (batch 11), on record. Not retried: the
  slicing leg needs a fresh start with `dt_lightspeed` in the deck, and X2 already separates the
  candidates the restarts were for.
- Card time of the batch: 13:45:41-13:48:31 PST, 0.05 card-h (predicted below 0.3: holds).

GD1 (gauge leg) HOLDS in its first part: t = 21.916 (a = 143) at cycle 1421, exit 0, no guard file
(chain events of the run; `chain/seg001.job5208.a1.log`). Its time part FAILS narrowly: one segment
of 11.1 min (13:45:41-13:56:47), 0.185 card-h against the predicted 0.2-0.5.

Particle leg (q0006): cut, not finished. Two segments, each ended by SIGTERM (preemption at
15:42 and 17:08 PST); the chain script of release v0.6 counted both against MAX_SEGMENTS = 2 and
ended the chain FAILED when job 5238 started at 20:16. Last history row t = 17.477 (a = 94.8,
cycle 1136); newest restart rst/pop.00008.rst (t = 16.0, with .prt). Q1 (judged at a = 141)
cannot be judged from this run; Q2 and the part of Q1 at a <= 95 are judged from analysis
B-20261125-115657-91b61ec below.

Two continuations, both card batches restarting a closed run's restart file into a new run
directory (release v0.6 card executable, the runs' own; `dt_gauge` cannot be added at a restart
of a v0.6 file for the reason X3 shows; the step stays 0.25 cells, below the bounds of decisions
0027 and 0035). Predictions [JUDGEMENT], written before they are queued:
- P8C (`inputs/batch_p8cont.list`, rst/pop.00008.rst of B-20261124-223926-33194d9 to
  t = 21.916). P8C1: exit 0 at t = 21.916 without a guard stop, below 0.4 card-h. Refuted by a
  stop or a non-zero exit. P8C2: the history rows at t = 16.0-17.48 equal the cut run's (Hr_mean
  and K_max within 1e-6 relative; X0 repeated to every digit). Refuted above 1e-3. Q1 is judged
  with the union of both directories.
- S28GD (`inputs/batch_s028gd.list`, rst/pop.00004.rst of B-20261123-035002-bcc82bd, the X2
  gauge from t = 8 to t = 21.916). S1: reaches t = 21.916 without a guard stop and with Hr_mean
  below 0.2 at the end. Refuted by a stop or a larger Hr_mean (then the shifted gauge only delays
  the failure). S2: halo counts above the common mass limit at a (0.028) equal those of the
  0.014 gauge leg at the same stage (a' = 4a, 0.014 at a' = 64-143 against 0.028 at a = 16-36)
  within 2 sqrt(N) + 2, largest mass within 10 per cent. S3: raw TT strain rms of 0.028 at a over
  0.014 (gauge leg) at the same stage between 3 and 5.5 (square of the amplitude ratio, 4, as the
  zero-shift companion paragraph found 3.8-4.2). Card time below 0.3 h.

## 2026-11-25 04:10 PST (lead of batch 17): outcomes of GD2-GD3 (gauge leg)

Analysis B-20261125-115558-2ab4161 (`analyze_gr.py` on B-20261124-210431-6bf48af, closed) and the
comparison with the zero-shift base B-20261124-131918-e71996f, run B-20261125-120818-1dfae55
(`scripts/compare_legs.py`, figure `figs/pop_legs.png`, four panels looked at). [VERIFIED by them]
- GD2 HOLDS for the counts, FAILS for the masses: halo counts above the common mass limit agree
  within 2 sqrt(N) + 2 at every snapshot (11/11 at a = 64, 13/16 at 81, 25/24 at 100, 31/29 at
  121, 30/28 at 132), but the largest halo of the shifted run is 10-16 per cent heavier at
  a = 64-132 (ratios 1.13, 1.12, 1.16, 1.12, 1.12, 1.14, 1.13, 1.10), predicted within 5. Against
  the Newtonian fidL8 box at equal stage the shifted run's largest mass is +3.8 per cent (a = 100)
  and +6.6 (a = 121), the zero-shift run's -7.1 and -5.6: the two gauges bracket the Newtonian
  value. [JUDGEMENT, not tested] friends-of-friends links in coordinate distance, and the two
  spatial gauges place the particles of a collapsed halo differently; the count, which needs only
  the mass limit, does not see it.
- GD3 HOLDS in both parts. Corrected strain over |k| <= 8 k_f, shifted over zero-shift: 1.000 to
  a = 36, 0.984 (49), 0.950 (64), 0.905 (81), 0.865 (90), 0.803 (100), then 0.68 (121): within 20
  per cent to a = 100, just. Omega_qs above 16 k_f at a = 121: 2.08e-7 against 1.97e-4, 950 times
  smaller (predicted at least ten). The high-k excess of the zero-shift run after halo formation is
  therefore the zero-shift coordinates following the infall, not radiation and not mesh error: a
  run in which it could have failed (refuted had the shifted run kept it within a factor 3).
- Not predicted, on record: in the shifted gauge the spatial-gauge piece stays small (rms_G
  1.0e-6 against an rms strain 9.9e-5 at a = 132; zero-shift 1.2e-3 against 1.1e-3), the metric
  strain keeps its correlation with the particles' S^TT/k^2 over |k| <= 8 k_f above 0.93 to
  a = 132 (0.971 at a = 100, where the zero-shift run had 0.707) with an rms ratio 0.95-1.08 from
  a = 56 on, and the total corrected Omega_qs (5.4e-7 at a = 121) stays below the particles'
  quasi-static estimate (8.3e-7). Hr_mean is 4.8 times smaller than zero-shift at a = 141
  (5.98e-3 against 2.85e-2); Mr_mean is the same in both gauges (0.203): the momentum-constraint
  growth does not depend on the spatial gauge (Q1 and M4 test particle noise and mesh).
- Consequence for the track: the population's GW measure is read in the Gamma-driver gauge from
  now on; the zero-shift strain after a = 36 is a coordinate artefact at high k. A1-A3 (05:58
  entry) were judged on the zero-shift run: A2's late failure (correlation below 0.9 after a = 72)
  is a failure of that gauge (above 0.9 to a = 132 in the shifted run); A1's departure from the
  linear design value is not (shifted run: Omega_cor over the design 1.36 at a = 30, 1.56 at
  a = 36, 1.95 at a = 42; zero-shift 1.37, 1.68, 3.3): it is the growth of the halos, which the
  linear design does not hold. Not yet done: the same comparison with the GW measure of the
  Newtonian reference at the same particles (N4).

## 2026-11-25 04:20 PST (lead of batch 17): Q1-Q2 to a = 94.8 (particle leg, cut)

Analysis B-20261125-115657-91b61ec (`analyze_gr.py` on B-20261124-223926-33194d9, 8 per cell, to
t = 17.477) and the comparison of both legs with the base, B-20261125-121830-9ecb59c (figure
`figs/pop_legs.png`, now with the gauge and particle legs, looked at). [VERIFIED by them]
- Q1 (judged at a = 141 as written; this is its part up to a = 94.8). First part on course:
  Mr_mean 8 per cell over one per cell 0.43 (a = 25), 0.21 (49), 0.26 (81): the momentum
  constraint falls 2.3-4.7 times with eight times the particles, more than the square root of 8.
  Second part FAILS already: Omega_qs above 16 k_f is the base's to three digits after a = 36
  (2.035e-6 against 2.033e-6 at a = 56, 5.193e-5 against 5.192e-5 at a = 90; predicted at least two
  times smaller). The high-k excess does not depend on particle number, consistent with GD3 (it is
  the zero-shift coordinates). Hr_mean 1.5 times smaller (7.6e-3 against 1.17e-2 at a = 81).
- Q2 to a = 90: counts HOLD (9/11 at a = 64, 11/15, 14/16, 19/22 at a = 90, inside 2 sqrt(N) + 2);
  largest masses within 5 per cent FAIL at a = 64 (1.41: a merger counted at a different moment
  or linked differently; the linking length is b = 0.2 of the own mean spacing, half as long here)
  and hold at a = 72-90 (1.048, 1.014, 1.016).
- Not predicted: the metric strain of the eight-per-cell run equals the one-per-cell strain over
  |k| <= 8 k_f to 1e-3 at every dump to a = 90 (band ratios 1.000), and K_min, K_max of the box agree
  to 1e-7 relative early and 1e-2 at a = 81: at this mesh the metric is set by the mesh-deposited
  density, which one particle per cell with the PCS cloud already samples; particle number moves the
  constraints and the halo catalogue, not the strain.
- Q1 is judged in full when the continuation q0042 (P8C) has run; the leg is merged with the cut
  run's directory in the analysis (snapshots to t = 17 from the cut run, from t = 18 from the
  continuation).

## 2026-11-25 08:58 PST (lead of batch 21): N2-N4 against both gauges; predictions

The Newtonian analysis B-20261125-122434-060d53d (`analyze.py`, cases newton_s014, newton_s028 at
128^3 with the GR runs' own particles, GW box at ng = 64) ended 12:49Z with exit 0 and is closed
(`nrpic-run finish`, 8 files hashed). Its figures and `results/analysis_n128.json` were copied into
the package by the script; committed now. Next: `scripts/compare_newton.py` twice, once with the
zero-shift run's JSON (B-20261124-131918-e71996f/analysis_gr_s014.json), once with the
Gamma-driver leg's (B-20261125-115558-2ab4161/analysis_gr_gd.json). N2-N4 (05:48 entry of
2026-11-24) are judged as written, on each gauge separately.

Disclosure before the predictions: while checking the JSON layouts I saw the largest masses at
a = 132 (Newton 1.794, zero shift 1.743, Gamma driver 1.912) and the log's halo counts of the
Newtonian runs; nothing else of the comparison.

Added prediction [JUDGEMENT], before the runs:
- GN1 (which gauge is closer to Newton). The Gamma driver drives the conformal connection to zero,
  the transverse condition of the conformal metric, which is the spatial part of the Poisson
  gauge, in which particle positions are the Newtonian ones to first order; zero shift lets the
  metric take a longitudinal part, which displaces the coordinates of a collapsed halo. So the
  median |M_GR/M_N - 1| over the matched ten largest halos, averaged over a = 81-132, is smaller in
  the Gamma-driver leg than in the zero-shift leg. Refuted if it is larger (then the 10-16 per cent
  gauge spread, R23, is not ordered by this argument).
- GN2. N4's ratio Omega_qs(GR particles)/Omega_qs(Newton particles) is the same in both gauges to
  10 per cent (the particles' estimate depends on the gauge only through the positions); the two
  measures use different grids (the GR dumps' own mesh against ng = 64), so a departure of N4 that
  grows with a in both gauges alike is first read as the grid, not as relativity.

## 2026-11-25 09:00 PST (lead of batch 21): N2-N4 outcomes; a band test of N4 predicted

Comparisons B-20261125-165836-70b17b6 (zero shift) and B-20261125-165845-0621554 (Gamma driver),
`compare_newton.py`, numbers recomputed by the lead from their `compare_newton.json`. [VERIFIED by
these runs]
- N2 HOLDS in both gauges. Counts of halos >= 100 particles inside 2 sqrt(N) + 2 at every common
  catalogue a = 49-132 (zero shift 16/20, 44/46, 53/49, 75/88, 83/90, 93/90, 108/106, 104/101;
  Gamma driver 15/20, 47/46, 48/49, 73/88, 75/90, 92/90, 98/106, 108/101, GR/Newton). At a = 121
  all ten largest Newtonian halos have a GR halo within 0.1 in both gauges; median |M_GR/M_N - 1|
  2.5 per cent (zero shift) and 2.8 per cent (Gamma driver), predicted below 5. Earlier the median
  is larger (a = 49: 22 and 14 per cent with 5 of 10 matched; the catalogues differ by 1.6 per
  cent in a there, while the halos are forming).
- N3 HOLDS. Newtonian 0.028 at a against 0.014 at 2a, a = 25-60: counts 20/20, 27/28, 46/49,
  87/90, 94/106 inside the band; largest-mass ratio 0.962, 0.964, 0.981, 0.982, 0.996 (within 5
  per cent).
- N4 FAILS as written in both gauges. Omega_qs of the GR particles over that of the Newtonian
  particles is 11.7 at a = 2.3, 4.3 at 4.0, 1.94 at 9.0, 1.35 at 20, 1.17 at 36 (zero shift; the
  Gamma driver agrees to 2 per cent to a = 30), then 1.15-1.55 (zero shift) and 1.3-2.2 (Gamma
  driver) to a = 132; predicted within 10 per cent at every snapshot. Not predicted: the GR
  metric's corrected strain over the Newtonian particles' estimate is 1.01, 1.09, 1.11, 1.08,
  1.03, 0.99, 0.99, 1.00, 1.03 at a = 4-36 in both gauges (0.50 at a = 2.3), so the metric agrees
  with the Newtonian particles and the GR particles' own estimate is the outlier early on; after
  a = 42 the zero-shift metric departs by factors 1.8 to 860 (the coordinate effect of GD3), the
  Gamma-driver metric stays at 1.04-1.47.
- GN1 REFUTED. Mean over a = 81-132 of the median |M_GR/M_N - 1|: zero shift 2.9 per cent, Gamma
  driver 6.0 per cent; the largest halo is 1.6-5 per cent lighter than Newton's at a = 81-132
  with zero shift and 6.6-10 per cent heavier with the Gamma driver. With the same particles the
  zero-shift masses are the closer ones; the earlier statement that the gauges "bracket" the
  Newtonian mass (batch 17, against the fidL8 box with other particles) does not survive the
  same-particle reference. The Poisson-gauge argument does not order the spread. [JUDGEMENT, not
  tested] candidates: friends-of-friends links in coordinate distance, and the shifted
  coordinates of a collapsed halo are more compact; a mass by proper distance at the particles
  would test it.
- GN2: the N4 ratio is the same in both gauges to 2 per cent up to a = 30 and departs after
  (1.17 against 1.22 at a = 36, 1.55 against 2.19 at a = 132): HOLDS to a = 36, FAILS after.

Prediction [JUDGEMENT] for the band test `scripts/n4_band.py` (same two JSONs and the Newtonian
spectra at a = 9.8, 19.4, 39.1, 68.1, 97.5; GR spectra interpolated per shell in log a), before
the run: NB1. The early excess of N4 is the grid: the GR particles' estimate on the 128^3 dump
mesh holds shells 33-64 k_f that ng = 64 does not; restricted to |k| <= 32 k_f the ratio is
within 10 per cent of 1 at a = 9.8-39 in both gauges, and more than half of the GR estimate at
a = 9.8 lies above 32 k_f. Refuted if the ratio over |k| <= 32 k_f exceeds 1.3 at a = 9.8 (then
the two estimates differ in the source itself: normalisation, velocities or potential).

## 2026-11-25 09:02 PST (lead of batch 21): NB1 outcome

First band run B-20261125-170051-49ada01 compared unlike units (the Newtonian shell spectra of
`analyze.py` are a^4 rho_qs, not Omega); fixed in `n4_band.py` (divided by a rho_c), kept on record
as a defective analysis. Rerun B-20261125-170116-0b635a0, figure `fig_n4_band.png` in its run
directory looked at (left: shell spectra at a = 19.4 and 97.5; right: band ratios). [VERIFIED by
it]
- NB1 REFUTED. The GR particles' quasi-static measure holds nothing above 8 k_f before a = 40 (the
  band sums over |k| <= 8, 16, 32 and over all shells agree to 1e-3; fraction above 32 k_f 0.000 to
  a = 39), so the early N4 excess is not the grid. Over |k| <= 32 k_f the ratio GR/Newton is 3.38
  (a = 4.9), 1.85 (9.8), 1.37 (19.4), 1.16 (39.1) in the zero-shift gauge, the Gamma driver within
  1 per cent of it to a = 19 (predicted within 10 per cent of 1; refuted above 1.3 at a = 9.8).
  The left panel shows the two spectra with the same shape at a = 19.4, the GR one higher by a
  factor uniform in k: a time-dependent normalisation of one estimator, not a difference of
  physics, since the GR metric itself agrees with the Newtonian particles' estimate to 1-11 per
  cent at a = 4-36 (N4 entry above). After a = 60 the Gamma-driver ratio grows in the high shells
  (1.48 over |k| <= 32 at a = 68, 1.71 at 97.5) and the zero-shift one less (1.15, 1.23).
- [TO VERIFY] cause: one snapshot through both estimators (`hqs_particles` of `analyze_gr.py` and
  `TTBox.source` of `analyze.py`) on the same GR particle file at a = 5 and 20 decides between the
  velocity convention of the GR snapshot (u, W, factors of a) and the potential term. Until then
  the GR-particle Omega_qs of analyze_gr.py (A1-A3, GD3 "particles' estimate") is not used as a
  reference; the metric's corrected Omega_qs and the Newtonian particles' estimate are.

## 2026-11-25 09:03 PST (lead of batch 21): same particles through one estimator; prediction

`scripts/vel_check.py`: GR particle snapshots of B-20261123-014847-f295ab4 (pop.part.00001, 4, 7,
10: a = 2.3, 9.0, 20.3, 36) and the Newtonian snapshots of B-20261124-172958-fc4a2cf at the same t
(within 0.01), matched by tag: rms of the velocity v (GR u/(a W), Newton p/a) and their
correlation, the rms position difference in cells, and Omega_qs of both particle sets through the
SAME estimator (`analyze.TTBox`, ng = 64).

Prediction [JUDGEMENT], before the run: VC1. The particle data agree (rms velocities within 5 per
cent, correlation above 0.99, positions within 0.1 cell at a <= 20), and through one estimator the
two Omega_qs agree within 10 per cent at every epoch: the N4 excess is in the GR path
(`hqs_particles` on the 128^3 dump mesh). Refuted if the one-estimator ratio reproduces N4's
(about 11.7, 1.9, 1.35, 1.17): then the GR particles' velocities or positions differ from the
Newtonian ones, and the velocity ratio says which.

## 2026-11-25 09:05 PST (lead of batch 21): VC1 outcome; VC2 predicted

Run B-20261125-170321-cd30c0b (`vel_check.py`, 4 epochs). [VERIFIED by it]
- VC1 REFUTED in its second part. The particle data agree: rms velocity ratio GR/Newton 1.006,
  1.005, 1.006, 1.003 at a = 2.3, 9.0, 20.3, 36 (correlation above 0.9997, least-squares factor
  1.003-1.006), positions within 0.0016, 0.010, 0.031, 0.079 cells rms (largest 0.73 cells at
  a = 36), total masses equal to 4.4e-4. But through one estimator the GR set gives 11.6, 1.92,
  1.33, 1.14 times the Newtonian Omega_qs (N4's numbers), and the potential term alone 26.1, 2.70,
  1.55, 1.21 times: the excess is in the potential term, with positions that agree to 0.002 cells.
- VC2 [JUDGEMENT], before the run: the GR particles carry unequal masses (the initial data weight
  each particle by the local metric), the Newtonian ones equal masses; a mass weight constant in
  time adds a density term that does not grow, so its share of the potential term falls with a.
  With the GR positions and the Newtonian masses the ratio of the potential term is within 10 per
  cent of 1 at every epoch, and the relative spread of the GR masses is of the order of the
  density contrast at a = 2.3 (1e-3 to 1e-2) while the Newtonian masses are equal to round-off.
  Refuted if the ratio stays above 1.3 at a = 9 with the masses exchanged.

## 2026-11-25 09:07 PST (lead of batch 21): VC2 outcome; the cause of the N4 failure

Run B-20261125-170535-84c9ba5 (`vel_check.py` with the masses exchanged; figure
`fig_vel_check.png` in its run directory looked at: the right panel's y label is cut at the top, a
cosmetic defect). [VERIFIED by it]
- VC2 HOLDS in its main part: with the GR positions and the Newtonian masses the potential term of
  the GR set over the Newtonian one is 1.004, 0.988, 0.965, 0.906 and the full source 1.010, 1.000,
  0.989, 0.944 at a = 2.3, 9.0, 20.3, 36 (within 10 per cent; refuted above 1.3 at a = 9). Its side
  statements FAIL: the relative spread of the GR masses is 0.0283 (predicted 1e-3 to 1e-2) and of
  the Newtonian masses 2e-4 (predicted round-off; they come from the target density and the
  Jacobian, `make_ic.py` line 23).
- Cause of the N4 failure, named after a run in which it could have failed (VC2): the GR particle
  file carries the rest-mass weight of the initial data, m W psi^6 (1 + dN - 2 psiN)/(1 + dN)
  (`make_ic.py` line 133), a weight that is constant along each particle; `hqs_particles` of
  `analyze_gr.py` deposits it as if it were the Newtonian mass, which adds a density term of the
  size of the potential (2.8 per cent rms) that does not grow and dominates the lowest k early on.
  It is an error of that estimator, not of the run: the GR metric and the Newtonian particles agree
  (N4 entry above), and the GR particles move as the Newtonian ones do (VC1: velocities 0.3-0.6 per
  cent, positions 0.002-0.08 cells to a = 36).
- Consequences [JUDGEMENT]: every use of `Omega_qs_part`, `spec_qs` and `cmp_*_qs` of
  analyze_gr.py is biased high at early times (A1-A3 of 2026-11-24 05:58 and GD3's "particles'
  estimate" of 2026-11-25 04:10: the ratio "corrected 5.4e-7 against particles 8.3e-7 at a = 121"
  is not a reference until redone). The fix is one line (deposit m / (W psi^6 ...) or equal
  masses, as `vel_check.py` does); the rerun of analyze_gr.py over the two GR runs takes about an
  hour of processors and is the next session's (not done here; prediction first). N4 stays FAILED
  as written, on record, with this cause; after a = 36 the same-particle ratio with equal masses is
  not yet measured.

## 2026-11-25 09:24 PST (lead of batch 21): second part of N4

The radiated part of N4 (the Newtonian 0.014 run's radiated box measure at a = 120 against fidL8
at a_N = 30 times 4.014^(-7/2), within a factor 2; written 2026-11-24 05:48) was not yet judged.
Script `scripts/n4_rad.py` reads the two committed analyses. No new prediction: N4's own bound
applies; the side columns (rad1, switch-off) are reported without a bound.

Outcome (run B-20261125-172136-3e920ab, `n4_rad.json`). [VERIFIED by it] The radiated part of N4
FAILS: Omega_rad of the Newtonian 0.014 run at a = 120.3 is 6.10e-9 against 2.10e-8 predicted
from fidL8 (2.72e-6 at a_N = 30.07, times 4.014^(-7/2)), a ratio 0.29, outside the factor 2. The
measure with one boundary term removed gives 0.28; the switch-off measure (both terms kept)
gives 1.56, inside. [JUDGEMENT, not tested] the radiated measure subtracts the quasi-static
boundary terms, whose size depends on the snapshot cadence and on the particle number (eight
times more particles per mode volume here than in fidL8), so the sigma^(7/2) map between the two
boxes holds for the switch-off measure and not for the remainder; a run in which this could fail
is the fidL8 box re-analysed at the 128^3 cadence, or the 128^3 box at fidL8's. N4 is FAILED as
written in both parts; the GR question it was meant to serve (the GR metric against the
Newtonian particles) is answered by the metric ratio above (within 11 per cent to a = 36).

## 2026-11-25 18:35 PST (lead of batch 23): the three ended entries; what is judged and how

q0007 (mesh leg B-20261125-093500-242d3a3, seven chain segments, Slurm 5278-5326), q0042 (P8C,
B-20261125-221742-5100a22, job 5333) and q0044 (S28GD, B-20261126-011415-449c8ce, job 5342) have
ended. `nrpic-run finish` started on all three before any analysis (q0042, q0044 closed
completed; q0007 closed as failed, its hashing of 272 GB runs in the background).

Disclosure before the analyses (seen while locating outputs; nothing else read): the mesh leg
ended with a guard stop (`pop.guard.txt`: non-finite fields at t = 18.2109, cycle 2332, a = 102;
chain FAILED, athena exit 3); its history shows K_max of the box above zero from t = 17 (0.0015)
rising to 0.022 at t = 18.12, Hr_mean 0.0151 against the base's 0.0186 and Mr_mean 0.154 against
0.168 at t = 18 (one-line history print, not a registered analysis). Both batch continuations
end "Terminating on time limit" at t = 21.916 with exit 0 (P8C 13 min 25 s, S28GD 7 min 39 s).

Method change, decided before the runs (risk R25, VC2 of batch 21): `analyze_gr.py` gets
`--equal-mass` (every particle the mean mass in the halo finder's masses and in S^TT of the
particles), the dump time read from the file header (the 256^3 chain wrote dumps every 0.5 with
extra ones at segment ends, so index x 0.25 is wrong there), `--times`/`--halo-times` to restrict
the 256^3 analysis to the snapshot times, and DIR1+DIR2 for a run and its continuation (later
directory wins at equal t). Every halo number of this session is with equal masses, the base and
the gauge leg recounted the same way (halos only), so the comparisons do not mix weights.

How each prediction is judged (written before the analyses run):
- M1 as written: refuted by the stop (judged from the guard file and history; compared with the
  0.028 stop: K_max > 0, the zero shift, X2).
- M2 at the snapshots a = 64, 72, 81, 90, 100 (the run ends at a = 102; a = 121, 132 do not
  exist); M3 first part to a = 50 as written, second part at a = 81-100 instead of 132 (the
  written refutation at a = 132 cannot be reached); M4 at a = 141 cannot be judged: reported at
  equal a to 100 and marked not judgeable as written.
- P8C1 (exit 0 at t = 21.916, below 0.4 card-h, no guard), P8C2 (history rows t = 16.0-17.48 of
  the continuation against the cut run, relative 1e-6 holds, 1e-3 refutes).
- Q1 at a = 141 over both directories (Mr_mean from the history row t = 21.727; the high-k
  excess of the corrected strain above 16 k_f at every common gauge-corrected dump after a = 50).
- S1 as written. S2 and S3 say "at the same stage" and then write a' = 4a; the stage is sigma1 a
  (P4, analyze_gr.py), so the same stage of 0.028 at a is 0.014 at a' = 2a, as N3 and the
  zero-shift companion paragraph used. The parenthesis is an error of the batch-17 prediction.
  Judged at the same stage (a' = 2a, 0.028 at a = 32-72 against the 0.014 gauge leg at
  a' = 64-143), the bounds as written; the as-written pairing a' = 4a reported beside it.

## 2026-11-25 18:50 PST (lead of batch 23): the gauge at a second mesh; decision and predictions

Decision: a run is needed. The track reads the population's GW measure in the Gamma-driver gauge
since GD3 (04:10 entry); the only second mesh, the zero-shift 256^3 leg, stopped at a = 102 with
K_max of the box above zero before the stop (history, 18:35 entry), as the zero-shift 0.028 box
did at 128^3 (Z, X2). So neither the mesh convergence of the measure the track uses nor any mesh
convergence past a = 100 exists, and C2 (three-way convergence) and C11 (its figures) need the
Gamma-driver box at 256^3. One queue entry, priority 2: `pop_s014_gr256_gd`, the q0007 command
with the gauge-leg shift flags (shift_Gamma 0.75, shift_eta 1, shift and lapse advection 1), the
256^3 initial data B-20261124-135030-b54972f, dumps every 1.0 (at the snapshot times, where the
gauge-corrected strain is measured; halves the 120 GB of dumps of q0007), restart every 1.0
(about 10 min of card time), the release core-v0.7 card executable and chain (writes a restart
file on SIGTERM; a run without the signal writes the bytes of v0.6, CHANGELOG core-v0.7 item 1),
ceiling 6 card-h, no dt_gauge (the gauge leg had none; cfl 0.25 is below the printed bounds).

Predictions [JUDGEMENT], written before it is queued (GM = 256^3 Gamma driver, GD = the 128^3
gauge leg B-20261124-210431-6bf48af, analyses with --equal-mass):
- GM1. Reaches t = 21.916 (a = 143) without a guard stop; K_max of the box stays below zero after
  t = 9 as in GD. Refuted by a stop or by K_max > 0 after t = 9.
- GM2. Corrected TT strain over |k| <= 8 k_f within 5 per cent of GD's to a = 64 and within 20
  per cent to a = 132. Omega_cor (all shells) at a = 121 is 1.0 to 2.0 times GD's (finer halo
  cores add k^2-weighted power). Refuted if the band ratio leaves 0.8-1.2 before a = 100, or the
  Omega ratio leaves 0.8-3.
- GM3. Halo counts above the common mass limit within 2 sqrt(N) + 2 of GD's at a = 64-132, the
  largest mass within 10 per cent (FoF in the same gauge at both meshes).
- GM4. Hr_mean at a = 141 at least 1.5 times smaller than GD's 5.98e-3 (truncation error of the
  shifted gauge); Mr_mean within 20 per cent of GD's 0.203 (particle noise, Q1). Refuted if the
  Hr ratio is below 1.2.
- Card time 3.5-5 card-h (q0007: 2332 cycles in 3.2 card-h including the cut attempts; this run
  about 2840 cycles).

## 2026-11-25 18:30 PST (lead of batch 23): equal-mass catalogues of base and gauge leg; N2, GN1 redone, predicted

Correction of the two previous headers: "18:35" and "18:50" were not read from the clock; `date`
gave 18:22-18:25 PST when they were committed (52c2460e7, e6d4d20bc). The labels stay, because
the manifests of this session and queue entry q0060 cite them.

Run B-20261126-022407-87e8803 (closed) recounted the halos of the base and of the gauge leg with
equal masses at t = 12-21. Seen in its log (disclosure): the largest halo with equal masses is
1.250, 1.492, 1.660 (zero shift) and 1.399, 1.689, 1.824 (Gamma driver) at a = 100, 121, 132,
against 1.476, 1.774, 1.912 (Gamma driver) with the file's weights in B-20261125-115558-2ab4161:
the rest-mass weight made the largest halos about 5 per cent heavier. The Newtonian largest mass
at a = 132, 1.794, was seen in batch 21. N2 and GN1 of batch 21 were judged with the weighted GR
masses, so both are redone with `compare_newton.py` on the equal-mass catalogues (the GR JSON
without dumps; N4 is not touched). Predictions [JUDGEMENT], written after seeing the largest
masses above and before the medians:
- N2e. Counts as in batch 21 (inside 2 sqrt(N) + 2 at every common catalogue a = 49-132), the
  median |M_GR/M_N - 1| of the ten largest at a = 121 below 5 per cent in both gauges.
- GN1e (GN1 as written, with the masses the Newtonian run uses): the mean over a = 81-132 of the
  median |M_GR/M_N - 1| is smaller with the Gamma driver than with zero shift. Refuted if larger.
  Batch 21's refutation of GN1 stands on record as a judgement made with biased masses.

## 2026-11-25 18:51 PST (lead of batch 23): outcomes M1, M4, P8C1-2, Q1 (constraints), S1, N2e, GN1e

Runs: histories B-20261126-024849-87e72b7 (`fig_leg_histories.py`, figure `pop_leg_histories.png`
in its run directory, looked at: K_max, Hr_mean, Mr_mean against a for six legs; cosmetic: the
legend of the left panel lies over the early curves); equal-mass comparisons with the Newtonian
mode B-20261126-024936-1ee0a16 (zero shift) and B-20261126-024941-647553b (Gamma driver), figure
`fig_gr_newton.png` looked at (its third panel is empty: N4 needs dumps, not rerun). Card time
from sacct: q0007 seven jobs 193.9 min = 3.23 card-h; q0042 13 min 25 s = 0.22; q0044 7 min 39 s
= 0.13. [VERIFIED by these runs]
- M1 REFUTED: guard stop at t = 18.2109 (a = 102.1), non-finite fields in 10.4 million values,
  2.25 million of 16.8 million particles excised in the last step; the history's largest K of
  the box turns positive at t = 15.875 (a = 79.9) and reaches 0.022 at t = 18.125, where the
  128^3 zero-shift base stays below -7e-4 after t = 9 and the 128^3 gauge leg below -1.4e-3. The
  same signature as the 0.028 stop (Z, X2): the zero-shift slice fails in the densest core once
  the mesh resolves it. M2 and M3 wait for the analysis B-20261126-022356-52c2460 (running).
- M4 NOT JUDGEABLE as written (a = 141 not reached); in its reachable part it FAILS: Hr_mean base
  over 256^3 is 1.11, 1.35, 1.36, 1.29, 1.26, 1.23 at a = 36, 49, 64, 81, 90, 100 (bound 2).
  Mr_mean base over 256^3 1.09-1.15: one particle per cell at either mesh carries the same
  momentum-constraint level.
- P8C1 HOLDS: exit 0 at t = 21.916 ("Terminating on time limit"), no guard file, 0.22 card-h
  (bound 0.4). P8C2 HOLDS: at the six common history rows t = 16.23-17.48 the continuation's
  Hr_mean, K_max and Mr_mean equal the cut run's within 4.2e-12 relative (bound 1e-6).
- Q1, constraint part, HOLDS: Mr_mean one per cell over eight per cell at a = 141 (row t = 21.727)
  is 0.2026/0.0691 = 2.93 (bound 2); 2.35, 4.71, 3.79, 3.43, 3.23 at a = 25, 49, 81, 100, 121.
  Hr_mean falls 1.55-1.67 times at every a. The high-k part waits for B-20261126-022838-27fab1b.
- S1 HOLDS: t = 21.916 without a guard file; Hr_mean 1.06e-2 at the last row (a = 140.7), largest
  2.2e-2 after t = 8 (bound 0.2). Not predicted: K_max of the box turns positive in short episodes
  (largest 6.7e-3 after t = 8.5, near a = 80 and 120 in the figure) and returns below zero; Mr_mean
  peaks at 0.25 near a = 40 and falls to 0.061 at the end.
- N2e HOLDS: counts inside 2 sqrt(N) + 2 at every common catalogue a = 49-132 in both gauges; the
  median |M_GR/M_N - 1| of the ten largest at a = 121 is 0.026 (zero shift) and 0.012 (Gamma
  driver).
- GN1e HOLDS: mean over a = 81-132 of that median, 0.057 (zero shift) against 0.038 (Gamma
  driver). The largest halo is 6.9-10.9 per cent lighter than Newton's with zero shift and 1.7-5.5
  per cent heavier with the Gamma driver at a = 72-132. Batch 21's refutation of GN1 came from the
  rest-mass weight, which made GR halo masses about 5 per cent heavier; it is withdrawn here as a
  judgement made with biased masses (on record, not erased). R23 stays: the two gauges' largest
  masses differ by 10-17 per cent with equal masses too (1.399/1.250 at a = 100, 1.689/1.492 at
  121, 1.824/1.660 at 132).
- Cores: the two comparisons ran for a few seconds each while three analyses held six cores (seven
  processes for about ten seconds).

## 2026-11-26 13:22 PST (lead of batch 28): q0060 ended; how GM1-GM4 are judged, before any analysis

q0060 (`pop_s014_gr256_gd`, run B-20261126-105021-6343c13, Slurm 5377, 5383, 5388, 5394, 5399)
ended: chain STATUS DONE (tlim), last segment "finished: time=21.916 cycle=2806", no
`pop.guard.txt` (seen while locating outputs; nothing else read). `nrpic-run finish` started
before any analysis (261 GB to hash, in the background). The three detached analyses of batch 23
(B-20261126-022356-52c2460, -022403-82f6e69, -022838-27fab1b) ended with exit 0 and are closed.

How each waiting prediction is judged (written before the analyses run; times t -> a by
a = 143 ((t + 2)/23.916)^2 of the box, so t = 14, 16, 18, 20, 21 are a = 64, 81, 100, 121, 132):
- GM1 from `pop.cstat.hst` and the chain record: K_max of the box after t = 9, guard file, end time.
- GM2 with `analyze_gr.py --equal-mass --times 4,8,12,14,16,18,20,21` on q0060 and
  `compare_legs.py --base <gauge leg B-20261125-115558-2ab4161/analysis_gr_gd.json>` (the
  metric strain carries no particle weight, so that weighted-era file is a valid base for the
  strain); the band ratio |k| <= 8 k_f at a <= 64 against 5 per cent, before a = 100 against
  0.8-1.2, to a = 132 against 20 per cent; Omega_cor (all shells) at a = 121 against 1.0-2.0
  (refuted outside 0.8-3). Fewer dumps than the 18:50 entry listed (t = 2, 6, 10 dropped): the
  bounds are read at the dumps listed only, to fit the session.
- GM3 with the halos of the same analysis at t = 14, 16, 18, 20, 21 (equal masses) against the
  equal-mass catalogue of the gauge leg in B-20261126-022407-87e8803/analysis_gr_gd.json.
- GM4 from the histories: Hr_mean, Mr_mean at the row nearest t = 21.727 (a = 141) of q0060
  against GD's B-20261124-210431-6bf48af.
- M2 and M3 (second part at a = 81-100, the 18:35 entry) from B-20261126-022356-52c2460 with
  `compare_legs.py` against the base B-20261124-131918-e71996f (strain) and the base's equal-mass
  catalogue in B-20261126-022407-87e8803 (halos).
- Q1 high-k part from B-20261126-022838-27fab1b against the base after a = 50.
- S2, S3 with `judge_s028gd.py` on B-20261126-022403-82f6e69 at a' = 2a (as-written a' = 4a
  beside).

## 2026-11-26 13:27 PST (lead of batch 28): outcomes GM1, GM4, M2, M3, Q1 (high-k part), S2, S3

Runs (all closed, figures looked at): histories B-20261126-212502-e9e4f4e (`fig_leg_histories.py`
with the 256^3 Gamma-driver leg, `pop_leg_histories.png`: the new purple curve keeps K_max below
zero throughout and lies just under the 128^3 gauge leg in both constraint panels; the legend now
sits below the panels); legs against the base B-20261126-212541-b647c59 (`compare_legs.py
--halo-base`, halos with equal masses, `pop_legs.png` looked at); the 0.028 shifted box
B-20261126-212604-a508e94 (`judge_s028gd.py`, `pop_s028gd.png` looked at; cosmetic defects: the
log-axis tick labels of panels 1-2 overlap and the y label of panel 1 is cut). Card time of
q0060: see the last item. [VERIFIED by these runs]
- GM1 HOLDS: t = 21.916 (a = 143) at cycle 2806, chain DONE (tlim), no guard file; the largest K
  of the box after t = 9 is -8.4e-4 at most, no history row positive (128^3 gauge leg: -1.4e-3).
- GM4 REFUTED in its first part: Hr_mean at a = 141 is 5.41e-3 against GD's 5.98e-3, a ratio of
  1.11 (predicted at least 1.5, refuted below 1.2); 1.17-1.36 at a = 25-100. Second part holds:
  Mr_mean 0.180 against 0.203 (0.88; within 20 per cent). With either shift the mean
  Hamiltonian constraint falls 1.1-1.4 times from 128^3 to 256^3 at one particle per cell
  (M4 with zero shift: 1.11-1.36), while eight particles per cell at 128^3 lower it 1.6 times
  and Mr_mean 2.3-4.7 times (Q1). [JUDGEMENT, not tested by a run that could fail] the late
  constraint level follows particles per cell, not the spacing; a mesh pair at fixed particle
  number per cell larger than one would test it.
- M2: counts HOLD (7/11, 10/14, 13/15, 14/22, 14/23 at a = 64, 72, 81, 90, 100 against the
  base's equal-mass catalogue, all inside 2 sqrt(N) + 2, but every one below the base); the
  largest mass FAILS at a = 64 and 72 (ratios 1.37, 1.35) and holds at 81-100 (1.078-1.087).
- M3 first part HOLDS to a = 50 (band ratio 0.993-0.999) and FAILS at a = 100 (1.214 against
  1.2; 0.987-1.082 at a = 64-90). Second part HOLDS where reachable: Omega_cor above 16 k_f
  256^3 over 128^3 is 1.9 (a = 49), 4.4, 6.6, 10.4, 13.5, 23.5 (a = 64-100), more than a factor
  2 after a = 50, growing with the mesh: the zero-shift high-k excess is mesh-dependent, as GD3
  found it gauge-dependent (950 times smaller with the shift).
- Q1 high-k part REFUTED as written in full: Omega_cor above 16 k_f, 8 per cell over one per cell
  0.978-1.007 at a = 56-132 (predicted at least two times smaller); the band strain is equal to
  2e-3. Constraint part held (18:51 entry). Particle number moves the constraints and halos, not
  the metric strain at this mesh.
- S2 HOLDS at the same stage (0.028 at a against 0.014 at a' = 2a, equal masses): counts inside
  the band at all six catalogues a = 30-64, largest mass ratio 0.98-1.09. As written (a' = 4a)
  it fails (7 halos against 31 at a = 30); that pairing is the slip recorded in the 18:35 entry.
- S3 HOLDS at the same stage: raw strain rms ratio 3.84-4.76 at a = 26-70 (bound 3-5.5),
  corrected 3.91-4.71. As written (a' = 4a): 6.8-9.7, outside.
- GM2 and GM3 wait for the analysis B-20261126-212212-c54d979 (registered, running; 5 workers).
- Card time of q0060 HOLDS: five jobs 5377-5399, sacct ElapsedRaw 13486 s = 3.75 card-h
  (predicted 3.5-5).

## 2026-11-26 14:25 PST (lead of batch 29): C3, the 64^3 member at eight particles per cell; predictions

Decision 0046 item 2(b): the mesh pair at eight particles per cell, 64^3 against the existing
128^3 member (runs B-20261124-223926-33194d9 and its continuation B-20261125-221742-5100a22, zero
shift, initial data B-20261124-135029-3fe13f6 with --ppc 2). The predictions that failed at one
particle per cell (M4, GM4) stay on record.

Step 1, initial data (processor, one core, registered now): `run_gr_ic.sh 64 8 "--nc 3.2
--sigma1 0.014 --seed 1 --ppc 2 --outer 36"`, the arguments of the 128^3 data. Expectation: the
same 146 kept modes, sigma1_realized equal to the 128^3 data's 0.012343 within 1e-3 relative (the
modes below k_c are the same draw), Hamiltonian residual below 1e-10, 2^21 particles, wall time
30-60 min (the 128^3 data took 19821 s with eight times the particles). Refuted if the modes or
sigma1 differ: then the pair is not one realization and is not run.

Step 2, the card run (shared queue, priority 2, release core-v0.8 card build; one segment of at
most one card-hour, 64^3 at 2^21 particles costs about one eighth of the 128^3 member's
0.3-0.8 card-h): `pop_gr_run.athinput` with mesh 64^3, meshblock 32^3, the step-1 files, to
a = 143 (tlim of the deck). Predictions [JUDGEMENT]:
- C3a: Hr_mean(64^3)/Hr_mean(128^3) at fixed eight per cell lies between 1.5 and 4 at every common
  history time with a = 25-141 (eight per cell lowers the sampling noise 2.8 times in amplitude
  against one per cell, so the truncation part, which falls with the spacing, carries more of
  the violation than in the one-per-cell pair 128-256, whose ratio was 1.1-1.4).
- C3b: Mr_mean ratio 64/128 at least 1.2 at a = 49-141.
- Refutation of convergence with the mesh at fixed sampling: the Hr_mean ratio below 1.2 at any
  a >= 49 (then the constraints follow the sampling and not the spacing at eight per cell too,
  and the statement of convergence of C3 fails as written).
- The run reaches a = 143 without a guard stop; K_max of the box stays below zero after t = 9
  (as the 128^3 member).

## 2026-11-26 14:36 PST (lead of batch 29): C3 step 1 under way; its wall-time expectation refuted

The 64^3 initial data (B-20261126-222552-2e44186, one core, background) finished outer iteration
0 after about 6 min (make_ic.log: 7 inner iterations, residual 1.33e-11, change of psi 2.57e-4,
against 2.58e-4 for the 128^3 data's outer 0). At that rate the 36 outer iterations take about
3 h, not the 30-60 min expected (the 128^3 solve took 9 min per outer iteration with eight times
the particles): the wall-time expectation is REFUTED; the cost of the solve does not follow the
particle number [arithmetic on the log times, the cause not named]. The card member is queued by
the next session once the data are checked (HANDOFF has the line).

## 2026-11-27 15:22 PST (lead of batch 34): C3 step 1 checked; the card member queued

The 64^3 initial data B-20261126-222552-2e44186 ended (run.log `# exit=0 end=2026-11-26T23:26:56Z`,
"L=8 done in 3664 s") and is closed (`nrpic-run finish`). Against the expectation of the 14:25
entry, from `gr_L8_n64/meta.json` beside the 128^3 data's B-20261124-135029-3fe13f6
`gr_L8_n128/meta.json`: [VERIFIED by these files]
- mesh_modes_kept 146 and 146; sigma1_realized 0.012343020531983814 and 0.012343020531983813
  (equal to 1e-16): one realization. HOLDS.
- max_hamiltonian_residual 1.17e-12 (128^3: 2.13e-11), below 1e-10. HOLDS. Momentum residual
  6.693e-7 for both (the same modes).
- N_particles 2097152 = 2^21, eight per cell. HOLDS.
- Wall time 3664 s = 61 min: the 30-60 min expectation fails narrowly as written; the 14:36
  extrapolation to 3 h from the first outer iteration is wrong too (the later outer iterations
  were cheaper). Both stay on record.

The pair is one realization; the card member is queued now (priority 2, core-v0.8 card build).
Predictions C3a, C3b of the 14:25 entry stand as written; nothing is changed after seeing data.

## 2026-11-27 15:24 PST (lead of batch 34): outcomes GM2, GM3

The analysis B-20261126-221911-a0531db (`analyze_gr.py --equal-mass` on q0060's 256^3 Gamma-driver
box B-20261126-105021-6343c13; last time t = 21.875, a = 142.5, no guard) ended with exit 0 and is
closed. Comparison B-20261127-232236-7ab7aa2 (`compare_legs.py --base` the 128^3 gauge leg
B-20261125-115558-2ab4161 `analysis_gr_gd.json`, `--halo-base` its equal-mass catalogue
B-20261126-022407-87e8803 `analysis_gr_gd.json`); `pop_legs.png` looked at (halo panel: the 256^3
curve below the base at every catalogue and below the grey band at a = 121; band-strain panel flat
within 3 per cent of one; Omega above 16 k_f on top of the base; both constraint means just below
the base). Against the 18:50 entry of 2026-11-25: [VERIFIED by these runs]
- GM2 band part HOLDS: corrected TT strain |k| <= 8 k_f, 256^3 over 128^3: 0.999, 0.999, 1.004,
  1.011 at a = 9, 25, 49, 64 (within 5 per cent), 1.011, 1.012, 1.028, 1.003 at a = 81, 100, 121,
  132 (within 20 per cent; never outside 0.8-1.2). The Omega part FAILS as predicted but is not
  refuted: Omega_cor (all shells) at a = 121 is 4.579e-7 against 5.381e-7, a ratio of 0.851
  (predicted 1.0-2.0, refutation outside 0.8-3); 0.80 above 16 k_f. The finer mesh does not add
  k^2-weighted power in the shifted gauge; it removes 15 per cent at a = 100-132 (0.89, 0.85, 0.83).
  The expectation "finer halo cores add power" is wrong as a direction [JUDGEMENT; cause not named].
- GM3 FAILS in part: halo counts 8/11, 13/13, 15/24, 15/31, 22/30 at a = 64, 81, 100, 121, 132,
  inside 2 sqrt(N) + 2 except at a = 121 (difference 16 against 13.1); the largest mass 1.32,
  1.06, 1.02, 1.13, 0.99 times the base: within 10 per cent at a = 81, 100, 132, not at 64 and 121.
  The same pattern as M2 with zero shift (counts at 256^3 below 128^3 at every catalogue, the
  largest mass 1.35-1.37 at a = 64-72): with either shift the 256^3 box at one particle per cell
  finds fewer halos above the common mass limit than the 128^3 box. Two gauges show it, so it is
  not the gauge [JUDGEMENT]; whether it is the particle sampling (one per cell at both meshes:
  eight times lighter particles at 256^3) or FoF at a fixed linking length in mesh units is not
  tested by any run.
- GM4 (13:27 entry of 2026-11-26) is unchanged: Hr ratio 1.11 at a = 141 (refuted); the table of
  this comparison gives Hr 5.406e-3 against 5.976e-3 and Mr 0.1796 against 0.2031 at a = 141, the
  same numbers.
Net for C2/C11 [JUDGEMENT]: the observable the track uses (the band strain in the shifted gauge)
is mesh-converged to 1-3 per cent between 128^3 and 256^3 to a = 132; the halo counts and the
high-k Omega are not converged at one particle per cell, and the constraints do not fall with the
mesh at one per cell (GM4, M4). These go into the G2 package as they are.

## 2026-11-27 15:28 PST (lead of batch 34): outcomes C3a, C3b (the mesh pair at eight particles per cell)

q0070 (`pop_s014_gr_p8_n64`, run B-20261127-232258-37c6773, Slurm 5524, release core-v0.8 card
build) ended: chain STATUS DONE, "Terminating on time limit", time = 21.916 (a = 143) at cycle 794,
no `pop.guard.txt`; closed (153 files hashed); 0.038 card-h (sacct). Judged by the registered
B-20261127-232628-1361e3b (`judge_c3.py`, c3.json; c3_mesh_pair.png looked at: (a) Hr_mean against
a for both eight-per-cell members and the one-per-cell 128/256 pair; (b) ratios coarse over fine
with the predicted band; the first drawing B-20261127-232604-21d85fb had cut y labels and
overlapping ticks, numbers equal). The 128^3 history is interpolated in log a onto the 64^3 rows
(cstat every 16 cycles; last 64^3 row a = 139.4). Against the 14:25 entry of 2026-11-26:
[VERIFIED by these runs]
- Run reaches a = 143 without a guard stop; K_max of the box after t = 9 at most -1.6e-3 (128^3:
  -7.3e-4). HOLDS.
- C3a FAILS as written in its early part, is NOT refuted: Hr_mean 64/128 is 1.32 at a = 25.6 and
  1.46 near a = 29 (below the predicted 1.5), 2.23 at a = 36.7, peaks at 2.34 near a = 40, then
  2.12, 1.84, 1.73, 1.67, 1.64, 1.64 at a = 49.8, 64.9, 82, 101, 122, 139. Inside 1.5-4 from
  about a = 31 to the end; the smallest value at a >= 49 is 1.64, above the refutation bound 1.2.
- C3b HOLDS: Mr_mean 64/128 is 1.71-2.16 at a = 49-139 (at least 1.2 predicted); 1.14 and 1.45 at
  a = 25.6 and 36.7.
- Beside it, one particle per cell 128/256 (zero shift, to the 256^3 stop at a = 102): Hr 1.05-1.37,
  Mr 1.09-1.16 (the numbers of M4).
Reading for C3 [JUDGEMENT]: at a fixed eight particles per cell the late constraint means fall with
the spacing, 1.6-2.3 times (Hr) and 1.7-2.2 times (Mr) per halving after a = 36, while at one
particle per cell they fall 1.05-1.4 times. With the refutation of the 14:25 entry not met, the
statement "the constraints converge with the mesh at fixed sampling" holds for the pair 64/128 at
eight per cell. Caveat: the two pairs are at different spacings (64/128 against 128/256), so part
of the larger ratio can be the coarser pair's larger truncation error; no one-per-cell 64^3 member
exists to separate the two (not run). The early failure (a < 31) is where both members' Hr_mean is
below 2e-4 and still dominated by the initial data and the first collapse. M4 and GM4 stay failed on
record.

## 2026-11-27 19:02 PST (lead of batch 37): the member 256^3 at eight per cell; does it fit one card; predictions

Decision 0048 item 3 and 0049 item 1: run the member of 256 cells at eight particles per cell if
it fits one card. Inputs read so far (before any script): the peaks the job wrapper logged
(`gpu_mem_peak_MiB` in the segment logs): 1695 MiB (64^3, 8 per cell, q0070), 6653 MiB (128^3,
8 per cell, q0006), 31593 MiB (256^3, 1 per cell, q0060); the card is an A100 80GB PCIe with
81920 MiB (nvidia-smi header of the same logs). Hand arithmetic on these three numbers, done
before the registered script `mem_fit.py` (so the script checks it, it does not predict it):
the 256^3 member keeps q0060's blocks and adds seven times 2^24 particles; with the particle
cost from a linear fit (constant + mesh + particles) the peak is 41-46 GiB; charging all of the
128^3 member's 6653 MiB to its particles gives the bound 31593 + 7 x 6653 = 78164 MiB, below
81920. Expectations for the registered fit:
- E1. Both models give the 256^3/8 ppc peak between 40 and 48 GiB; the bound stays below the
  card's 81920 MiB. Refuted if a model gives a negative constant or particle cost (then the three
  peaks do not follow the model and the estimate is not used), or a prediction above 70 GiB.
- E2. Card time: 4-7 card-h for 2806 cycles (q0060 took 3.75 card-h at one per cell; particles
  add 7 x 2^24 at the cost per particle-cycle of 128^3 eight against one per cell).

Initial data (step 1, processor, one core, detached): `run_gr_ic.sh 256 8 "--nc 3.2 --sigma1
0.014 --seed 1 --ppc 2 --outer 36"`, the arguments of the 128^3 and 64^3 eight-per-cell data and
of the 256^3 one-per-cell data except --ppc. Predictions:
- I1. mesh_modes_kept 146; sigma1_realized equal to 0.012343020531983813 within 1e-12 relative
  (the same modes: one realization with q0060 and with the 128^3 member).
- I2. max_hamiltonian_residual below 1e-10, max_momentum_residual 6.69e-7 (the modes' value).
- I3. N_particles = 2^27 = 134217728; mass_min/max_over_mean within 2e-3 of one.
- I4. Wall time 30-55 h on one core: the solve scales with the particle number (64^3/8 ppc
  3664 s with 2^21 particles, 128^3/8 ppc 19820 s and 256^3/1 ppc 21985 s with 2^24), about
  1.1e-3 s per particle over the 36 outer iterations, so about 41 h for 2^27. Host memory below
  100 GB. Refuted if it ends in less than 20 h or fails for memory.
Refutation of I1 means the pair is not one realization: the member is not queued.

Card member (step 2, queued by the session that checks step 1; one entry, priority 2, release
core-v0.8 card build `.work/build_gpu_v08`, a chain): q0060's deck and options exactly (Gamma
driver: shift_Gamma 0.75, shift_eta 1.0, advection of shift and lapse; output2/dt = 1.0,
output3/dt = 1.0, mesh 256^3, blocks 128^3), only the two files of step 1 changed. Gauge chosen
[JUDGEMENT]: the Gamma driver, because the zero-shift 256^3 box stops at a = 101 (q0007) and the
track's strain is a Gamma-driver quantity, so the member answers the particle-number leg at
fixed mesh against q0060 cleanly. Its mesh partner at eight per cell in the same gauge does not
exist (the 128^3 eight-per-cell member q0006 is zero shift; the halo counts differ by about 10
per cent between the gauges at 128^3, 108 against 98 at a = 121): a 128^3/8 ppc Gamma-driver
member (data B-20261124-135029-3fe13f6 exist, about 0.85 card-h) is asked of the orchestrator
(outbox) and is not queued by this session. Predictions for the card member, written now:
- K1. Peak card memory 40-48 GiB (E1); the run reaches a = 143 without a guard stop; K_max after
  t = 9 stays below zero.
- K2. Particle number at fixed mesh (against q0060, same gauge): the band strain |k| <= 8 k_f
  within 2 per cent at every common dump to a = 132 (at 128^3, 8 against 1 per cell, Q1 gave
  2e-3).
- K3. Halo counts above the common limit 100 m_N, 256^3 at 8 per cell against 256^3 at 1 per
  cell: within 2 sqrt(N) + 2 at a = 64, 81, 100, 121, 132 [JUDGEMENT: if the 1 ppc mesh failure
  (GM3: 15 against 31 at a = 121) is a sampling effect, the 8 ppc count rises toward the 128^3
  counts; if it is the mesh, it stays]. This prediction is deliberately the null; its refutation
  (counts rising by more than the band toward the 128^3 counts) names sampling as the cause of
  GM3's failure.

## 2026-11-27 19:05 PST (lead of batch 37): outcomes E1, E2; the member fits one card; initial data started

Registered fit B-20261128-030350-19295a4 (`mem_fit.py`; mem_fit.png looked at: left the three
measured peaks, the two models' predictions near 41-45 GiB and the bound at 76 GiB under the
card's 80 GiB line; right the wall seconds per unit code time from the restart-file intervals,
medians drawn, the outliers being segment gaps and time-limit restarts). The first run of the
script, B-20261128-030214-20f2961, has the same memory numbers but a wrong card time (4.35
card-h: it divided the last segment's 804 s of the 128^3/8 ppc member by all its cycles, the
preempted segments having no end line); it is superseded and stays on record. [VERIFIED by
these runs]
- E1 HOLDS: peak card memory of the 256^3/8 ppc member 46317 MiB (model plain: constant 987
  MiB, 1781 B per cell, 131.5 B per particle) or 42454 MiB (model with ghost cells: 756 MiB,
  1526 B per ghosted cell, 97.0 B per particle); bound 78164 MiB; card 81920 MiB (A100 80GB
  PCIe). It fits one card, with 35-39 GB to spare by the models and 3.7 GB by the bound.
- E2 FAILS (refuted): card time 12.2 card-h (8.0-16.4 for half to 1.5 times the particle cost),
  not 4-7. Wall seconds per unit code time: 128^3/1 ppc 29.8, 128^3/8 ppc 126.8, 256^3/1 ppc
  598.3; the particles (2^24) cost 97 s per unit t at the 128^3 step and 193 at the 256^3 step
  (x1.989 cycles), so the 256^3/8 ppc member takes 1950 s per unit t against 598. The
  expectation of 4-7 card-h took the particle cost as small beside the mesh; at 128^3 it is
  three quarters of the eight-per-cell member's time. The track has 28.36 card-h left toward
  G2 (`nrpic-run budget`): the member is affordable, about 13-17 one-hour segments of a chain.
- Disk: the 256^3/1 ppc member's directory holds 261 GB; eight times the particles add about
  8.5 GB per particle snapshot (1.21 GB at 2^24, 22 snapshots) and per restart file's particle
  part (27 restart files): about 0.4 TB more, about 0.65 TB for the member [arithmetic on the
  file sizes; the volume has 12 TB free, decision 0048 item 8].

Decision (decision 0048 item 3): it fits; step 1 (initial data) starts now, detached, one core;
predictions I1-I4 and K1-K3 of the 19:02 entry stand; K1 is extended: the card member takes
8-16.4 card-h, refuted above 20.

## 2026-11-27 19:12 PST (lead of batch 37): verifier's corrections a and b; predictions for pair_ratio.py

The G2 verifier (stage/G2/VERIFIER.md section 5) reads the one-per-cell zero-shift Hamiltonian
ratio 128^3/256^3 as 1.39-1.41 at its maximum against the ledger's 1.36 (Table VII, run
B-20261126-024849-87e72b7, 36 <= a <= 100) and 1.37 (Table VIII, judge_c3.py run
B-20261127-232628-1361e3b), and the eight-per-cell momentum ratio from a = 36 down to 1.45. The
lead's scripts evaluate the one-per-cell ratio only at the catalogue epochs (judge_c3.py:
A_LIST; both histories interpolated in log a). `pair_ratio.py` computes four pairings.
Predictions:
- P1. Pairing E (epochs only) gives 1.11 and 1.36 over 36 <= a <= 100 and 1.05 and 1.37 over
  25 <= a <= 100 (to the printed digits); refuted if not (then the ledger's pairing is not
  identified).
- P2. The pairings over every record (F, C, N) give maxima 1.38-1.42 and, over 36 <= a <= 100,
  minima 1.10-1.18 (the verifier's 1.39-1.41 and 1.13-1.17).
- P3. Eight per cell, momentum ratio 64/128: smallest over a >= 36 about 1.45 (below 1.7); over
  a >= 49 1.71-2.16 (Table VIII).

## 2026-11-27 19:11 PST (lead of batch 37): outcomes P1-P3 (pairings)

Runs B-20261128-030537-0172236 and B-20261128-030556-5ef9294 (the same numbers; the second with
the figure's band label corrected), pair_ratio.png looked at (left: F and C on top of each other,
peaking at 1.40-1.41 near a = 55; N, the nearest record, shifted and up to 1.50; E's circles on the
interpolated curves; right: the eight-per-cell Hamiltonian ratio peaks 2.34 near a = 40, the
momentum ratio rises through 1.45 at a = 36 to 2.16 near a = 64). [VERIFIED by these runs]
- P1 HOLDS for Table VIII, FAILS for Table VII: pairing E gives 1.05 and 1.37 over 25 <= a <= 100
  (Table VIII's numbers), but 1.13 and 1.37 over 36 <= a <= 100, not Table VII's 1.11 and 1.36
  (run B-20261126-024849-87e72b7, six epochs with its own interpolation; its pairing is not the one
  of judge_c3.py). Table VII's row now says it is the six epochs and points to the pairing row.
- P2 HOLDS for F and C (maxima 1.405, 1.405; minima over 36 <= a <= 100 1.131, 1.165), FAILS for N
  (maximum 1.50: the nearest record of the coarser history sits up to half a record stride away in
  a, where the ratio changes quickly; N is a pairing artefact, not a measurement).
- P3 HOLDS: momentum ratio 64/128 at eight per cell 1.45-1.99 for 36 <= a < 49 and 1.71-2.16 from
  a = 49; the note's "from a ~ 36 on ... 1.7 to 2.2" was wrong and is corrected (verifier a).
Reading [JUDGEMENT]: the one-per-cell ratio is 1.05-1.41 by any interpolating pairing, against
1.6-2.3 at eight per cell; the verifier's correction b changes digits, not the conclusion of C3.

## 2026-11-27 19:36 PST (lead of batch 39): the 128^3 member at eight per cell with the Gamma-driver shift; predictions G8a-G8c, before it is queued

Gate G2 is HELD (coord/GATES.md 2026-11-27; decision 0050): the convergence item fails as worded
after a = 50, because the band strain differs between the gauges (0.950, 0.803, 0.643 at a = 64,
100, 132; reviewer's run B-20261128-032405-7c4aa64) and its particle-number leg was run only with
zero shift. Decision 0050 item 2(b) names this member. Deck and options exactly those of the
128^3 one-per-cell Gamma-driver leg B-20261124-210431-6bf48af (shift_Gamma 0.75, shift_eta 1.0,
shift and lapse advection 1; default outputs, Z4c dumps every 0.25), only the two files changed
to the eight-per-cell data B-20261124-135029-3fe13f6 (those of q0006). Executable: the release
build core-v0.8 (`.work/build_gpu_v08`), not the core-v0.6 build of the partner; core-v0.7 and
v0.8 change no output of an uninterrupted run (byte regression 75 of 75, tracks/core/CHANGELOG.md
lines 26-31 and 177-200) [VERIFIED by those records, not by me].
- G8a (particle number, the gauge the strain is read in). Band rms |k| <= 8 k_f (compare_legs.py
  band_rms2, corrected spectra), eight over one per cell, both Gamma driver: within 1 per cent at
  a = 64 and 100 and within 2 per cent at a = 132 (zero shift gave 2.0e-3 at worst, RC1). The
  prediction fails between those bounds and 5 per cent; convergence in particle number is
  REFUTED if the ratio leaves 0.95-1.05 at any of a = 64, 100, 132: then the late Gamma-driver
  strain carries a particle-number error as large as the gauge difference it is meant to settle.
  Corollary: the eight-per-cell gauge ratio (Gamma driver over q0006's zero shift) reproduces
  0.950, 0.803, 0.643 within 2 per cent each; if not, the gauge dependence depends on sampling.
- G8b (gate review K1 at 128^3: the driven shift holds at eight per cell). The chain reaches
  t = 22 (a = 144) with no guard stop (exit 3) and no non-finite field; the mean relative momentum
  constraint at a = 141 lies at or below the one-per-cell Gamma-driver member's (0.18-0.20, C3
  reservation iii) and near the eight-per-cell zero-shift value (about 0.07). Refuted by a guard
  stop or a stop before a = 132, or a momentum constraint above the one-per-cell member's.
- G8c (cost). 0.6-1.2 card-h (126.8 s per unit t of the zero-shift eight-per-cell member,
  B-20261128-030350-19295a4, times 22, plus the shift); refuted above 2 (the cap of the entry).

## 2026-11-27 19:37 PST (lead of batch 39): condition (a) of decision 0050, a gauge-invariant reading of the late strain; predictions W0-W3, before any number

Queued meanwhile: q0107 (label pop_s014_gr_p8_gd), the member of the 19:36 entry.

Why the two gauges can be compared by an invariant [JUDGEMENT, from the deck]: both 128^3 members
evolve the lapse with the same condition along the normal, (d_t - beta^i d_i) alpha = f(alpha, K)
(lapse_advect = 1 in the Gamma-driver member, beta = 0 in the other), from the same initial slice:
the foliation is the same and only the spatial coordinates on each slice differ. A scalar built
from the slice's geometry and integrated over proper volume is then the same number in both runs
up to truncation error. The measure: the magnetic part of the Weyl tensor, B_ij = sym(eps_i^kl
D_k K_lj) (gw_diag/gwdiag/weyl.py, the reader of the wave tests), as I_B = <B_ij B^ij>_V, the
proper-volume mean over the torus. B_ij vanishes on the background and, for dust, for linear
scalar perturbations; it is carried by tensor modes and by the nonlinear frame dragging of the
halos. It is not the band strain: it says whether the two runs computed the same spacetime, and
if they did, the 5-36 per cent of the band strain is a property of the coordinate observable, not
a defect of the capability. K_ij enters through its trace-free part only (the trace contributes
eps_ij^k d_k K/3, antisymmetric, removed by the symmetrization: the same B with less round-off of
the float32 dumps). Mesh scale of the invariant itself: the Gamma-driver member at 256^3 (q0060,
B-20261126-105021-6343c13, dumps at integer t) against 128^3 in the same gauge.
Dumps: 128^3 every 0.25 in t, so a = 49, 64, 100, 132.25 are files 48, 56, 72, 84 of
B-20261123-014847-f295ab4 (zero shift) and B-20261124-210431-6bf48af (Gamma driver); 256^3 files
12, 14, 18, 21.
- W0 (reader on an analytic field first). A plane TT wave h_+ = A cos(k z), A = 1e-3, k = 4 pi / L,
  K_ij = -(A k/2) sin(k z) diag(1, -1, 0) on 64^3: I_B equals A^2 k^4 / 4 within 1e-3. The same
  field written in coordinates y with x = y + xi(y), xi periodic with max |d xi| = 0.03 and 0.3:
  I_B and the proper volume change by less than 1e-3, while the coordinate band power of the TT
  part of gamma - delta (|n| <= 8) changes by more than 10 per cent for both maps. Refuted if the
  invariant moves by more than 1e-3 (the reader is not invariant), or if the band power does not
  move (the test cannot tell the two kinds of measure apart).
- W1 (same slices). The proper volume and <K>_V agree between the 128^3 gauges within 1e-3 at
  a = 49, 64, 100, 132. Refuted above 1e-2: then the slices differ and no spatial invariant can
  compare the runs.
- W2 (condition (a)). R_B = I_B(Gamma driver) / I_B(zero shift) at 128^3 within 5 per cent of one
  at a = 64, 100, 132, and |R_B - 1| no larger than the mesh difference |I_B(256)/I_B(128) - 1| in
  the Gamma-driver gauge at the same a. REFUTED if |R_B - 1| exceeds 10 per cent at a = 100 or
  132 while the mesh difference is smaller: the two gauges computed different spacetimes beyond
  truncation, and condition (a) is not met. Between 5 and 10 per cent: the prediction fails and
  the difference is quoted as an error of the late strain.
- W3 (secondary, not a criterion). The band strain ratio of the same dumps by the track's reader
  (analyze_gr._dump_job, corrected spectra) reproduces 0.950, 0.803, 0.643 within 1 per cent.

## 2026-11-27 19:40 PST (lead of batch 39): outcome W0; prediction W0b

Run B-20261128-033822-a9f17e5 (the first, B-20261128-033804-a68e9a1, failed: inv3 returns a pair).
[VERIFIED by this run]
- W0, exactness HOLDS: I_B/exact - 1 = -9.8e-5 at 64^3 (-1.6e-3 at 32^3).
- W0, invariance HOLDS: under both maps I_B moves by at most 1.4e-8 (64^3) and 3.6e-7 (32^3), the
  proper volume by at most 4e-16.
- W0, discrimination FAILS (refuted as worded): the TT band power moved by -4.3e-4 and -4.0e-2,
  not by more than 10 per cent. Cause, by inspection of the map, not measured: every second-order
  term of xi^x(y), xi^y(z), xi^z(x) sits in one component and depends on one coordinate (for
  example gamma'_yy gets (d_y xi^x)^2(y)), so it is longitudinal and the TT projection removes it;
  what remains is the pull-back of the wave itself. The map was too special to tell the measures
  apart.
- W0b (written now, before the rerun): with the mixed map xi^x = s sin(q(y+z)), xi^y =
  s sin(q(z+x)), xi^z = s sin(q(x+y)), whose products of first derivatives have a TT part of size
  eps^2 against A = 1e-3, the band power changes by more than 10 per cent at eps = 0.03 and by more
  than a factor 10 at eps = 0.3, while I_B and V move by less than 1e-3 at 64^3. Refuted if the
  invariant moves by more than 1e-3, or the band moves by less than 10 per cent at eps = 0.03.

## 2026-11-27 19:42 PST (lead of batch 39): outcome W0b; prediction W0c

Run B-20261128-033937-4b23e2f. [VERIFIED by this run]
- W0b invariance HOLDS (mixed map, 64^3: I_B moves by 1.6e-7 at eps = 0.03 and 2.3e-5 at 0.3; V
  by less than 1e-15); W0b discrimination FAILS again (band power -3.7e-2 at eps = 0.3, -4e-4 at
  0.03). Cause, by algebra, not measured: with one plane wave per component, xi^i = s sin(q n_i.y),
  (d xi)^2 = eps^2 sum_i cos^2(q n_i.y) n_i n_i has its Fourier modes at 2 q n_i with polarization
  n_i n_i, longitudinal again. My two maps were of the one kind the TT projection removes to
  second order.
- W0c (written now): the product map xi^x = s sin(q y) sin(q z) and cyclic, whose (d xi)^2 has
  modes such as sin(2qy) sin(2qz) in the yz component, with a TT part of size eps^2/4 against
  A = 1e-3: band power changes by more than 1 per cent at eps = 0.03 and by more than a factor 10
  at eps = 0.3, while I_B and V move by less than 1e-3 at 64^3. Refuted if the invariant moves by
  more than 1e-3, or the band by less than 1 per cent at eps = 0.03.

## 2026-11-27 19:49 PST (lead of batch 39): outcome W0c; the data run restarted

Run B-20261128-034232-f589717 (all three maps, 32^3 and 64^3). [VERIFIED by this run]
- W0c invariance HOLDS: product map, 64^3, I_B moves by 1.2e-7 (eps = 0.03) and 1.2e-5 (0.3);
  V by less than 1e-15; det J stays above 0.91.
- W0c discrimination FAILS (third time): the TT band moves by -2.1e-4 and -1.9e-2. A debugging
  probe after the run (not registered, no file: the same function with A = 0) gave a TT band of
  1e-32 for every map: flat space in these curvilinear coordinates has no TT power in the band to
  round-off, so the TT projection removes the products (d xi)^2 of these maps too. My reasoning
  that they carry a TT part of size eps^2 was wrong. What moves the coordinate band is the
  coupling of the map with the perturbation itself (the wave pulled back: 2-4 per cent at
  max |d xi| = 0.3). [JUDGEMENT] For the box this says: a relabelling of the slice changes the
  band strain through the product of the coordinate deformation with the metric perturbation
  that is there (the halos' potentials), not through the deformation alone.
Reading of W0 as a test of the reader: the invariant is exact to 1e-4 at 64^3 on an analytic
wave and invariant to 1e-5 or better under three families of finite coordinate maps; the coordinate
band strain is not invariant (it moved by 2-4 per cent); W0's claim that the test would show a
change of more than 10 per cent is refuted for all three maps.

The first data run, B-20261128-033853-e516942, was stopped by hand (kill of its numeric process
ids) after three dumps: its table keyed the rows by the dump time (8.01) instead of the requested
epoch (8.0) and would have failed after all the work. Its three printed rows (a = 25: I_B 2.9597e-13
in both gauges, V 8.037229e6 in both, <K>_V -2.394598e-2 in both) are not used; the rerun
B-20261128-034914-1e7a68f writes the rows as they come. The 256^3 member is read at a = 64, 100, 132 only.

## 2026-11-27 19:58 PST (lead of batch 39): first rows of the data run; prediction W4 for a split of the invariant

Seen before writing this (rows of B-20261128-034914-1e7a68f as they came, not yet judged): at
a = 25 the two gauges give the same I_B, V and <K>_V to every printed digit; at a = 49, I_B(Gamma
driver)/I_B(zero shift) = 2.8200/3.1260 = 0.902 while V and <K>_V agree to 3e-6 and 1.2e-5; at
a = 64, 0.913. At a = 49 the band strain of the two gauges agrees within 1.6 per cent, so I_B
already differs more than the band strain where the gauges agree on it: I_B is dominated by the
halo cores, where the two coordinate systems resolve differently [JUDGEMENT, to be tested].
Test of that reading, with statistics that weigh the cores less and stay coordinate-free on a
common slice (the lapse is a scalar of the slice, so a split by lapse is the same set of points
in both gauges): `weyl_gauge.py split`: proper-volume median and 90th percentile of B_ij B^ij,
and its proper-volume mean over the half of the volume with the larger lapse ("expanding half")
and over the tenth with the smallest lapse ("cores").
- W4 (written now, before the split runs). If the I_B difference is truncation in the cores:
  the expanding-half mean and the median agree between the gauges within 3 per cent at
  a = 49, 64, 100, 132, while the core mean carries most of the 9-10 per cent. Refuted if the
  expanding-half mean or the median differs by more than 5 per cent at a = 100 or 132: then the
  gauges differ where both resolve the field, and the gauge difference is not a truncation effect
  of the cores.

## 2026-11-27 20:10 PST (lead of batch 39): outcomes W1, W2 (in part), W3 (not run), W4; prediction W5

The data run B-20261128-034914-1e7a68f was stopped by hand at 20:08 (numeric process ids): its
rows at a = 25-81 came at 35 s per dump until the 256^3 dumps and the track's band reader ran
together, then at 422 s per dump; at that pace it would not end inside the session. Its rows file
(a = 25, 49, 64, 81; checksummed by the run) stays on record. The same invariant, with the split
of W4 and without the band reader, ran as B-20261128-040834-8e1587d (13 s per dump, 128^3 pair at
a = 49, 64, 100, 132). [VERIFIED by these runs]
- W1 HOLDS: proper volume and <K>_V agree between the gauges to 1e-4 at a <= 100 and 3e-4 / 2e-4 at
  a = 132; <alpha>_V and the proper-volume quantiles of the lapse agree to 1e-4. The slices are the
  same to that level.
- W2 FAILS in its first part: R_B = I_B(Gamma driver)/I_B(zero shift) = 0.902, 0.913, 0.837, 0.841
  at a = 49, 64, 100, 132, not within 5 per cent; at a = 100 and 132 it is 16 per cent off. Its
  refutation clause needs the mesh scale of I_B (256^3), which was not computed; so W2 is
  NOT JUDGED as a refutation. Note: at a = 49, where the band strain agrees within 1.6 per cent,
  I_B already differs by 10 per cent, and the core tenth carries it (0.901).
- W3 NOT RUN (the band reader was the slow part; the band ratios stay the reviewer's,
  B-20261128-032405-7c4aa64: 0.984, 0.950, 0.803, 0.643 at a = 49, 64, 100, 132).
- W4 REFUTED: the expanding-half mean ratio is 0.996, 0.986, 0.957, 0.883 and the median ratio
  0.998, 0.985, 0.936, 0.821 at a = 49, 64, 100, 132 (90th percentile 0.996, 0.996, 0.972, 0.969).
  Within 3 per cent to a = 64 as predicted, but 4-7 per cent at a = 100 and 12-18 per cent at
  a = 132: the two gauges differ late where both resolve the field, not only in the cores.
Reading [JUDGEMENT]: on the same slices the two runs do not carry the same magnetic Weyl field after
a ~ 100, by 4-18 per cent in the bulk statistics; condition (a) of decision 0050 is NOT met by this
measure. Candidate causes, none tested: truncation that differs between the coordinate systems in
the underdense half (zero-shift cells stretch with the voids), and the constraint violation, which
at one particle per cell reaches a mean relative momentum constraint of 0.18-0.20 late in both
gauges and propagates differently in each: two gauges of a solution that violates the constraints
at that level need not agree on its invariants to better than that. Each is testable: the mesh scale
of the same statistics (256^3, Gamma driver) and the same statistics at eight particles per cell in
both gauges (q0006's zero-shift member exists; q0107 is the Gamma-driver partner).
- W5 (written now, before the 256^3 statistics run): if the late gauge difference is truncation,
  the 256^3/128^3 ratio in the Gamma-driver gauge differs from one by at least as much as the gauge
  ratio for each statistic at a = 100 and 132 (I_B: 16 per cent; expanding half: 4 and 12; median:
  6 and 18). Refuted (truncation not the cause) if every mesh difference is below half the gauge
  difference at a = 132.

## 2026-11-27 20:12 PST (lead of batch 39): figure of W0-W4 looked at; reading for condition (a)

Figure population/figs/weyl_gauge.png (run B-20261128-041012-0e5b3f2), looked at: (a) the invariant
moves by 1e-11 to 2e-5 under all three map families while the TT band moves by 2e-4 to 4e-2 (the
single and mixed curves lie on top of each other); (b) every invariant ratio stays above the band
strain ratio from a ~ 80 on, the bulk statistics (90th percentile, expanding half, median) inside
the 5 per cent band to a = 64 and leaving it at a = 100 (median) and 132 (expanding half), while
the mean and the core tenth sit at 0.90-0.91 already at a = 49-64; (c) volume, <K>_V and <alpha>_V
agree to 3e-4 or better; (d) mean and median fall together in both gauges, the median curves
indistinguishable to a = 100. Units: I_B is quadratic in the field and the band strain is an rms
amplitude, so the amplitude-like gauge ratios of the invariant are the square roots: median 0.97
and 0.91, expanding half 0.98 and 0.94 at a = 100 and 132, against 0.80 and 0.64 for the band strain.
Reading [JUDGEMENT]: most of the late gauge difference of the band strain is coordinate (the
invariant differs far less), but not all of it: on the same slices the computed fields differ in
the invariant by a few per cent in amplitude at a = 100 and up to 9 per cent at 132. Condition (a)
as I worded it (W2: 5 per cent in I_B) is NOT met; what remains is to separate truncation (W5,
background run B-20261128-040950-1404d91) from the constraint violation (eight per cell in both
gauges: q0006's member and q0107).

## 2026-11-27 23:35 PST (lead of batch 40): q0107 ended; W5 was read at the wrong epochs; predictions W5b, W6 before any number of q0107

q0107 (run B-20261128-034731-640f4f4): chain DONE (tlim, t = 21.916, cycle 1421) after two SIGTERM
cuts, each continued from its restart file (chain/events.log). Closed with nrpic-run finish before
any analysis. G8a-G8c stand as written at 19:36; nothing of the run has been read yet but the
events log.

W5 (B-20261128-040950-1404d91, ended 20:17 PST, exit 0) is INVALID as run [VERIFIED from its own
rows file]: weyl_gauge.py took the 256^3 file index as t (dumps "every 1.0"), but the chain writes
an extra dump at each segment end (headers: file 5 at t = 4.484, 11 at 9.195, 17 at 14.164, 23 at
19.414). Files 14, 18, 21 are t = 12, 15, 18, so its M_* ratios compare a = 49, 72, 100 with
a = 64, 100, 132 (M_V = 0.45 = (49/64)^3, M_alpha_V = 0.765 = 49/64: the lapse tracks a). The
W5 outcome is therefore not judged; the files at t = 14, 18, 21 are 16, 21, 25. The script is
changed to pick each file by the time in its header (mode splitx), for every member.
- W5b (W5 rerun, prediction as written at 20:10, unchanged): if the late gauge difference is
  truncation, |M - 1| (256^3 over 128^3, Gamma driver) is at least |R - 1| for each statistic at
  a = 100 and 132; refuted (truncation not the cause) if every mesh difference is below half the
  gauge difference at a = 132.
- W6 (the remainder of the gauge difference against sampling; decision 0050 item 5). If the part
  of the invariant's gauge difference that is not coordinate comes from particle noise and the
  constraint violation it drives, then at eight per cell (q0006 zero shift against q0107 Gamma
  driver) the gauge ratio of the bulk statistics moves toward one: |R_8 - 1| at most half of
  |R_1 - 1| for the median and the expanding-half mean at a = 100 and 132 (one per cell: median
  0.936, 0.821; expanding half 0.957, 0.883). REFUTED (the remainder does not fall with the
  sampling) if |R_8 - 1| is at least 0.8 |R_1 - 1| for both statistics at a = 132. Between: it
  falls, but not as fast as the noise.
- W6b (slices): V, <K>_V, <alpha>_V agree between the 8 ppc gauges within 1e-3 (as W1).

## 2026-11-27 23:55 PST (lead of batch 40): outcomes so far (G8b in part, G8c, W5, first rows of W6); what is still running

[VERIFIED by the records named]
- q0107 closed: nrpic-run finish B-20261128-034731-640f4f4, completed (exit 0), 164 output files
  hashed (88.2 GB). The two analyses were registered at 07:41:11 and 07:41:16 UTC, seconds after
  the finish ended (their purpose text says "while finish was hashing": it had just ended).
- G8c HOLDS: 0.7736 card-h (manifest gpu_hours, sacct ElapsedRaw over jobs 5585, 5594, 5603:
  22:51 and 13:16 preempted, 10:18 completed), inside 0.6-1.2.
- G8b, guard part HOLDS: the chain reached t = 21.916 (a = 141.7) with STATUS DONE (tlim), two
  SIGTERM cuts continued from restart files, no exit status 3 (chain/events.log). Its momentum
  constraint part waits for B-20261128-074111-e2fcd72 (analyze_gr on q0107, running).
- W5 NOT JUDGED (wrong epochs, entry 23:35); W5b runs inside B-20261128-074116-363f95f.
- W6, first rows (B-20261128-074116-363f95f run.log, a = 49.06 only, before it ended): eight per
  cell does not move the invariant at a = 49: I_B 3.1261e-12 (8 ppc) against 3.1260e-12 (1 ppc)
  with zero shift, 2.8202e-12 against 2.8200e-12 with the Gamma driver; so the gauge ratio of I_B
  is 0.9022 at eight per cell and 0.9021 at one; median 0.9973 against 0.9976. At a = 49 the
  part of the invariant's gauge difference that the mean carries (the halo cores, batch 39) does
  not fall with the sampling at all. W6 is judged at a = 100 and 132, not yet reached.
  [JUDGEMENT] A difference that is the same to 1e-4 at one and eight particles per cell is not
  particle noise; truncation that differs between the two coordinate systems in the cores is the
  candidate left at a = 49, and only W5b (256^3) can test it.

## 2026-11-28 00:01 PST (lead of batch 40): W6 rows at a = 64 (run still going)

From the run log of B-20261128-074116-363f95f (rows printed as they came; the run has not ended,
so this is a reading of its log, not of its table): at a = 64.07 the gauge ratio of I_B is
1.6604/1.8097 = 0.9175 at eight per cell against 1.6622/1.8201 = 0.9132 at one; of the median
9.3441/9.4878 = 0.9849 against 0.9848. Particle number at fixed gauge: I_B 8/1 = 0.9989 (Gamma
driver), 0.9943 (zero shift). So to a = 64 the invariant's gauge difference does not fall with
the sampling (|R-1| of I_B 0.083 against 0.087). W6 itself is judged at a = 100, 132. The band
analysis B-20261128-074111-e2fcd72 is CPU-bound (two workers, 18 min each at 00:00 PST, no dump
finished yet; eight per cell means eight times the particles for the particle-side estimator).

## 2026-11-28 10:30 PST (lead of batch 42): G2 signed; the two readings the G3 scope needs first; predictions W5c, C1, C2 before the runs

Gate G2 is SIGNED, pass with reservations (coord/GATES.md 2026-11-28; decision 0051 item 1).
Recorded from the second review (stage/G2/GATE_REVIEW.md part 2): G8a HOLDS (reviewer's run
B-20261128-085358-7d3a1b4, judged in B-20261128-090728-b147338: band rms 8/1 per cell in the
Gamma driver 1.00000, 0.99999, 1.00000, 0.99999 at a = 49, 64, 100, 132); its corollary HOLDS
(gauge ratio at 8 ppc 0.95032, 0.80289, 0.64387 against 0.95032, 0.80264, 0.64258 at 1 ppc);
W6 NOT REFUTED and its "at most half" bound met at a = 132 only (reviewer's weyl run
B-20261128-084129-a0a5947, judged in B-20261128-085530-88085a3: |R8-1|/|R1-1| of the median and
the larger-lapse half 0.65, 0.62 at a = 100 and 0.37, 0.31 at a = 132). Both batch-40 analyses
(B-20261128-074111-e2fcd72, B-20261128-074116-363f95f) ended with exit -15 at 08:00:35Z although
the handoff said none was to be killed; the first wrote no row. Their readings are taken from the
reviewer's runs above, not rerun.

Seen before writing the predictions below [VERIFIED from the files named]:
- W5 (B-20261128-040950-1404d91) read the 256^3 files 14, 18, 21, whose header times are 12, 15, 18.
  Two of its rows are therefore at valid epochs, t = 12 and 18 (a = 49, 100). Against the gd128 rows
  of B-20261128-084129-a0a5947 at t = 12.008 and 18.008 they give the mesh ratio M = 256^3/128^3
  (power, Gamma driver, 1 ppc): I_B 2.00 and 2.10; I_B_core 2.02 and 2.14; median 1.003 and 1.005;
  q90 1.000 and 0.979; larger-lapse half (I_B_void) 1.004 and 1.015. So the core-weighted invariant
  doubles when the mesh is halved: its mesh error is about ten times its gauge difference
  (R1 of I_B 0.837 at a = 100). The bulk statistics move by 0.3-2 per cent.
- The last row of every member's pop.cstat.hst (tail, t = 21.73, a = 141): Mr_mean gd8 0.0595,
  gd1 0.203, zs8 0.0691, zs1 0.203; gd256 0.180 at t = 21.875. So G8b's constraint part (written at
  2026-11-27 19:36: at or below the one-per-cell Gamma-driver member's, near 0.07) is seen to hold
  before its registered reading; the reading below is its formal record, not a test.

Predictions (written before the runs; neither run has started):
- W5c (W5b as written at 20:10, rerun with every 256^3 dump chosen by its header time, t = 12, 14,
  18, 21; weyl_gauge.py splitx with the 128^3 rows reused from B-20261128-084129-a0a5947):
  (i) the rows at t = 12 and 18 repeat W5's rows of the same files to every printed digit
  (refuted if any statistic differs by more than 1e-4 relative: the reader or the file choice
  would then not be what W5 read);
  (ii) cores: M of I_B (power) between 1.7 and 2.6 at a = 64 and 132; REFUTED if at a = 132 it lies
  within 0.84-1.19 (then the core mesh change would be smaller than the core gauge difference
  |R1 - 1| = 0.16 and the cores could carry a gauge comparison at 128^3);
  (iii) bulk: |M - 1| of the median at most 0.015 and of the larger-lapse half at most 0.03 at
  a = 64 and 132; REFUTED if |M - 1| of the median exceeds 0.05 at a = 132 (then the bulk invariant
  is not resolved either and the gauge reading at 8 ppc, 0.933 in the median at a = 132, has no
  mesh scale below it).
  W5b's own words: the core statistic should meet "|M - 1| >= |R - 1|" (truncation at least as
  large as the gauge difference) and the median should not. What follows for the scope: if (ii)
  holds, no gauge-independent statement is made about the halo cores at 128^3 (and the 256^3
  member has no zero-shift partner, so none at 256^3); the invariant cross-check of the late
  strain uses the bulk statistics only, if (iii) holds.
- C1 (momentum constraint against sampling, Gamma driver, 128^3): Mr(gd8)/Mr(gd1) between 0.25 and
  0.45 at each of a = 49, 64, 100, 132 (deposit noise as ppc^-1/2 gives 0.354; seen at a = 141:
  0.293); REFUTED if any lies outside 0.2-0.6.
- C2 (momentum constraint against the mesh at one per cell): Mr(gd256)/Mr(gd1) between 0.8 and 1.1
  at a = 49-132 (the constraint is set by the sampling per cell, not by the mesh; seen at a = 141:
  0.886); REFUTED if it is below 0.6 at both a = 100 and 132.

## 2026-11-28 10:33 PST (lead of batch 42): outcomes G8b (constraint part), C1, C2

Run B-20261128-183000-6803658 (read_constraints.py, completed, exit 0; constraints.png looked at).
Mean relative momentum constraint Mr at a = 49, 64, 100, 132, 141 [VERIFIED by that run]:
gd8 (q0107) 0.0075, 0.0173, 0.0427, 0.0568, 0.0595; gd1 0.0374, 0.0745, 0.1636, 0.1977, 0.2031;
zs8 0.0081, 0.0194, 0.0489, 0.0672, 0.0691; zs1 0.0380, 0.0761, 0.1676, 0.2024, 0.2026;
gd256 (1 ppc) 0.0331, 0.0652, 0.1476, 0.1772, 0.1796. Hamiltonian Hr at a = 132: gd8 1.9e-3,
gd1 5.8e-3, zs8 1.7e-2, zs1 2.7e-2, gd256 5.3e-3.
- G8b constraint part: HOLDS (0.0595 at a = 141 against 0.203; near the zero-shift 8 ppc 0.069).
  Seen before the run (entry 10:30), so it is a record, not a test.
- C1: FAILED as predicted, NOT REFUTED. Mr(gd8)/Mr(gd1) = 0.201, 0.232, 0.261, 0.287 at a = 49, 64,
  100, 132: below my band 0.25-0.45 at a = 49 and 64, above the refutation edge 0.2 (at a = 49 by
  0.001). The sampling lowers the momentum constraint by more than ppc^-1/2 while the structure
  forms and the ratio climbs toward 0.354 late; I named no cause and name none now.
- C2: HOLDS. Mr(gd256)/Mr(gd1) = 0.887, 0.875, 0.902, 0.896 at a = 49, 64, 100, 132 (band 0.8-1.1):
  at one particle per cell halving the cell lowers the momentum constraint by only 10-13 per cent,
  while eight particles per cell at fixed mesh lower it 3.5-5 times. The constraint level of the
  population is set by the sampling, so G3 quotes it at eight per cell: Mr 0.043-0.057 and Hr
  1.5e-3-1.9e-3 at a = 100-132 in the Gamma driver.

## 2026-11-28 10:40 PST (lead of batch 42): prediction L0 (volume lapse with the Gamma driver, processors) before the run

Run to come: the 64^3, eight-per-cell, sigma1 = 0.014 box (data B-20261126-222552-2e44186, deck
`inputs/pop_gr_run.athinput` with the overrides of q0070's entry for the mesh and files) with
q0107's Gamma-driver overrides (shift_Gamma 0.75, shift_eta 1.0, shift and lapse advected) and
the lapse changed to the volume lapse (`z4c/lapse_harmonic=0`, `z4c/lapse_volume=0.3333333333333333`),
threaded release build core-v0.9 (`scratch/core/exe/core_nrpic_v09/athena_cpu_omp`), two threads,
to t = 21.916. Nothing of this configuration has been run by the track.
- L0 (scope G3 item 7): reaches t = 21.916 with no guard stop (exit 0, no pop.guard.txt).
  REFUTED by a guard stop or any non-finite field before t = 21.916.
- L0b (side prediction, not a criterion): the volume-averaged lapse <alpha>_V equals a within
  1e-3 at t = 8 (a = 25), as the conformal-time lapse does, because the two conditions agree on
  the homogeneous background; at t = 21 the minimum lapse in the box is below the conformal-time
  lapse run's (the volume lapse falls where matter collapses) [JUDGEMENT]. No 64^3 Gamma-driver
  partner with the conformal lapse exists, so L0b's second part is read against q0070 (zero shift)
  and stated as indicative only.
- Cost: q0070 took 794 cycles in 134 s on a card; on two threads I expect 30-120 min of wall time.

## 2026-11-28 10:58 PST (lead of batch 42): outcomes W5c (i)-(iii); which Weyl statistic the G3 scope admits

Runs: B-20261128-182958-99fdfb5 (weyl_gauge.py splitx, the four 256^3 dumps chosen by header time,
t = 12.000, 14.000, 18.000, 21.000; the sixteen 128^3 rows reused from B-20261128-084129-a0a5947,
each checked to be the same file; 1526-1593 s per 256^3 dump with four workers on a loaded disk)
and B-20261128-185702-62d5af1 (judge_w5c.py, judge_w5c.png looked at: three panels, median,
larger-lapse half, core-weighted mean; mesh ratio in green, gauge ratios at one and eight per cell
in blue and orange, all in amplitude; the grey band is the admission band 0.95-1.05 in power).
[VERIFIED by these runs]
- (i) HOLDS: the rows at t = 12 and 18 repeat W5's rows of the same files (14, 21) exactly
  (largest relative difference 0). W5's two rows at valid epochs were right; only its pairing was
  wrong.
- (ii) HOLDS: M(I_B) = 1.80 at a = 64 and 2.19 at a = 132 (2.00, 2.10 at a = 49, 100), against a
  gauge ratio of 0.84-0.92: the core-weighted invariant is not resolved at 128^3 (its mesh change is
  five to ten times its gauge difference) and is EXCLUDED from G3 (SCOPE_G3 item 3 rule).
- (iii) FAILS, not refuted: |M - 1| of the median 0.0089 (a = 64) and 0.0353 (a = 132), of the
  larger-lapse half 0.0104 and 0.0652; my bounds were 0.015 and 0.03 at both epochs, the
  refutation edge 0.05 for the median at a = 132. The bulk is resolved to 1 per cent at a = 64 and
  to 2-7 per cent in power at a = 132.
- Admission (rule fixed in the scope before this outcome: M at a = 132 within 0.95-1.05): the
  median (1.035) and the 90th percentile (1.012) are ADMITTED; the larger-lapse half (1.065), I_B
  and its core part are EXCLUDED.
- What the admitted median says about the gauge at a = 132, in amplitude: gauge difference at
  eight per cell 3.4 per cent (R8 = 0.933 in power), mesh change at one per cell 1.7 per cent
  (M = 1.035). So the gauge difference of the bulk invariant is about twice its mesh change: not
  shown to be truncation, not shown to be beyond it. At a = 100: gauge 2.1 per cent against mesh
  0.2 per cent in amplitude. [JUDGEMENT] The band strain's 36 per cent gauge dependence at a = 132
  is therefore almost all coordinate; the invariant bulk differs by at most about 3.4 per cent,
  which is the size of the gauge-independent statement G3 can make with this measure at 128^3.
  The mesh ratio was read at one per cell; the 256^3 member at eight per cell (M8) reads it at the
  sampling of G3.

## 2026-11-28 11:00 PST (lead of batch 42): L0 restarted on five threads

B-20261128-183546-b5c8d14 (two threads) reached cycle 48, t = 0.35, in 22 min (27 s per cycle;
its log: particle updates 7.6e4 per second, the particles dominate). Stopped with nrpic-run stop
when W5c freed four cores; the detached athena child did not get the signal from the wrapper and was
ended by its process id (it wrote rst/pop.00001.rst and exited). Its first rows: Kmax -1.84 at
t = 0.35, Mr 6.7e-5, Hr 1.8e-7 (nothing to judge yet). Restarted from t = 0 as
B-20261128-185816-4861ad2, five threads, same command otherwise; L0 and L0b stand as written at
10:40 and are judged on this run.

## 2026-11-29 01:05 PST (lead of batch 45): L0 judged (pointer)

L0 and L0b (prediction 2026-11-28 10:40) are judged in `../g3/scope_check/JOURNAL.md` entry 00:59
(read in B-20261129-085851-76a4214, figure read_l0.png looked at): L0 HOLDS (t = 21.916, exit 0, no
guard stop); L0b (i) holds (<alpha>/a = 1.0005 at t = 8); L0b (ii) REFUTED, indicative only
(alpha_min/a at t = 21: 0.874 with the volume lapse against 0.850 in the zero-shift q0070). The
inference of the entry 2026-11-28 10:58 that "the band strain's 36 per cent gauge dependence is
almost all coordinate" is withdrawn (scope/SCOPE_G3.md A4). Step-1 runs q0118-q0121 are queued
under this package (scope/SCOPE_G3.md A2, A10).

## 2026-12-01 04:39 PST (lead of batch 46): 256^3 data at eight per cell, I1-I4 judged; M8 queued

B-20261128-030420-33ccdca ended with exit 0 at 2026-11-29T22:00:26Z (run.log; `L=8 done in
154566 s`); closed with nrpic-run finish in this session. Outcomes against the entry 2026-11-27
19:02 (numbers from `$S/B-20261128-030420-33ccdca/gr_L8_n256/meta.json` and `id.json`):
- I1 HOLDS: mesh_modes_kept 146; sigma1_realized 0.01234302053198381 against 0.012343020531983813
  of the 128^3/8 ppc data B-20261124-135029-3fe13f6 (relative difference 3e-16).
- I2 HOLDS: max_hamiltonian_residual 3.28e-11 (< 1e-10); max_momentum_residual 6.699e-7 (the
  modes' value 6.69e-7).
- I3 HOLDS: N_particles 134217728 = 2^27; meta's mass_min/max_over_mean 0.99841/1.00116 (within
  2e-3 of one). The id.json fields of the same names (0.92705/1.11334, the per-particle rest mass
  over its mean) equal those of the 128^3/8 ppc data (0.92705/1.11333) and are not the quantity
  of I3; recorded so that a reader does not take them for a refutation.
- I4 HOLDS: 154566 s = 42.9 h on one core (30-55 h); no memory failure.
The data are one realisation with q0060 and the 128^3 members. M8 is queued now (task of batch
46 and HANDOFF of batch 45; scope/SCOPE_G3.md A10 puts M8 at step 3, and A10's last item keeps M8
whatever step 1 shows, so queueing it beside step 1 changes no decision of the scope).
Entry: q0060's deck and options exactly (dumps and restarts every 1.0 in t, 256^3 mesh in
128^3 blocks, Gamma driver 0.75, eta 1, shift and lapse advected), the two files of this run,
card build of release core-v0.9 (scope item 9; uniform mesh: the bytes of v0.8 and v0.10 for
this deck), chain, `--gpu-hours 20` (the refutation bound of item 9), priority 2, production,
preregistered at scope section 13. Disk: about 0.64 TB (22 particle dumps of 9.7 GB, Z4c dumps
75 GB as q0060, 22 restart files of about 16 GB); /data had 7.3 TB free at 04:37. Restarts every
1.0 in t are about 33 min of card time apart (12.2 card-h over 21.9 in t, mem_fit), longer than
the ten minutes of the machine rule; from release core-v0.7 a preempted segment writes a restart
on SIGTERM, which is what the chain relies on (as q0060 did) [JUDGEMENT; a failure of that write
for a 16 GB file inside 30 s is possible and would show as a lost segment in chain/events.log].
Predictions K1-K3 stand as written on 2026-11-27 19:02 (K1 peak card memory 40-48 GiB, a = 143
without a guard stop, K_max < 0 after t = 9; K2 band strain within 2 per cent of q0060 at every
common dump to a = 132; K3 halo counts above 100 m_N against q0060 within 2 sqrt(N) + 2 at
a = 64, 81, 100, 121, 132, the deliberate null). Added now, from scope G3-2 and A1: the exact
per-mode band power of M8 against q0107 (128^3, 8 ppc, same gauge) within 0.97-1.03 in amplitude
to a = 132; refuted above 5 per cent at any of a = 64, 100, 132, and then the mesh error is quoted
as that difference with no order. Card time E2' (replacing E2): 8.0-16.4 card-h (mem_fit band);
refuted above 20.

## 2026-12-02 19:41 PST (lead of batch 72): M8 judged against K1-K3 (2026-11-27 19:02), G3-2 and E2' (2026-12-01 04:39) (pointer)

Outcomes in `../g3/step2/JOURNAL.md`, entry 2026-12-02 19:40 (reader B-20261203-030511-ac62c8b):
K1 memory part failed as written (39.6 GiB against 40-48, not refuted), a = 143 without a guard stop
and K_max < 0 after t = 9 hold; K2 holds (M8/q0060 within 1.0e-4 at 21 common dumps); G3-2 holds
(M8/q0107 1.012, 1.011, 0.998 at a = 64, 100, 132; at most 0.021 off one to a = 132); E2' holds
(13.82 card-h); K3 not read (the catalogue run on 2^27 particles did not end in the session).

## 2026-12-05 09:28 PST (lead of batch 77): K3 of M8 read (pointer)

K3 (2026-11-27 19:02) HOLDS: counts above 100 m_N of M8 against q0060 9/8, 11/13, 14/15, 8/15, 11/22 at
a = 64-132, inside 2 sqrt(N) + 2 at every epoch (B-20261205-172713-4efb7a1 on catalogues
B-20261205-170615-ba105f2). The counts did not rise toward the 128^3 counts. Details, the merged-group
caveat and the first try lost to a pool worker: `../g3/step2/JOURNAL.md` entries 2026-12-05 09:06, 09:28.
