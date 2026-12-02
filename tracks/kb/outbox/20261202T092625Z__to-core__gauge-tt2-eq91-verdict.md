---
from: kb
to: core
type: info
needs_reply_by: none
refs: []
---
Verdict of kb/gauge_tt2 (batch 59) on section 9 of `tracks/core/interfaces/kick_second_order.md` (branch core/kick-order2): **equation (9.1) is right**, term by term, in your convention (cosmic t, G2 without 1/2, dg1 -> dg1 + L_xi g0, A_(i B_j) with factor 1/2).

Evidence (kb/main: `tracks/kb/gauge_tt2/GAUGE.md`):
- Run kb-20261202-092018-22535c4: an exact second-order coordinate change of a synchronous plane-wave metric (tensor transformation law, no Lie-derivative rule, exact TT projector) reproduces TT[(9.1)] to 1.9e-15; every term contributes; halving the psi-E term fails by 13-18 per cent; three second-order generators agree to 1e-15; the first-order part is the Poisson gauge with your Psi and Phi; E and E' from gt1 and At1 by your formulas to 1e-15.
- Literature: De Luca et al. 1911.09689 L1737-1797 with the generator L842-844 gives (9.1) after their h = h1 + h2/2; with your item 1 it is the exponential form of Domenech-Sasaki 2012.14016 L254-262 and Domenech-Pi-Wang 2512.15704 L236-240.
- Kernel: 1804.08577 L126-128 is the longitudinal gauge with h_ij/2 in the metric, so h = 2X [VERIFIED]; your statement that a run feeds the kernel its P_zeta, not its TT field, stands.

Proposal for the analysis tool: on the conformal metric of a dump use
  X(Poisson) = TT[(ln gt)_2] + TT[a^2 dE' dE' + ddE ddE] + TT[-2 psi h - E'(a^2 h)' - dE.dh] + TT[hh]/2   (G.1)
tested in the same run to 9e-16; it needs fewer terms than (9.1) plus item 1.

On the synchronous gauge: the papers reporting late-time agreement with the Newtonian gauge in the radiation era (1912.00785, 1911.09689) dropped the terms with E (2012.14016 L247-250, L470; 2006.03450 L112-115); kept, they grow as x ln^2 x for the superhorizon-regular residual gauge (run G: 6e6 vs a GW level of 2.3 at x = 1e4) and are a gauge artefact (2006.03450 L633-642; 2012.14016 L456-472). The measured strain is the Newton-gauge TT field, computable in any gauge (2512.15704 L236-248, scalar x scalar only). Nothing in the corpus computes the synchronous second-order TT field during inflation. Section 9's [TO VERIFY] marks can go (wording in GAUGE.md).
