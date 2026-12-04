# DRAWS: which statements of Track E could depend on the ensemble of the draws

Lead of E, batch 70 (2026-12-02); amended batch 75 (2026-12-04) with the second agent's check
`draws/check/CHECK.md` (batch 74; derivation committed before core's was read) and decision 0086 items 3 and 4.
Decisions 0078 item 2, 0079 items 1-2, 0080 item 2(d), 0086 items 3-4. Our runs follow paper B's printed
prescription (one complex draw per pair of opposite wave vectors; decision 0079 item 2(a)); the two-draw ensemble is
an option of release core-v0.13 (`<scalar_field> noise_draws = independent`). Measured here on processors, scouting,
at 32^3 with the band |n| <= 8, the G3 deck, eight seeds x two signs per ensemble (`draws/JOURNAL.md` entries 1-2;
runs E-20261202-220215-015ea59 members, E-20261202-223858-697c3bf and E-20261202-225200-f7f7997 readings; pair members
of E-20261202-124925-ab2a243 shown byte-identical to the option's pair members, D1). The second agent's runs:
E-20261203-222116-6e4a389 (Monte Carlo of the algebra), E-20261203-222814-03f48b1 (50 members on the v0.13 processor
build), readings E-20261203-223550-67906ea, -223553-a3667c9, -223556-bb21e38, and its re-reading of our eight-seed
pairs E-20261203-223350-ed897b0.

**Derivation** (core's, decision 0080 item 2; rederived independently in `draws/check/DERIVATION.md`, which agrees
term by term): at first order a mode is c xi with one draw and Re(c) xi1 + Im(c) xi2 with two. Every same-point
covariance of two first-order fields is the real part of a sum of Re(a b*) and Im(a b*) terms; with one draw the
Im(a b*) part survives in a same-point product only when the two factors carry together an ODD number of spatial
derivatives (it is odd in the wave vector and the sum runs over one hemisphere). So **every one-point moment of
parity-even first-order quantities has the same expectation in both ensembles** (decision 0086 item 3; this corrects
the batch-70 wording "every one-point moment of first-order fields", which also stood in decisions 0080 item 2 and
0081 item 1 and in core's interface text). What differs is the class of same-point bilinears with an odd number of
derivatives (the box mean of the momentum density Pi d_i phi, K d_i chi, At_ij d_x gt_ij, every homogeneous vector or
odd-rank tensor built from two first-order fields: dipoles and net momenta), the odd (imaginary) part of cross and
unequal-time correlations, and what is built on them.

**Prior work (decision 0086 item 4; kb's search `git show origin/kb/main:tracks/kb/novelty_f1f2/NOVELTY.md`, claims
1032-1046).** The mechanism behind the row "box mean of the momentum constraint" (finding F1 of the cluster plan) is
in the literature and is not ours: one travelling wave per lattice mode selects a direction, and two waves with
independent phases (two draws) remove it, in the lattice codes of preheating (arXiv:2006.15122 main.tex L2753-2758;
arXiv:2102.01031 mainV2.tex L1166-1174; arXiv:0809.4904 PDF p. 6, Eqs. 34-35); only the real part of the
field-momentum cross-spectrum is classical noise, the imaginary part being the commutator, with the same factor
(1 - i sigma) (arXiv:2008.07497 L814-815, L1900-1905; arXiv:1703.00447 L414-422; arXiv:2303.17375 L878-879;
arXiv:2405.10692 L340, L352). What is ours: the form in the constraints of general relativity (the box-mean momentum
of a realisation following the printed numerical-relativity prescription and the homogeneous momentum-constraint
residual equal to 8 pi times it) and the measured sizes (below). The search's own second reader is still owed
(decision 0086 item 4) before a paper claims anything.

| Statement (where) | Can it depend on the ensemble? (derivation) | Measured here, independent vs pair (8 seeds, 32^3) | Second agent (CHECK.md section 5) | Status |
|---|---|---|---|---|
| Spectra per mode and shell; freezing (G1; G2 SR/USR spectra; note Figs. 3, 5) | no: first-order power per mode is the same in expectation | not re-measured | HOLDS; power per shell independent/pair chi2/dof 0.74, 1.08 over 94 ratios | unchanged |
| One-point widths of phi, Pi, K, R (note Sec. III E; repro B4, B4c; A4) | no: parity-even same-point covariances | var phi, var Pi: -2.97 +- 1.21 per cent at t >= 7.85, +4-5 +- 7-8 per cent at t = 2.65 | HOLDS WITH A CHANGE: the same -2.969 +- 1.212 per cent reproduced; against the DERIVED per-seed sd of the paired difference (3.77 per cent; observed 3.43) the s.e. at eight seeds is 1.33 per cent and the deviation is **2.2 s.e.** (two-sided p = 0.026), not 2.45; pairing buys nothing for this variance (paired sd 3.77 above one member's 3.10) | unchanged in expectation; one 2.2-s.e. deviation open; the 24 further seeds per ensemble are approved (decision 0086 item 3), not run |
| (V) of G3, variance of zeta over the one-patch reference (+0.30 +- 0.06 per cent) | first-order part: no; the measured excess is mesh-dependent at first order (G3 OPEN.md batch 70) and only 8.6e-5 of it scales with s^2 | var zeta -2.97 +- 1.21 per cent: the test resolves a few per cent, ten times the excess | HOLDS | unchanged by derivation; not testable by eight seeds at its own size |
| (T) of G3: skewness and tails of zeta, local coefficient a_zeta (end-surface map) | no for the map's part (a function of same-point parity-even fields) | a_zeta +1.0e-6 +- 4.1e-6 (1.5e-4 relative); map part unchanged to 2e-7; skewness -2.1 per cent (1.7 s.e., = the sigma change); tail counts within 1.2 s.e. | HOLDS | unchanged |
| State part of the delta-N skewness, a_R (G3 GATE_REVIEW R2; kick2 bracket) | possible in principle (nonlocal second-order terms couple a field to another's gradient) | a_R -0.55 +- 2.2 per cent (0.25 s.e.) | HOLDS | no change seen at 32^3 |
| Box mean of the momentum constraint (F4 residual; G2 constraint records with con_signed) | YES: 8 pi times the box-mean momentum, an odd-derivative bilinear | pair: <M_x> 51 s.e. from zero at t = 2.65, = 8 pi <Pi D_x phi> to 0.3 per cent; independent: within 2.1 s.e. | HOLDS; <M_x>/(8 pi <Pi d_x phi>) = 1.0002-1.0041 in its pair members; zero mean with two draws | depends: statements on it carry the ensemble (caveat of decision 0078 item 2 stays). Mechanism: prior work above; ours: the GR form and the sizes |
| Local momentum-constraint norm <\|M\|/[M]>, rms\|M\| (G2 U-A4' halving and records; F4 local; kick2) | through the squares and products of odd-derivative same-point covariances, of which the box-mean momentum is one (Wick: <(Pi d_i phi)^2> differs by 2 <Pi d_i phi>^2 between the ensembles), and through the other odd bilinears in the geometric second-order terms of M | -2.8 to +1.9 per cent, every dump within 2.85 s.e. | HOLDS WITH A CHANGE: the batch-70 words "only through the box-mean part" were too narrow (corrected in column 2); not measured by the check | unchanged within 3 per cent at 32^3; the local residuals read so far are not explained by the net momentum (as core found) |
| A second homogeneous residual of M from t = 5.25 on, equal in x, y, z (found here) | not the momentum (present with both ensembles; equal components are not the hemisphere's pattern) | -3e-17 at t = 5.25, +3e-18 at N_f; 1e-3 of rms\|M\| | NOT SHOWN: absent from the check's slow-roll members at t <= 2 (another deck, earlier times), which neither confirms nor refutes it | open; no cause named; core's list item 7 (a reading of the dumps first) |
| Hamiltonian constraint norms (G2) | no: H is a scalar; its second-order box mean holds only even-derivative bilinears | not measured | HOLDS | unchanged by derivation |
| First-order tensor power, ratio r, TT fraction (G2T T1-T10) | no (per mode) | not measured | HOLDS; tensor history ratios = 1 at t = 0 in both ensembles; mesh <gtTF gtTF> at t = 1: means 2.98e-11 (pair), 2.99e-11 (independent) | unchanged |
| Box mean of odd-derivative tensor bilinears, e.g. <At_ij d_x gt_ij> (new row, batch 75) | YES (same class as the momentum) | not measured here | measured by the check: pair 3.3, 17.9, 22.6 s.e. from zero at t = 0, 0.54, 1.0 (4 seeds); independent within 2.6 s.e. | depends; the net momentum of the tensor sector carries the ensemble |
| Isotropy of the mean second-order TT field; shell means (tt2/check, decision 0078 item 1) | YES (0.6-1 per cent within an orbit, 0.3 per cent on the first shell; core): products of odd parts with hemisphere signs break the lattice symmetry with one draw | not measurable with seeds (core: 1e5-1e6 seeds) | HOLDS | depends; ensemble-mean reference only |
| Early USR widths not reproduced (B4c, decision 0079 item 4) | no (one-point, parity-even) | as row 2 | HOLDS | unchanged |
| Level-2 backreaction rows of the note | the option is not built at noise level 2 (it stops there) | not testable | HOLDS (open by construction) | open by construction |

Reading [JUDGEMENT; amended batch 75]: nothing that gates G1, G2, G2T or G3 signed rests on a quantity the ensemble
changes in expectation, except the box mean of the momentum constraint (a constraint record, not a gate number) and
the isotropy of the second-order TT mean (not a signed claim). The class that CAN depend on the ensemble is every
one-point bilinear with an odd number of derivatives (homogeneous vectors: dipoles, the net momenta of the scalar and
of the tensor sector, the latter 18-23 s.e. from zero with one draw in the check's tensor runs and within 3 with two)
and the odd part of cross and unequal-time correlations. The parity-even one-point statistics move by at most a few
per cent in eight seeds (one deviation of the variance, 2.2 derived s.e., open; 24 more seeds per ensemble approved).
The isotropic box-mean residual of M at late times is on core's list. A statement of the net momentum and its removal
holds for what was run: noise levels 0 and 1, one rank, uniform mesh, one field with or without the tensor sector,
processors (CHECK.md, blocking line).

Findings of the check that are core's (CHECK.md section 3; not Track E numbers): F2, `equal` is not byte-identical
to `pair` in columns 5-6 of `.sf.tens.hst` (2.8e-16 relative; `scalar_field_noise_tensor.cpp` line 755); F3, the
interface says 1067 modes where the code logs 1054 for these decks; F4, the second draws of quantum modes 2-4 (dof
259-261), restart, MeshBlocks, the kick option with two draws and the card build were not re-run by the check. Posted
to core this batch (outbox).
