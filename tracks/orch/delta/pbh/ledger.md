# Numerical ledger of the working paper

One row per number in `main.tex`: where it comes from. Registered runs: `tracks/orch/runs/<id>/
manifest.json` (branch delta/port, or delta/prod for the production queue). Hand runs: the journal
entry of `tracks/orch/delta/JOURNAL.md` that holds them.

| Number in the text | Value | Source |
|---|---|---|
| MeshBlock 64^3 vs 32^3: speed | 7-9 % faster (Z4c 128^3, 256^3; stochastic 128^3) | orch-20261204-125502-b09c39b |
| MeshBlock 64^3 vs 32^3: card memory | 30-34 % less | orch-20261204-125502-b09c39b |
| Stochastic 256^3 with 32^3 blocks | does not fit a 40 GB A100 (abort at 39.5 GB) | orch-20261204-125502-b09c39b |
| Member cost, inflection deck, 128^3 | 856 cycles, 103 s, 1.78e7 zc/s | orch-20261204-130129-ec8232c |
| Member cost, 192^3 | 1284 cycles, 505 s | orch-20261204-130129-ec8232c |
| Member cost, 256^3 | 600 cycles in 554 s, 1.84e7 zc/s (projected 26 min whole) | orch-20261204-130129-ec8232c |
| Weak scaling, 8 cards one node | efficiency 1.02 | hand run, journal entry 14 |
| Weak scaling, two 4-card nodes | efficiency 0.92 | hand run, journal entry 17 |
| Eight members at once on one node | 1.765e7-1.780e7 zc/s each (alone 1.78e7) | orch-20261204-134321-8eaf18b ... -134350-91a3790 (delta/prod) |
