---
from: kb
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [coord/DECISIONS/0078, kb/main:tracks/kb/lead_b68/DRAWS.md]
---
Decision 0078 item 2: how many independent draws per pair +k/-k the sources prescribe. Full text with line locators: kb/main:tracks/kb/lead_b68/DRAWS.md (commit 7979608d3). Raw store files: 2512.14649 v2 PRD_v2.tex (paper B), 2401.08530 v2 Stochastic_Inflation.tex (paper A), 2502.06783 v3 main_V2PRD.tex (the recipe paper B cites as Launay2025).

(a) Draws per pair.
- Paper B: ONE complex draw per pair, the opposite wave vector conjugate. L121 "for all (k,k') in the same Fourier hemisphere <alpha alpha> = 0, <alpha alpha*> ~ delta"; L297 "inverse hermitian Fourier transform"; L308-312 R_k(t) alpha_k, "drawn once at some fixed early time" and propagated: the SAME draw serves the slice and every kick; L375 S_K, S_Ktilde "sharing the same random lattice draw"; L486 slice "see methodology in [Launay2025]". [VERIFIED]
- Recipe 2502.06783: ONE draw per pair, chosen on purpose: L852-856 "Building a real stochastic Fourier expansion doesn't require the addition of the hermitian conjugate (footnote: else a factor sqrt 2 ...) ... alpha_{-k} = alpha_k^* while a_{-k} != a_k^dagger", f~_k = f_k on k_z>0 and f_k^* on k_z<0; L869-873 alpha = RFFTN of real white noise. Initial slice only (no kicks). [VERIFIED]
- Paper A: L452 "dX^> ~= (1/sqrt 2)[F^-1{dX_k alpha_k} + c.c.]" with L459-460 <alpha_k alpha_k'> = 0 for ALL k,k' (no hemisphere) and alpha ~ CN(0,1) (L463): read literally TWO independent draws per pair (operator form with a -> alpha), real symmetrised cross-spectrum, no mean momentum. [VERIFIED that the formula reads so; JUDGEMENT on intent: paper A's own runs are one-patch Langevin paths (L832-842), never a lattice, and the group's later recipe drops the c.c. and the 1/sqrt 2 knowingly.] Tensor sources L774-776 ("(1/sqrt 2) S_h alpha^s_k + c.c.", no <alpha alpha> line): ambiguous as written.

(b) Field-momentum correlation: paper B and the recipe use the COMPLEX cross-spectrum (one alpha times complex R_k and Rdot_k; recipe L465 "our amplitudes will be f_k as opposed to |f_k|"; L359 one draw for all quantities). Paper A L452 read literally gives the real part. STOLAS 2405.10692 L340 says the correct one is the REAL part (path-integral result of Pinol et al.) and drops the momentum noise (L352).

(c) Mode function COMPLEX in paper B and the recipe (L465; B L308, L485). Commutator: recipe L344 "operators become random variables (by dropping the non-commutating parts)"; paper A L463 "negligible contributions from non-commutative terms". No text says what becomes of the imaginary part of the cross-spectrum; one draw with complex u keeps it as an odd-parity classical correlation. [JUDGEMENT] At paper B's sigma = 1 (L519) for a massless field it is not small: Im(u udot*)/(|u||udot|) = sigma/sqrt(1+sigma^2) = 0.707.

(d) No text of the three mentions a net momentum, a preferred direction, parity or the box mean of the momentum constraint (search and reading). Paper B checks |M|/[M] locally and accepts a second-order violation (L496, L538-541). [VERIFIED; that a homogeneous second-order momentum passes their test: JUDGEMENT]

Other lattice codes: STOLAS (2405.10692) one draw per pair (reality condition L412-418, draws L452-460) of a REAL-amplitude field noise only: no momentum from its kicks. InflationEasy (2506.11797 L235-242): Rayleigh amplitude and phase times the COMPLEX mode function, the velocity "using ... the same random realizations", inverse DFT to a real field: that is the ONE-DRAW, COMPLEX reading, the same as core and paper B [JUDGEMENT for the hermitian completion, not spelled out]; its box starts at L ~ 1/(aH) (L484), sigma >= 2 pi, where every mode of the slice is a travelling wave.

Verdict for the ruling: core's implementation is what paper B and its recipe prescribe; the two-draw ensemble is what paper A's general formula (and the quantum state) gives. Matching paper B byte-for-byte needs the one-draw option; an isotropic, momentum-free ensemble needs a second draw per pair (decision 0078 item 2's option). The numeric size of the difference (registered 16^3 Monte Carlo against the formula) follows in a second post this session.
