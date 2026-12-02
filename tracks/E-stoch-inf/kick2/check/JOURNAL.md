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

## Entry 2 (2026-12-02 01:20 PST): outcome of part (2), run E-20261202-091207-0a2afdd (own predictor, 4 variants)

Debug runs before it (t <= 1.1, scratch/E-stoch-inf/tmp/kpred_dbg, not registered; superseded by the
registered run, same code). Numbers: `kpred_<variant>.json` of the run; columns corr (uncentred, all three
components), rms ratio predicted/measured, corr of the transverse part.

| t | full corr / ratio | formula corr / ratio | nosrc ratio | nocoup corr / ratio (T corr) |
|---|---|---|---|---|
| 0.00 | 1.00000 / 1.0000 | same | 1.0000 | same |
| 0.54 | 0.99999 / 1.0002 | 0.99999 / 1.0001 | 0.070 | 0.99869 / 1.022 (0.9986) |
| 1.03 | 1.00000 / 1.0001 | 1.00000 / 0.9999 | 0.0082 | 0.99811 / 1.027 (0.9981) |
| 1.52 | 0.99996 / 1.0002 | 0.99966 / 0.9980 | 0.0030 | 0.99843 / 1.028 (0.9985) |
| 2.01 | 0.99792 / 0.9963 | 0.98517 / 0.9784 | 0.0012 | 0.99585 / 1.024 (0.9974) |
| 2.50 | 0.98914 / 1.0458 | 0.97414 / 0.9059 | 0.0039 | 0.86707 / 0.867 (0.8157) |
| 3.04 | 0.99736 / 0.9816 | 0.97109 / 0.8942 | 0.0045 | 0.79263 / 0.517 |
| 4.03 | 0.99694 / 0.9697 | 0.98593 / 0.9321 | 0.0059 | 0.61926 / 0.177 |
| 5.01 | 0.99696 / 0.9853 | 0.99282 / 0.9728 | 0.0060 | 0.54175 / 0.052 |

- P2.0 HELD: t = 0 correlation 1.000000, rms ratio 1.0000, relative rms difference 2e-4 (H too: 1.0000);
  box means equal to four digits. The synthesis itself matches the dump's gt to 8.6e-7 and At to 1.7e-6
  (relative rms) at t = 0, and to <= 3.9e-5 and 1.2e-4 at every later dump (first-order fields of my lattice
  ODE against the run: a check of the synthesis, not an input).
- P2.1 HELD at t = 0.54 and 1.03 (0.99999, 1.00000; ratios 1.0002, 1.0001) and at every dump to 5.01
  (min correlation 0.98914 at t = 2.50, ratio 0.968 to 1.046). Box means of all three components
  predicted to 3 or 4 digits at every dump (k = 0 equation). core's P2 numbers (correlation 0.98915 to
  0.99999, ratio 0.9678 to 1.0456) are reproduced to the fourth digit by an implementation of my own.
- P2.2 (control i, no kick source) HELD: ratio 0.070 at 0.54, <= 0.008 from 1.03: the kick is what makes M.
- P2.3 (control ii, no Z/Theta coupling) FAILED as I wrote it: at t = 1.03 the transverse correlation is
  0.998 (I predicted < 0.95). The coupling changes M by 2 to 3 per cent while the modes enter (t <= 2.01)
  and decides it only after the source stops (t >= 2.50: correlation 0.87 to 0.54, ratio 0.87 to 0.05).
  My reason was wrong: the residual is re-supplied by the kick faster than the Z-wave turns it while the
  window is open; the oscillation shows once the source is off. (core's P2c says the same: 1.02-1.03 to
  t = 2.01, leaves the band from 2.50.)
- The continuum product-rule form of the source (variant formula) is worse once |n| = 8 enters
  (0.971 at 3.04) than the code's finite-difference operator applied to the kick (variant full): the
  product-rule defect of the stencil is visible, as core says in its section 2.
- H: the measured H of one run is dominated after t = 0.5 by a part that my second-order predictor does not
  carry (correlation 0.97 at 0.54, ~0 after): the first-order lattice part of R (second differences on the
  diagonal against first differences in the projector) and the background drift; not pursued (core's P8
  uses the even part of a pair without its mean).

## Entry 3 (2026-12-02 01:25 PST): predictions for parts (3) to (5), before the runs of inputs/runs32.list and runs64.list

Runs (processors, one core each): REL = scratch/core/exe/core_nrpic_v12/athena_cpu, K2 = scratch/core/exe/
core_kick-order2/athena_cpu. Tensor-only members (scalar scale 0) TRp, TKp (K2, option absent), TRm (sign -1),
TOp, TOm (option), TOmb (option, 8 MeshBlocks of 16^3), TOl / TRl (noise_tensor_mode_eq = lattice), TOpR (TOp
continued from its restart file at t = 1.03); scalar-only pairs SRp/SRm (release, dumps every step with the
noise fields) and SOp/SOm (option); 64^3: T64Rp, T64Op, S64Rp/m, S64Op/m (same 1054 modes, nmax2 = 64).
- B0 bytes: TKp writes every output file of TRp byte for byte. Refuted by any differing file.
- B1 kick part at k != 0 (reference: my nosrc variant = the slice's residual propagated, same for shells
  and lattice since the slice is the same): rms(M_TOp - M_nosrc, mean removed) / rms(M_TRp - M_nosrc, mean
  removed) <= 0.02 at t = 0.54, 1.03, 1.52 and <= 0.15 at 2.01. Refuted if > 0.05 (t <= 1.52) or > 0.25 (2.01).
- B2 box mean of M unchanged: |<M>_TOp - <M>_TRp| <= 1e-3 |<M>_TRp| per component (refuted above 1e-2).
- B3 first order and second-order TT unchanged: the TT part (stencil projector) of gt_TOp - gt_TRp is below
  1e-3 of the even TT part (TRp + TRm)/2 - delta; the full difference gt_TOp - gt_TRp is larger than its TT
  part by a factor >= 100 (the correction feeds a longitudinal part). Refuted if TT[diff] > 1e-2 of even TT.
- B4 even K (tensor-only runs, K - <K>): rms ratio TOp/TRp between 5 and 30 at t = 0.54, >= 3 at 1.03 and 2.01.
  Refuted below 2.
- B5 pair TOp/TOm: M odd part <= 1e-2 of the even part (the residual and the correction are even).
- B6 MeshBlocks: M, K, gt of TOmb equal TOp within 1e-10 relative rms. Refuted above 1e-6.
- B7 restart: dumps of TOpR at t = 1.52, 2.01 byte-identical to TOp. Refuted by any differing byte.
- B8 lattice: B1 holds for TOl against TRl with the same reference (<= 0.05 at t <= 1.52).
- S1 scalar pair, release: even M (mean removed) predicted by (3.2)-(3.5) with sources (2.1), (2.2) from the
  odd state and kick fields of the dumps: correlation >= 0.98, ratio within 5 per cent at t <= 1.18;
  without sources (control) ratio < 0.5 from t = 0.5.
- S2 option, scalar pair: odd phi (first order) of SOp/SOm equals SRp/SRm within 1e-6 relative; the shell
  power of odd phi within 1e-6; even phi differs by 0.04 to 0.5 (relative rms) at t ~ 0.98; even M at
  k != 0 falls below 5 per cent of the release pair's (the slice part apart). Refuted: even phi < 0.01 or > 2.
- C64 (central claim at 64^3): the even-K ratio of T64Op/T64Rp at t = 0.54, 1.03 within a factor 2 of the
  32^3 ratio of B4; the even-phi change of the S64 pairs at t ~ 0.49, 0.98 within a factor 2 of S2's.
  Refuted if either is outside a factor 3 or below 0.01.
