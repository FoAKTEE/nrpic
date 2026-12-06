# The zero-point energy of the lattice modes in the expansion: what the lattice literature does

kb lead batch 78, 2026-12-06 (decision 0090 item 5). Package `tracks/kb/zero_point/`. Every locator below is
`<arXiv id>v<N>:<file>:L<lines>` in `kb-data/raw/arxiv/<id>/v<N>/src/`, read at those lines in this session;
the claims of section 4 carry them in the knowledge base (snapshot kb-20261206-3a8816e).

## Paragraph for a deck header

Published practice [VERIFIED at the lines of the table]: lattice simulations of inflation and preheating that
start every lattice mode in its vacuum state let the fluctuations gravitate through the box average. The scale
factor follows the volume-averaged energy and pressure (LATTICEEASY hep-ph/0011159 L209-222; CosmoLattice
2006.15122 L628; InflationEasy 2506.11797 L91-114; 2410.23942 L447-451; DEFROST 0809.4904 Eqs. 9-10). The
inflation codes put the lattice-averaged vacuum gradient energy into the initial Hubble rate on purpose: they
write that vacuum fluctuations "should not source the background equations" but that leaving the term out
"would introduce a residual curvature term into the second Friedmann equation" (2506.11797 L222; 2102.06378
InflationSim.tex L640), and that the UV-divergent energy is "not subtracted in the lattice computation, as this
would lead to an unphysical spatial curvature" (2209.13616 chapter04.tex L465). None of the 22 sources read
subtracts the zero-point energy from the expansion or adds a counter-term to the potential for it, and none
prints its size. The numerical-relativity papers solve the constraints at linear order only and leave the
second-order fluctuation energy as a constraint violation (1907.10601 GABERel.tex L323-340; 2412.19731
results.tex L294-299; 2502.06783 L368). One of them names the problem ("the vacuum energy might need to be
removed") and keeps it small by populating modes only up to k = sigma aH with sigma = 4 to 4.5, "to stay within
perturbation theory and negligible backreaction at the initial time" (2502.06783 L380-381, L590, L691). Where a
paper acts on the UV at all, it restricts the band: an explicit cut-off or window (CosmoLattice kCutOff
2102.01031 L1000; DEFROST's Gaussian cut-off below Nyquist, Eq. 38; GABERel and 2504.08939 windows at a
fraction of Nyquist; 2412.19731's tanh window; the stochastic-inflation NR papers put only modes with k below
sigma aH on the grid, 2512.14649 PRD_v2.tex L177). It never subtracts. Our ruling, state the printed shift of
K_0 in every deck, keeps the published practice of leaving the energy in, and it is stricter, because the papers
do not print the size [JUDGEMENT]. The alternative the papers use is a restricted band, not a counter-term
[JUDGEMENT]. Our solved slice also differs from them in one respect: it puts the energy into K_0 exactly, at
second order. The NR papers leave it as a second-order violation of the Hamiltonian constraint. The Friedmann
codes put it into H, which is what our K_0 does.

## 1. The question and our number

Decision 0090 item 5: with every lattice mode in its vacuum state, core's constraint-solved slice
(`<problem> slice_constraints = solved`, branch core/vacuum-slice) puts the modes' zero-point energy into the
mean expansion. K_0 (= -3) moves by -3.766e-7 at 32 cells and -6.0125e-6 at 64 cells on the F6 deck (run
core-20261205-165118-6b78e30, `tracks/core/interfaces/vacuum_slice.md` section 6 on that branch). The ratio is
15.97, which is 2^4 to 0.2 per cent [VERIFIED by arithmetic on those two numbers]. Scaled by 8^4 = 4096 to 512
cells it is -0.0246, 0.82 per cent of K_0 [JUDGEMENT: an extrapolation, not a run]. Since K_0^2 is proportional
to the mean energy density, that is about 1.6 per cent of the background energy density. The question: what do
the lattice papers do with this energy, and do they use a counter-term or a restricted band?

## 2. Verdict table

Columns: (a) do the fluctuations enter the expansion law, or only the homogeneous field; (b) is the vacuum
(zero-point) part of the energy or the variance subtracted, cut off, or left in, and how is the cut-off chosen;
(c) is its size stated; (d) in a code that solves the constraints, what is done.

| Source | Locator | (a) expansion | (b) vacuum part | (c) size | (d) constraints | Quoted line (short) |
|---|---|---|---|---|---|---|
| LATTICEEASY, hep-ph/0011159 | lepaper.tex L209-222, L244-248 | yes, Friedmann with rho, p | left in; vacuum <\|f_k\|^2> = 1/(2 omega_k) on the lattice | no | none (FLRW) | "if expansion is being calculated self-consistently the program solves the Friedmann equations" |
| DEFROST, 0809.4904 (PDF only, text in scratch/kb/tmp/b74/defrost/) | Eqs. 9-10 (p. 3), Eqs. 37-38 (p. 5) | yes, averaged Einstein equations, H from <rho+3p> | the UV divergence of the vacuum correlation is regularised by a Gaussian cut-off at a scale q below Nyquist | no | none | "we have to regularize this divergence, which we do by introducing a Gaussian cut-off at some scale q below the Nyquist frequency" |
| Art of simulating I, 2006.15122 | main.tex L628, L2708-2712, L2961, L244 | yes, volume averages into Friedmann | left in; classical approach valid for n_k >> 1 (L244) | qualitative: "a very small fraction of the initial energy is stored in ... inflaton gradient energies" (L2961) | none (Hubble constraint as a check) | "we then need to take first a volume average of the local expressions ..., so that we obtain the background energy and pressure densities" |
| CosmoLattice, 2102.01031 | mainV2.tex L1000, L1156-1160, L563 | yes | optional hard cut-off kCutOff (amplitudes above set to zero); default none | no | none (Hubble constraint printed) | "Not specifying kCutOff implies not having an initial cut-off" |
| Art of simulating II, 2512.15627 | initialconditions.tex L5, L139-152 | (same codes) | vacuum spectra or a spectrum taken from the linear regime | no | none | not about the zero-point energy |
| InflationEasy, 2506.11797 | main.tex L91-114, L217-222, L475-484, L745 | yes, a'' from <rho>, <p>; first Friedmann as check | left in, on purpose; every lattice mode up to k_UV = 2 sqrt(3) N/L populated, L ~ 1/(aH) | no | none (FLRW) | "While quantum vacuum fluctuations should not source the background equations, their inclusion here reflects the semi-classical approximation" |
| Lattice simulations of inflation, 2102.06378 | InflationSim.tex L640 (L642 a comment) | yes | left in, same wording as 2506.11797 | only in a commented-out line: "only changes the value of H on sub-percent levels" (L642, a comment, not a result) | none | "quantum vacuum sub-horizon fluctuations should not contribute to the Friedmann equations. However, we still include them" |
| Caravano thesis, 2209.13616 | chapter03.tex L246, L365-370; chapter04.tex L465, L484 | yes | left in; subtraction rejected explicitly | qualitative (gauge-field energy above the renormalised value early on) | none | "These UV-divergent contributions are not subtracted in the lattice computation, as this would lead to an unphysical spatial curvature in the first Friedmann equations" |
| USR on the lattice I, 2410.23942 | main.tex L447-451, L455-480, L719 | yes, mean rho and p | left in; all lattice momenta in Bunch-Davies at N = -2, band 0.22-45 k_ref (Nyquist) | qualitative: K ~ G at the start (L719; energy fractions in a figure) | none (FLRW) | "this does not affect the dynamics of the field, which on sub-Hubble scales is trivial" |
| USR on the lattice II, 2506.11795 | main.tex L350-357 | (the runs of I) | as I | no | none | reuses the 15 simulations of paper I |
| Lattice SIGW, 2604.03628 | main.tex L643-644, L685, L695 | yes ("homogeneous Friedmann equations" with lattice sources, L695) | for the inflationary GW part: an arbitrary cut-off, renormalisation left for future work | no | none | "the computation must be properly renormalized ... we ... set an arbitrary cut-off" |
| GABERel, 1907.10601 | GABERel.tex L302-345 | full GR | window above xi_c times Nyquist; vacuum left in below it | no | linearised constraints: K_0 = -3H of the background, delta K from CPT; true only at linear order | "this is only strictly true at the linear level, but is sufficient" |
| NR preheating, 2504.08939 | main.tex L66, L203-209, L228 | full GR | window, xi = 1/8 of Nyquist | box-averaged Friedmann violation 0.005 per cent (all effects, not the zero-point alone) | as GABERel (linear) | "In simulations of preheating, typically the Hubble expansion is sourced via [Friedmann] using the density averaged over the whole box" |
| Tensor vacuum in NR, 2412.19731 | numerical-methods.tex L31, L36-46, L140-150; results.tex L245, L294-299 | full GR; H_0 from the homogeneous Friedmann equation | tanh window at k_*; tensor energy not put into the initial matter sector | second-order violation shown in a figure, not as a share of H^2 | constraints satisfied at first order; second-order violation tracked as H_h = H_abs - 12 H^2 | "Where this gravitational wave energy density is fully accounted for in the initial matter sector ..., the constraints may be satisfied beyond second order" |
| Bunch-Davies in NR, 2502.06783 | main_V2PRD.tex L368, L380-381, L590, L691, L950-956 | full GR | restricted band k <= sigma aH, sigma = 4, 4.5; regularisation (adiabatic) discussed, not used | no; constraint violation against sigma in a figure | linear constraints; violation at second order | "the vacuum energy might need to be removed as only its late products are gravity-friendly" |
| Stochastic inflation in NR, 2512.14649 and 2401.08530 | PRD_v2.tex L177; Stochastic_Inflation.tex L443 | full GR | only coarse-grained modes k < sigma aH on the grid (window) | no | (as 2502.06783) | "a window function chosen to have support on long wavelengths" |
| Gradient-expansion lattice, 2604.00978 | main.tex L1393-1407 | local Friedmann with curvature | adiabatic vacuum on the lattice modes; initial H from the homogeneous Friedmann equation | no | psi = 0 at start | "such that the (initial) background Hubble rate satisfies the Friedmann equation [of the homogeneous field]" |
| Mass renormalisation, 2204.11867 | rg-effects-bec.tex L124-127, L240-241 | flat space | the vacuum variance renormalises the mean-field mass; the bare lattice potential is mapped to an effective one (no counter-term added to the dynamics) | yes, for the mass (figures) | none | "identifying the tree-level Euclidean potential with the bare lattice potential is not correct" |
| Classical lattice vs 2PI, 2406.17468 | main.tex L189, L219-222, L274 | no: spectator on a background solved separately | vacuum subtracted from variances and spectra in the analysis only | figures | none | "we need to perform a similar subtraction of the vacuum contribution from the two-point function measured on the lattice" |
| Ricci reheating, 2404.17654 | draft.tex L209, L243 | yes (both sectors) | standard vacuum spectra for the inflaton | no | none | not about the zero-point energy |
| Jordan-frame lattice, 2112.08388 | draft.tex L285, L733 | yes | not discussed | no | Hubble constraint as a check | not about the zero-point energy |

Summary of (a) to (d) over the 22 sources. (a): every expanding-box code lets the fluctuations into the
expansion through the box average. 2406.17468 is the exception: its spectator evolves on a background solved
separately. (b): left in, or kept out by a restricted band or window. A subtraction appears only in analysis,
never in the dynamics (2406.17468; the renormalised analytical comparison of 2209.13616 and 2604.03628). A
counter-term in the potential appears in none. (c): no source states the size of the zero-point term in its
expansion rate. (d): every NR source that populates vacuum modes solves the constraints at linear order and
leaves a second-order violation, or keeps the band near aH. None solves them non-linearly with the fluctuation
energy in K_0, as our solved slice does.

## 3. What we did not find

- No source prints the size of the zero-point energy's effect on H or K. The only number is a commented-out line
  in 2102.06378 (L642, "sub-percent levels"), and comments are not results.
- No counter-term in the potential (a constant taken from V to cancel the mean vacuum energy), and no
  vacuum-subtracted energy density in any expansion law.
- No NR code that solves the Hamiltonian constraint non-linearly with every lattice mode in its vacuum state.
  CTTK (an elliptic initial-data solver used for inflation with GRChombo) was not read in this session.
- The LATTICEEASY documentation (the program's manual) is not in the store. The program paper hep-ph/0011159 is,
  and it does not discuss the point.
- Not read: Khlebnikov-Tkachev and Prokopec-Roos (the classical-lattice originals, cited at 2006.15122 L244),
  the adiabatic-regularisation papers cited by 2502.06783 (Durrer09, pla23), and Agocs et al. (Agocs20).
- Hits of the full-text queries that were not read (z1: 130 hits, quantum-cosmology and dark-energy papers
  among the first 25; z5: 39; n2: 28, 14 in the corpus) may hold more. See the query table.

## 4. Claims added to the knowledge base

23 claims, label fulltext, each added and verified at the locator in one plan
(`plans/plan_claims.json`, run B): claims 1047-1069 (the dry run in scratch gave these ids, every locator row
resolved; the applied run is named in section 8). Papers: 2506.11797 (3),
2102.06378, 2209.13616, 2410.23942 (3), 2502.06783 (4), 1907.10601 (2), 2412.19731, 2604.03628, 2006.15122,
2102.01031, 2504.08939, 2406.17468, 2204.11867, 2604.00978, hep-ph/0011159. DEFROST (0809.4904, PDF only, not
ingested) has no claim. Its statements are cited by equation number from the PDF text read in batch 74.

## 5. The size, compared [JUDGEMENT]

A continuum estimate of the zero-point share of a massless field with every mode up to k_UV = sigma a H in its
vacuum is R = rho_zp/(3 H^2 M_p^2) = sigma^4 (H/M_p)^2/(48 pi^2) (figure panel b; `scripts/zp_table.py`).
- 2502.06783 (sigma = 4 to 4.5): R is about 1e-11 at H/M_p = 1e-5. Negligible.
- 2410.23942, sigma = 45 e^2, about 330 at the start if H is constant (derived from its stated band, L478-480):
  R is about 2.6e-3 at H/M_p = 1e-5.
- InflationEasy with N = 128 and L = 1/(aH), sigma about 443 (derived from L481-484): R is about 8e-3 at
  H/M_p = 1e-5.

The H/M_p of those papers was not read here. The lines span 1e-6 to 1e-4. Our measured shift scales as the
fourth power of the cut-off, as this R does. Our 512-cell extrapolation, about 1.6 per cent of the energy
density (2 delta K_0/K_0), lies in the range the Friedmann lattice codes would reach with their bands at
H/M_p of order 1e-5. They leave it in without printing it. The figure was looked at:
`figures/fig_zero_point.png`.

## 6. Predictions (JOURNAL b78-1) against the reading

- P-ZP1 (preheating codes) HELD in substance: the expansion follows the box averages, the vacuum part is left in,
  and no subtraction is made. Two clauses failed. "Initial Hubble rate from the homogeneous field alone" is not
  stated by LATTICEEASY or CosmoLattice in the passages read, so it is not confirmed. "At least one states the
  violation or the size" held only qualitatively (2006.15122 L2961: "a very small fraction"; no number).
- P-ZP2 (inflation lattice papers) HELD in substance: averages enter, the vacuum is left in, and there is no
  counter-term and no number. One part FAILED: "kept small by a band near the Hubble scale" is wrong for the
  Friedmann codes. They populate every lattice mode to Nyquist (2506.11797 L475-484; 2410.23942 L455-480), with
  sigma of a few hundred. A second part was not anticipated: the vacuum gradient energy is put into the
  INITIAL H on purpose, to avoid a residual curvature (2506.11797 L222).
- P-ZP3 (NR papers) PARTLY REFUTED. "The Hamiltonian constraint is solved with the fluctuation energy included
  (through K or the conformal factor)" is false for all four NR sources read. They solve the constraints at
  linear order only, with K_0 = -3H of the background, and leave the second-order energy as a violation. "At most
  one names the zero-point energy" held: 2502.06783 L380. "Nothing subtracted" held.
- P-ZP4 (overall) HELD: the practice is left in and kept small by a restricted band where anything is done, with
  no counter-term. "Most inflation papers restrict the band" holds for the NR papers. It fails for the Friedmann
  lattice codes, which populate every mode.
- P-ZPQ: z1 under 25 hits FAILED (130). z3 and n1 held. "z6 returns a paper not in the store" FAILED: 2102.06378
  was already in it. "At least one returned paper not yet in the store states the treatment" HELD:
  2209.13616 chapter04 L465 was found through the bibliography of 2506.11797, and 2406.17468 came from query z4.

## 7. Queries and fetches

Ten INSPIRE queries (`queries.tsv`; families z and n; answers in `kb-data/meta/inspire/query/`). Hit counts and
corpus coverage are in `results/query_table.tsv` and figure panel (a). Six ids were fetched, one per call (cap
six): 2204.11867, 2404.17654, 2209.13616, 2512.15627, 2406.17468, 2112.08388. Three of them (2404.17654,
2512.15627, 2112.08388) turned out to say nothing on the point; this is recorded as such.

## 8. Runs

- Run A, kb-20261206-140425-180e0f3: query table and figure (`results/`, `figures/`); ingest of the six sources
  (five "ok", the thesis 2209.13616 "review" with score 0.697); vectors clean.
- Run B, kb-20261206-140836-f42fa61: claims 1047-1069 added and verified, every locator row resolved, other
  rows unchanged (equal to the dry run).
- Run C, kb-20261206-140846-4be8630: verify-downloads (exit 1 for the two known problems, gr-qc/9412071 and
  0809.4904), QA (parse 765 of 794, 96.3 per cent; golden hybrid 28/32 papers, rerank 28/32; claims 1069, locator
  rows 1500 of 1500 resolved), snapshot **kb-20261206-3a8816e** (db/current), disk reading.

Cite this reading as `tracks/kb/zero_point/ZERO_POINT.md` (kb/main) with snapshot kb-20261206-3a8816e.
