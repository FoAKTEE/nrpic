# future/round2 journal (Track E): Round B of PLAN.md on release core-v0.11; predictions before each run, outcomes after

## entry-1 (2026-12-01 14:25 PST, lead of E, batch 52): what Round B queues first, and the predictions

Release: core-v0.11 (tag on 01202bb7). Card executable: `scratch/core/exe/core_nrpic_v11/athena_gpu` (sha256
df1e1daef9aaf2b9d..., COMMIT 01202bb7; the build of core's card check q0136 and of Track E's q0137). Processor
executable for smoke tests: `.work/build_cpu_v11/src/athena`.

**The repeat of the scouting entry on the release needs no card time [VERIFIED by sha256].** q0146 (E-f1t-half128,
pending as Slurm job 6024) runs `scratch/core/exe/core_noise-tensor/athena_gpu`, whose sha256 (df1e1dae...) equals
that of `scratch/core/exe/core_nrpic_v11/athena_gpu`, which core published as the release's card executable (COMMIT
01202bb7, "the card-checked one"). The run is therefore on a release executable; its manifest names the branch path.
Request to orch: rule that q0146 counts as on the release (else its two members are repeated, 0.08 card-hours, list
`../round1/inputs/f1t_half128.list` with the core_nrpic_v11 executable). Not queued twice.

**E-t128-mech (list `inputs/t128_mech.list`, production, preregistered here).** The inflection deck with both
sectors at 128^3 with the constraint residual recorded, built as the decomposition of the G2T verifier
(`stage/G2T/verifier/VERIFIER.md` section 3) so that it tests criterion A10 of `tensor/spec/TESTS.md` (batch 52) on
the card: USR128T (s = 1), USR128Tm (s = -1), USR128Tq (s = 1/2), USR128TO (tensor only: scalar mode scale 0),
USR128S (scalar only). Cost basis q0137 (job 6006): 138 s USR128T, 129 s USR128S. Expected 5 x 135 s = 0.19
card-hours, requested 0.5; disk 5 members x 5 dumps x 0.4 GB = 10 GB on /data (6.5 TB free). Predictions:
- (P1) all five complete; usr.sf.con.hst every cycle and five dumps with H, M_i per cell.
- (P2) records against q0137: USR128T's and USR128S's M and H records within 1e-3 relative of q0137's members of the
  same names at every 50th cycle (same executable, same deck; card runs differ at rounding only), so the record
  ratios are again H 29 +- 1, M 9.3 +- 0.3 (the A7 factor 3 fails again; A7 stays failed).
- (P3) A10(a): even part of dM over odd part >= 3 at every dump from t = 2.6 on.
- (P4) A10(b): rms dM(1/2)/rms dM(1) in [0.22, 0.28] at those dumps.
- (P5) A10(c): USR128TO's M against the even part: correlation > 0.99.
- (P6) A10(d): rms dM(TO)/rms(qh At) < 3e-5 at every dump (verifier at 32^3, nmax2 = 64: 3.2e-6 to 9.6e-6 with a
  trace-free gt norm of 2.5e-6; at nmax2 = 1024 the super-horizon part grows by the ln-range of the mode set, about
  1.3 in amplitude [JUDGEMENT], so about 1.2e-5 at most).
- (P7) A6: the even part of dR^NR at s = 1/2 over s = 1 in [0.2, 0.3] where that even part exceeds 1e-12 absolute
  [JUDGEMENT: card rounding could hide it; a failure is reported, not explained away].
- A10(e) (mesh) is not tested by this entry: no 64^3 card member at nmax2 = 1024.
Refuted by: any member not completing (P1); (P2) outside 1e-3; (P3)-(P6) outside their bounds at any judged dump;
(P7) outside [0.15, 0.35].

**Not queued in this batch, with the reason.** F6 and F10 on the published lattice set-up (Florio and Shellard,
arXiv:2412.19731): the deck exists (`inputs/fs128_tensor.athinput`, numbers from run E-20261201-222015-dac98ab), but
its amplitude does not: see entry 2.
