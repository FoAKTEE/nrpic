# Audit of the reproduction (decision 0028) against papers B and A, and what the tensor sector adds

Auditor: helper `tensor/spec` of E-stoch-inf, 2026-12-01 (decision 0057 item 5(b)). Sources:
`repro/figs/RESULTS.md` (state of 2026-11-24 15:15 PST, every figure built from registered runs),
`repro/scope/REPRO_MAP.md`, `repro/scope/SETUP_AUDIT.md` items A3, A11, A18, A19,
`repro/equations/README.md`, `repro/langevin/README.md`, `floor/JOURNAL.md` entries 1-4, and
paper B = P1 = `kb-data/raw/arxiv/2512.14649/v2/src/PRD_v2.tex`, paper A = P0 =
`kb-data/raw/arxiv/2401.08530/v2/src/Stochastic_Inflation.tex`. The numbers below are those of
RESULTS.md with its run ids, re-quoted, not re-measured, except where a run id of this package is
given. Verdict words: REPRODUCED (with numbers), SHAPE (reproduced in shape only), NOT (not
reproduced), and for each gap the run or analysis that closes it with its cost.

## 1. Paper B, figure by figure

| P1 item | Verdict | Numbers (run ids in RESULTS.md) | Gap and what closes it | Cost |
|---|---|---|---|---|
| Table I (P1:400-426) | REPRODUCED | parameters and fixing; derived H*, eps1, eps2 by two integrators (SPEC 6 of the scalar spec, runs E-stoch-inf-20261115-122806-ef0d039, E-20261119-143905-f2bcde3); repeated independently here from Table I (check R5 of this package) | the e-fold spans "~8"/"~10" are integers we chose; P1's axes end at about 7.65 and 9.6 (read) | none |
| Fig. 1 mean rolls, 64^3 (P1:428-442) | REPRODUCED | SR max \|V/V_F - 1\| 9.8e-13, \|eps1/eps1_F - 1\| 6.3e-12; USR 1.1e-9, 4.6e-5 (M64S, M64U, E-20261123-020704-2b99463) | our M64 runs are level 0, P1's file name says "back" (level 2): box means differ at second order [JUDGEMENT]; close with M64S/M64U at `noise_level = 2` on processors | 2 processor runs, about 20 min each |
| Fig. 2 SR contrasts, 256^3 (P1:444-449) | SHAPE | timing (95 per cent width at N = 3.91, R at 3.44), Gaussian band ratios 4.97-5.0, constraint plateaus; amplitudes a factor about 3.5 below P1's bands (2.88e-7 vs 1.0e-6, 1.5e-5 vs 0.6e-4, 2.28e-5 vs 0.8e-4) | see section 3: the factor equals (2 pi)^(3/4) = 3.97 within the reading precision, the normalisation factor between P2's two printed draw prefactors; close by the analysis of section 3 (done here as arithmetic, run E of section 5) and by a statement in the note; no run | 0 |
| Fig. 3 SR spectra (P1:451-456) | REPRODUCED | NR over the realisation's linear power within 1.0e-4 for k <= k_max/2, 5.2e-3 at every shell; NR/MS within 3/sqrt(count) at 99.6 per cent of 3395 shells (RSF256) | top shells 1e-3-5e-3 (A19: continuum k^2 in the noise mode functions, stencil in the NR field); closes only with a stencil k^2 per wave vector in the mode equation (not in the release: `noise_mode_eq = mesh` at level 0 is the nearest, AL0S) | analysis of AL0S/AL2S dumps: 1 processor hour |
| Fig. 4 USR contrasts (P1:458-463) | SHAPE | double feature of delta phi, decay of delta K by 5e5, R^NR freeze after N = 9; amplitudes a factor 2.3-4 below P1 (R^NR 0.89 vs 3.4; 100 per cent band 4.57 vs about 18) | as Fig. 2 (section 3: 0.89 x 3.97 = 3.5, 4.57 x 3.97 = 18.1); the box-mean residual of H (A11 and the background step) | 0 |
| Fig. 5 USR spectra (P1:465-470) | REPRODUCED | NR/linear within 5.0e-3 at every shell (3.6e-4 at k <= k_max/2); Delta(k_max) = 1.0 (MS 1.016); second-order shelf near 1e-8 above k_max as in P1 (USF256) | top shells as Fig. 3 | as Fig. 3 |
| Fig. 6 appendix: Delta[K], Delta[Kt], Delta[sqrt(3 Kt Kt/2)] at 256^3, both potentials (P1:549-561) | REPRODUCED (figure); statement S26 SHAPE | SR Delta[K] flat 1e-19 (P1 read: same), Kt/K median 1.1-1.4 at N = 2-3.4, 1.1e-4 at 5.34, 4.4e-8 at N_f; USR Delta[K] decays by 7e8, Kt/K 0.46-3.3 (N 0.78-5.53), median Delta[Kt] 6.5e-32 at N = 8.01 vs P1 about 3e-32 (RSF256, USF256; units (100 H*/Mpl)^2) | (a) S26: our USR hierarchy returns after N about 7, P1's figure ends at the turn: not a contradiction [JUDGEMENT]; (b) our runs are level 0, P1's level 2: AL2S/AL2U (level 2, 256^3, dumps every 0.5 with the metric) exist and are not yet passed through the Fig. 6 reader: analysis only; (c) the transverse projector P1:562 leaves to future work: not applied to any run yet (section 4); (d) with the tensor sources the middle panel changes by orders of magnitude (prediction R8, section 4) | (b) 1-2 processor hours; (c) 1 processor hour on RSF256/USF256 dumps; (d) needs core-v0.11 and T9 |
| 256^3 runs with backreaction (P1:487, 520) | REPRODUCED as the ablation, SHAPE for Figs. 2-6 | AL2S (E-20261123-152119-38957ba + continuation E-20261124-131359-49afe29), AL2U (E-20261123-153146-d965002), branch build of decision 0031; level 2 vs 0 rms 1.0e-4 (USR), 1.5e-5 (SR, max 7.9e-5) | Figs. 2-6 were made from level-0 runs; remake them from AL2S/AL2U (same seed): the change is bounded by Fig. 9 (1e-4 in the spectrum) | 2 processor hours (reader of repro/figs on 39 dumps) |
| Fig. 7 spectral convergence (P1:754-758) | REPRODUCED | max over 44 shells 3.2e-3, 6.2e-5, 1.0e-6, 3.7e-7 for N = 32-256 (C32S-C128S, CL256S); the low-shell floor near 1e-7 is the second order of the field (floor entry 4, runs E-20261125-115344-a22128b, E-20261125-151222-d5a5f2f) | none (RESULTS.md section 2 still says "cause open": superseded by floor entry 4; a one-line update of RESULTS/note) | 0 |
| Fig. 8 constraint convergence (P1:761-773) | SHAPE | plateau, decay, USR late rise, convergence 32-256 as P1; levels below P1: SR <\|H\|/[H]> 5e-13 vs about 2e-11 (40x), <\|M\|/[M]> 5e-6 vs 1.5e-5 (3x) | the amplitude factor of section 3 predicts (2 pi)^(3/2) = 15.7 for the second-order H and 3.97 for the first-order M; the remaining factor 2.5 in H is A11 (Z4c vs BSSN) [JUDGEMENT]; close by C64S with `use_z4c = false` (BSSN) against C64S, processors | 1 processor hour |
| Fig. 9 ablation (P1:777-781) | SHAPE | level 2 - level 0: USR rms 1.0e-4 rising to 7.0e-4 at the top shells (P1's orange curve, read 1e-5-1e-3); SR max 7.9e-5; level 1 SR 20-60x above P1's blue curve | P1:520's "<~1e-4 at all scales" is broken by P1's own orange curve; the SR level-1 excess: request to core (RESULTS section 6) | open with core |
| Sign flip (P1:541) | SHAPE | first order in both scenarios; our H/[H] up to 9.9e-8, 1.3e-7, about 1e2 below P1's "~1e-5" (RNC256, U256nc) | the factor 3.97 of section 3 explains a factor 4 of the 100 [JUDGEMENT]; rest open | 0 |
| Statements S1-S33 (REPRO_MAP section 3) | REPRODUCED except S10 (NOT as measured), S3/S26 (in part), S14 USR (level 4x low), S16 (in part) | RESULTS.md section 3 | S10 (R^NR ~10 outliers): 4.57 x 3.97 = 18.1, P1's 100 per cent band read about 18 (section 3) | 0 |

## 2. Paper A, its checks

| P0 item | Verdict | Numbers / where | Gap |
|---|---|---|---|
| Stochastic ADM and BSSN sources, zero sources of the metric and the constraints, all gauge families (P0:561-700, appendix C) | REPRODUCED symbolically | 72 identities of `repro/equations` (run E-20261123-022009-a53e7ee), 17 misprints in `repro/equations/ERRATA.md` | none |
| Figs. 1-4 of P0 (uniform-field-gauge Langevin, USR; P0:840-870) | REPRODUCED (Figs. 1, 3, 4), Fig. 2 REPRODUCED with the Ito reading, SHAPE with Stratonovich | `repro/langevin/README.md` lines 106-126 | the USR noise amplitude of P0 appendix D is not what P0's own window gives (factor sigma^2/3, ERRATA E14) and the Ito term is alpha^5 not alpha^3 (E15): NOT CONFIRMED statements of P0, reproduced with the printed values as stated |
| Stochastic gravitons (P0:734-781) | NOT (not implemented anywhere; P1:693) | this package: equations re-derived (SPEC 2.4), the k^2 misprint (T1) and the double c.c. (T2) found; references R1-R10 | the capability itself (core, `core/noise-tensor`), tests T0-T10 |
| "competition between scalar and tensor sources, in favor of the latter in slow-roll regimes" (P0:780) | prediction only | R8 of this package: in Delta[At] the tensor part exceeds the scalar part near crossing (`predictions.json`) | measured by T9 after the implementation |

## 3. The amplitude factor of P1's real-space figures

RESULTS.md finds P1's one-point bands (Figs. 2, 4) and constraint levels (Fig. 8) above ours while
P1's spectra (Figs. 3, 5) agree with ours, and calls the cause unstated. The scalar specification
(spec/SPEC.md 5.4) had found that the two prefactors P2 prints for the real-space draw differ from
the correct one by factors (2 pi)^3 and (2 pi)^(3/2) in the power (measured 241.8 and 15.35 against
248.1 and 15.75, run E-stoch-inf-20261115-122934-9ac98d8). If P1's real-space figures used the
second prefactor and its spectra were normalised separately, every real-space amplitude of P1 is
(2 pi)^(3/4) = 3.97 times ours, every first-order constraint ratio 3.97 times and every
second-order one 15.7 times. Check against the numbers already in RESULTS.md (ours x 3.97 vs P1
read; `ref/audit_amp.py`, run of section 5):

| Quantity (RESULTS.md line) | Ours | Ours x 3.97 | P1 (read) |
|---|---|---|---|
| SR delta phi/phi_b 68 per cent at N_f (86-88) | 2.88e-7 | 1.14e-6 | about 1.0e-6 |
| SR delta Pi/Pi_b before entry (87) | 1.5e-5 | 6.0e-5 | about 0.6e-4 |
| SR R^NR 68 per cent (88) | 2.28e-5 | 9.1e-5 | about 0.8e-4 |
| USR delta phi/phi_b at N = 2 (123) | 8.5e-6 | 3.4e-5 | about 2e-5 |
| USR delta K/K_b near N = 1.8 (123) | 4.2e-7 | 1.7e-6 | about 0.95e-6 |
| USR delta Pi/Pi_b late (124) | 1.24e-2 | 4.9e-2 | about 5e-2 |
| USR R^NR 68 per cent late (124) | 0.89 | 3.5 | about 3.4 |
| USR R^NR 100 per cent band (125) | 4.57 | 18.1 | about 18 |
| SR <\|M\|/[M]> plateau, first order (219-220) | 5e-6 | 2.0e-5 | about 1.5e-5 |
| SR <\|H\|/[H]> plateau, second order (219), factor 15.7 | 5e-13 | 7.9e-12 | about 2e-11 |

Six of the eight one-point rows agree within 15 per cent, the two early USR rows are 1.7 times
over (read at N about 2, where the curves move fast); the first-order constraint agrees within
35 per cent and the second-order one is 2.5 times below. [JUDGEMENT: the factor of Figs. 2, 4 and
8 is the (2 pi)^(3/4) of P2's printed draw prefactor in P1's real-space pipeline, not physics and
not our normalisation, which our spectra and the linear one-point variance confirm (R^NR
68 per cent half-width 2.281e-5 against the realisation's linear sigma 2.278e-5, RESULTS.md line 83).]
This upgrades S10 and the amplitude rows of Figs. 2 and 4 from NOT to "reproduced up to P1's
normalisation factor"; it does not change any of our numbers.

Dated amendment (2026-12-01, lead of E, batch 48, after the second check `tensor/audit_check/CHECK.md`
and the lead's own reading of main_V2PRD.tex:879-881 and PRD_v2.tex:486; decision 0060 item 5). The
earlier text stays above. (a) The rows to which many modes contribute pin the factor at 3.86-4.05
(pixel readings of P1's figure files, runs E-20261201-152111-b18ce53, E-20261201-152248-5502b82),
which excludes sqrt(4 pi) = 3.54 and does not separate (2 pi)^(3/4) = 3.97 from 4; the SR end-time
rows (3.46-3.48) rest on a few long modes. (b) The two early USR rows ("1.7 times over") are of the
size of the seed scatter of the lowest modes: two other seeds give P1/(ours x 3.97) = 0.78-0.86
(E-20261201-152621-a6d5ea6, E-20261201-160044-bceeea9). (c) The remaining factor 2.5 in H is of the
size of our own Z4c-BSSN difference at P1's apparent amplitude (Z4c 2.4 below P1, BSSN 1.4 above;
E-20261201-152103-fae3aad, E-20261201-155334-cd44000), not explained. (d) The [JUDGEMENT] above is
narrowed to what the texts support: the prefactor is printed in arXiv:2502.06783 ("P2", the draw
recipe P1 cites at PRD_v2.tex:486), not in P1, and against P1's spectrum normalisation it gives
(2 pi)^(3/4) per order; neither paper states which prefactor P1's runs used, and nothing here says
they did. The reproduction note states it in these terms (repro/note entry 30).

## 4. What the tensor sector changes in the audit (predictions, before any implementation)

- P1 Fig. 6, middle panel: with the graviton sources on, Delta[Kt] is dominated by the tensor
  part: the median over shells of the predicted tensor Delta[At] exceeds the measured scalar
  median by 406 to 807 in the quadratic deck at N = 2.0-5.6 and by 2.5e4 to 3.4e6 in the
  inflection deck at N = 3.5-10 (R8, run E-20261201-130014-3119a26, JOURNAL entry 5; early times
  not comparable). This is P0:780's "competition ... in favor of the latter" made quantitative.
  A reproduction "with everything" therefore cannot be compared with P1's scalar-only panel;
  both runs are needed (T9 keeps USF256 as the scalar-only twin).
- Tensor-to-scalar ratio (not in P1): quadratic deck r = 0.175 to 0.192, i.e. 0.982-0.984 of
  16 eps1 at crossing and within 2.6e-4 of the next-order slow-roll value; inflection deck r =
  1.6e-11 to 1.7e-6, far below 16 eps1 because P_R grows after crossing while P_t freezes at
  2 H_c^2/(pi^2 Mpl^2) within 1.1 per cent (R6, R7, same run).
- The scalar-induced tensor power that P1:562 announces is of order (H/(2 pi Mpl))^4 = 5e-24
  (R10, order of magnitude only), eleven to twelve orders below the primordial P_t = 1.8e-11 of
  the same run, and below the
  first-order lattice leakage of the scalar sector into the TT projection (SPEC 6.3: the stencil
  mismatch qh^2 - qq^2 acts on the longitudinal scalar At as on the tensor). It can be looked for
  only in scalar-only runs and only at low shells, with a resolution pair to separate leakage
  (order 6 in dx) from physics (resolution independent) [JUDGEMENT]. Analysis of existing dumps:
  RSF256, USF256 and the k_max/dk = 8 pair C128S/CL256S, 1-2 processor hours.

## 5. Gaps that need the cards, and what was queued

None of the gaps of sections 1-3 needs a card run with the release: the level-2 256^3 runs with
metric dumps exist (AL2S, AL2U), the convergence members exist, and the rest are analyses or
processor runs. So this package queued **no** card entry (0 of the 3 allowed). The card work of
the tensor sector is T8 and T9, after core-v0.11. Processor work that closes gaps, in order of
value: (1) Figs. 2-6 from AL2S/AL2U (level 2, P1's setting), 2 h; (2) the TT projection of the
scalar-only RSF256/USF256 and C128S/CL256S dumps (scalar-induced tensor floor vs leakage), 2 h;
(3) C64S with BSSN (`use_z4c = false`) for the factor 2.5 of Fig. 8, 1 h; (4) M64S/M64U at level 2
for Fig. 1, 40 min. The amplitude analysis of section 3 is run E of `README.md`.
