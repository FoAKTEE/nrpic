# What G3 of D-bh-dress still lacks (2026-12-01 05:40 PST, lead of batch 46)

G3 is not complete; no G3 package is offered for review. Scope: `scope/SCOPE_G3.md` with amendments A1-A6 and the
note under A6 of 2026-12-01 (T-6u did not find the horizon at t = 0 on the card, run D-20261129-010630-a0fa938, so the
mesh ladder is G-8 and G-12u with no order). Predictions and outcomes: `g3/amend/JOURNAL.md` entries 1-16.
Card-hours toward G3 (allotment 60, decision 0045), by sacct: 15.15 used (EG8 1.47, timing T-12u/T-16u 0.05, G-8 2.20,
T-6u 0.01, G-12u 8.55, G-8-4N 2.87); queued: q0128 G-8-e1 (cap 3.5). Every horizon mass is on the finder grid
ntheta 16, lmax 8 (stated in every deck); one mass per mesh is repeated on lmax 16 and 24 (decision 0057 item 3).

## 1. Claim by claim

| Item | Criterion (scope) | State (run ids) | What it lacks | Card-hours |
|---|---|---|---|---|
| Claim G, accuracy | G3-G1: every bin within +-0.5 % | HOLDS at G-8 (+0.17..+0.25 %, D-20261128-160553-b500509), G-12u (+0.04..+0.13 %) and G-8-4N (+0.22..+0.24 %) (reader D-20261201-133352-d1a0523) | G-8-e1 (queued q0128) and G-8-16N (not run) | in the rows below |
| Claim G, mesh | G3-G2 as A6 without G-6u: mesh error, no order, no criterion | measured: max |e8 - e12| after 100 M = 1.7e-3 raw, 9.9e-4 with A3's vacuum offsets; e8/e12 = 2.1-3.5; an offset of M_AH set in the first 20 M (entry 16) | nothing more is runnable under ruling 0051 item 3 (G-6u cannot qualify; G-16u needs two cards). FL16 shown beside it (cross-check) | 0 |
| Claim G, mesh, exact-free | G3-G3 | lapses (no G-6u); D_8,12 = -2.7e-4 +- 2.7e-4 reported | - | 0 |
| Claim G, particles | G3-G4: rms(4N - 16N) < rms(N - 4N) per window, ratio in [1.4, 3]; window means of N, 4N, 16N within 0.1 % | N - 4N measured: rms 1.6e-4 rising to 6.6e-4; e-bar_4N above e-bar_N by 2-3e-4 late (prediction refuted, entry 16) | G-8-16N: data (flux_tools/esf_data.py at lattice h/2.52, about 1.36e7 particles; processors), smoke test with memory of host and card (the card holds G-8 with 4N; 16N adds about 3 x 4N's particle memory, TO VERIFY), deck by make_g3_decks.py, prediction, card run | cap 8 (estimate 5.2-7.6, A4 S1) |
| Claim G, slope | G3-G5: finest member within 0.03 in every window | HOLDS at G-12u (max 0.0044) | - | 0 |
| Gauge leg | G3-E1 (A4 S6): window means of e_h within 3e-4 of G-8's; lead within two standard errors | queued q0128 (G-8-e1, chain, core-v0.10, prediction entry 14; K4 shows v0.10 = v0.8 bytes on the G-8 deck) | the run (waits for a Slurm slot: five jobs of A and B held the cap at 05:00); the lead half needs A2's reader | 3.5 cap (G-8: 2.20) |
| Lead of the shells | G3-L1 with A4 S4 (per-particle clocks, R0 = 28 M, ordered M/8 > M/12 and N > 4N > 16N) | carried only as G-8's tracer brackets (shift 1.3e-4 to 6.2e-4 of the window means) | A2's reader (dtau_p = tau_p - tau_LTB(R_p; R0_p) on the snapshots, areal radius from the z4c slice): written and tested on t = 0 data, run on G2's snapshots first (D1*), then on G-8, G-12u, G-8-4N | 0 (processors, several hours) |
| Claim D | D1 (|median dtau| < D1*), D2 (medians fall with resolution), D3 (figure); the map test at t = 0 | not read from any G3 member (note under A6) | the same reader: map test on t = 0 data, D1* from FN4 on G2's snapshots committed before any G3 snapshot is read; then G-12u and G-8-16N | 0 (processors) |
| Claim N | G3-N1 (A4 S2): the release finder reproduces G2's tight re-search FP; k_max(h) at M/8 and M/16 | partly: polished A16 re-searches of V-1L4, V-1L, V-1L16 at 200 M reproduce FP to 7e-9 (D-20261201-125406-d4a8a2d) | the ES-1L and V-1L restart files at M/8 and M/16 over 100-300 M (about 20 probes, polish_probe.py, processors), the bound k_max(h) and its figure | 0 (processors, about 2-3 hours at 1-2 cores) |
| Finder grid | decision 0057 item 3 | DONE: one slice per mesh at 400 M on (16,8), (32,16), (48,24): the deck grid lies 2.20e-4 (G-8) and 2.22e-4 (G-12u) below (48,24), equal to 3e-6, so it cancels in member differences and raises each deviation from the exact solution by about 2.2e-4 (D-20261201-124242-d313a1c, figure D-20261201-133715-bd0780f; entry 17) | the statement in the note | 0 |
| Note | the growth-law section | written (note/main.tex sec:g3, Fig. fig_g3legs), compiles | ledger rows, a note-style figure script, registered run_all, main.pdf under 1 MB | 0 |
| Package | stage collect/verify/report, CHECKLIST, EVIDENCE, independent verifier (decision 0016 item 4) | not started | after G-8-e1, G-8-16N, Claims D and N | 0 |

## 2. Card-hours

Used 15.15. Committed: q0128 (cap 3.5). Still to queue: G-8-16N (cap 8) once its data and smoke test exist. Reserve for
preemption repeats and one rerun: 60 - 15.15 - 3.5 - 8 = 33.4. No member of the mesh leg remains that the rulings allow.

## 3. Order

1. Read G-8-e1 when q0128 ends (g8/legs reader; G3-E1's first half).
2. Processor work, in this order: (i) A2's per-particle reader, its t = 0 map test, D1* on G2's snapshots, committed;
   (ii) Claim N probes (ES-1L, V-1L at M/8 and M/16, 100-300 M); (iii) G-8-16N data and smoke test, prediction, queue.
3. The note section of Claim G and the ledger; then Claim D from G-12u; then the package and its verifier.
