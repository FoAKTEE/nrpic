# JOURNAL of repro/gaps (Track E, batch 59): closing the gaps of the reproduction of paper B

Paper B = P1 = arXiv:2512.14649 (`kb-data/raw/arxiv/2512.14649/v2/src/PRD_v2.tex`), paper A = P0 =
arXiv:2401.08530 (`kb-data/raw/arxiv/2401.08530/v2/src/Stochastic_Inflation.tex`). Gap list:
`../../tensor/spec/AUDIT.md` sections 1, 2, 5 and its dated amendment; second check
`../../tensor/audit_check/CHECK.md`; ruling `coord/DECISIONS/0061-rulings-after-batch-48.md` item 2.
Values read off P1's figures are approximate and are not stored as data; the pixel readings quoted
here are those of run E-20261201-152248-5502b82 (`bands.json`, package tensor/audit_check).

## Entry 1 (2026-12-02 01:05 PST): plan and predictions, written before any run of this package

Four gaps, all on processors (0 card-hours), executables of release core-v0.12
(`.work/build_cpu_v12/src/athena`, serial) and the dumps that exist.

### G-A. Paper B's Figs. 2-6 at backreaction level 2 (P1's setting) from AL2S and AL2U

Runs read: AL2S (E-20261123-152119-38957ba, dumps 0-15, and its continuation E-20261124-131359-49afe29,
dumps 16-17, t = 0 to 8.5 every 0.5) and AL2U (E-20261123-153146-d965002, dumps 0-20, t = 0 to 10.44
every 0.52); both 256^3, level 2 with `noise_mode_eq = mesh` (branch build of decision 0031), same
seed as the level-0 runs; the dumps hold phi, Pi, chi, K, alpha, gt_ij, At_ij and NOT the
constraints. Reader: repro/figs' `dumppass.py` unchanged (Kt version 2), all 39 dumps. Figures with
repro/figs' `fig_contrasts.py` and `fig_spectra.py` unchanged, plus a comparison script of this
package (level 2 against the level-0 figures of RSF256/USF256 and the level-0 mesh runs AL0S/AL0U).

Predictions (refuted as stated):
- A1. One-point 68 per cent half-widths of delta phi/phi_b, delta K/K_b and R^NR at the last dump
  equal the level-0 values of RSF256 (2.88e-7, 2.86e-7, 2.28e-5) within 1 per cent and those of
  USF256 (R^NR 0.890, delta Pi/Pi_b 1.24e-2) within 2 per cent (level 2 acts at second order, Fig. 9:
  1e-4 in the power; the mesh mode equation changes the top-shell power by up to 1.7e-2, which moves
  a many-mode USR width by at most about half of that). Refuted if any differs by more than 3 per cent.
  Consequence predicted: the factor P1/ours of the audit (3.9-4.05 on the many-mode rows) is
  unchanged by level 2 within 3 per cent; level 2 does not close the real-space amplitude gap.
- A2. Timing as level 0: delta phi/phi_b reaches 95 per cent of its final width at N = 3.9 +- 0.1
  (SR), R^NR at 3.45 +- 0.1; USR delta phi/phi_b double feature (minimum near N = 3.05).
- A3. Spectra (Figs. 3, 5): Delta[R^NR] at N_f equals the level-0 spectrum of the same seed to 2e-2
  at every shell and to 2e-3 for k <= k_max/2; against the lockstep shell reference (`.modes`) the
  top shells depart by about the mesh-versus-shells control of RESULTS.md (1.3e-2 SR, 1.7e-2 USR).
  Refuted if a shell with k <= k_max/2 departs by more than 5e-3.
- A4. Fig. 6 (binned spectra of K, Kt, Q = sqrt(3 Kt_ij Kt^ij/2), bins = lattice shells with more
  than 10 modes as P1's caption, P1:559): SR Delta[K] flat at 1e-19 in P1's units at N_f (within
  5 per cent of RSF256's), Kt/K median 1.1-1.4 at N = 2-3.4 and below 1e-7 at N_f, Q < K at all
  injected shells from N of about 4.4; USR Delta[K] falls by 1e8-1e9 from its maximum, Kt/K above
  0.4 through N = 1-5.5, and the hierarchy Q < K returns after N of about 7 as at level 0 (statement
  S26 stays IN PART). Refuted if the level-2 medians differ from level 0 by more than 20 per cent at
  any common time before N_f, or if Q/K at N_f is above 1e-3 in USR.
- A5. The record means <|H|/[H]>, <|M|/[M]> (bottom panels; the dumps carry no constraints) equal
  level 0 within 1 per cent over the plateau (the audit check found L2/Z1 = 1.000008 at 64^3).

### G-B. Per-cell band of |H|/[H] of P1's Fig. 2 bottom panel (64^3 rerun with dumps)

Runs: the C64S set-up of the audit check (repro/scope's SR deck at 64^3, |n|^2 <= 64, k_max/dk = 8)
at P1's apparent amplitude, `noise_mode_scale = (2 pi)^(3/4)`, Z4c (S4d, repro/scope's deck) and BSSN
(B4d, tensor/audit_check's deck copy with `use_z4c = false`), to t = 2.2 (N = 2.17), dumps every
0.25 with the constraints and their magnitudes; release core-v0.12, one core each.

Predictions:
- B1. The records equal those of the audit check's S4 and B4 (E-20261201-152103-fae3aad, core-v0.10)
  byte for byte (no option of v0.11, v0.12 in the deck). Refuted by any differing byte.
- B2. Per-cell means of |H|/[H] equal the record means within 1e-12 relative (the F2 (a) test).
- B3. On the plateau N in [0.75, 2.0] the per-cell 68 per cent band of |H|/[H] lies near
  [1e-12, 2e-11] for S4d (RSF256's level-0 band 6.4e-14 to 1.3e-12 at 256^3, times 15.75) and a
  factor 3 higher for B4d (record ratio B4/S4 = 3.3); the P1 band read by eye in CHECK.md section 4
  (about 8e-12 to 4e-11) lies between S4d's and B4d's bands, as the record means do (8.4e-12, 2.8e-11
  against 2e-11). Refuted if P1's band lies wholly above B4d's or wholly below S4d's.
- B4. The box mean of H dominates the per-cell value in B4d (|<H>|/<|H|> above 0.9), less in S4d.

### G-C. The early ultra-slow-roll rows with more seeds (64^3, processors)

Runs: the USR deck of repro/scope at 64^3 with |n| <= 16 (as M64U and the audit check's U0-U2), to
t = 2.36, dumps 0-9, seeds 777003-777012 (ten more), core-v0.12 serial; read together with U0-U2
(E-20261201-152621-a6d5ea6, core-v0.10) by this package's reader (the audit check's `amp_rows.Dump`
contrast and half-width, unchanged).

Predictions (numbers of U0-U2: delta phi/phi_b 68 per cent half-width at N = 2.07: 8.61e-6, 6.02e-6,
6.29e-6; delta K/K_b at N = 1.81: 4.14e-7, 2.75e-7, 2.92e-7; P1 pixel 2.066e-5 at N = 2.0 and
9.43e-7 at N = 1.80, divided by (2 pi)^(3/4) = 3.9686: 5.21e-6 and 2.38e-7):
- C1. Over 13 seeds the delta phi/phi_b width at N = 2.07 has a mean of 6.5e-6 +- 0.6e-6 and a
  seed-to-seed standard deviation of 0.8e-6 to 1.5e-6 (relative 12-25 per cent); USF256's seed
  (U0) lies in the upper third.
- C2. P1/3.9686 lies inside the seed distribution: at most 2 standard deviations below the mean and
  above the smallest of the 13 seeds for both rows. Refuted if it is below the minimum of 13 seeds or
  more than 2.5 standard deviations from the mean in either row; then the early-USR deficit is not
  "of the size of the seed scatter" and the note's sentence must change.
- C3. The ratio delta phi/delta K varies by less than the widths themselves (both carry the same
  lowest modes): coefficient of variation of the ratio below half that of either width.
- C4. The time of the maximum of delta K/K_b stays between N = 1.55 and 1.81 for every seed (P1's
  peak near 1.75-1.8 is not explained by the seed); refuted if some seeds peak at 1.81 and others at
  1.55 (then it is realisation-dependent).

### G-D. Paper A's checks listed by the audit (section 2)

No run: the rows are those of `../equations/` (72 identities, run E-20261123-022009-a53e7ee; 17
misprints), `../langevin/README.md` (Figs. 1-4 of P0) and the tensor packages. Prediction: every row
keeps its verdict; the graviton rows of P0 are pointed to the tensor section (core-v0.11,
`../../tensor/check/CHECK.md`), not to paper B.

### Cost and disk

Pass: 2 workers, about 60 min wall, 2 cores, outputs about 0.1 GB (npz). G-B: 2 cores x 33 min,
dumps 2 x 9 x about 55 MB = 1 GB. G-C: 10 runs x 34 core-minutes, 2 at a time in three registered
runs, dumps 10 x 10 x about 36 MB = 3.6 GB. Nothing is deleted.

## Entry 2 (2026-12-02 01:20 PST): outcome of G-A, paper B's Figs. 2-6 at level 2

Runs: dump pass E-20261202-090222-cd19618 (repro/figs' `dumppass.py` unchanged, all 39 dumps of
AL2S + continuation and AL2U, 2 cores, 15 min); figure runs E-20261202-091758-00c1ad4 (first) and
E-20261202-091945-cb0f654 (second: P1's 100 per cent bands read as (max - min)/2, wider y range of
the medians panel; every other output byte-equal in content). Figures looked at: `fig/fig_l2_compare.png`,
`fig2_l2_sr_contrast.png`, `fig5_l2_usr_spec_ratio.png`, `fig6b_l2_usr_Kspec.png` (the others opened
as well; same layout as repro/figs' level-0 figures). Numbers: `fig/compare_l2.json`.

- A1 HELD (by far). 68 per cent half-widths, level 2 over level 0 (RSF256, USF256: release, shells) at
  the last dump: SR delta phi 1.00007, delta Pi 1.0010, delta K 1.00007, R^NR 1.00012; USR 1.0004 for
  all four. Largest |ratio - 1| over all common dumps after N = 0.5: SR 1.3e-4 to 1.4e-3 (delta Pi),
  USR 4.6e-4 to 1.0e-3 (delta Pi). The predicted bound was 1 to 2 per cent. Consequence held: the
  audit's rows with level-2 widths give P1 (pixel) / ours = 3.89-3.98 (SR delta Pi before entry),
  3.48-3.50 (SR end, 68 per cent), 3.75-3.76 (SR end, 100 per cent), 3.94, 3.94, 4.06 (USR end: delta Pi,
  R^NR 68 and 100 per cent), 2.16-2.64 (USR early, interpolated between dumps 0.5 e-folds apart).
  Level 2 does not touch the amplitude factor.
- A2 HELD. N95 of delta phi/phi_b 3.912 and of R^NR 3.435 in SR, identical to level 0 (same dumps).
  USR double feature present (figure); the USR N95 of R^NR is 8.01 against 7.77 at level 0, the
  dump spacing (0.52 against 0.26 in t), not the run.
- A3 HELD. Delta[R^NR] at N_f, level 2 over level 0 on the mesh (AL0S, AL0U): largest 7.9e-5 (SR),
  7.0e-4 (USR), as Fig. 9 of RESULTS; over the release on shells (the level-0 Figs. 3, 5): 1.35e-2
  and 1.65e-2 at the top shells, 3.5e-4 and 1.9e-4 for k <= k_max/2. NR over the lockstep shell
  reference: 1.72e-2 and 2.15e-2 at the top shells, 4.6e-4 and 4.0e-4 for k <= k_max/2; NR over MS
  within 3/sqrt(count) at 99.68 and 99.71 per cent of the shells. Unpredicted, explained by a run
  that could have failed: the per-mode relative rms against the shell reference is 0.114 (SR) and
  0.113 (USR) at level 2 and the same at level 0 on the mesh (AL0S 0.114, AL0U 0.113), against
  7.9e-4 for RSF256 on shells: it belongs to the mesh mode equation (per-wave-vector stencil
  frequency, phases drift against the shell reference while shell powers agree), not to level 2.
- A4 HELD. Fig. 6 at level 2 with P1's binning (shells with more than 10 modes): medians over the
  injected shells of Kt/K, Q/K and Delta[K] equal level 0 within about 1 per cent at every common time
  (SR N = 1.49, 1.98, 3.44, 8.10: Kt/K 0.703, 1.10, 1.41, 4.38e-8 at both levels; Q/K at N_f 1.516e-9
  against 1.514e-9; Delta[K] at N_f 9.44e-20 against 9.42e-20 in P1's units; USR N = 2.05, 3.55, 5.53,
  8.01, 10.0: Kt/K 1.10, 1.17, 3.31, 0.0165, 3.61e-6 at both; Q/K at N_f 9.40e-7 against 9.43e-7). USR
  Delta[K] falls from its maximum by 5.7e8 (median) against 7.1e8 at level 0; the maximum is sampled
  by the dumps (every 0.52 against 0.26 in t) [JUDGEMENT]. The USR hierarchy returns after the
  plateau at level 2 as at level 0 (S26 stays IN PART).
- A5 HELD. Records over the plateau N in [0.75, 2.0], level 2 over level 0 (median, largest
  deviation): <|H|/[H]> 1.0000046 / 4.8e-4 (SR, RSF256), 1.00000002 / 7.8e-5 (USR, USF256);
  <|M|/[M]> 1.00005 / 5.8e-4, 1.00002 / 1.2e-4; the same against AL0S/AL0U. The level-2 dumps carry
  no constraint fields, so the per-cell bottom panels exist at level 0 only (G-B covers them at 64^3).

## Entry 3 (2026-12-02 01:23 PST): prediction for Fig. 1 at level 2 (before the run)

AUDIT.md section 1 proposed M64S/M64U at level 2 on processors for Fig. 1. The 256^3 level-2 runs
already carry the box means in their records, so `scripts/fig1_l2.py` compares <phi>, <Pi>, <K>,
<alpha> of AL2S/AL2U with RSF256/USF256 (and AL0S/AL0U), matched by cycle. Prediction: the box means
differ at second order in the noise, |ratio - 1| below 1e-8 for <phi>, <K>, <alpha> and below 1e-6
for <Pi> (whose relative perturbation is largest) over the whole run; then P1's Fig. 1 at level 2 is
our level-0 Fig. 1 (Friedmann within 1e-11 in SR, 4.6e-5 in eps1 for USR) to those bars. Refuted if
any box mean differs by more than 1e-6 relative.

Outcome (run E-20261202-092210-b19359b, `fig/fig1_l2.png` looked at): HELD. Over all 1387 (SR) and
1703 (USR) common cycles the box means of the level-2 runs equal level 0: SR <phi>, <Pi>, <K> within
6.7e-16 of RSF256 (round-off; <alpha> identical); USR <phi> within 1.1e-12, <K> within 3.3e-16 and
<Pi> within 4.2e-8 of USF256 (1.7e-10 of AL0U, so most of the 4.2e-8 is the mesh mode equation, not
the level), the difference growing through the USR phase. P1's Fig. 1 at level 2 is our level-0
Fig. 1 at these bars, on the 256^3 lattice (P1's file name says 64^3; the level-0 64^3 comparison
with the Friedmann integration stands as before).

## Entry 4 (2026-12-02 01:45 PST): outcome of G-B, the per-cell Hamiltonian band of P1's Fig. 2

Runs: S4d, B4d (E-20261202-090228-7f3456d, 2 cores, 33 min, 1.3 GB of dumps); reading
E-20261202-094043-618bf10 (`fig/fig_hband.png` looked at, `fig/hband.json`).

- B1 HELD: the records `sr.sf.con.hst` and `sr.sf.hst` of S4d and B4d (core-v0.12) equal those of the
  audit check's S4 and B4 (core-v0.10, E-20261201-152103-fae3aad) byte for byte.
- B2 HELD: per-cell means of |H|/[H] equal the record within 3.2e-12 relative at every dump.
- B3 HELD. Plateau N in [0.75, 2.0], per-cell 68 per cent band of |H|/[H] at P1's apparent amplitude:
  Z4c (S4d) 1.03e-12 to 1.55e-11 (median 4.5e-12), BSSN (B4d) 8.7e-12 to 4.6e-11 (median 2.1e-11).
  The level-0 256^3 band of RSF256 times (2 pi)^(3/2) is 1.76e-12 to 1.81e-11, i.e. the 64^3 Z4c band
  stands for the 256^3 one within a factor 1.7 at the lower edge and 1.2 at the upper. P1's band,
  read by eye from its figure file (this package): about 4e-12 to 3e-11 (geometric middle 1.1e-11);
  the audit check's eye reading (CHECK.md section 4): about 8e-12 to 4e-11. With my reading P1's band
  lies between the two formulations (its middle 2.7 times Z4c's, 0.55 times BSSN's); with the audit
  check's reading it nearly coincides with BSSN's. Neither reading lies outside the pair. The 95, 99
  and 100 per cent edges follow the same order (fig_hband). The first-order per-cell |M|/[M] band at
  P1's amplitude is 5.0e-6 to 3.6e-5 (Z4c) and 7.7e-6 to 3.4e-5 (BSSN), against P1's band read by
  eye at about 6e-6 to 3e-5 on the same span.
- B4 HELD in part: the box mean of H dominates both (|<H>|/<|H|> 0.976 for Z4c, 0.9999 for BSSN over
  the plateau); I predicted "less in S4d", and it is less, but still dominant.

What this establishes [VERIFIED for our runs; JUDGEMENT for P1's band, read by eye]: the per-cell
band of P1's Fig. 2 bottom panel is reproduced after the factor (2 pi)^(3/2) within the Z4c-BSSN
bracket of our own code, as the record means were (B8c); our band at P1's amplitude is a narrow band
around the box mean, which is what P1's figure shows (a band about one decade wide). Which formulation
P1's runs correspond to stays open (P1:483 against P1:477, 645-690). Decision 0069: H/[H] here is of
second order in the noise; it holds for the first-order kick.

## Entry 5 (2026-12-02 01:50 PST): outcome of G-D, paper A's rows

No run. The rows of `RESULTS.md` A1-A11 restate, with their run ids, the verdicts of
`../equations/` (E-20261123-022009-a53e7ee) and `../langevin/README.md` (E-20261123-021043-d00a314,
analysis E-20261123-021843-813759b); prediction HELD: every row keeps its verdict. Two rows of the
audit's section 2 (P0's graviton sources, P0:734-781, and the scalar-tensor competition, P0:780) are
paper A's derivations that paper B leaves to future work: they point to the tensor section
(release core-v0.11, `../../tensor/check/CHECK.md`, gate G2T for the first order only, decision 0065)
and carry no verdict of this reproduction.

## Entry 6 (2026-12-02 02:30 PST): outcome of G-C, the early ultra-slow-roll rows over ten seeds

Runs: U3-U6 (E-20261202-090231-ad63ace), U7 (E-20261202-092220-3f13620), U8-U9
(E-20261202-094245-f5cf6c9), core-v0.12 serial, 64^3, |n| <= 16, to t = 2.36, 34-50 core-minutes each
(the machine's load rose to 90 during the runs), 3.5 GB of dumps; with U0-U2 of the audit check
(E-20261201-152621-a6d5ea6, core-v0.10). Reading: E-20261202-102406-c8cbd5b (`fig/fig_seeds.png`
looked at, `fig/seeds.json`); an interim reading over six seeds, E-20261202-100501-2fbc6a1, is
superseded. Only 10 of the 13 planned seeds ran (the owner's 16 cores were shared with other helpers).

- C1 HELD. delta phi/phi_b 68 per cent half-width at N = 2.07 over ten seeds: mean 6.55e-6, standard
  deviation 0.94e-6 (14 per cent), median 6.16e-6, range 5.80e-6 to 8.61e-6; U0, USF256's seed, is
  the largest of the ten (at N = 1.81 and 2.31 as well). delta K/K_b at N = 1.81: mean 3.06e-7,
  standard deviation 0.50e-7 (16 per cent), median 2.84e-7, range 2.65e-7 to 4.14e-7 (U0 largest);
  at N = 1.55: mean 3.04e-7, range 2.59e-7 to 4.20e-7. The distribution is skewed: eight seeds lie
  within 5.8-6.8e-6 (delta phi), two above (U6 7.8e-6, U0 8.6e-6).
- C2 REFUTED as written. P1 (pixel) / (2 pi)^(3/4) lies below every one of the ten seeds in every
  early row: delta phi 5.21e-6 at N = 2.0 (0.85 of the median, 0.90 of the smallest seed), 4.74e-6
  at 1.73 and 5.00e-6 at 2.30 (likewise below all); delta K 2.29e-7 at 1.55 and 2.38e-7 at 1.80
  (0.81 and 0.84 of the median, 0.89 and 0.90 of the smallest). In standard deviations of the ten
  seeds it is 1.35-1.58 below the mean (1.6-1.7 without U0; 2.1-2.4 in the robust spread from the
  median absolute deviation). The prediction said "above the smallest seed"; it is not.
  What this establishes [VERIFIED for our ensemble; JUDGEMENT for the comparison with P1's reading]:
  the early USR rows sit at the lower edge of our realisation scatter or just below it; ten
  realisations make a value below all of them a one-in-eleven event if P1's run were one more
  draw from the same ensemble, so the rows neither confirm nor exclude "the realisation" as the
  cause, and the note may no longer say "about the seed-to-seed scatter" without "at its lower
  edge". The factor itself is pinned by the many-mode rows (3.92-4.05); a factor of 4.05 instead of
  3.97 would move these rows 2 per cent further down.
- C3 HELD. The ratio delta phi / delta K at N = 1.81 is 20.35 with a seed-to-seed spread of 1.2 per
  cent, against 15 and 16 per cent for the two widths: both widths carry the same lowest modes.
  P1's ratio at the same time (pixel, 1.88e-5 / 9.46e-7 at N = 1.73) is 19.9, inside 2.2 per cent.
- C4 REFUTED as written. The maximum of delta K/K_b falls on the dump at N = 1.55 for three seeds
  (U0, U2, U6, the three largest) and at N = 1.81 for seven; the dumps are 0.26 e-folds apart. The
  peak time is realisation-dependent at that resolution, and P1's peak near N = 1.75-1.8 (read) is
  what seven of our ten seeds show. The audit check's "not explained: the timing of the delta K
  peak" is answered by the realisation, at the dump resolution.
- Decision 0069 does not apply here: these are first-order widths.

## Entry 7 (2026-12-02 02:35 PST): the note's verdict table, compiled in a scratch copy

`note/note.patch` (against `../note/manuscript/main.tex` at d5acdbc71; applies cleanly, `patch
--dry-run`) replaces the verdict table by two tables (Paper II, Paper I) with the four classes,
rewrites the verdict paragraph of the Discussion, names both tables in the appendix sentence,
replaces the three-seed sentence of Sec. III E and adds one sentence there (level 2) and one in Sec.
III G (per-cell band). Compiled in `scratch/E-stoch-inf/tmp/note_gaps/` (a copy, not the
package's note; inlined version `main_inlined.tex`): 41 pages as before, no undefined reference; pages
6, 20, 24 and 25 looked at (the one-point paragraph, the Discussion, both tables, each table on one
page after splitting; the first version of the single table ran off its page). The numbers new to
the note are in `note/ledger_rows_gaps.csv` with their runs; the note's ledger script was not run
(the ledger belongs to the note's owner). This package may not write `../note/` nor
`../figs/RESULTS.md`; both changes are requests in README.md.
