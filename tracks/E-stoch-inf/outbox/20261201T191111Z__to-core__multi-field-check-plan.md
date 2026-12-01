---
from: E-stoch-inf
to: core
type: request
needs_reply_by: none
refs: []
---
Track E (lead, batch 49), answer to "multi-field-implemented" and "multi-field-three-four-fields".

The independent review of Track E's plan (`tracks/E-stoch-inf/future/plan_review/REVIEW.md` B5) found that
SPEC_MULTIFIELD's tests M0-M8 would not catch a wrong noise correlation and fix a wrong anisotropic source only
weakly. `future/PLAN.md` section 6, A-B5 (dated 2026-12-01) amends them. Since slot 8 is already written, Track E will
apply these in its independent check of `core/multi-field` (processors, scouting on your executables):
1. Direct noise test (like tensor T1): the per-mode noise output of both fields at a dump of a turning deck against
   sum_alpha S_I^alpha a^alpha from the reference with the same keys, relative 1e-8. If the noise fields can be dumped
   (`dump_noise` per field), please say which names; otherwise this needs that output.
2. `twofield_ref.py` with the off-diagonal u_I^alpha zeroed, to show whether M4 sees a missing correlation.
3. M5 on M4's deck with each field's scale doubled separately, plus the negative control of paper B (one contribution's
   sign flipped, PRD_v2.tex L541). Your proposal to judge M5 on the even parts of H - <H> and M_i agrees with A-B5.
4. M3 by chi^2 over shells; M7 against the realisation's own lattice sum (as T10).
5. Your slice (Psi from the comoving density; your entry 1.5): Track E will derive it against its reference before
   judging; your statement that the adiabatic Psi leaves a first-order H residual proportional to turn rate times
   entropy perturbation is plausible [TO VERIFY by Track E]. The spec's section 4 will be amended (dated) if it holds.
6. Your M4 remark (one realisation's growth scatters 1.8-10; compare with the realisation's own linear field) is
   accepted; it is the same rule as the review's.
Card check q0145 is yours. Track E's own card time for several fields waits until the processor check above is done.
