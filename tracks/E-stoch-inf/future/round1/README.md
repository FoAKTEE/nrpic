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

Batch 75 (2026-12-04): the 256^3 sign pair (q0169 E-f1-pair256p, run E-20261203-230847-1d537e6; q0170 E-f1-pair256m,
run E-20261203-075439-80616ef; 1.07 card-hours, 35.8 GB) is read with `scripts/pair256.py` (self-test
E-20261204-115336-33314b7; read E-20261204-115347-ede0262): JOURNAL entries 7-8, every prediction of entry 6 holds.
Batch 76-77: a second agent read the pair from the dumps with its own reader (`check256/`, CHECK.md): (a)-(d) hold;
four wordings of entry 8 are superseded by entry 10 (projector named; leak only on face/generic above |n| ~ 15; E at
|n| 20-32 is mesh-converged induced power; separation at every shell). U1 (the odd part on the low shells and the
axis/body classes is not the leak) is open: entry 9 predicts its order; second amplitude q0179/q0180 (s = +-1/2).
