# STATUS of F-hills

gate:        G0 signed (2026-11-20). G1 SIGNED 2026-11-28, pass with reservations (decision 0053).
             Toward G2 (allotment 70, decision 0088 item 4): `stage/G2/EVIDENCE.md`, `OPEN.md`, PLAN
             section 12 (batch 78). G2 is NOT complete and not ready for a gate review; it can go to a
             fresh verifier for the items read (OPEN.md section 3 item 9). No gate passed by the lead.
headline:    Both runs of batch 76 are closed and read (batch 78, 2026-12-06):
             - q0177, the 80-M member (F-20261204-133539-46cbefe, 9.20 card-hours): P76-1 = P60-1 AS
               WRITTEN HOLDS in all four clauses. m/24 at 1.2 m against bin_m16 to 80 M: max |dphi|
               4.144 deg (bound 5), max |ds| 0.0822 M (0.15), first minimum dt -0.043 M (2), depth
               -0.082 M (0.15) (reader F-20261206-140219-ac12539, tested by F-20261206-135735-cd775d3).
             - C7 judged on the m/16 family: m/16 admissible for the pair to 80 M; the passage's pair
               pericentre (2.110 M at 76.37 M) and its encounter with M (after 96 M) are not covered by a
               second admissible mesh. FAIL as worded; stated to 80 M (0059 item 3(b)).
             - q0178, the clump alone (F-20261204-135740-5868ebb, 0.73 card-hours): C4 met as a run; C8
               FAILED by the rule fixed first: t_relax 1259 M, 2-sigma 800-2954 M < 16000 M
               (F-20261206-140026-c8fccae); r50 0.877, r90 1.095 of t = 0 at 1600 M; the core oscillation
               of this model on record in docs/TESTLOG.md [BACKGROUND]. No cause named.
failed:      P76-3b (lapse clause: 0.7824-0.8281 against 0.80-0.82), P76-3c (profile), C8 by P76-3d; my
             expectation bands of P76-1 (all four), P76-3d (5e3-1e5 M) and P76-2 (card-hours 9.6-10.5,
             tree 1950-2300: both low). Failed runs: none.
last-result: R78-0 met: b76_pair80.py reproduces the 30-M reading to 0.0 in 169 numbers.
             P76-2 held (12 of 12 segments, tree <= 2134 of 3000, peak 73125 MiB, 14.5 GB on disk).
             P76-3e held (0.73 card-hours, three restart files of 0.97 GB, 3.27 GB; card peak 12.0 GB).
card jobs:   none of this owner in the queue or in Slurm (14:05 UTC). Nothing entered this session: the C8
             rule calls for the 1e5 member only when UNDECIDED; C7 and C8 follow-ups asked of orch.
Delta (0087): pair and passage decks need 57-119 GiB on one card (none fits a 40-GB A100; the 80-M member
             peaked at 73.1 GB); the clump deck fits one (12.0 GB). The mesh ladder stays on this machine.
next:        1. Rulings asked (outbox b78-c7-c8-read): C7 to review as stated to 80 M, or a passage whose
                encounter falls inside the admissible time; C8: the 1e5 member and/or a y_c 0.900 clump
                (each 1-2 card-hours, below 5 GB; prediction first, read docs/TESTLOG.md first, R38).
             2. A fresh verifier for the read items (OPEN.md section 3 item 9 lists what it is given).
             3. No-card items: C10-C13 figures in the note, note v3, STAGE_REPORT, full checksum pass.
readers:     stage/review_wave3/b76_pair80.py, b78_clump.py (new); clump_alone/scripts/read_clump.py;
             b75_pair12.py, b64_pair_close.py, b60_pair_start.py, b56_pair_alone.py, b46_two_res.py
blockers:    the rulings of outbox b78-c7-c8-read (nothing to run without them).
needs:       orch: those rulings. core: the Delta MPI points (outbox b75); from outbox b46 the history row
             at a stop and the polished mass columns.
budget:      G2 70 card-hours: 62.94 used, 0 reserved, 7.06 free (nrpic-run budget 14:05 UTC). This session:
             no card-hour; processors 1 core for minutes (four readings), hashing 17.8 GB at close.
disk:        scratch/F-hills about 2650 GiB (estimate); the two closed runs 14.5 and 3.3 GB; nothing deleted
             (DISK.md batch 78). /data 3047 GiB free at 13:54 UTC.
