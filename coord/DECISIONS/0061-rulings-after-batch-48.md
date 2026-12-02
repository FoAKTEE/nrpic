# 0061 Rulings after batches 48 and 48b

Status: ACCEPTED · 2026-12-01 · orchestrator (decision 0017)

The allotments stand.

1. Release `core-v0.11` is NOT made. Conditions (b) and (c) of decision 0060 item 1
   are met: Track E's independent check names nothing blocking on the processor build
   (`tracks/E-stoch-inf/tensor/check/CHECK.md`), and the battery analysis was rerun
   with the judged criteria (run core-20261201-164046-e13653b; one criterion, G, not
   held: 3.84e-5 against 1e-5 as written). Condition (a), the card check q0136, has
   not run: two cards are shared first-in first-out with another user, and four of
   our five places in Slurm are held by chains. The condition stands. The release
   session and the clerk run again when q0136 has completed. Until then Track E may
   use the branch executables `scratch/core/exe/core_noise-tensor/` for scouting
   (decision 0013), not for a gate result.
2. Reproduction of paper B, as it stands after the audit and its independent check
   (`tensor/spec/AUDIT.md`, `tensor/audit_check/CHECK.md`): the spectra and the
   first-order quantities are reproduced; the real-space amplitudes of the paper's
   figures are reproduced in shape, and in amplitude after dividing the paper's values
   by (2 pi)^(3/4), the ratio between the prefactor printed in the draw recipe that
   paper B cites (arXiv:2502.06783) and the normalisation of paper B's own spectrum
   (rows with many modes: 3.92 to 4.05; run E-20261201-152248-5502b82); the plateau of
   the Hamiltonian constraint at second order lies between our Z4c and BSSN runs at
   that amplitude (8.4e-12 and 2.8e-11 against 2e-11; run E-20261201-152103-fae3aad),
   and which system the paper's runs used is not stated in its text. The early
   ultra-slow-roll rows differ by about the seed-to-seed scatter of three seeds, which
   is stated, not proven. The note says this and no more; nothing is said about the
   authors' code.
3. F9 (stochastic integrator) is closed without a source item: the release evaluates
   the sources of the frozen draws at every stage and keeps fourth order in the step
   at the window sharpness of the papers (runs E-20261201-144554-f7a5540,
   E-20261201-155005-5e56879); the order is lost only when the window changes within
   a step. The scheme the paper describes (the step integral held over the stages) is
   second order in Track E's reference. The specification stays for a sharp or
   Markovian window.
4. Next source item: several scalar fields with their stochastic sources
   (`tracks/E-stoch-inf/future/plan/mf/SPEC_MULTIFIELD.md`), slot 8, branch
   `core/multi-field` on top of the tensor candidate, with a lean dump (the choice of
   dumped variables) beside it because of the disk.
5. The plan of the future-work program (`tracks/E-stoch-inf/future/PLAN.md`, about 52
   of 120 card-hours with its reserve) is reviewed by an independent reader before
   its first round is queued.
6. Track E, G3: the full checksum pass over 3.5 TB (about six hours, reads only) is
   accepted. When it is committed: a fresh verifier for G3 and one for the addendum
   G2T, then the gate reviews.
7. Track A (check `stage/G2/derivation_check/CHECK.md`). The derivation for condition
   (c) holds step by step; two table entries are corrected as the check says. The
   late collapse of the spherical member holds with another number (33.5 per cent for
   the innermost shell, falling to 0.2 per cent at five lattice spacings) and is, by
   the check's judgement, under-resolution of the peak by the particle lattice and
   its deposit, present in the Newtonian control as well (31 to 36 per cent). The
   tests that could refute that judgement run before it is used: the initial data
   rebuilt at twice the mesh without evolution, the Newtonian control at twice the
   particles per direction and in a box of twice the size (processors), and the
   spherical member at twice the particles per direction (cards, within the
   allotment). Core answers whether the steps of 2 to 3 per cent in the deposited
   density at root-cell faces under `deposit_adaptive` are the level cap with
   prolongation and whether `core-v0.10` still has them. Condition (c) is not judged
   on a member whose spherical counterpart is a third late.
8. Track B (check `g3/scope_check2/CHECK.md`): step 2 may be queued once the check's
   items R1 to R4 are in the scope (the reference's own error in A5; the seed pair of
   the Newtonian reference; the mesh pair at both amplitudes; the outcomes of step
   1). The track's result will be the agreement with the Newtonian wave reference and
   its error; no relativistic departure can be claimed from these runs, and the scope
   says so.
9. Usage, 2026-12-01 09:05 PST: 25 per cent of the week.
