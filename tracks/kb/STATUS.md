# STATUS of kb (2026-12-02 16:50 UTC, lead batch 65)

## Gates
gate: KB-G0, KB-G1, KB-G2, KB-G3 signed (KB-G3 2026-11-24, pass with reservations); service mode.
No kb gate is open; nothing of this session changes them.

## Store
- db/current -> kb-20261202-0d96057 (run kb-20261202-163724-0b822c1): 775 papers (775 of 775 manifest
  ids), 1022 claims (1014-1022 new), 1430 locators all resolved.
- QA (kb/QA_REPORT.md): parse 748/775 = 96.5 %; golden hybrid 28/32 papers, 23/32 locations (text 27/21,
  rerank 28/25); C8 equations 40/41 exact; downloads ok except the known gr-qc/9412071.

## This session (tracks/kb/lead_b65/; JOURNAL b65-1..10)
- First fetch with the changed tool (0073 item 5): ONE id, 2005.12306, STORED from
  export.arxiv.org/e-print (exit 0, no redirect, no marker); then 2105.01659, 2111.15280, 2012.02031,
  one call each, stored, no marker. Reported to orch (outbox 20261202T163956Z).
- Ingest of the four (run kb-20261202-162531-32128e1, ok 4/4); manifest 91 additions, 775 papers.
- Answers to Track E (TRACK_E_ANSWERS.md; post 20261202T163956Z), checks in runs
  kb-20261202-163351-f69ab0a and kb-20261202-164257-d35a315 (figures read):
  - f1_kernel: the 8/15 factor is Pi-Sasaki's own (kernel at t = 0, L369-372); quadrature 0.538-0.540 for
    kappa <= Delta/5; erf form reached only for kappa >~ 6 Delta. Summary slip: (Omega11) L759 3/sqrt(pi)
    vs (IR) L539 8/(5 sqrt pi); quadrature 0.79-0.81 of L539. Broad near-peak 0.125: flat limit 0.783 vs
    our 0.8222435639 (= KT). ALW: F_NL on R itself, seven terms located, hybrid identity to 1.2e-14;
    C and planar larger in the IR, so a hybrid-only estimate is no bound.
  - f8: Tada-Vennin L388 (conditional mean of remaining e-folds at the parent patch), flat-well <N>
    L1002-1010, STOLAS's zeta_cg L541-547, Ando-Vennin L345-374.
  - f4: stop time not printed (|n| <= 32 favoured by sigma 0.0954 vs 0.0979; TO VERIFY); phi0 not printed,
    printed n_* pins it to [-5.6e-5, 6.7e-5] Mpl; lowest shells plotted as their own bins.
- Claims 1014-1022 (run kb-20261202-163713-3f07d7f); QA and snapshot (run kb-20261202-163724-0b822c1).
- DISK.md reread (run kb-20261202-164346-cace008): kb-data 27.2 GB (+1.04 GB), scratch/kb 5.0 GB; /data
  4.9 T free; nothing deleted.
- Inbox: four messages acknowledged. Track E's f12 item (three ids not in the store) not fetched.

## Failed predictions
- P-A2 first wording (ratio to L517 within 5e-2 at s >= 6): 0.783; the amended form held.
- P-A3 near infrared: the erf form needs kappa >~ 6 Delta, not 4 Delta.
- P-A4: broad IR quadrature 0.79-0.81 of L539 (band 0.85-1.15), 0.42-0.43 of L759 (band 0.45-0.62).
- Run kb-20261202-163336-2c2bc19 failed at a figure label (mathtext); rerun clean.

## Next
1. Track E's reply; C and Z terms of ALW for the runs' spectrum only as a package of its own.
2. f12 locators (astro-ph/0504045, astro-ph/0603799, astro-ph/0511041) when a task names them.
3. Batch-63 list: curvaton originals, Artigas:2021zdk, gauge_tt2 leftovers, claims5 second sample.

## Runs, cards
- No card job, no queue entry. 0 card-hours. Local runs only (listed above); none still going.
