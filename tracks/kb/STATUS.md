# STATUS of kb (2026-12-02 20:28 UTC, lead batch 68)

## Gates
gate: KB-G0, KB-G1, KB-G2, KB-G3 signed (KB-G3 2026-11-24, pass with reservations); service mode.
No kb gate is open; nothing of this session changes them.

## Store
- db/current -> kb-20261202-89ac8f9 (run kb-20261202-201725-089c87d): 779 papers, 1031 claims
  (1027-1031 new), 1461 of 1461 locators resolved.
- QA (kb/QA_REPORT.md): parse 752/779 = 96.5 %; golden hybrid 28/32 papers, 23/32 locations (text 27/21,
  rerank 28/25); C8 equations 40/41 exact; downloads ok except gr-qc/9412071.

## This session (tracks/kb/lead_b68/; JOURNAL b68-1..7) - decision 0078 items 2 and 3
- THE QUESTION (DRAWS.md; posted to orch, core, E-stoch-inf at 20:11Z, before the check):
  - paper B 2512.14649 and its recipe 2502.06783: ONE complex draw per pair +-k, opposite one by
    conjugation, complex mode function, the same draw for slice and kicks (B L121, L297, L308-312,
    L375, L486; recipe L463-465 "f_k as opposed to |f_k|", L852-856 alpha_{-k} = alpha_k^*,
    L869-873) [VERIFIED]. That is what core implements.
  - paper A 2401.08530 L452-463: "(1/sqrt 2)[F^-1{dX_k alpha_k} + c.c.]", <alpha_k alpha_k'> = 0
    for all k, k': as written, two independent draws (real cross-spectrum); its runs are one-patch
    paths (L832-842) [VERIFIED as written; intent JUDGEMENT]. Tensor sources L774-776 ambiguous.
  - STOLAS 2405.10692 L340: the right cross-correlation is Re P_phipi; momentum noise dropped.
    InflationEasy 2506.11797 L235-242: Rayleigh x complex u, velocity from the same numbers = the
    one-draw complex reading [JUDGEMENT on the hermitian completion].
  - no text mentions a net momentum or a preferred direction; B checks |M|/[M] locally (L538-541).
- Check, run kb-20261202-201348-3b45c32 (numpy, 16^3, massless de Sitter, sigma = 1): box-mean
  momentum / local momentum = 0.595 (one shell) and 0.490 (all shells to k_max) for one draw,
  formula 0.5947 and 0.4901; two draws 0.001 +- 0.001; moduli 0 exactly but <phi Pi> x sqrt 2.
  One one-draw realisation sits 8-13 two-draw standard deviations from zero. Figure read.
  Posted the numbers to orch, core, E-stoch-inf.
- Data package of 2604.03628 (L614; doi 10.5281/zenodo.19387301), one GET of the record, run
  kb-20261202-201609-dfa5875: ONE file, paper_figures_dataset.zip, 140,104,139 bytes; contents not
  listed; box and joins could only be inside it (not said). DATA_PACKAGE.md; posted to orch, E.
- Claims 1027-1031 (run kb-20261202-201713-846abfc); QA and snapshot (run kb-20261202-201725-089c87d);
  DISK.md reread (run kb-20261202-202237-d00cfea): kb-data 29.3 GB (+1.02), /data 4.6 T free.
- Inbox: orch decision 0078 acknowledged.

## Failed predictions
- M2 scatter bound (0.073, predicted 0.1-0.2); Z1 (one archive, no top-level notebook) and Z2's
  grouping clause; K/Q row counts off by one (16 rows, 1461 locators).

## Next
1. The orchestrator's ruling on the draws (0078 item 2); if asked, a second reader checks DRAWS.md.
2. A ruling on the archive's listing or download (0078 item 3); then read its large-NG parameters.
3. Older list: Frolov 2008 (LATTICEEASY bug) and Pinol et al. 2008.07497 if a task names them;
   astro-ph/0506704; curvaton originals; claims5 second-agent sample; class R (198 unread).

## Runs, cards
- No card job, no queue entry. 0 card-hours. Local runs only (listed above); none still going.
