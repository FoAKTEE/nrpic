# stage/G2/derivation_check - independent check of condition (c)'s derivation and of P0X (decision 0059 item 4)

Helper package of A-emd-pbh, batch 48b, 2026-12-01. Checks, from the artefacts and with readers of its own,
(1) stage/G2/DERIVATION_C.md (the first-order GR/Newton lag of a spherical dust collapse, c1 = 18/25 + 27/(50 eps_i^2)
+ 4 eps_i^2/25 - 2/5) and (2) the P0X statement that the spherical member P0L collapses 27-34 per cent later than
the exact LTB evolution of its own initial slice (run A-20261201-125233-f505653 part 1).

Result: CHECK.md (verdict per step, numbers beside the lead's, figures). In one line: the derivation agrees; the
lateness holds with another number (33.5 per cent for the first-crossing shell), is confined to the inner three
lattice spacings, and is matched by the Newtonian control of the same particles (31-36 per cent late), so the code's
spherical pair gives c = 0.99-1.07, not 1.2-1.3.

## Contents

| path | what |
|---|---|
| CHECK.md | the check: part 1 step table, part 2 (clock, LTB map, crossing criterion, shells, Newtonian control, causes and the cheapest refuting tests), what is not done |
| JOURNAL.md | predictions (06:20 PST, before any run), the record of the dry runs, outcomes |
| scripts/c1_check.py | sympy series of the GR and Newtonian central-element data maps, cycloid vs Raychaudhuri integration, finite-amplitude c, measured c from DERIVATION_C.md's table; fig_c1_check |
| scripts/p0l_check.py | own reader: initial slice -> per-shell Misner-Sharp mass, LTB energy, crunch and bang times (Fourier interpolation of fields.bin); central element with three densities; P0L's clocks, trajectories (areal radius, own proper time, passage, felt mass, turnaround), central-cell Jacobian; optional Newtonian control's snapshots; fig_p0l_shells, fig_p0l_centre |
| scripts/figstyle.py | copy of python/nrpic/figstyle.py |
| figures/*.png | copies of the figures of the registered runs below (looked at) |

## Runs (registered, processors, no card time)

| run | what | cores |
|---|---|---|
| A-20261201-142451-ca57a5d | c1_check.py | 1 |
| A-20261201-142506-b190f2d | p0l_check.py on P0L, its initial data, N-P0 | 2 |
| A-20261201-142716-8307a10 | same reader with the shells' coordinate distance and areal radius at t = 20, 60, 80, 88 added (all other numbers identical to b190f2d) | 2 |
Outputs: scratch/A-emd-pbh/<run_id>/ (c1_check.json, p0l_check.json, figures, sha256sums.txt). Inputs read
(read-only): scratch/A-emd-pbh/A-20261122-235305-4ea0aa5 (P0L: peak.nrpic.hst, peak.traj.bin, peak.trajmet.bin,
tab/peak.tmunu_E.00000.tab), scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3 (fields.bin, particles_track.nrp,
track.json), scratch/A-emd-pbh/A-20261201-125233-f505653/N-P0 (peak.part.*.bin).

## How to rerun

From the worktree root, with the worktree's .venv (sympy, scipy, matplotlib):

    harness/bin/nrpic-run submit --kind scouting --gate G2 --package tracks/A-emd-pbh/stage/G2/derivation_check \
      --cores 1 --purpose "..." -- python3 tracks/A-emd-pbh/stage/G2/derivation_check/scripts/c1_check.py --out '$NRPIC_RUN_DIR'
    harness/bin/nrpic-run submit --kind scouting --gate G2 --package tracks/A-emd-pbh/stage/G2/derivation_check \
      --cores 2 --purpose "..." -- python3 tracks/A-emd-pbh/stage/G2/derivation_check/scripts/p0l_check.py \
      --run /data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261122-235305-4ea0aa5 \
      --id /data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261120-223123-f436c39/P0_mu0.3 \
      --newton /data/haiyangw/nrpic/scratch/A-emd-pbh/A-20261201-125233-f505653/N-P0 --out '$NRPIC_RUN_DIR'

Each takes under two minutes.

## Requests

To the lead of A-emd-pbh (this package does not edit the lead's files):
1. DERIVATION_C.md section 1 / 6 table: S1L's measured c from the printed numbers is 1.14-1.57 (1.06 not
   reproducible); S1L-q's 1.45-1.78 uses the interpolated 34.99, the printed bracket gives 1.39-1.86 - say which.
2. P0X (periodic_threshold JOURNAL 04:55 and 05:14, DERIVATION_C.md section 7, OPEN.md row (c)): replace "27-34 per
   cent" by 33.5 per cent for the first-crossing shell (r0 = 0.30, tau 75.87 against 56.83; 23.5 per cent for
   r0 = 0.60); drop "compressed 1e4-fold" (the coordinate Jacobian's magnitude is not compression: R = 2.5 R0 at
   t = 80); replace "0.67 + 0.53-0.65 = 1.2-1.3" by the measured code pair 0.99-1.07 (N-P0 read here: (4.863, 5.041]
   t_H, which refutes the N-P0 prediction [3.4, 4.2]); and note that B is 16-17 per cent later than the continuum data
   because psi was solved with the smoothed deposit.
3. Condition (c): with the code pair at ~1.0, the triaxial excess to explain is 0.1-0.5 (against S1L's 1.14-1.57),
   and ~0.36 of the spherical 1.0 is the deposit smoothing inside the GR initial-data solve (a numerical, not
   physical, part of the lag). The cheapest tests that can refute these readings are in CHECK.md section 2.6
   (GR initial data at n = 128 without evolution; Newtonian control at 2x particles; Newtonian control in a 2L box).
To core (through the lead, decision 0059 item 4 "posted to core"):
4. P0L (v0.6, deposit_adaptive with deposit_ppc 2, CIC, two binomial passes with compensation, four static levels):
   the deposited E at t = 0 differs from the initial-data solve's deposit of the same particles (1.4442 against
   1.4512 rho_m at the peak) and shows steps of 2-3 per cent at the root-cell faces on the finer levels (tab
   tmunu_E at t = 0). Is this the level cap at the root level plus prolongation, and does core-v0.10 still do it?
5. The late collapse is a resolution effect of the particle lattice at the peak in both codes as far as these
   outputs show; whether the GR evolution converges to LTB needs P0L at 2x particles per direction (a card run);
   that belongs to core's gate as well as to the track's.
