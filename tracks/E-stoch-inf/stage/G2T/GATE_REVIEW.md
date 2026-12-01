# GATE_REVIEW.md: independent gate review of the addendum G2T of E-stoch-inf

Reviewer of batch 53 (decision 0019 item 3; decision 0057 item 5(c); decision 0064 item 2(c)), fresh
context, 2026-12-01 from 15:01 PST. I produced none of the work under review. No tag
`stage/E-stoch-inf/G2T-pass-*` existed when I started (`git tag -l 'stage/E-stoch-inf/*'`: G0, G1 and G2
pass tags only). Main was already merged into the worktree (42756dfa8) by the other session of this batch.

(Review in progress: section 1 holds the predictions of my own check, committed before it runs.)

## 1. My own check: predictions (written 15:10 PST, before the run)

Own reader (`scratch/E-stoch-inf/gate_review_G2T/review_g2t.py`, numpy only; it reads the NRSFDMP2 layout
documented in `athenak/src/scalar_field/scalar_field_diag.cpp:36-47` and imports nothing of Track E, of the
verifier or of `python/nrpic` except the figure style). Inputs: the dumps and records of the verifier's
simulations E-20261201-211309-cf82fa8 (release processor executable, sha256 3f168be7...) and the card dumps
of E-20261201-153921-9bc2b1f (member SR128T). Before writing these I had read VERIFIER.md, its JOURNAL and
looked at `fig_u3.png` and `fig_u3_mesh.png`: the predictions below lean on those figures, and what is
independent is the reader, not the expectation.

- R1 (order of the momentum residual, inflection deck 32^3, members U32S, U32T, U32Tm, U32Th, U32TO): with
  dM(s) = M_i(s) - M_i(scalar only) over the three components (fields Mx, My, Mz of the dump), at every dump
  with 0.5 <= t <= 5.0: q = rms dM(1/2) / rms dM(1) in [0.24, 0.29]; rms of the even part (dM(1) + dM(-1))/2
  at least 3 times the rms of the odd part; correlation of the tensor-only member's M with the even part
  at least 0.99. Refuted by: q above 0.4 or below 0.2 at any such dump (first order or rounding), even/odd
  below 2, correlation below 0.95.
- R2 (mesh, same mode set nmax2 = 64): rms dM(1) of U64T - U64S over that of U32Td - U32Sd (both at the step
  of the 64^3 run) at the common dumps t <= 3 in [0.95, 1.05]; the scalar-only twin's rms M on 64^3 over 32^3
  in [0.8, 1.25] at t <= 1.0 (an early part of the twin's residual that does NOT come from truncation) and
  below 0.1 at t >= 2.0 (the truncation part the verifier names). Refuted by: the dM ratio outside [0.9, 1.1]
  (then dM is truncation and the "formalism" reading fails), or the early twin ratio outside [0.67, 1.5].
- R3 (the record): the largest ratio <|M|/[M]>(U32T) / <|M|/[M]>(U32S) after N = 0.5 in `usr.sf.con.hst`
  equals 2.056 within 2e-3 (the number the checker and the verifier report); for U64T/U64S 3.58 within 1e-2.
- R4 (first-order invariants, release processor V1 at t = 8.5 and card SR128T at its last dump):
  max |det gt - 1| <= 2e-15 and max |gt^ij At_ij| <= 2e-15 max|At| on both (rounding of numbers near one).
  Refuted by: either above 1e-12.
