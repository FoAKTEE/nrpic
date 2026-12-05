# What G3 of B-emd-gw still lacks (lead of batch 77, 2026-12-05 09:15 PST)

Criteria: `../../scope/SCOPE_G3.md` section 10 (G3-1 .. G3-8, amended A5, A7, A11, A12, A13) and
the charter items C1-C19 of `CHECKLIST.md`. Rulings: decision 0082 item 2 (PM leg approved), decision
0083 item 7 (two cores for the PM leg; no claim at a = 32; the 529 GiB of M8 restart files on the
user's list), decision 0087 (production moves to Delta; `../../DELTA_RUNS.md`). Readings of this batch:
`../../g3/step2/JOURNAL.md` entries of 2026-12-05 08:06 (predictions), 08:15 (K3 routine), 09:06 (K3
first try), 09:13 (PM leg outcomes and the budget).

Card-hours measured toward G3 (decision 0051 allows 60): step 1 0.80; L1 0.77, L4 0.21, M64a 0.04;
A2 0.84 (q0157); M64b + S2b + S2a 0.43 (q0158); M8 13.82 (q0127). Sum **16.91 card-h of 60**; none
this batch. Nothing of this owner is in the queue or in Slurm.

| Item | What it needs | State on 2026-12-05 09:15 PST | Runs / queue | Card-h still |
|---|---|---|---|---|
| G3-1 particle number | h_B(8)/h_B(1 ppc) within 0.99-1.01 at a = 49-132 | HOLDS at 0.014 (1e-5), 0.028 (A2), and at 256^3 (M8/q0060 1.0e-4, K2) | done | 0 |
| G3-2 mesh at 8 ppc | M8/q0107 within 0.97-1.03 to a = 132 | HOLDS: 1.0119, 1.0110, 0.9982 at a = 64, 100, 132 (B-20261203-030511-ac62c8b) | done | 0 |
| G3-3 shift | quoted beside every late number | eta leg at most 0.0017; the shift's presence after a ~ 30 not measured (CHECK.md B2) | none | 0 |
| G3-4 lapse | L1-L4 | read (batch 60) | done | 0 |
| G3-5 constraints | Mr <= 0.10 at a = 132 per 8-ppc member | holds in q0107, A2, M64b, M8 (0.040); M64a 0.103 failed as written (decision 0082 item 2) | done | 0 |
| G3-6 Delta R with e (A12) | e with every term of A12 R1-R3 | **every A12 term now measured**: e_pm (the reference's force mesh, PM leg) = 0.0001, 0.0013, 0.0014, 0.0065, 0.0109 (B-20261205-171234-35d33fc). |Delta R|/e = 0.09, 1.02, 2.35, 0.38, 0.37; with M8's term 0.09, 0.98, 1.66, 0.33, 0.37 | done (PM leg B-20261203-030147-148a354 closed) | 0 |
| G3-7 first source (item 8) | F256 for F1, F2 | not entered (disk rule of batch 77; planned for Delta, `DELTA_RUNS.md`) | chain, priority 5, --keep-rst 3, about 0.12 TiB | 6-9 |
| G3-8 literature | sigma^(7/2) law at equal stage; 0.014 band against the near-field estimate | not done; processors on existing dumps | none | 0 |
| K3 (halo counts, M8 against q0060) | FoF at a = 64-132 on 2^27 particles | **HOLDS**: 9/8, 11/13, 14/15, 8/15, 11/22 at a = 64-132, inside 2 sqrt(N) + 2 (B-20261205-172713-4efb7a1 on B-20261205-170615-ba105f2; k3.png); no rise toward the 128^3 counts. Caveat: M8's largest group is 3 times q0060's at a = 121-132 (FoF merging at 8 ppc [JUDGEMENT, untested]) | done | 0 |
| C3 comparison with literature | as G3-8; R5 (A13) | partly | - | 0 |
| C5, C11-C13 figures | main result, robustness, literature | budget_pm.png (B-20261205-171234-35d33fc) is the current draft of the main figure | - | 0 |
| C6 ledger | numbers with run ids | not started for G3 | - | 0 |
| C7 three-way convergence of the pancake waves | F256 with the 64/128 members | waits for F256 | as G3-7 | (in G3-7) |
| C8 when corrections become significant | X(a) of A12 with R5 beside it | X(a) = e where |Delta R| <= e, else |Delta R| + e, with e_pm in: 0.045, 0.035, 0.037, 0.022, 0.062 (A12's e); 0.045, 0.018, 0.042, 0.026, 0.062 with M8's term | done for seed 1 | - |
| C16 schematics | parameter space, architecture, timeline for G3 | not drawn | - | 0 |
| C17 note | G3 section | not written | - | 0 |
| C18 verifier | a fresh verifier of the G3 numbers | possible now for steps 1-3 and the reference (every term measured) | - | 0 |
| C1 scan complete | steps 1-3 of A10 and F256 | steps 1, 2, M8 read; F256 not run | above | 6-9 |

## Error budget of Delta R with every measured term (seed 1, analysis mesh ng = 128)

Terms of B-20261202-232541-75df202 (batch 71), B-20261203-033830-2d9aff0 (M8 term) and
B-20261205-171234-35d33fc (e_pm; budget_pm.png looked at). e is A12's quadrature with e_pm added;
e_m8 adds M8's 128 -> 256 change of the 0.014 member beside A12, not inside it.

| a | Delta R | slicing | shift (eta) | mesh R_rel 64/128 | M8: mesh 0.014, 128/256 | ref. mesh (ng) | **ref. PM (e_pm)** | e_seed | e (with e_pm) | e_m8 (with e_pm) | |Delta R|/e | |Delta R|/e_m8 |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 16 | +0.004 | 0.044 | 0.0006 | 0.0002 | 0.0001 | 0.0003 | 0.0001 | 0.0084 | 0.045 | 0.045 | 0.09 | 0.09 |
| 25 | -0.017 | 0.014 | 0.0010 | 0.0054 | 0.0054 | 0.0064 | 0.0013 | 0.0037 | 0.017 | 0.018 | 1.02 | 0.98 |
| 32 | -0.026 | 0.0010 | 0.0008 | 0.0070 | 0.0113 | 0.0081 | 0.0014 | 0.0026 | 0.011 | 0.016 | 2.35 | 1.66 |
| 49 | +0.009 | 0.0057 | 0.0008 | 0.016 | 0.0127 | 0.0068 | 0.0065 | 0.010 | 0.022 | 0.026 | 0.38 | 0.33 |
| 66 | -0.023 | 0.011 | 0.0017 | 0.056 | 0.0013 | 0.022 | 0.0109 | 0.0001 | 0.062 | 0.062 | 0.37 | 0.37 |

Propagation 5e-4 and interpolation 1e-4 of the reference are in e at every epoch; particles at 1e-5.
The force-mesh term of the reference is 2.5-5 times smaller than the relativistic mesh term at
a = 25-66 (PM-b refuted) and changes e by less than 1 per cent at a = 25 and 32.

**At a = 32, as written (A12): no departure is claimed.** A12 says "No relativistic departure is
claimed from these runs, whatever they show"; with every term A12 names now measured, |Delta R| is
2.35 e (1.66 e with M8's term), and the statement the runs support is the bound X(32) = |Delta R| + e =
0.037 (0.042 with M8's term) [VERIFIED, B-20261205-171234-35d33fc]. Not measured and outside e: the
shift's share of R_rel after a ~ 30 (CHECK.md B2) and a 256^3 member at 0.028 (M8b) [JUDGEMENT: the two
places a cause of the a = 25-32 offset could still sit].

## Decision 0075 item 6

Unchanged: every population, step-1 and step-2 member, M8 included, runs on one uniform periodic level
with `nfilter = 0`; the level-face defect cannot touch a statement of this track.

Not ready for an independent review: F256 is not run (planned for Delta, `../../DELTA_RUNS.md`),
G3-8 (literature) is not done, and the note, ledger and verifier are not done. Every population
reading the scope names is now read (steps 1-3, K1-K3, the reference with every A12 term).
