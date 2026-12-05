# STATUS of B-emd-gw

gate:        G0 PASS (2026-11-19), G1 PASS with reservations (2026-11-21), G2 PASS with
             reservations (2026-11-28). G3 open: every population reading the scope names is read
             (steps 1-3, K1-K3, the reference with every A12 term); F256, G3-8, note, ledger, verifier
             lack (stage/G3/OPEN.md). Not ready for review.
headline:    With every term A12 names measured, Delta R = R_rel^GR - R^{N,wave} = +0.004, -0.017,
             -0.026, +0.009, -0.023 at a = 16-66 against e = 0.045, 0.017, 0.011, 0.022, 0.062: a = 32
             stays at 2.35 e (1.66 e with M8's 128/256 term). No departure is claimed (A12); the bound is
             X(32) = 0.037 (0.042). The reference's force-mesh term e_pm is 0.0013-0.0014 at a = 25-32.
last-result: batch 77 (2026-12-05 08:03-09:30 PST, lead), figures looked at:
             - PM leg closed (B-20261203-030147-148a354); e_pm by two readers (B-20261205-162823-384dc6d,
               -162828-75a7098); budget B-20261205-171234-35d33fc: PM-a, d, e hold; PM-b, PM-c REFUTED.
             - K3 HOLDS: M8 halo counts 9, 11, 14, 8, 11 vs q0060 8, 13, 15, 15, 22 (B-20261205-172713-4efb7a1
               on B-20261205-170615-ba105f2, routine tested B-20261205-160651-2cb5752). M8's largest group
               3x q0060's at a = 121-132 (FoF merging at 8 ppc, untested).
             Failed: PM-b, PM-c (first clause); K3 first try lost a catalogue (B-20261205-161002-ff96350,
             stopped); cost "8-20 min per catalogue" (3.7-8.3); judge script first try (numpy bool).
running:     nothing (no local run, no card job of this owner).
next:        1. G3-8 (literature: sigma^(7/2) at equal stage; band vs near-field estimate) on processors.
             2. C6 ledger + C17 note section for G3; then a fresh C18 verifier of the G3 numbers.
             3. F256 on Delta (run list below) when the port tests allow; optional: K3 caveat test (b = 0.1).
needs:       orch: a verifier session for C18 when the ledger exists; user: the 529 GiB M8 restart list
             (decision 0083 item 7, already on the user's list).
budget:      card-hours toward G3 16.91 of 60 (none this batch).

## Delta (decision 0087; details and arithmetic in DELTA_RUNS.md)

Measured peaks on anta: 128^3 members 5.4-6.5 GiB; q0060 256^3/1 ppc 30.9 GiB (3.74 card-h, 261 GiB);
M8 256^3/8 ppc 39.6 GiB (13.82 card-h, 863 GiB). Planned runs above 38 GB on one card:
- M8b (0.028, 256^3, 8 ppc; scope step 8, only if 20 card-h remain): 39.6 GiB -> one A40 (48 GB) or
  one H200; NOT an A100 40 GB.
- F256 (first source, 256^3, 1 ppc): 31-36 GiB [ESTIMATE] -> A100 only if the first segment measures
  below 37 GiB, else A40.
- P512 (512^3, not in the scope; third mesh if asked): 240 GiB at 1 ppc, 310 GiB at 8 ppc [ESTIMATE]
  -> several cards (8 A100 at about 31 GiB each, or 2-4 H200); the deck has never run on several ranks.
Run lists:
- F256: deck first_source/inputs/conv.athinput, mesh 256^3, meshblock 64^3, overrides of e1_p1_n128
  (B-20261119-153655-2deca0a); 256^3 data made first on processors; to a = 140; 6-9 card-h [ESTIMATE];
  0.26 TiB with every restart, about 0.12 TiB with --keep-rst 3; chain prio 5; predictions F1, F2.
- P512 (1 ppc / 8 ppc): deck population/inputs/pop_gr_run.athinput with q0060's overrides, 512^3,
  meshblock 64^3; card-h 60-75 / 221-276 one-card equivalent [ESTIMATE]; disk 2.0 / 6.7 TiB with every
  restart, 0.92 / 2.7 TiB with --keep-rst 3; first a two-rank processor test of the deck at 64^3.
A40 double-precision speed TO VERIFY on Delta (D10) before any A40 chain.
