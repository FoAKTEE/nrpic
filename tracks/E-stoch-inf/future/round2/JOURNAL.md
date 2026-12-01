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

## entry-2 (2026-12-01 14:34 PST, lead of E, batch 52): F6 and F10 on the published lattice set-up; the amplitude; predictions

Deck `inputs/fs128_tensor.athinput` from run E-20261201-222015-dac98ab (`scripts/make_fs.py`; H* = 8.19339e-4 m_pl
against FS's 8.1934e-4, |phidot*| = 1.62733e-5 against 1.6273e-5, both [VERIFIED] against numerical-methods.tex
L39-45; eps1* = 4.96e-3 where FS write "eps_0 ~ 2e-3" [TO VERIFY: not the eps1 of their own H0 and phidot0]). Its
figure `fig_fs_setup.png` has a y axis 1/H* = 244 too high (a fault of the plotting line, corrected in the script for
later runs; the mode files are right: |n| = 1 gives P_t = 2.5e-5 = 3.42e-6 (1 + 2.56^2)).

**The amplitude (run E-20261201-222015-dac98ab's mode file read by `scripts/fs_scales.py`, run
E-20261201-223300-a81991d, `fig_fs_scales.png` looked at).** With physical Bunch-Davies tensor modes for FS's H*/M_Pl
(4.11e-3 reduced) and FS's slice window (k* = 3/4 k_Nyq, s = Delta_k k* matched at k*), the slice at t* holds the
vacuum of every sub-horizon mode up to k*/(a* H*) = 122.7 at 128^3: sigma_+ = 0.0768 and rho_gw/rho_b = 13.8 at
noise_tensor_scale = 1 (0.048 at 32^3, 0.80 at 64^3). FS state sigma_h ~ 1e-5 at their A = 1 (results.tex L314,
L391) with sigma_h the lattice standard deviation of h_s (L246-249). So FS's A = 1 is not the physical vacuum of
their H*; their mode function (cosmo-theory.tex L216-217, 1/(m_pl sqrt(2k)) without sqrt(16 pi) or 1/a) and their
lattice normalisation (appendices.tex L73-98) are where the difference must lie [TO VERIFY; not resolved here].
Decision (lead, [JUDGEMENT]): the like-for-like is fixed by FS's own measure, sigma_+(t*) = A x 1e-5:
noise_tensor_scale = A x 1.3028e-4 at 128^3 (A = 1: 1.3028e-4; A = 1000: 0.13028, rho_gw/rho_b = 0.234). F10 uses the
same scales with the kicks on and the window at horizon crossing (sigma = 1, s = 5, nmax2 = 48^2 = 2304: the modes FS
keep), so F6 and F10 end with the same linear super-horizon spectrum and differ by how the modes got there, plus F10S1
at the physical scale 1 (super-horizon P_t = 3.42e-6, no vacuum energy problem because the kicks inject at crossing).

**S1 smoke (processors, release core-v0.11 `.work/build_cpu_v11`, `smoke.sh`, 32^3, 4 cycles, 1 core; scales for
32^3: A = 1 -> 5.659e-4, A = 1000 -> 0.5659).** Prediction: F6A1, F6A1000 (no kick, window at 3/4 k_Nyq) and
F10A1000 (kicks, sigma = 1) start and run 4 cycles with rc = 0, reading the n4096 mode files with nmax2 below 4096;
the tensor history's trace-free gt norm at t = 0 is within a factor 2 of 2 sigma_+ x scale (its definition is the
code's, interface section 6: [TO VERIFY] which norm) for F6, and near zero for F10 (empty slice). Refuted by a refused
parameter, a nonzero rc, or the F6 norm off by more than a factor 10 (a units error in the scale).
- S1 outcome (14:33 PST, run E-20261201-223333-fa3824a): PARTLY REFUTED. F10A1000 started and ran 4 cycles (rc 0); its
  slice is empty as predicted (<gtTF gtTF> = 2.3e-14 at t = 0, `fs.sf.tens.hst`). F6A1 and F6A1000 were refused at
  start-up: "noise_nmax2 must be at least 1 and the cut must stay below the Nyquist wave number of the root mesh
  (2 n_max < N)": nmax2 = 256 at 32^3 (and the deck's 4096 at 128^3) put n_max at N/2. Fix: nmax2 = 225 at 32^3 and
  3969 at 128^3 (W at |n| = 63 is 4.3e-3; sigma_+ moves by less than 1e-4 relative, the scales stand). The norm check
  of F6 waits for S1b. Prediction S1b (same smoke, F6 only, nmax2 = 225): rc 0; column 3 of `fs.sf.tens.hst` at t = 0
  (<gtTF_ij gtTF_ij>, the code's mesh mean) = 4 sigma_+^2 = 4.0e-10 within a factor 2 at A = 1, 4.0e-4 at A = 1000.
- S1b outcome (14:34 PST, run E-20261201-223405-1eadbed): HOLDS. All three start and run 4 cycles (rc 0). F6A1's
  <gtTF_ij gtTF_ij> at t = 0 is 3.874e-10 (predicted 4.0e-10; the scale was computed with nmax2 = 256, the run has 225),
  F6A1000's 3.875e-4 (ratio 1.0000e6 = 1000^2), F10A1000's 2.3e-14 (empty slice).

**Card entry E-fs128-r1 (list `inputs/fs128.list`, scouting, release card executable core_nrpic_v11/athena_gpu).**
Members F6A1, F6A1000 (no kicks, slice at 3/4 k_Nyq), F10A1, F10A1000 (kicks at horizon crossing, same scales,
nmax2 = 2304), F10S1 (kicks, physical scale 1). Cost: SR128T took 115 s for 692 steps (q0137); the FS deck takes
1484 steps (tlim 7.126, dt = 0.25 x 2.458/128), so about 250-400 s a member [JUDGEMENT: the larger mode set adds
little, USF256's step cost scaled with cells, not modes], 5 members about 0.5 card-hours, requested 0.9 with a wall
of 55 min. Disk: 5 x 5 dumps x 0.45 GB = 11 GB. To keep at most four entries waiting, q0149 (E-f1-mesh256s, 1.0
card-h, 18 GB, the F1-a3 mesh leg whose partner was never queued) is removed and goes back with its partner later.
Predictions:
- (Q1) all five complete inside the job.
- (Q2) F6A1 at t = 0: column 3 of `fs.sf.tens.hst` = 4 (1e-5)^2 = 4.0e-10 within 5 per cent.
- (Q3) F6A1, F6-a: the mesh shell powers (columns 9-12) follow the lockstep linear record of the same shells within
  2 per cent at every record row up to N* + 7 (both are the realisation's own modes; the code's evolution of an
  initial vacuum at amplitude 1e-5 is linear). Refuted above 5 per cent on any of the four shells before N* + 4.
- (Q4) F6A1000: completes without a guard stop; its Hamiltonian record at t = 0 is of the order of
  rho_gw/rho_b = 0.23 (the slice's background ignores the tensor energy, second order): between 0.02 and 1.
  F6A1's is 1e6 times smaller at t = 0. Refuted: A1000 below 1e-3 at t = 0, or a stop.
- (Q5) F10 against F6 at the same scale, at N* + 7: shell powers of the shells that crossed the horizon more than two
  e-folds before the end agree within 10 per cent [JUDGEMENT: F6 starts from the exact vacuum, F10 injects at
  crossing through a window of s = 5]. Refuted above 30 per cent.
- (Q6) F6-d first look: the skewness of h_+ at the end, A = 1000 against A = 1 at the same seed, differs by more than
  1e-4 (a linear evolution at a fixed seed gives exactly the same skewness at every A) [JUDGEMENT: FS find a
  discernible difference above A = 100]. Reader to write (h_+ from the dumped gt with a fixed polarisation basis).
- Queued: q0150 E-t128-mech at 14:26 PST (production, preregistered entry-1; 0.5 card-h requested, about 10 GB);
  q0151 E-fs128-r1 at 14:35 PST (scouting; 0.9 card-h requested, wall 55 min, about 11 GB). Both priority 2 on the
  release card executable. Waiting of this owner: q0147, q0148, q0150, q0151 (four).

## entry-3 (2026-12-01 14:41 PST, lead of E, batch 52): the reader for q0150, tested on q0137 first

`scripts/mech.py` = the G2T verifier's u3.py with its members renamed to the 128^3 names (computation unchanged).
Prediction for its test on q0137 (run E-20261201-153921-9bc2b1f, members USR128T and USR128S only): the record
ratios peak at M 9.26 and H 29.1 (to the digits of the checker's reading E-20261201-185141-cfbc687, which used
tcheck.py t9, another reader); the field decomposition is skipped (no -1, 1/2 or tensor-only member). Refuted by a
peak off by more than 1 per cent (a reader or a time-pairing fault).
- Outcome (14:39 PST, run E-20261201-223848-f41c80b, `fig_mech.png` looked at: one peak of the M ratio at N = 2.5,
  back to 1 by N = 4; the field panels empty as predicted): HOLDS, M 9.2592 at N = 2.53, H 29.119 at N = 3.67. The
  reader is ready for q0150.

## entry-4 (2026-12-01 14:43 PST, lead of E, batch 52): Q3 of entry 2 restated before q0151 runs

Entry 2's Q3 read columns 9-12 of `fs.sf.tens.hst` as mesh shell powers; the header of the smoke runs says they are
the lockstep (linear) P_t of four shells, and the mesh columns are box-level: [3] <gtTF_ij gtTF_ij> on the mesh, [5]
the realisation's linear <h_ij h_ij> (interface: no tensor power per shell during a run). Q3 is therefore, written
before the run: (Q3a) for F6A1, column 3 against column 5 within 2 per cent at every record row up to N* + 7;
(Q3b) at the five dumps, the per-shell TT power of gt (tensor/check/tt_power.py dump) against the realisation's
linear per-shell power within 2 per cent for |n|^2 <= 1024. Refuted above 5 per cent before N* + 4. The other
predictions of entry 2 stand as written.
