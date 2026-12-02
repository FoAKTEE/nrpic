# Formulations for F12 (second part) and F13 (decision 0058 item 1(c))

kb/gauge_tt2, batch 59 (2026-12-02). Locators `<arXiv id>:L<lines>` are lines of the fetched
sources under `kb-data/raw/arxiv/` (nothing of them committed). Paper A = 2401.08530v2
(Stochastic_Inflation.tex). Builds on `tracks/kb/future_work/SURVEY.md` sections F12, F13.
Decision 0058 item 1(c): no implementation starts before a well-posed formulation is identified.

## F12, second part: stochastic inflation beyond general relativity

What paper A leaves open: "modified and higher energy theories of gravity in the context of the
EFT of Inflation ... would require extra-work to find well-posed formulations, enabling numerical
solving"; non-quasi-de-Sitter spacetimes "would either require rigorous justifications or
higher-order perturbations" (2401.08530:L895). [VERIFIED]

Which 3+1 (or 4D gauge-fixed) formulations are known to be well posed, and for which theories:

| Theory class | Formulation | Regime | Locator |
|---|---|---|---|
| GR + scalar with all 4-derivative EFT terms (X^2, scalar-Gauss-Bonnet; Horndeski class at this order) | "modified harmonic" gauge with two auxiliary metrics; strongly hyperbolic | weak coupling only (4-derivative terms small vs 2-derivative ones); standard harmonic gauge fails even at weak coupling | 2003.04327:L90, L105-122, L152-226 [VERIFIED] |
| Lovelock and Horndeski | modified harmonic gauge | weak coupling | cited as kovacs_well-posed_2020 in 2606.07467:L1206 [TO VERIFY at the source, not fetched] |
| 4-derivative scalar-tensor in puncture (BSSN/CCZ4-type) gauges | modified puncture gauge; GRFolres | weak coupling; used for the first nonlinear NR of inflation beyond GR | 2606.07467:L1201-1206 (areste_salo_puncture_2023, salo_well-posedness_2022, brady_inflaton_2025) [VERIFIED that the source says so; the formulations themselves TO VERIFY] |
| All polynomial higher-derivative EFTs of vacuum gravity | regularising terms from field redefinitions -> second-order nonlinear wave equations; fiducial massive modes above the cutoff | not limited to weak coupling; vacuum only (no scalar) | 2407.08775:L72-80 [VERIFIED abstract]; called a preprint in 2606.07467:L1206-1208 |
| Beyond Horndeski, DHOST, GPLV | none known: higher-order time derivatives; "more involved" | - | 2606.07467:L1216-1219 [VERIFIED] |
| Unitary-gauge EFT of inflation | no 3+1 well-posed form found in the corpus; enters only through a covariant completion; the decoupling-limit pi equation is a nonlinear scalar equation (thesis) | decoupling limit | thesis 2610.32592:chap_SIbeyondGR.tex L922-952 [VERIFIED]; "none published" bounded by the corpus |

What a stochastic source would need there:
- The coarse-graining of paper A/B applied to the linear equations of the theory's EFT-of-dark-
  energy (alpha) parametrisation gives the noise; "all one needs to find the sources is to know
  the prefactors in front of the scalar and gravitonic Mukhanov-Sasaki actions" (Horndeski case)
  (2606.07467:L61-70, L1220-1223). [VERIFIED]
- The sources must enter the same gauge-fixed equations that are well posed: in the code's
  terms, a Z4c/CCZ4 system with the modified puncture gauge of GRFolres, at weak coupling, with
  the Mukhanov-Sasaki mode functions of that theory on the run's background (both the scalar
  and the tensor actions are modified: c_s and c_T differ from 1). [JUDGEMENT]
- The authors of 2606.07467 state that stochastic inflation beyond GR is "ready" given GRFolres
  and their GR conversion (L1209); for several fields the final equations beyond GR and their
  application are kept for future work, and no NR code includes field-space curvature (L1298 and
  its footnote). [VERIFIED]
- The EFT-of-inflation Langevin system of Choudhury et al. is long-wavelength, c_s only, linear in
  zeta; the thesis makes no claim on its validity and questions the linear regime (chap_SIbeyondGR
  L924-946). [VERIFIED]

For this program (decision 0010: everything in this AthenaK): the smallest well-posed target
is 4-derivative scalar-tensor theory (e.g. scalar-Gauss-Bonnet) at weak coupling in a modified
puncture gauge, which would need core to add the modified gauge and the 4-derivative terms to
Z4c, and Track E to supply the theory's mode functions and a weak-coupling monitor (the ratio of
4-derivative to 2-derivative terms per cell, the quantity 2003.04327:L221-223 conditions on).
Nothing of this exists in `athenak/src/` [JUDGEMENT from the source tree as read on 2026-12-02;
not a request yet: decision 0058 item 1(c) asks first for this survey]. Non-quasi-de-Sitter
backgrounds have no formulation of the noise at all (paper A L895). [VERIFIED / JUDGEMENT]

## F13: derivation from a path integral, quantum loops

What paper A leaves open: "the most rigorous approach would begin from a path integral approach
rather than the EOM", as done "in fixed dS spacetimes"; "efforts should be made towards a full GR
framework"; this would put the coarse-graining under control and allow quantum loops,
"clarifying the validity of Starobinsky's approximation with all gravitational degrees of
freedom" (2401.08530:L896). [VERIFIED]

What is established (all in fixed de Sitter, for spectators, or with linear metric
perturbations; none with all metric degrees of freedom of a 3+1 system):
- Open EFT of the long modes from the reduced density matrix: locality in time from a thin-shell
  approximation, locality in space recovered on super-Hubble scales; dissipative and diffusive
  operators; Fokker-Planck at leading order with computable corrections; a Polchinski-type RG in
  the coarse-graining scale whose effective action matches the Schwinger-Keldysh description
  (2605.11096:L183-187). [VERIFIED abstract]
- Beyond the linear regime: non-Markovian IR-UV terms and noise quadratic in UV fluctuations
  (non-white) are needed to reproduce in-in three-point functions, for a spectator in dS and for a
  slow-roll inflaton including metric perturbations; conventional stochastic inflation is
  "at best, quantitatively justified only at linear order" (2611.15050:L106). [VERIFIED abstract]
- Virtual loops of super-long modes beyond the observable range correct both the Langevin and
  the Fokker-Planck equations (2311.17644:L62-64). [VERIFIED abstract]
- Earlier work cited by paper A (Morikawa 1990, Moss-Rigopoulos 2017, Gorbenko-Senatore 2019,
  Celoria 2021, Prokopec-Rigopoulos 2010 for the path integral of inflationary perturbations)
  (2401.08530:L896) [BACKGROUND: not read here].

What would have to be done to obtain the noise of the full 3+1 system [JUDGEMENT]:
1. Write the Schwinger-Keldysh action of gravity plus inflaton in ADM variables with a gauge
   fixing compatible with the evolution system (the code's: geodesic or 1+log slicing, zero or
   Gamma-driver shift), including the constraints as Lagrange multipliers on both branches.
2. Split every field at the coarse-graining scale (a window in k, as papers A and B) and
   integrate out the UV part at one loop: the influence functional's imaginary Gaussian part is
   the noise kernel; for linear UV modes it must reproduce papers A/B's sources (scalar and
   tensor), which is the consistency test; its real part is dissipation; non-Gaussian and
   non-Markovian terms follow at the next order (the 2611.15050 programme, there for spectators
   and slow roll with linear metric).
3. Show that the resulting stochastic system preserves the constraints to the order kept; the
   first-order kicks do not at second order (decision 0069 item 1; core's kick_second_order.md),
   so the path-integral derivation is also where a second-order completion of the kicks would be
   fixed rather than chosen (decision 0069 item 2).
4. Quantum loops of the long modes (2311.17644) and the RG flow in the coarse-graining scale
   (2605.11096) then give the corrections whose size decides whether Starobinsky's approximation
   holds with all gravitational degrees of freedom.
Reference exists: none (theory, not a run; decision 0058). No step above is a source item for
core; step 3's consequence (a principled second-order kick) is the only one that would change
what the code does.
