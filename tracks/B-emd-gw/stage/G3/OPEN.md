# What G3 of B-emd-gw still lacks (lead of batch 72, 2026-12-02 19:45 PST)

Criteria: `../../scope/SCOPE_G3.md` section 10 (G3-1 .. G3-8, amended A5, A7, A11, A12, A13) and
the charter items C1-C19 of `CHECKLIST.md`. Rulings: decision 0082 item 2 (G3-5 of M64a quoted failed;
the Newtonian 64^3 PM leg approved). Readings of this batch: `../../g3/step2/JOURNAL.md` 19:00
(predictions), 19:07 (budget prediction), 19:40 (outcomes).

Card-hours measured toward G3 (decision 0051 allows 60): step 1 0.80; L1 0.77, L4 0.21, M64a 0.04;
A2 0.84 (q0157); M64b + S2b + S2a 0.43 (q0158); **M8 13.82** (q0127, sacct ElapsedRaw of jobs
6002-6115, 17 segments). Sum **16.91 card-h of 60**. Nothing of this owner is in the queue or in Slurm.

| Item | What it needs | State on 2026-12-02 19:45 PST | Runs / queue | Card-h still |
|---|---|---|---|---|
| G3-1 particle number | h_B(8)/h_B(1 ppc) within 0.99-1.01 at a = 49-132 | HOLDS at 0.014 (1e-5, RE1) and 0.028 (0.99941-1.000001, A2); at 256^3 too: M8/q0060 within 1.0e-4 at 21 dumps to a = 132 (K2, B-20261203-030511-ac62c8b) | done | 0 |
| G3-2 mesh at 8 ppc | M8/q0107 within 0.97-1.03 to a = 132 | **HOLDS**: 1.0119, 1.0110, 0.9982 at a = 64, 100, 132.25; largest deviation 0.0212 (a = 121); 0.9899 at a = 143 (B-20261203-030511-ac62c8b, m8_final.png) | done | 0 |
| G3-3 shift | quoted beside every late number | eta leg at most 0.0017; shift presence after a ~ 30 not measured (CHECK.md B2) | none | 0 |
| G3-4 lapse | L1-L4 | read (batch 60) | done | 0 |
| G3-5 constraints | Mr <= 0.10 at a = 132 in every production member at 8 ppc (section 5, A6) | holds: q0107 0.057, A2 0.058, M64b 0.077, **M8 0.040**; **M64a 0.103 FAILED AS WRITTEN** (64^3; decision 0082 item 2: quoted with its number, no further member; it enters the a = 66 mesh term only) | done | 0 |
| G3-6 Delta R with e (A12) | e = sqrt(e_N^2 + e_M^2 + e_seed^2 + e_ref^2) | e = 0.045, 0.017, 0.011, 0.021, 0.062 at a = 16-66; |Delta R| > e at a = 25 (1.03 e) and 32 (2.4 e) in both seeds; with M8's 128/256 term beside it a = 25 is covered (0.98 e_m8), a = 32 is not (1.66 e_m8). Missing: the Newtonian particle-mesh term e_pm of the reference | **PM leg B-20261203-030147-148a354 running** on processors (two members, one core each, about 13 h, from 19:01 PST); predictions PM-a..c (journal 19:00) | 0 |
| G3-7 first source (item 8) | F256 for F1, F2 | not entered (decision 0080 item 4: nothing new in the queue this batch) | chain, priority 5, --keep-rst 3, about 0.12 TiB, when allowed | 6-9 |
| G3-8 literature | sigma^(7/2) law at equal stage; 0.014 band against the near-field estimate | not done; processors on existing dumps | none | 0 |
| K3 (halo counts, M8 against q0060) | FoF at a = 64-132 on 2^27 particles | NOT READ: B-20261203-030028-e16f186 did not end one catalogue in 40 min (per-halo loop over 1.3e8 labels [JUDGEMENT]); stopped or left as HANDOFF says | a catalogue routine that sorts labels once, then rerun (processors, 2 cores) | 0 |
| C3 comparison with literature | as G3-8; R5 (A13) | partly | - | 0 |
| C5, C11-C13 figures | main result (Delta R with e), robustness, literature | budget_m8.png (B-20261203-033830-2d9aff0) is the current draft of the main figure; m8_final.png the mesh figure | - | 0 |
| C6 ledger | numbers with run ids | not started for G3 | - | 0 |
| C7 three-way convergence of the pancake waves | F256 with the 64/128 members | waits for F256 | as G3-7 | (in G3-7) |
| C8 when corrections become significant | X(a) of A12 with R5 beside it | X(a) = max(e, |Delta R| + e): 0.045, 0.035, 0.037, 0.021, 0.062 at a = 16-66 (seed 1, e of A12); PM term missing | after the PM leg | - |
| C16 schematics | parameter space, architecture, timeline for G3 | not drawn | - | 0 |
| C17 note | G3 section | not written | - | 0 |
| C18 verifier | a fresh verifier of the G3 numbers | possible now for steps 1-3 (every card member read) | - | 0 |
| C1 scan complete | steps 1-3 of A10 and F256 | steps 1, 2 and the M8 member of step 3 read; F256 not run | above | 6-9 |

## Error budget of Delta R with M8 in it (seed 1, analysis mesh ng = 128)

Terms from B-20261202-232541-75df202 (batch 71) and B-20261203-033830-2d9aff0 (this batch; budget_m8.png
looked at). e is A12's measured quadrature (the 64/128 change of R_rel as the mesh term); e_m8 adds
M8's 128 -> 256 change of the 0.014 member at 2a in quadrature, beside A12, not inside it.

| a | Delta R | slicing | shift (eta) | mesh R_rel 64/128 | mesh 0.014 half 64/128 | **M8: mesh 0.014, 128/256** | ref. mesh (ng) | e_seed | e_N | e | e_conservative | **e_m8** | |Delta R|/e | |Delta R|/e_m8 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 16 | +0.004 | 0.044 | 0.0006 | 0.0002 | 0.0004 | 0.0001 | 0.0003 | 0.0084 | 1e-5 | 0.045 | 0.045 | 0.045 | 0.09 | 0.09 |
| 25 | -0.018 | 0.014 | 0.0010 | 0.0054 | 0.014 | 0.0054 | 0.0064 | 0.0037 | 1e-5 | 0.017 | 0.022 | 0.018 | 1.03 | 0.98 |
| 32 | -0.026 | 0.0010 | 0.0008 | 0.0070 | 0.033 | 0.0113 | 0.0081 | 0.0026 | 1e-5 | 0.011 | 0.035 | 0.016 | 2.37 | 1.66 |
| 49 | +0.009 | 0.0057 | 0.0008 | 0.016 | 0.0008 | 0.0127 | 0.0068 | 0.010 | 1e-5 | 0.021 | 0.021 | 0.025 | 0.40 | 0.34 |
| 66 | -0.023 | 0.011 | 0.0017 | 0.056 | 0.038 | 0.0013 | 0.022 | 0.0001 | 1e-5 | 0.062 | 0.073 | 0.062 | 0.38 | 0.38 |
| all | | | | | | | | | | | | | | **pending: e_pm, the reference's Newtonian particle-mesh term (PM leg running)** |

Propagation 5e-4 and interpolation 1e-4 of the reference are in e at every epoch. The mesh change of
the 0.014 member falls from 64/128 to 128/256 at a = 25, 32 and 66 (0.014 -> 0.0054, 0.033 -> 0.011,
0.038 -> 0.0013) [VERIFIED by the two runs]; at a = 49 it does not (0.0008 -> 0.0127). No claim is made
(A12); the bound at a = 32 is |Delta R| + e until e_pm is measured.

## Decision 0075 item 6

Unchanged from batch 71: every population, step-1 and step-2 member, M8 included, runs on one uniform
periodic level with `nfilter = 0`; the level-face defect cannot touch a statement of this track.

Not ready for an independent review: e_pm is missing (PM leg running), K3 is not read, F256 is not
entered, and the note, ledger and verifier are not done.
