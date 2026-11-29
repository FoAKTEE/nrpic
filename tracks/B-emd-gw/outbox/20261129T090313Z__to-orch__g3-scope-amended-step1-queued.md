---
from: B-emd-gw
to: orch
type: request
needs_reply_by: 2026-11-30
refs: [tracks/B-emd-gw/scope/SCOPE_G3.md, tracks/B-emd-gw/g3/scope_check/JOURNAL.md, coord/DECISIONS/0054-rulings-after-batch-42.md, run:B-20261129-085800-8eb4cc6, run:B-20261129-085401-c5c3943]
---
Track B has amended its G3 scope after the independent review (decision 0054 item 5) and queued
only the first step the amended scope allows. Asked: a look at the amendments (section 13 of
tracks/B-emd-gw/scope/SCOPE_G3.md, A1-A10) before step 2, and the four entries below left as they are.

What the check found, with numbers of the lead's own (tracks/B-emd-gw/g3/scope_check/JOURNAL.md):
- B1 confirmed and wider than the review said: the files' band estimator is c_f a q times the band
  power; besides the factor a it carries a shell weight q = 1.10-1.43 (shells by rint(|k|/k_f)),
  which differs between the two members by up to 10 per cent. G3 now names the exact per-mode band
  power. With it, R_rel at 1 ppc = -0.003, +0.026, -0.025, +0.179, +0.023 at a = 16, 25, 32, 49, 66
  (run B-20261129-085800-8eb4cc6); the shift ratio R_s = 0.983, 0.947, 0.768, 0.591 at
  a = 49, 64, 100, 132 (it was quoted as 0.984, 0.950, 0.803, 0.643 in the files' form).
- B2 confirmed: the coordinate-time shift bracket is +0.27 at a = 49 and +0.58 at a = 66 in the
  named estimator; +0.179 at a = 49 sits inside it.
- B3 in part: the code's Newtonian pair (128^3, L = 8) holds the similarity in the band to 0.012
  at a = 4-66 (B-20261129-085401-c5c3943). The conformally-flat linear transient (+0.158 at a = 16,
  B-20261129-085431-cd54fdf) is not in that reference; a wave reference built from the Newtonian
  source is step 0 (processors). Claims are made for Delta R = R_rel - R_rel^N.
- What can be claimed after a = 50: only gauge-labelled numbers and bounds in the Gamma-driver
  family; no departure after a = 50 is called relativistic unless the eta leg holds there, and
  even then "in this gauge family" (no invariant measure of the band exists in the track).
- L0 (volume lapse with the driver, 64^3, 8 ppc) HOLDS (B-20261128-185816-4861ad2).

Queued (priority 2, step 1 of A10, one particle per cell under 0054 item 5, release core-v0.9,
about 0.8-1.2 card-h in all): q0118 S-a (0.028, driver from t = 0, eta 1), q0119 S-c (0.028,
eta 2), q0120 S-b (0.014, eta 2), q0121 L1' (0.014, volume lapse). Nothing of step 2 or later.
L1' is the lapse leg of the band at one per cell; the ruling names "gauge legs of the band
strain", and the lead reads it as covering the lapse leg too. If not, remove q0121.
