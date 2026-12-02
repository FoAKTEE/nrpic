# What G3 of B-emd-gw still lacks (lead of batch 60, 2026-12-02)

Criteria: `../../scope/SCOPE_G3.md` section 10 (G3-1 .. G3-8, amended A5, A7, A11, A12, A13) and
the charter items C1-C19 of `CHECKLIST.md`. Card-hours: measured costs of the step-1/2 members
(L1 0.77, L4 0.21, M64a 0.04 card-h; M8 about 0.85 per segment). Budget 60 card-h (decision 0051);
used toward G3 so far about 10.6 (step 1 0.80; M8 10 segments about 8.5; L1, L4, M64a 1.02),
queued about 6.3 (A2 0.8-1.2; q0158 about 0.5; M8 about 6 more segments, about 5).

| Item | What it needs | State on 2026-12-02 | Runs / queue | Card-h still |
|---|---|---|---|---|
| G3-1 particle number | h_B(8 ppc)/h_B(1 ppc) at 0.028 within 0.99-1.01 at a = 49-132 | 0.014 held (1e-5, RE1); 0.028 waits for A2 | q0157 A2 (chain, waiting) | 0.8-1.2 |
| G3-2 mesh at 8 ppc | M8/q0107 within 0.97-1.03 to a = 132 | M8 at t = 13.9 (a = 63), early band equal to q0060 at t = 1 (1.5e-7) | q0127 M8 (chain, segment 11 next) | about 5 |
| G3-3 shift | quoted beside every late number | eta leg read (step 1: at most 0.0017); shift presence after a ~ 30 not measured (CHECK.md B2); no run planned | none | 0 |
| G3-4 lapse (item 7) | L1-L4 | L2 failed not refuted, L3 held (step 1); L1, L4 read in batch 60 (g3/step2/JOURNAL.md) | done | 0 |
| G3-5 constraints | Mr <= 0.10 at a = 132 in every production member | L1 read in batch 60; M8 at its end; A2 at a = 66 | with the members | 0 |
| G3-6 Delta R with e (A12) | e = sqrt(e_N^2 + e_M(0.014)^2 + e_M(0.028)^2 + e_seed^2 + e_ref^2) | measured: reference analysis mesh (seed 1 and 2), propagation and interpolation, slicing (L4), eta leg, the 0.014 half of e_M (M64a); missing: e_seed (GR seed-2 pair), e_M(0.028) and the 64/128 change of R_rel (M64b), e_N at 0.028 (A2), the Newtonian particle-mesh term (64^3 PM leg) | q0158 (M64b, S2b, S2a), q0157; PM leg on processors, not started (one core, about 13 h; a deck change) | in q0157/q0158 |
| G3-7 first source (item 8) | F256 for F1, F2 | not entered (chain limit: M8 and A2 hold both places) | after A2 ends: chain, priority 5, --keep-rst 3, about 0.12 TiB | 6-9 |
| G3-8 literature | sigma^(7/2) law against the GR runs at equal stage; 0.014 band against the near-field estimate in the driver | not done; processors on existing dumps | none yet | 0 |
| C3 comparison with literature | as G3-8; R5 now gives the matter-era horizon term with its locator (A13) | partly | - | 0 |
| C5, C11-C13 figures | main result (Delta R with e), robustness, literature | budget figure of batch 60 is a draft of the main one | - | 0 |
| C6 ledger | numbers of the Supplemental Material with run ids | not started for G3 | - | 0 |
| C7 three-way convergence of the pancake waves | F256 (G3-7) with the 64/128 members and the particle leg | waits for F256 | as G3-7 | (in G3-7) |
| C8 when corrections become significant | the bound X(a) of A12 with R5 beside it | stated today only as "|Delta R| <= 0.026 at 1 ppc, seed 1, error budget incomplete" | after q0157, q0158 | - |
| C16 schematics | parameter space (C10), architecture and timeline for G3 | not drawn | - | 0 |
| C17 note | G3 section of the working note | not written | - | 0 |
| C18 verifier | a fresh verifier of the G3 numbers | not before the step-2 numbers exist | - | 0 |
| C1 scan complete | steps 1-3 of A10 and F256 | steps 1 and 2 in part; M8 running | above | about 13-16 in all |

Not in G3 any more (scope A10, kept as written): A3 (0.056, only if its data converge) and M8b
(0.028 at 256^3, only if 20 card-h remain after steps 1-6 and G3-2 holds): 8.2-16.7 card-h.

Not ready for an independent review: the error budget of G3-6 has four terms missing, F256 is
not entered, the note, ledger and verifier are not done.
