# Second-agent check of the audit's amplitude finding (tensor/spec/AUDIT.md section 3)

Checker: helper `tensor/audit_check` of E-stoch-inf, 2026-12-01. I did not write the audit. Order of
work (JOURNAL.md): derivation from the paper texts first (entry 1, committed b6d4b1bcd before the
audit was opened), then the audit, then the recomputation and the tests. Papers: paper B = P1 =
arXiv:2512.14649 (`kb-data/raw/arxiv/2512.14649/v2/src/PRD_v2.tex`); the paper P1 cites for its
draws, arXiv:2502.06783 (`kb-data/raw/arxiv/2502.06783/v3/src/main_V2PRD.tex`, the audit's "P2").
Nothing of either paper is committed; figure values below are readings (by eye or by pixel, as
stated) and are approximate.

## 0. Verdict

**The finding holds as stated for the amplitude factor, with one correction of its source and one
qualification; the factor 2.5 in the H plateau is not left unexplained in size but is not identified.**

1. Factor and source [VERIFIED]. The ratio between the real-space prefactor printed in the last line of
   the draw recipe P1 refers to (arXiv:2502.06783, main_V2PRD.tex:881) and the normalisation that
   reproduces P1's own spectrum is (2pi)^{3/4} = 3.969 per order in the amplitude, (2pi)^{3/2} = 15.75
   in a variance or a second-order quantity; independent of N, box, dk and code units; not a
   transform, box or mode-count convention (section 1; lattice check E-20261201-144208-d15fac1). The
   prefactor is printed in 2502.06783, not in P1 itself (P1 prints only `\propto delta^(3)` and cites
   2502.06783 for the draw); the audit's own text says so ("P2"), the work-package summary does not.
2. Spectra and real space [VERIFIED for the lattice, JUDGEMENT for P1's figures]. Both can hold: a
   spectrum estimated with the inverse of the generator is blind to the prefactor. In P1 they do hold
   within P1's own figures: its SR spectrum ends at Delta = 1e-10 (the physical value), which
   integrates to a 68 per cent width of about 2e-5, while its Fig. 2 shows 7.96e-5 (section 2).
3. The ten rows [VERIFIED]. My reader reproduces the audit's "ours" within 1-8 per cent and its
   9-of-10 statement (0.577-1.014, median of the nine 0.879). With pixel readings of P1, the rows to
   which many modes contribute give P1/ours = 3.92-4.05 (late USR) and 3.86-3.92 (SR delta Pi before
   entry): (2pi)^{3/4} within 3 per cent, sqrt(4pi) = 3.54 excluded by these rows. The SR end-time rows give 3.46-3.48
   and the early-USR rows 2.2-2.5; the latter become 3.1-3.4 with two other random seeds (section 3),
   so they are of the size of the realisation scatter of the lowest modes.
4. The factor 2.5 in the H plateau [VERIFIED for our runs, JUDGEMENT for P1's value read by eye].
   Not a reading error, not resolution, build, Courant number or backreaction level (all tested). Our
   plateau depends on the evolution system by a factor 3.1-3.4 (BSSN above Z4c), is dominated by the
   box mean of H and relaxes from the initial slice. Run at P1's apparent amplitude our code brackets
   P1's 2e-11: Z4c 8.4e-12 (P1 2.4 times above), BSSN 2.8e-11 (P1 1.4 times below); the first-order M
   plateau lands at 2.06-2.09e-5 against P1's 1.5-2e-5. So the remaining factor is of the size of the
   Z4c-BSSN choice; P1's text does not settle which system its runs correspond to (section 4).
5. Wording for the note (section 5): "reproduced in shape; in amplitude after dividing P1's real-space
   values by (2pi)^{3/4}, the ratio between the prefactor printed in the draw recipe P1 cites and the
   normalisation of P1's own spectrum; whether P1's runs used that prefactor is not stated".


## 1. What the texts print, and what the printed prefactor gives

[VERIFIED, locators] P1 itself prints no draw prefactor: `<alpha_k alpha_k'^*> \propto
delta^(3)(k - k')` (PRD_v2.tex:126), "inverse hermitian Fourier transform" without a normalisation
(297), and for the real-space draw "see methodology in [Launay2025]" (486) = arXiv:2502.06783
(mybiblio.bib:3423-3426). P1 does print the dimensionless spectrum `Delta[.] = k^3/(2 pi^2) |._k|^2`
(captions, 454, 468, 559), the lattice `dk = 2 pi/L`, `L k_sigma* = 2 pi`, `k_max = N k_sigma*/4`
(509-512) and the units `M_Pl = 100` (519). (The work package says the prefactor is "printed in
paper B"; it is printed in 2502.06783, which P1 cites for the draw.)

2502.06783, appendix "Randomness with a power spectrum" (main_V2PRD.tex:834-883): RFFTN/IRFFTN
unnormalised, `RFFTN{IRFFTN} = N^3` (837); `s_k = N^{-3/2} RFFTN{white}` (871); final strategy

    f(x) = (dk/2pi)^3 IRFFTN{(dk/2pi)^{-3/2} f_k (2pi)^{3/2} s_k}     (line 880) = dk^{3/2} IRFFTN{f_k s_k}
         = (dk/sqrt(2pi))^{3/2} IRFFTN{f_k s_k}                         (line 881) = dk^{3/2} (2pi)^{-3/4} IRFFTN{f_k s_k}

The two printed lines are not equal as algebra.

My derivation (JOURNAL entry 1): with P1's spectrum, `<f^2> = int d^3k/(2pi)^3 |f_k|^2 = int dk/k
Delta`, on the lattice `(dk/2pi)^3 sum_k |f_k|^2 = L^{-3} sum_k |f_k|^2`; the field `A IRFFTN{f_k s_k}`
has `<f^2> = A^2 sum_k |f_k|^2`; so the normalisation that reproduces the linear spectrum is
`A = (dk/2pi)^{3/2} = L^{-3/2}` (the one this program's code uses: coord/INTERFACES/scalar_field_2.md,
"R^NR_n ... equals L^(-3/2) W R alpha_n"). Against it:

| Prefactor | amplitude / correct | variance / correct | lattice check (run E-20261201-144208-d15fac1, 8 seeds, N = 32, 64, 128) |
|---|---|---|---|
| (dk/2pi)^{3/2} | 1 | 1 | 1.058 +- 0.068, 0.985 +- 0.021, 1.029 +- 0.045 |
| line 881 | (2pi)^{3/4} = 3.969 | (2pi)^{3/2} = 15.75 | 16.67 +- 1.08, 15.51 +- 0.34, 16.21 +- 0.70 |
| line 880 | (2pi)^{3/2} = 15.75 | (2pi)^3 = 248 | 262 +- 17, 244 +- 5, 255 +- 11 |

The factor is a pure number: it does not depend on N, on the box (the N = 64 values are identical for
dk = 1e-3 and dk = 0.37), on dk or on the code units (M_Pl = 100 enters neither prefactor; the plotted
contrasts and R are dimensionless). It is not a mode-count factor (no factor 2 from the hemisphere;
`s_k` already carries the hermitian symmetry) and not a box convention (`dk = 1/L` would go the other
way, (2pi)^{-3/2} per order). One other convention slip lands near it: drawing with `|f_k|^2 =
(2pi)^3 Delta/k^3` (the `k^3/(2pi)^3` definition of the spectrum) instead of `2 pi^2 Delta/k^3` gives
sqrt(4 pi) = 3.545 per order. So: **the factor (2pi)^{3/4} per order in the amplitude is what the
final printed line of 2502.06783 gives, against the normalisation of P1's own spectrum.** Figure
`norm_check.png` of that run looked at (JOURNAL entry 3).

## 2. Spectra that match linear theory, real-space amplitudes 3.97 too high: can both hold?

Yes. A spectrum estimated by inverting the generator, `|f_k|^2 = |RFFTN{f}|^2/(N^6 A^2)` with the A
that drew the field, returns the input spectrum for any A (lattice check: bin means 1.02, 1.000, 1.006
for all three prefactors, run E-20261201-144208-d15fac1, right panel of `norm_check.png`), while the
one-point variance carries A^2. An estimator fixed by the continuum convention (`L^3 |N^{-3}
RFFTN{f}|^2`) shows the spectrum 15.75 times too high for line 881.

In P1 both hold, within P1's own figures and without our runs [JUDGEMENT, from readings]:
- P1's Fig. 3 (SR spectra; `256quad_back__spec_panels.pdf`, read by eye) ends at a flat `Delta[R^NR]`
  of about 1e-10 on top of the Mukhanov-Sasaki line, which is the physical value for the parameters of
  P1's Table I (`H^2/(8 pi^2 eps1 M_Pl^2)` with H*/M_Pl = 9.487e-6 and eps1* = 1.111e-2, the values of
  coord/INTERFACES/scalar_field_2.md section 5: 1.03e-10).
- A flat `Delta = 1e-10` from k_min to k_max = 64 k_min gives `<R^2> = Delta ln 64 = 4.2e-10`, a
  one-point 68 per cent half-width of about 2.0e-5 (ours: 2.28e-5 measured, 2.278e-5 the realisation's
  linear sigma, RESULTS.md line 83).
- P1's Fig. 2 (SR contrasts; pixel reading, section 3) shows a 68 per cent half-width of R^NR of
  7.96e-5 at the end, i.e. a variance 15 times what P1's own Fig. 3 integrates to.
- All first-order quantities of P1's Fig. 2 carry the same factor: R^NR over delta phi/phi_b at the end
  is 79.5 in P1 (pixel) and 79 in ours (2.28e-5/2.88e-7, the audit's numbers), delta K/K_b equals delta
  phi/phi_b in both. A common factor on all first-order fields is what a draw normalisation does;
  a physics difference would not keep the ratios.

What this implies about how P1's figures were made: P1's spectrum panels and P1's real-space panels
cannot both be the plain statistics of one lattice field with the stated `Delta = k^3|f_k|^2/(2pi^2)`
and the continuum transform. The pattern (real-space amplitude (2pi)^{3/4}-like, spectra right) is
what one gets when the real-space fields are drawn with the printed line 881 and the spectra are
estimated with a normalisation that cancels the draw constant (for example the inverse of the
generator). What cannot be concluded from the texts: which prefactor P1's runs used (no code or
deck is printed); which estimator P1's spectra used; whether the real-space panels show the evolved
fields or rescaled ones; and whether the factor is (2pi)^{3/4} = 3.97 or another constant near 4
(sqrt(4pi) = 3.54, or 4): the figure readings fix it only to about 10 per cent (section 3). The
identification with (2pi)^{3/4} rests on the printed formula, not on the measurement.
P1's text is closer to our amplitudes than to its own figure in one place: "In its entry phase, the
noise in R has a maximum amplitude of ~1e-5" (PRD_v2.tex:539) [JUDGEMENT: an order-of-magnitude
statement; it does not decide the question].

## 3. The ten rows recomputed with my own reader

Reader: `amp_rows.py` (own NRSFDMP2 parser, contrasts against box means, 68 per cent half-width
(P84 - P16)/2, R^NR from chi and gt_ij with the trace-free part of the metric: `Psi = (1/2) delta ln chi
+ (1/3) lap E`, lap E tested on a synthetic field to 3.6e-16). Run E-20261201-152111-b18ce53
(`rows.json`, `fig_rows.png` looked at). Dumps: SR P256v6 (E-20261121-202935-31520bc), USR USF256
(E-20261123-021204-2f573ec); records: C64S, C128S (E-20261123-020704-2b99463), CL256S
(E-20261123-090727-4b6e5a5). P1 columns: "eye" = the audit's reading (agrees with my own reading by
eye, JOURNAL entry 5); "pixel" = my pixel reading of P1's figure files at 400 dpi, run
E-20261201-152248-5502b82 (`band_read.py`; one pixel row is 0.4 per cent of a tick interval).

| # | Quantity | audit's ours | mine | P1 eye | P1 pixel (N) | P1 pixel / mine |
|---|---|---|---|---|---|---|
| 1 | SR dphi/phi_b 68%, end | 2.88e-7 | 2.893e-7 (N 8.10) | 1.0e-6 | 1.001e-6 (7.62) | 3.46 |
| 2 | SR dPi/Pi_b 68% before entry | 1.5e-5 | 1.587e-5, 1.613e-5, 1.549e-5 (N 0.99, 1.98, 2.95) | 0.6e-4 | 6.22e-5, 6.22e-5, 6.05e-5 | 3.92, 3.86, 3.91 |
| 3 | SR R^NR 68%, end | 2.28e-5 | 2.294e-5 | 0.8e-4 | 7.96e-5 | 3.47 |
| - | SR dK/K_b 68%, end (not an audit row) | (2.86e-7, RESULTS) | 2.880e-7 | 1.0e-6 | 1.001e-6 | 3.48 |
| 4 | USR dphi/phi_b 68% near N = 2 | 8.5e-6 | 8.25e-6, 8.61e-6, 8.10e-6 (N 1.80, 2.05, 2.30) | 2e-5 | 1.88e-5 (1.73), 2.06e-5 (2.0), 1.99e-5 (2.3) | 2.28, 2.39, 2.45 |
| 5 | USR dK/K_b 68% near N = 1.8 | 4.2e-7 | 4.203e-7, 4.15e-7 (N 1.55, 1.80) | 0.95e-6 | 9.09e-7, 9.44e-7 | 2.16, 2.27 |
| 6 | USR dPi/Pi_b 68%, end | 1.24e-2 | 1.243e-2 (N 10.0) | 5e-2 | 4.87e-2 (9.55) | 3.92 |
| 7 | USR R^NR 68%, end | 0.89 | 0.8947 | 3.4 | 3.506 | 3.92 |
| 8 | USR R^NR 100%, end | 4.57 | 4.568 = max\|R-<R>\|; 4.513 = (max-min)/2 | 18 | 18.27 = (max-min)/2 (-17.76 to +18.78) | 4.05 (like with like, (max-min)/2) |
| 9 | SR <\|M\|/[M]> plateau, N in [0.75, 2.0] | 5e-6 | 5.31e-6 (C64S 5.31e-6, C128S 5.30e-6, CL256S 6.15e-6) | 1.5e-5 (mine by eye 1.5e-5 to 2e-5) | - | 2.8 to 3.8 |
| 10 | SR <\|H\|/[H]> plateau, same | 5e-13 | 5.34e-13 (5.12e-13, 5.34e-13, 6.65e-13) | 2e-11 | - | 37 to 39 (= 15.75 x 2.4) |

My numbers reproduce the audit's "ours" within 1 per cent for the end-time rows and within 8 per cent
where the value moves with N (rows 2, 4, 5) or is a rounded "about" (9, 10). P1/(mine x 3.97^n)
with the audit's P1 readings: 0.871, 0.937, 0.879, 0.585, 0.577, 1.014, 0.958, 1.005, 0.711, 2.378:
9 of 10 in [0.5, 2] as the audit says (median of the nine 0.879; the audit 0.92 from its own rounding).

The implied factor is not one number across the rows (pixel column):
- USR at the end (rows 6, 7, 8): 3.92, 3.92, 4.05, i.e. (2pi)^{3/4} = 3.969 within 2 per cent (the
  extreme of row 8 has the larger realisation scatter). These are the cleanest rows: late USR power sits at the top of the lattice band (Delta of order 1 at
  k_max), so many modes contribute and the scatter between two random realisations is small
  [JUDGEMENT]. They exclude sqrt(4 pi) = 3.545 (10 per cent off) and do not separate (2pi)^{3/4} from 4.
- SR (rows 1, 2, 3 and delta K): 3.46-3.92. The SR one-point width is dominated by the lowest shells
  (flat Delta over ln 64, the n = 1 shell holds 6 modes), so two realisations differ by several per
  cent [JUDGEMENT: my estimate is about 7 per cent in the half-width]; rows 1 and 3 (and delta K) move
  together (same realisation), so they count as one.
- USR early (rows 4, 5): 2.2-2.5, as the audit found ("1.7 times over" after the correction). This is
  mostly the realisation of the lowest modes [VERIFIED for our runs]: the noise is keyed per wave
  vector, so a 64^3 run of the USR deck with |n| <= 16 and the same seed (U0) repeats USF256's widths
  (8.606e-6 against 8.611e-6 for delta phi/phi_b near N = 2.06; 4.200e-7 against 4.203e-7 for delta
  K/K_b at N = 1.55), while two other seeds (U1, U2) give widths 27-35 per cent lower (max/min over the
  three seeds 1.42-1.53). Against U1 and U2, P1 (pixel) / (ours x 3.97) is 0.78-0.86 in these rows, as
  in the SR end-time rows; USF256's draw is the largest of the three. Runs E-20261201-152621-a6d5ea6
  (three seeds, 64^3, to N = 2.31), reading E-20261201-160044-bceeea9 (`fig_seeds.png` looked at).
  Three seeds do not make a distribution; the statement is that the early-USR deficit is of the size
  of the seed scatter, not that it is explained by it. Not explained: the timing of the delta K/K_b
  peak (P1 near N = 1.75-1.8; ours flat from 1.55 to 1.8 and falling after, in all three seeds).


## 4. The factor 2.5 in the second-order H plateau

All tests on processors, release core-v0.10 (`.work/build_cpu_v10/src/athena`), the C64S deck of
repro/scope (P1's Fig. 8 set-up, k_max/dk = 8) at 64^3 to t = 2.2 (N = 2.17), records every cycle;
plateau = median of <|H|/[H]> over N in [0.75, 2.0]; ratios time-matched (interpolated at equal N).
Runs: E-20261201-144630-eb61ebc (Z1, Z2, Z3, C1, L2; B1 failed there at start: a fresh start refuses a
command-line name its deck lacks), E-20261201-144918-70aba34 (B1 from a deck copy with
`use_z4c = false`), E-20261201-152103-fae3aad (S4, B4, B0); readings E-20261201-152411-0ea9d3a and
E-20261201-155334-cd44000 (`fig_tests.png` looked at).

| Candidate | Test | Result | Verdict |
|---|---|---|---|
| reading of P1's Fig. 8a | my own reading of the figure file | about 2e-11 (H), 1.5-2e-5 (M), as the audit | not a misreading |
| resolution | existing ladder C64S/C128S/CL256S | 5.12e-13, 5.34e-13, 6.65e-13 | not the cause |
| build or device | Z1 (processor, v0.10) against C64S (card, v0.6) | ratio 1.00001 | not the cause |
| Courant number (P1's not printed) | C1 at 1/8 against Z1 at 1/4 (to N = 1.16; C1 stopped to free cores) | 1.18 | refuted as the cause of 2.5 |
| backreaction level (P1's runs are level 2) | L2 against Z1 | 1.000008 | refuted |
| our plateau not of second order | Z2 (s = 1/2), Z3 (s = 0); C128S/FL128h | Z1/Z2 = 3.42, Z3/Z1 = 0.32; 128: 3.95 | second order at 128 and above; at 64^3 a third of Z1 is the s-independent residual of the background step (a Z4c effect: BSSN's B0 is 12 times smaller) |
| evolution system (the audit's A11) | B1 (BSSN) against Z1 (Z4c, kappa = 0) | 3.44 (M: 1.04) | moves H by the size in question |
| direct: our code at P1's apparent amplitude | S4 (Z4c) and B4 (BSSN), `noise_mode_scale = (2pi)^{3/4}` | 8.41e-12 and 2.76e-11; P1 (2e-11) / S4 = 2.38, / B4 = 0.73; M 2.06e-5 and 2.09e-5 (P1 1.5-2e-5) | P1's plateau lies between our two systems |

What this establishes [VERIFIED for our runs, JUDGEMENT for P1's values]: the second-order H plateau is
not a clean measure of the amplitude. In our code it is dominated by the box mean of H (median
|<H>|/<|H|> 0.82 for Z1, 0.98 for S4, 1.000 for B1 and B4), it starts from the second order of the
initial slice and relaxes, and it changes by a factor 3.1-3.4 between Z4c and BSSN at equal amplitude.
At P1's apparent amplitude our two systems bracket P1's value (2.4 below, 1.4 above). The first-order
M plateau scales with the amplitude as it should (S4/Z1 = 3.966, B4/B1 = 3.955) and lands at 2.06e-5,
against P1's 1.5-2e-5 by eye. So the "unexplained factor 2.5" is of the size of a formulation choice
that our runs can switch; whether it is that choice cannot be decided from P1's text (CCZ4 "with the
damping switched off", PRD_v2.tex:483, is a Z4-type system like our Z4c with kappa = 0, the one 2.4
below; the appendix writes the BSSN equations, 477, 645-690). A further difference is visible in the
figures: P1's 128/256 curves start near 4e-12 at N = 0 and rise to the plateau by N of about 0.7
(read), ours at P1's amplitude start at 4e-11 and relax; the initial slices differ (P1:488 item iii).

Cheapest tests not run, with their cost: the per-cell |H|/[H] band of S4/B4 against P1's Fig. 2 bottom
panel (band about 8e-12 to 4e-11, read) needs dumps of S4/B4 (one 64^3 rerun with dumps, 30 min);
our initial slice with P1's construction cannot be run without implementing it (core work, not asked).



## 5. What the working note may say

Proposed text for the working note (the reproduction's comparison with paper B's real-space figures),
in words that state what the texts and our runs show and nothing about the authors' code:

> Paper B's one-point figures (its Figs. 2 and 4) agree with ours in shape and timing. Their
> amplitudes are larger than ours by a common factor: 3.92 to 4.05 for the quantities to which many
> modes contribute (the late inflection-case contrasts and R, the slow-roll delta Pi before the last
> crossings), 3.5 for the slow-roll end-time widths, which depend on a few low modes and so on the
> random realisation. This factor equals (2 pi)^{3/4} = 3.97 per order in the amplitude, the ratio
> between the real-space prefactor printed in the last line of the appendix "Randomness with a power
> spectrum" of arXiv:2502.06783, to which paper B refers for its draws, and the normalisation that
> reproduces paper B's own dimensionless spectrum. Paper B's spectra (its Figs. 3 and 5) agree with
> linear theory and with ours in absolute level, so the factor does not enter them. We compare
> paper B's real-space amplitudes with ours after dividing them by (2 pi)^{3/4}; whether paper B's
> runs used that prefactor is not stated in the paper.

and, for the constraint figure:

> The second-order Hamiltonian plateau of paper B's Fig. 8a lies a factor of about 2.4 above ours
> after the factor (2 pi)^{3/2} expected from the amplitude. Our plateau depends on the evolution
> system: run at paper B's apparent amplitude, our code gives a plateau 2.5 times below paper B's with
> the Z4c system and 1.4 times above it with BSSN (Theta frozen), so the remaining factor is of the
> size of this choice; paper B's text does not settle which of the two its runs correspond to.

Labels: the first paragraph [VERIFIED] for the derivation, the lattice check and our numbers,
[JUDGEMENT] for "common factor" (readings of a published figure); the second [VERIFIED] for our runs,
[JUDGEMENT] for the reading of P1's Fig. 8a. What the note should not say: that paper B used the
printed prefactor, that paper B's figures are wrong, or that the factor is "the" error of a code.
(Numbers in the second paragraph: CHECK section 4, runs named there.)


## 6. Requests

- To the lead of E-stoch-inf (owner of `tensor/spec/AUDIT.md` and of the reproduction note):
  1. AUDIT.md section 3 may stand with three changes: (a) the factor is pinned by the many-mode rows
     at 3.92-4.05 (pixel readings, this package), which excludes sqrt(4 pi) = 3.54 and so supports
     the identification with (2pi)^{3/4}; (b) "the remaining factor 2.5 in H is A11" can be upgraded
     from [JUDGEMENT] to "of the size of the Z4c-BSSN difference of our own code at P1's apparent
     amplitude" (section 4), not to "explained"; (c) the early-USR rows ("1.7 times over") are of the
     size of the seed scatter of the lowest modes (section 3: other seeds give 0.78-0.86).
  2. AUDIT.md section 5 item 3 ("C64S with BSSN for the factor 2.5") is done here (B1, B4).
  3. The work package text and any summary that says the prefactor is printed "in paper B" should
     say "in arXiv:2502.06783, which paper B cites for its draws (PRD_v2.tex:486)".
  4. Wording for the note: section 5.
- To core: none needed for this check. For information: with `use_z4c = false` a homogeneous
  run (B0) has a background-step residual of H 12 times smaller than the Z4c run (Z3) at 64^3 and
  Courant 1/4 (runs in section 4); the Z4c residual is 32 per cent of the SR noise plateau at 64^3.
- To kb: none.

