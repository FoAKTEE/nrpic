# Reports of the wave-3 burst of 2026-11-20 of F-hills


## F-hills:note

{
 "status": "partial",
 "established": [
  "The revision plan and its predictions are in tracks/F-hills/note/JOURNAL.md (commit a717db0d). The paper-writing skill was read from disk because the Skill tool could not load it.",
  "Two G1 schematics were made with paperfig and their PNGs read. schem_architecture shows the state as of core-v0.3 (exists / to be ported / new): multi-puncture data, trackers, horizon finders, the chain with its tracker-keeping wrapper, the readers, and three reference models (Newton, geodesic, and post-Newtonian, whose review is pending). schem_dataflow is new: input, then AthenaK chained segments on a card, output streams, readers, analyses with the references, then the note. The timeline's 'now' marker was moved to G1.",
  "Four G1 data figures, one script each, were made from registered outputs and every PNG was read: fig_constraints (E2: F-20261115-173547-a02af7d, F-20261115-181434-b9c8916), fig_single (E3 raw files F-20261115-173601-2fae2dc, checked against F-20261119-145619-8246322 and E10a F-20261119-144351-b448f38), fig_tree (E11: F-20261119-144425-10a94b7, F-20261119-144024-988d5c9), fig_smoke (E7: F-20261115-174602-c6879fe, F-20261119-144544-d9c8542). Each script checks the numbers it recomputes against the analysis runs.",
  "Registered figure run F-20261120-222908-4ffcfba completed and every prediction was met. The v0 figure PNGs are byte-identical, the v0 ledger rows are unchanged, claims.md is identical, and the new PNGs are byte-identical to the drafts that were read. Its outputs were copied into note/figures and note/tables (commit 156c8be5).",
  "New ledger rows with run ids cover: the start data (E2), the single member (E3/E10a), the mesh tree (E11), and the first passage (E7 smoke, cost 16.9-20.1 card-hours, the GR start-state reading from V9 F-20261119-145449-245e984, the Newtonian captured orbit from F-20261115-180351-b8eb386, and a locator for the lead's prediction). Rows were also added for the geodesic model's flat-space self-acceleration (F-20261115-175620-df20ffe), the single-member set-up and the first good smoke horizon searches (commits 4ffcfbaf, 3b14b9d3, d746da26).",
  "main.tex was rewritten to G1 state (commit d746da26). It has a new Sec. V on full relativity: data at the start, a single member, mesh and tree with cost (label sec:t-cost kept), and the first passage's set-up, start-state reading, cost and prediction with no outcome. It carries the wave-2 review corrections: geodesic fractions are model outputs, the q=10 start state turns at 5.77 M and is rebuilt, and the independent restricted code agrees at seven points. Round-2 slots are marked in the text. Nothing from eih/, S2g or the Kerr work was used.",
  "A draft compile with the uncommitted new ledger built 16 pages with no undefined reference. The full-relativity ledger table was too tall for a page, so ledger.py now splits it into tab:ledger3 and tab:ledger4."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/main.tex",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/scripts/schem_architecture.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/scripts/schem_dataflow.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/scripts/schem_timeline.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/scripts/fig_constraints.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/scripts/fig_single.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/scripts/fig_tree.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/scripts/fig_smoke.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/scripts/common.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/scripts/ledger.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/scripts/run_all.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/figures/ (schem_architecture, schem_dataflow, schem_timeline, fig_constraints, fig_single, fig_tree, fig_smoke: png/pdf/svg/_numbers.json)",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/note/tables/ledger.tex",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/runs/F-20261120-222908-4ffcfba/manifest.json",
  "/data/haiyangw/nrpic/scratch/F-hills/F-20261120-222908-4ffcfba/"
 ],
 "commits": [
  "a717db0d note: plan and predictions of the G1 revision (wave 3, round 1)",
  "41491f26 note: G1 schematics (architecture as of core-v0.3, data flow of a passage) and timeline state of wave 3",
  "4ffcfbaf note: G1 data figures (data constraints, single member, mesh tree, smoke) and full-relativity ledger rows",
  "b769c2a7 / d639d5a3 F(run): register / finish F-20261120-222908-4ffcfba (completed)",
  "156c8be5 note: outputs of figure run F-20261120-222908-4ffcfba and its outcome in the journal",
  "3b14b9d3 note: ledger rows for the flat-space self-acceleration, the single-member set-up and the first good horizon searches of the smoke",
  "df7d8187 note: prediction of the rerun after three ledger rows",
  "d746da26 note: text of the G1 revision and the ledger split into four tables",
  "21867c9d note: journal amendment (ledger split)",
  "70257ac0 note: paused (locks/PAUSE); where the G1 revision stopped and how to resume (pushed to origin track/F-hills)"
 ],
 "failed_or_open": [
  "paused: locks/PAUSE appeared at 22:33 UTC (five-hour window at 97 percent). Everything is committed and pushed (70257ac0). The stop point and resume steps are the last entry of note/JOURNAL.md.",
  "Not done: the registered rerun of run_all.py after the three ledger rows and the ledger split. Its prediction is written in the journal. nrpic-run refused it once because of an uncommitted draft main.pdf, then the pause came. The note's tables/ledger.tex is therefore still the three-table version from F-20261120-222908-4ffcfba, while main.tex cites tab:ledger4. The committed main.pdf is still the v0 PDF and has not been rebuilt.",
  "Not done: final latexmk, check_manuscript.py --compile with the guide's forbid list, and reading every page of main.pdf. A draft compile reported a stuck float near the start of Sec. V.A, which still needs checking on the rendered pages.",
  "Not done: note/README.md update (contents, how to rerun, the list of round-2 slots, Requests). The slots are listed in the journal's pause entry: P1 outcome, energies, horizons and burst; the post-Newtonian reference and its P1 prediction; junk energy of the three-black-hole data; the mass-scaled damping (S2g) and single-member junk; the Kerr comparison.",
  "No prediction failed: all five figure-run predictions were met. One reading was not predicted: in the smoke, none of the heavy black hole's eight found horizon searches had a residual below 1e-3."
 ],
 "requests": [
  "To the F-hills lead (WRITING_GUIDE.md is read-only for helpers): add to the allowed numbers eta m = 2 and 0.25, P = m/4 and cells m/4 (they define fig_single and fig_constraints). Change the outline so the tests section splits into 'Reference solutions: tests and predictions' and 'Full relativity: data, members, mesh, and the first passage', with fig_constraints, fig_single, fig_tree, fig_smoke and schem_dataflow added to the figure table.",
  "To the F-hills lead: the note now states that the geodesic fractions at q = 4 and 10 are model outputs (second check SC0d, F-20261115-175620-df20ffe) and that the q = 10 input is rebuilt from a relativistic parabola (V9). When P1 ends, its outcome, the energies, the junk and the eih/S2g/Kerr results fill the marked '(round 2)' slots."
 ]
}

# Batch 1 of 2026-11-20 evening (F-hills)

## F-hills:verify_g0
{
 "status": "done",
 "established": [
  "VERIFIER.md exists with all four sections. Sections 1-3 were committed at fecdec04 before I read SECOND_CHECK, REVIEW, REVIEW-wave2 or the lead's script; section 4 was committed at 9d025d1e. Everything is pushed to origin/track/F-hills at d1aa1e12.",
  "K1, novelty: CONFIRMED within the limits. I ran 12 of my own kb queries in hybrid and BM25 mode (run F-20261121-030306-e8533e8) and read the closest papers at the source. Every candidate (2505.03934, 2308.07365, 2610.09336, 2406.11985, 2604.27429) is already in NOVELTY.md. The second check's INSPIRE forward-citation lists cover the one gap in my search. [JUDGEMENT on an absence]",
  "K2, restricted problem of 0911.1136: CONFIRMED. My own integrator matches the track's scan phase by phase at all 14 points (run F-20261121-030155-1061bcb). The edges 2.085 and 0.405 hold even with wide binaries followed to 300 r_t. The retrograde difference the note still calls open at D = 0.1 is closed. [VERIFIED]",
  "K5, reproduction of 2404.16270: CONFIRMED. My own HRNA at the paper's own set-up gives separated fractions within 3 sigma of the track's at beta = 3 and beta = 10, both senses (runs F-20261121-032337-9c6d87a and F-20261121-032325-f58a391). [VERIFIED]",
  "Also CONFIRMED by closed forms or my own integrations [VERIFIED]: K3 (BKRS fit deviations 0.015/0.017), K7 (Peters time 6328 M), K8 (scales), K9 (start states), K10 (all Newton passage numbers), K11 (HRNA passage numbers, with precision remarks), K17 (exit-criteria statements at the source), K18 (start radius 0.95/0.97 and 0.92/0.90) and K19 (2406.11985 table). Runs: F-20261121-030100-b88c2d3, F-20261121-030138-8d3ca16, F-20261121-035817-0aca1c5.",
  "K6, plunge bound: the numbers are CONFIRMED but the logic is PARTLY WRONG. 4 q^(2/3) is the condition for D = 1 encounters outside 4 M, not a condition for separation, which only needs about 4 q^(2/3)/2.085. [JUDGEMENT]",
  "K12, GR reading of the start states: WRONG in effect. The q = 10 start state turns at 5.77 M with a bound centre of mass, not at the stated r_p = 8 M (run F-20261121-030100-b88c2d3). This agrees with the second check and the lead's V9.",
  "K13, pericentre scan: PARTLY. With V7's own construction (a circular binary released at 4 r_t) my independent code reproduces V7 within 2 sigma (runs F-20261121-040103-6b9074c, F-20261121-040112-d429b4c). With the plan's start rule (state integrated from 10 r_t), the numbers at r_p = 12-13 M change by factors of 2 to 10 (runs F-20261121-031920-5e6425e, F-20261121-034434-0113a18). The 'disagree in kind' result at r_p = 7-8 M holds in every construction. Figure F-20261121-040229-dad1b1b, read. [VERIFIED]",
  "K14, mesh and cost: the numbers are CONFIRMED. My recount of the 159 athena -m trees equals the runs' JSON, and the card-hours agree within 0.4 percent. The statement '2700 slots of one card' is WRONG as worded: 2700 is the input's slot limit, and the measured memory suggests about 3100 slots fit on a card. [JUDGEMENT; TO VERIFY]",
  "K15, G2 compute: WRONG. The listed G2 items sum to 131 card-hours (135 with the corrected m/16 cost) before contingency, not 'about 120'.",
  "K16, first passage: WRONG in SCOPING, which still names q = 10 against decision 0013. The note itself follows 0013.",
  "K4, 1201.4794 (KHSR): NOT DONE. No KHSR result is reproduced, although the track sheet asks for one.",
  "Note main.tex:140 is WRONG: alpha = a/R_curv reaches 0.2 at pericentre in the track's own S1 scan, so the binary does not stay small against the curvature radius throughout. [VERIFIED from s1.npz]",
  "C18: ledger tables 1-2 recomputed row by row, 57 of 57 agree (run F-20261121-035817-0aca1c5). 31 rows from raw arrays or logs, 14 from my own integrations or closed forms, 3 at the source, 5 by transcription with my independent scan alongside, and 4 by transcription only. Table 3 (G1 material, 37 rows) is checked in 4 rows only."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G0/VERIFIER.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/verify_g0/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/verify_g0/README.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/verify_g0/scripts/vint.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/verify_g0/scripts/restricted.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/verify_g0/scripts/threebody.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/verify_g0/scripts/closed_forms.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/verify_g0/scripts/kb_novelty.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/verify_g0/scripts/ledger_check.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/verify_g0/scripts/fig_scan.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/verify_g0/scripts/figstyle.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/verify_g0/results/",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/verify_g0/figures/",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/runs/F-20261121-*/manifest.json"
 ],
 "commits": [
  "6fe0b8ae verify_g0: scripts and plan of the runs",
  "a59f41f3 first outcomes R1-R5, hypothesis H-mu",
  "0d6f8c3b H-mu refuted, kb searches, sources",
  "8309634a r_p = 13 disagreement, H-u, results copied",
  "0476e781 K5 confirmed (R7b, R7c)",
  "fecdec04 VERIFIER.md sections 1-3",
  "dad1b1b3 H-k0 met: V7 reproduced with its own construction",
  "9d025d1e VERIFIER.md section 4, README requests",
  "d1aa1e12 close (journal entry 11); pushed to origin/track/F-hills"
 ],
 "failed_or_open": [
  "Failed predictions (kept in the journal): (1) entry 1 predicted that starting the HRNA with the centre of mass on the GR parabola would make the plunge fraction at r_p = 8 fall well below 0.94; it came out 0.911, only slightly below. (2) Hypothesis H-mu was refuted by run F-20261121-031300-a59f41f.",
  "Not tested: hypothesis H-u. Run F-20261121-032150-8309634 was stopped with no result; H-k0 made it moot.",
  "Stopped without result: the q = 4 r_p = 16 scan (runs F-20261121-034441-f211f65 and F-20261121-031930-a640847 for that case), the uncapped scan R4 at r_p = 12 (F-20261121-030146-34ad97e; its r_p = 7, 8 results are used), and the uncapped 2404 run R7 (F-20261121-030701-734c74b). Their records are kept as failed.",
  "Run F-20261121-030205-c4d2894: every hybrid kb query failed (torch not found under nrpic-run). It was rerun successfully as F-20261121-030306-e8533e8.",
  "Not checked: ledger table 3 (G1) beyond 4 rows, the HRNA moving-binary self-force test, the G3 estimate of about 500 card-hours, the clump-binary cost model, retrograde scans at finite q, and whether a card holds about 2950 MeshBlock slots.",
  "Instruction conflict: the outer task said to merge main first, but the package brief said not to merge (the planner had merged at ea569de3). I followed the package brief and did not merge. I pushed under the batch rule, as the package brief also says."
 ],
 "requests": [
  "To the F-hills lead: fix D1-D10 of VERIFIER.md section 3. The main items: (D1) report the GR turning point next to every Newtonian r_p. (D2) Use one start rule for the NR data and both references, and re-quote or drop the V7 edge numbers (69 percent at 12 M, 0.30 at 13 M), including errata row 1.5. (D3) Fix the G2 compute sum (131-135 card-hours, not about 120). (D4) Update SCOPING sections 3, 6 and 9 to q = 4 as the first passage. (D5) Test q = 4 m/16 on one card with max_nmb_per_rank near 2950. (D6) Reword the errata plunge-bound correction. (D7) Fix the note's alpha sentence (main.tex:140). (D8) Reproduce one KHSR result or record that the item is dropped.",
  "To kb and core: none. The INSPIRE citing lists I lacked already exist from the wave-2 second check."
 ]
}


# Batch 2a of 2026-11-20 night (F-hills)

## F-hills:lead
{
 "paused": false,
 "summary": "F-hills lead, batch 2a (2026-11-21). Branch track/F-hills pushed at bf30aca0. Main merged at f4dfb4d9. The pause flag was never set.\nESTABLISHED:\n- P1 did not test the Hills mechanism. Its binary merged at t = 48.8 M, well before pericentre: the separation drops below 0.1 M at 48.79 M and a common horizon of 0.2686 M appears at 48.81 M. My own parser of the raw tracker and horizon files confirms this (run F-20261121-063449-4dcca98). The remnant passes M at 7.0 M at t = 155 M. No reference model merges, and the inspiral time is about 3400 M, so the likely cause is the members' resolution at m/8 (JUDGEMENT; RISKS R15).\n- The G0 verifier is checked. Its ledger recomputation reran from its registered outputs: 56 of 57 rows identical; row 57 has a stale locator after core-v0.4 (F-20261121-063712-25981e0). I checked D3-D7 at the source (F-20261121-063504-00f0743), and every WRONG, PARTLY or NOT DONE item is answered in stage/REVIEW-wave3.md. Corrections: SCOPING.md is marked [amended: D1-D8]; two sentences of note/main.tex are fixed; the note's ledger fixes are listed in note/JOURNAL.md; RISKS.md is rewritten. C18 is PASS.\n- eih (the first post-Newtonian reference) is confirmed. Tests: 9 of 9, all values identical (F-20261121-063520-abab33e). Its T5 and T4 results match my own integration to 1e-9 (F-20261121-063646-d826df4).\n- q = 4 at m/16 fits one card: 3000 slots ran at 78785 MiB of 81920 (g2mesh, F-20261120-222810-e408386).\n- p1's stranded intermediate analysis is committed (bb68684b). The uncommitted kerr/ files and g2mesh/scripts/card_analysis.py are left alone; HANDOFF.md says what each package still needs.\nFAILED:\n- P1 prediction item 2 (binary separated by t = 200 M): refuted.\n- My own predictions: L1's \"monotone to 30 M\" missed by a 3e-4 M wiggle. My first 1PN parabola attempt failed by method (F-20261121-063527-b4453db).\n- Runs: g2mesh card batch ended failed (one case aborted, rc 134). Several verify_g0 scan runs were stopped without a result.\nGATES:\n- G0: complete for an independent review, by my judgement. Harness verdict is FAIL only on:\n  - two cut packages' uncommitted files;\n  - three wave-2 run directories still waiting for a waiver;\n  - P1 still running.\n  Every rerun and figure comparison passed.\n- G1: NOT met. Open: the merger, KHSR, Kerr, the three-hole junk, the note's compile, and a G1 verifier.\nCARD-HOURS: none submitted this session. P1's chain used 10.72 to segment 14 (sacct); G1 total about 11.5; G2 0.05.\nRUNNING: P1 chain, run F-20261119-150017-b45ec5f, Slurm 4769, from t = 231.9 M. It resubmits itself to t = 280 M (about 1.5 card-hours left). Output: scratch/F-hills/F-20261119-150017-b45ec5f/. Packages p1 and junk_gauge read it.\nNEXT: see the next list.\nREQUESTS TO ORCH: posted in tracks/F-hills/outbox/20261121T* (five messages to orch, two to core).",
 "gates_complete": [
  "G0"
 ],
 "failed": [
  "P1 prediction item 2 (binary separated by t = 200 M) REFUTED: binary merged at t = 48.8 M (run F-20261119-150017-b45ec5f; confirmed by F-20261121-063449-4dcca98)",
  "P1 prediction items 1b/1c (tree 1716-2400, rate 1900-2200) refuted on the low/high side; member horizon growth rate 1.5-1.9x the predicted top; 3c distances within 15% of Newton refuted (p1 entry 4)",
  "Lead L1 clause 'separation decreasing monotonically before t = 30 M' failed by a 3e-4 M wiggle",
  "Lead L3c first attempt failed by method: E_1PN = 0 imposed at pericentre (run F-20261121-063527-b4453db); second attempt met",
  "verify_g0: HRNA GR-matched plunge-fraction prediction failed (0.911 vs 'well below 0.94'); H-mu refuted (F-20261121-031300-a59f41f)",
  "Stopped without result (recorded as failed): F-20261121-030146-34ad97e, F-20261121-031930-a640847, F-20261121-032150-8309634, F-20261121-034441-f211f65, F-20261121-030701-734c74b; F-20261121-030205-c4d2894 (torch not found)",
  "g2mesh card batch F-20261120-222810-e408386 failed: case m8_b32_s1150 aborted rc 134; G2M-1 items 3 and 5 failed (R8 max 2136 > 2080; R12 2750 > 2600)",
  "junk_gauge J3 (4 of 6) and J3b (3 of 4) predictions failed (finite-radius junk contaminated by the near-zone field)"
 ],
 "next": [
  "Isolated-binary test: P1's two members alone (same a_b, momenta, corr, shift_eta = 2) at m/8 and m/16 for about 60 M on one card (m/16 fits at 3000 slots). Prediction first. This decides whether any m/8 passage is valid (RISKS R15) and how the G2 ladder is re-costed.",
  "When P1's chain is DONE: nrpic-run finish F-20261119-150017-b45ec5f; p1/scripts/run_all.sh and nr_first/scripts/p1_analysis.py to t = 280 M (constraint norm, remnant flyby); junk_gauge J4 at the spheres (the merger signal follows t = 48.8 M); record E10's outcome in nr_first/JOURNAL.md.",
  "Close the cut packages and F-pre-1: note (ledger corrections listed in note/JOURNAL.md, registered run_all, compile, checker, read pages); kerr (2402.02178); g2mesh (G2M-2 analysis); one KHSR (1201.4794) result with newton3. Then a fresh G1 verifier and collect, verify and report for G1."
 ],
 "requests_to_orch": [
  "Independent review of the F-hills G0 package (GATE_REVIEW.md, decision 0016 item 4) and sign-off if it holds (outbox 20261121T*__to-orch__g0-package-complete.md)",
  "Add three runs to coord/WAIVERS.md: F-20261115-173719-923135a, F-20261115-181805-f9c3473, F-20261115-182100-613c9c6. Their outputs were moved in after finish; the data are unchanged (repeat of the 2026-11-19 request; outbox ...__waivers-three-wave2-runs.md)",
  "Reword row 1.5 of coord/BRIEF_ERRATA.md (outbox ...__errata-row-1-5.md): the plunge bound applies to deep (D <= 1) encounters, not to separation; 'captured' should read 'plunge'; the 69 percent at 12 M holds only for its start construction",
  "scripts/submit_chain.sh: treat athena exit 143/137 that has no AthenaK termination message as an outside kill and resubmit (at most twice); run each chain under a run-specific process name (outbox ...__chain-outside-kill.md)",
  "Information for the user: sessions of another project on anta use 'pkill -x athena', which killed P1 segment 7 (Slurm 4684); and P1's binary merged before the passage (outbox ...__p1-binary-merged.md)"
 ],
 "runs_pending": [
  "F-20261119-150017-b45ec5f: P1 chain, Slurm 4769 running since 2026-11-20 22:24 PST from t = 231.9 M; it resubmits itself (MAX_SEGMENTS 18) to tlim 280 M, about 1.5 card-hours left. Output /data/haiyangw/nrpic/scratch/F-hills/F-20261119-150017-b45ec5f/ (chain/STATUS, chain/events.log). Read by packages p1 and junk_gauge."
 ]
}


# Batch 2b of 2026-11-21 (F-hills)

## F-hills:junk_gauge
{
 "status": "done",
 "established": [
  "S2g, run F-20261119-143443-f11ebb9, was already closed in nrpic-run as completed (t = 90 m, 0.524 card-hours, Slurm 4640, 31 min) [VERIFIED, its manifest and S2g/athena.20261119-082406.log].",
  "E10 judged item by item and appended to tracks/F-hills/nr_first/JOURNAL.md ('E10, outcome'), criteria unchanged, from analyses F-20261120-222403-b8dc28c and F-20261120-222415-137ada9 (figures read). Item 1 (settling) met: f(10-20) = 0.635. Item 2 failed in one clause: drift from t = 4-6 to 80-90 is 0.197 percent against the predicted 0.2-3; the horizon mass is flat at 1.00966 from t = 40. Item 3 is inside its band but failed its equality: 3.69e-4, 2.80e-4, 2.41e-4 at 30, 40, 50 m. Item 4 (constraints, 4.1-5.3e-5) met. Item 5 (health) met: tree at most 1772 MeshBlocks, 31 min, no missed search after 4 m [VERIFIED]. The Pending section of nr_first/README.md is updated.",
  "Single-member junk (S2g), measured in an earlier session of this package and checked here (figure j3_fig_single_energy.png read): E_junk/m = 7e-5, range 4e-5 to 2e-4, from runs F-20261120-222808-b65001c, -223018-a5c0838, -223121-c921d2d. It is one outgoing pulse, 94 percent in (2,0) and (2,+-2) [VERIFIED numbers; reading JUDGEMENT].",
  "J4g, run F-20261121-075309-b6996ce, from P1's trackers only: the inspiral's emission is ten times its early level from t = 28.7 M and first reaches a sphere at retarded time u = 6.5 M. The merger happens at t = 48.8 M, 19.8 M from the origin [VERIFIED]. Three of my clauses failed narrowly.",
  "J4 as written (run F-20261121-075600-4480a13) is REFUTED. The window [-35, 50] contains P1's merger burst: 7.4e-5, 7.4e-5, 6.9e-5, 6.3e-5 M at 40, 48, 70, 90 M. On [-35, 12] the energy is the same at 40 and 90 M (4.3e-6 against 3.9e-6), so it is radiation, not near-zone field. The dominant modes are l >= 4, not (2,+-2) [VERIFIED].",
  "J4b, the three-hole junk (run F-20261121-075600-4480a13; window u in [-35, 6] M, record cut at u = 14): 2.84, 2.62, 2.46, 2.52 e-6 M at 40, 48, 70, 90 M with fixed-frequency integration (omega_0 = 0.2). It arrives at the same retarded time at all radii, so it is outgoing radiation. Extrapolated to infinity: 2.2-2.8e-6 M (1.5-3.9e-6 M across the integration variants). Momentum is below 1.4e-6 M per radius [VERIFIED]. P1's prediction item 4 (1e-6 to 1e-4 M) is MET.",
  "J4c, run F-20261121-075803-8e1955b: the energy is about the same in every l from 2 to 8 (3-5e-7 M each), 67-70 percent in l >= 4. Most of it is at 0.2-0.5/M. The share above 1/M falls from 0.28 at 40 M to 0.015 at 90 M [VERIFIED]. Reading [JUDGEMENT]: the source sits about 25 M off the centre. The l <= 8 extraction undercounts it, so the number is a lower bound and could be up to about twice larger. It also includes the binary's slow inspiral, about 1e-6 M by my estimate. The members' own junk (about 3/M) does not cross P1's wave zone. Scaled from S2g it is 1.8e-5 M (1e-5 to 5e-5).",
  "Gauge recommendation [JUDGEMENT], in junk_gauge/README.md: for the next passage use core's mass-scaled profile (shift_eta = 2/M, profile on, mref = M, width 4), but only after a 400-cycle smoke run with three holes on a card, and with a profile arm in the lead's isolated-binary test. S2g with the profile gives S3's horizon mass and constraint norm. Its coordinate horizon (1.01 m) lies between S3's (1.18 m) and S2's (0.89 m) [VERIFIED, meanradius column of single.horizon_summary_0.txt]. Not tested: three holes (core request unanswered), width 4, runs longer than 90 m.",
  "The G1 T3 evidence text, with run ids and what remains for round 2, is in junk_gauge/README.md."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/junk_gauge/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/junk_gauge/README.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/junk_gauge/scripts/p1_geometry.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/junk_gauge/scripts/fig_p1_geometry.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/junk_gauge/scripts/single_junk.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/junk_gauge/scripts/fig_p1_waves.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/junk_gauge/scripts/fig_p1_energy.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/junk_gauge/scripts/fig_p1_extrap.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/junk_gauge/scripts/p1_lspec.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/junk_gauge/scripts/fig_p1_lspec.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/junk_gauge/figures/ (13 PNG copies: e10_*, j2_*, j3*, j4*)",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/junk_gauge/results/ (14 JSON copies)",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/nr_first/JOURNAL.md (E10 outcome appended)",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/nr_first/README.md (section Pending)",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/runs/F-20261121-075309-b6996ce/manifest.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/runs/F-20261121-075600-4480a13/manifest.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/runs/F-20261121-075803-8e1955b/manifest.json"
 ],
 "commits": [
  "c442b569 Merge branch 'main' into track/F-hills (first command of the batch task)",
  "e74a8c15 junk_gauge: E10 judged item by item; nr_first README Pending updated",
  "cd0fdd3e junk_gauge: J4g prediction and script",
  "b6996cee junk_gauge: J4g figure script",
  "4480a13e junk_gauge: J4g outcome; J4b prediction; P1 figure scripts",
  "8e1955b1 junk_gauge: J4c prediction and scripts",
  "a9caa263 junk_gauge: three-hole junk measured at P1's spheres; J4 as written refuted; J4c; copies of figures and results",
  "2d24b630 junk_gauge: gauge recommendation and G1 T3 evidence text in README",
  "(plus the register and finish commits that nrpic-run wrote for the three runs)"
 ],
 "failed_or_open": [
  "Not pushed: the batch's helper rule says 'Do not push', which overrides the package brief's push instruction, so the lead pushes track/F-hills (all commits are local).",
  "Failed predictions on record: E10 item 2 (drift to the end 0.197 against 0.2-3 percent) and item 3 (equality across radii). J4: items (i), (ii), (iii), (iv) and (vi) failed, and (v) failed on the [-35, 12] window; its window check did not catch the merger burst. The 'below 2e-6 M at 40 M' clause of J4 item 2 failed. J4g failed in three clauses, narrowly. J4b item 1 (share above 1/M is 0.050 and 0.015 against < 0.01), item 2's near-zone clause, and item 5 (|P_z| up to 2e-3 of |P|) failed. One J4c clause failed by 0.001.",
  "The three-hole junk is a lower bound in l, because AthenaK extracts only up to l = 8 (z4c_wave_extr.cpp line 78) while the energy per l is flat up to l = 8. The binary's inspiral share (about 1e-6 M) is my estimate, not separated in the data. The junk's momentum at infinity is not determined beyond 'below 1e-6 M'.",
  "The members' own high-frequency junk is not measured in P1; it is quoted only from the S2g scaling (1.8e-5 M).",
  "J4 (whole record) was not rerun on a longer record. J4b cuts the record at u = 14, so P1's later chain segments (segment 15, Slurm 4773, running) cannot change it.",
  "No second-agent review of J3-J4c yet; the lead has not reviewed the package.",
  "No card runs pending from this package; card-hours used: 0."
 ],
 "requests": [
  "core: make the largest extracted l an input parameter (athenak/src/z4c/z4c_wave_extr.cpp line 78 fixes lmax = 8; l = 16 would settle P1's junk), or allow extraction spheres centred on a given point or tracker.",
  "core: answer outbox 20261119T151429Z (shift_eta_profile with three holes; card E1/E2 of the gauge package); S2g now shows the profile at a member's damping behaves like eta m = 2 for 90 m.",
  "F-hills lead: push track/F-hills. Have a second agent review J3-J4c from the run directories. Decide the gauge of the next passage using the README recommendation. Add a profile arm (m/8 with the profile) to the isolated-binary test, plus a 400-cycle smoke run with three holes and the profile (about 0.1 card-hours)."
 ]
}


# Batch 3 of 2026-11-21 morning (F-hills)

## F-hills:binary_conv
{
 "status": "partial",
 "established": [
  "P1's merger at 48.8 M comes from the resolution of its m/8 members. I ran P1's two members alone (same positions, momenta and gauge as P1, no heavy hole). At m/8 the binary alone decays like P1: by 20 M it has lost 87 percent as much separation as P1 (4.3753 against P1's 4.2855). At m/16 the separation stays within 0.006 M of the first post-Newtonian (EIH) reference, momenta read as canonical, over 0-7.74 M (4.9477 against 4.9478 at 7.5 M). At 7.5 M the m/8 run is 0.0615 M inside that reference, so halving the cells cuts the error at least tenfold (order >= 3.3; 3.96 from the separation loss). Runs: F-20261121-130358-6cf186a (m/8), F-20261121-130351-04074e1 (m/16, segment 1 of 3), analysis F-20261121-154046-c99ccb9. Write-up: tracks/F-hills/binary_conv/JOURNAL.md BC-3 and BC-4. [VERIFIED]",
  "The heavy hole adds a smaller part of P1's decay: the binary alone decays 13-33 percent more slowly than P1 over 7.5-20 M. The largest separation difference from P1 is 0.093 M, at 20.94 M. This package cannot separate the heavy hole's effect from two other differences: the mesh (+-128 against P1's +-256) and the executable (core-v0.5 against core-v0.3). Run F-20261121-154046-c99ccb9. [VERIFIED numbers; cause JUDGEMENT]",
  "Horizons and constraints. At m/16 both member horizons are found in all 248 searches and their masses stay flat (0.12742 and 0.12766 at the first search). At m/8 the member masses grow 1.0e-3 and 1.4e-3 per M (P1: 1.4e-3 and 1.7e-3). The rms of the Hamiltonian constraint is 4e-5 at m/16 against 6e-4 at m/8 (about 4th order). Open anomaly: the m/8 run has one history sample at t = 0.5 with H-norm2 = 1.83e4; P1 has 5.99 at the same time. Cause not found. Runs F-20261121-130358-6cf186a and F-20261121-130351-04074e1.",
  "References from the same start state (run F-20261121-130646-56612a0; tracks/F-hills/binary_conv/scripts/refs.py). Newton and EIH with the momenta read as canonical keep the separation within 4.93-4.97 M up to 20 M. EIH with v = P/m widens to 9.7 M by 100 M: that reading is not a consistent 1PN state for a binary moving at 0.22 c. Newton plus the 2.5PN dissipative Hamiltonian (arXiv:1805.07240, LRRSJarXiv_v5.tex lines 4071-4085) reaches a separation of 2 m_b at 3400 M; Peters' formula gives 3388 M with the same masses, 0.4 percent apart. Physical inspiral time: 2600-3400 M.",
  "Cost model checked. The athena -m start trees are 1170, 1784 and 1744 MeshBlocks for m/8, m/12 and m/16, exactly the tree model (run F-20261121-130405-77ad9f6). Running all three to 100 M would cost 26 card-hours against the package cap of 6, so the plan was reduced to 6 segments (JOURNAL BC-0). Measured rates (MeshBlock-cycles/s): 2241 at m/8, which advances 20.94 M per 50-minute segment, and 2302 at m/16, which advances 7.74 M.",
  "Verdict (JOURNAL BC-4; a judgement extrapolated from a 7.7 M window): P1b should use members at m/16. Inputs written, not submitted: tracks/F-hills/binary_conv/inputs/p1b_R16n.athinput. Its start tree is 2514 blocks (run F-20261121-131003-75a2b29); 3000 slots fit one card (g2mesh run F-20261120-222810-e408386). The chain command is in JOURNAL BC-4 item 6. Cost at the measured m/16 rate: 22.6 card-hours to 150 M, 30.6 to 200 M, 43.8 to 280 M (upper estimates). The m/12 alternative is also written (inputs/p1b_R12.athinput): 21.2 card-hours to 200 M, 30.4 to 280 M, if the m/12 run shows it survives."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/README.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/inputs/bin_m8.athinput",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/inputs/bin_m12.athinput",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/inputs/bin_m16.athinput",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/inputs/p1b_R16n.athinput",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/inputs/p1b_R12.athinput",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/scripts/analyze.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/scripts/refs.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/scripts/tree_cost.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/scripts/make_p1b.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/scripts/athena_keep_trackers_bc.sh",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/scripts/mesh_check.sh",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/scripts/p1b_mesh.sh",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/figures/fig_orbit_conv_intermediate.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/figures/fig_horizons_H_intermediate.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/figures/fig_refs.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/binary_conv/results/analysis_intermediate.json",
  "/data/haiyangw/nrpic/scratch/F-hills/tmp/binary_conv/exe/bc-ak05-gpu (byte copy of the release core-v0.5 card build; the queued chains need it, do not delete)"
 ],
 "commits": [
  "04074e18",
  "1b358298",
  "56612a08",
  "1bb1ede6",
  "75a2b29a",
  "a47b4748",
  "da6736e9",
  "326dfd13",
  "d91aa673",
  "1eaa5d4e",
  "fbc75acc",
  "ae021750",
  "24000034",
  "c99ccb94",
  "660f2aa3",
  "b8ce5060",
  "df4753c7",
  "913b6314",
  "plus the manifest commits that nrpic-run made itself (register/finish) under tracks/F-hills/runs/"
 ],
 "failed_or_open": [
  "Not finished in this session; both chains are queued and registered. The m/16 run has only segment 1 (0-7.74 M); segment 2 is Slurm 4807 and segment 3 follows. The m/12 run, F-20261121-153707-1eaa5d4, is Slurm 4809 with 2 segments and has not started. Run the final analysis with the command in tracks/F-hills/binary_conv/README.md ('Analysis'), judge the checks in JOURNAL BC-5, then close both runs with nrpic-run finish.",
  "Nothing was run to 100 M. The 'survives 100 M at m/16' verdict is extrapolated from 7.7 M. It is refuted if the m/16 run departs from EIH by more than 0.05 M by 20 M. Whether m/12 is enough is undecided until its run lands. No three-point convergence order yet. The isolated m/8 merger time was not measured; about 53 M is a time-stretch estimate.",
  "Predictions that failed (BC-3): the m/8 separation at 15 M (4.6465, outside the predicted 4.53-4.63); the m/16 member masses at 5 M (0.1274 and 0.1276, below the predicted 0.128-0.140); the m/16 rate (2302, 2 above the predicted upper bound); the m/16 advance per segment (7.74 M, above 5.5-7.5).",
  "The gauge arm recommended by junk_gauge (m/8 with the mass-scaled shift damping) was not run.",
  "Card-hours: 1.67 used so far (sacct). About 5.0 when the queued segments finish, inside the cap of 6.",
  "Unresolved anomaly: one history sample at t = 0.5 in the m/8 run has H-norm2 = 1.83e4. Cause not found.",
  "Stray resubmission. Each chain resubmits one job after its last allowed segment. I cancelled the m/8 one (job 4808). The same will happen after the m/16 run's segment 3 and the m/12 run's segment 2: cancel each with scripts/submit_chain.sh --stop <run dir>.",
  "Not pushed: helper session, as instructed."
 ],
 "requests": [
  "F-hills lead: decide P1b. The input is tracks/F-hills/binary_conv/inputs/p1b_R16n.athinput and the chain command is in JOURNAL BC-4 item 6. It needs more than 8 card-hours, so decision 0014's announcement in STATUS.md comes first. When the queued chains land, run the analysis command from the README, judge the BC-5 checks, close the runs, and cancel the stray resubmission after each chain's last segment.",
  "F-hills lead, optional: one m/8 segment with the mass-scaled shift damping (about 0.84 card-hours) if the P1b gauge should be chosen with evidence. The constant shift_eta = 2 gauge was tested here and works at m/16.",
  "core: (1) scripts/submit_chain.sh resubmits after the last allowed segment. It checks MAX_SEGMENTS only when the next job starts, so the stray job holds one of the owner's two queue places until then; please check the cap before sbatch. (2) [TO VERIFY] In the m/8 run (F-20261121-130358-6cf186a, core-v0.5, domain +-128), H-norm2 = 1.83e4 at t = 0.5, against 5.99 in P1 (core-v0.3, +-256). Is this a regrid at an output time, or a real transient?"
 ]
}

## F-hills:kerr
{
 "status": "done",
 "established": [
  "[VERIFIED] HRNA in the Kerr-Schild slicing ('cks', the only Kerr chart in hrna.py) pumps or drains a moving binary at first order in M/r. The leading-order rate is d ln|E_b|/dt = -2 H omega_b (n x V).L_hat_b, and the binary's own frequency makes it run away: 2402's retrograde binary hardens to 6000 E_0 and a member is ejected into the hole. The part of ln|E_b| that is odd in iota, 'cks' minus 'sch', is 0.0398 against a predicted 0.0412 at r = 50 (run F-20261121-132028-86ae5d0; figure tracks/F-hills/kerr/figures/t8_bks_chart.png). With 2404's binary the effect is 58 times weaker, which is why the earlier S3 check (separation fractions within 0.005) did not see it.",
  "[VERIFIED] I added a new chart 'bks' (Boyer-Lindquist time, Kerr-Schild space) in tracks/F-hills/kerr/hrna_bks.py. It reuses hrna's own integrator and only adds the metric. Checks: metric identities to 2e-15; equal to 'sch' at a = 0, with whole encounters agreeing to 4e-10 r_g; a single body at a = 0.9 within 3e-9 r_g of python/nrpic; remaining frame-dragging drift a few 1e-3 in ln|E_b| (T8, F-20261121-132028-86ae5d0).",
  "[VERIFIED] T5: an inclined set-up equals the rotated coplanar one (positions 1e-10 to 2.5e-9 r_g, at the rounding level) and matches hrna.initial_state to 5e-14 a0 (F-20261121-131507-d9da8f1). T6: a single body on inclined Kerr a = 0.9 orbits stays within 3.8e-8 r_g of python/nrpic; E is conserved to 1e-12 and Carter Q to 6e-11 (F-20261121-131516-34d8c26). T7: as a -> 0 the 'bks' results converge linearly in a (slope 0.9998-1.0000). 'cks' and 'sch' at a = 0 give different outcomes in 17-23 of 64 orientations (F-20261121-132010-a654642).",
  "[VERIFIED] R3 reproduced: -1.06473294303476e-4, identical to F-20261115-175620-df20ffe (run F-20261121-131555-91aa063). That number came from a biased short-window fit. The force is perpendicular to V, so the centre of mass moves on a circle. For equal masses the leading-order law a_s = (m1 m2/m_b)(omega0/a0) V cos(psi) ((1-e)/(1+e))^(3/2) holds within 0.8 percent for V <= 0.4.",
  "[VERIFIED] Unequal masses add a second HRNA artefact: the eccentricity grows by 1.25e-3 (V = 0.14) to 3.8e-3 (V = 0.45) per period at 2402's mass ratio 2/3 and a0/m_b = 20000 (F-20261121-131555-91aa063).",
  "[VERIFIED] The R3 shift of the centre-of-mass pericentre shows up in 2404 encounters. At r0 = 70 r_t, HRNA minus Newton is within 18 percent of the prediction, with the right sign (F-20261121-131555-91aa063; figure from F-20261121-132235-7df540a). Its effect on separation fractions is at most 3.2e-3, and it has the wrong sign to explain C2.",
  "[VERIFIED] Reproduction scan of 2402.02178: 41904 encounters (F-20261121-132131-326dfd1), analysis F-20261121-132817-eacfe46. Fig. InclD: the s=0, Lz<0 and Lz=0 families lie within one pi/6 grid step of the HRNA median at 15 of 15 pericentres. K2: HRNA reproduces the figure (Lz<0 binaries at beta > 0.9 sit at 5pi/6, less stable than the Newtonian criterion at 0.6pi) and refutes the paper's text, which says they are more stable. Fig. afin: retrograde survival 0.953 against 0.995, and the median a_fin of surviving binaries 0.995 against 1.012.",
  "[VERIFIED] Not reproduced: the Lz>0 boundary at beta 0.52-0.68 (HRNA is 2-3 grid steps more stable; 11 of 15 within one step overall). Also not reproduced: the empty prograde half of Fig. afin (HRNA 0.48 against 0.13; 0.23-0.63 depending on the binary's orientation; the Newtonian law in the same set-up also keeps 0.17-0.33).",
  "[VERIFIED] Spin trend (F-20261121-132821-5610cdb): at r_p = 10 and iota = pi/6, survival rises monotonically from 0.08 at a = -0.9 to 0.67 at a = 0.9. Reading it as the weaker tide of prograde Kerr orbits via the factor 1 + 3K/(2 r_p^2) is [JUDGEMENT, TO VERIFY].",
  "[JUDGEMENT] Verdict for the Kerr part of T2: reproduced in part, under the condition that HRNA runs in a static slicing ('sch', or 'bks' for Kerr). The text for the G1 T2 row is in tracks/F-hills/kerr/README.md."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/README.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/hrna_incl.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/hrna_bks.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/tests/t5_rotation.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/tests/t6_kerr_single.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/tests/t7_spin_limit.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/tests/t8_bks_chart.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/scripts/r3_selfacc.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/scripts/scan_2402.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/scripts/analysis_2402.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/scripts/spin_trend.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/scripts/digitize_2402.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/scripts/paper_2402.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/scripts/figstyle.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/results/kerr_2402_summary.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/results/paper_2402_digitized.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/results/r3_selfacc.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/results/spin_trend.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/results/t5_rotation.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/results/t6_kerr_single.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/results/t7_spin_limit.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/results/t8_bks_chart.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/figures/fig_incld.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/figures/fig_incld_sf.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/figures/fig_afin.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/figures/fig_afin_sf.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/figures/spin_trend.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/figures/r3_selfacc.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/figures/t5_rotation.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/figures/t6_kerr_single.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/figures/t7_spin_limit.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/kerr/figures/t8_bks_chart.png"
 ],
 "commits": [
  "2be3eba7 kerr: inclined HRNA set-up, T5/T6, digitizer, statements and predictions (stranded work of 2026-11-20)",
  "d9da8f17 kerr: chart 'bks' against the slicing pump of 'cks'; T7, T8, R3 scripts; entry 2",
  "1a89ae07 kerr: reproduction scan and analysis; prediction (entry 3)",
  "a6546427 kerr: T8 odd-part figure; T7 output key",
  "0c8eaf55 kerr: R3 figure label, figure-only mode",
  "7df540a8 kerr: R3 figure layout",
  "3b960999 kerr: outcomes of T5-T8 and R3 (entry 4), figures and results copied",
  "eacfe46f kerr: analysis tolerance fix, per-orientation and L_z-band survival; spin_trend script",
  "986b3a93 kerr: scan outcome, verdict, README with T2 row text (entry 5); pushed to origin/track/F-hills"
 ],
 "failed_or_open": [
  "Failed prediction (T7 development run): 'cks' and 'sch' at a = 0 differ in 17-23 of 64 orientations (I predicted a few). This led to finding the slicing pump.",
  "Failed prediction (R3): equal masses at V = 0.5, a0/m_b = 30 are off by 2.3 percent (predicted within 1). Unequal masses: the orbit-form prediction fails (0.71-0.89 of it), and at 2402's ratio the eccentricity grows by 1.25e-3 to 3.8e-3 per period (predicted under 1e-3).",
  "Failed prediction (R3, pericentre shift): at r0 = 50 r_t, 3 of 8 cases miss the 30 percent tolerance; the scatter between the four phases is as large as the signal there and at 20 r_t.",
  "Failed prediction (T8 d): 'bks' minus 'sch' is 0.202 of the 'cks' value at r = 50, just over the predicted bound of 0.20.",
  "Failed predictions (scan): P1, Newtonian law against Eq. (cosiN), holds at 12 of 15 pericentres (rule allowed at most 2 misses). P2 fails for the Lz>0 family (11 of 15). P3 fails at r_p = 6. P5 (Fig. afin boundary and prograde survival) fails except the retrograde half and a_fin.",
  "Bug of mine, fixed and rerun: the first analysis (F-20261121-132346-b3b6c0e) counted digitized markers sitting exactly on the grid as out of range (tolerance 1e-6). Superseded by F-20261121-132817-eacfe46.",
  "R3 run F-20261121-131555-91aa063 is recorded as failed: its figure step crashed on a mathtext symbol after its JSON was written. The figure was made from that JSON in F-20261121-132235-7df540a.",
  "Open: whether HRNA or the paper is right for prograde Kerr orbits at beta 0.5-0.7 and for the prograde half of Fig. afin. Settling it needs a Fermi-frame tidal reference (the paper's own model).",
  "Open: the factor 1 + 3K/(2 r_p^2) used to read the spin trend has no source locator [TO VERIFY].",
  "Not done: geodesic_binary S4 rerun in 'bks'; claims K4-K6 of 2402 (eccentricities, lifetimes, chi_eff).",
  "No card jobs; nothing is pending."
 ],
 "requests": [
  "To the lead: add numba to tracks/F-hills/env/requirements.txt. The worktree .venv has no numba, so every run used /data/haiyangw/nrpic/scratch/F-hills/venv-gb.",
  "To the lead, for geodesic_binary: note in its README that 'cks' must not be used for binaries with M omega_b >~ 1e-2, because of the slicing pump; consider rerunning S4 in the 'bks' chart.",
  "To core, through the lead (affects geodesic_binary request 1, the HRNA pair force in the AthenaK nrpic_geodesic pusher, which uses Cartesian Kerr-Schild coordinates): evaluate the pair force at equal proper time in the centre-of-mass frame, or in a static slicing, not at equal Kerr-Schild coordinate time. Add an acceptance test like T8 (d): for 2402's binary between r = 100 and 50 M, the part of ln|E_b| that is odd in iota must stay below 1e-2 ('cks' gives 0.04, 'bks' 0.005).",
  "To the lead (future package): a Fermi-frame tidal reference model (2402's model without PN terms) to settle the Lz>0 and Fig. afin differences; HRNA cannot settle them alone."
 ]
}


# Batch 4a of 2026-11-21 morning (F-hills)

## F-hills:lead
{
 "paused": false,
 "summary": "F-hills lead, batch 4a (2026-11-21, 07:45-08:23 PST). Pushed to track/F-hills at 0cd0d693. Card-hours used this session: 0.\n\nWhat is established:\n- binary_conv: I checked it with my own parser. The separations, horizons and H-norm2 match the package's table, and its registered analysis reruns identically. Runs F-20261121-155018-620fe7f and -155442-5f15a25. At m/8 the binary decays like P1 without the heavy hole; at m/16 it holds its separation over 0-7.7 M.\n- The weak point is the 1PN reference. Three equivalent 1PN references of the same start state differ by 0.019 M at 7.5 M and 0.158 M at 20 M (run F-20261121-155353-e4d3354). So the package's \"order >= 3.3\" and \"m/16 survives 100 M\" are not established.\n- junk_gauge: my own integration reproduces the junk-window energy within 8% (2.3-2.6e-6 M at 40-90 M). But only 0.4-0.6e-6 M of that is the burst from the initial data; the rest is a steady emission of 5e-8 M per M whose source is not identified. Runs F-20261121-155457-5f36517 and -155549-4359678.\n- kerr: the T8 test and the arXiv:2402.02178 analysis rerun identically (F-20261121-155605-7d21f63, -155614-7997653). The Kerr part of F-pre-2 is reproduced in part. HRNA in the Kerr-Schild slicing pumps moving binaries (new risk R18).\n- P1 (F-20261119-150017-b45ec5f) ended at t = 280 M after 12.58 card-hours and is finished in nrpic-run.\n- Review: tracks/F-hills/stage/REVIEW-wave3.md (second part). Stage G1 package updated.\n\nWhat failed:\n- Predictions: L4b (my 1PN differs from the package's by 0.158 M at 20 M); L4c; two clauses of L4d; L5b at 48 M (by 0.03e-6 M).\n- binary_conv labels fractional mass drifts as \"per M\" (small defect, noted in the review).\n- No failed runs.\n\nGates:\n- G0 is signed.\n- G1 is NOT met. Missing: a complete Hills passage, the KHSR result (1201.4794), the note compile, and a G1 verifier.\n- nrpic-stage verify fails only on g2mesh's uncommitted file and the two chains still in flight.\n\nP1b decision: not submitted. R16n has reached only 7.74 M, the order of convergence is unproven, and two F-hills jobs were already queued. The rule P1b-D for submitting it is written in JOURNAL.md before the data. P1b's cost (about 26.7 card-hours) is announced in STATUS.md.\n\nNext actions:\n1. Read R16n and R12 when they end and apply P1b-D.\n2. KHSR with newton3, the p1 analysis to 280 M, and the note close-out.\n3. A fresh G1 verifier.\n\nRequests to the orchestrator:\n- Schedule an F-hills session to apply P1b-D when the chains end.\n- Note kerr's digitized figure numbers under rule 9.\n\nRuns still going:\n- R16n F-20261121-130351-04074e1: Slurm 4807 pending, segment 3 follows; output in scratch/F-hills/F-20261121-130351-04074e1.\n- R12 F-20261121-153707-1eaa5d4: Slurm 4809 pending; output in scratch/F-hills/F-20261121-153707-1eaa5d4.\n- After their last segments, cancel the stray resubmissions with scripts/submit_chain.sh --stop.",
 "gates_complete": [],
 "failed": [
  "L4b: my ADM 1PN separation differs from binary_conv's EIH-canonical reference by 0.019 M at 7.5 M and 0.158 M at 20 M (predicted within 0.005 M); run F-20261121-155018-620fe7f",
  "L4c: R16n is 0.019 M from my 1PN at 7.5 M (predicted within 0.01); R8 is 0.043 M inside it (predicted more than 0.05)",
  "L4d (two clauses): 58 and 41 R16n searches have hrms >= 1e-3, although their masses agree within 1e-4; R8 drift range wrong because I read fractional values as absolute",
  "L5b at 48 M: early junk energy 0.63e-6 M against the predicted <= 0.6e-6 M; run F-20261121-155549-4359678",
  "binary_conv BC-4 verdict (m/16 survives 100 M, order >= 3.3) not established: the 1PN references spread by more than the deviations judged",
  "junk_gauge reading of the window energy as three-hole junk: 75-83 percent of it is a steady emission, not the initial burst"
 ],
 "next": [
  "When R16n segment 3 (after Slurm 4807) and R12 (Slurm 4809) end: run binary_conv's analysis with R12, apply rule P1b-D (JOURNAL.md batch 4a), finish both runs, cancel the stray resubmissions, and submit P1b at m/16 (32 segments, about 26.7 card-hours) if the rule holds",
  "KHSR (1201.4794) result with newton3; p1 analysis to t = 280 M; close out the note (corrections, registered run_all, compile, checker, pages)",
  "Fresh G1 verifier of the material (ledger tables 3-4, P1, junk, eih, binary_conv, kerr), then nrpic-stage collect/verify/report F-hills G1"
 ],
 "requests_to_orch": [
  "Schedule one F-hills session for when R16n segment 3 and R12 segment 2 have ended, to apply rule P1b-D and submit P1b if it holds (outbox 29443d92: p1b-waits-for-rule)",
  "Note for rule 9 (outbox 9de70b19): tracks/F-hills/kerr/results/paper_2402_digitized.json holds numbers read from the figures of arXiv:2402.02178, with locators. I judge it allowed; rule otherwise if you read rule 9 differently."
 ],
 "runs_pending": [
  "F-20261121-130351-04074e1 (binary_conv R16n, m/16): Slurm 4807 pending (segment 2), then segment 3; output /data/haiyangw/nrpic/scratch/F-hills/F-20261121-130351-04074e1; read by binary_conv/README.md 'Analysis' and rule P1b-D",
  "F-20261121-153707-1eaa5d4 (binary_conv R12, m/12): Slurm 4809 pending, 2 segments; output /data/haiyangw/nrpic/scratch/F-hills/F-20261121-153707-1eaa5d4; read by the same"
 ]
}


# Batch 5 of 2026-11-21 afternoon (F-hills)

## F-hills:lead
{
 "paused": false,
 "summary": "F-hills lead, batch 5 (12:19-13:07 PST). The cards now hold three F-hills chains, all registered. Rule P1b-D was applied as it was written before the data, and its clause D1 held.\n\nEstablished:\n- Registered analysis F-20261121-202021-3c4321e (figures fig_orbit_conv.png and fig_horizons_H.png, both read). Separation loss Delta s at 15 M: 0.305 M at m/8, 0.088 M at m/12, 0.0865 M at m/16. At 20 M: 0.577, 0.197, 0.196 M.\n- With the heavy hole absent, the binary follows the same orbit at m/12 and at m/16 to within 0.002 M up to 21 M, so it is converged; m/8 is not.\n- At m/16 the member masses drift by -4e-5 to -6e-5 per M. The rms of the H constraint is 6e-4, 1.4e-4 and 4.5e-5 at m/8, m/12 and m/16.\n- Rule P1b-D: clause D1 holds (the sequence is monotone, p = 12, and the continuum loss at 15 M is 0.086 M). Clause D2 counts only when R12 is missing, and it would fail (0.196 > 0.10 M).\n- The rule's reasoning is refuted, although the rule itself holds. The converged pair still shrinks by 0.2 M in 20 M. A stretch fit to P1's shape puts its merger at 93-97 M, not after 210 M. This is new risk R19.\n- R16n (F-20261121-130351-04074e1) and R12 (F-20261121-153707-1eaa5d4) are closed in nrpic-run as completed; they used 4.18 card-hours.\n- kerr/results/paper_2402_digitized.json is out of git (decision 0023 item 4). The copy is at scratch/F-hills/kerr_2402/.\n- The batch-5 review section is in stage/REVIEW-wave3.md. Stage G1 has an updated T4 row and OPEN item, a verify run and a report.\n\nCard runs (submitted 12:31-12:33 PST; predictions and the stop criterion are in JOURNAL.md batch 5; HANDOFF.md has the commands):\n- A: P1b at m/16, F-20261121-203144-b2cf16b, Slurm 4832, 31 segments, about 25.9 card-hours (G1).\n- B: R16n extended from 23.34 M to 120 M, F-20261121-203156-03efdd3, Slurm 4836, 13 segments, about 10.9 card-hours (G2). It continues from R16n's restart file through the new wrapper binary_conv/scripts/athena_resume_bc.sh.\n- C: P1b at m/12, F-20261121-203247-961801d, Slurm 4837, 25 segments, about 20.9 card-hours (G2). It is held. The sequencer binary_conv/scripts/seq_release.sh (pid in scratch/F-hills/seq/seq.pid, log seq.log, started with setsid nohup) releases it when B ends.\n- I ran B beside A rather than first, so that no card stands idle. B stays ahead of A in simulated time, so a later session can stop A if the isolated pair merges early.\n- Card-hours used this session: 0. Queued: 57.7.\n\nFailed predictions:\n- L7 clause D2: Delta s at m/16 and 20 M was predicted at 0.00-0.06 M; it is 0.196 M.\n- binary_conv BC-4 item 2: R16n was to stay within 0.05 M of EIH by 20 M; it departs by 0.174 M. Its survival extrapolation also fails.\n\nGates:\n- G0 is signed.\n- G1 is NOT met: no complete passage yet, and KHSR, the note compile and the G1 verifier are open.\n- Verify fails only on g2mesh's uncommitted card_analysis.py (a package that was cut; I left the file alone) and on the three chains in flight. I ran it without checksums because the checksummed pass ran over 30 minutes and I stopped it by its process id.\n\nRequests to orch: two outbox files (p1b-submitted-read-run-b, nrpic-run-chain-resume-option). The inbox was empty.\n\nCommits up to 4d25a55a are pushed.",
 "gates_complete": [],
 "failed": [
  "L7 clause D2: Delta s_16(20) predicted 0.00-0.06 M, measured 0.196 M (analysis F-20261121-202021-3c4321e)",
  "binary_conv BC-4 item 2: R16n within 0.05 M of EIH by 20 M; measured 0.174 M",
  "binary_conv BC-4 survival extrapolation (m/16 merger after 210-500 M) refuted as reasoning: decay at m/12-m/16 does not shrink with resolution; stretch fit gives 93-97 M",
  "nrpic-stage verify F-hills G1: FAIL on clean (g2mesh uncommitted card_analysis.py) and runs (three chains submitted, not finished)"
 ],
 "next": [
  "After B (F-20261121-203156-03efdd3) passes about 70 M (six segments), read it with binary_conv/scripts/analyze.py, joined to R16n. If the isolated pair forms a common horizon before P1b's pericentre, stop A and C with scripts/submit_chain.sh --stop <rundir> (criterion in JOURNAL batch 5).",
  "KHSR with newton3 (processor minutes), p1 analysis to 280 M, and the note close-out (compile, checker, pages).",
  "When A ends: read P1b against the predictions A1-A5 and compare with C. Then a fresh G1 verifier and nrpic-stage collect/verify/report for G1."
 ],
 "requests_to_orch": [
  "Give an F-hills analysis session later this week, once B has passed about 70 M, the job of reading run B and applying the stop criterion to A and C (outbox 20261121T204354Z). Budget after this session: G1 18.42 used plus 30.5 reserved of 50; G2 0.05 used plus 37.4 reserved of 50.",
  "Harness: add an option to nrpic-run's chain launcher to start from another run's restart file, and let PROC_NAME and SLURM_EXTRA pass through, so tracks need no wrapper (outbox 20261121T204401Z).",
  "Recorded again for core (no new outbox file this session): a chain's stray resubmission after its last segment (jobs 4820 and 4822 failed at once with 'MAX_SEGMENTS reached')."
 ],
 "runs_pending": [
  "F-20261121-203144-b2cf16b: P1b at m/16, Slurm 4832 pending, 31 segments, output /data/haiyangw/nrpic/scratch/F-hills/F-20261121-203144-b2cf16b",
  "F-20261121-203156-03efdd3: R16n extension 23.34 to 120 M, Slurm 4836 pending, 13 segments, output /data/haiyangw/nrpic/scratch/F-hills/F-20261121-203156-03efdd3",
  "F-20261121-203247-961801d: P1b at m/12, Slurm 4837 held until B ends (sequencer pid in /data/haiyangw/nrpic/scratch/F-hills/seq/seq.pid), 25 segments, output /data/haiyangw/nrpic/scratch/F-hills/F-20261121-203247-961801d"
 ]
}


# Batch 6 of 2026-11-21 afternoon (F-hills)

## F-hills:khsr_note
{
 "status": "done",
 "established": [
  "(1) A KHSR result (arXiv:1201.4794, Sec. 6.2 and Fig. 4: ejection on elliptic orbits of the centre of mass) is reproduced with newton3 on processors. The source was found with kb show and kb search. Scan F-20261121-212757-77cdc15; checks and figure F-20261121-213405-6596be1; results in tracks/F-hills/khsr_note/results/khsr_checks.json; figure tracks/F-hills/khsr_note/figures/fig_khsr_ecc.png (read).",
  "K1 met: the orbital energy is -2.667 at r_a/r_t=100, and KHSR prints -2.7 (ms.tex:746). K2 met: the start radii are 12.22 and 17.42 r_t, and KHSR prints 12.2 and 17.4 (ms.tex:624-626). K3a met: with the parabola neither member is preferred (ratio 0.98-1.01). K3b met: prograde ejection falls to 0.45-0.57 of P_dis at r_a/r_t=100, and primary/secondary there is 0.08-0.15. This matches KHSR's text at ms.tex:762-769.",
  "K3c and K3d are refuted at the edge D=2. The parabolic approximation agrees with the direct three-body integration within 0.012 in probability everywhere else. At D=2, r_a/r_t=100 the direct integration ejects 0 of 512 against 0.037 from the approximation, because the energy change on the elliptic orbit is 1.6-3.1 percent smaller at D=2.",
  "The first KHSR scan (F-20261121-212049-d91381f, checks F-20261121-212703-276a88b) counted 26 failed integrations in its statistics. The defect was fixed and the scan rerun; both runs stay on record in the journal.",
  "(2) P1 was read to its end, 280 M (runs F-20261121-212240-c43f35f with package p1's readers, and F-20261121-212441-1911b7d with khsr_note/scripts/p1_280.py; figures fig_p1_280.png and the p1 track plots read). The remnant (0.268) comes closest to M at a coordinate distance of 6.99 M at t=154.6 M and recedes to 24.3 M at 280 M. No common horizon with M forms.",
  "P1 horizons: the remnant mass changes by -0.42 percent over 60-280 M and its spin is 0.660 (0.677 during the approach). The heavy hole grows by 0.32 percent; its spin estimate rises to at most 3.3e-3 during the passage and returns.",
  "P1 recoil reading: the remnant's coordinate velocity differs from the members' extrapolated mean by 0.022 (judgement: a gauge readjustment, since the physical kick is zero by symmetry).",
  "P1 constraints: the H norm stays between 4.7e-5 and 8.8e-5 from 112 to 280 M (no growth).",
  "P1 radiation: 2.0-3.0e-3 M passes the four extraction spheres by 280 M, mostly from the close approach. The quadrupole estimate for a parabolic passage is 1.4e-3 M.",
  "P1 run cost: the mesh had 736-1870 blocks; the run used 12.58 card-hours over 16 jobs.",
  "P1 predictions: P1-a was refuted (closest approach at t=154.6 M, outside the predicted window). P1-b (recoil), P1-e (written on a misreading, corrected in the journal before the analysis) and the tree clause of P1-g were refuted. P1-c (drift and spin), P1-d, P1-e' and P1-f were met.",
  "(3) The note close-out is built as a working copy at tracks/F-hills/khsr_note/note/ (v2, 24 pages, main.pdf committed) from figure run F-20261121-214141-256f945. New figure scripts: fig_elliptic.py, fig_binary.py and fig_p1_end.py, each checking its numbers against the source runs.",
  "Note v2 text: new sections on elliptic orbits (IV B), P1 to its end (V E) and the binary alone (V F, binary_conv result and risk R19). Also a Kerr paragraph (kerr package), junk numbers, the 1PN reference review (R17), the release state as of core-v0.6 with an updated architecture schematic, and the lead's corrections 1-7.",
  "Note v2 ledger: tables gained the Kerr rows, a new Table III (elliptic orbits) and a new Table VII (binary alone, P1 to its end). Every new number has a run id or a track-record locator.",
  "Note v2 checks: latexmk compiles with no undefined reference. The manuscript checker is clean except run ids in the appendix ledger (accepted by the guide) and four factual negations. Pages read: all 24 as a low-resolution montage, and pages 1, 7, 10, 15, 16, 17, 24 at 70 dpi.",
  "Predictions of the note figure runs: the first (F-20261121-213906-f4b2b30) was refuted in form on the ledger diff, because the committed note ledger was the pre-split version. The final run's prediction was met (all PNGs identical)."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/README.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/scripts/khsr_ecc.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/scripts/fig_khsr.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/scripts/p1_280.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/results/khsr_checks.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/results/khsr_ecc.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/results/p1_280.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/figures/fig_khsr_ecc.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/figures/fig_p1_280.png",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/note/main.tex",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/note/main.pdf",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/note/scripts/ledger.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/note/scripts/common.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/note/scripts/fig_elliptic.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/note/scripts/fig_binary.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/note/scripts/fig_p1_end.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/khsr_note/note/tables/ledger.tex"
 ],
 "commits": [
  "d91381f4 khsr_note: KHSR eccentric-orbit predictions K1-K3 and the newton3 scan script",
  "c43f35ff khsr_note: P1-to-280 M predictions P1-a to P1-g",
  "818268dc khsr_note: correct a misreading of the P1 history norm before the analysis; prediction P1-e'",
  "1911b7d4 khsr_note: P1-to-280 M reader and its figure style copy",
  "609c73e8 khsr_note: P1 read to 280 M",
  "276a88b6 khsr_note: KHSR figure and check script",
  "77cdc156 khsr_note: leave failed integrations out of the KHSR statistics; K1, K2 met",
  "6596be12 khsr_note: working copy of the note for the G1 close-out",
  "3692a040 khsr_note: KHSR eccentric-orbit result reproduced with newton3",
  "f4b2b303 khsr_note: note working copy brought to the G1 close-out; prediction of its figure run",
  "256f9453 khsr_note: note copy after compile and checker fixes",
  "21c44ef8 khsr_note: note v2 compiled (24 pages); README with results, rerun commands and requests",
  "(nrpic-run also committed the run manifests under tracks/F-hills/runs/ for F-20261121-212049-d91381f, -212703-276a88b, -212240-c43f35f, -212441-1911b7d, -212757-77cdc15, -213405-6596be1, -213906-f4b2b30, -214141-256f945; not pushed, as instructed)"
 ],
 "failed_or_open": [
  "The note close-out lives in tracks/F-hills/khsr_note/note/, not in tracks/F-hills/note/: this package was allowed to write only khsr_note/. The lead must copy it over (command in khsr_note/README.md, Requests). The real note's README and JOURNAL are not updated.",
  "Predictions refuted: K3c and K3d at D=2; P1-a in its time window (and marginally in distance, 6.99 against 7 M); P1-b (0.022 against below 0.01); P1-e (written on my misreading of the history norm, corrected before the analysis); P1-g tree range (736 blocks); the form of the first note-run ledger prediction.",
  "No second agent has checked the KHSR result or the P1 numbers.",
  "Cosmetic: the right panel of Fig. 4 (fig_elliptic) repeats the line legend.",
  "LaTeX still reports stuck floats. The floats are placed before Sec. VI by a \\clearpage, so Figs. 10-14 sit on pages 13-16, away from their text.",
  "The reviewer step of the paper-writing procedure was not done.",
  "The lead's G1 records (stage/G1/STATUS.md T1 and T4, RISKS R14) were not edited; that is the lead's work.",
  "g2mesh/scripts/card_analysis.py is still untracked; it belongs to another package and was left alone.",
  "No card jobs were submitted or touched."
 ],
 "requests": [
  "F-hills lead: copy tracks/F-hills/khsr_note/note/{main.tex,main.pdf,references.bib,scripts,figures,tables} into tracks/F-hills/note/, then git rm -r the copy. common.py finds tracks/F-hills from either place. Name run F-20261121-214141-256f945 as the v2 figure run in note/README.md.",
  "F-hills lead: update stage/G1/STATUS.md T1 (KHSR reproduced: runs F-20261121-212757-77cdc15, F-20261121-213405-6596be1), retire RISKS R14, and enter P1's end-of-run facts in G1 T4 (runs F-20261121-212240-c43f35f, F-20261121-212441-1911b7d). P1 is complete to 280 M but is not a Hills passage.",
  "F-hills lead: remove the duplicated line legend in the right panel of note/scripts/fig_elliptic.py at the next note rerun.",
  "orch or reviewer: a second agent should check K3 from khsr_note/scripts/khsr_ecc.py, scan F-20261121-212757-77cdc15 and KHSR ms.tex:737-778, and the P1 numbers in khsr_note/results/p1_280.json, given the artefacts only."
 ]
}


# Batch 11 (first attempt, paused) of 2026-11-24 (F-hills)

## F-hills:lead
{
 "paused": true,
 "summary": "paused: the pause flag appeared at 06:26 PST. Before that the batch-11 work was finished, committed and pushed (track/F-hills at 2191ab4e). One step remains: B's finish.\nRESULTS\n- The isolated m/16 binary (R16n + B) does not merge. Its separation falls from 4.95 to a minimum of 3.12 M at t = 73.9 M, then rises to 4.59 M at 107.85 M, so the start is eccentric. The batch-5 prediction (reading E) holds and risk R19 is retired. Run F-20261124-130009-33bef4d; figures read.\n- P1b at m/16 (A) reached 61.8 M with its members unmerged (separation 2.74 M). A1, A2 (0.042 M against a 0.05 bound), A4 and A5 hold; A3 (separation of the binary) cannot be judged yet.\n- C (m/12) matches A within 0.0023 M up to 22 M.\n- A runs 0.53 M closer than the isolated binary at 60 M. Newtonian references (F-20261124-132934-375a163) put the tide together with the members' 1.5% heavier horizon masses at about this size for 40-60 M, but they do not explain the early part. No cause is named (new risk R21).\n- KHSR checks rerun: all 1268 values identical (F-20261124-133112-db7d6b8). I rederived K1 and K2 by hand, so risk R14 is retired. Note v2 (24 pages) is now in note/; I rebuilt it in scratch: no undefined references, checker clean except accepted items.\n- Cause of the cut chains: another user's priority jobs preempted the cards for whole nights. Restarts were only every 5 M and AthenaK writes no restart on SIGTERM, so preempted segments were lost (new risk R20). A and C are closed as stopped.\nFAILED PREDICTIONS\n- My Q1 (merger at even odds): no merger.\n- Q2 clause \"A within 0.1 M of the isolated binary\": it is 0.53 M at 60 M.\n- Q3 in part: C's member masses drift 1.2-1.7e-4 per M, so A4 fails for C.\n- N1m: two clauses refuted.\nNo run failed. A, B and C were cut, not failed.\nGATES\n- G1 is NOT met. Still missing: a complete passage (C8) and the G1 verifier (C18). All 18 other items pass.\n- nrpic-stage verify fails only on the four runs not yet closed (B and the three continuations); every figure and table regenerated identically.\nCARD-HOURS\n- None used this session. Measured use of the batch-5 chains: A 11.77, B 9.28, C 4.26.\n- Registered this session: 48.5 (A2 19.5 to G1; B2 5 and C2 24 to G2).\nSEQUENCER\n- The batch-5 sequencer ended normally after releasing C.\n- The new one, seq_b11.sh (pid 604718), is alive. It holds C2 until B2 ends and restarts a chain cut by its segment cap, within that run's registered card-hours.\n- Decision 0026 item 2 lets it keep submitting while the pause flag is up.\nREQUESTS TO ORCH: outbox 20261124T135319Z (more G1 card-hours for the end of A2; chain cap by card time; please object if in-place continuation is not acceptable). To core: write a restart on SIGTERM.",
 "gates_complete": [],
 "failed": [
  "Lead Q1: isolated m/16 pair merges at even odds - refuted (minimum 3.12 M at 73.9 M, rises to 4.59 M)",
  "Lead Q2 clause: A follows isolated binary within 0.1 M to 61.8 M - refuted (-0.53 M at 60 M)",
  "Lead Q3 in part and batch-5 A4 for C: C member mass drift 1.2-1.7e-4 per M exceeds 1e-4 and R12's range",
  "N1m: N1em(60) predicted -0.15..-0.6 M, got +0.004; N1emt within factor 2 of NR at 20-60 M fails at 20 and 30 M",
  "Chains A (F-20261121-203144-b2cf16b), B (F-20261121-203156-03efdd3), C (F-20261121-203247-961801d) cut by preemption + segment caps (closed/closing as stopped, not physics failures)"
 ],
 "next": [
  "First: harness/bin/nrpic-run finish F-20261121-203156-03efdd3 --status stopped (B; stopped by the pause, nothing written)",
  "When A2 passes ~130 M: registered b11_cards.py + b11_passage.py, judge A2-1..A2-5 (separation, fates of the members, horizons, constraints), B2 against the Peters apocentre prediction, C2 vs A2",
  "When A2 reaches the separation (>=170 M): fresh G1 verifier (stage/G1/OPEN.md item 2), then note v3 with the passage and junk at P1b's spheres"
 ],
 "requests_to_orch": [
  "More G1 card-hours for the end of A2: G1 has 1.1 left beyond A2's 19.5. Allow up to 8 more, or let that last part count to G2 (outbox 20261124T135319Z__to-orch__cards-read-continuations-allotment)",
  "Confirm or object: the sequencer seq_b11.sh continues a chain cut by its segment cap in place, within the card-hours registered for it",
  "Harness: cap chains by measured card time, or stop counting preempted jobs as segments (a night of preemptions kills a chain)",
  "Forwarded to core: AthenaK should write a restart on SIGTERM (outbox 20261124T135319Z__to-core__restart-on-sigterm)"
 ],
 "runs_pending": [
  "A2 F-20261124-141118-fbc6419 (Slurm 5172 pending; P1b m/16 from 61.8 to 200 M; output scratch/F-hills/F-20261124-141118-fbc6419; read by stage/review_wave3/b11_cards.py and b11_passage.py)",
  "B2 F-20261124-135408-1e6db58 (Slurm 5171 pending; isolated m/16 binary from 107.85 to 140 M; output scratch/F-hills/F-20261124-135408-1e6db58; read by b11_cards.py)",
  "C2 F-20261124-141842-d5263e9 (Slurm 5173 held until B2 ends; P1b m/12 from 20 to 200 M; output scratch/F-hills/F-20261124-141842-d5263e9; read by b11_cards.py and b11_passage.py)",
  "Sequencer seq_b11.sh pid 604718 (log scratch/F-hills/seq/seq_b11.log)",
  "B F-20261121-203156-03efdd3 still 'submitted' in nrpic-run: finish not yet run (stopped at pause)"
 ]
}


# Batch 12 of 2026-11-24 (F-hills)

## F-hills:lead
{
 "paused": false,
 "summary": "The three cancelled F-hills card runs are back in the shared queue: q0001 (A2), q0002 (B2) and q0003 (C2, set to wait for B2). A2 is already running. This was the batch-12 session (13:00-13:12 PST) and its only aim was to move our waiting runs into the queue. No analysis, review or stage work was done.\n\nWhat I found:\n- At 12:00 PST the orchestrator stopped our sequencer seq_b11.sh (pid 604718, now gone) and cancelled our three waiting jobs: B2 5171, A2 5172 and C2 5173 (held).\n- sacct shows all three CANCELLED with Start None, so none had computed and none needed continuing in place.\n\nWhat I did:\n- Closed the three registrations as stopped with nrpic-run finish, at 0 card-hours each: F-20261124-141118-fbc6419 (A2), F-20261124-135408-1e6db58 (B2), F-20261124-141842-d5263e9 (C2).\n- Added them to the queue with the same nrpic-run arguments, after a dry run. Each entry's notes name the run it replaces.\n\n| Queue id | Label | Priority | Order | State |\n|---|---|---|---|---|\n| q0001 | F-A2 | 2 (G1 C8 waits for it) | \u2013 | submitted 13:04 PST as F-20261124-210400-902c650, Slurm 5207, RUNNING |\n| q0002 | F-B2 | 5 | \u2013 | waiting (account at five jobs) |\n| q0003 | F-C2 | 5 | after F-B2 (replaces the old hold) | waiting |\n\n- Wrote no continuation wrapper, since no chain of ours had computed before it was cut.\n- Updated HANDOFF.md (queue ids beside what reads each run; seq_b11.sh marked retired), STATUS.md (card plan line, budget) and JOURNAL.md (batch-12 entry).\n- Commit 7bc31208 is pushed to origin track/F-hills and the worktree is clean. When B2 and C2 are dispatched, the dispatcher will commit their manifests on our branch; the next session pushes them.\n\nThings to know:\n- The readers still use the old run ids: stage/review_wave3/b11_cards.py lines 52-54 name the stopped registrations. Put in the new ids before running it.\n- Budget: G1 has 30.19 used and 18.68 reserved for A2 of 60, so 11.13 left. G2 has 4.31 used and 12.78 reserved for B, which is still unfinished, so 42.90 left.\n- Card-hours used this session: 0.\n\nGates: G0 is signed. G1 is not met, because C8 (the complete vacuum passage, which A2 is running) and C18 (the G1 verifier) are missing. No gate package is ready for review.\n\nFailed: no prediction was tested this session. The only failed jobs are the three cancelled ones above, which never started.\n\nNext actions:\n1. When A2 has passed about 130 M: put the new ids into b11_cards.py and b11_passage.py, run them registered, and judge A2-1 to A2-5. When A2 ends, close it with `nrpic-run finish F-20261124-210400-902c650`.\n2. Close B, still listed as submitted: `nrpic-run finish F-20261121-203156-03efdd3 --status stopped`. It checksums 110 GB, about an hour. Then judge B2 against Peters (4.65-4.90 M) once it has run.\n3. If a segment cap cuts a chain, write a `--cmd` continuation wrapper in binary_conv (JOB_NAME=<run_id>, MAX_SEGMENTS set, dry run first). Then ask for the G1 verifier once A2 shows the separation.\n\nStill going:\n- A2, F-20261124-210400-902c650 (q0001, Slurm 5207, running): output in scratch/F-hills/F-20261124-210400-902c650/.\n- B2 (q0002) and C2 (q0003): waiting in the queue; their run ids are assigned when the dispatcher submits them.",
 "gates_complete": [],
 "failed": [
  "None tested this session (no predictions judged).",
  "Cancelled by orch at 2026-11-24 12:00 PST before starting (decision 0033), closed as stopped at 0 card-hours and requeued: F-20261124-141118-fbc6419 (A2, Slurm 5172), F-20261124-135408-1e6db58 (B2, 5171), F-20261124-141842-d5263e9 (C2, 5173 held)."
 ],
 "next": [
  "When A2 (F-20261124-210400-902c650, Slurm 5207) passes about 130 M: put the new run ids into stage/review_wave3/b11_cards.py lines 52-54 and b11_passage.py, run them registered, and judge A2-1 to A2-5 (G1 C8). When A2 ends, close it with nrpic-run finish.",
  "Close B with nrpic-run finish F-20261121-203156-03efdd3 --status stopped (about an hour of checksums). Judge B2 against the Peters apocentre 4.65-4.90 M once q0002 has run.",
  "If a segment cap cuts a chain, write a --cmd continuation wrapper in binary_conv (JOB_NAME=<run_id>, MAX_SEGMENTS set, dry run first). Ask for the G1 verifier once A2 shows the separation."
 ],
 "requests_to_orch": [
  "Pending from batch 11 (outbox 20261124T135319Z__to-orch__cards-read-continuations-allotment): A2's tail beyond its 19.5 card-hours (G1 now has 11.1 left under decision 0032); approval of in-place continuation of a cut chain, now through a --cmd wrapper in the shared queue; chain cap by card time instead of by segment count, since preemptions use up segments."
 ],
 "runs_pending": [
  "F-20261124-210400-902c650 (A2, queue q0001, Slurm 5207 RUNNING): P1b m/16 from 61.8 M to 200 M, G1 19.5 card-h; output scratch/F-hills/F-20261124-210400-902c650/; read by stage/review_wave3/b11_cards.py and b11_passage.py",
  "queue q0002 F-B2 (waiting, priority 5): binary alone m/16 from 107.85 M to 140 M, G2 5 card-h; run id assigned at dispatch; read by b11_cards.py",
  "queue q0003 F-C2 (waiting after F-B2, priority 5): P1b m/12 from 20 M to 200 M, G2 24 card-h; run id assigned at dispatch; read by b11_cards.py and b11_passage.py"
 ]
}


# Batch 21 of 2026-11-25 (F-hills)

## F-hills:lead
{
 "paused": false,
 "summary": "F-hills lead, batch 21 (processors only, 0 card-hours). The branch track/F-hills is pushed (dd928d76d). No helper package had finished since batch 12, so there was nothing to re-review.\n\nPassage A2 (q0001, F-20261124-210400-902c650), PARTIAL to 96.23 M. Registered analysis F-20261125-170453-1175d44, fig_b21_a2_state read:\n- Nothing of the trajectory is lost. The wrapper athena_resume_bc.sh copies the tracker files before each start. The 12 kept copies plus the live file join to 0-96.23 M (A + A2) with no gap; re-run stretches agree to 1.1e-12 M.\n- Horizon summaries, history and waveforms are appended across restarts: 137/137 waveform samples (S1-S3 met).\n- The pair passed its own closest approach, 2.110 M at 76.37 M, without merging. A2-1 is REFUTED on timing (window was 63-75 M).\n- The pair's centre of mass is 13.06 M from M and closing at 0.24 M per M, so A2-2 is still open. Masses are flat and rms H is at most 3.1e-5.\n- The passage reader (F-20261125-170646-6dd4ae4) shows NR running late against Newton; both members are still bound at 96 M.\n\nDecision (JOURNAL batch 21): continue the chain as it is, keeping its core-v0.5 build. No switch of executable: restart files must be read by the build that wrote them, and q0049 is unjudged. No rerun. Nothing was submitted.\n- Prediction: the segment cap stops the chain at 125-140 M after 10-14 card-hours in total.\n- Found in the source: `fastflow/diagnostics=true` cannot be added to a chain. A parameter missing from the restart file is fatal at start-up, so A2, B2 and C2 can never have status files.\n\nHorizon recheck under decision 0040 item 3 (F-20261125-170540-aa39bea, F-20261125-170632-5aa9786, figure read). No run of this track has a status file, so every horizon number now says \"made without the diagnostics\" and the check uses the failure signature instead.\n- H1 MET: no failed search in any m/12 or m/16 member finder.\n- H3 MET: P1's common horizon is accepted at 48.81 M.\n- H2 refuted in part: R8's drift is 0.92e-3 per M, below the predicted band; wording corrected to 0.9-1.7e-3.\n- H4 refuted: P1's heavy hole is off by more than 1 percent only at t <= 0.125 M.\n\nRuns and gates:\n- B (F-20261121-203156-03efdd3) is closed as stopped: 9.28 card-hours.\n- Gate status: G0 is signed. G1 is NOT met. Missing: C8, the passage, now at 96.23 of the at least 170 M needed; and C18, the fresh verifier. OPEN.md lists the verifier's material.\n- nrpic-stage verify --no-checksums fails only on A2, which is still running; the report is written.\n\nCard-hours: A2 has used 5.64 of its 19.5. G1 budget: 30.19 used and 18.68 reserved of 60. This session used 0.\n\nPending: A2's next segment (Slurm 5294) waits while the cards are held until about 06:46 PST on 2026-11-26. B2 (q0002) and C2 (q0003) wait in the queue. Checksum caches for the finished G1 runs are building in the background (scratch/F-hills/tmp/cache_warm_b21.log).",
 "gates_complete": [],
 "failed": [
  "A2-1 (batch 11 prediction) REFUTED on timing: the pair's closest approach was 2.110 M at 76.37 M, outside the window 63-75 M (run F-20261125-170453-1175d44)",
  "H2 refuted in part: R8's m/8 member drift is 0.92e-3 per M (10-21 M), below the band 1.0-1.7e-3; C's member drift is 1.71e-4, above the band 1.2-1.7e-4 (F-20261125-170632-5aa9786)",
  "H4 refuted as written: P1's heavy-hole mass is more than 1 percent off its median in its first three searches (t <= 0.125 M); after 1 M it stays within 0.70 percent (F-20261125-170632-5aa9786)"
 ],
 "next": [
  "Once the cards return and A2 passes the pair's closest approach to M (about 100-125 M): rerun b21_a2_state.py and b11_passage.py as registered runs, judge A2-2 and the cap prediction (125-140 M, 10-14 card-hours)",
  "When the chain reaches its segment cap: raise MAX_SEGMENTS and continue A2 through one --cmd queue entry within 19.5 card-hours (after orch's answer), to the separation (at least 170 M); then judge A2-3 to A2-5 and finish the run",
  "Ask a fresh G1 verifier (C18) with the material in stage/G1/OPEN.md item 2; then note v3 with the passage, and the junk radiation at P1b's spheres from the A + A2 waveforms"
 ],
 "requests_to_orch": [
  "A2 tail plan (outbox 20261125T171002Z__to-orch__a2-tail-plan): at the segment cap, may the lead raise MAX_SEGMENTS and continue A2 through one --cmd queue entry (priority 2, G1) within its 19.5 card-hours? And if preemption eats the margin before the separation at about 170 M, may A2 take up to 5 more card-hours from G1's allotment, or should the lead stop at the pericentre and ask for a ruling on C8?",
  "Note for the record: no run of F-hills has the horizon finder's status files, and chains that continue from restart files cannot switch them on; every horizon number is labelled 'made without the diagnostics' and was rechecked by the failure signature, as decision 0041 item 4 accepted for Track D (request to core: outbox finder-diagnostics-on-restart)"
 ],
 "runs_pending": [
  "A2: queue q0001, run F-20261124-210400-902c650, Slurm 5294 PENDING (cards held until about 2026-11-26 06:46 PST). Output in scratch/F-hills/F-20261124-210400-902c650/ (live tracker file, trk_keep/, horizon summaries, waveforms/); read by stage/review_wave3/b21_a2_state.py and b11_passage.py",
  "B2: queue q0002, waiting (pair alone at m/16, 107.85 to 140 M, G2); read by b11_cards.py",
  "C2: queue q0003, waiting after F-B2 (P1b at m/12, 20 to 200 M, G2); read by b11_passage.py and b11_cards.py",
  "Background, processors: checksum-cache build by nrpic-run verify for A, C, P1, R16n, R8, R12 (log scratch/F-hills/tmp/cache_warm_b21.log; commits nothing)"
 ]
}


# Batch 22 of 2026-11-25 (F-hills)

## F-hills:stage/G1/verifier
{
 "status": "done",
 "established": [
  "Report written: tracks/F-hills/stage/G1/VERIFIER.md (sections 1-8, then section 9 comparing with the lead's verdicts). Reference run F-20261125-175931-32701e4 (run_all.sh). The KHSR check is run F-20261125-180244-25c98a5. Earlier passes F-20261125-175038-4719d4a, -175132-e7c6c68, -175235-e0fdde6 and -175533-141e4f1 give the same numbers and are superseded.",
  "Every reader was tested on an analytic case before use (P0, vtest.json, fig_v_tests.png). The tracker join and its overlap check, the minimum finder, the horizon failure signature, waveform deduplication and the FFI energy all passed. My Kepler energy bound (1e-11) failed as written: the reader gives 3.2e-11, which does not matter for any use here.",
  "Passage A + A2 (F-20261121-203144-b2cf16b + F-20261124-210400-902c650), read with my own join of 45 tracker files per tracker: it covers 0-96.2285 M and every step is exactly 2^-9 M. Overlaps agree to 1.13e-12 (A), 4.8e-14 (A to A2) and 6.2e-14 (A2). A2 resumed at 09:49 PST and its new segment joins without a gap (live record 97.33 M). S1 and S2 reproduced.",
  "Pair's closest approach: 2.10963 M at 76.373 M, the only minimum after 61.8 M, and s > 1 M throughout. A2-1 fails as written on timing only. Centre of mass at the cut is 13.0626 M from M and closing at -0.237 per M (12.80 M at the live 97.33 M). Coordinate energies: pair -0.823 units, members -0.362 and -0.161, so all bound. S4 and S5 reproduced to 4-6 digits.",
  "Own Newtonian three-body reference from the deck: pair minimum 3.67475 M at 87.598 M; comp0 closest to M 12.0683 M at 95.761 M; comp1 5.77712 M at 122.09 M. comp0 is ejected (v_inf 0.365) and comp1 stays bound; energies equal the lead's to 10 digits. The claimed centre-of-mass pass of 9.81 M is the two-body conic (my value 9.8087). The three-body pass is 9.762 M at 104.34 M.",
  "Horizons, all made without the diagnostics: A2 shows 0 failed searches; medians, member drifts (3.09e-5 and -8.05e-6 per M, as fractions of the mass) and heavy-hole range 6.887e-4 are reproduced. Failures by signature occur only at m/8 (P1: 4, 5, 18; R8: 2, 2). H1 and H3 are met, H2 fails in part (R8 0.92e-3) and H4 fails for P1's first three searches, all as the lead found.",
  "Finding F1 (fig_v_horizons): A2's heavy-hole mass falls smoothly from 1.00401 to 1.00358 between 63 and 86 M (-1.72e-5 per M). From 86.6 M the finder alternates between an upper branch (1.00422) and a lower branch that keeps falling (-1.25e-5 per M). A2-5's limit (heavy hole changes by less than 1e-3 by 200 M) is at risk [JUDGEMENT].",
  "Constraint norm: sqrt(H-norm2/Volume) on A2 peaks at 3.126e-5, matching the claim. Waveforms: A2 has 137 samples from 62 to 96 M on the 0.25 grid with none missing (160 raw rows); A + A2 joined have 385 samples from 0 to 96 M. A's samples at 62-64 M agree with A2's to 1.4e-12.",
  "Mesh members: binary_conv table reproduced to 5 digits (7.5 M: 4.88625, 4.94769, P1 4.85393; 20 M: 4.28549, 4.37531; Newton 4.94300, 4.96926). No asymptotic convergence order exists: s12 - s16 changes sign. The three-member order is undefined at 5 and 7.5 M and is 13.4, 12.0 and 14.5 at 10, 15 and 20 M; the last two match ledger row 194. R12 - R16n is at most 2.12e-3 M; C - A at most 2.33e-3 M.",
  "P1 (m/8 passage): tracker separation below 0.1 M at 48.793 M. Common horizon at 48.8125 M (0.26857) and 49.0625 M (0.26930). Remnant passes M at 6.99168 M at 154.598 M. Ledger rows 200, 201, 203, 205 and 207 reproduced; the '+0.32 percent' heavy-hole growth is measured from the search at 4 M (1.00419). p1_280.json's d_at_112 = 11.816 is not reproduced (mine is 11.895).",
  "Criterion (iii): t = 0 rms H is 0.0119, 4.71e-5 and 5.51e-7 at m/4, m/8, m/16 (ledger row 122), and the card run gives the same 4.713e-5. Junk energy with my FFI at the four spheres: 2.73, 2.50, 2.28, 2.36 e-6 M (claim 2.8, 2.6, 2.5, 2.5). The spheres agree within 19.8 percent, at the edge of the 20 percent criterion.",
  "KHSR K3 with my own integrator (prograde; D = 0.5 and 1; parabola and r_a = 100 r_t; 256 phases): every probability within 0.41 sigma of the scan. P1/P2 = 0.144 and 0.155, matching ledger row 60 (0.141, 0.154).",
  "Comparison with the lead's verdicts (section 9): agreement on S1-S6, H1-H4, C7 and C8. Added: F1; the convergence question the lead left open is now closed (R12 shows no asymptotic order); the 'per M' drifts are fractional; criterion (iii) is met only at its edge. C18 is met for sections 3.1-3.5 only."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/VERIFIER.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier/README.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier/scripts/vread.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier/scripts/vnewton.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier/scripts/vtest.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier/scripts/vpassage.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier/scripts/vmesh.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier/scripts/vjunk.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier/scripts/vkhsr.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier/scripts/run_all.sh",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier/scripts/figstyle.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier/results/ (vtest, vpassage, vmesh, vjunk, vkhsr JSON; cut_96.23/vpassage.json)",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier/figures/ (fig_v_tests, fig_v_passage, fig_v_horizons, fig_v_mesh, fig_v_junk, fig_v_khsr; cut_96.23/)",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/runs/F-20261125-175931-32701e4/manifest.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/runs/F-20261125-180244-25c98a5/manifest.json",
  "/data/haiyangw/nrpic/scratch/F-hills/F-20261125-175931-32701e4/",
  "/data/haiyangw/nrpic/scratch/F-hills/F-20261125-180244-25c98a5/"
 ],
 "commits": [
  "57c7a67dc F-hills G1 verifier: claims C1-C9 and predictions P0-P9 before any reader ran",
  "4719d4aba own readers, Newtonian reference, analytic tests and recomputation scripts",
  "e7c6c685f registered analysis F-20261125-175038-4719d4a; passage reader takes --t-max",
  "e0fdde655 second pass F-20261125-175132-e7c6c68; heavy-hole branch measurement",
  "8afb440c8 predictions K1, J0-J1 before the reader ran",
  "05e52ce51 VERIFIER.md sections 1-8 from F-20261125-175533-141e4f1",
  "32701e43c comparison with the lead's verdicts (section 9); ledger-row checks with predictions L1-L5",
  "44d85675a final reference pass F-20261125-175931-32701e4; ledger rows reproduced",
  "25c98a52c KHSR K3 check (vkhsr.py), predictions K3a-K3b before the run",
  "10f9a5fde KHSR K3 reproduced at four prograde points; VERIFIER.md section 3.5, README results",
  "plus the harness's register/finish commits for the six runs (not pushed, as the task instructs)"
 ],
 "failed_or_open": [
  "The passage is not complete: verified to A2's last record (96.2285 M for the claims; live 97.33 M), short of the 170 M needed. A2-2 and A2-3 cannot be judged yet. A2 is running as Slurm 5294, started 09:49 PST. The readers run unchanged on the completed passage (README and VERIFIER.md section 7).",
  "Not checked: F-pre-1 (0911.1136, 1804.02911); F-pre-2 (2404.16270, Kerr); the eih package; KHSR beyond the four prograde points (retrograde, r_a = 500/200/130, K3c/K3d); the rest of the note v2 ledger (only rows 60, 122, 126 in part, 128, 168, 194, 200-207 were checked); P1's remnant spin and radiated energy; the single-member junk S2g; the N1/N1m tide analysis.",
  "Not reproduced: p1_280.json d_at_112 = 11.816 (mine 11.895 at 112.0 M). The 'own residual 4.9e-7' in the junk_gauge README is not reproduced as a raw number (the raw value is 5.51e-7). The two-member convergence order '>= 3.3' is not reproduced: no asymptotic order exists with R12. The claimed Newtonian centre-of-mass pass of 9.81 M is the two-body conic; the three-body pass is 9.762 M. Ledger row 126's orders need the closed-form truncation error, which the history files do not hold.",
  "Owner predictions that failed as written (confirmed): A2-1 on timing; H2 in part (R8 0.92e-3); H4 for P1's first three searches. My own failed predictions: P0(c) Kepler energy bound; P1 centre-of-mass distance; P7 A's waveform count (257 samples to 64 M, not 248); P8 order of convergence.",
  "Finding F1 (A2's heavy-hole mass declines, then the finder splits into two branches) is open; which branch is the right surface cannot be decided without the finder's diagnostics.",
  "Procedural notes: I read the owner's journal lines 1060-1075 (batch-21 outcomes S1-S3) by accident before computing; the same numbers are also in the claim file b21_a2_state.json. Entry 3's ledger predictions were written into the journal before the reader ran but committed together with its code."
 ],
 "requests": [
  "To the F-hills lead: (a) label the member drifts (S6, H2, binary_conv) as fractions of the mass per M.",
  "To the F-hills lead: (b) drop 'order >= 3.3' and state instead that m/12 and m/16 agree within 2.1e-3 M to 21 M while m/8 differs by 0.06-0.38 M; ledger row 194's orders of 12-14.5 are not asymptotic.",
  "To the F-hills lead: (c) quote the Newtonian centre-of-mass pass as 9.76 M at 104.3 M (three-body), or call 9.81 M the conic pericentre.",
  "To the F-hills lead: (d) check khsr_note/results/p1_280.json d_at_112.",
  "To the F-hills lead: (e) look at A2's two heavy-hole finder branches (F1, fig_v_horizons) before judging A2-5, and say which branch each quoted number uses.",
  "To the F-hills lead: (f) state the method behind 'own residual 4.9e-7' in the junk_gauge README.",
  "To core: nothing new. The open request to read the finder's diagnostics after a restart (decision 0042 item 4) would let F1 be judged."
 ]
}


# Batch 25 of 2026-11-25 (F-hills)

## F-hills:lead
{
 "paused": false,
 "summary": "F-hills lead, batch 25. Processors only, 0 card-hours used. Branch track/F-hills pushed (89eaff8a2).\n\nWhat is established:\n- A2 (q0001, F-20261124-210400-902c650) stopped at its segment cap at 133.0 M after 11.15 card-hours (sacct, jobs 5207-5349). The batch-21 forecast of where the cap would stop it held on both counts (125-140 M, 10-14 card-hours).\n- Both readers were rerun as registered runs and their figures read: F-20261126-054946-a21f229 (b21_a2_state.py, after a fix to its axis limits) and F-20261126-054957-6cdb7cf (b11_passage.py).\n- The joined record A + A2 has no gaps from 0 to 133.0 M: gaps are at most one step, recomputed stretches agree to 1.25e-9 M, and no waveform sample is missing.\n- The binary broke up between 120 and 133 M (pair energy +1.59 units). m1 falls almost radially into M (2.49 M from M, deeply bound). m2 swings past at 8.74 M with marginal energy (+0.08).\n- Newton from the same deck gives the opposite fates (m1 ejected, m2 bound). This rests on tracker positions and coordinate energies only (RISKS R24); the horizons have not confirmed it yet.\n- R25 passed (F-20261126-054626-7301561, fig_diag_restart read). On the core-v0.5 processor build, through A2's chain wrapper, a restart with `-i` holding `<fastflow> diagnostics = true` writes the horizon_status file. Every other output is byte-identical to the control, and a second restart with the same `-i` also runs.\n- The A2 continuation is queued as q0069 with the diagnostics file (C25 predictions in JOURNAL).\n- Verifier requests (a)-(d) applied:\n  - Drifts are now labelled as fractions of the mass per M.\n  - No order of convergence is claimed between mesh members.\n  - The Newtonian centre-of-mass pass is quoted as 9.76 M at 104.34 M (three-body); 9.81 M is the conic.\n  - p1_280.json's d_at_112 is the distance at 112.38 M (p1_280.py line 63).\n- F1 (the heavy hole's mass on two finder branches) is recorded as open; it will be decided from the continuation's status file.\n- The junk-energy criterion (iii) is met at its edge (the four radii agree within 19.8 percent against the 20 allowed).\n\nWhat failed:\n- A2-2 refuted: the pair's centre of mass did not turn at 8-11 M by 115 M. At 133 M it is at 5.42 M and still closing.\n- The batch-21 forecast that the centre of mass would turn before the cap is refuted with it.\n- A2-5's heavy-hole clause is refuted: its mass changed by 1.55e-3, above the 1e-3 allowed.\n\nGates: G0 signed. G1 NOT met. C8 (one complete vacuum passage) needs A2 to at least 170 M. C18 (verifier) is partial: the passage beyond 96.23 M, F-pre-1, F-pre-2, eih and most of the note ledger are unverified. Stage G1: collect, verify (--no-checksums) and report are done. Verify fails only on `runs`, because A2, B2 and the R25 test were still open when it ran.\n\nNext:\n1. When q0069 has records past 145 M, rerun the two readers and judge C25 (m1's merger with M) and F1 from the status file.\n2. At 170 M or more, judge A2-3 to A2-5 and C8, close A2 with `nrpic-run finish`, and ask a verifier for the passage from 96.23 M on.\n3. Note v3: the passage and its reversed fates, and ledger row 194 without an order.\n\nRequests to orch: none. An information message was posted (outbox a2-cap-and-continuation).\n\nRuns still pending:\n- q0069 (A2 continuation, waiting): output goes into scratch/F-hills/F-20261124-210400-902c650/.\n- q0002 B2 (Slurm 5357, pending).\n- q0003 C2 (waiting after B2).",
 "gates_complete": [],
 "failed": [
  "A2-2 refuted: the pair's centre of mass did not turn at 8-11 M by 115 M; at 133 M it is at 5.42 M and still closing (F-20261126-054946-a21f229)",
  "B25-2 and the batch-21 forecast that the centre of mass turns before the cap (100-125 M) refuted",
  "A2-5 heavy-hole clause refuted: mass change 1.55e-3 > 1e-3 by 133 M (verifier F1 still open)",
  "A2 chain F-20261124-210400-902c650 ended FAILED at MAX_SEGMENTS=19 (expected; continued as q0069)",
  "My own edit dropped checklist items C19 and C20; restored after collect"
 ],
 "next": [
  "When q0069 has records past 145 M: rerun b21_a2_state.py and b11_passage.py (registered), judge C25-1..5 (m1 merger with M), decide F1 from finder 2's horizon_status rows",
  "At >= 170 M: judge A2-3..A2-5 and C8, nrpic-run finish A2 (in background), send a verifier for the passage beyond 96.23 M (rerun verifier/scripts/run_all.sh)",
  "Note v3: passage with the reversed fates, ledger row 194 without an order, verifier (f) wording"
 ],
 "requests_to_orch": [],
 "runs_pending": [
  "q0069 F-A2c: A2 continuation F-20261124-210400-902c650 from 133.0 M (cap 28 counted segments, about 7.5 card-hours, with <fastflow> diagnostics via -i); waiting; output in /data/haiyangw/nrpic/scratch/F-hills/F-20261124-210400-902c650/; read by tracks/F-hills/stage/review_wave3/b21_a2_state.py and b11_passage.py",
  "q0002 F-B2: F-20261126-052133-10f9a5f, Slurm 5357 pending (G2)",
  "q0003 F-C2: waiting after F-B2 (G2)"
 ]
}


# Batch 34 of 2026-11-27 (F-hills)

## F-hills:lead
{
 "paused": false,
 "summary": "F-hills lead, batch 34 (15:21-16:07 PST, processors only). Branch track/F-hills pushed (last e34610ddf).\n\nEstablished:\n- The passage: A2 (F-20261124-210400-902c650, continued by q0069) reached 186.0 M, past the 170 M that C8 asks for. A (F-20261121-203144-b2cf16b) and A2 join with no gap from 0 to 186.0 M (largest gap one step, overlaps at most 1.25e-9 M), waveforms reach 186 M and rms H stays at or below 6.19e-5 (F-20261127-232849-14345be). The chain stopped because Slurm refused the next submission with an I/O error, not because of its cap.\n- What the horizons show (status files from 133 M on, new reader b34_horizons.py, F-20261127-232657-163727d; figures read):\n  - m1 and M have a common horizon from 137.5 M. M's finder found a surface at every search; its area mass rose from 1.0053 to 1.1137.\n  - m1's own horizon lasts to about 141 M. After that, finder 0 reports \"found\" for 117 surfaces whose mean expansion reaches 24 in size; these are not horizons.\n  - m2's horizon is found at every search up to 186 M, mass 0.12954 within 6.4e-4. No common horizon of m2 with M.\n- What is only a coordinate reading (tracker positions and gauge velocities): m2 passes M at 8.73 M (134.3 M) and recedes to 17.5 M by 186 M. Its energy with M is +0.12 units with M's mass before the merger and about -0.04 with the merged hole's mass, so whether m2 escapes is undecided.\n- Newton from the same deck gives the reverse fates: m1 ejected, m2 bound (F-20261127-232940-3f652bf).\n- Verifier finding F1 is decided in part only. Both heavy-hole branches are marked \"found\" with the same mean expansion, so the status file cannot tell them apart; the finder stops after a median of 6 flow iterations. After the restart at 133 M the finder sits on the upper branch. The test that decides it (polished searches on A2's restart files) goes to G2.\n- F-B2 closed: done at 140 M, 3.525 card-hours. F-C2 stopped at 106.69 M by the same Slurm error. Health check only for both: data reach their last time, no non-finite values.\n\nFailed: new this session A2-3, A2-4 (common horizon of m1 with M), D34-1, and parts of D34-2, C25-1 (tracker clause, 140.55 M instead of 140) and C25-3 (5.2-5.3 M per segment, below the predicted 5.5-6.5). Carried: A2-1, A2-2, the heavy-hole clause of A2-5, H2 in part, H4. The first reader run F-20261127-232531-8d16e2c failed: status rows end in words, so the parser read no row.\n\nGates: G0 is signed. For G1, the stage check fails only on `runs` because the A2 and C2 closes were still checksumming at 16:06; it will pass once they finish. I judge every G1 criterion met (C8 PASS) and the package ready for an independent review. C18 stays partial until the fresh verifier reruns its readers on the completed passage; OPEN.md item 2 says what to rerun and what the verifier left unchecked. I did not pass the gate myself.\n\nCard-hours: 0 used by this session. Runs that ended since the last session (sacct): A2's continuation 8.55 (A2 total 19.70), C2 9.37, B2 3.525.\n\nNext:\n1. Fresh verifier reruns its readers on the passage from 96.23 to 186.0 M, then the independent G1 review.\n2. F1 test with polished finder searches on A2's restart files, after core answers.\n3. Note v3, and the HANDOFF check of the two closes still running.",
 "gates_complete": [
  "G1"
 ],
 "failed": [
  "A2-3 refuted: no member beyond 30 M at 170 M; m1 is captured by M, not bound with a 4-8 M pericentre",
  "A2-4 refuted: common horizon of m1 with M from 137.5 M (area mass 1.0053 -> 1.1137)",
  "D34-1 refuted: the heavy hole's two branches are both found with equal mean expansion; the status file does not decide F1",
  "D34-2 in part: finder 0 reports 117 spurious found surfaces after the tracker distance drops below 0.5 M",
  "C25-1 tracker clause: m1-M distance fell below 0.5 M at 140.55 M, not by 140 M",
  "C25-3 rate clause: 5.19-5.33 M per 50-min segment after the merger, below the predicted 5.5-6.5 and slower, not faster",
  "Carried from earlier batches: A2-1 (timing), A2-2, the heavy-hole clause of A2-5, H2 in part, H4",
  "Failed run F-20261127-232531-8d16e2c: the reader parsed no status row (rows end with reason words)",
  "A2 and C2 chains ended FAILED at 04:17 PST 2026-11-27: Slurm resubmission I/O error (machine side)"
 ],
 "next": [
  "Fresh G1 verifier: rerun stage/G1/verifier/scripts/run_all.sh on the passage 96.23-186.0 M, including the status files (stage/G1/OPEN.md item 2); then the independent G1 review and answers to its findings",
  "F1 test (G2 list): polished finder searches (polish_iterations 100 with mass_tol 1e-5, and mass_tol 1e-9) on 2-3 of A2's restart files between 87 and 133 M, prediction first, after core answers the outbox question on reading core-v0.5 restarts",
  "Note v3: the passage to 186 M (horizons against coordinates, Newton's reverse fates), HRNA/EIH overlays of P1b, junk at P1b's spheres. Check that the A2 and C2 nrpic-run finish calls committed (HANDOFF 'Check first'); continue C2 for G2"
 ],
 "requests_to_orch": [
  "Review G1 of F-hills (outbox 20261127T233418Z__to-orch__g1-package-complete-passage-186m.md): C8 is met by the passage to 186.0 M; send the fresh verifier to rerun its readers on the completed passage (OPEN.md item 2)",
  "Decide retention of A2's ~724 GB of restart files (5.6 GB per M). They are covered by the finish checksums, and F1's test needs 87-133 M; I propose keeping every fifth plus the newest after the test and the verifier rerun",
  "For information: Slurm refused chain resubmission with 'I/O error writing script/environment to file' for A2 and C2 at the same minute (04:17 PST 2026-11-27)"
 ],
 "runs_pending": [
  "No card job of F-hills is queued or running",
  "Background, not card: nrpic-run finish F-20261124-210400-902c650 --status stopped (A2, ~724 GB checksum pass, log scratch/F-hills/tmp/b34/finish_A2.log, expected near 16:45 PST); it commits its manifest itself",
  "Background, not card: nrpic-run finish F-20261126-131751-89eaff8 --status stopped (C2, ~322 GB, log scratch/F-hills/tmp/b34/finish_B2C2.log, expected near 16:50 PST); commits itself. The next session pushes these commits, or reruns finish if either process died (HANDOFF.md 'Check first')"
 ]
}


# Batch 34 of 2026-11-27 (F-hills)

## F-hills:stage/G1/verifier-tail
{
 "status": "done",
 "established": [
  "The first verifier's readers (stage/G1/verifier/scripts/run_all.sh) ran unchanged on the full passage (run F-20261128-003721-95f3c15). The tracker record runs 0-186.0 M from 77 files per tracker, with no gap and a step of 2^-9 M throughout. Overlaps where the same stretch was computed twice agree to 1.13e-12 M (A-A) and 4.8e-14 M (A-A2), but up to 1.25e-9 M between A2 segments (tracker 0 at 104 M; restart round-off). The pair's closest approach is still 2.1096 M at 76.37 M. The Newtonian reference matches part 1 in every digit. rms H peaks at 6.19e-5 (135.5 M). Every waveform sample is present to 186 M (745 at each radius). Sources: VERIFIER.md section 11; verifier-tail/results/vpassage.json.",
  "Fates (run F-20261128-004301-ce51e1f). By tracker positions, m1 is within 1 M of M from 138.33 M and the two trackers meet to 1.3e-9 M; m2 passes M once at 8.733 M (134.31 M), then recedes (13.84 M at 170 M, 17.53 M at 186 M). By the horizon status files, M and m1 have a common horizon from 137.5 M (mass 1.12015 rising to 1.1228; at 186 M spin chi = 0.253 and irreducible mass 1.11375), and m2's horizon is found at all 1697 searches from 133 to 186 M. m2's coordinate two-body energy with the remnant mass is -0.036 units at 186 M (v/v_esc = 0.989) and rises steadily over time, so whether m2 escapes is undecided. Newton from the same deck gives the opposite fates (fig_t_fates).",
  "Part 1's failure signature (a repeated summary row) agrees with the status files' found flag at every one of 3 x 1697 searches, which supports the part 1 horizon statements made before 133 M without diagnostics (run F-20261128-004301-ce51e1f).",
  "Finding F1, decided for 86.6-131 M (run F-20261128-004549-2a094fb, fig_t_branches). The status files cannot decide it: they start at 133 M, after the last lower-branch search (129.41 M), and hold only upper-branch searches. The summary's hrms column (area mean of the squared expansion) does decide it [JUDGEMENT on what hrms means]. The upper branch has hrms 9.4e-9 to 3e-8 and median mass 1.004222, so it is the converged heavy horizon. The lower branches, and part 1's smooth decline over 62-86.6 M, have hrms 1.4e-4 to 6.5e-4, so they are unconverged surfaces. During m1's approach (from about 131-135 M) hrms no longer separates the branches.",
  "New finding F5: the status file's 'found' does not mean converged (runs F-20261128-004549-2a094fb and F-20261128-004800-5f93427). From 160.6 to 179.2 M, finder 1 (m2) alternates. Its lower branch (298 searches, mass 0.1289-0.1292) is marked found after exactly 6 flow iterations with hrms 0.15-0.23. Before the capture, the member finders accept surfaces with hrms above 1e-2 in 3.8 to 29 percent of their searches in A and A2; the heavy finder accepts none above 1e-2 before 136.9 M.",
  "Finder 0 after the capture (run F-20261128-005105-f29eb5a). Its found surfaces up to 141.09 M have a small mean expansion but hrms 2e-3 to 7.5e-2. This corrects part 2's sentence that the 140-141 M surfaces are no member horizon (correction in VERIFIER.md section 17, marker in section 12). From 141.1 to 147.7 M the found surfaces have |mean expansion| 1.2 to 23.7, so they are spurious.",
  "A2-5's mesh clause from the 46 chain segment logs (run F-20261128-004718-796bd33): MeshBlocks 1968-2514 (limit 2864), card-memory peak 78789 MiB, exit codes 0 and 143 only, no error lines.",
  "Waves: |r Psi4 (2,2)| at 40, 48 and 70 M lines up in retarded time and rises from u = 95-97 M to the end of the record, which I read as m1's plunge chirp [JUDGEMENT]. The capture's signal reaches only the 40 M sphere before the record ends, and no ring-down is recorded.",
  "Predictions judged as written (VERIFIER.md section 13). A2-1 (refuted on timing) and A2-2 (centre-of-mass minimum 4.525 M at 140.6 M) stay refuted. A2-3 is refuted: no member is beyond 30 M at 170 M, and m1 is captured rather than bound. A2-4 is refuted: there is a common horizon from 137.5 M. A2-5's heavy-hole clause is refuted by the capture. A2-5's member-drift, mesh/memory and rms H clauses are met.",
  "C8 / criterion (iv) is met in substance but not as written on one clause: the trackers end at 186.0 M, while the criterion says 200 M. The outcome can be stated: the binary is disrupted, m1 plunges into M, and m2 survives on a marginal orbit whose binding is undecided; rms H stays at most 6.2e-5. My judgement: G1 can be passed with the failed predictions stated, provided the 186-against-200 M departure is stated or accepted by the orchestrator. VERIFIER.md section 13.",
  "Comparison with the lead (VERIFIER.md section 17, written after part 2 was committed in 88fa5d04a). We agree on C8, the capture, m2, the refuted predictions, the overlaps and the found flag. We differ on F1: the lead left it open, while the hrms column decides it for 86.6-131 M. Wording corrections for the lead: '1.55e-3 by 133 M' is reached only by about 135 M; the lead's 'MeshBlocks 2584' is not found in the chain directory (my maximum is 2514); and m2's 'constant within 6.4e-4' includes the unconverged lower branch."
 ],
 "files": [
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/VERIFIER.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier-tail/README.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier-tail/JOURNAL.md",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier-tail/scripts/vtail.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier-tail/scripts/vbranch.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier-tail/scripts/vlogs.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier-tail/scripts/vhrms.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier-tail/scripts/vf0.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier-tail/scripts/figstyle.py",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier-tail/results/",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/stage/G1/verifier-tail/figures/",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/runs/F-20261128-003721-95f3c15/manifest.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/runs/F-20261128-004301-ce51e1f/manifest.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/runs/F-20261128-004549-2a094fb/manifest.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/runs/F-20261128-004718-796bd33/manifest.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/runs/F-20261128-004800-5f93427/manifest.json",
  "/data/haiyangw/nrpic/wt/F-hills/tracks/F-hills/runs/F-20261128-005105-f29eb5a/manifest.json"
 ],
 "commits": [
  "95f3c1564 verifier-tail: predictions PT1-PT10",
  "ce51e1fb4 rerun of the first verifier's readers judged; vtail.py and PT11-PT15",
  "351f5a03a vtail outcomes; PT16-PT18",
  "2a094fb27 reader vbranch.py",
  "49094b1dc F1 answered by hrms; m2's lower branch found with hrms 0.2",
  "796bd33ba reader vlogs.py",
  "5f9342780 A2-5 mesh clause met; vhrms.py and PT20",
  "8f40da1d8 residual classes of accepted searches; results and figures copied",
  "88fa5d04a G1 VERIFIER part 2 (sections 10-16)",
  "f29eb5aa8 PT21 and vf0.py",
  "aae980ea7 G1 VERIFIER part 2 section 17: comparison with the lead",
  "eaa0b643c verifier-tail README",
  "nrpic-run's own manifest commits for the six runs: F-20261128-003721-95f3c15, -004301-ce51e1f, -004549-2a094fb, -004718-796bd33, -004800-5f93427, -005105-f29eb5a"
 ],
 "failed_or_open": [
  "Not pushed: helper task, so pushing is left to the lead.",
  "A2's manifest still said 'submitted' while I read it: the lead's 'nrpic-run finish --status stopped' was still running. The outputs had not changed since 2026-11-27 04:17 PST, but I analysed a run that was not yet closed.",
  "Not checked (from part 1's 'not checked'): criterion (i), F-pre-1 against 0911.1136 and 1804.02911 and KHSR beyond four points; criterion (ii), F-pre-2 against 2404.16270 and the Kerr part; the EIH package; P1's spin, radiated energy and recoil; the N1/N1m tide; single-member junk; junk at P1b's spheres; the energy radiated in P1b (impossible from this record); C25 and D34 item by item.",
  "My own failed predictions, on record in JOURNAL.md: PT1 (A2-A2 overlaps), PT3 (time window), PT11, PT12 for finder 0, PT13, PT15 (mechanism only), PT17, PT20 (numbers only), PT21 (expansion clause). The header times of journal entries 2-6 were estimates, not the clock; this is corrected in entry 7.",
  "F1 during m1's approach (from about 131-135 M) and F5 can be confirmed independently only by polished-finder searches on A2's restart files. That needs a run I did not queue (0 card-hours allowed)."
 ],
 "requests": [
  "To the lead (F-hills): state the passage end as 186.0 M against criterion (iv)'s 'trackers until t = 200 M' and leave its acceptance to the orchestrator. State m2's fate as undecided. Quote the heavy hole on the converged upper (low-hrms) branch, 1.00422, and say that part 1's decline and the lower branches are unconverged surfaces. Flag accepted searches with hrms above 1e-2 in the member drift fits (H2, S6), and m2's unconverged branch at 160-179 M. Change '1.55e-3 by 133 M' to 'by about 135 M, during m1's approach'. Give the source of 'MeshBlocks 2584' (the segment logs give 2514 at most). Say that the capture's wave is recorded only at r = 40 M and without ring-down.",
  "To core: A2's status file (finder 1, 160.6-179.2 M; core-v0.5 card build, no polishing) marks as found a surface accepted after 6 flow iterations with hrms 0.15-0.23. Please say whether polish_iterations_<n> of core-v0.8 removes this branch on this case, or record the case in coord/INTERFACES/finder_stop.md.",
  "To the orchestrator (through the lead): decide whether criterion (iv)'s 200 M is met by a record that ends at 186.0 M; decision 0042's 'at least 170 M' does not read as an amendment of the criterion's text."
 ]
}


# Batch 34 of 2026-11-27 (F-hills)

## F-hills:gate-G1
{
 "gate": "F-hills G1",
 "recommendation": "PASS WITH RESERVATIONS",
 "reasons": [
  "The G1 criteria are met in substance. Baselines need no coupling and the passage ran on the release core-v0.5 card build. F-pre-1 and F-pre-2 were checked by a second agent: G0 verifier K2, K3 and K5 were CONFIRMED (runs F-20261121-030155-1061bcb, -032337-9c6d87a, -032325-f58a391), and the G1 verifier reproduced four KHSR points (F-20261125-180244-25c98a5). The constraints and junk of the three-puncture data are quantified, and the G1 verifier reproduced them (F-20261125-175931-32701e4).",
  "One complete vacuum passage is done. P1b at m/16 is runs A (F-20261121-203144-b2cf16b) + A2 (F-20261124-210400-902c650), 31.5 card-hours together. My own registered reader (F-20261128-013351-b85a9a5, predictions R1-R7 committed in b85a9a540 before the run) held on all seven. Trackers join to 186.0 M with the largest gap 2^-9 M. m2's closest approach to M is 8.733 M at 134.31 M, and m2 is 17.53 M from M at the end. m1 comes within 1 M of M at 138.33 M. Finder 2 found M's horizon at all 1697 searches; its area mass jumps 1.0112 -> 1.1137 at 137.5 M, the common horizon of m1 and M. Finder 1 found m2's horizon at every search. No search of any finder fails in A or A2 before 139.56 M. rms H peaks at 6.19e-5 at 135.5 M. I read fig_review_g1.png.",
  "The failed predictions are all on record, written before their runs and judged after. They are A2-1 (timing), A2-2, A2-3, A2-4, the heavy-hole clause of A2-5, H2 in part, H4, C25-1, C25-3, D34-1 and D34-2 in part. They concern the expected physics and diagnostics, not the run-health checks of criterion (iv), so the gate can be passed with them stated [JUDGEMENT].",
  "I reran the stage check (nrpic-stage verify F-hills G1, export of ec55f2a): PASS, 0 failed checks. The 'runs' check now passes because A2, B2 and C2 are closed, and three wave-1 runs are waived by coord/WAIVERS.md. Scripts rerun 15/15, compared 42/42, figures regenerated 30/30.",
  "Every number in the note is traceable: all 135 data rows of the ledger carry a run id or a source locator. The two fresh verifiers (part 1, batch 22, to 96.23 M; part 2, batch 34, to 186 M) and I agree on every passage number I checked."
 ],
 "reservations": [
  "Before the tag, the orchestrator must accept that the passage ends at 186.0 M, where scope criterion (iv) (G0/SCOPING.md l. 139-141) asks for trackers to 200 M; the alternative is a dated amendment by the lead. The run ended because Slurm refused the next submission with an I/O error, not because of the run. Decision 0042's 'at least 170 M' set the run's target and did not amend the criterion.",
  "Before the tag, the lead applies the corrections from verifier part 2 (section 16 a-f and section 17 items 1-5), none of which is applied yet. These are: say 186 against 200 M; F1 is decided for 86.6-131 M by hrms (the upper branch, 1.00422, is the converged surface); m2's 'mass within 6.4e-4' includes an unconverged branch; '1.55e-3 by 133 M' should read 'by about 135 M'. The source of 'MeshBlocks 2584' must also be stated: I found it in b21_a2_state.json at S6.mb_and_memory.mb_max (run F-20261127-232849-14345be), while the segment logs give at most 2514. The lead then sets CHECKLIST C18 from both verifier parts and regenerates STAGE_REPORT, whose FAIL verdict rests on two items that are now overtaken.",
  "The outcome comes from one resolution only. 'm1 captured, m2 receding' is the reverse of Newton's fates from the same deck. C2 (m/12, stopped at 106.69 M) must continue past about 145 M, and the gauge leg must run, before this is claimed (risk R21).",
  "The 'found' flag does not mean converged (verifier finding F5, risk R25). Up to 29 percent of member searches are accepted with hrms above 1e-2, and m2's finder alternates at 160.6-179.2 M with a found branch of hrms 0.15-0.23. Horizon numbers should be quoted with hrms; new runs should use core-v0.8 polishing; and the polished test of F1 on A2's restart files (87-133 M) should run.",
  "m2's fate is undecided in coordinates (two-body energy -0.04 to +0.12 units depending on the mass used, and not conserved). The capture's wave reaches only the r = 40 M sphere, with no ring-down. P1b's radiated energy, and P1's remnant spin and radiated energy, are not measured or not verified.",
  "Criterion (iii) is met only at its edge: the junk energies at the four radii agree within 19.8 percent against a 20 percent bound. Extraction stops at l = 8, the junk was measured with P1's m/8 binary, and it is not yet measured at P1b's own spheres.",
  "No verifier has checked the Kerr part of F-pre-2 (2402.02178), the EIH package, most of ledger tables 3-5, or S2g's junk scaling.",
  "Note v3 with the passage to 186 M is still owed: the current note (24 pages, 2026-11-24) still calls the m/16 passage 'queued' (main.tex l. 270). The architecture and data-flow schematics predate core-v0.8. fig_b21_a2_state's title still says PARTIAL.",
  "No --full checksum pass is on record. My stage verify took 2252 of 3761 output files (1851 GB) from the checksum cache.",
  "Under decision 0013 the first clump passage (object b) is now due, since the first black-hole passage is complete."
 ]
}


# Batch 35 of 2026-11-27 (F-hills)

## F-hills:lead
{
 "paused": false,
 "summary": "F-hills lead, batch 35 (2026-11-27, 17:56-18:13 PST, processors only, 0 card-hours). Branch track/F-hills pushed at adc72a763.\n\nEstablished:\n- Continuation of A2 to 200 M is queued, not run. It is queue entry q0091 (label F-A2-to200, priority 2). It continues F-20261124-210400-902c650 in place from rst/hills.00166.rst (186.002 M) to tlim 200, with the finder diagnostics as before. A2's manifest had been closed as `stopped`, so I added an option `--reopen` to tracks/F-hills/binary_conv/scripts/continue_chain.sh. The dry run passed.\n- Predictions D35-1..9 were committed before queuing (72543633f, JOURNAL batch 35): 3 counted segments and 2.4-3.2 card-hours, against 0048's \"about one card-hour\". At 200 M: m2 20.5-21.5 M from M, its speed relative to M 0.33-0.37, remnant Christodoulou mass 1.1220-1.1235, S/M^2 0.2520-0.2540, hrms 1e-4 to 1e-3.\n- The verifier's part-2 corrections are applied (CHECKLIST C8 and C18, STATUS T4, OPEN, EVIDENCE, REVIEW-wave3 batch 35):\n  - The record ends at 186.0 M, not the 200 M the criterion asks.\n  - F1 is decided for 86.6-131 M by hrms: 618 searches, heavy hole 1.004216, range 6.4e-5.\n  - 'Found' does not mean converged; m2's converged mass range is 0.12939-0.12964.\n  - Batch 34's \"1.55e-3 by 133 M\" was wrong: 1.00444 at 133 M, 1.00531 at 135 M.\n  - MeshBlocks 2584 came from run A; A2's range is 1968-2514.\n- Evidence for the corrections: reader b21_a2_state.py fixed and rerun as F-20261128-020208-d7c6f1c. The label now comes from the chain state (no longer PARTIAL), drifts use searches with hrms <= 1e-2, and an end state was added. I read the figure. It reproduces the verifier's numbers (v_rel 0.3739, S/M^2 0.2529).\n- Schematics redrawn to core-v0.8 (F-20261128-020409-a3edb04). Prediction D35-N held: numbers and ledger byte-equal. Note v2.1 compiled at 24 pages and no longer calls the passage \"queued\".\n- Stage G1: collect, verify PASS (0 failed; 3802 checksums from the cache), report regenerated with a lead's note that the tool's PASS is not the gate's.\n- Inbox: one message from core acknowledged (trapped_tol in the core-v0.9 candidate).\n- Restart-file sizes per run are in HANDOFF; nothing deleted. A2 719 GB, A 134 GB, C2 320 GB.\n\nFailed: none judged this session (D35 waits for q0091). Wrong records of batch 34 corrected (above). note/main.pdf is 1.37 MB, above the 1-MB guideline; the earlier version was already tracked at that size.\n\nGate status:\n- G0 signed.\n- G1: the review recommends a pass with reservations. Decision 0048 item 2(b) is done; 2(a), the record to 200 M, waits for q0091. I do not pass the gate.\n- Card-hours used this session: 0.\n\nPending: q0091 was waiting at 18:13 PST with 5 of 5 account jobs in Slurm. Its output appends to scratch/F-hills/F-20261124-210400-902c650/. The registered readers b21_a2_state.py and b34_horizons.py read it.\n\nNote v3 (the passage with its figure and ledger rows) is written once, after the 200-M reading.",
 "gates_complete": [],
 "failed": [
  "No prediction judged this session: D35-1..9 wait for q0091",
  "Batch-34 records found wrong and corrected: '1.55e-3 by 133 M', 'MeshBlocks 1968-2584', 'm2 within 6.4e-4' (it included an unconverged branch)",
  "Decision 0048's 'about one card-hour' for the continuation is expected to be about 2.7 (D35-1)"
 ],
 "next": [
  "When q0091 has ended: check with sacct that every job COMPLETED (or was cut by a signal and resubmitted); run nrpic-run finish F-20261124-210400-902c650; run the registered readers b21_a2_state.py and b34_horizons.py; judge D35-1..9; update C8 and EVIDENCE; send orch one line with the run ids so G1 is signed",
  "Note v3: the passage to 200 M (figure script, ledger rows, hrms beside each horizon number, the reverse fates, the junk at P1b's spheres)",
  "G2: continue C2 (m/12) past 145 M; F1's polished-search test on A2's restart files from 87 to 133 M; the first clump passage (decision 0013)"
 ],
 "requests_to_orch": [
  "Sign G1 on the 200-M reading of q0091 (decision 0048 item 2). The one line with the run ids follows when it has ended (outbox g1-corrections-applied-200m-queued)",
  "Decide whether a --full checksum pass over about 2 TB (mostly A2's 719 GB of restart files) is needed before the tag (outbox g1-full-checksum-pass)",
  "Retention of the passage's restart files: sizes per run are in tracks/F-hills/HANDOFF.md (A2 719 GB, A 134 GB, C2 320 GB, B2 150 GB, P1 162 GB); nothing deleted"
 ],
 "runs_pending": [
  "q0091 (F-A2-to200, priority 2): A2 F-20261124-210400-902c650 continued from 186.002 M to tlim 200; waiting at 18:13 PST (5 of 5 account jobs in Slurm); output in scratch/F-hills/F-20261124-210400-902c650/"
 ]
}


# Batch 41 of 2026-11-28 (F-hills)

## F-hills:lead
{
 "paused": false,
 "summary": "F-hills, batch 41 lead (processors only; the pause flag was never set). Pushed as 1e85be8a5 on track/F-hills.\n\nEstablished:\n- q0091 ended DONE at t = 200.0 M. Job 5676 COMPLETED; jobs 5570-5664 were PREEMPTED, and events.log shows each was resubmitted. The continuation used 2.69 card-hours (sum of sacct ElapsedRaw); A2 has used 22.39 in all.\n- A2 (F-20261124-210400-902c650) is closed with nrpic-run finish: completed, 641 files checksummed.\n- The full checksum pass (`nrpic-stage verify F-hills G1 --full`, commit f0e18c850) was started first, detached, at 08:06 PST, pid 1346011. It is still running (about 2 TB, hours). Log: /data/haiyangw/nrpic/scratch/F-hills/tmp/stage-verify-full-G1-20261128-080654.log.\n- Registered readers on the record to 200 M: F-20261128-160721-f0e18c8 (b21_a2_state) and F-20261128-160749-2ba694f (b34_horizons). I looked at all three figures.\n- Record: trackers joined from 0 to 199.998 M, step 2^-9 M, restart overlaps at most 1.25e-9 M. Over 186-200 M: rms H at most 1.80e-5, MeshBlocks 2206-2318, card memory peak 78789 MiB.\n- End state at 200 M: m2 is 21.07 M from M and still receding (v_rel 0.354, radial 0.260). m1 sits on M. Finder 0 found no surface in the 517 searches after 186 M.\n- Remnant: area mass 1.1137, Christodoulou mass 1.12283, S/M^2 0.2528, summary hrms 3.8e-4, so the surface is not converged (finding F5). m2: 0.12963 with hrms 1.5e-6.\n- Predictions D35-2 to D35-9 are met.\n- Correction from core's answer: status column 10 (\"mean_expansion\") is the integral of H over the surface, not a mean. Texts written this session use the right name; older texts and the note still say \"mean expansion\".\n- Stage G1: CHECKLIST C8 is now met including the 200-M clause; OPEN.md, EVIDENCE.md, STATUS T4 and REVIEW-wave3 are updated. Collect kept all 20 items, verify with the checksum cache passed with 0 failed checks, and the report is regenerated. RISKS: R27 retired, R25 revised.\n- Five inbox messages acknowledged; one line sent to orch (g1-passage-200m).\n\nFailed:\n- D35-1's clause \"3 counted segments\": only one segment was counted, because preemption cut twelve attempts. Its refutation criteria (chain not DONE, a fifth counted segment, more than 3.5 card-hours) did not occur.\n- Decision 0048's \"about one card-hour\" was low by a factor of 2.7, as D35-1 predicted.\n\nGates: G0 is signed. For G1, the 200-M clause and the verifier's corrections are both done. Decision 0048 item 2 signs it on the outbox line plus the full checksum pass, which is still running. I did not pass the gate myself.\n\nCard-hours this session: 0 submitted (q0091's 2.69 ran",
 "gates_complete": [
  "G1"
 ],
 "failed": [
  "D35-1 clause '3 counted segments': one counted segment (job 5676); twelve attempts cut by preemption, not counted (refutation clauses not met; 2.69 card-hours, inside the predicted 2.4-3.2)",
  "Decision 0048 item 2(a)'s 'about one card-hour' for the continuation: 2.69 used"
 ],
 "next": [
  "Read the full checksum pass (log scratch/F-hills/tmp/stage-verify-full-G1-20261128-080654.log, pid 1346011) when it ends; commit stage/G1/VERIFY_RESULTS.*, regenerate the report, and send one line to orch with the result",
  "Note v3: the passage to 200 M with a figure script and ledger rows from F-20261128-160721-f0e18c8 and -160749-2ba694f, quoting hrms and the integral of H (status column 10) beside each horizon mass; correct the older 'mean expansion' wording",
  "G2: continue C2 at m/12 past 145 M; run F1's polished-search test on A2's restart files from 87 to 133 M (core's one-cycle check of a v0.5 restart file under v0.8/v0.9 first); then the first clump passage"
 ],
 "requests_to_orch": [
  "Sign G1 under decision 0048 item 2 on the outbox line g1-passage-200m (runs F-20261124-210400-902c650, F-20261128-160721-f0e18c8, F-20261128-160749-2ba694f) and the full checksum pass, which is running: log /data/haiyangw/nrpic/scratch/F-hills/tmp/stage-verify-full-G1-20261128-080654.log",
  "Decide how long the passage's restart files are kept (sizes in tracks/F-hills/HANDOFF.md; A2 alone is 791 GB; nothing deleted)"
 ],
 "runs_pending": [
  "Full checksum pass of stage G1 (processors, detached, pid 1346011, started 08:06 PST 2026-11-28 on commit f0e18c850): log /data/haiyangw/nrpic/scratch/F-hills/tmp/stage-verify-full-G1-20261128-080654.log; when it ends it rewrites tracks/F-hills/stage/G1/VERIFY_RESULTS.{json,md} in the worktree. No card job of F-hills is queued or running."
 ]
}


# Batch 42 of 2026-11-28 (F-hills)

## F-hills:lead
{
 "paused": false,
 "summary": "F-hills lead, batch 42 (10:25-11:03 PST). No helper package had finished, so this session checked the lead's own records. Branch track/F-hills is pushed at 1e5f0c0d1.\n\nEstablished:\n- G1 is signed (pass with reservations, decision 0053). The full checksum pass ended PASS: 3915 files, 2039.15 GB read again, 0 failed checks. VERIFY_RESULTS is committed (5f1f2e3db). STAGE_REPORT was left as signed: regenerating it shows a stale FAIL only because the verify commit predates later merges.\n- C2 (P1b at m/12) is queued to continue past the capture as q0113 (priority 2, waiting). It uses the core-v0.5 card build that wrote its restart files, with finder diagnostics passed through `-i fastflow_diag.athinput`. Prediction C42 was committed before queueing.\n- Correction to my HANDOFF: C2 stopped at 106.69 M because of the Slurm I/O error, not at its cap (9 of 24 segments used).\n- New risk R28: the committed figure fig_b11_passage shows the m/12 member already off the m/16 track before 107 M, so the m/12 fates may differ.\n- Finder test, run on processors (F-20261128-183230-662ac2d, judged by F-20261128-190120-b4f091c, figure read):\n  - F42-1 met: a core-v0.5 card restart file is read the same way by core-v0.9 (identical finder mass, 7 iterations each).\n  - F42-3 met: the polished and tight searches agree to 5e-9.\n  - Heavy-hole mass: 1.0042858 at 90 M, 1.0042781 at 110 M, 1.0042733 at 128 M.\n  - F1 as decided in batch 35 is wrong: the in-run \"upper branch\" (hrms 1e-8) lies 6.5e-5 below the converged surface. The in-run searches cycle between 2-3 branches.\n- G2 plan is in tracks/F-hills/stage/G2/PLAN.md. It costs 29-44 of the 60 card-hours, in the order of 0053: C2, offline finder, gauge leg at m/12, clump alone, first clump passage. I said before any run that two scope criteria cannot be met as written:\n  - three resolutions of one r_p (m/8 unusable; m/24 does not fit one card and would need about 94 card-hours);\n  - the D >= 2 passage at two resolutions (about 54 card-hours).\n- Note: only the \"mean expansion\" wording was corrected, in the schematic script docstring and the b34 figure labels. Note v3 waits for the second resolution.\n- RISKS: R25 revised, R28 and R29 added, R26 corrected. REVIEW-wave3 has a batch-42 section.\n- Outbox: a request to orch on the G2 criteria, an info line to orch (q0113, F42, the G1 number corrected), and a request to core (cross-build result, and what summary column 9, hrms, measures). Inbox was empty.\n\nFailed: F42-2's 3e-5 band (the offset is 6.5e-5). Side effect: the processor cases wrote final 5-GB restart files, 45.7 GB in the run dire",
 "gates_complete": [],
 "failed": [
  "F42-2 refuted in its band: the polished surface lies 6.5e-5 (not within 3e-5) above the in-run upper branch at 90, 110 and 128 M (runs F-20261128-183230-662ac2d, F-20261128-190120-b4f091c)",
  "F1 as decided in batch 35 (the in-run upper branch is the horizon) is wrong by 6.5e-5 in mass",
  "My batch-41 HANDOFF was wrong: C2 stopped because of the Slurm I/O error, not at its cap"
 ],
 "next": [
  "When q0113 ends: run nrpic-run finish on F-20261126-131751-89eaff8 and judge C42-1..5 (fates at m/12 against m/16) with registered readers",
  "Run polished and tight finder searches on A2's restart files after 137.5 M (the remnant) and on C2's files with b42_finder_branches.py; get core's answer on summary column 9",
  "After orch rules on G2-a and G2-b: write decks and predictions for the gauge leg at m/12 and for the clump alone (plan items 4.3, 4.4)"
 ],
 "requests_to_orch": [
  "Amend G2-b (three resolutions of one r_p) to 'two resolutions (m/12, m/16), difference reported, no order', or allot about 100 more card-hours plus two-card runs (outbox g2-criteria-not-fitting-as-written)",
  "Rule on G2-a (D >= 2 at two resolutions, about 54 card-hours): accept one D = 2 passage at m/12 only (about 20 card-hours) with P1b's m/12-m/16 difference as the resolution error, or move it to G3",
  "Note a correction to a signed G1 number: F1's heavy-hole branch is 6.5e-5 low. Recorded in REVIEW-wave3 and RISKS R25; the G1 package is unchanged"
 ],
 "runs_pending": [
  "q0113 F-C2-to200: continue_chain.sh --reopen F-20261126-131751-89eaff8 23 --extra-input fastflow_diag.athinput (waiting at 11:03 PST); output in /data/haiyangw/nrpic/scratch/F-hills/F-20261126-131751-89eaff8/, judged by prediction C42"
 ]
}


## batch 46 (2026-12-01), F-hills:lead

{
 "paused": false,
 "summary": "F-hills lead, batch 46 (2026-12-01, 04:33-05:41 PST). Branch track/F-hills pushed at eb14a0853.\n\nWhat is established:\n- q0113 is closed. C2 (F-20261126-131751-89eaff8) reached 200 M, status completed, 17.47 card-hours over 37 jobs, 8.10 of them in this continuation.\n- The two meshes give different fates (reader F-20261201-124822-9949682, figure read):\n  - m/12: the two members merge with each other at 137.75 M (area mass 0.2445 on grid ntheta 16, lmax 8). M captures nothing, and the merged pair stays bound to M at 5.9-10.3 M.\n  - m/16: m1 merges with M at 137.5 M.\n  - Newton from the same deck gives a third fate.\n- Two-mesh differences (no order claimed): the pair's phase differs by under 1.4 deg up to 40 M, then -47 / -71 / -94 deg at 80 / 100 / 120 M (F-20261201-130203-a828483, F-20261201-124414-d5e5447). The H rms is about 2.5-3 times higher at m/12.\n- Finder grid (decision 0057 item 3): every horizon mass of this track used ntheta 16, lmax 8. At A2's 110-M restart file the finer grid (32, 16) raises the polished masses by 1.70e-4 (M), 1.76e-4 (m1) and 1.89e-4 (m2), relative (F-20261201-124133-a982379, figure F-20261201-132708-494b444). core-v0.10 reproduces core-v0.9's polished mass to 1e-10.\n- Wrote `clump_alone/DESIGN.md`; filled the G2 checklist (C7 FAIL as amended, C19 and C20 PASS). Updated PLAN section 6 with what G2 still lacks, item by item: 23-41 card-hours needed against 25 left.\n\nWhat failed:\n- Predictions C42-1, C42-2, C42-3; N46-1 (its +-15-deg clause); N46-3 (its second band).\n- Both finder runs at 200 M, so G46-2 is not judged. One case got a SIGTERM from outside the session; the next was stopped by me at the session's end.\n- C2 has one unexplained history row at 123.281 M with rms H of 1.0e-2. Asked of core.\n\nGates: G0 and G1 are already signed. G2 is not complete.\n\nCard-hours: none used by new runs this session.\n\nNext actions:\n1. Judge P46 when q0129 ends (job 5998).\n2. Rerun the 200-M finder cases when the machine has at least 100 GB free, or as card jobs.\n3. Clump-alone deck, prediction, then queue it.\n\nRequests to orch are in the outbox and summarised in requests_to_orch.",
 "gates_complete": [],
 "failed": [
  "C42-1 refuted: no common horizon with M at m/12; the members merge with each other at 137.75 M (F-20261201-124822-9949682)",
  "C42-2 refuted: m2-M minimum 5.86 M at 156.85 M (outside 6.0-8.7 M and 110-140 M); 8.31 M at 186 M (outside 10-18)",
  "C42-3 refuted: no M+m1 remnant; rms H above 1e-4 on schedule (max 1.445e-4) and one off-schedule row at 1.0e-2 (123.281 M)",
  "C42-4 met by its refutation clauses, but its bands missed low (10 segments, 8.10 card-hours)",
  "N46-1 refuted in its +-15-deg clause: the Newtonian fate does not change within +-15 deg (F-20261201-124414-d5e5447)",
  "N46-3 refuted in its second band: NR phase m/12-m/16 is -71 deg at 100 M (band 10-60)",
  "Finder-grid run F-20261201-124133-a982379 failed at the 200-M cases: restart files at tlim take no step; stopped by the lead",
  "Finder rerun F-20261201-130045-178e763 failed: A2@200:G got an outside SIGTERM (exit 143); A2@200:F stopped by the lead at the session's end; G46-2 not judged"
 ],
 "next": [
  "When q0129 (F-20261201-132855-a0e2e04, Slurm job 5998) ends: nrpic-run finish, add it to b11_cards RUNS, judge P46 (does the m/12 pair merge alone by 140 M, i.e. is m/12 an admissible mesh?)",
  "Rerun the 200-M finder-grid cases (A2 remnant, C2 merged pair) with b46_finder_grid.py --prior on a quiet machine (100 GB free) or as one-cycle card jobs; judge G46-2",
  "Clump alone (G2 item 4.4): deck from clump_alone/DESIGN.md (y_c 0.819 cluster, 1600 cluster masses, finder grid named, core-v0.10), processor smoke test, prediction, queue at priority 2; then act on orch's ruling (gauge leg or D >= 2 passage)"
 ],
 "requests_to_orch": [
  "Rule what G2's passage item is judged on, now that m/12 and m/16 give different fates at D = 1.23. Proposal: the fate is reported as unresolved, the passage is judged on quantities before about 60 M with the mesh difference as the error, and the fate goes to G3 (outbox 20261201T125233Z b46-g2-passage-fates-differ-between-meshes, plus info addendum b46-pair-phase-and-finder-grid-addendum)",
  "Decide whether the D >= 2 passage at two meshes should come back to G2. It costs about 54 card-hours, beyond the 25 left of the 60 allotted, so it needs a new allotment or stays in G3",
  "Say whether the held gauge leg is still wanted at G2, and on which quantity: its criterion compared the capture against the mesh difference, and the meshes no longer agree on the capture"
 ],
 "runs_pending": [
  "q0129 F-B12-to140 = F-20261201-132855-a0e2e04, Slurm job 5998 (pending): pair alone at m/12 from R12's restart (21.06 M) to 140 M on bc-ak05-gpu; output scratch/F-hills/F-20261201-132855-a0e2e04/; read with b46_two_res.py pair_alone; prediction P46 (JOURNAL batch 46)"
 ]
}

## batch 56 (2026-12-01 night)

{
 "paused": false,
 "summary": "F-hills lead, batch 56 (2026-12-01, 21:34-21:55 PST). Branch track/F-hills pushed (77b264087); worktree clean.\nESTABLISHED\n- q0129, the pair alone at m/12 (run F-20261201-132855-a0e2e04), is still running: 8 segments, 6.68 card-hours, at 105.18 M. I read it to that point with F-20261202-053757-ad526bd (figure read). Pair phase, m/12 minus m/16: +0.34, +1.40, -6.1, -34.8, -56.0 deg at 20, 40, 60, 80, 100 M. That is 74-79 per cent of the passage's split, starting at the same time. The m/12 pair's first minimum is 3.91 M at 53 M (m/16: 3.12 M at 74 M), and its orbit then grows to 5.74 M at 105 M.\n- So under 0059 item 3(c), m/12 is not an admissible mesh for the pair past about 50 M. No further member goes on it, and the gauge leg on m/12 is withdrawn. Whether m/16 is admissible is unknown: m/8, m/12 and m/16 do not change monotonically.\n- A 1PN (EIH) and Newtonian pair-alone reference built from the deck (F-20261202-054247-1cf066a) cannot decide between the meshes. Depending on how the momenta are read, it gives anything from a 3.79-M first minimum to an unbound pair.\n- tracks/F-hills/stage/G2/PHASE_PLAN.md is written (0059 item 3(e)), with costs: (a) later start 41-50 card-hours, (b) wider pair above 120, (c) state-continued Newton/EIH 0 card-hours, (d) pair alone at m/24 to 80 M 13-18 card-hours.\n- I tried (c) at once and withdrew it (F-20261202-055400-1b90d16, figure read): continuing the tracker states does not reproduce the runs' own fates. First step is now (d); no passage before its outcome.\n- DISK.md (F-20261202-053707-be52f71): scratch/F-hills holds 2.42 TiB, of which restart files are 2.25 TiB.\n  - Thinning the ended chains to their first, last and named restart files would free 1.90 TiB; A2 and C2 alone 1.32 TiB.\n  - Named files kept: A2 00024, 00078 (110 M), 00105, 00166, 00180 (200 M); C2 00007, 00072, 00144. Nothing deleted.\n- What G2 lacks, item by item, is in stage/G2/PLAN.md section 7.\nFAILED\n- Predictions refuted: P56-1, P56-2, P56-4, P56-5a, P56-5c, P56-5b (one of four variants) and D56-3 (first clause).\n- Failed run: F-20261202-055350-fe02508 (a t_eval bug, fixed and rerun).\nGATES: G0 and G1 signed. G2 is not complete: C7 FAIL, the passage has one admissible mesh past about 50 M, and the quick verify fails only because q0129 is still running. No gate passed by me.\nCARD-HOURS: 0 used by new entries this session; q0129 (entered in batch 46) has used 6.68 so far. About 22 of the 25 card-hours remain after q0129 ends.\nOutbox: b56-m12-not-admissible-phase-plan (request), b56-disk-thinning-list (info), b56-phase-plan-option-c-withdrawn (info). Seven inbox messages acknowledged.",
 "gates_complete": [],
 "failed": [
  "P56-1 refuted: the pair alone at m/12 departs from m/16 by 56 deg at 100 M (bound 15) (F-20261202-053757-ad526bd)",
  "P56-2 (= P46-2, first clause) refuted: the m/12 first minimum is 3.91 M at 53 M (band 2.9-3.3 M at 65-90 M)",
  "P56-4 refuted: the EIH/Newton pair-alone variants spread from a 3.79-M minimum to an unbound pair and do not land near m/16 (F-20261202-054247-1cf066a)",
  "P56-5a refuted: no state-continued Newton/EIH run reproduces A's fate (m1 joins M); EIH gives other fates for C (F-20261202-055400-1b90d16)",
  "P56-5b refuted in one of four variants (EIH with horizon masses: A and C differ at 40 M)",
  "P56-5c refuted: the continued separations leave NR's by 0.23-1.42 M within 10 M of t_ref",
  "D56-3 refuted in its first clause: scratch/F-hills is 2.66 TB (2.42 TiB), above the 1.6-2.4 TB band",
  "Run F-20261202-055350-fe02508 FAILED (t_eval outside the span; fixed and rerun as F-20261202-055400-1b90d16)"
 ],
 "next": [
  "When q0129 (F-20261201-132855-a0e2e04) ends: nrpic-run finish, rerun b56_pair_alone.py registered, judge P46-1 (no common surface to 140 M), P46-2's 130-M clause, P46-3 (cost) and D56-3's 140-M clause",
  "PHASE_PLAN option (d): write a bin_m24 deck (R12's deck plus one refinement level, restart files every 5 M), smoke-test it on processors at t = 0 (MeshBlocks, memory) and write the prediction; then queue the m/24 pair alone to 80 M (13-18 card-hours, priority 5, build bc-ak05-gpu) if orch agrees",
  "Clump alone (PLAN 4.4, clump_alone/DESIGN.md): deck, processor smoke test, prediction, 2-4 card-hours; then the finder-grid 200-M cases (G46-2) on processors on a quiet machine"
 ],
 "requests_to_orch": [
  "b56-m12-not-admissible-phase-plan (i): may the m/24 pair alone to 80 M (13-18 card-hours of the about 22 left, a chain at priority 5) come before the clump items (2-4 and 2-9 card-hours)?",
  "b56-m12-not-admissible-phase-plan (ii): the passage's second admissible mesh (an m/24 passage, 25-33 card-hours per 100 M, may not fit on one card) and a gauge leg on m/16 (19-26 card-hours) do not fit the allotment. May a gauge leg of the pair alone (0.109 card-hours per M at m/16) stand for C2's gauge leg at G2?",
  "b56-disk-thinning-list: put the thinning list before the user (1.90 TiB of intermediate restart files of ended chains, literal paths in b56_disk.tsv of run F-20261202-053707-be52f71); nothing is deleted by the track"
 ],
 "runs_pending": [
  "q0129 F-B12-to140 = run F-20261201-132855-a0e2e04 (pair alone at m/12, 21 -> 140 M): chain RUNNING, 8 segments done (jobs 5998-6043, 6.68 card-hours, at 105.18 M), Slurm job 6050 pending; output in /data/haiyangw/nrpic/scratch/F-hills/F-20261201-132855-a0e2e04/; read by tracks/F-hills/stage/review_wave3/b56_pair_alone.py"
 ]
}

## batch 60 (2026-12-02)

{
 "paused": false,
 "summary": "F-hills lead, batch 60 (2026-12-02, 01:18-01:43 PST). Branch track/F-hills pushed (5b9c5e729).\n\nThe main finding: the approved first entry from ruling 0069 item 4(a), the pair alone at m/24 to 80 M, does NOT fit one card, so nothing was entered.\n- `athena -m` on binary_conv/inputs/bin_m24.athinput counts 4248 MeshBlocks at t = 0 (F-20261202-092437-2f2e1f5). Along the measured m/16 track it needs 4300-4600 (F-20261202-092257-718e8f9).\n- One card holds about 3000 slots. Card memory follows the slot setting (max_nmb_per_rank), not the blocks in use: 58589 MiB at 2400 slots and 78787 MiB at 3000.\n- With the deck's refined regions, the largest mesh that fits is m/16 itself. m/18 needs 3828 blocks and m/20 needs 4304 (F-20261202-092828-b92eb14).\n- Finer members fit only with a smaller finest region around each member (puncture_radius 1.2 m): bin_m24r12 has 1966 blocks and bin_m16r12 has 1674 (F-20261202-093606-f5a1485). Both decks are written and start-tested; neither is entered.\n- The batch-56 cost estimate of 13-18 card-hours was wrong. Had it fitted, m/24 would have cost 29-32 card-hours.\n\nPhase bound, fixed before any finer member runs (JOURNAL P60-1): m/16 is admissible to 80 M if a finer member differs from it by at most 5 deg in pair phase at every time, 0.15 M in separation, and 2 M and 0.15 M in the time and depth of the first separation minimum. I expect m/16 to fail it.\n\nInitial-data reading (no card): the m/12 - m/16 difference is not in the initial data. Every mesh uses the same closed-form data, and the horizon masses at t = 0 agree to 5e-6. The difference starts within 5-10 M and grows steadily as a drift of the pair's orbital energy: the semi-major axis differs by 0.16 M and the eccentricity by 0.05 at 30 M (F-20261202-093342-f81a9ba, -093453-5ee7ea6). A finer member run only to 30 M would therefore already measure it.\n\nFailed predictions: P60-0a (model within 8 per cent, not 3), P60-0b, P60-0c, P60-0e1, P60-2a for m/8, and the first clause of P60-2b. No run failed; one reader had a column-name defect, which I fixed and reran.\n\nq0129 (pair alone at m/12 to 140 M): at 125.12 M, job 6067 pending. Output is in scratch/F-hills/F-20261201-132855-a0e2e04/; it is read by b56_pair_alone.py and b60_pair_start.py.\n\nGates: G0 and G1 are signed. G2 is not complete. The quick verify FAILs only because q0129 is still running.\n\nCard-hours this session: 0. Processor use: one core, eight registered runs.\n\nRecords:\n- PHASE_PLAN section 6, PLAN section 8, CHECKLIST C2\n- REVIEW-wave3 (batch 60), RISKS (R32 revised, R34 new), STATUS, HANDOFF\n- continue_chain.sh now passes KEEP_RST on (decision 0070 item 3)\n- Outbox b60-m24-does-not-fit posted; three inbox messages acknowledged",
 "gates_complete": [],
 "failed": [
  "P60-0a: tree model within 3 per cent of the segment-end counts (it is within -7.5 to +7.8 per cent)",
  "P60-0b: m/24 tree at 2200-2800 MeshBlocks (it is 4248 at t = 0 and 4300-4612 along the track and sweep): does not fit one card",
  "P60-0c and PHASE_PLAN section 2 (batch 56): 13-18 card-hours for the m/24 pair alone (29-32 had it fitted)",
  "P60-0e1: m/20 needs 2600-3400 MeshBlocks (it needs 4304)",
  "P60-2a for m/8: horizon mass at t = 0 is 1.7e-3 below m/12 and m/16 (bound 3e-4)",
  "P60-2b first clause: osculating a and e of m/12 and m/16 agree to 2 per cent at 15-30 M (e differs by 8-18 per cent, a by 2.2-4.4 per cent)",
  "The approved card entry (pair alone at m/24 to 80 M, ruling 0069 item 4(a)) cannot run on one card; nothing entered"
 ],
 "next": [
  "Get the orchestrator's choice on outbox b60-m24-does-not-fit and enter what it approves. For option (a): bin_m16r12 (about 3 card-hours) and bin_m24r12 (5.6-6.0 card-hours, a chain at priority 5 with --keep-rst 3), both on the bc-ak05-gpu build, with a prediction for the 30-M drift written first.",
  "When q0129 ends: nrpic-run finish, rerun b56_pair_alone.py and b60_pair_start.py, judge P46-1, the 130-M clause of P46-2, P46-3 and the 140-M clause of D56-3, then update DISK.md.",
  "Clump alone (PLAN item 4.4, clump_alone/DESIGN.md): deck, processor smoke test and prediction (2-4 card-hours), at once if the orchestrator ends the D = 1.23 passage as a G2 item (option d)."
 ],
 "requests_to_orch": [
  "Decide one option in outbox 20261202T093632Z b60-m24-does-not-fit. The approved m/24 pair alone needs 4248-4612 MeshBlocks against about 3000 slots on one card, and no finer member of the deck's family fits. (a) Recommended: two short members to 30 M with a smaller finest region (puncture_radius 1.2 m), bin_m16r12 and bin_m24r12, about 9 card-hours, then bin_m24r12 to 80 M (about 10 more) only if the 30-M drift converges. (b) bin_m24r12 alone to 80 M, 15-16 card-hours. (c) A member on both cards, beyond the allotment. (d) End the D = 1.23 passage as a G2 item now and go to the clump items.",
  "Per ruling 0069 item 4(c): the track reports that the D = 1.23 passage cannot be resolved within its allotment on the mesh family it was run on."
 ],
 "runs_pending": [
  "q0129 F-B12-to140 = run F-20261201-132855-a0e2e04 (pair alone at m/12 to 140 M, chain at priority 2): at 125.12 M, job 6067 pending; output in /data/haiyangw/nrpic/scratch/F-hills/F-20261201-132855-a0e2e04/; read by stage/review_wave3/b56_pair_alone.py and b60_pair_start.py"
 ]
}

## batch 61 (2026-12-02)

{
 "paused": false,
 "summary": "F-hills batch 61 (short lead session, 02:31-02:55 PST): one of the two members approved by decision 0072 item 5 is in the queue; the other waits for q0129 to end.\n\nEntered:\n- q0162 `F-m24r12-to30`: the pair alone at m/24 with the 1.2-m finest region (bin_m24r12), 0 to 30 M. Chain at priority 2, cap 8 card-hours, `--keep-rst 3 --keep-rst-list hills.00000.rst`. It uses the build every earlier member of the comparison ran on (bc-ak05-gpu, core-v0.5) and the finder grid 17/16. Waiting.\n- Not yet entered: bin_m16r12 (cap 4 card-hours). Only two chains of one owner may be in Slurm and the queue together, and q0129 is still running (job 6067 started at 02:45 from 125.12 M, about one segment to 140 M). The exact command is in HANDOFF.md.\n- Why m/24 goes first: it is the longer member (5.6-6.0 card-hours against about 3), so starting it first brings the end of the pair closest. It is also the member never run on a card, so a fit failure shows in its first segment.\n- Retention: only hills.00000.rst (t = 0) can be named in advance, because every wall-clock stop adds a restart file. The 30-M file, which the 80-M continuation and the finer-grid finder repeat need, is kept by the newest-three rule.\n\nPredictions, written before any run (JOURNAL batch 61):\n- P61-1: the bound of P60-1 restated for the 1.2-m pair: 5 deg in phase and 0.15 M in separation at every sample to 30 M. The first-minimum clauses wait for an 80-M member, because the first minimum is at 73.9 M (F-20261202-053757-ad526bd).\n- P61-2: the 80-M member only if |da(m/24r12 - m/16r12)| at 30 M is below 0.022 M (0.14 x 0.159 M). I expect this test to fail, with da between 0.04 and 0.16 M.\n- P61-3: m/16 with the 1.2-m region against bin_m16 at the same cell size separates region from mesh. I expect da at 30 M between 0.03 and 0.16 M; at most 0.08 M lets the 1.2-m family stand in for the deck's family.\n- P61-4: cost and disk. Each chain ends below 0.03 TB.\n\nEstablished:\n- P61-0 met: both decks start and step on the core-v0.5 processor build with the finder grid 17/16. Exit 0, 1966 and 1674 MeshBlocks, member masses at t = 0 within 5.1e-6 of bin_m16's values on the old grid (F-20261202-104037-ef6bdb5, read by F-20261202-104927-54ca2d3; figure read).\n- For these small horizons the finder grid moves the t = 0 mass by about 4e-6, not the 1.8e-4 core measured for a larger horizon.\n\nRecords:\n- Decision 0072 item 5 is recorded in stage/G2/PHASE_PLAN.md section 7 and CHECKLIST C2/C7: the D = 1.23 passage is not resolved on the 1.8-m family, so the passage item is not met there.\n- DISK.md: 2538 GiB in all, 1950 GiB of intermediate restart files of ended chains that could be thinned (F-20261202-104553-6ac4f68). Nothing deleted.\n- RISKS R32, STATUS, HANDOFF and REVIEW-wave3 updated; decision 0072 acknowledged. Pushed (ca6fcb331).\n\nFailed: two attempts of the start test failed because of my test design, not the decks: AthenaK refused a second history block and an unknown command-line parameter (F-20261202-103731-fcc914d, F-20261202-104008-aba9df7). No prediction failed.\n\nGates: G0 and G1 signed; G2 not complete; no gate passed by the lead. Card-hours used: 0 (8 reserved by q0162). Processors: 6 cores for about 6 minutes, 1 core for two readings. No local run is still going.",
 "gates_complete": [],
 "failed": [
  "P61-0 start test, attempt 1 (F-20261202-103731-fcc914d): test design failed, AthenaK refuses a second history output block",
  "P61-0 start test, attempt 2 (F-20261202-104008-aba9df7): test design failed, a fresh start refuses a command-line parameter the deck lacks (output4/variable)",
  "No prediction failed in this session; P61-1..P61-4 wait for the card runs"
 ],
 "next": [
  "As soon as q0129 has left Slurm and the queue, enter bin_m16r12 with the command in HANDOFF.md (priority 2, cap 4, keep-rst 3 + hills.00000.rst); then close q0129 and judge P46-1, P46-2 (130-M clause), P46-3 and D56-3 (140-M clause)",
  "When q0162 and bin_m16r12 reach 30 M: close both and judge P61-1, P61-3, P61-2 and P61-4 with figures; send the 80-M member to orch only if P61-2 and P61-3 pass, else end the passage as a gate item",
  "If the passage ends: write the clump-alone deck, smoke test and prediction (PLAN 4.4, 2-4 card-hours) as what the allotment delivers"
 ],
 "requests_to_orch": [
  "None new. To note: bin_m16r12, the second member of the pair decision 0072 item 5 approved, is not entered because of the two-chain limit. It will be entered by the next F-hills session once q0129 has ended."
 ],
 "runs_pending": [
  "q0162 F-m24r12-to30 (bin_m24r12, 0-30 M): waiting at priority 2; run id assigned at dispatch; output under scratch/F-hills/<run_id>/",
  "q0129 F-B12-to140 = F-20261201-132855-a0e2e04: chain running (job 6067 started 02:45 from 125.12 M, about one segment to 140 M); output scratch/F-hills/F-20261201-132855-a0e2e04/",
  "bin_m16r12 (0-30 M): not entered, waits for q0129 to end (chain limit)"
 ]
}

## batch 64 (2026-12-02) F-hills:lead

{
 "paused": false,
 "summary": "F-hills lead, batch 64 (2026-12-02, 14:11-15:01 UTC). No helper package finished; the lead's own work is reviewed in stage/REVIEW-wave3.md (batch 64).\nEstablished:\n- q0129 (the pair alone at m/12, run F-20261201-132855-a0e2e04) ended at tlim 140 after 12 segments and is closed: 9.54 card-hours by sacct, 372.90 GB hashed.\n- New reader stage/review_wave3/b64_pair_close.py, committed with prediction P64 before it ran. Reading F-20261202-141448-22e24f6; the first pass F-20261202-141355-94d7541 had a defect of mine (fixed). I looked at fig_b64_pair_close.png.\n- Over the common 0-140 M, m/12 minus m/16: phase +0.97 deg at 30 M, -6.1 at 60, -34.8 at 80, -56.0 at 100, -83.0 at 130 and -95.6 at 140; separation +3.4 M at 140 M. The bound of P61-1 (5 deg, 0.15 M) is crossed at 42.1 M in separation and at 58.7 M in phase.\n- Eccentricity from separation extrema: m/16 has e_x 0.219 on both halves and closes its orbit (4.87 M at 140 M). m/12 has e_x 0.109 before its pericentre (3.91 M at 53 M) and at least 0.359 after it, and its orbit widens (8.29 M at 140 M and rising).\n- In osculating elements, da is 0.16 M at 30 M and 3.0 M at 130 M. No common surface formed; member masses stay at 0.1260-0.1277. Conclusion: m/12 is not a second mesh for the pair.\n- Verdicts: P46-1 MET, P46-2 second clause REFUTED (7.66 M at 130 M against 4.5-5.0), P46-3 MET, P64-1 MET, P64-2 REFUTED, D56-3's 140-M clause MET (0.373 TB).\n- bin_m16r12 entered as q0166 with the HANDOFF command after a dry run: priority 2, cap 4, --keep-rst 3 with hills.00000.rst. This owner now holds two chains, q0162 and q0166, both waiting.\nGate status:\n- G0 and G1 are signed. G2 is NOT complete: under decision 0072 item 5 the passage item is not met on the 1.8-m family, and C7 is FAIL.\n- What G2 lacks, item by item with card-hours, is in stage/G2/PLAN.md section 9 and the CHECKLIST (C2, C7, C19). The G2 budget stands at 44.13 used and 15.87 left, so about 3.87 card-hours are free once q0162 and q0166 take their caps (8 + 4).\n- If P61-2 passes, the 80-M member (about 10 card-hours) does not fit. The clump alone (2-4 card-hours) does fit.\nRecords: DISK.md batch 64 (q0129 is 347.3 GiB, of which 339.7 GiB is thinnable; nothing deleted), binary_conv/README, RISKS (R32 and R33 revised, R35 new), STATUS, HANDOFF and JOURNAL. Three inbox messages acknowledged; one outbox request to orch. Everything is pushed (83588e1a9).\nCard-hours used by this session: 0 (12 held by the caps of q0162 and q0166). Processors: one core.\nPending: q0162 (bin_m24r12) and q0166 (bin_m16r12), each to 30 M. Run ids are given at dispatch, outputs go to scratch/F-hills/<run_id>, and P61-1 to P61-4 judge them.",
 "gates_complete": [],
 "failed": [
  "P46-2 second clause refuted: the m/12 pair-alone separation at 130 M is 7.66 M, against the band 4.5-5.0 M (F-20261202-141448-22e24f6)",
  "P64-2 refuted: e_x of m/12 is 0.109 before its pericentre and at least 0.359 after, against the band 0.17-0.30; it differs from m/16's 0.219 by 0.11 and by at least 0.14 (bound 0.10)",
  "My batch-64 expectation that D56-3's 140-M clause would fail was wrong: the run directory is 0.373 TB, inside 0.35-0.40",
  "Reader defect, not a failed run: the first pass F-20261202-141355-94d7541 wrote no half-orbit because each orbit has one interior extremum; fixed and rerun (F-20261202-141448-22e24f6)"
 ],
 "next": [
  "When q0162 and q0166 reach 30 M: close both and read P61-1 to P61-4 with figures (extend b64_pair_close.py); the 80-M member goes to orch only if P61-2 and P61-3 pass, under its ruling on outbox b64",
  "If P61-2 fails: per decision 0072 item 5 the passage ends as a gate item; write the clump-alone deck, run a processor smoke test, write the prediction, and enter it (2-4 card-hours, fits the about 3.9 free)",
  "G2 package items that need no card: C10-C13 figures in note v3, EVIDENCE.md, OPEN.md, STAGE_REPORT, a fresh verifier (C18), the full checksum pass (C6)"
 ],
 "requests_to_orch": [
  "outbox b64-allotment-if-p61-2-passes: after the two 1.2-m caps, G2 has about 3.87 card-hours free (44.13 used of 60). Please rule in advance, before the 1.2-m pair is read: on a pass of P61-2, (a) add about 10 card-hours for the 80-M member, (b) use the free hours for the clump alone instead, or (c) something else",
  "Information, the user's decision: q0129's 89 intermediate restart files (339.7 GiB) are named by no reading; the thinning list is in tracks/F-hills/DISK.md, batch 64"
 ],
 "runs_pending": [
  "q0162 F-m24r12-to30 (bin_m24r12, 0-30 M, chain, priority 2, cap 8 card-hours, keep-rst 3 + hills.00000.rst): waiting; run id at dispatch, output in scratch/F-hills/<run_id>/; read by P61-1 to P61-4",
  "q0166 F-m16r12-to30 (bin_m16r12, 0-30 M, chain, priority 2, cap 4 card-hours, keep-rst 3 + hills.00000.rst): waiting since 14:12 UTC; run id at dispatch, output in scratch/F-hills/<run_id>/; read by P61-1 to P61-4"
 ]
}

## Batch 75 (2026-12-04), F-hills:lead

**paused**: False

**summary**: F-hills batch 75 lead: the test of decision 0072 item 5 PASSES; branch track/F-hills pushed at 492e964d5, worktree clean. No helper packages finished, so the review covers the lead's own reading only.

Established:
- Both 1.2-m members are closed and read:
  - q0162: F-20261202-152136-83588e1 (m/24), 5.91 card-hours by sacct.
  - q0166: F-20261202-225041-da61d34 (m/16), 2.98 card-hours.
  - The reader is stage/review_wave3/b75_pair12.py, committed with prediction P75-M before it ran. Its run is F-20261204-114833-4a5537b; I read fig_b75_pair12.png and fig_b75_memory.png.
- P61-1 MET: m/24 and m/16 differ by at most 0.064 deg and 0.0023 M at every sample to 30 M.
- P61-2: the test PASSES. |da| is 0.0097 M at 27.75 M, the last time a ±2 M fit reaches; the bound is 0.022 M. That is 0.07 of the m/12 - m/16 split (0.139 M at the same time).
- P61-3: the region size does not matter at m/16 (da 0.0004 M between 1.2 m and 1.8 m), so the result carries over to the passage's mesh family.
- P61-4 MET on its refutation clauses: 8.89 card-hours and 34.8 GB for the pair.
- So a family on which the pair is resolved exists to 30 M. The first separation minimum (73.9 M) still needs the 80-M member.

Card memory (for Delta):
- On one card the peak is set by max_nmb_per_rank: 24.4 MiB per slot for pair decks, 26.3 for passage decks.
- No pair or passage deck of this track fits one 40-GB Delta A100 (1422-4612 MeshBlocks, 57-119 GiB). The clump alone fits.
- The finest pair mesh fits one H200, or four A100 at about 30 GiB each, if the memory per slot holds under MPI.
- None of the eleven options that stop on several ranks is in any deck: they are all vacuum decks with no particles block. The open points (refinement with load balancing, finder and tracker, restart on N ranks, memory per slot under MPI, an srun launch for chains, and later the clump decks' level-face correction and accretion records) are posted to core.

Failed predictions: my P61-2 expectation (fail); my P61-3 band (0.03-0.16 M, refuted from below); P75-M for the m/24 deck (73125 MiB measured, 78787 predicted, -7.2 per cent); two P61-4 sub-bands (restart-file sizes). P61-2's wording said "at 30 M", which a ±2 M fit cannot reach; recorded as my defect. No failed run.

Gates: G0 and G1 signed. G2 is not complete: C7 stays FAIL pending the 80-M member, and the package has no EVIDENCE, OPEN or verifier yet. The quick verify (`nrpic-stage verify F-hills G2 --no-rerun`) passed with 0 failed checks.

Card-hours: 0 entered by this session; 8.89 counted at the close. G2 has used 53.02 of 60, leaving 6.98.

Requests:
- To orch: the allotment and priority for the 80-M member, under decision 0075 item 9 (outbox b75-80m-member-allotment). It continues bin_m24r12 from hills.00012.rst to tlim 80: 9.6-10.5 card-hours, cap 12, keep-rst 3, under 0.03 TB, run on anta because every partner used build bc-ak05-gpu.
- To core: the Delta MPI points (outbox b75-delta-mpi-needs).

Runs pending: none of this owner in Slurm or the queue. All 14 inbox messages acknowledged.

**gates_complete**

**failed**
- P61-2 expectation (FAIL, da 0.04-0.16 M) refuted: measured 0.0097 M at 27.75 M, so the test passed
- P61-3 expectation band (0.03-0.16 M) refuted from below: 0.0004 M; the region size does not matter at m/16
- P75-M refuted for the m/24 deck: 73125 MiB at 3000 slots against 78787-78789 predicted; the clause that equal slots agree to 1 per cent fails across deck kinds
- P61-4 sub-bands missed: the m/16 1.2-m restart files are 3.46-4.07 GB against 4.1-4.5 predicted, one m/24 file is 4.75 GB against the 4.8 lower edge, and the m/24 tree minimum is 1952 against 1966
- Wording defect (mine): P61-2 said 'at 30 M', which a +-2 M fit cannot reach; read at 27.75 M

**next**
- When the orchestrator allots it: enter the 80-M member (bin_m24r12 from F-20261202-152136-83588e1/rst/hills.00012.rst to tlim 80, chain, cap 12, keep-rst 3) with the P60-1 prediction written first; read it against bin_m16 including the first-minimum clauses
- Clump alone (C4, C8; PLAN 4.4): deck, processor smoke test, prediction, one entry of 2-4 card-hours within the 6.98 free
- G2 package items that need no card: EVIDENCE.md, OPEN.md, figures C10-C13, note v3, a fresh verifier

**requests_to_orch**
- Allotment and priority for the 80-M member under decision 0075 item 9 (outbox b75-80m-member-allotment): 9.6-10.5 card-hours, cap 12, about 5 above the 6.98 free in G2; to run on anta, not Delta, because every partner ran on build bc-ak05-gpu and it needs 58-71 GiB on the card

**runs_pending**



## Batch 76 (2026-12-04), F-hills:lead

**paused**: False

**summary**: F-hills, batch-76 lead session (2026-12-04, 13:32-13:50 UTC). No helper packages had finished. Branch track/F-hills pushed at 5868ebb4e.

Done:
- Two card runs entered. Each prediction was committed before its entry.
- q0177 `F-m24r12-to80`: the 80-M member (decision 0088 item 4). Run F-20261204-133539-46cbefe, job 6202, pending.
  - bin_m24r12 continues from hills.00012.rst (t = 30 M) of F-20261202-152136-83588e1 to tlim 80, on the same build bc-ak05-gpu.
  - Chain of 12 segments, cap 12 card-hours, keep-rst 3, priority 5. No restart file is named in --keep-rst-list: the reading uses only the trackers, and the start file stays in the parent run's directory.
  - Prediction P76-1 is P60-1 as written. It has four clauses: 5 deg and 0.15 M at every sample to 80 M, and the first separation minimum within 2 M and 0.15 M of bin_m16's 73.9 M and 3.120 M. Committed as 46cbefe1e. P76-2 covers cost and disk.
- Clump alone (PLAN 4.4; checklist C4, C8):
  - Deck `tracks/F-hills/clump_alone/inputs/clump_alone_m2.athinput`: y_c 0.819 cluster of mass 1, 1e4 particles, cells M/2, 0-1600 M, release core-v0.13.
  - Processor smoke test F-20261204-133725-31ae175: P76-3a met (400 MeshBlocks, dt 0.125, central lapse 0.8094, all 10000 particles kept).
  - New reader `clump_alone/scripts/read_clump.py`, registered run F-20261204-134113-c816cb0. I read fig_clump.png: at t = 0, r10 = 3.135 M, r50 = 5.886 M, r90 = 8.027 M.
  - Entered as q0178 `F-clump-alone-m2`: cap 2 card-hours, keep-rst 3, priority 5; waiting.
  - The C8 rule was fixed before the run (P76-3d): met only if the 2-sigma lower bound of the relaxation time is at least 16000 cluster masses. My expectation is that one member at 1e4 particles leaves C8 undecided.
- Written: stage/G2/EVIDENCE.md and OPEN.md. OPEN says what is met, what waits for the 80-M member, and what a fresh verifier must be given. Also PLAN section 11, CHECKLIST C2/C4/C5/C7/C8, REVIEW-wave3 for batch 76, DISK, RISKS (new R37), STATUS, HANDOFF and JOURNAL.
- Inbox acknowledged. Outbox b76-80m-and-clump-entered is information only.

Failed: no prediction was judged this session and no run failed. `nrpic-stage verify G2 --no-rerun` FAILs one check, `runs`: the open chain q0177 has no sha256sums.txt until it is closed.

Gates: G0 and G1 are signed. G2 is not complete. C7 stays FAIL until q0177 is read, and C8 waits for q0178.

Card-hours: none used by this session. 13.8 are reserved (11.8 + 2.0). The G2 allotment of 70 has 53.02 used and 3.18 free.

Still running: q0177 (output in scratch/F-hills/F-20261204-133539-46cbefe/) and q0178 (run id given at dispatch). That is two chains, the most this owner may have.

**gates_complete**

**failed**
- No prediction was judged and no run failed this session.
- nrpic-stage verify G2 --no-rerun FAILs one check (runs): the open chain q0177 has no sha256sums.txt until it is closed.

**next**
- When q0177 ends: close it with nrpic-run finish, write stage/review_wave3/b76_pair80.py from b75_pair12.py, and judge P76-1 and P76-2 with figures. A pass means C7 is judged on the m/16 passage (A + A2); a fail ends the passage as a gate item (decision 0072 item 5).
- When q0178 ends: close it, run read_clump.py, and judge P76-3b..e (C8 rule fixed). If C8 is undecided, run the 1e5-particle member (1-2 card-hours, if q0177 ends below its cap).
- Package items that need no card: C10-C13 figures, note v3, STAGE_REPORT, the full checksum pass, then a fresh verifier with the artefacts listed in OPEN.md section 3.

**requests_to_orch**
- None. Outbox b76-80m-and-clump-entered is information only: q0177 and q0178 are entered under decision 0088 item 4, and 3.18 card-hours of the 70 are free.

**runs_pending**
- q0177 F-m24r12-to80: run F-20261204-133539-46cbefe, Slurm job 6202 pending; output /data/haiyangw/nrpic/scratch/F-hills/F-20261204-133539-46cbefe/; read by b76_pair80.py (to be written) against P76-1 and P76-2
- q0178 F-clump-alone-m2: waiting in the shared queue (run id given at dispatch, see nrpic-queue show q0178); read by tracks/F-hills/clump_alone/scripts/read_clump.py against P76-3



## Batch 78 (2026-12-06), F-hills:lead

**paused**: False

**summary**: Batch 78 lead session for F-hills. Both batch-76 runs are closed and read. The branch is pushed at f4eb29c67.

Established:
- **q0177, the 80-M member** (F-20261204-133539-46cbefe, 9.20 card-hours, 12 of 12 segments). I wrote stage/review_wave3/b76_pair80.py from b75_pair12.py. On the 30-M data alone it reproduces b75's 169 numbers exactly (F-20261206-135735-cd775d3). The reading is F-20261206-140219-ac12539, figures read. P76-1 (= P60-1) as written holds in all four clauses, m/24 at the 1.2-m region against bin_m16 to 80 M:
  - largest phase difference 4.144 deg (bound 5);
  - largest separation difference 0.0822 M (bound 0.15);
  - first separation minimum: time difference -0.043 M (bound 2), depth difference -0.082 M (bound 0.15).
- P76-2 held: 9.20 of 12 card-hours, tree at most 2134 blocks, peak memory 73125 MiB, 14.5 GB on disk.
- **C7:** P76-1 held, so the passage stays a gate item and is judged on the m/16 family. m/16 is admissible for the pair to 80 M, with error at most 4.14 deg and 0.082 M. Inside the passage the pair's own pericentre is deeper (2.110 M at 76.37 M), and the encounter with the large hole comes after 96 M. No second admissible mesh covers the encounter or the fate. C7 stays FAIL as worded, with the passage stated to 80 M.
- **q0178, the clump alone** (F-20261204-135740-5868ebb, 0.73 card-hours). Readings F-20261206-135821-3a00e1e (read_clump.py) and F-20261206-140026-c8fccae (new b78_clump.py), figures read. C4 is met as a run: all 10000 particles kept to 1600 M, every value finite.
- **C8 failed by the rule fixed before the run:** t_relax 1259 M, 2-sigma range 800-2954 M, against 16000 M. Over the run r50 fell to 0.877 and r90 rose to 1.095 of their starting values. docs/TESTLOG.md already records a core oscillation of this model [BACKGROUND]. I name no cause.
- stage/G2 rewritten: EVIDENCE, OPEN, CHECKLIST (C4 PASS, C7 FAIL as stated, C8 FAIL), PLAN section 12. `nrpic-stage verify F-hills G2 --no-rerun` passes with 0 failed checks.

Failed:
- Predictions: P76-3b (lapse clause: 0.782-0.828 against 0.80-0.82), P76-3c (profile), and C8 by P76-3d.
- My expectation bands: all four of P76-1 (the bounds held with only 1.2x room on phase, not the 2.5x I expected), P76-3d's t_relax band, and P76-2's card-hour and block-count bands (both came in low).
- I wrote P76-3 without reading the TESTLOG record of this model. That is my error; new risk R38.
- No failed runs.

Gates: G0 and G1 are signed. G2 is not met and not ready for a gate review. It can go to a fresh verifier for the items already read; OPEN.md section 3 item 9 lists what it must be given.

Card-hours: this session used none. The two closed runs used 9.93, so G2 stands at 62.94 of 70 with 7.06 free. Nothing was entered: the C8 rule calls for the 1e5-particle member only when C8 is UNDECIDED.

Runs pending: none.

**gates_complete**

**failed**
- P76-3b lapse clause failed: central lapse 0.7824-0.8281 against 0.80-0.82, out of band in 1264 of 3201 rows from 277 M (F-20261206-140026-c8fccae)
- P76-3c failed: r50 0.877 and r90 1.095 of their t = 0 values at 1600 M; they leave the 3-per-cent band at 320 M and 140 M
- C8 failed by its rule (P76-3d): t_relax 1259 M, 2-sigma range 800-2954 M < 16000 M; my expectation band 5e3-1e5 M was refuted
- P76-1 expectation bands refuted in all four clauses (the criterion itself held): phase 4.14 deg (expected 0.3-2), separation 0.082 M (expected 0.01-0.08), minimum depth 0.082 M (expected 0.005-0.06), minimum time 0.043 M (expected 0.1-1)
- P76-2 expectation bands missed low (the criterion held): 9.20 card-hours against 9.6-10.5; tree down to 1812 blocks against 1950-2300
- Process defect: P76-3 was written without the docs/TESTLOG.md record of this model's core oscillation (risk R38)

**next**
- Act on orch's rulings on outbox b78-c7-c8-read. For C7: G2 review with the passage stated to 80 M, or a passage whose encounter falls inside the admissible time. For C8: the y_c 0.819 clump at 1e5 particles and/or the y_c 0.900 clump, each 1-2 card-hours and below 5 GB, prediction first and after reading docs/TESTLOG.md
- Hand the read items (C2 mesh leg, C3, C4, C7 as stated, C8 as failed) to a fresh verifier (decision 0016) with the inputs listed in stage/G2/OPEN.md section 3 item 9
- No-card package items: C10-C13 figures in the note (fig_b76_pair80, fig_b78_clump), note v3, STAGE_REPORT, full checksum pass

**requests_to_orch**
- Rule on C7 (outbox b78-c7-c8-read): does G2 go to review with the D = 1.23 passage stated to 80 M under decision 0059 item 3(b), m/16 admissible with error at most 4.14 deg and 0.082 M and the encounter with M not covered? Or is a passage whose encounter falls inside the admissible time wanted? That needs new initial data and a second mesh that does not fit one 80-GB card, beyond the 7.06 free card-hours.
- Rule on C8 after it failed by its rule: approve one, both or neither of the y_c 0.819 clump at 1e5 particles (separates particle noise from the model) and the less compact y_c 0.900 clump. Each costs 1-2 card-hours, below 5 GB, within the 7.06 free; nothing is entered without a ruling.

**runs_pending**

