# DISK: run directories of E-stoch-inf and which could go (decision 0063 item 5)

Lead of E, batch 52, 2026-12-01 14:30 PST. Sizes: `du -s --block-size=1M` over `scratch/E-stoch-inf/*/` at 14:24-14:29
PST (raw list `scratch/E-stoch-inf/tmp/b52/du_runs.txt`, 501 directories, 3.24 TB in all; /data had 6.5 TB free).
Update of batch 56 (2026-12-01 21:44 PST, registered reading E-20261202-054412-565bec7: `ionice -c3 nice du` of
the 24 run directories made after the batch-52 list, 0.30 GB in all, the largest 107 MB; /data 5.9 TB free, 95 per
cent). The batch-52 sizes below stand (no older directory grew: no card run of this owner has started since).
**Nothing is deleted by Track E.** The user decides; this file only names candidates, with the reason and what would
be lost. Classes:
- **A, superseded**: a later run on a later build repeats the same deck and seed and is the one the gate read.
- **B, read and recorded**: the statistics the gate uses are read and saved (journals, ledgers, json in committed
  run outputs or the note); the dumps are kept only for a re-reading. Candidates after the gate that reads them is
  signed; the restart files and histories (small) should be kept, the dump files (`*.sf.NNNNN.*`, the bulk) could go.
- **C, keep**: evidence of a gate under review, a reproduction figure's only source, or a chain segment.

## A. Superseded (candidates now): 0.17 TB

| Run | Size | What | Superseded by |
|---|---|---|---|
| E-20261121-075255-8cf90e7 | 58 GB | usr group 2: U256 (USR 256^3, s = +1) on the scouting branch build | U256ap, E-20261121-211214-0377aab (release core-v0.6 repeat; the G2 gate read that one) |
| E-20261121-085221-1f579fe | 58 GB | usr step 4: U256m (s = -1) on the scouting branch build | U256am, E-20261121-214629-da64fb7 (release repeat) |
| E-20261121-202929-43dcc9c | 58 GB | g2prod T: step time and card memory of the USR deck at 256^3, 320^3, 384^3, 40 steps each | nothing to repeat: a timing run whose numbers are in g2prod/JOURNAL; its dumps were never read for physics |

## B. Read and recorded; candidates once the reading gate is signed (G1 and G2 are signed): about 1.09 TB

| Run | Size | What | Gate | Recorded in |
|---|---|---|---|---|
| E-20261122-110042-ffcb4b3, E-20261122-023427-0ac3f0b | 163 + 163 GB | U320am/ap, USR 320^3 resolution pair (U-R) | G2 signed | g2prod JOURNAL, stage/G2 |
| E-20261123-230004-861aea7, -230507-a6246b1 | 81 + 81 GB | U256qp/qm quarter-amplitude pair | G2 signed | g2prod entry 4, stage/G2/GATE_REVIEW |
| E-20261122-152116-0542096, -113320-9bbb52b | 81 + 81 GB | U256hm/hp halving pair | G2 signed | as above |
| E-20261122-071038-d9f933b, -033244-564627b | 81 + 81 GB | U256bm/bp second seed | G2 signed | as above |
| E-20261122-190341-0419be6 | 32 GB | U256nc sign-flip control | G2 signed | as above |
| E-20261120-222424-0eb754b | 61 GB | window scan L9 (scouting build) | G2 signed | window JOURNAL |
| E-20261121-131000-b23055b | 58 GB | a4res step 3 resolution test | G1 signed | a4res JOURNAL |
| E-20261121-032828-fe18c5f, E-20261115-172629-312a82c, E-20261115-172625-416fec0 | 50 + 40 + 38 GB | ladder: second P256 realisation, jobs B and C | G1 signed | ladder RESULTS, stage/G1 |

Sum of class B listed: about 1.09 TB. The release repeats U256ap/am (E-20261121-211214-0377aab, -214629-da64fb7,
81 GB each) and P256v6 (E-20261121-202935-31520bc, 50 GB) are the G2 gate's main evidence: keep (C) until the user
decides whether signed gates keep their dumps.

## C. Keep (gate under review, reproduction sources, chain segments)

- G3 (signed 2026-12-01, decision 0066; batch-56 note): the 128^3 baseline and level-2 pairs, about 0.40 TB. Keep
  in any case the members the queued paired mesh set reads against (b000-b003 of the pilot, m000-m003 of base00, and
  G3-R's r_p1/r_m1, HANDOFF), and the 16 level-2 pairs (G4 needs them per review section 6). Batch-52 text: the 128^3 baseline and level-2 pairs, about 0.40 TB (E-20261126-200833-f2f4622 to
  E-20261129-075142-e69a67b; G3-C E-20261126-030044-6933f21 49 GB). Each member's dumps are at t = 0 and tlim only;
  whether every member's zeta map is saved as a field outside the dumps is [TO VERIFY] (g3 JOURNAL entries 15-23);
  if it is, the tlim dumps become class B after G3 is signed.
- The reproduction of arXiv:2512.14649 (repro/scope, repro/ablation, repro/continue): USF256 162 GB, the ablations
  AL0U/AL1U/AL2U/AL0S/AL1S/AL2S (about 0.39 TB), RL1/UL1 (126 GB), RSF256 and its two continuation segments (14 + 77 +
  71 GB, one chain: E-20261124-202134-0b1ce0c was stopped at t = 5.49 and continued by -214913-5956891 from its restart
  file, so both hold dumps of the one run), CL256S/U, RNC256: the only sources of the note's reproduction figures.
  Thinning their 21-41 dumps to the ones the figures read is a possible saving of about half, not done by anyone yet.
- Floor runs FL128h/FL256h (58 GB): read for G2's convergence floor and F1's SR pair (future/round1).

## New disk of batch 56

None queued by this session. The waiting entries are unchanged: q0147, q0148, q0150 (about 10 GB), q0151, q0152-q0154
(about 63 GB, g3 entry-24); none is a chain, all below the 0.3 TB limit for a new chain.

## New disk of batch 52

q0150 E-t128-mech about 10 GB; future/round2 processor runs under 1 GB. Round 1 (q0146-q0149) about 59 GB as
recorded in future/round1/README.md; q0149 was not changed.

**Update of batch 66** (2026-12-02 17:45 UTC, registered reading E-20261202-174514-3078b13: `ionice -c3 nice du` of the
175 run directories made after the batch-52 list, 137.7 GB in all; /data 4.9 TB free, 96 per cent). Largest: the
paired mesh set q0154 (E-20261202-145133-438f4f2, 21.3 GB, still writing at the reading) and q0153
(E-20261202-133728-43736bf, 21.3 GB), q0148 (19.3 GB), q0152 (18.8 GB), q0151 (13.5 GB), q0150 (13.5 GB), q0147 (10.8
GB). Queued: q0169/q0170 (21.5 GB). No chain of this owner exists, so no restart-file thinning applies; the card runs
above write one restart file at the end (output1 dt = 100) or none. Candidates (class B, read and recorded, after G4
decides): q0147, q0148 (round1 entry 4), q0150, q0151 (round2 entry 5) dumps, 57.1 GB; the mesh set stays until q0154
is read (G3 variance steps). **Nothing deleted.**

## Update of batch 70 (2026-12-02 14:55 PST, registered reading E-20261202-225310-cb22b5f)

`ionice -c3 nice du` of the 178 run directories made since 06:00 UTC today: 133 GB in all; /data 4.4 TB free (96 per
cent used). Largest first: q0154 E-20261202-145133-438f4f2 21.3 GB and q0153 E-20261202-133728-43736bf 21.3 GB (192^3
members of the variance set), q0148 E-20261202-081408-4d2e534 19.3 GB, q0152 E-20261202-132526-884d9fe 18.8 GB, q0151
E-20261202-130524-c0e16eb 13.5 GB, q0150 E-20261202-114518-fbd2538 13.5 GB, the fifty seeds E-20261202-145502-9471150
3.0 GB; everything else below 2.4 GB (this session's runs together below 0.4 GB). Classes: q0152-q0154 are the
evidence of G3 step 1 (stage/G3/OPEN.md batch 70): class C (keep) until that statement is reviewed, then class B (the
dumps could go, `g3/mesh/mesh_read.json` holds the numbers). None of today's card runs is a chain: no intermediate
restart files to thin. Nothing deleted.

## Update of batch 75 (2026-12-04 12:20 UTC, lead of E)

q0169 E-20261203-230847-1d537e6 and q0170 E-20261203-075439-80616ef closed: 17.92 GB each (five 16-variable dumps of
2.15 GB and two restart files of 3.24 GB at t = 0 and at the end: the deck's output1 dt = 100 writes both), 35.8 GB
for the pair against the 21.5 GB the queue entry stated (the restart files were not counted). Class C until a second
agent has read the pair (round1 entry 8), then class B for the restart files (the pair needs no continuation). The
session's other runs together below 50 MB. Nothing deleted. Planned for Delta (future/delta/PLAN.md): P1 256 GB, P4
1.69 TB, on Delta's /work/hdd, not here.

## Update of batch 77 (2026-12-05, lead of E)

Entered q0179 E-f1-half256p and q0180 E-f1-half256m (round1 entry 9; deck usr256_pair.athinput, output1 dt = 100):
expected 17.92 GB each as for q0169/q0170 (five dumps 10.7 GB and two restart files 3.24 GB each), 35.8 GB together,
under the 0.15 TB limit of a single entry. The pair q0169/q0170 has now been read by a second agent
(check256/CHECK.md): its two restart files per member (13.0 GB) become class B (the pair needs no continuation); the
dumps stay class C until U1 is read with the half-amplitude members. This session's processor runs together below
60 MB. Nothing deleted.
