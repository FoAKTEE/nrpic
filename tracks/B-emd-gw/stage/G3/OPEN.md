# What G3 of B-emd-gw still lacks (lead of batch 71, 2026-12-02 15:30 PST)

Criteria: `../../scope/SCOPE_G3.md` section 10 (G3-1 .. G3-8, amended A5, A7, A11, A12, A13) and
the charter items C1-C19 of `CHECKLIST.md`. Card-hours measured: step 1 0.80; L1 0.77, L4 0.21,
M64a 0.04 (batch 60); A2 0.84 (q0157, jobs 6095 + 6104), M64b + S2b + S2a 0.43 (q0158, job 6097);
M8 about 0.83 per segment, 15 segments done and the 16th running (about 13 card-h). Used toward G3:
about 16.4 of 60 (decision 0051). Readings of this batch: `../../g3/step2/JOURNAL.md` 15:05, 15:27.

| Item | What it needs | State on 2026-12-02 15:30 PST | Runs / queue | Card-h still |
|---|---|---|---|---|
| G3-1 particle number | h_B(8)/h_B(1 ppc) within 0.99-1.01 at a = 49-132 | HOLDS at both amplitudes: 0.014 (1e-5, RE1); 0.028 0.999989-0.999412 (A2-b, B-20261202-230725-1760ffc) | done | 0 |
| G3-2 mesh at 8 ppc | M8/q0107 within 0.97-1.03 to a = 132 | M8 at t = 20.5 (a = 130), segment 16 running | q0127 (chain, job 6108) | about 1-2 |
| G3-3 shift | quoted beside every late number | eta leg at most 0.0017; shift presence after a ~ 30 not measured (CHECK.md B2) | none | 0 |
| G3-4 lapse | L1-L4 | read (batch 60) | done | 0 |
| G3-5 constraints | Mr <= 0.10 at a = 132 in every production member at 8 ppc (section 5, A6) | q0107 0.057, A2 0.058, M64b 0.077; **M64a 0.103** (64^3, its 0.014 member enters the a = 66 mesh term); 1-ppc members 0.08-0.20, outside the trigger (B-20261202-232544-8eea4ec) | ruling asked (outbox): the trigger's remedy is a 128^3 member, M64a is a 64^3 mesh-leg member | 0 (or 1.9-2.8 if the ruling asks for the 27-per-cell member) |
| G3-6 Delta R with e (A12) | e = sqrt(e_N^2 + e_M^2 + e_seed^2 + e_ref^2) | measured now: e_seed, the 64/128 change of R_rel, e_N(0.028); e = 0.045, 0.017, 0.011, 0.021, 0.062 at a = 16-66; **|Delta R| > e at a = 25 (1.03 e) and 32 (2.4 e)**, in both seeds; covered by e_conservative (0.022, 0.035). Missing: the Newtonian particle-mesh term of the reference (R1) | PM leg on processors, not started (one core, about 13 h; a deck change) | 0 |
| G3-7 first source (item 8) | F256 for F1, F2 | not entered: decision 0080 item 4 (no further chain while four are in Slurm or waiting) and the chain limit (M8 holds one place) | after M8 ends and the ruling allows: chain, priority 5, --keep-rst 3, about 0.12 TiB | 6-9 |
| G3-8 literature | sigma^(7/2) law at equal stage; 0.014 band against the near-field estimate | not done; processors on existing dumps | none | 0 |
| C3 comparison with literature | as G3-8; R5 (A13) | partly | - | 0 |
| C5, C11-C13 figures | main result (Delta R with e), robustness, literature | budget.png of batch 71 is the draft of the main figure | - | 0 |
| C6 ledger | numbers with run ids | not started for G3 | - | 0 |
| C7 three-way convergence of the pancake waves | F256 with the 64/128 members | waits for F256 | as G3-7 | (in G3-7) |
| C8 when corrections become significant | X(a) of A12 with R5 beside it | X(a) = max(e, |Delta R| + e) where |Delta R| > e: 0.045, 0.035, 0.037, 0.021, 0.062 at a = 16-66 (seed 1), PM term missing | after the PM leg | - |
| C16 schematics | parameter space, architecture, timeline for G3 | not drawn | - | 0 |
| C17 note | G3 section | not written | - | 0 |
| C18 verifier | a fresh verifier of the G3 numbers | possible now for step 2 (every member read) | - | 0 |
| C1 scan complete | steps 1-3 of A10 and F256 | steps 1 and 2 read in full; M8 near its end | above | about 8-11 in all |

What M8 adds when it ends: G3-2 (the 256/128 band ratio at 8 ppc to a = 132), K1-K3 of
`population/JOURNAL.md` 2026-11-27 19:02 (K2 at integer t only), the halo catalogue at 8 ppc, and
G3-5 for it. Its directory: 803 GiB at t = 20.5 (B-20261202-231739-4a85015), 36 restart files of
514.7 GiB; about 860 GiB (0.92 TB) at t = 21.916, within what decision 0072 item 2 allowed.

Decision 0075 item 6 (source filter not conservative at faces between refinement levels): no
statement of this track can carry that size. Every population, step-1 and step-2 member runs on a
uniform periodic mesh of one level (64^3, 128^3 or 256^3; no `<mesh_refinement>`, no
`<particles_amr>` in any of the fourteen decks under `tracks/B-emd-gw/`), and every deck sets
`nfilter = 0` (the binomial source filter off); the deposit uses the compensation pass
(`deposit_comp_c`) on one level, which core reports conservative to 1e-14 there. The defect needs a
level face and a filter; this track has neither [VERIFIED: grep of the decks, this session].

Not in G3 any more (scope A10): A3 and M8b, 8.2-16.7 card-h.

Not ready for an independent review: G3-6 has the reference's particle-mesh term missing and
|Delta R| exceeds the measured e at a = 25 and 32; G3-5 waits for a ruling on M64a; F256 is not
entered; note, ledger and verifier are not done.
