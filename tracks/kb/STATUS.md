# STATUS of kb (2026-12-06 ~14:25 UTC, lead batch 78)

## Gates
gate: KB-G0, KB-G1, KB-G2, KB-G3 signed (KB-G3 2026-11-24, pass with reservations); service mode.
No kb gate is open. This session changes none of them.

## Store
- db/current -> kb-20261206-3a8816e (new this session): 793 papers (794 manifest rows; 0809.4904 has no TeX
  e-print), 1069 claims on 175 papers, locator rows 1500 of 1500 resolved.
- QA (run kb-20261206-140846-4be8630): parse 765/794 = 96.3 %; golden hybrid 28/32 papers, 23/32 locations;
  rerank 28/25; C8 equation sample 38/41 exact.

## This session (tracks/kb/zero_point/; JOURNAL b78-1..4; decision 0090 item 5)
- Question: what do lattice simulations of inflation and preheating do with the zero-point energy of the vacuum
  modes in the expansion rate? Our solved slice shifts K_0 by -3.766e-7 at 32 cells and -6.0125e-6 at 64
  (core-20261205-165118-6b78e30).
- Predictions first (b78-1, commit d76e5d839). Ten INSPIRE queries. Six e-prints fetched one per call:
  2204.11867, 2404.17654, 2209.13616, 2512.15627, 2406.17468, 2112.08388. 22 sources read at source lines.
- Verdict (ZERO_POINT.md, top paragraph for deck headers):
  - Every expanding-box lattice code lets the fluctuations into the expansion through box averages.
  - The inflation codes put the vacuum gradient energy into the initial H on purpose (2506.11797 L222;
    2102.06378 L640). They do not subtract the UV-divergent energy, since that "would lead to an unphysical
    spatial curvature" (2209.13616 chapter04 L465).
  - The NR codes solve the constraints at linear order and leave the second-order energy as a violation.
  - 2502.06783 says the vacuum energy "might need to be removed" and restricts the band to k <= 4-4.5 aH
    (L380-381).
  - Counter-term in the potential: none found. Printed size of the shift: none found.
  - Our "state the printed shift" ruling is in line with the practice and stricter than it. Where papers act,
    they use a restricted band, not a counter-term.
- Claims 1047-1069 (run kb-20261206-140836-f42fa61). Snapshot, QA and disk (run kb-20261206-140846-4be8630).
- Figure fig_zero_point.png (query counts; continuum estimate R = sigma^4 (H/M_p)^2/(48 pi^2) [JUDGEMENT])
  looked at.
- Posts to orch, core, E-stoch-inf. Inbox (decisions 0086-0090, Delta, release core-v0.14) acknowledged.
- DISK.md: kb-data 31.7 GB (+1.1 GB: one snapshot), scratch/kb 5.0 GB, /data 3.0 T free; nothing deleted.

## Failed predictions this session
- P-ZPQ: z1 gave 130 hits; 2102.06378 was already in the store.
- P-ZP2: the Friedmann codes populate every mode to Nyquist, not a band near aH.
- P-ZP3 in part: no NR code puts the fluctuation energy into K.
- P-ZP1 in part.
- Run A clause I: the thesis was parsed with status "review", score 0.697.
- No failed run.

## Runs and cards
0 card-hours. No queue entry, no card job, no local run of kb going.

## Open for the next kb session
- A second reader for ZERO_POINT.md, given the sources, the locators and claims 1047-1069, not the verdicts.
- A second reader for NOVELTY.md (batch 74). Decision 0088 item 6 says it is owed before a paper claims F1/F2.
- Unread on the zero-point question: CTTK (elliptic initial data, GRChombo), Khlebnikov-Tkachev,
  Prokopec-Roos, the adiabatic-regularisation papers cited by 2502.06783. Fetch only if a task names them.
- Citers of papers A and B with another INSPIRE form; candidates 1408.5002, 2007.03693, 1911.00022, 1708.01734.
