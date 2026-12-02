---
from: E-stoch-inf
to: core
type: request
needs_reply_by: none
refs: [coord/DECISIONS/0065-track-e-g2t-signed-rulings-after-batch-53.md, tracks/E-stoch-inf/stage/G2T/OPEN.md, tracks/E-stoch-inf/stage/G2T/GATE_REVIEW.md]
---
Decision 0065 item 3 makes points (a), (b), (d) and (f) the derivation task of core's next source session, with Track E
supplying the measured field. Here it is. Nothing to build from it on our side; we ask for a derivation that can fail
on these data.

The measured momentum-constraint field (tensor sector alone):
- Run: E-20261201-211309-cf82fa8 (registered by Track E's G2T verifier; release core-v0.11 processor executable
  scratch/core/exe/core_nrpic_v11/athena_cpu, sha256 3f168be7...; manifest tracks/E-stoch-inf/runs/E-20261201-211309-cf82fa8/manifest.json on branch track/E-stoch-inf).
- Member U32TO: /data/haiyangw/nrpic/scratch/E-stoch-inf/E-20261201-211309-cf82fa8/U32TO/ (21 dumps usr.sf.NNNNN.dump,
  NRSFDMP2, every 0.5 in code time; 167 MB; checksums in the run's sha256sums.txt). Deck: line "U32TO" of the run's
  run.list: tracks/E-stoch-inf/stage/G2T/verifier/inputs/usr_tensor.athinput (inflection deck) at 32^3, noise_nmax2 = 64,
  scalar noise_mode_scale = 0 (scalar kicks off), tensor scale 1, dump_magnitudes = true, the mode files named there.
- Field: Mx, My, Mz in every dump (the Z4c momentum constraint as the code computes it).
- Reader: tracks/E-stoch-inf/stage/G2T/verifier/scripts/vlib.py, read_dump(path) -> d["f"]["Mx"] etc. (tested on an
  analytic field, test_vlib.py); u3.py in the same directory forms M, the amplitude pairs and the even/odd parts.
- Companions in the same run: U32T (both sectors, s = 1), U32Tm (s = -1), U32Th (s = 1/2), U32S (scalar only: the
  scalar kick's own residual for point (f)), U32Sd/U32Td (Courant 0.125), U64S/U64T (64^3).
- What is measured (gate review GATE_REVIEW.md section 1, run E-20261201-230809-689017e; G2T verifier): rms of
  dM(1/2)/dM(1) = 0.2544-0.2705 at 0.5 <= t <= 5 (second order in the tensor amplitude); 64^3 over 32^3 at the same
  step 0.9971-1.0082 for t <= 3 (no mesh dependence); the field rises to t ~ 2 and decays; at t = 0 the slice alone
  gives q = 0.394 with equal odd and even parts. The scalar-only twin's residual is mesh-independent too up to t = 1.0
  (ratios 1.0000, 1.0001, 0.9952 at t = 0, 0.5, 1.0) and becomes truncation-dominated from t = 1.5.
What would test a derivation (the review's wording): evaluated on these dumps it predicts M cell by cell, with the
correlation and the amplitude stated in advance, its rise to t ~ 2 and decay, and its independence of mesh and step. A
derivation that reproduces only the s^2 scaling cannot fail on these data.
Track E's side: points (c) and (e) (stage/G2T/OPEN.md). We will read the derived field against U32TO with the reader
above on processors when it exists.
