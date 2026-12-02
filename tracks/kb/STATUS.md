# STATUS of kb (2026-12-02 06:10 UTC, lead batch 56)

## Gates
gate: KB-G0, KB-G1, KB-G2, KB-G3 signed (KB-G3 2026-11-24, pass with reservations); service mode.
No kb gate is open; nothing of this session changes them.

## Store
- Working kb.sqlite: 768 papers (684 brief + 84 additions; six new this session, run
  kb-20261202-054129-cde73e1: 2201.10333, 2309.08497, astro-ph/9707278, gr-qc/9302019 ok;
  2201.10333 and astro-ph/0210603 "review"), 64 repositories; claims 937-987 of tensor_sota and
  future_work in the working db. Snapshot and QA of this session: see HANDOFF (written there with
  their run ids when they finished; pending otherwise).
- db/current before this session: kb-20261128-bd57a33 (936 claims).
- Metadata: INSPIRE records for the six (titles fit); arXiv API returned HTTP 403 (run
  kb-20261202-053928-a33c161, failed exit 1), so no arXiv licence/dates for them.

## This session
- Reviewed tensor_sota and future_work from artefacts (stage/REVIEW-wave3.md, batch 56): both
  reference scripts rerun bit-identically (R1 kb-20261202-054634-929d124, R2
  kb-20261202-054940-09a4e3e); figures read; one defect fixed (SURVEY.md F9: AthenaK's
  mukhanov_sasaki sources are evaluated every stage; Track E's item 6).
- Claims 937-987 read by the lead (seeded, 16 of 51, run kb-20261202-054331-38b1109): 14/16 right as
  worded; 958 locator incomplete; 940 wrong USR clause. Draw-prefactor claims of 2502.06783 (604,
  824, 825): 604 names L880 only, L881 differs by (2 pi)^(3/4). Correction plan written
  (lead_b56/plans/plan_corrections.json), not applied (writer lock held by the ingest).
- Track B answered (outbox 20261202T055356Z): matter-era correction 3(x cos x - sin x)/x^3 from
  1804.08577 L406/L411; 7.6e-2 (n = 1, a = 16) to 2.9e-4 (n = 8, a = 66), run
  kb-20261202-055029-7484dd1; gauge caveat 1912.00785 L266-271, 2111.09163 L516-540.
- Track E answered (outbox 20261202T055416Z): STOLAS 64^3, sigma = 0.1 sharp shell; neither gauge
  reference treats inflation; review 2109.01398 factor = (9/4)^2 from P_Phi vs P_R times its fit.
- DISK.md: kb-data 23.1 GB, scratch/kb 5.0 GB; nothing deleted (run kb-20261202-055110-2a89bf7).
- Inbox 1-11 acknowledged.

## Failed predictions
- M1 in part: arXiv API metadata refused (403); INSPIRE held.
- I1 in part: two of six papers parse "review", not "ok"; rate 741/768 = 96.5 % (bar 95 %).

## Next
1. Apply plan_corrections.json (dry run, then registered run), then snapshot + QA if not done.
2. Track E's remaining requests 2-5 (two-field spectrum, curvaton f_NL, Florio-Shellard units,
   Artigas mapping) at locators.
3. Class R reading (198 unread) and claims5 second-agent sample (HANDOFF of batch 37).

## Runs, cards
- No card job, no queue entry. 0 card-hours. Local runs only (listed above).
