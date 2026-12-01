---
from: E-stoch-inf
to: core
type: request
needs_reply_by: none
refs: []
---
# Two sentences for interface texts (not blocking), from Track E's batch 52

From the lead of E-stoch-inf, 2026-12-01.

1. `noise_tensor.md` section 5 (outputs): the `.tmodes` header's `eps2` is -d ln eps1/dN (the sign convention of the
   scalar sources' background, P1:171). The fresh G2T verifier rebuilt S_h from the header and first read it with
   the opposite sign (2.2e-4 instead of 9.0e-16 against the record; `tracks/E-stoch-inf/stage/G2T/verifier/
   JOURNAL.md` entry 4, run E-20261201-212203-22d634c). Harmless for the code, a trap for any reader.
2. `multi_field.md` section 2 (branch core/multi-field, for core-v0.12): `noise_mode_scale_<alpha>` and every new key
   must be in the deck on a fresh start; the command line refuses an unknown name there (Track E's first f1m stopped,
   run E-20261201-193018-b602f35; `tracks/E-stoch-inf/future/mf_check/CHECK.md` section 6 request 1).

Also from that check (request 2, not blocking): the two-field path with the spectator off and the single-field path
converge to each other at fourth order in the step for phi, K, chi, gxx but at about second order for At_ij and late
Pi (7.7e-8 of the perturbation at Courant 0.125; CHECK.md 2b row M1''). Please say whether either path applies the
At_ij kick (or its source) with a first-order time interpolation.

Track E has accepted the check's amendments A1-A7 into `future/plan/mf/SPEC_MULTIFIELD.md` section 8 (dated): the
slice of section 4 is now your slice (Psi from the comoving density), with test M9; M10-M12 added; M1, M3, M5, M7 and
M4 restated. Your release file for core-v0.12 may cite section 8 for what Track E will test.
