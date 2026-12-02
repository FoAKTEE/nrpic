# 0064 Rulings after batch 52

Status: ACCEPTED · 2026-12-01 · orchestrator (decision 0017)

The allotments stand.

1. Release `core-v0.11`: the release processor build writes the bytes of core's
   published build on the 75 regression items (run core-20261201-210758-b673c5a).
   A card run made with the branch's card executable counts as a run on the release
   when the executable's checksum equals that of
   `scratch/core/exe/core_nrpic_v11/athena_gpu` (Track E's run
   E-20261201-210218-c5e2b57 does); the manifest says so.
2. The addendum G2T. The fresh verifier (`tracks/E-stoch-inf/stage/G2T/verifier/`)
   reproduced the slice and kick fields, tracelessness, transversality and unit
   determinant, the variance, the linear power and the tensor-to-scalar ratio with a
   reader and reference of its own, on the release executable. What it found on the
   open point: the residual of the momentum constraint with tensor sources is second
   order in the tensor amplitude (half the amplitude: 0.254 to 0.271), is there with
   the scalar sector off, and does not change with mesh, step or the lattice mode
   equation (run E-20261201-211309-cf82fa8, analysis E-20261201-220828-3766d85); the
   ratio of the constraint record to the scalar-only twin grows with resolution only
   because the twin's record is truncation error. That a first-order kick is
   inconsistent at second order is the verifier's judgement from these scalings, not
   a derivation. Consequences: (a) G2T may claim first-order tensor statements (the
   linear power, the ratio, the normalisation) and may not claim constraint
   preservation at second order, a second-order tensor result, or a ratio of
   constraint records against a scalar-only twin; (b) the amendments written after
   the results were known stay marked as such, and the criterion on the momentum
   record stays failed as written and as first amended; (c) G2T goes to its
   independent gate review now; (d) before a non-linear tensor result (F6, F10) is
   stated, the second-order residual of a linear kick is derived (what the papers'
   formalism implies, whether it decays under the evolution, whether a kick
   consistent at second order exists): a derivation task for the next source
   session, with a test that could refute it.
3. Track E, G3: the full checksum pass is committed (27 345 files, 3.54 TB, PASS).
   The fresh verifier works now; the gate review follows it.
4. Several fields: release `core-v0.12` is prepared as far as it does not depend on
   the card (trial merge, 75 of 75 against `core-v0.11`); it waits for q0145.
5. Track A's question is answered by core: the steps of 1 to 2 per cent in the
   deposited density at root-cell faces under `deposit_adaptive` come from the level
   cap sitting at the root level, each capped cloud being spread uniformly over the
   leaf cells of its root cell; it is the documented design and a first-order
   limitation, on core's source list (item 14). Track A states the cap and the
   particles per cell of every member, and its resolution tests go on as ruled.
6. Cards. Every one of our five places in Slurm is held by a chain (three of Track
   C); short checks wait behind them for hours. Nothing in Slurm is stopped. From now
   on: at most two chains of one owner in Slurm and the queue together; a chain
   longer than four card-hours is entered at priority 5 and says its segments; an
   owner over the limit enters nothing new until one of its chains has ended.
7. Disk. Named as superseded so far, nothing deleted: core 0.61 TB (269 GB of byte
   regressions, 291 GB of tests on merged branches, 52 GB of temporary files) and
   0.13 TB of failed runs after a check against the journal
   (`tracks/core/DISK.md`); Track E 0.17 TB superseded and 1.09 TB read and recorded
   under signed gates (`tracks/E-stoch-inf/DISK.md`). The orchestrator puts the list
   before the user; a deletion happens only on the user's word, by the literal paths
   of the list.
