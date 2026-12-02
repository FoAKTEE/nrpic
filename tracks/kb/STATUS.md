# STATUS of kb (2026-12-02 18:30 UTC, lead batch 67)

## Gates
gate: KB-G0, KB-G1, KB-G2, KB-G3 signed (KB-G3 2026-11-24, pass with reservations); service mode.
No kb gate is open; nothing of this session changes them.

## Store
- db/current -> kb-20261202-3a107e1 (run kb-20261202-181952-a5ff9f7): 779 papers (779 of 779 manifest ids), 1026 claims
  (1023-1026 new), every locator resolved.
- QA (kb/QA_REPORT.md): parse 752/779 = 96.5 %; golden hybrid 28/32 papers, 23/32 locations (text 27/21,
  rerank 28/25); C8 equations 40/41 exact; 1445 locators resolved; downloads ok except gr-qc/9412071.

## This session (tracks/kb/lead_b67/; JOURNAL b67-1..7)
- Decision 0077 item 1(i): fetched 2506.11797 (one call, stored, no marker). It is the InflationEasy
  CODE paper, not "USR on the lattice II" (= 2506.11795); that and paper I (2410.23942) were already in
  the store. Answers to Track E at locators (TRACK_E_ANSWERS.md; posted 18:15Z, before the rest):
  - box: 512^3, 0.22 <= k/k_ref <= 45, N = -2 to 5 (2410.23942 L475-480; 2506.11795 L352-357);
    check run kb-20261202-181259-56bceba: L k_ref = 2pi/0.22 = 28.56, first shell 0.2200, shell
    |m| = N/2 mean k_eff 43.81 (45 at |m| = 263), box mode k/aH = 1.63 at N = -2 (figure read);
    large-NG model's box and joins printed nowhere [TO VERIFY];
  - potential: tanh joins of width 0.5 e-fold, N_in = 0; V(N), phi(N) integrals with phi_CMB = 3.5,
    V_CMB = 3.2e-9, dphi/dN = -0.11 (2410.23942 L147-264); N_in - N_CMB not printed;
  - delta N: separate-universe KG in N from the N = 5 lattice to constant phi at the final box's
    minimum-energy point (2506.11795 L218-233; 2506.11797 L254-266);
  - initial slice: every mode, Bunch-Davies with k_eff, Rayleigh amplitude, velocity with the same
    random numbers, no window (2506.11797 L205-242).
- F12 (decision 0076 item 3): astro-ph/0504045, 0603799, 0511041 fetched one call each, stored, no
  marker; ingested with 2506.11797 (run kb-20261202-181708-9e6173d, ok 4/4); answers F12_ANSWERS.md,
  claims 1023-1026 (run kb-20261202-181934-7ff60d8): Lyth-Rodriguez sign convention opposite to E's
  README; Vernizzi-Wands -(6/5) f_NL = 0.016 ~ 1/60 for R = 1/9; RSvT v4 uses m2/m1 = 12, not 9.
- QA and snapshot (run kb-20261202-181952-a5ff9f7); DISK.md reread (run
  kb-20261202-182459-05831ec): kb-data 28.3 GB (+1.04 GB), scratch/kb 5.0 GB; /data 4.8 T free; nothing deleted.
- Posts: E-stoch-inf (lattice set-up; f12 locators), orch (fetch record). Inbox: 3 acknowledged.

## Failed predictions
- P-B1 held only by its bound: shell N/2 mean 43.81, not the expected 44-46.
- P-K1 miscounted the locator rows (15, not 13).

## Next
1. Track E's replies (sigw SPEC section 1 correction; f12 sign convention).
2. astro-ph/0506704 (RSvT, mass ratio 9) if a task names it; the large-NG box only from the
   authors' data package (not arXiv; a group decision).
3. Batch-63 list: curvaton originals, Artigas:2021zdk, gauge_tt2 leftovers, claims5 second sample.

## Runs, cards
- No card job, no queue entry. 0 card-hours. Local runs only (listed above); none still going.
