# What G3 of D-bh-dress still lacks (2026-12-05 08:30 PST, lead of batch 77)

G3 is not complete; no G3 package is offered for review. Scope: `scope/SCOPE_G3.md` with amendments A1-A6 and the
note under A6 of 2026-12-01 (ruling 0059 item 2 confirmed that reading). Predictions and outcomes:
`g3/amend/JOURNAL.md` entries 1-24. Card-hours toward G3 (allotment 60, decision 0045), by sacct: **30.90 used**
(EG8 1.47, timing T-12u/T-16u 0.05, G-8 2.20, T-6u 0.01, G-12u 8.55, G-8-4N 2.87, G-8-e1 2.19, G-8-16N 5.13, G-12u-e1
8.43). Nothing of this owner is queued or running on a card. Every horizon mass of the G3 members is on the finder
grid ntheta 16, lmax 8 (decision 0059 item 1); its offset against (48,24) is 2.2e-4 at both meshes and 2.0e-4 at
G-8-e1 (entries 17, 24).

## 1. Claim by claim

| Item | Criterion (scope) | State (run ids) | What it lacks | Card-hours |
|---|---|---|---|---|
| Claim G, accuracy | G3-G1: every 10 M bin within +-0.5 % | HOLDS at all six members: G-8 +0.17..+0.25 %, G-12u +0.04..+0.13 %, G-8-4N +0.22..+0.24 %, G-8-16N +0.23..+0.25 %, G-8-e1 +0.19..+0.34 %, G-12u-e1 -0.03..+0.05 % (reader D-20261205-162620-187076f, entry 24) | - | 0 |
| Claim G, mesh | G3-G2 as A6 without G-6u: mesh error, no order | measured: max |e8 - e12| after 100 M 1.7e-3 raw, 9.9e-4 with A3's vacuum offsets; an offset of M_AH set in the first 20 M (entry 16) | an order needs a third mesh member: G-16u (132.6 GiB, not one card here; withdrawn by ruling 0051 item 3); listed for Delta in STATUS.md | 0 here |
| Claim G, mesh, exact-free | G3-G3 | lapses (no G-6u); D_8,12 = -2.7e-4 +- 2.7e-4 reported | - | 0 |
| Claim G, particles | G3-G4 | **HOLDS AS WRITTEN** (entry 24): rms(4N - 16N) < rms(N - 4N) in 7 of 7 windows, ratio 2.38-3.84 inside [1.2, 4]; window means of N, 4N, 16N within 3.7e-4 (bound 1e-3). The predicted band [1.4, 3] failed in three windows (recorded). e-bar rises with N and converges (N 0.20 %, 4N 0.23 %, 16N 0.235 % late): particle-number error about 3e-4 at N, 1e-4 at 4N | - | 0 |
| Slope | G3-G5: finest member within 0.03 per window | HOLDS at G-12u (max 0.0044); G-8-16N 0.0008, G-12u-e1 0.0028 | - | 0 |
| Gauge leg | G3-E1 (A4 S6) | **FAILED as written; stays recorded as failed; quoted as a systematic (decision 0072 item 4).** M/8: Delta_8 up to +9.9e-4 (entry 20). M/12 (G-12u-e1, entry 24): Delta_12 = -4.4e-4..-7.9e-4, OPPOSITE in sign in six of six decisive windows: entry 22's outcome NEITHER (A and B both refuted). Horizon-mass part: +2.0e-3 at M/8, -2.9e-4 at M/12. R2 at M/8: the finder grid is not a candidate (2.4e-5). Quoted systematic: up to 1.0e-3 of the window means at M/8 and 7.9e-4 at M/12 | (a) R2 at M/12 (processors, D-run started 08:26 PST, read in entry 25 or next session); (b) A2's per-particle reader splits each Delta into removal-moment and horizon-mass parts (processors, see the lead row); (c) optional, not needed for the gate: a repeat of G-8 on the same build to measure card run-to-run scatter (2.2 card-hours, about 20 GB with --keep-rst 3) | 0 (+2.2 optional) |
| Lead of the shells | G3-L1 with A4 S4 | carried as G-8's tracer brackets (shift 1.3e-4 to 6.2e-4 of the window means) | A2's per-particle reader (dtau_p = tau_p - tau_LTB(R_p; R0_p) on snapshots, areal radius from the z4c slice): t = 0 map test, then G2 snapshots (D1*), then G-8, G-12u, G-8-4N, G-8-16N, G-8-e1, G-12u-e1 | 0 (processors, several hours) |
| Claim D | D1, D2, D3; map test at t = 0 | not read from any G3 member | the same reader; D1* from FN4 on G2's snapshots committed before any G3 snapshot is read | 0 (processors) |
| Claim N | G3-N1 (A4 S2): reproduction of FP; k_max(h) at M/8 and M/16 | partly: polished A16 re-searches of V-1L4, V-1L, V-1L16 at 200 M reproduce FP to 7e-9 | ES-1L and V-1L restart files at M/8 and M/16 over 100-300 M (about 20 probes, polish_probe.py; 6-7 min each on 2 threads at M/8, entry 24's R2); the bound and its figure | 0 (processors, 2-3 hours) |
| Finder grid | decision 0057 item 3 | DONE (entry 17); at G-8-e1 too (entry 24) | - | 0 |
| Note | section "Growth law on two meshes" | written with the gauge leg at M/8 | the 16N result and the M/12 gauge leg in the text; a note-style figure script for Fig. 14 and a gauge panel; registered run_all; PDF rebuilt | 0 |
| Package | collect/verify/report, CHECKLIST, EVIDENCE, independent verifier (0016 item 4) | not started | after Claims D and N and the lead | 0 |

## 2. Can the package go to a verifier?

Not as the G3 package: Claim D (the dress profile) and Claim N (the null-test bound) are scope claims of G3 (track
sheet: "three-way convergence of the growth law and the spike profile; the upper limit from the null test") and
neither is read; both need processor work only. Claim G alone is complete in its card runs and could be handed to an
independent verifier now as a partial check (the verifier gets: the run directories of G-8, G-12u, G-8-4N, G-8-16N,
G-8-e1, G-12u-e1 and FL16, the exact law `esf_growth.csv` of D-20261121-203042-82deeec and of
D-20261202-092427-3136ab0, SCOPE_G3 sections 4 and 8 with A1-A6, journal entries 9-24; the readers legs_read.py,
gauge_read.py and g4r_read.py only as a reference). Asked of the orchestrator in the outbox.

## 3. Card-hours

Used 30.90 of 60. Queued: none. G3 waits for no card run. Reserve 29.1: optional G-8 repeat (2.2, card scatter);
G-16u does not fit a card of this machine (Delta list in STATUS.md).

## 4. Order

1. R2 at M/12 read (entry 25); R3 (200 M slices, twelve probes, about 1.5 hours on 6 cores) only if R2 at M/12 leaves
   the finder open.
2. A2's per-particle reader: map test at t = 0, D1* from G2's snapshots committed, then the six members (G3-L1,
   Claim D, the removal-moment split of the gauge leg).
3. Claim N probes (ES-1L, V-1L at M/8 and M/16, 100-300 M).
4. Note text and figures, run_all, PDF; then the package and its verifier.
