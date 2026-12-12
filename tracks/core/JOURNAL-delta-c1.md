# Journal of source item C1 on Delta: a radiation fluid in `nrpic_cosmo`

Core-role agent (AGENT_RULES.md "Core role on Delta"; orchestrator journal entry 35), worktree
`wt/core-c1`, branch `delta/core-c1` from `delta/port` at release core-v0.14. Owner id of the runs: orch
(the Delta harness registers every run under it). Work order: `tracks/orch/delta/pbh/outbox/
20261204T1535Z__to-core__collapse-leg-DRAFT.md`, section C1, items 1 to 5, tests F1 to F6. Predictions are
written here BEFORE a test runs; outcomes follow, failed ones included; a prediction is never rewritten.
Interface text: `tracks/core/interfaces/fluid_cosmo.md`. Tools and decks: `tracks/core/analysis/fluid_cosmo/`,
`problems/cosmo/flrw_radiation.athinput`.

## 2026-12-04 12:16 CST, entry 0: what was read, and what the draft gets wrong

Read: AGENT_RULES.md (with the deletion rule of 67c865014 and its correction 92938caf9: own temporary files
may be deleted; I delete nothing; `ulimit -c 0` before every run); CLAUDE.md; HANDOFF-DELTA.md sections 3
to 5; tracks/core/HANDOFF.md, RELEASE-v0.14.md; decisions 0083 and 0010; interfaces/cosmo_gauge.md; the
draft; collapse/README.md, radiation_id.py and, on delta/pbh-collapse at 1b611c990, nrcosmo2.py,
linear_transfer.py, scripts/make_c1_inputs.py and the journal note of 12:01. Source at core-v0.14:
`pgen/nrpic/nrpic_cosmo.cpp`, `dyn_grmhd/dyn_grmhd.{hpp,cpp}`, `eos/primitive_solver_hyd.hpp`,
`eos/primitive-solver/{idealgas,reset_floor}.hpp`, `mesh/meshblock_pack.cpp:196-231`,
`coordinates/coordinates.cpp:25-100`, `driver/driver.cpp:105-180, 465-520, 805-900`,
`mhd/{mhd_tasks,mhd_update,mhd_newdt}.cpp`, `outputs/history.cpp:28-70`, `pgen/pgen.cpp:36-120`,
`pgen/dyn_grmhd/dyngr_tov.cpp` (how an upstream generator starts the fluid with Z4c).

Corrections to the draft, each with its evidence (all in the interface text, section 2):

1. **19 arrays, not 20.** The list of C1.2 has 3 + 6 + 6 + 1 + 3 = 19 arrays. Found by the collapse agent
   while writing its writer (its journal, note of 12:01); its `nrcosmo2.py` writes 19 (32 + 152 n1 n2 n3
   bytes). The reader takes exactly 19 and stops on a longer file.
2. **The fluid cannot be run with `<time> integrator = rk4`**, the integrator of every cosmology deck of
   this tree. `MHD::CopyCons` (`mhd/mhd_tasks.cpp:223-231`) copies u0 into the second register in stage 1
   only, and `mhd_update.cpp:80` forms `gam0 u0 + gam1 u1 - beta dt divF`; the four-stage scheme of the
   driver (`driver.cpp:148-179`, RK4()4[2S]) needs `u1 += delta u0` in every stage, which Z4c
   (`z4c_tasks.cpp:170-178`), the scalar field and `hydro` (`hydro_tasks.cpp:170-181`) have and `mhd` has
   not. With rk4 the fluid would be advanced with coefficients that are no Runge-Kutta scheme, silently.
   The generator stops on that combination; fluid runs use rk3 (as every upstream `dyn_grmhd` deck does).
   Consequence for F1: the time integration is of third order, see the prediction.
3. **"Constraints at rounding" in F1 cannot hold for the Hamiltonian constraint.** K and E are advanced
   by separate equations; their difference (2/3)K^2 - 16 pi E is the truncation error of the time
   integrator (the dust test C0 of this tree measured 2.5e-5 and 6.0e-8, cosmo_gauge.md section 4).
   Homogeneity and the momentum constraint can hold at rounding.
4. **"rho a^4 constant to 1e-6" cannot hold with the default tracer**, by the equation of state itself:
   the code's energy density is D + 3p with D a^3 and p a^4 constant, so rho a^4/rho_b = 1 + s (a - 1),
   s = fluid_tracer/fluid_rho_ref: +9.9e-7 at a = 100 with the default s = 1e-8. The radiation part,
   (rho - D) a^4, is the quantity that is constant.
5. **`<coord> a` and `excise = false` are required in a fluid deck** (`coordinates.cpp:47-54`: with a
   dynamical metric and a fluid, `a` is read with GetReal and `excise` defaults to true, which then
   demands `dexcise`, `texcise`). No change of source; the decks carry both lines.
6. **The primitive velocity of `dyn_grmhd` is W v^i (contravariant)** (`dyn_grmhd.cpp:596-598`,
   `primitive_solver_hyd.hpp:238-241`), so "velocity from u_i with the full metric" is
   w(IVX..IVZ) = gamma^ij u_j, with the metric recomputed from the Z4c variables (the one the first
   conserved-to-primitive solve will see).
7. **"Equals rho exactly" is to rounding**, through the module's own equation of state: the generator
   gives the internal energy density rho - D to `ConvertInternalEnergyToPressure`, as the upstream
   generators do, so p = (gamma - 1)(rho - D) in the arithmetic of `idealgas.hpp` for whatever gamma.
8. **Momentum and energy densities of the data differ from the code's by the tracer's share**:
   S_i(code) = (4/3 rho - D/3) W u_i and E(code) = rho (4W^2 - 1)/3 - D (W^2 - 1)/3, against (4/3) rho W u_i
   and rho (4W^2 - 1)/3 in the writer's constraints: a relative 2.5e-9 in the momentum constraint with the
   default tracer. Not removed (the draft fixes rho, not E and S_i); below every truncation error here.

Added beyond the draft (inside the item's file, active only with `<mhd>`):
- stop when `<mhd> dyn_eos` is not `ideal`; stop on rk4 (item 2); stop when psi or rho of the file is not
  positive; stop when `fluid_tracer >= fluid_rho_ref`.
- a history record `<basename>.user.hst` with `<problem> user_hist = true` (minimum, maximum and mean
  lapse, mean and minimum chi, minimum, maximum and mean energy density, mean of rho/chi^2, largest
  Lorentz factor, smallest tracer density). The draft lists such a record as "not asked ... can be read
  from outputs"; without particles there is no per-cycle record of the lapse at all, and F1 and F6 need one.

## 2026-12-04 12:16 CST, entry 1: the implementation as first written (before any build of it)

`athenak/src/pgen/nrpic/nrpic_cosmo.cpp` only. The kernel of release core-v0.14 that fills the ADM
variables is left as it is, inside `if (!fluid)`; the fluid has its own kernel (the same interpolation
with 19 arrays, then the unit determinant and the trace removal in EVERY cell, root cells included, where
it changes values at rounding only). Keys are read only when `<mhd>` exists, so the parameter dump of a
deck without it is unchanged. Order: ADM variables -> ADMToZ4c -> (noise) -> Z4cToADM -> primitives from
rho and u_i with that metric -> ConvertInternalEnergyToPressure -> B = 0 -> PrimToConInit (conserved
variables and E, S_i, S_ij) -> ADMConstraints, which now holds the matter terms.

## 2026-12-04 12:16 CST, entry 2: predictions for the smoke test S0, F1 and F2 (before the first run)

**S0 (smoke).** `problems/cosmo/flrw_radiation.athinput` for 20 cycles on one core starts, prints the
fluid line, ends with status 0. At cycle 0 the Hamiltonian norm of `.z4c.user.hst` is at rounding (below
1e-12 of 16 pi rho = 6) and `rho-mean` = 3/(8 pi) = 0.119366207318921... within 1e-15 relative. The four
stops of the draft and my two (rk4, dyn_eos) each end with status 1 and their message. Refuted by a
start-up failure I did not list, a constraint above 1e-10 at cycle 0, or a stop that does not fire.

**F1.** Deck as it stands: 32^3 cells in eight MeshBlocks, box 1, hubble 1, rk3, Courant 0.25, so
H_0 dt = 1/128, 12672 steps to t = 99 (a = 100). Exact solution: alpha = a = 1 + t up to the tracer.
- P-F1a: runs to t = 99, status 0, no message of the primitive solver; `alpha-max - alpha-min` and
  `rho-max - rho-min` stay below 1e-11 of their means (homogeneity at rounding), `W-max` - 1 below 1e-12.
- P-F1b: alpha sqrt(chi) (the draft's alpha/a) stays within 1e-5 of 1; my number 1e-6.
- P-F1c: `rhoa4-mean`/rho_b - 1 at a = 100 is s (a - 1) = 9.9e-7 from the tracer plus the truncation of
  rk3, which I put at 3 (H_0 dt)^3 = 1.4e-6 within a factor of 5 either way (0.3e-6 to 7e-6). So the
  draft's clause "constant to 1e-6" FAILS as written at this step (predicted). The radiation part
  (rho-mean - D-min)/chi-mean^2 deviates by the truncation alone.
- P-F1d: the same deck with Courant 0.125 has the truncation part of P-F1c and of the Hamiltonian
  constraint smaller by a factor 8 (accepted: 6 to 10). This is the test that the deviation is the time
  integrator and nothing else. If it holds, the clause "to 1e-6" holds for the radiation part at
  H_0 dt = 1/256 or at 1/512.
- P-F1e: Hamiltonian norm relative to 16 pi rho (sqrt(H-norm2)/(16 pi rho-mean)): between 1e-8 and 1e-5
  through the run, largest in the first e-fold; NOT at rounding (correction 3). Momentum norms below 1e-12
  of 8 pi rho.
- P-F1f (tracer): `D-min`/chi-mean^(3/2) constant to the truncation level (the tracer is conserved).
Refuted by: a non-zero status; inhomogeneity above 1e-9; the factor of P-F1d outside 6 to 10; a deviation
of the radiation part above 1e-5 at Courant 0.25.

**F2.** A file NRCOSMO2 with psi = 1, K = -3, alpha = 1, Ahat = 0, gt = delta, rho = 3/(8 pi) (computed
as 3.0*1.0*1.0/(8.0*pi), the generator's expression), u = 0, and the deck of F1 with `id = file`: every
history file equal byte for byte to F1's, and every mesh dump equal after the embedded parameter dump
(which holds `id` and `id_file`). Run to t = 2 (256 steps) in both. Refuted by one differing data byte.

## 2026-12-04 12:28 CST, entry 3: what the collapse agent delivered, the finer file mesh, the first build

A note on the headings of entries 0 to 2: I first wrote them as 12:20 and 12:22 while the clock said
12:16, and corrected them to 12:16 after the commit ffa522408; the text was not changed.

**Delivered** (branch delta/pbh-collapse at 790a7bb0c; I take the files from the run directories, I do
not copy them): the writer `collapse/nrcosmo2.py`, the generator `collapse/scripts/make_c1_inputs.py`,
runs orch-20261204-180303-bdc4627 (`f2_flrw_radiation_n32.nrcosmo2`, `f3_wave_n32.nrcosmo2`,
`f3_wave_n64.nrcosmo2`, `transfer_mu0.txt`, `transfer_mu1.txt`) and orch-20261204-180603-5e3c97f
(`f6_q1_above_n64`, `f6_q1_below_n64`, `f6_q1_above_n256`), and a proposed deck
`collapse/decks/f6_peak.athinput`. Its journal entry 10 measures what C1.2 ("the file is on the root
mesh, interpolate onto refined blocks as today") does to a peak: from a 64^3 file the finest of four
levels starts with a Hamiltonian residual of 0.16 (above threshold) and 0.08 (below) of the local
perturbation source; from a 256^3 file 6e-3. It proposes n_file = 2^p n_root.

**Decision: the reader takes a file mesh 2^p finer than the root mesh** (p per direction, any p >= 0
while n <= 16384). The numbers above are evidence that the draft's clause cannot carry F6 beyond a
yes/no and cannot carry a threshold; the change is small (the fluid kernel computes its interpolation
indices in the file's cells instead of the root's) and leaves the path without `<mhd>` textually
as it was but for the name of the cell count (`fcell`, equal to `ncell` there). Where a MeshBlock
cell centre is one of the file's it gets the file's value without arithmetic; this is so for every
cell when the file is on the root mesh and the block is on the root level (as before), and for no root
cell when the file is finer (its centres are then corners of file cells: cubic interpolation at
mid-points, in every direction). Limits I leave: every rank reads the whole file (2.55 GB for 256^3 per
rank, and on a card in device memory), and the interpolation stays cubic. Other shapes stop with a
message ("each number must be that of the root mesh times a power of two").

**Reading of the proposed F6 deck.** It lacks `<coord> a`, which coordinates.cpp reads without a
default when a fluid lives on a dynamical metric (correction 5 of entry 0); I pass `coord/a=0.0`. It
runs the lapse with `lapse_kdriver = 1` (the table transfer_mu1.txt), ppm4 with first-order flux
correction; I keep these for F6 and use the plainer gauge (kdriver 0, transfer_mu0.txt) for F3.

**A step limit that does not exist.** Without particles nothing limits the step by the expansion
rate; the step is the Courant number times the cell. In the F3 box one cell is 3.9/H_0 wide, so the
usual Courant number 0.25 would give H_0 dt = 0.98. The F3 deck sets the Courant number so that
H_0 dt = 0.0196 at both resolutions; whether that is small enough is a prediction below (entry 4). For
F6 the finest cell is 0.09/H_0 and Courant 0.25 gives H_0 dt = 0.022. A production collapse deck with a
coarse finest level would silently integrate the background badly; this belongs in the interface text.

**First build.** The serial build of the first lane was cut at the lane's end (exit 143, 12:17). The
resumed build compiled `nrpic_cosmo.cpp` without a message and failed at the link: the cut had left
three object files of my build directory empty or truncated (`scalar_field_noise`, `scalar_field_mpi`,
`scalar_field_multi`; found with readelf over all 242 objects). I deleted those three files, my own
build products, so that the next incremental build compiles them again.

## 2026-12-04 12:32 CST, entry 4: the orchestrator's message of 12:31, and the prediction for the byte regression

**Message.** C1 is now on the critical path of the paper's NR result (DESIGN 15 item 7); my card tasks
take the queue prefix 12-; C2 is built by another core-role agent in `z4c/z4c_amr.cpp` alone, which I
do not touch (I have not, and C1 needs nothing there). Three corrections relayed from the collapse
agent, each already in the code or in this journal before the message arrived:
1. 19 arrays, 32 + 152 n1 n2 n3 bytes: read so since the first version (entry 0, correction 1); a file
   with a twentieth array, a truncated one, and a wrong magic each stop with their message (cases
   `arrays20`, `arrays18`, `nrcosmo1_mhd` of `t_stops.sh`).
2. F3's clause on zeta becomes "phi = -(1/2) ln(chi a^2) follows the table of the lapse that is run".
   I run `lapse_kdriver = 0` in F3 and compare with `transfer_mu0.txt`.
3. The file mesh may be 2^p times the root mesh: implemented at 12:24 (entry 3, commit fdc7fc727).
   The 256^3 files of F6 are in run orch-20261204-182109-cd31c7e.

**Prediction P-B (bytes without `<mhd>`).** The serial build of this branch against the release
executable `.work/build_cpu_v14/src/athena`:
- the nine cases of the release suite that can run on this machine (`geo, boris, jeans, binary, c1, c2,
  c3, c4, c5`; `regress_v04.py`): REGRESSION PASS, 46 items compared, none in the class "other";
- my two cases of the file path (`byte_file_cases.py`: `east` on a uniform 16^3 mesh, and the same
  with a refined octant, input made here by `cosmo/ic/make_east.py`): every file identical.
Left out: `dep` and `os` of the release suite, whose inputs exist on the other machine alone (neither
reads `nrpic_cosmo`), and `east` with that machine's input (replaced by my `east`). The MPI build
is not compared byte for byte (the release has no MPI reference executable here).
Refuted by one file in "other". If it fails only in the cases that run `nrpic_cosmo` (c4, east,
east_smr), the cause is my edit of that file (most likely a different contraction of the release
kernel now that it sits inside a branch); if it fails elsewhere, the two builds differ for a reason
that is not mine and I say so.

## 2026-12-04 12:49 CST, entry 5: outcome of S0; the constraint diagnostic used a source half a step old

Builds: serial and MPI processor executables of this branch (`.work/build_cpu_c1`,
`.work/build_cpu_mpi_c1`), no compiler message from my files.

**S0, first run orch-20261204-183610-7b8daa8: FAILED, for a reason of the test, and with one finding.**
- Seven of sixteen cases ended with "Parameter 'id_file' in block 'problem' on command line not
  found": the command line changes parameters of the input file and cannot add any. The test decks
  now carry the keys (`t_stops.sh`). The same holds for users: `id_file`, `fluid_tracer`,
  `fluid_any_gamma` must stand in the input file to be overridden.
- The smoke case ran: fluid line printed, status 0, Hamiltonian norm at cycle 0 2.4e-31 (rounding),
  `rho-min` = `rho-max` = 0.11936620731892153 (one unit in the last place from 3/(8 pi) as I
  compute it; the conversion through the module's own equation of state costs that unit),
  `rho-mean` 0.11936620731885876, off by 5.3e-13 relative. **My clause "rho-mean within 1e-15" is
  refuted**: the mean is a sum over 32768 cells and carries their accumulated rounding; the clause
  should have been on the minimum and maximum (2.3e-16).
- **Finding.** After 20 steps the lapse (1.15624994 against 1.15625), chi and rho a^4 (+5.9e-8) were
  right to 1e-7, but the Hamiltonian norm of the history file was 1.4e-2 of 16 pi rho. That is
  2 H dt: the constraint diagnostic (`Z4c::ADMConstraints_`, end of the step) used the matter source
  left in memory by the head of the last stage (`DynGRMHD::SetTmunu` runs at the head of each stage;
  for rk3 the last stage starts at t + dt/2), against the geometry at t + dt. The evolution is not
  affected (each stage's right-hand side sees the source of its own state); the diagnostic of every
  fluid run with Z4c is. In an expanding universe the error is 2 H dt of the source, far above any real
  violation, and it would have made F1, F3 and F6 unreadable.
  **Fix** (`athenak/src/z4c/z4c_tasks.cpp`, 12 lines, in `ADMConstraints_`): with the fluid present,
  and neither particles nor a scalar field, the source is recomputed at the new time level before the
  constraints are evaluated. The next step recomputes the same source at its head, so the evolved
  bytes do not change: confirmed, every digit of the lapse, chi, rho and the fluid history of the
  smoke case is the same before and after. Without `<mhd>` the branch is not entered.

**S0, second run orch-20261204-184353-44b61a9: HOLDS** (but for the clause on the mean, above).
All sixteen cases as expected: the four stops of the draft (NRCOSMO2 without `<mhd>`; NRCOSMO1
with `<mhd>`; gamma = 1.4; particles with fluid), mine (rk4; a twentieth array; a truncated file;
48^3 cells on a 32^3 root; rho not positive in one cell; tracer above rho_ref) each end with status 1
and their message; the file path, a 32^3 file on a 16^3 root, gamma = 1.4 with
`fluid_any_gamma = true`, and the two cases without `<mhd>` (flrw, NRCOSMO1 file) end with
status 0. The `dyn_eos` stop of entry 2 was not exercised (the piecewise-polytrope policy needs its
own parameter block; the stop is two lines). With the fix, the Hamiltonian norm after 20 steps is
8.7e-8 of 16 pi rho (sqrt(1.32e-13/1.5458)/3.357), inside the range of P-F1e.

**F1, first start orch-20261204-184641-68ab606: FAILED at start-up**, my wrapper's fault twice over:
the rank count did not reach it through the registration wrapper (it started one process), and Cray
MPICH stops a processor build when the environment asks for card support
(`MPICH_GPU_SUPPORT_ENABLED` must be 0). `run_case.sh` now takes `--np` and `--lane` as
arguments and sets the variable. No physics in this failure.

## 2026-12-04 18:10 CST, entry 6: five hours lost, what the processors cost, and the predictions for F3, F4, F5, F6

I was stopped at 12:53 (a usage limit of the account, not of the cluster) and resumed at 18:00. The
worktree was as committed (ab488121c) plus the wrapper fix; nothing half-written. delta/port merged
(83380aeb2; no change under `athenak/`, so the builds stand). The card executable was finished at
13:06 with the diagnostic fix in it (`.work/build_gpu_c1`, object of z4c_tasks.cpp of 13:05).

**F1 third start, orch-20261204-185033-9297f26: CUT by the lane's end at t = 6 (768 of 12672 steps
in 28 minutes).** Two facts from it, both seen before the predictions below were written:
- the lapse at a = 7 is 6.99998703, alpha/a - 1 = -1.85e-6: above "my number" 1e-6 of P-F1b
  (as far as alpha/a goes; alpha sqrt(chi) I have not looked at), below the draft's 1e-5;
- **cost**: the fluid with Z4c runs at 1.35e4 cell updates per second and core on the processors
  (smoke case, serial; 2.0e4 without the fluid), and eight ranks on eight blocks of 16^3 gave 1.3e4
  in total: no gain at all. The ranks sat on cores that every agent's steps share (the lane binds each
  overlapping step to the same first cores; two of my ranks had 40 per cent of a core), and the
  message passing of eight tiny blocks does the rest. The draft's F1 (32^3, a = 1 to 100, 12672 steps)
  is 4.2e8 cell updates: an hour of eight undisturbed cores, minutes of a card.

**Plan changed by that cost** (what is tested stays, where it runs changes):
- F1 on processors on **8^3 cells in one MeshBlock**, serial, at the same steps (H_0 dt = 1/128 and
  1/256): the solution is homogeneous, the cell count does not enter it. The draft's 32^3 run goes to
  the card queue (its card part), with the 8^3 deck beside it for the comparison of decision 0083.
- F2 to t = 0.5 (64 steps) instead of 2: the claim is about bytes, not about duration.
- F3 on (32, 8, 8) and (64, 8, 8) cells: the program's files are (n, 16, 16) of a wave that depends
  on x alone; `f3_prep.py` keeps 8 cells across after checking uniformity. Step H_0 dt = 0.039
  (3035 steps to k/(aH) = 6) with one run at half the step.
- F6 cannot run on processors at the deck's resolution (7.6e9 cell updates: ten hours of sixteen
  cores). On processors: a start of the deck (two steps) with the 64^3 and the 256^3 file, which tests
  the finer-file reader on five levels and measures cost per step and memory.

**P-F3 (plane wave, zeta = 1e-3, conformal-time lapse, table transfer_mu0.txt).**
- a (initial slice, the code's own differences, history norms at cycle 0): with nghost = 3 the
  Hamiltonian and momentum rms fall by 15.9 (accepted 15 to 17) from 32 to 64 cells per wavelength.
  With nghost = 4 (sixth order) the ratio would be 63.6; the 64-cell value (about 1e-13 by my
  estimate, 1.3e-8 of a source of 7e-6) sits near the rounding of terms of size 16 pi rho = 6, so I
  accept 20 to 70. Absolute values within a factor 3 of 7e-10 and 4.4e-11 (nghost 3), 5.7e-12 (nghost
  4, 32 cells).
- a' (finer file): the 64-cell file read onto the 32-cell root, every cell interpolated at mid-points:
  the interpolation error is (3/128)(k h)^4 = 2.2e-6 of the perturbation. With nghost = 3 the
  Hamiltonian rms equals that of the 32-cell file within 10 per cent (truncation 9.9e-5 dominates);
  with nghost = 4 it is 1.5 to 6 times that of the 32-cell file (8.1e-7).
- b: the density contrast at k, per unit zeta, is within 1 per cent of the table for 0.1 <= k/(aH) <= 6
  (32 and 64 cells); my number 3e-3. At the start 1.6662e-3.
- c: phi = -(1/2) ln chi at k follows the table within 1e-3 (units of zeta) throughout, and
  phi/phi_i - 1 = -9.2e-3 (accepted -8.7e-3 to -9.7e-3) at k/(aH) = 0.3: the draft's "constant to 1e-4"
  fails as a relative statement.
- d: half the step changes the contrast by less than 1e-3 relative; 64 against 32 cells less than 2e-3.
- e: the Hamiltonian norm of the history during the run is the truncation of rk3 on the background
  (uniform in space, about 1e-5 of 16 pi rho at this step, larger than the wave's own source of 1.7e-6):
  32 and 64 cells give the same norm within 25 per cent, half the step gives 6 to 10 times less. So the
  draft's "residuals fall by 2^p" can be read on the initial slice (a) and not on the history norm.
Refuted by: a contrast off by more than 1 per cent in [0.1, 6]; a ratio of (a) at nghost 3 outside 15
to 17; phi off the table by more than 5e-3.

**P-F4 (the wave across one static level; root (32, 8, 8), blocks [lambda/2, lambda) refined; same
step).** The contrast at k stays within 1 per cent of the table and within 2e-3 of the uniform 32-cell
run. "No reflection above the truncation": the content the uniform run does not have, measured as the
harmonics 2 to 8 and as the sine part (the refined half breaks the mirror symmetry about x = 0), stays
below 1e-3 of the fundamental above the uniform run's own; I accept up to 1e-2 and call it refuted
beyond. If MeshBlocks of 8^3 with four ghost cells cannot be refined, the test runs with nghost = 3.

**P-F5 (restart on one rank).** 40 steps of the 32-cell wave in one piece against a restart at cycle
18: every file of the restarted run (history lines, binary dumps of fluid and Z4c, restart files) has
the bytes of the uninterrupted run. Refuted by one differing data byte.

**P-F6s (start of the F6 deck on processors, two steps, 16 ranks).** 687 MeshBlocks; starts with both
files; the Hamiltonian rms of the history at cycle 0 is lower with the 256^3 file than with the 64^3
file by more than a factor 3 (above threshold), and along the x axis on the finest level by more than
10 (the collapse agent's patch numbers: 0.16 against 5.6e-3). Refuted otherwise.

**P-F6 (card; above = 1.2 delta_c, below = 0.8 delta_c; the 256^3 files).** Above: the finder accepts a
trapped surface between t = 17 (re-entry) and t = 60. Below: no surface up to t = 60 and the central
lapse, divided by the lapse at the box corner, returns to within 10 per cent of 1 after its dip.
Cost: 0.7 to 2.5 card-hours per run (my nominal 1.3; the collapse agent's 0.4 to 1.1), below 16 GB on
the card. Refuted by a surface below threshold, none above, or a cost outside that range.

## 2026-12-04 18:34 CST, entry 7: outcomes of F5, F2 and the byte regression; a wrong block name in three decks

Processor lane 24996087 from 18:23. My runs sit on sixteen cores of my own choice (80-87, 96-103 of
the node; `reg_run.sh`): a step opened over the whole allocation without binding, the command
confined with taskset. On a quiet core the fluid with Z4c runs at 2.6e4 cell updates per second
(8^3 cells, one MeshBlock), twice the figure of entry 6, which was taken on shared cores.

**P-F5 HOLDS** (run orch-20261205-002613-ae7e468). 40 steps of the 32-cell wave in one piece against
a restart from the restart file of cycle 18: all 40 files of the restarted run (27 history lines in
three history files, the binary dumps of the fluid and of Z4c, the table outputs, the restart files)
have the bytes of the uninterrupted run after the embedded parameter dump. Serial build, one rank.

**P-F2 HOLDS** (run orch-20261205-002620-7e0257f; 64 steps, 32^3). The file of my minimal writer and
the collapse agent's `f2_flrw_radiation_n32.nrcosmo2` are the same bytes (cmp). From either, with
`id = file`: 14 files compared with those of `id = flrw`, 3 identical (the history files) and 11
identical after the parameter dump (binary dumps of fluid, Z4c and constraints, two restart files,
which hold `id` and `id_file`), none different. So the file path (interpolation branch for exact
cell centres, division by det^(1/3), trace removal, psi^4 and psi^-2 factors) is exact where it must be.

**P-B HOLDS, 46 of 46 and 21 of 21**, with two incidents of mine on the way:
- release suite, nine cases (run orch-20261205-002538-d5ad765): geo 2/2, boris 2/2, jeans 5/5, c1 5/5,
  c2 3/3, c3 14/14, c4 4/4, c5 10/10 identical; `binary` FAILED there because the release executable's
  run was killed for memory (exit -9; I had given 16 GB to four cases at once). Alone with 56 GB (run
  orch-20261205-003146-4277e11): binary 1/1, REGRESSION PASS. Sum 46 items, none "other".
- file path (`byte_file_cases.py`): first run orch-20261205-002606-7d62d66 FAILED in the refined
  case with both executables: my deck named the static region `<refinement1>`, and AthenaK stops on a
  block name it does not know (the name is `<refined_region1>`). Second run
  orch-20261205-002851-28b441b: east 12/12, east_smr 9/9 identical.
Not covered: `dep` and `os` (inputs on the other machine), the MPI build, the card build.

**Finding for the collapse agent: `decks/f6_peak.athinput` cannot start.** It names its four static
regions `<refinement1>` to `<refinement4>`; AthenaK reads `<refined_regionN>` and stops at start-up
on the unknown name (the same mistake as mine above, found by the byte test before any card time was
spent). It also lacks `<coord> a` (entry 3). My copy `tracks/core/analysis/fluid_cosmo/decks/
f6_peak_c1.athinput` has both corrected; whether the regions then give the 687 MeshBlocks the deck
expects is part of the start test P-F6s.

## 2026-12-04 18:45 CST, entry 8: outcome of F1 on processors; a prediction on the constraint damping

A correction first: entry 7 says the fluid with Z4c runs at 2.6e4 cell updates per second on a quiet
core. That was my misreading of a wall time. The code's own figure for the three F1 runs is 1.35e4
per second and core, the same as on the shared cores of entry 6.

Runs: orch-20261205-002553-560a55e (c1: H_0 dt = 1/128; c2: 1/256; y1: the second step realisation;
8^3 cells, one MeshBlock, a = 1 to 100, 12672 and 25344 steps, status 0; the run is marked failed
because my analysis step looked for a history file under a wrong name) and the analysis
orch-20261205-004258-dee0b5f (figure f1.png, looked at: the lapse error and the Hamiltonian norm rise
steadily with a, the two step sizes run parallel a factor 8 apart; the radiation part of rho a^4 is
flat after the first half unit of time; the momentum norm is rounding noise; the homogeneity curves
sit on the plotting floor, being exactly zero).

| Clause | Outcome |
|---|---|
| P-F1a (runs, homogeneous, W = 1) | HOLDS, trivially on one MeshBlock: max - min of lapse and density exactly 0, W exactly 1. The multi-block statement waits for the 32^3 run on a card. |
| P-F1b (alpha sqrt(chi) within 1e-5 of 1; my number 1e-6) | **FAILS at H_0 dt = 1/128**: -9.4e-5 at a = 100 (alpha/a - 1 = -1.6e-4); -1.2e-5 and -2.0e-5 at 1/256. Third order in the step (ratios 8.05 and 8.13), so the draft's 1e-5 needs H_0 dt <= 1/300 and my 1e-6 was wrong by two orders. The error is not made early and kept: it grows roughly as a^1.3 through the run. |
| P-F1c (rho a^4: tracer 9.9e-7 plus truncation 0.3e-6 to 7e-6) | The sum is +1.15e-6 (1.01e-6 at half the step), so the draft's "1e-6" fails by the tracer, as foretold. **My truncation range FAILS on the low side**: the radiation part alone is off by 1.6e-7 (2.0e-8 at half the step), nine times below my nominal; it is made in the first half unit of time and flat afterwards. Measured with the code's own chi (rho/chi^2); with the exact a the lag of the lapse shows instead (2.6e-4). |
| P-F1d (half the step: factor 6 to 10) | HOLDS: 8.07 (radiation part), 8.05 (alpha sqrt(chi)), 8.05 (Hamiltonian norm), constant through the run. The deviations are the time integrator's. |
| P-F1e (Hamiltonian 1e-8 to 1e-5 of 16 pi rho, largest in the first e-fold; momentum below 1e-12) | **FAILS**: 8e-8 after the first records, then it grows about as a^2.5 to 1.8e-4 at a = 100 (2.2e-5 at half the step). Momentum 1e-13: holds. The violation is seeded by the first steps (where H dt is largest) and then grows relative to the falling 16 pi rho; in absolute terms it falls. |
| P-F1f (tracer conserved) | HOLDS, better than said: D chi^(-3/2) constant to 2e-14. |

What this means for the collapse leg: at the F6 deck's step (H_0 dt = 0.022 at the start, 2.9 times
the step of c1) the same curve gives a homogeneous Hamiltonian violation of about 5e-5 of 16 pi rho at
re-entry (a = 18) and 1e-3 at a = 60, if the damping of the F6 deck (kappa1 = 0.5 per unit of
coordinate time, against 0.02 in the F1 deck) does not change it. That is the next question.

**Prediction P-F1g (damping).** The run c1 with `<z4c> damp_kappa1 = 0.5` (and nothing else changed):
the damping rate 0.5 exceeds the growth rate 2.5/(1 + t) of the violation from t = 4 on, so the
Hamiltonian norm stays below 1e-6 of 16 pi rho for a > 10 and is below 1e-7 at a = 100 (against
1.8e-4); the error of alpha sqrt(chi) at a = 100 falls by more than a factor 3 from 9.4e-5. Refuted if
the Hamiltonian norm at a = 100 is above 1e-5, in which case the damping does not act on this mode and
the step is the only handle.

## 2026-12-04 18:56 CST, entry 9: prediction P-F3f, written before the outcomes of F3 are recorded in full

F3 (run orch-20261205-002559-1f56840, analyses there and in orch-20261205-005147-1a3e5c9) has ended;
its table comes in the next entry. In short: the contrast is off the table by 2.7 to 4.8 per cent at 32
cells and 2.2 per cent at 64 cells (at the code's time), the error falls by 4 from 32 to 64 cells
(second order, not higher), and the step H_0 dt = 0.039 leaves the background 1.2 per cent behind at
a = 120. The 1 per cent clause therefore failed in the runs as I set them up.

**P-F3f.** The 64-cell wave at half the step (H_0 dt = 0.0196), to k/(aH) = 3 (t = 59): the contrast
at k is within 1 per cent of the table at the code's time for 0.1 <= k/(aH) <= 3; my number 0.7 per
cent (0.65 from the mesh, measured at the code's scale factor in the run at the full step, plus the
background's lag of 0.06 per cent at a = 60). phi within 4e-3 of the table (units of zeta). Refuted
above 1 per cent.

## 2026-12-04 18:58 CST, entry 10: outcomes of F3, of the F6 start, of the damping run; yardsticks; card tasks

**F3** (run orch-20261205-002559-1f56840; second analysis orch-20261205-005147-1a3e5c9, figure f3.png
looked at: the code's contrast follows the table's rise to the maximum at k/(aH) = 4.75 and sits
slightly above it, the 32-cell curves more than the 64-cell one; the error curves reach a plateau by
k/(aH) = 0.3 and stay there, 2 per cent at 32 cells and 0.3 to 0.7 per cent at 64; the 64-cell error
at the code's time climbs to 2 per cent after k/(aH) = 4 while the same error at the code's scale
factor does not; the history norm of the Hamiltonian is the same curve for 32 and 64 cells and a
factor 8 lower at half the step; harmonics 2 to 8 are 1e-3 of the fundamental in every run, with a
sign change near k/(aH) = 1.8; the sine part is 1e-11.) Files cut to 8 cells across the wave: exactly
uniform in y and z (deviation 0).

| Clause | Outcome |
|---|---|
| P-F3a, ratios on the initial slice | HOLDS. nghost 3: Hamiltonian 1.1639e-10 to 7.293e-12 (15.96), momentum 9.688e-13 to 6.071e-14 (15.96). nghost 4: 7.240e-13 to 1.212e-14 (59.7; momentum 35.5, at rounding). |
| P-F3a, absolute values within a factor 3 of mine | **FAILS, by my arithmetic**: I multiplied the collapse agent's relative numbers by 16 pi rho_b = 6 too much. With their normalisation (rms of delta, 1.178e-6) the fourth-order values agree with theirs to three digits (1.162e-10 and 7.29e-12 predicted from their 9.863e-5 and 6.186e-6); the sixth-order ones are 0.76 and 0.81 of theirs (another sixth-order stencil for second derivatives). The momentum residual being this small also fixes the sign and convention of u_i and of Ahat_ij. |
| P-F3a', finer file | nghost 3: HOLDS (1.16396e-10 against 1.16388e-10). nghost 4: **FAILS on the low side**: 8.04e-13 against 7.24e-13, a factor 1.11 where I said 1.5 to 6. The interpolation acts on psi and rho alike, so the linear constraint survives it; my estimate treated the two errors as independent. |
| P-F3b, contrast within 1 per cent for 0.1 <= k/(aH) <= 6 | **FAILS as run.** Largest deviation at the code's time: 4.8 per cent (32 cells), 3.6 (32 cells, half step), 2.2 (64 cells). At the code's own scale factor: 2.7, 3.3, 0.71 per cent. |
| P-F3c, phi within 1e-3; -9.2e-3 at 0.3 | The relative change at k/(aH) = 0.30 is -9.36e-3 (32), -9.33e-3 (64) against the table's -9.33e-3: HOLDS, and the draft's relative reading is refuted as foretold. "Within 1e-3 throughout" **FAILS** beyond k/(aH) = 1: 8e-3 (32 cells), 3.8e-4 up to 3 and 2e-2 at 6 (64 cells, the background's lag). |
| P-F3d, half step changes less than 1e-3, 64 against 32 less than 2e-3 | **FAILS**: 1.9e-2 and 2.5e-2. |
| P-F3e, history norm set by the step | HOLDS: largest value 5.3639e-6 for 32 and for 64 cells (equal to six digits), 6.680e-7 at half the step (8.03). |

Two causes, separated by the second analysis:
1. **The background at H_0 dt = 0.039.** The scale factor of the run is 1.19 per cent behind 1 + t at
   a = 120 (0.146 per cent at half the step, ratio 8.1): F1's growing lag at a larger step. I chose the
   step before F1 had shown that the lag grows with a. Comparing at the code's own scale factor removes
   it.
2. **The wave itself converges at second order.** At the code's scale factor the error falls from 0.79,
   1.7, 2.3, 2.7 per cent (32 cells; in k/(aH) below 0.3, 0.3 to 1, 1 to 3, 3 to 6) to 0.20, 0.42, 0.65,
   0.71 per cent (64 cells): factors 4.0, 4.0, 3.6, 3.8. The constraints of the initial slice converge
   at the order of the differences; the fluid and its coupling to the metric do not (the module takes
   cell averages for point values and averages the metric to the faces). The error is there from the
   first time units and is not a phase drift.
So the request's resolution rule (8 to 12 points per shortest wavelength) holds for the metric and not
for the fluid: 1 per cent on the contrast through re-entry needs about 64 cells per wavelength, and
about 45 for 2 per cent. For the F6 deck, r_m/28 at r_m is on the safe side of that for a profile
whose wavelength is about 2 r_m.

**P-F6s (start of the F6 deck).** First run orch-20261205-004458-9d282e7: KILLED for memory at 48 GB.
The proposed regions (half widths 22.9, 17.15, 8.525, 4.2125) give 1856 MeshBlocks of 16^3, not 687:
they cut through MeshBlocks, AthenaK refines every block a region touches and then the neighbours for
the 2:1 rule. (687 blocks times 16^3 is 2.8e6 cells, which is what the same regions give with
MeshBlocks of 8^3, 5496 of them.) At about 150 doubles per cell with ghosts that is 31 GB: too much for
a 40 GB card with the file on it. I changed my copy of the deck to regions that are the inner
2 x 2 x 2 MeshBlocks of the level above (half widths 23, 11.5, 5.75, 2.875): 288 MeshBlocks, 1.18e6
cells, finest spacing r_m/111 inside 0.29 r_m (the proposal wanted 0.43 r_m).
Second run orch-20261205-005011-c3a5340, 4 ranks, two steps: **HOLDS.** 288 MeshBlocks with both files.
Hamiltonian rms of the history at cycle 0: 5.15e-4 (64^3 file) against 1.54e-5 (256^3 file), a factor
33. Along the x axis per level (64^3 / 256^3 file): root 6.0e-4 / 5.7e-9; level 1 4.2e-4 / 1.6e-8;
level 2 8.5e-4 / 4.1e-9; level 3 3.0e-3 / 8.6e-6; level 4 5.0e-3 to 6.3e-3 / 4.4e-4 to 5.5e-4 (factor
11). In the collapse agent's normalisation the finest level is 0.14 (theirs 0.16) and 1.3e-2 (theirs
5.6e-3, from a centred patch with fourth-order differences). The 256^3 file has the spacing of level
2; on the two levels below it the residual is the kinks of the piecewise cubic seen by second
differences on a finer mesh. Speed on 4 ranks 3.1e4 to 4.3e4 cell updates per second in all.

**P-F1g (damping 0.5 instead of 0.02; run orch-20261205-004538-f4891d5): REFUTED.** Hamiltonian norm
over 16 pi rho at a = 2, 5, 10, 18, 30, 61, 100: 1.1e-7, 8.8e-8, 4.8e-7, 2.5e-6, 1.0e-5, 5.9e-5, 1.8e-4
with kappa1 = 0.02 and 1.5e-7, 6.2e-7, 2.1e-6, 4.8e-6, 9.1e-6, 2.1e-5, 3.5e-5 with 0.5: lower by 5 at
a = 100 (I said below 1e-7), higher before a = 30. The lapse does gain: alpha sqrt(chi) - 1 = -2.4e-6
(from -9.4e-5), alpha/a - 1 = -1.2e-5 (from -1.6e-4). The damping moves the error between the lapse
and the constraint; the step is the handle on both. At the F6 deck's step (2.9 times this one, error
times 24) the homogeneous Hamiltonian violation is then about 1e-4 of 16 pi rho at re-entry and 5e-4
at a = 61: harmless for a yes or no at 20 per cent, to be halved in step for a threshold.

**Yardsticks of decision 0083, prepared before any card run** (orch-20261205-005418... see the list
of runs in the report; values at t = 99 relative to the processor run c1): Y1 (step times 1 + 1e-12)
3.7e-12 (alpha-mean), 2.3e-12 (chi-mean), 4.5e-12 (rho-mean), 4.5e-14 (rhoa4-mean); Y2 (build without
contraction, run orch-20261205-004037-3b54cfc, whose driver I broke by editing it while it ran, after
the AthenaK run had ended with status 0) 1.1e-11, 9.0e-12, 1.8e-11, 3.8e-15. The card passes a column
with D <= 10 max(Y1, Y2) or D <= 1e-13.

**Card tasks enqueued at 18:55** (`enqueue_card.sh`, prefix 12-): four F6 chains of three segments
(above and below threshold from the 256^3 files, the same from the 64^3 files), the 8^3 deck of c1 for
decision 0083, and the draft's 32^3 F1. No card lane exists yet (pending since the morning).

## 2026-12-04 19:07 CST, entry 11: the card lane is open; prediction P-F6c for the 64^3 files

A correction: entry 10 names the yardstick run by a wrong, cut-off id. It is
orch-20261205-005459-726c1e9.

The card lane (job 24977995) opened at 18:30 and ends at 19:30. The F6 segments of 3000 s do not fit
into its rest, so I enqueued short ones (12-c1-0-f6-*: 12.5 and 10 minutes of AthenaK). The first,
above threshold from the 256^3 file, started at 19:01 (run orch-20261205-010120-9a8be80) and makes 5
steps per second, so a whole run to t = 60 takes about 9 minutes and not the 0.7 to 2.5 hours of P-F6.
At the time of writing it is at t = 35 with the lapse ratio at 0.20 and falling and no accepted
surface; nothing below is written with knowledge of how it ends, nor of any run from the 64^3 files.

**P-F6c (the same two runs from the 64^3 files, which start with a Hamiltonian residual 33 times
larger).** The yes or no is the same as from the 256^3 files for both amplitudes. The smallest lapse
ratio of the run below threshold differs by less than 10 per cent between the two files, and so does
the time of the first accepted surface above threshold, if there is one. Refuted by a different yes or
no or a larger difference; in that case the 64^3 files are unfit even for scouting.

## 2026-12-04 19:25 CST, entry 12: outcomes of F6 (four card runs), F1 on a card (8^3), P-F3f, F4; prediction P-F6e

**F6.** Card runs on gpua014 (A100, 40 GB), one card each, root 64^3 with four static levels (288
MeshBlocks of 16^3, 1.18e6 cells), t = 0 to 60 in 2672 steps, all ended with status 0 in one segment:

| Run | Id | Code time | Cell updates per second | Wall, with start and outputs | Card memory, peak | Host memory |
|---|---|---|---|---|---|---|
| above, 256^3 file | orch-20261205-010120-9a8be80 | 545 s | 5.78e6 | 556 s | 13.3 GiB | 2.65 GB |
| below, 256^3 file | orch-20261205-011023-5ad6e63 | 529 s | 5.96e6 | 538 s | 13.2 GiB | 2.65 GB |
| above, 64^3 file | orch-20261205-011033-3bf5dac | 535 s | 5.89e6 | 540 s | 13.3 GiB | 1.12 GB |
| below, 64^3 file | orch-20261205-011045-e8c2750 | 539 s | 5.85e6 | 544 s | 10.9 GiB | 1.12 GB |

3.15e9 cell updates and 0.15 card-hours per run. Analysis: orch-20261205-012010-35087dd (first run
alone: orch-20261205-011137-a0a8f1c). Figure f6.png, looked at: the lapse ratio of the two runs above
threshold falls without a turn to 0.027, that of the two runs below turns at t = 23 and is back at
0.92; the density maximum over the mean rises to 545 above and peaks at 10 near t = 31 below; the
curves from the 64^3 and the 256^3 files lie on each other in every panel but the constraint one; the
smallest Theta R/2 on the axis falls in a straight line from t = 18 and crosses zero just before
t = 60 above threshold and stays at 1.0 below; the last profile above threshold is negative between
x = 5.3 and 9.

| Clause | Outcome |
|---|---|
| P-F6, below: no surface, lapse returns | HOLDS. Finder: none in 70 calls. Lapse minimum over maximum (my reading of "centre over corner") dips to 0.594 at t = 23.0 and is 0.918 at t = 60. Density maximum over mean 10.2 at most, 1.80 at the end. No coordinate sphere on the axis is trapped (Theta R/2 >= 1.006). |
| P-F6, above: the finder accepts a surface between t = 17 and 60 | **FAILS as written: the finder accepts nothing** (70 calls, each ends "iteration limit reached without convergence of the mass"; its trial surface stays between radius 2.83 and 2.99, started from 3.0). **A trapped surface is there all the same, from t = 58**: the expansion of the outgoing rays of the coordinate spheres, computed from the slices along the x axis (R = x sqrt(gamma_yy), Theta = (2/R) dR/dl - 2 K_yy/gamma_yy), first turns negative in the slice t = 58.02 at x = 7.0 (areal radius 319) and at t = 60 is negative for 5.3 < x < 9.0 (areal radii 260 to 385; smallest Theta R/2 = -0.065 at x = 7.0). The outer zero gives R/2 = 190, against a horizon mass of 162 at re-entry (a = 18). The lapse ratio is 0.0268 and falling, the density 545 times the mean and rising, the largest Lorentz factor 1.08. |
| P-F6, cost 0.7 to 2.5 card-hours, below 16 GB | Time **FAILS on the low side**: 0.15 card-hours. I had counted the 7.6e9 cell updates of the proposed regions and 1e6 to 3e6 updates per second; the mesh is 2.4 times smaller and the card does 5.8e6. Memory HOLDS: 13.3 GiB. |
| P-F6c, 64^3 files | HOLDS. Same yes and no. Below: smallest lapse ratio 0.59419 against 0.59406. Above: lapse ratio at t = 60 0.02705 against 0.02680, first trapped slice the same (t = 58.02), smallest Theta R/2 -0.0643 against -0.0653. For a yes or no at these amplitudes the 64^3 file is enough; the start residual (33 times larger in the history norm) is forgotten. |

Three things found on the way:
1. **The horizon finder as the deck sets it cannot find this surface.** It starts every call from
   radius 3.0, inside the inner edge (5.3) of the trapped shell, and its flow moves the surface by 0.17
   in 400 iterations at t = 10 and by 0.01 at t = 57: the step falls with the proper size of the
   surface (areal radius 180 at coordinate radius 3). Its "mean expansion" column is the expansion
   times the area (1800 where mine is 0.0043 times 4.1e5). The finder is not part of C1; the fluid and
   the metric it reads are right as far as the axis check goes.
2. **The constraint history of these four runs is blank after t = 3**: the history norms leave out
   cells with chi below `<z4c> excise_chi` (default 1/16), and chi = 1/a^2 is below it everywhere
   from a = 4. The proposed deck lacks `excise_chi = 0.0` (my F1 to F4 decks have it); added to my
   copy now. From the slices on the x axis, the largest Hamiltonian residual over 16 pi times the mean
   density: above, 1.4e-4 (256^3 file; 1.5e-3 for 64^3) at the start, 1.6 (2.9) at t = 60 at x = 0.40,
   where the density is 545 times the mean, so 3e-3 to 5e-3 of the local source; below, 6e-5 (9e-4) at
   the start, 4.6e-2 (4.8e-2) at most and 3.1e-2 (3.5e-2) at the end, at x = 2.83, the edge of the
   finest level. Late in the run the violation is that of the mesh and not of the file.
3. **The horizon forms outside the finest level** (half width 2.875): on levels 3 and 2, spacing
   r_m/56 and r_m/28. The finest level sits on the lapse minimum. A threshold measurement should put
   the fine levels where the surface forms and run past t = 60, since at 1.2 delta_c the surface
   appears two time units before the end.

**F1 on a card, 8^3 (decision 0083).** Card run orch-20261205-005909-ea2b419 (36 s, 1.8e5 cell updates
per second on this tiny mesh), check orch-20261205-010044-b96c41e: D = 1.2e-14 (alpha-mean), 1.3e-14
(chi-mean), 6.8e-15 (rho-mean), 1.2e-15 (rhoa4-mean) against yardsticks of 3.7e-12 to 1.8e-11, and
exactly 0 for alpha-min, rho-max and D-min at t = 99 after 12672 steps: PASS. The cells of the card run
equal those of the processor run bit for bit here; only the sums differ. The draft's 32^3 run
(12-c1-2-f1-card32) is still in the queue.

**P-F3f (64 cells, half the step, to k/(aH) = 3): HOLDS.** Run orch-20261205-005652-24a18b2, analysis
orch-20261205-011527-c9663a0: contrast within 0.52 per cent of the table at the code's time (0.57 at
the code's scale factor; my number 0.7), phi within 2.4e-3, the background 4.2e-4 behind at a = 60. So
F3's 1 per cent clause holds with 64 cells per wavelength and H_0 dt = 0.02, through k/(aH) = 3.

**P-F4** (run orch-20261205-004028-eb71c76, 6 ranks, 18 MeshBlocks, completed; analysis of the first
5.4 units of k/(aH) orch-20261205-011711-6e406fc with the figure, looked at; the run's own f4.txt goes
to 6). Contrast against the table: 4.0 per cent at the code's time, 2.0 at the code's scale factor
(uniform 32 cells: 4.8 and 2.7): the 1 per cent clause **FAILS** as it does for the uniform run, for
the same two reasons. Against the uniform run: 7.1e-3, where I said 2e-3: **FAILS**; the refined half
is better resolved and the difference is the size of the truncation error it removes. Reflection: the
sine part (the part a refined half would make by breaking the mirror symmetry) grows to 3.9e-5 of the
cosine part, far below my 1e-3: HOLDS. **My harmonic measure is not valid on this mesh**: it reads
1e-2 on the first record, where the data are the interpolated initial data (the projection sums over
cells of two sizes, each half covering half a period, and is not exact for a cosine); its 4.8e-2 says
nothing. The inhomogeneous Hamiltonian residual starts at 3.1e-9 (uniform: 7.2e-13), the mark of the
level boundary, peaks at 3.7e-8 (uniform 3.3e-9) and is on the uniform run's curve from k/(aH) = 1.5.

**Queue.** The F6 chains each finished in their short segment, so I removed my thirteen remaining
segment tasks (12-c1-0-f6-b256-s0 and the twelve -s1, -s2, -s3), which would only have started and
ended.

**Prediction P-F6e (the run above threshold continued from its restart file at t = 60 to t = 90, the
finder started at radius 8; fluid excision off as before).** The run reaches t = 90. The trapped shell
on the axis stays and widens: smallest Theta R/2 below -0.3 at t = 90, outer zero between x = 9 and
12 with areal radius 450 to 800 (R/2 between 225 and 400). The finder still accepts nothing, its
trial surface staying within 0.05 of radius 8. Refuted if AthenaK stops before t = 90 (then the fluid
needs the excision the deck's comment foresees), if the shell closes again, or if the finder accepts.

## 2026-12-11 17:52 CST, entry 13: the independent review; what I changed; predictions P-R1 to P-R4

The review of 4aa4b7c80 said "merge after the listed fixes": 1 to 4 required, 5 to 9 recommended, and
three questions. I did all nine; none proved wrong on inspection. Every change is in
`athenak/src/pgen/nrpic/nrpic_cosmo.cpp`; `z4c_tasks.cpp` is not touched (answer (a), entry 14).
Read for them: `eos/primitive_solver_hyd.hpp:136-138`, `eos/primitive-solver/eos.hpp:420-440`,
`reset_floor.hpp:35-70` (a cell whose D is below dfloor*dthreshold is set to the floor with zero velocity,
`fail_conserved_floor` false: no message); `coordinates/coordinates.cpp:45-112` and `excision.cpp:30-60`
(with `excise = true` the default scheme `fixed` masks the Kerr-Schild ball r <= 1 at construction);
`mesh/mesh_refinement.cpp:69-71`, `bvals/prolong_prims.cpp:303-554` (only `is_gr` and `is_sr` branches:
a dynamical metric falls to the Newtonian conversion); `particles/nrpic_refine.cpp:225-252, 292-393`
(without particles `use_ppc` is false and a block no ladder keeps gets -1); `scalar_field_diag.cpp:126`;
`driver/driver.cpp:105` (the Driver's default integrator `rk2`, read after the generator); `main.cpp:362-381`
(`pmr` exists before the generator runs, on a restart too).

What changed (the path without `<mhd>` is textually the release's but for the line that names the pack,
which now stands above the restart return):
- **Above the restart return, with `<mhd>`** (fixes 8, 9, 2, 3, 4 and question (c)): the stops on
  particles, rk4, dyn_eos and gamma as before, and new ones: `<scalar_field>` with the fluid; `<z4c>
  chi_psi_power` not -4; `<coord> excise = true` with `excision_scheme = fixed`, or with `lapse`/`horizon`
  unless `<problem> fluid_excision = true`; `<mesh_refinement> prolong_primitives = true` on a refined
  mesh; `<particles_amr> ppc_refine > 0`. The integrator is read with the Driver's default (fix 7).
- **File size** (question (b)): with the fluid the reader stops before allocating when 152 bytes per file
  cell exceed `<problem> fluid_file_max_gb` (default 4: 256^3 = 2.55 GB passes, 512^3 = 20.4 GB stops).
- **Every MeshBlock cell** (fix 6): the fill kernel is a reduction now (same arithmetic, flattened index)
  that counts cells with a non-finite value among the 19, det(gt) <= 0 before the normalisation, alpha,
  psi or rho not positive; summed over ranks; one message from rank 0 with the five counts.
- **Tracer** (fixes 5 and 1): after the primitives kernel a reduction of min(rho - D) and min D over all
  cells and ranks. Stop if rho - D is not positive; stop if dfloor*dthreshold >= 1e-3 min D. Otherwise one
  line: the a at which the smallest D, falling as a^-3, meets the floor, and the a at which D/(rho - D)
  ~ s a^(3(gamma-1)) reaches 1e-3; a WARNING for either when 1 + hubble tlim (a at the end in conformal
  time, the lapse of every deck here) reaches it.

Build: serial processor build `.work/build_cpu_c1`, 119 s, no compiler message. The executable of
4aa4b7c80 is kept as `.work/prereview_4aa4b7c80/athena_cpu` (my temporary copy, to be deleted).

**P-R1 (stops, `t_stops.sh`, 37 cases).** The sixteen cases of entry 5 end as then, with the same first
message lines; their history files (smoke, file, file_finer, any_gamma, nofluid_flrw, nofluid_file1)
have the bytes of run orch-20261204-184353-44b61a9 (the same source in the cases that run). The 21 new
cases: each stop ends with status 1 and its own message (floor, rho_below_tracer, interp_rho, det_gt,
alpha_zero, nan_field, file_cap, excise_fixed, excise_lapse, prolong_prims, ppc_refine, chi_psi_power,
scalar_field, restart_rk4), each passing case with status 0 (floor_ok and tracer_warn with their
WARNING; excise_lapse_optin, smr, no_integrator, restart_write, restart_ok). Numbers: interp_rho counts
exactly 576 cells with rho <= 0 and none in the other four classes (the spike plane i = 10 of the 32^3
file is the outer point of the stencil of the root plane I = 4 alone, weight -1/16, value -83/16 of the
mean; 24 x 24 cells of that plane with ghosts); floor_ok gives a = 22.86 for the floor of 1e-13; the
smoke case prints a = 2.29e10 and 1e5 and no warning. Refuted by any other status, a missing message,
another count, or a changed history byte.

**P-R2 (bytes without `<mhd>`).** As P-B of entry 4: the nine release cases REGRESSION PASS with 46
items and none "other"; `byte_file_cases.py` east 12/12 and east_smr 9/9 identical. Refuted by one byte.

**P-R3 (F1, 8^3, processors).** `t_f1.sh` c1 and c2 with the new build: the three history files of each
have the bytes of run orch-20261205-002553-560a55e (built from the same source as 4aa4b7c80), and the
log has the tracer line and no warning. Refuted by one byte.

**P-R4 (file path with varying data).** The F4 deck (the 32-cell wave, a static level, every refined
cell interpolated) for 4 steps on one rank with the kept executable and the new one: every output file
identical (the fill kernel's arithmetic did not move when it became a reduction). Refuted by one byte.

## 2026-12-11 18:10 CST, entry 14: outcomes of P-R1 to P-R4; answers to the review's questions (a), (b), (c)

Processor lane 25195569, my runs pinned to cores 80-88 (`reg_run.sh`). Executable: the serial build of
d939610b0 (`.work/build_cpu_c1`); the scripts as of 2bc0dffb3.

**P-R1 (stops): HOLDS, after a fault of my test script.** First run orch-20261211-235317-3bc8f9a: all 37
cases ended with the expected status and their own message, and `t_stops.sh` still failed, because its
text for `interp_rho` read "1024 with rho <= 0" where the code printed 576. 576 is the count predicted
above (the 24 x 24 cells, ghosts included, of the root plane I = 4); I had typed the script's text before
doing that arithmetic and did not reconcile the two. Script corrected (2bc0dffb3), whole suite rerun:
orch-20261211-235648-ee783d8, "every case ended as expected", 37 of 37. Details (the same in both runs):
- data stops: interp_rho 576 cells with rho <= 0 and 0 in the four other classes; det_gt, alpha_zero and
  nan_field 4 cells each in their own class (the file cell (18, 6, 1) and its ghost images in three
  neighbouring MeshBlocks of the 2 x 2 x 2 mesh);
- rho_below_tracer: rho - D = -6.937e-4 (rho = 0.01 rho_ref, D = 0.5 rho_ref 0.01^(3/4), rho_ref = 0.1194);
  floor: 1e-11 against 1e-3 of D = 1.194e-9; file_cap: 0.00498 GB against 0.001;
- floor_ok prints a = 22.85 (I wrote 22.86: cbrt(11936.6) = 22.855, printed as 22.85) and the WARNING for
  tlim = 99; tracer_warn prints the share 0.0838 at a = 100 and its WARNING; the smoke case prints
  a = 2.285e10 and 1e5 and no warning;
- excise_lapse_optin, smr (15 MeshBlocks, one static level), no_integrator (rk2), restart_write and
  restart_ok end with status 0; restart_rk4 stops with the rk4 message before the first step (before
  this change a restart read the integrator only in the Driver and would have run rk4);
- the sixteen cases of entry 5 end with the same status and message text (paths aside) as in
  orch-20261204-184353-44b61a9, and the history files of smoke, file, file_finer, any_gamma,
  nofluid_flrw and nofluid_file1 (14 files) have that run's bytes.

**P-R2 (bytes without `<mhd>`): HOLDS.** orch-20261211-235323-cc0f3f3 (geo 2, boris 2, jeans 5, c1 5, c2 3,
c3 14, c4 4, c5 10 identical) and orch-20261211-235641-138832b (binary alone with 56 GB, as in entry 7: 1
identical): REGRESSION PASS, 46 items, none "other". orch-20261211-235308-4b09830: east 12/12, east_smr
9/9 identical.

**P-R3 (F1): HOLDS.** orch-20261211-235330-0d026bf, c1 (12672 steps) and c2 (25344 steps) on 8^3 cells:
all six history files have the bytes of orch-20261205-002553-560a55e; the log has the tracer line
(a = 2.285e10 to the floor, 1e5 to a share of 1e-3) and no warning; f1_analyse.py gives the ratios of
entry 8 (8.066 radiation part, 8.046 alpha sqrt(chi) and Hamiltonian norm).

**P-R4 (file path with varying data): data HOLDS, my clause on the whole files FAILS.** orch-20261211-
235357-7f0b6ca: F4 deck and F3 deck from the (64, 16, 16) file, 4 steps each with the executable of
4aa4b7c80 and that of d939610b0: 42 files compared, 18 identical, 24 identical after the parameter dump,
none different. The dumps differ by one line, `fluid_file_max_gb = 4  # Default value added at run time`,
which the new cap adds to every fluid run from a file; I did not think of it when I wrote "every output
file identical". The fill kernel's arithmetic did not move when it became a reduction.

**Card build.** `.work/build_gpu_c1` rebuilt from d939610b0 on the processor lane (74 s, nrpic_cosmo.cpp
and the link, no message). No card lane was open; nothing was run on a card. No queued task used that
executable.

**Answers to the review's questions.**

(a) *Does any byte baseline on `delta/port` cover the constraint outputs that the z4c_tasks.cpp change
alters?* No (searched on origin/delta/port at 3fa6bd9c7). The release suite, `regress_v04.py`, runs geo,
boris, dep, east, os, jeans, binary and c1 to c5: none has `<mhd>` with `<z4c>` (east, os, c4 have
`<z4c>` with particles; jeans and binary are Newtonian `<hydro>`; dep, c2, c3, c5 have `<adm>`; geo,
boris, c1 no metric block). AthenaK's own test suite (`athenak/tst`) runs `dyn_grmhd` only on `<adm>`
(lwave_dyngrmhd, mub1_dyngrmhd, st_tab_dyngrmhd), where `Z4c::ADMConstraints_` is no task, and Z4c only
without a fluid (lwave_z4c, lwave_z4c_bc, z4c_boosted). The five decks of the branch with both blocks are
`athenak/inputs/dyn_grmhd/kadath_bns.athinput`, `sgrid_bns_amr.athinput` (upstream examples, never run
here), `problems/tests/fluid_tov_z4c.athinput`, the collapse agent's `decks/f6_peak.athinput` and
`member/member_p1e-2_peak0.athinput`. None has a byte record: `member/SHA256SUMS` lists input files,
and the run manifests of `fluid_tov_z4c` (core-20261115-161726-0656925, scouting) are no baseline. One
quoted number moves: `tracks/core/interfaces/collisions.md` section 12 gives that smoke run's Hamiltonian
norm as "8.4e-4 -> 1.5e-4"; the first value is taken before any step and stays, the second is now taken
with the source at the new time level. I did not rerun it (it needs a build with
`PROBLEM=dyn_grmhd/dyngr_tov`). No code change; the answer is in the interface text, section 11.

(b) *File size.* A cap, not only a note: `<problem> fluid_file_max_gb` (default 4) stops before anything
is allocated, with the size, the cell numbers and the key in the message (case file_cap). 256^3 (2.55 GB)
passes, 512^3 (20.4 GB) needs the key raised. Interface text sections 2, 8, 11.

(c) *Fluid with a scalar field.* Nothing in the interface text or in the request says it is meant to
work, and section 7 leaves the scalar field out of the constraint fix; `<scalar_field>` with `<mhd>` now
stops (case scalar_field). The scalar field with particles and without `<mhd>` (e.g.
`problems/scalar/flrw_dust_field.athinput`) is not touched.

**Temporary files.** `.work/prereview_4aa4b7c80/` (the kept executable, launcher outputs and this
draft) is mine and is deleted after this entry is committed.
