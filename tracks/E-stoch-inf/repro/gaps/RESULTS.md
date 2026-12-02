# The reproduction of papers B and A, figure by figure (state of 2026-12-02, batch 59)

Paper B = P1 = arXiv:2512.14649 (`kb-data/raw/arxiv/2512.14649/v2/src/PRD_v2.tex`, cited P1:<line>),
paper A = P0 = arXiv:2401.08530 (`kb-data/raw/arxiv/2401.08530/v2/src/Stochastic_Inflation.tex`, cited
P0:<line>). This table replaces the verdict table of `../figs/RESULTS.md` section 1 (state of
2026-11-24) with the gaps of `../../tensor/spec/AUDIT.md` closed where processors and existing dumps
can close them (JOURNAL.md of this package, entries 1-7). Values read off a published figure are
approximate (pixel readings: run E-20261201-152248-5502b82 of package tensor/audit_check; readings by
eye are marked "read") and are stored as data nowhere. Nothing here is a statement about the authors'
code; where only the authors could settle a question, the row says so.

Verdicts:
- **REPRODUCED**: agrees by the stated measure, numbers and run ids given.
- **SHAPE**: reproduced in shape and timing; the stated part (an amplitude, a level) is not.
- **FACTOR**: reproduced in amplitude after dividing P1's real-space value by the convention factor
  (2 pi)^(3/4) = 3.969 per order in the amplitude ((2 pi)^(3/2) = 15.75 for a second-order quantity):
  the ratio between the real-space prefactor printed in the draw recipe P1 cites (arXiv:2502.06783,
  main_V2PRD.tex:881; P1 cites it at PRD_v2.tex:486) and the normalisation of P1's own spectrum
  (`../../tensor/audit_check/CHECK.md` section 1; decision 0061 item 2). Whether P1's runs used that
  prefactor is not stated in P1.
- **NOT**: not reproduced; why, and what it would take.
- Tensor rows: **not in paper B (its future work); see the tensor section** (`../../tensor/`,
  release core-v0.11, check `../../tensor/check/CHECK.md`, gate G2T signed for the first order only,
  decision 0065).

Decision 0069 applies to every row marked (2nd): the quantity is of second order in the scalar
sector, and the first-order formalism of both papers does not fix it; the baseline here is the
first-order kick (option absent), and the row holds for that completion only.

Level of the backreaction: P1's runs are level 2 (P1:487, 520). Our level-0 runs (RSF256, USF256,
release) and level-2 runs (AL2S, AL2U, branch build of decision 0031, mesh mode equation) give the
same Figs. 1-6 within the numbers of rows B1-B6 (JOURNAL entries 2, 3), so every row below holds at
both levels unless it says otherwise.

## Paper B (P1)

| # | P1 item | Verdict | How close (numbers) | Runs | Gap left, and what it would take |
|---|---|---|---|---|---|
| B0 | Table I, scenarios (P1:400-426) | REPRODUCED | parameters and fixing; H*, eps1, eps2 at N* by two integrators | E-stoch-inf-20261115-122806-ef0d039, E-20261119-143905-f2bcde3 | P1's e-fold spans "~8", "~10" are taken as integers (P1's axes end near 7.65 and 9.6, read) |
| B1 | Fig. 1, mean rolls (P1:428-442) | REPRODUCED | 64^3, level 0, against our Friedmann integration: SR max \|V/V_F - 1\| 9.8e-13, \|eps1/eps1_F - 1\| 6.3e-12; USR 1.1e-9, 4.6e-5. Level 2 (P1's setting) at 256^3: box means equal level 0 within 6.7e-16 (SR) and 4.2e-8 (USR <Pi>; 1.7e-10 against level 0 on the mesh) | E-20261123-020704-2b99463; level 2: E-20261202-092210-b19359b | none (level 2 at 64^3 not run: the 256^3 comparison bounds it) |
| B2a | Fig. 2, SR contrasts: shape and timing (P1:444-449, 522) | REPRODUCED | delta phi/phi_b reaches 95 per cent of its final width at N = 3.91, R^NR at 3.44 (P1 "3.5-4"), at level 0 and level 2 alike; Gaussian 100/68 ratios 4.97-5.0; level 2 / level 0 widths 1.0001 at N_f (largest departure 1.4e-3, delta Pi) | RSF256 dumps E-20261124-225826-0bf3842; level 2: E-20261202-090222-cd19618, E-20261202-091945-cb0f654 | none |
| B2b | Fig. 2, SR field amplitudes | FACTOR | P1 (pixel) / ours, level 2: delta Pi/Pi_b before entry 3.89-3.98 (many modes); end-time 68 per cent widths 3.48-3.50 and 100 per cent 3.75-3.76 (few long modes: realisation) | as B2a; P1 readings E-20261201-152248-5502b82 | none beyond the factor; the end-time rows rest on a few long modes |
| B2c | Fig. 2, bottom panels, per-cell \|H\|/[H] (2nd) | FACTOR within the formulation bracket | at P1's apparent amplitude (scale (2 pi)^(3/4)), 64^3, N in [0.75, 2]: 68 per cent band Z4c 1.0e-12 to 1.5e-11, BSSN 8.7e-12 to 4.6e-11; P1 read by eye about 4e-12 to 3e-11 (audit check's reading 8e-12 to 4e-11): between the two, as the record means (B8c); the box mean dominates (share 0.976 Z4c, 0.9999 BSSN); RSF256's 256^3 band x (2 pi)^(3/2) = 1.8e-12 to 1.8e-11 shows the 64^3 band stands for 256^3 within a factor 1.7 | E-20261202-090228-7f3456d (runs, records byte-equal to E-20261201-152103-fae3aad), E-20261202-094043-618bf10 | which formulation P1's runs correspond to (P1:483 against P1:477, 645-690) |
| B2d | Fig. 2, bottom panels, per-cell \|M\|/[M] | FACTOR | at P1's amplitude: 68 per cent band 5.0e-6 to 3.6e-5 (Z4c), 7.7e-6 to 3.4e-5 (BSSN); P1 read by eye about 6e-6 to 3e-5 | as B2c | none |
| B3 | Fig. 3, SR spectra (P1:451-456) | REPRODUCED | level 0: NR over the realisation's linear power within 1.0e-4 for k <= k_max/2, 5.2e-3 at every shell; NR/MS within 3/sqrt(count) on 99.6 per cent of 3395 shells. Level 2: within 3.5e-4 of level 0 for k <= k_max/2, 1.35e-2 at the top shells (mesh against shell mode equation); 99.7 per cent within 3/sqrt(count) | RSF256 (as B2a); level 2 as B2a | top shells 1e-3 to 2e-2: continuum k^2 against stencil (A19); closes only with a per-wave-vector stencil reference |
| B4a | Fig. 4, USR contrasts: shape and timing (P1:458-463, 532-534) | REPRODUCED | double feature of delta phi (8.0e-6 at N = 2.3, 2.9e-6 at 3.05, 4.7e-6 at 4.5), delta K decays by 5e5, R^NR frozen after N = 9 (width constant to 5e-4); level 2 / level 0 widths 1.0004 at N_f (largest 1.0e-3) | USF256 E-20261124-130628-6790851; level 2 as B2a | none |
| B4b | Fig. 4, USR late amplitudes | FACTOR | P1 (pixel) / ours at the end, level 2: delta Pi/Pi_b 3.94, R^NR 68 per cent 3.94, R^NR 100 per cent ((max-min)/2) 4.06 | as B4a | none |
| B4c | Fig. 4, USR early amplitudes (N = 1.5-2.3) | SHAPE (amplitude after the factor: NOT reproduced within the realisation scatter) | sixty seeds at 64^3 (\|n\| <= 16; ten of repro/gaps and fifty of repro/seeds on release core-v0.12, seed U3 reproduced byte for byte first): delta phi/phi_b at N = 2.07 mean 6.71e-6, sd 0.76e-6 (11 per cent), median 6.55e-6, range 5.50-8.61e-6. P1 (pixel) / (2 pi)^(3/4) = 5.21e-6 lies below all sixty (0.95 of the smallest, 0.80 of the median, 2.0 sd below the mean), and so does every early row (delta phi at N = 1.81 and 2.31, delta K at 1.55 and 1.81: 0.91-0.96 of the smallest seed, 0.74-0.81 of the median), at the factors 3.89 and 4.06 as well. The five rows are one statistic of a realisation (ln-width correlation >= 0.994 over the seeds); their joint statistic J for P1 lies below all sixty too. Rank among the fifty new seeds: below all fifty, two-sided p = 0.039 (Clopper-Pearson 95 per cent upper bound on the fraction of seeds below P1: 0.071 of fifty, 0.060 of sixty); a Gaussian field with the seeds' own shell power puts the probability below P1 at 0.0009 (primary row) and 0.0011 (J), bootstrap 90th percentiles 0.0026 and 0.0038. Ratio delta phi / delta K 20.29 +- 1.2 per cent (P1 19.94). The delta K peak falls at N = 1.55 for 29 seeds and 1.81 for 31 (P1 near 1.75-1.8, read) | seeds E-20261201-152621-a6d5ea6 (U0-U2), E-20261202-090231-ad63ace, E-20261202-092220-3f13620, E-20261202-094245-f5cf6c9 (U3-U9), E-20261202-145502-9471150 (U10-U59); byte check E-20261202-145446-a2ff8e4; reading E-20261202-200154-f31d3d2 (figures E-20261202-201630-d56be7c); Gaussian field E-20261202-142107-4194f4f (ten seeds, the prediction), E-20261202-200120-0032b06 (sixty) | not a realisation effect: after the factor P1's early widths are 0.74-0.81 of our median, i.e. P1/ours = 2.9-3.2 at N = 1.5-2.3 against 3.9-4.06 on the many-mode late rows. What sets them is open [JUDGEMENT, untested]: P1's initial slice (P1:488 item iii) is not ours and the early widths carry the first modes to enter, whose amplitude the slice sets; or a prefactor that differs between P1's initial draw (P1:487 item ii) and its sources. What would decide: our slice with the kicks off (the share of the early width the slice carries; one 64^3 run, 35 core-minutes), a run with P1's slice procedure (core work), or the authors |
| B4d | P1:534 "R^NR ~ 10 for the furthest outliers" | FACTOR (text and figure differ) | ours max \|R^NR\| 4.57 (4.51 as (max-min)/2) at N_f; x 3.97 = 18.1 against P1's own Fig. 4, 18.27 (pixel); P1's text says ~10 | USF256; P1 reading as B2b | P1's text and its figure differ by a factor two; only the authors can say which is meant |
| B5 | Fig. 5, USR spectra (P1:465-470, 536) | REPRODUCED | NR/linear within 5.0e-3 at every shell (3.6e-4 for k <= k_max/2); Delta(k_max) = 1.0 (MS 1.016); second-order shelf near 1e-8 above k_max as P1's; level 2 within 1.9e-4 of level 0 for k <= k_max/2 | USF256; level 2 as B2a | top shells as B3 |
| B6 | Fig. 6, appendix: binned Delta[K], Delta[Kt], Delta[Q], Q = sqrt(3 Kt_ij Kt^ij/2), shells with more than 10 modes (P1:549-561) | REPRODUCED (Q: 2nd) | SR: Delta[K] flat at 9.4e-20 in P1's units at N_f (P1 read: 1e-19), frozen (0.998 of its N = 5.3 value); Kt/K median 0.70 (N = 1.49), 1.10 (1.98), 1.41 (3.44), 1.1e-4 (5.34), 4.4e-8 (8.10); Q/K 1.5e-9 at N_f. USR: Delta[K] falls from its maximum by 5.7e8-7.1e8 (dump sampling); Kt/K 1.10, 1.17, 3.31, 0.0165, 3.6e-6 at N = 2.05, 3.55, 5.53, 8.01, 10.0; median Delta[Kt] 6.5e-32 at N = 8.01 (P1 read: about 3e-32 at 7.95). Level 2 equals level 0 within about 1 per cent at every common time | RSF256, USF256 Kt passes E-20261124-141807-8352509, E-20261124-172949-8b2255b; level 2 E-20261202-091945-cb0f654 | none for the figure |
| B6s | P1:572, "no such hierarchy in the USR case" (statement S26) | SHAPE | true in ours over the span of P1's Fig. 6 (to N about 7): Q below K on at most 64 per cent of the shells for N = 0.26-5.0 and 6.5-7.0; after the plateau the hierarchy returns (Q/K median 9.4e-7 at N_f, level 0 and level 2) | as B6 | beyond the end of P1's figure (7.95); not a contradiction |
| B6t | Fig. 6 with the transverse projector, scalar-induced tensor power (P1:562) | not in paper B (its future work); see the tensor section | | | decision 0065: no non-linear tensor statement before its six points |
| B7 | Fig. 7, spectral convergence (P1:754-758) | REPRODUCED (floor: 2nd) | max over 44 shells 3.2e-3, 6.2e-5, 1.0e-6, 3.7e-7 for 32^3-256^3; monotone; the floor near 1e-7 at the lowest shells of 128^3 and 256^3 is the second order of the field (halves at half the amplitude) | C32S-C128S (E-20261123-020704-2b99463), CL256S (E-20261123-090727-4b6e5a5 + E-20261124-130952-4be980b); floor E-20261125-115344-a22128b, E-20261125-151222-d5a5f2f | none |
| B8a | Fig. 8, constraint convergence: shape (P1:761-773) | REPRODUCED | plateau, decay after the entry, USR late rise of M, convergence 32^3-256^3 (plateau ratios 0.99-1.17 from 64 to 256) | C-series and CL256S/U (as B7) | none |
| B8b | Fig. 8, level of <\|M\|/[M]> (first order) | FACTOR | ours 5.3e-6 x 3.97 = 2.1e-5; our run at P1's amplitude 2.06e-5 (Z4c) and 2.09e-5 (BSSN); P1 read 1.5-2e-5 | E-20261201-152111-b18ce53, E-20261201-152103-fae3aad | none |
| B8c | Fig. 8, level of <\|H\|/[H]> (second order) | FACTOR within the formulation bracket (2nd) | ours at P1's amplitude: Z4c 8.4e-12, BSSN 2.8e-11; P1 read 2e-11 lies between (2.4 above Z4c, 1.4 below BSSN) | E-20261201-152103-fae3aad, E-20261201-155334-cd44000 | which formulation P1's runs correspond to is not settled by P1's text (CCZ4 with damping off, P1:483; BSSN equations in the appendix); P1's initial slice (P1:488 item iii) is not ours |
| B9a | Fig. 9, ablation, USR level 2 - level 0 (P1:777-781) | REPRODUCED (2nd) | rms 1.0e-4, rising to 7.0e-4 at the top shells; P1's orange curve read 1e-5 to 1e-3 | AL0U, AL2U (E-20261124-133251-42e8aab) | none |
| B9b | Fig. 9, SR level 2 - level 0 | REPRODUCED (2nd) | max 7.9e-5 at the lowest shells, rms 1.5e-5; P1's red curve read about 5e-5 falling to 1e-6..1e-5 | AL0S, AL2S (E-20261124-213029-e937f69) | none |
| B9c | Fig. 9, level 1 - level 0 | NOT (SR) | ours rises from 5e-10 to 6.6e-7 one-signed (both builds); P1's SR blue curve stays near 1e-9 to 1e-8 (read) | RL1, UL1, AL1S, AL1U (as B9a) | a scheme difference of level 1; request to core (repro/figs RESULTS section 6) still open |
| B9d | P1:520, backreaction "<~ 1e-4 for all scales" | SHAPE | SR within 1e-4 at every shell; USR above 1e-4 at the top shells, as P1's own orange curve | as B9a, B9b | P1's text and figure differ; ours agrees with the figure |
| B10 | P1:541, flipped sign gives first order (H/[H] ~ 1e-5, M/[M] ~ 1) | SHAPE | first order in both scenarios (H ratio over the proper run >= 1.4e3; M/[M] up to 0.22 SR, 0.50 USR); our H/[H] up to 9.9e-8 and 1.3e-7, a hundred times below P1's ~1e-5; the factor explains four of the hundred | RNC256 (+ E-20261124-130629-61fe0b0), U256nc E-20261122-190341-0419be6 | P1 does not state which sign or field it flipped nor where it reads 1e-5; only the authors can say |
| B11 | P1:539, H/[H] at the next order (~1e-10), then damped | REPRODUCED (SR), SHAPE (USR) (2nd) | SR per cell: 99.5th percentile 1.78e-10 at the end of the entry, damped by 2.7e3 to N_f; USR per cell at most 2.4e-11 | RSF256 (as B2a), USF256 | USR level a factor 4 below; see B2c and B8c |
| B12 | P1:539, noise in R of maximum amplitude ~1e-5 during entry | REPRODUCED | SR 68 per cent half-width of R^NR 1.6e-5 to 2.3e-5 during the entry | RSF256 | P1's own Fig. 2 shows 8e-5 (B2b); the text matches our normalisation |
| B13 | P1:534, USR from N ~ 3.5 until ~ 8 | REPRODUCED as P1's Fig. 1 shows it | eps2 > 3 from N = 2.52 to 6.55 | M64U | P1's text is about one e-fold later than its own Fig. 1 |
| B14 | P1:536, Delta[R] up to ~0.1-1, agreement with the linear spectrum | REPRODUCED | Delta(k_max) = 1.0 (MS 1.016); NR/linear within 5e-3 | USF256 | none |
| B15 | P1:693 and P1:562, graviton sources and scalar-induced tensors | not in paper B (its future work); see the tensor section | | | |

## Paper A (P0): the checks the audit lists

| # | P0 item | Verdict | How close (numbers) | Runs | Gap left |
|---|---|---|---|---|---|
| A1 | Stochastic ADM and BSSN sources, zero sources of the metric and of the constraints, all gauge families (P0:561-700, appendix C) | REPRODUCED (symbolic) | 72 identities hold; 17 misprints of the two papers found and checked (`../equations/ERRATA.md`) | E-20261123-022009-a53e7ee | none |
| A2 | Fig. 1, Langevin paths in the uniform-field gauge (P0:840-855) | REPRODUCED in the Ito reading | std alpha at N_b = 4, 5, 6: 0.1168, 0.1365, 0.1207 (seed 1) against 0.117, 0.133, 0.121 (read); std N 0.0425, 0.1498, 0.1853 against 0.042, 0.150, 0.190 | E-20261123-021043-d00a314, analysis E-20261123-021843-813759b | only on the Euler-0.01 background (A6) |
| A3 | Fig. 2, skewness and kurtosis | REPRODUCED in the Ito reading; SHAPE in the Stratonovich reading | median kappa3(alpha) over N_b in [4.5, 6]: 1.04-1.14 over three seeds (P0 read ~1.1); Stratonovich 1.59 | as A2 | single-time kurtosis of alpha rests on a few paths near blow-up |
| A4 | Figs. 3, 4, distributions and their logarithms | REPRODUCED in the Ito reading | KDE peaks within a few per cent of the read values; straight right tails from N_b = 4 | as A2 | none |
| A5 | P0:836, "Stratonovich evolver" | NOT as printed | the figures follow the Ito reading; the converged Stratonovich widths are 8-20 per cent wider at N_b = 4-6 | as A2 | which integrator and reading the authors' tool applied: only the authors can say |
| A6 | P0:842, slope reached near N_b = 3.04 | REPRODUCED only with the forward-Euler background at step 0.01 (3.0435) | the converged background stops on the plateau at phi = 9.06402, above phi_c | as A2 | none (closed form in `../langevin/README.md`) |
| A7 | P0:817, Ito term alpha^3 <S^2> | NOT as printed: alpha^5 | computer algebra and a Monte Carlo test (ERRATA E15) | E-20261123-022009-a53e7ee | the printed alpha^3 is used where the figures are reproduced |
| A8 | P0 appendix D, noise amplitude valid in SR and USR (P0:838, 1072) | NOT as printed in USR | the USR amplitude from P0's own window is smaller by sigma^2/3 (ERRATA E14); SR close to one | E-20261123-022009-a53e7ee | the figures are reproduced with the printed amplitude, as stated |
| A9 | P0:871-875, noise off at 6, alpha^3 set to 1, exponential tails | REPRODUCED (tails of the e-folds: SHAPE) | noise off: median \|alpha - 1\| 2.8e-7 at N_b = 10; alpha^3 -> 1: skewness of alpha -0.78, -0.96 at 5, 6; lapse tails exponential (CV 0.97-1.12), e-fold tails between Gaussian and exponential (CV 0.88-0.96) | as A2 | none |
| A10 | P0:734-781, stochastic gravitons | not in paper B (its future work); see the tensor section | | | |
| A11 | P0:780, competition of scalar and tensor sources "in favor of the latter in slow-roll regimes" | not in paper B (its future work); see the tensor section | | | |

## Summary of the classes

Paper B, 29 rows: REPRODUCED 15 (B0, B1, B2a, B3, B4a, B5, B6, B7, B8a, B9a, B9b, B11 for SR, B12,
B13, B14); FACTOR 7 (B2b, B2c, B2d, B4b, B4d, B8b, B8c; B2c and B8c within the Z4c-BSSN bracket);
SHAPE 5 (B4c, B6s, B9d, B10, B11 for USR); NOT 1 (B9c, level 1 in SR); tensor rows 2 (B6t, B15).
Paper A, 11 rows: REPRODUCED 6 (A1-A4, A6 with the Euler background, A9; A3 and A9 in part); NOT as
printed 3 (A5, A7, A8: printed statements that P0's own figures and equations do not support); tensor
rows 2 (A10, A11). Every paper-B row holds at backreaction level 0 and level 2 (P1's setting) alike.

What would close the rest (none needs a card):
- B4c: decided by sixty seeds (repro/seeds): P1's early widths lie below all sixty realisations, not a
  realisation effect. What sets them is open: our slice with the kicks off would measure the share of
  the early width the initial slice carries (one 64^3 run); P1's slice procedure (P1:488 item iii) is
  core work; which prefactors P1's draw and sources used only the authors can say. An SR seed ensemble
  would do the same for the SR end-time rows (B2b), which share USF256's draws of the lowest modes
  [JUDGEMENT: untested].
- B2c, B8c: which formulation P1's runs correspond to, and P1's initial slice (P1:488 item iii, core
  work not asked); only the authors can settle the first.
- B9c: core's answer to the level-1 request of `../figs/RESULTS.md` section 6.
- B10, B4d: what P1 flipped and where it reads 1e-5; P1's text against its own figure (only the
  authors).
- B3, B5 top shells: a per-wave-vector stencil reference (`.rmodes`) instead of the shell reference.
