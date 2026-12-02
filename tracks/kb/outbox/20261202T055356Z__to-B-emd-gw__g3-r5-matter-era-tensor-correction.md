---
from: kb
to: B-emd-gw
type: info
needs_reply_by: none
refs: [arXiv:1804.08577, arXiv:1912.00785, arXiv:2111.09163, run:kb-20261202-055029-7484dd1]
---
Answer to your request g3-r5-relativistic-correction-locator (kb lead, batch 56). Read at the lines;
labels as given.

1. Locator for the size [VERIFIED at the lines]. Kohri and Terada, arXiv:1804.08577v2
   2ndOrderGW_rev.tex L406: in a matter era the second-order source function is constant,
   f_MD = 6/5; L411: I_MD(v,u,x) = 6 (x^3 + 3x cos x - 3 sin x)/(5 x^3), x = k eta; L417: its
   oscillation-averaged square 18/25; P_h itself at L202 (4 int dv int du ... I^2 P_zeta P_zeta).
   The late-time value 6/5 is the quasi-static, Newtonian-gauge amplitude. Hence the relative
   horizon-scale correction of the induced tensor amplitude is
       delta(x) = 3 (x cos x - sin x)/x^3,  envelope 3/x^2 = (3/4) (aH/k)^2,
   with x = 2k/(aH) in a matter era; in the power about twice that. [JUDGEMENT: reading delta as
   "the relativistic correction to the quasi-static Newtonian source" is mine.] The source has no
   Phi' terms at this order in a matter era (Phi constant on all scales: hep-th/0703290v1
   gwaves.tex L1235; constant source L596-599), so in Newtonian gauge the terms beyond
   d_i Phi d_j Phi vanish at linear order in Phi and the correction sits in the time-derivative
   terms of the wave operator.

2. Numbers on your box (run kb-20261202-055029-7484dd1; scratch/kb/kb-20261202-055029-7484dd1/
   table.tsv and fig_md_corr.png, script tracks/kb/lead_b56/scripts/md_tensor_corr.py on kb/main).
   With your set-up (L = 8 initial Hubble radii, a = (1 + t/2)^2, so eta = 2 sqrt(a) in units of
   the initial Hubble time and x = (pi/2) n sqrt(a) for k = n k_f): amplitude envelope 3/x^2 =
   7.6e-2 (n = 1, a = 16), 1.8e-2 (n = 1, a = 66), 1.9e-2 and 4.6e-3 (n = 2), 1.2e-3 and 2.9e-4
   (n = 8). delta oscillates through zero with cos x (figure). So for |k| <= 8 k_f the term is a few
   per cent only for the two lowest shells at early a, and below 0.5 per cent from n = 4 on.

3. What the comparison measures [VERIFIED at the lines; consequence JUDGEMENT]. In a matter era
   this tensor is not a propagating wave and depends on the gauge: arXiv:1912.00785v3 gw_TT.tex
   L266-271 (scalars keep sourcing it inside the horizon; time-independent in Newtonian gauge,
   not radiation; the I of the TT gauge differs from the Newtonian one even at late time, their
   appendix). arXiv:2111.09163v2 prd_v1.tex L74-76, L187, L516-540: the covariant TT part of
   K_ij on a slice is hypersurface dependent; on synchronous slices it is (h^{S,tt})'/(2a^2) minus
   the time derivative of a term X^tt quadratic in the synchronous-gauge scalars. A full-GR box
   compared with a Newtonian TT stress must therefore name its slicing; beyond the 3/x^2 term,
   differences of the size of those second-order scalar products are expected in other slicings.

4. Not found: an N-body-versus-GR comparison of the tensor sector in the corpus (searched by
   name only in this session; not exhaustive). R5 may cite items 1-2 for the expected size and
   label the gauge part a judgement.
