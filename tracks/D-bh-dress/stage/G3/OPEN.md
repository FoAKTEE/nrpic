# What G3 of D-bh-dress still lacks (2026-12-02 02:40 PST, lead of batch 61)

G3 is not complete; no G3 package is offered for review. Scope: `scope/SCOPE_G3.md` with amendments A1-A6 and the
note under A6 of 2026-12-01 (ruling 0059 item 2 confirmed that reading). Predictions and outcomes:
`g3/amend/JOURNAL.md` entries 1-22. Card-hours toward G3 (allotment 60, decision 0045), by sacct: **17.34 used**
(EG8 1.47, timing T-12u/T-16u 0.05, G-8 2.20, T-6u 0.01, G-12u 8.55, G-8-4N 2.87, G-8-e1 2.19). Every horizon mass of
the G3 members is on the finder grid ntheta 16, lmax 8 (stated in every deck); new members that are partners of these
keep that grid (decision 0059 item 1); the grid offset against (48,24) is 2.2e-4 at both meshes (entry 17).

## 1. Claim by claim

| Item | Criterion (scope) | State (run ids) | What it lacks | Card-hours |
|---|---|---|---|---|
| Claim G, accuracy | G3-G1: every 10 M bin within +-0.5 % | HOLDS at G-8 (+0.17..+0.25 %), G-12u (+0.04..+0.13 %), G-8-4N (+0.22..+0.24 %) (reader D-20261201-133352-d1a0523) and G-8-e1 (+0.19..+0.34 %, D-20261202-094032-e24dab7) | G-8-16N | in the G3-G4 row |
| Claim G, mesh | G3-G2 as A6 without G-6u: mesh error, no order | measured: max |e8 - e12| after 100 M 1.7e-3 raw, 9.9e-4 with A3's vacuum offsets; e8/e12 = 2.1-3.5; an offset of M_AH set in the first 20 M (entry 16) | nothing runnable under ruling 0051 item 3 | 0 |
| Claim G, mesh, exact-free | G3-G3 | lapses (no G-6u); D_8,12 = -2.7e-4 +- 2.7e-4 reported | - | 0 |
| Claim G, particles | G3-G4: rms(4N - 16N) < rms(N - 4N) per window, ratio [1.4, 3]; window means of N, 4N, 16N within 0.1 % | N - 4N measured (4N above N by 1.8-3.2e-4 after 200 M). 16N data made: D-20261202-092427-3136ab0 (13613248 dust, table and growth law equal to N's); deck `g3/amend/decks/g3g816n.athinput` (grid 16/8, core-v0.10); smoke S-16N D-20261202-092657-5d187c5 (entry 19 predictions) | S-16N HELD (entry 21); the card run is queued: q0159 (chain, cap 8, priority 5, --keep-rst 3: longer than four card-hours, decision 0064 item 6), waiting; then its read | cap 8 (prediction 4.5-8, about 5.5) |
| Slope | G3-G5: finest member within 0.03 per window | HOLDS at G-12u (max 0.0044); G-8-e1 0.0051 | - | 0 |
| Gauge leg | G3-E1 (A4 S6): window means within 3e-4 of G-8's; lead within two standard errors | **FAILED as written; stays recorded as failed and is quoted as a systematic of 1.0e-3 at M/8 (decision 0072 item 4).** Bin-median half REFUTED (entry 20): up to 9.9e-4 after 150 M, a smooth drift of the horizon mass (-2.0e-3 at 300-400 M), not scatter; below the mesh difference in every window (ratio 0.02-0.80; section 8's original form holds). By section 8 the gauge dependence is quoted as a systematic of up to 1.0e-3 at M/8. With shift_eta 1 the horizon's coordinate radius is half of G-8's (2.18 against 4.53 M at 400 M) | the lead half needs A2's reader. Whether the difference is mesh error carried by the coordinates or a slicing change (lapse_advect = 1): G-12u-e1 (deck g3g12ue1, core-v0.9, grid 16/8) ENTERED as q0161 (chain, priority 5, cap 12, --keep-rst 3 --keep-rst-list 12,13,14; approved by 0072 item 4), waiting; prediction entry 22: r = Delta_12/Delta_8 about q = 0.32-0.47 (A) or about 1 (B), decided on the six windows 200-450 M. Whether the package may go to its gate without it is the gate reviewer's question (0072 item 4) | cap 12 (expected about 8.5) |
| Lead of the shells | G3-L1 with A4 S4 | carried as G-8's tracer brackets (shift 1.3e-4 to 6.2e-4 of the window means) | A2's per-particle reader (dtau_p = tau_p - tau_LTB(R_p; R0_p) on snapshots, areal radius from the z4c slice): t = 0 map test, then G2 snapshots (D1*), then G-8, G-12u, G-8-4N, G-8-e1 | 0 (processors, several hours) |
| Claim D | D1, D2, D3; map test at t = 0 | not read from any G3 member | the same reader; D1* from FN4 on G2's snapshots committed before any G3 snapshot is read | 0 (processors) |
| Claim N | G3-N1 (A4 S2): reproduction of FP; k_max(h) at M/8 and M/16 | partly: polished A16 re-searches of V-1L4, V-1L, V-1L16 at 200 M reproduce FP to 7e-9 | ES-1L and V-1L restart files at M/8 and M/16 over 100-300 M (about 20 probes, polish_probe.py); the bound and its figure. The restart files are kept (DISK.md, named) | 0 (processors, 2-3 hours) |
| Finder grid | decision 0057 item 3 | DONE (entry 17); in the note | - | 0 |
| Note | section "Growth law on two meshes" | written with the gauge leg; ledger part 12 (runs D-20261202-094238-f278326, D-20261202-094259-acf2af5) compiled, pages 13 and 27 read | a note-style figure script for Fig. 14 (now a copy of the reader's figure); a figure of the gauge leg; registered run_all; main.pdf (27 pages, 1.35 MB) of the current source committed in batch 61 under decision 0072 item 4 | 0 |
| Package | collect/verify/report, CHECKLIST, EVIDENCE, independent verifier (0016 item 4) | not started | after G-8-16N, Claims D and N | 0 |

## 2. Card-hours

Used 17.34. Queued: G-8-16N q0159 (cap 8) and G-12u-e1 q0161 (cap 12). Reserve: 60 - 17.34 - 8 - 12 = 22.7 for
preemption repeats and one rerun. Chains of this owner: two (q0159, q0161), the limit of decision 0064 item 6.

## 3. Order

1. Read G-8-16N when q0159 ends (S-16N held, entry 21); read G-12u-e1 when q0161 ends (entry 22: R1 the reader,
   R2 and R3 polished grid probes of its 400 M and 200 M slices beside G-12u's, G-8's and G-8-e1's).
2. Processor work: A2's per-particle reader (map test, D1* from G2's snapshots, committed), then Claim D and G3-L1 on
   the G3 members; Claim N probes.
3. Note figures in the note's style (Fig. 14 and a gauge panel), run_all, a PDF under the size limit.
4. Package and verifier. What the verifier can already be given for Claim G without G3-G4: the run directories of
   G-8, G-12u, G-8-4N, G-8-e1 and FL16, the exact law `esf_growth.csv` of D-20261121-203042-82deeec, SCOPE_G3
   sections 4 and 8 with A1-A6, journal entries 9-20, and the readers legs_read.py and gauge_read.py only as a
   reference (the verifier writes its own).
