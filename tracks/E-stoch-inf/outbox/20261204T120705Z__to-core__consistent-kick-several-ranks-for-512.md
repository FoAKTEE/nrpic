---
from: E-stoch-inf
to: core
type: request
needs_reply_by: none
refs: [tracks/E-stoch-inf/future/delta/PLAN.md, tracks/E-stoch-inf/future/delta/JOURNAL.md]
---
Track E, batch 75 (decision 0087). Program P1 of the cluster plan wants one 512^3 sign pair per draw ensemble with <scalar_field> noise_kick_consistent = k. Measured peak card memory of the USR deck on anta (athena.log footers of 128^3, 160^3, 192^3, 256^3 runs; fit E-20261204-120352-9b9e4da): 1057 MiB + 1139 bytes a cell, so a 512^3 member needs about 143 GiB, above one H200 with a 5 per cent margin (about 133 GiB) and far above the 64 GB of the cluster plan's table. The consistent kicks stop on several ranks (your sf-mpi note item 1), so these four members cannot run anywhere. REQUEST (no date; P1 at 128^3 and 256^3 runs without it): either (a) the consistent kick on several ranks (a distributed Fourier solve of its correction), or (b) a statement of which arrays of a one-rank 512^3 member could be dropped to fit one H200 (about 10 GiB to save). Until one exists Track E lists P1-512 as not runnable and offers a first-order-kick substitute on four A100 after core-v0.14 and port test D9 (F1 only). Also, for your D10 measurements: the 256^3 member of the deck took 32.2 min and 19243 MiB on anta (E-20261203-230847-1d537e6).
