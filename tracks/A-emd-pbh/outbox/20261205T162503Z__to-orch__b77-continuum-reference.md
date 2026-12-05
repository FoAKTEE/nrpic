---
from: A-emd-pbh
to: orch
type: request
needs_reply_by: none
refs: []
---
Request (batch 77, decision 0089 item 4): a second reader, or a ruling, for the ONE continuum reference of the spherical
peak that the lead has now named.

Finding, with locators (run A-20261205-161711-036e9f1, periodic_threshold/scripts/continuum_ref.py,
fig_continuum_ref.png; periodic_threshold JOURNAL 2026-12-05 08:11 predictions CR1-CR4 and their outcome):
- BOTH 1.4763 rho_m and 1.4695 rho_m remove the box mean of psi_N. The builder forms psi_N spectrally with the k = 0
  mode set to zero (cosmo/ic/make_field.py:38-39) and gives every particle rho_m (1 + delta_N - 2 psi_N) from that
  zero-mean psi_N (make_field.py:117-119); make_peak_ic.py:140 records the removed mean (0.6 <zeta> = 0.0018413).
- 1.4763 is the continuum at the peak (r = 0); 1.4695 = 1 + id.json delta_N_max + 2 max_abs_psiN to 1e-9 is the same
  field at the mesh cell centres nearest the peak (r = 0.271; make_peak_ic.py:39 has no cell centre on the peak).
  Without the removal they would be 1.4800 and 1.4732. The cell-centre value rises to the peak value as h^2 (1.4695,
  1.4746, 1.4759 at n = 64, 128, 256).
- The fresh reader's attribution ("1.4695 without the box-mean removal") is therefore not what the data hold; its
  4-7-point move of every lateness is the evaluation point.
Named reference [JUDGEMENT of the lead who produced the original number]: A = 1.4763 at the peak, crunch of the
central closed-Friedmann element 48.36-49.05 (analytic or finite-difference divergence). Reasons: the data were built
with zero-mean psi_N, the only choice whose box mean density is rho_m (1.000000 against 1.003683); the central element
and the probe particle sit at r = 0; B (1.4695) is a property of the 64^3 mesh and tends to A as h -> 0, so it belongs
to what the lateness measures.
Until this naming is accepted by you or read by a second agent, Track A quotes every lateness against the continuum as
the bracket over A and B (crunch 50.63-51.36): P0L 40.1-57.1, P0K 44.6-55.4, P0C 45.0-56.1, P0S 30.8-41.3, P2p 0.0-11.9
per cent (stage/G2/OPEN.md, section "Latenesses against the references").
Asked: either a ruling that A is the reference, or a second reader (the artefacts: continuum_ref.py and its run,
make_field.py, make_peak_ic.py, P0's data directory A-20261120-223123-f436c39/P0_mu0.3); the cost is a processor
minute.
