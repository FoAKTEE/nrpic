# future/round1: first round of the future-work programme after the plan review

Lead of E, batch 49 (2026-12-01). Order and criteria: `../PLAN.md` section 6 (A-order, A-B1). Predictions before any
run: `JOURNAL.md` entry 1. Decks: `inputs/sr128_s.athinput`, `inputs/usr128_s.athinput` (tensor/check's 128^3 decks
without the tensor keys, so that release core-v0.10 accepts them); lists `inputs/*.list` (format of gpu_batch.sh).

| Label | List | Executable | What | Card-h expected (requested) | Disk |
|---|---|---|---|---|---|
| E-f1-amp128 | f1_amp128.list | release v0.10 card build | F1-a1 amplitude pair, SR and USR, 128^3 | 0.14 (0.4) | 11 GB |
| E-f3c-seeds128 | f3c_seeds128.list | release v0.10 card build | F3-c, four USR seeds, 11 dumps | 0.15 (0.4) | 24 GB |
| E-f1-mesh256s | f1_mesh256s.list | release v0.10 card build | F1-a3 mesh leg, USR 256^3, nmax2 1024, s = 1 | 0.6 (1.0) | 18 GB |
| E-f1t-half128 | f1t_half128.list | branch core_noise-tensor (scouting) | F1 tensor-on at s = 1/2 | 0.08 (0.3) | 6 GB |
| (next) E-f1-mesh256h | f1_mesh256h.list | release v0.10 card build | F1-a3 mesh leg, s = 1/2 | 0.6 (1.0) | 18 GB |

Disk: all on /data (94 per cent full, 7 TB free); the round writes about 77 GB with the next entry. Readers: F1 with
`../../tensor/check/tt_power.py` and a pair reader to be written (Q per shell, direction classes); F3-c with
`../plan/f3/momsplit.py`.
