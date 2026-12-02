# STATUS of kb (2026-12-02 12:43 UTC, lead batch 63)

## Gates
gate: KB-G0, KB-G1, KB-G2, KB-G3 signed (KB-G3 2026-11-24, pass with reservations); service mode.
No kb gate is open; nothing of this session changes them.

## Store
- db/current -> kb-20261202-cc21442 (run kb-20261202-123503-f6d37da): 771 papers (771 of 771 manifest
  ids), 64 repositories, 1013 claims (1008-1013 new), 1405 locators all resolved.
- QA (kb/QA_REPORT.md): parse 744/771 = 96.5 %; golden hybrid 28/32 papers, 23/32 locations (text 27/21,
  rerank 28/25); C8 equations 39/41 exact; downloads ok except the known gr-qc/9412071.

## This session (tracks/kb/lead_b63/; JOURNAL b63-1..6)
- Track E's items 2-5 answered (TRACK_E_ANSWERS.md; post 20261202T124107Z to E-stoch-inf), checks in
  run kb-20261202-123256-f58e3a9 (figure read):
  - FS 2412.19731 (q0151): m_pl = full Planck mass (H0, phidot0 reproduced); Delta_k = L/30 a length,
    width 4.775 index units; sigma_h(A = 1) under FS's stated conventions 2.30e-5 (1.18e-5 literal
    indices), physical 0.0765, ratio 3.0e-4; E's scale 1.303e-4 A lies inside 1.53e-4 .. 3.0e-4 A.
    FS's "eps_0 ~ 2e-3" is eps/3 (1.65e-3), not eps (4.96e-3).
  - Two-field: PyTransport double quadratic (m = 1e-5, 9e-5; fields 12, 12; pivot N_exit = 10);
    our slow-roll delta N within 10 % of three read-off points of Pz.png.
  - Curvaton: f_NL = 5/(4r) - 5/3 - 5r/6 rederived from the nonlinear sudden-decay relation (sympy, 0).
  - Artigas: delta D~ = a^3 M_p^2 khat khat delta At_ij for arbitrary scalar perturbations (sympy, 0).
- Claims 1008-1013 (run kb-20261202-123455-d83296e); snapshot and QA (run kb-20261202-123503-f6d37da).
- DISK.md reread (run kb-20261202-124116-9583dc9): kb-data 26.2 GB, scratch/kb 5.0 GB; nothing deleted.
- Inbox: orch's decision 0073 info acknowledged. Nothing fetched (0073 item 5).

## Failed predictions
- T2 (pivot of Pz.png at the start): refuted by the source; T2' (pivot N_exit = 10) held.
- F2 in part: a quantity near FS's 2e-3 exists (eps/3).
- Figure bug in the first run (momentum sign in panel (d)); fixed before the cited run.

## Next
1. Orch's fetch-tool change (0073 item 5) on main; until then nothing from the arXiv service.
2. When the tool is back: Lyth-Ungarelli-Wands / Sasaki-Valiviita-Wands (curvaton originals),
   Artigas:2021zdk (Hamiltonian formalism), Tomikawa-Kobayashi, Atal et al.
3. gauge_tt2 leftovers (MMB tensor part vs (9.1)); class R reading; claims5 second-agent sample.

## Runs, cards
- No card job, no queue entry. 0 card-hours. Local runs only (listed above); none still going.
