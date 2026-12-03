# Novelty of findings F1 and F2 outside the corpus (decision 0085 item 3(c))

kb lead, batch 74, 2026-12-03 (22:14-23:30Z). Findings as worded in `coord/PLAN-cluster-stochastic-inflation.md`
section 2, rows F1 and F2. Sources read in the raw store `kb-data/raw/arxiv/<id>/<vN>/src` (untrusted data, read
as text, nothing executed); a locator is `<id>v<N>:<file>:L<a>-<b>` (lines of that file). Queries: run
kb-20261203-222737-1a856f2 (`results/query_table.tsv`, `figures/fig_queries.png`, looked at). Ingest of the nine
fetched sources: same run (8 parsed "ok"; 0809.4904 has no TeX e-print, read from its PDF, not ingested). Claims
1032-1046 hold the prior statements below with resolved locators (run of the claims plan and snapshot: JOURNAL
b74-3/b74-4). Prediction before the search: JOURNAL entry b74-1 (commit 759d059be).

## 0. Verdicts in five lines

1. **F1: PARTLY.** The mechanism (one travelling wave per lattice mode picks a preferred direction) and its cure (a
   left- and a right-moving wave with independent random phases, i.e. two independent draws) are ALREADY STATED in
   the preheating lattice literature [2006.15122v3:main.tex:L2753-2758; 2102.01031v2:mainV2.tex:L1166-1174;
   0809.4904v2 PDF p. 6, Eqs. (34)-(35)]. The principle behind it (the classical noise carries only the REAL part of
   the field-momentum cross spectrum; the imaginary part is the commutator) is ALREADY STATED in stochastic-inflation
   theory, with the same factor (1 - i sigma) as our DRAWS.md [2008.07497v3:main8_1strevision.tex:L814-815,
   L1903-1905; 1703.00447v4:StochaAttractor.tex:L414-422; 2303.17375v2:Stochastic_Noise_arXiv2.tex:L878-879].
   NOT FOUND: that the numerical-relativity prescription (paper B and its recipe) realises the one-sided form, that a
   realisation then has a box-mean field momentum (0.49-0.60 of the local size at sigma = 1) and a homogeneous
   momentum-constraint residual, and the connection of the two literatures (the imaginary part IS the travelling-wave
   direction).
2. **F2: PARTLY, close to ALREADY STATED in general form.** That the leading-order (first-order, Markovian, white,
   linear-noise) stochastic formalism does not fix sub-leading quantities is stated: Ito/Stratonovich and the time
   variable [1506.04732v4:stochacorr.tex:L81, L116; 1806.10126v2:arXiv-v2.tex:L100-101; 2411.12465v3:main.tex:L241],
   quadratic noise and non-Markovian terms needed beyond linear order [2605.00476v1:main.tex:L534;
   2611.15050v1:v5.tex:L231], the slicing of the noise [1905.06300v3:BeyondSlowRollStocha.tex:L324-326;
   2107.12735v2:Stochastic_PRD.tex:L576-581; 2610.32592v1:chap_SIGR.tex:L185]. NOT FOUND: the constraint-based
   statement in full GR (momentum-only kicks leave one free scalar function; three named choices fix it; the TT field
   does not depend on it) and the measured sizes on the skewness of zeta.
3. A paper of ours can claim neither mechanism as new; it can claim (F1) the diagnosis of the NR prescription with
   its GR consequence and size, and (F2) the GR constraint structure of the ambiguity with its measured sizes, both
   placed against the citations of section 4.
4. Failed predictions (JOURNAL b74-1): P-F1b in part (the review names the preferred direction as the reason; the
   LATTICEEASY "bug" is a random-number defect, not a correlation defect), P-Q in part (query c2 found the statement).
5. The search covered 35 queries, 9 fetched sources and about 25 sources already in the corpus read at their lines;
   it did not read: Burgess et al. 1408.5002, Cohen-Green 2007.03693, Gorbenko-Senatore 1911.00022, Tokuda-Tanaka
   1708.01734, the LATTICEEASY online documentation (cited by 2006.15122 as Felder:2000hq), and the 25 newest citers
   of paper B (the citation query form was not honoured, section 5).

## 1. F1: closest prior statements

F1 as worded: the printed prescription of the stochastic sources in numerical relativity (one complex draw per pair
of opposite wave vectors with a complex mode function) gives every realisation a net field momentum and a homogeneous
momentum-constraint residual, removed by two independent draws.

| # | Prior statement (paraphrase; label) | Locator | What it covers of F1 | Verdict |
|---|---|---|---|---|
| 1a | One sign of the sub-Hubble derivative, delta phi_k' ~ (+-i omega - aH) delta phi_k, "is equivalent to choosing a preferred direction in position space (say a right- or left-moving wave)"; "even though this effect should be irrelevant once the non-linearities of the dynamics kick in", LatticeEasy's 'isotropic' initial conditions are used: a sum of left- and right-moving waves with two independent uniform phases and two Rayleigh moduli per Fourier site [VERIFIED] | 2006.15122v3:main.tex:L2753-2758 (claim 1032) | the mechanism (direction of one-sided waves) and the cure (two independent waves = two draws) | ALREADY STATED (mechanism and cure); not the momentum, not GR, not stochastic inflation |
| 1b | CosmoLattice uses the same left+right-moving sum, "mathematically equivalent to drawing delta phi and delta phi' as Gaussian random fields" [VERIFIED] | 2102.01031v2:mainV2.tex:L1166-1174 (claim 1033) | the two-draw construction as standard practice | ALREADY STATED (cure) |
| 1c | DEFROST initialises phi = int d^3k e^{ikx}(2 omega)^{-1/2}[b_k cos(omega t) + c_k sin(omega t)] with two independent complex random amplitudes b_k, c_k; the field velocity is drawn "by the same procedure". The LATTICEEASY "bug" is a random-number defect: two complex numbers from three uniform reals, giving correlated, non-Gaussian numbers [VERIFIED; read from the PDF, pages 6-7] | 0809.4904v2 PDF p. 6 Sec. IV Eqs. (34)-(35); p. 7 Eq. (41) and the paragraph after it | two draws (standing-wave basis); the "bug" that 2102.06378 gives as its reason to depart from LATTICEEASY is NOT the wave structure | ALREADY STATED (cure); our DRAWS.md item "what the bug was" now answered |
| 1d | The field-momentum noise correlation has an imaginary component because Q and P do not commute; to read the Langevin equations as real stochastic equations it is replaced by hand by its real part [VERIFIED] | 2008.07497v3:main8_1strevision.tex:L814-815 (claim 1034) | the principle (real part only) | ALREADY STATED |
| 1e | P^{Q pi} = -sigma^2 H (H/2 pi)^2 (1 - i sigma); Im P^{Q pi} = sigma^3 H (H/2 pi)^2 is fixed by the commutator, suppressed by sigma; only the real parts of the spectra enter the noise statistics (Schwinger-Keldysh) [VERIFIED] | 2008.07497v3:main8_1strevision.tex:L1900-1905 (claim 1035) | the same (1 - i sigma) as DRAWS.md section 6; the size of the dropped part | ALREADY STATED (size of the imaginary part; not its spatial consequence) |
| 1f | The noise correlator is hermitian; its antisymmetric part (Klein-Gordon product = commutator) is the J_y component; its contribution to the Fokker-Planck equation vanishes, so a Fokker-Planck description loses the commutator; accurate for sigma << 1 [VERIFIED] | 1703.00447v4:StochaAttractor.tex:L371, L414-422, L454 (claim 1036) | the principle, in the one-point (Fokker-Planck) setting | ALREADY STATED (one-point); the lattice (odd-in-k) consequence not discussed |
| 1g | The imaginary part of the off-diagonal noise element "does not correspond to a classical stochastic noise source" and is dropped [VERIFIED] | 2303.17375v2:Stochastic_Noise_arXiv2.tex:L765, L878-879 (claim 1037) | practice in stochastic delta-N codes | ALREADY STATED |
| 1h | STOLAS: the correct correlation is the real part only (citing 1d); momentum noise dropped [VERIFIED, earlier batch] | 2405.10692v2:draft_JCAP.tex:L340, L352 (DRAWS.md) | lattice stochastic code that avoids the issue | ALREADY STATED |
| 1i | Paper B / recipe / thesis: one draw per pair, f_k "as opposed to |f_k|"; the momentum constraint is checked locally and "a second order violation" is accepted; "switching any sign in our noise spectra yields a violation at first order" [VERIFIED] | 2512.14649 (DRAWS.md section 1); 2502.06783 L463-465, L852-856; 2610.32592v1:appendix.tex:L463-467, chap_SINR.tex:L248 | the prescription F1 diagnoses; no statement of a mean momentum | the object of F1, not prior art for it |
| 1j | Box-mean field momentum, homogeneous momentum-constraint residual, net momentum of a realisation, integrability of the momentum constraint on a torus | queries a1, a6, e1 (0 hits); a2 (48), a5 (21), e2 (39), c1 (27), c4 (9), c7 (20): returned hits in the corpus or fetched read at "momentum constraint" | the GR consequence and its size | NOT FOUND |

Verdict F1: **PARTLY**. What is there: the preferred direction of one-sided travelling waves and the two-wave cure
(preheating codes, since LATTICEEASY); the real-part rule for the field-momentum noise (stochastic inflation theory,
with the very factor 1 - i sigma). What is not: (i) that the numerical-relativity prescription (paper B and its
recipe, the thesis that collects them) and the inflation lattice code family (2102.06378, 2506.11797) use the one-sided
form, against both literatures; (ii) the box-mean momentum it produces, 0.49 to 0.60 of the local size at sigma = 1
(kb run kb-20261202-201348-3b45c32), and the homogeneous momentum-constraint residual in GR (core-20261202-211943-2cbd81b);
(iii) the identity "the dropped imaginary part = the Wronskian = the travelling direction", which joins the two.
[JUDGEMENT on (iii): 1e gives Im P per mode; DRAWS.md section 6 shows the box mean is sum_H k Im(u udot*); no read text
puts the two together.]

## 2. F2: closest prior statements

F2 as worded: the first-order stochastic formalism does not fix second-order quantities (one free function after the
constraints; fixed only after choosing the slicing, the variable that carries the noise and background or local
coefficients), with measured sizes on the skewness of zeta.

| # | Prior statement (paraphrase; label) | Locator | What it covers of F2 | Verdict |
|---|---|---|---|---|
| 2a | Keeping terms that depend on the Ito/Stratonovich parameter alpha "exceeds the accuracy of the stochastic approach in its leading approximation"; corrections to the noise from self-interactions of small-scale modes are at least of the same order [VERIFIED] | 1506.04732v4:stochacorr.tex:L81 (claim 1039) | leading-order formalism does not fix sub-leading terms | ALREADY STATED (general) |
| 2b | N (e-folds) is the right time variable, the only one reproducing QFT results [VERIFIED] | 1506.04732v4:stochacorr.tex:L116 (claim 1040) | one of our three choices (the clock) argued fixed | ALREADY STATED (a choice argued) |
| 2c | The Ito/Stratonovich choice exceeds the accuracy for slow-roll single field, but "strikes back" with more than one degree of freedom (phase space, several fields) [VERIFIED] | 1806.10126v2:arXiv-v2.tex:L100-101 (claim 1038) | choice-dependence beyond leading order with momenta | ALREADY STATED (stochastic calculus, not constraints) |
| 2d | Stochastic differential equations of stochastic inflation have many competing interpretations (how drift and kicks are interlaced) that lead to different evolutions [VERIFIED] | 2411.12465v3:main.tex:L241 (claim 1041) | kick-scheme dependence | ALREADY STATED (scheme), not the GR free function |
| 2e | A consistent treatment beyond leading order must include the terms quadratic in the noises [VERIFIED] | 2605.00476v1:main.tex:L534 (claim 1042) | first-order formalism insufficient at second order | ALREADY STATED (general) |
| 2f | The conventional derivation "can be quantitatively justified only for linear perturbations"; three-point functions need non-Markovian and quadratic-noise terms (abstract) [VERIFIED] | 2611.15050v1:v5.tex:L231, L106 (claim 1043) | second-order quantities (bispectrum) not fixed by the linear formalism | ALREADY STATED (general; for a spectator and slow-roll inflaton, in perturbation theory) |
| 2g | Noise correlators must be gauge-transformed from the flat gauge to the uniform-N gauge [VERIFIED] | 1905.06300v3:BeyondSlowRollStocha.tex:L324-326 (claim 1045) | the slicing of the noise, at first order | ALREADY STATED (slicing matters; first order) |
| 2h | A stochastic formalism built on the momentum constraint, in the uniform Hubble gauge [VERIFIED] | 2107.12735v2:Stochastic_PRD.tex:L576-581 (claim 1046) | another slicing for the noise | ALREADY STATED (choice exists) |
| 2i | Including metric perturbations raises the slicing question for both linearisation and noise, especially beyond slow roll; "stochastic backreaction is still to be formulated consistently from first principles" [VERIFIED] | 2610.32592v1:chap_SIGR.tex:L185 (claim 1044); conclusion.tex:L28 | the authors of paper A/B acknowledge the open choice | ALREADY STATED (as an open problem) |
| 2j | Kicks of the momenta only + constraints leave one free scalar function; three choices (slicing, carrier variable, background or local coefficients) fix it; TT independent; skewness changes 3.7e-4, 4.4e-3, 2.9 % | queries d4, d5 (0 hits); d1 (1), d2 (13), d3 (2), d6 (66), d7 (1), e9 (47): relevant returned hits read | the specific GR statement and the numbers | NOT FOUND |

Verdict F2: **PARTLY**. The general statement is in the literature, recently and explicitly (2e, 2f: the
conventional formalism is justified only at linear order; second-order quantities need quadratic noise and memory),
and two of our three choices are known as choices (clock: 2a-2c; slicing: 2g-2i). What is not found: the
characterisation through the constraints in full GR (one free scalar function, the three named choices, the TT
independence) and any measured size of the effect on a non-Gaussian statistic in a full-GR simulation.

## 3. Searches (so that they can be repeated and extended)

INSPIRE literature search through `python3 -I harness/bin/nrpic-fetch-arxiv --inspire-query "<q>" --size 25`
(sort: most recent, as the tool sets it), 2026-12-03 22:16-22:21Z; answers stored as
`kb-data/meta/inspire/query/<sha16>.json`; table and counts from run kb-20261203-222737-1a856f2. Columns: query id,
family (a momentum constraint, b field-momentum noise, c lattice initial conditions, d beyond leading order, x
citers), query string, hits_total, of the first 25 returned: already in the corpus before this session, fetched now.

| id | fam | query | hits | in corpus | fetched |
|---|---|---|---|---|---|
| a1 | a | `t "stochastic inflation" and t "momentum constraint"` | 0 | 0 | 0 |
| a2 | a | `fulltext "stochastic inflation" and fulltext "momentum constraint" and fulltext "noise"` | 48 | 16 | 1 |
| a3 | a | `t "stochastic" and t "ultra-slow-roll"` | 6 | 4 | 1 |
| a4 | a | `t "stochastic" and t "beyond slow roll"` | 7 | 2 | 3 |
| a5 | a | `fulltext "stochastic inflation" and fulltext "momentum constraint" and fulltext "violated"` | 21 | 9 | 0 |
| a6 | a | `t "separate universe" and t "momentum constraint"` | 0 | 0 | 0 |
| b1 | b | `fulltext "stochastic inflation" and fulltext "real part" and fulltext "cross-correlation" and fulltext "noise"` | 10 | 0 | 1 |
| b2 | b | `t "stochastic inflation" and t "phase space"` | 3 | 0 | 2 |
| b3 | b | `fulltext "stochastic inflation" and fulltext "commutator" and fulltext "classicalization"` | 16 | 2 | 2 |
| b4 | b | `fulltext "stochastic inflation" and fulltext "imaginary part" and fulltext "noise correlation"` | 11 | 0 | 3 |
| b5 | b | `t "quantum-to-classical" and t "stochastic inflation"` | 0 | 0 | 0 |
| b6 | b | `t "stochastic inflation" and t "path integral"` | 1 | 0 | 0 |
| c1 | c | `fulltext "lattice" and fulltext "initial conditions" and fulltext "net momentum" and fulltext "inflation"` | 27 | 0 | 0 |
| c2 | c | `fulltext "left-moving" and fulltext "right-moving" and fulltext "lattice" and fulltext "preheating"` | 22 | 2 | 0 |
| c3 | c | `fulltext "LATTICEEASY" and fulltext "bug"` | 6 | 3 | 1 |
| c4 | c | `fulltext "stochastic" and fulltext "lattice" and fulltext "inflation" and fulltext "hermitian symmetry" and fulltext "momentum"` | 9 | 4 | 0 |
| c5 | c | `t "lattice" and t "initial conditions" and t "inflation"` | 0 | 0 | 0 |
| c6 | c | `fulltext "lattice" and fulltext "inflation" and fulltext "travelling waves" and fulltext "initial conditions"` | 16 | 0 | 0 |
| c7 | c | `fulltext "stochastic inflation" and fulltext "lattice" and fulltext "anisotropy" and fulltext "realisation"` | 20 | 4 | 0 |
| d1 | d | `t "stochastic inflation" and (t "Ito" or t "Stratonovich")` | 1 | 1 | 0 |
| d2 | d | `fulltext "stochastic inflation" and fulltext "Ito" and fulltext "Stratonovich" and fulltext "time variable"` | 13 | 4 | 1 |
| d3 | d | `t "stochastic inflation" and t "gauge"` | 2 | 0 | 0 |
| d4 | d | `t "stochastic inflation" and (t "next-to-leading" or t "beyond leading" or t "higher order")` | 0 | 0 | 0 |
| d5 | d | `t "stochastic" and t "inflation" and t "non-Gaussian noise"` | 0 | 0 | 0 |
| d6 | d | `fulltext "stochastic inflation" and fulltext "second order" and fulltext "slicing" and fulltext "noise"` | 66 | 10 | 0 |
| d7 | d | `t "stochastic inflation" and t "anomalies"` | 1 | 0 | 1 |
| e1 | a | `fulltext "stochastic inflation" and fulltext "net momentum"` | 0 | 0 | 0 |
| e2 | a | `fulltext "stochastic" and fulltext "momentum constraint" and fulltext "homogeneous" and fulltext "residual" and fulltext "inflation" and fulltext "noise"` | 39 | 7 | 0 |
| e3 | b | `fulltext "stochastic inflation" and fulltext "Wronskian" and fulltext "noise" and fulltext "classical"` | 66 | 5 | 1 |
| e4 | c | `fulltext "standing waves" and fulltext "lattice" and fulltext "initial conditions" and fulltext "inflation" and fulltext "random phases"` | 5 | 0 | 0 |
| e5 | c | `fulltext "lattice" and fulltext "random phase" and fulltext "two independent" and fulltext "preheating"` | 14 | 0 | 0 |
| e6 | x | `refersto:arxiv:2512.14649` | 25376 | 0 | 0 |
| e7 | x | `refersto:arxiv:2502.06783` | 25376 | 0 | 0 |
| e8 | x | `refersto:arxiv:2401.08530` | 25376 | 0 | 0 |
| e9 | d | `fulltext "stochastic inflation" and fulltext "time variable" and fulltext "non-Gaussianity" and fulltext "ambiguity"` | 47 | 12 | 0 |

Notes. e6-e8 (`refersto:arxiv:<id>`) returned the whole recent database (25376 records each): the citation form
was not honoured as sent; the citers of paper B (13 citations), of its recipe (14) and of paper A (34) are therefore
NOT searched [TO VERIFY with another query form, e.g. `refersto arxiv:2512.14649`]. Full-text queries match words
anywhere in a paper, so hit counts include unrelated records (c1: hadron physics, axion searches). Sources fetched
(one id per call; ten allowed): 2008.07497, 1703.00447, 1807.09057, 2605.00476, 1806.10126, 2303.17375, 2609.19478,
2006.14597 (e-prints), 0809.4904 (e-print refused by the content check, "truncated gzip stream"; PDF fetched).
Already in the corpus and read at their lines: 2006.15122, 2102.01031, 2610.32592, 2611.15050, 1506.04732, 2411.12465,
1905.06300, 2107.12735, 2405.10692, 2512.14649, 2502.06783, hep-ph/0011159, 2102.06378, 2506.11797.

## 4. What a paper of ours would have to cite

- F1: 2006.15122 (preferred direction, left+right-moving waves) and 2102.01031 (CosmoLattice); hep-ph/0011159 and
  the LATTICEEASY documentation they cite (Felder:2000hq; not read); 0809.4904 (two independent amplitudes; the
  random-number defect); 2008.07497 (real part only, the 1 - i sigma spectrum), 1703.00447 (losing the commutator),
  2303.17375 (dropping the imaginary part), 2405.10692 (STOLAS, real part, no momentum noise); the prescriptions
  diagnosed: 2401.08530 (paper A, the two-draw operator form read literally), 2512.14649 (paper B), 2502.06783 (the
  recipe), 2610.32592 (thesis, same recipe), 2102.06378 and 2506.11797 (inflation lattice codes with one draw and
  the same random numbers for the velocity).
- F2: 1506.04732, 1806.10126, 2411.12465 (stochastic calculus and clock), 2605.00476 and 2611.15050 (second order
  needs quadratic noise and memory; the closest prior statement), 1905.06300 and 2107.12735 (slicing of the noise),
  2610.32592 (open problem in full GR), and the two papers whose systems are compared (2401.08530, 2512.14649).

## 5. What a specialist would most likely object [JUDGEMENT]

F1:
1. "Known since LATTICEEASY": the review (1a) says one-sided waves pick a direction and uses two independent waves.
   Answer: yes for the mechanism; what is new is that the NR stochastic prescription and the inflation lattice codes
   re-introduced it, and that in GR it is not harmless: it is a homogeneous source in the momentum constraint.
2. "Irrelevant once nonlinearities kick in" (the review's own words) and "spectra and one-point moments are
   unchanged" (our F1 says so): what observable changes? A paper must show one (the momentum-constraint residual,
   an odd-parity two-point function, the box-mean shift or a frame drift) or say it is a consistency defect only.
3. "Suppressed by sigma" (1e): with sigma << 1, as in stochastic delta N, Im/Re = sigma and the effect is small;
   it is large only at sigma ~ 1 (paper B) or at the sub-Hubble start of lattice codes. The paper must state the
   sigma dependence (DRAWS.md section 6 has it: 0.084 at sigma = 0.1).
4. "Second order": the residual is quadratic in the noise amplitude, the same order as violations paper B accepts
   (2512.14649 L541). Answer: it is homogeneous, does not converge away with resolution, and on a periodic box the
   integral of the momentum constraint is a condition on the data [JUDGEMENT; TO VERIFY by a derivation before a
   paper says it].
5. "The operator form already has two draws" (paper A L452-463 read literally): then the defect is in the later
   recipe only; the paper must quote both and say which runs used which.

F2:
1. "This is the known breakdown of stochastic inflation at second order" (2e, 2f; 2a): the free function is the
   truncation's ambiguity, fixed only by including quadratic noise and memory; a choice among first-order
   completions is not a prediction. The paper must present the free function as a measure of that ambiguity, not as
   a new physical effect, and compare with 2611.15050's in-in three-point result where the set-ups overlap.
2. "The clock is fixed: N" (2b) and "the slicing is fixed: uniform N" (2g) or "uniform Hubble" (2h): the paper must
   explain why full GR with a 1+log or Friedmann lapse does not inherit those choices, or adopt one and quote the
   others as a bracket.
3. "32^3, |n| <= 8 only": the measured sizes (3.7e-4, 4.4e-3, 2.9 per cent) are at one small mesh and band (plan row
   F2 says so); a referee will ask for the production band and a convergence statement.

## 6. Predictions and outcomes (JOURNAL b74-1 to b74-4)

P-F1a HOLDS (no read text states a net momentum or a homogeneous momentum-constraint residual of a realisation).
P-F1b REFUTED IN PART: two-draw construction found where predicted (2006.15122, 0809.4904), but the review names the
preferred direction as its reason, and the LATTICEEASY "bug" is a random-number defect. P-F1c HOLDS (2008.07497 and
1703.00447; 1408.5002 not fetched). P-F1d HOLDS (the momentum constraint in the ultra-slow-roll debate is the
separate-universe link, 2610.32592 chap_SIGR L228-233; 1807.09057 has no "momentum constraint" in its text). P-F2
HOLDS (PARTLY), with Cruces-Kuroda in place of the EFT papers I named. P-Q REFUTED IN PART: the specific queries
a1, a6, e1 have 0 hits, but c2 ("left-moving" and "right-moving" and "lattice" and "preheating") returned the two
corpus papers with the statement.
