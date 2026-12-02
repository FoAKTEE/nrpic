# Journal of kick2/check (second-agent check of the second-order residual of the kicks)

Helper of E-stoch-inf, batch 59, 2026-12-02. Decision 0069 item 2(b); 0071 item 3.

## Entry 1 (2026-12-02 01:15 PST): own derivation committed; predictions for part (2)

State at start: `git merge main` done (d5acdbc71), no pause flag, load 6.3. Nothing of this
package existed. I produced none of core's kick-order2 work. Read so far of it: only the
READY file of `scratch/core/exe/core_kick-order2/` (names of the options, the form of the
correction, what core says is tested). Derivation: `DERIVATION.md`, written from the code on
main before reading core's interface text.

Plan for part (2), the predictor (own code, `scripts/kpred.py`): synthesize the first-order
tensor fields of U32TO (run E-20261201-211309-cf82fa8, deck
`stage/G2T/verifier/inputs/usr_tensor.athinput` with 32^3, noise_nmax2 = 64, scalar scale 0)
from the tensor mode file `tensor/spec/modes/modes_tensor_usr_n64.txt`, seed 20261115 and the
deck alone: background and shell mode functions integrated in lockstep with RK4 at the run's
step (dt = 0.25 * 2 pi/32); per hemisphere vector the coarse lattice amplitude solved with the
lattice second-difference symbol and the kick source of the code; slice residual at t = 0 by
evaluating the code's ADM momentum constraint (my numpy re-implementation, sixth-order
stencils) on the synthesized slice; propagation by (3.2)-(3.5) per Fourier mode with the
kick sources (2.3), (2.4) evaluated by finite differences of the synthesized fields at every
RK stage. Readers: my own dump reader (NRSFDMP2 layout). Borrowed (Track E's own, written
independently of core, named in the script): the Philox draws and polarisation rule of the
G2T verifier (`stage/G2T/verifier/scripts/vlib.py`), the background potential of
`tensor/spec/ref/tensor_ref.py`.

Predictions (written before any computation):
- P2.0 (t = 0): my predicted M field equals the dumped M of U32TO cell by cell: correlation
  >= 0.9999 per component and rms ratio within 1e-3 of 1; the box mean of each component
  agrees to 1e-2 relative. Refuted if correlation < 0.999 or rms ratio off by > 1 per cent
  (then the synthesis or (2.3) is wrong).
- P2.1 (t = 0.5 and t = 1.0, two later dumps): correlation >= 0.98, rms ratio within 5 per
  cent, with sources and the Z/Theta coupling. Refuted if correlation < 0.95.
- P2.2 control "no kick source after t = 0": at t = 1.0 the correlation falls below 0.9 OR the
  rms ratio is off by more than 20 per cent (the kicks of the |n| <= 3 shells, which enter the
  window near t = 0 to 1, add to the residual). If this control still gives >= 0.98, the
  kick part is not what makes M at these times and the check is weak there; then use a later
  dump (t = 2.5) where the |n| = 8 shells enter.
- P2.3 control "no Z/Theta coupling" (pure ADM propagation): the transverse part departs: at
  t = 1.0 correlation < 0.95 for the transverse projection of M. Refuted if >= 0.99.
- Box mean: predicted by the k = 0 equation; agrees within 5 per cent at t = 0.5, 1.0.
