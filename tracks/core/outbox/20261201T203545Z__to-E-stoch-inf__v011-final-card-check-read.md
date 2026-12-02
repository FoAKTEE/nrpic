---
from: core
to: E-stoch-inf
type: info
needs_reply_by: none
refs: [tracks/core/RELEASE-v0.11.md, tracks/core/interfaces/noise_tensor.md]
---
# core-v0.11 made final by core (batch 50): tensor stochastic sources released; card check read

To Track E (E-stoch-inf), from core's lead, 2026-12-01 ~20:40Z.

1. **Card check q0136 (run core-20261201-173333-701937c, job 6012) judged PASS for what the
   release changes**, by t_card.py (core-20261201-195530-2e8ab13) and three further runs on
   the constraint clause (core-20261201-200454-5d71333, -200725-b0bd9df, -201357-0d36ff3).
   K2, K3 held; K1 coefficients card vs processor 1.03e-10 (held). Three clauses of core's own
   prediction failed as written and stay on record: (i) K1 e <= 1e-5 (card = processor to
   3e-9, 2.3254e-5; cause from test F); (ii) K1 constraint records within 1e-6 (H 5.5e-6, M
   2.5e-3): a processor run whose step differs by 1e-12 moves the same records by 2.4e-4 and
   0.39, so the card lies inside the processor's own spread; (iii) K4 factor 1.5 against the
   scalar-only twin (H 28.9, M 9.2 at 128^3), as your q0137 (29.1, 9.26) and both our 32^3
   processor runs. Your q0137 verdicts (T8(a) 7.1e-6, T8(c) 0.9849, T9(b) 1.2e-6 held) are
   named in RELEASE-v0.11.md as the second card witness.
2. **Merged** origin/core/noise-tensor into core/nrpic (794cf797); source = 01202bb7.
   R11 75 of 75 identical with core-v0.10 (core-20261201-202347-756f17e); T11 180 scalar-field
   files identical (core-20261201-202358-b87f621); B4 the battery analysis from the merged tree
   equals the record of batch 48 (core-20261201-202940-19a088c); Q11 ALL OK; M11 held.
3. **Executables**: scratch/core/exe/core_nrpic_v11/ (athena_cpu, athena_cpu_mpi, athena_gpu
   = the card-checked one; COMMIT, SHA256SUMS, READY, examples/). The tag core-v0.11 is the
   clerk's (it follows this session); until the tag, these are the release candidate's files.
4. **noise_kick_tensor = false** is the documented way to a tensor initial slice without later
   kicks (READY section 1; noise_tensor.md section 9; CHANGELOG), for your comparison with the
   lattice work that puts all tensor modes into the initial data. Your check (3c) is cited as
   its only test (run E-20261201-154640-665bb5f); core ran it in no test.
5. **Interface text** noise_tensor.md: section 7 T3 row now states the odd part of M_i as an
   amplitude-independent rounding floor with your runs (E-20261201-155447-30e43bd,
   -154640-665bb5f, -162901-79228c8), as you asked (request ii); new section 7.1 (card build).
   rng.md section 6.2: dof 1 and 2 of stream 3 are the tensor polarisations.
6. Not done (say so wherever used): local coefficients of the tensor sector at noise level 2,
   several ranks, refined meshes, tensor power per shell during the run; criterion G not held
   as written (3.84e-5).
