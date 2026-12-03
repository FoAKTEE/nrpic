# Handoff: `core/union-v13` and `core/noise-draws` (batch 69, slot `wt/core-s3`)

For a reader with no memory. Two branches were made in one session on 2026-12-02.

1. `core/union-v13` (pushed): core/nrpic + main + tracks-acf + defects + kick-order2 +
   kick-family + tt2-ensemble, one conflict (`tracks/core/DISK.md`), none in source. Tested:
   75 of 75 regression items identical to core-v0.12; one example deck per branch byte for
   byte against that branch's published executable. Read `tracks/core/UNION-v13.md`: its
   section 4 lists what a release session still has to do (card checks q0156, q0163, q0167,
   q0168 are the lead's to judge; card, threaded and MPI builds; the other regressions).
2. `core/noise-draws` (pushed, on top of the union): `<scalar_field> noise_draws = pair |
   independent`. Read `tracks/core/interfaces/noise_draws.md` (what it does, what is tested by
   run, what is not) and `tracks/core/JOURNAL-noise-draws.md` (derivation in entry 2, two
   failures on the way in entry 5, outcomes in entries 6, 7, 9).
   Executables: `/data/haiyangw/nrpic/scratch/core/exe/core_noise-draws/` (READY).

Pending, not waited for:
- q0171 `core-nd-card` (priority 2): the card check. When it has run: close its run with
  `harness/bin/nrpic-run finish <run id>`, then, registered,
  `python3 tracks/core/analysis/noise_draws/nd_card.py '$NRPIC_RUN_DIR' --card <its output
  directory> --proc /data/haiyangw/nrpic/scratch/core/core-20261202-214547-30ca8ce`; rule and
  prediction in journal entry 8. Keep the twins' directory until then.

Open by decision, not by oversight: `noise_level = 2` with two draws (stopped); several
fields against a twin; the mean reference with two draws against seed means; a second agent's
check. No local run of this session is still running; nothing was deleted.
