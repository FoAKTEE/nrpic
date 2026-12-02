# STATUS of E-stoch-inf

gate:        G0 PASS (2026-11-20), G1 PASS with reservations (2026-11-21), G2 PASS with reservations
             (2026-11-24), G2T (tensor sources of release core-v0.11) PASS with reservations for the first-order
             capability only (2026-12-01, decision 0065, tag stage/E-stoch-inf/G2T-pass-20261201), G3 PASS with
             reservations for a narrowed claim (2026-12-01, decision 0066, tag stage/E-stoch-inf/G3-pass-20261201;
             coord/GATES.md). G4 (paper) ahead: the list of decision 0066 item 4.
headline:    Signed G3 claim (GATE_REVIEW section 3): on 128 mirrored pairs of 128^3 USR boxes the tail shape of the
             delta-N curvature perturbation agrees with one-patch stochastic delta N on all eight pre-registered items
             within three combined s.e.; a null result of stated precision, since reading and reference share the
             end-surface map: what the full evolution adds to the state at N_f is below 13 per cent of the delta-N
             skewness (0.0026 at 3 s.e.). The variance is excluded ((V) failed as written).
last-result: Lead batch 56 (2026-12-01 21:34-22:10 PST):
             - Owed items of 0066 item 3 done: note intro (v), abstract, Sec. tails and summary worded as the review
               words the claim (F1, F2, F7); C9 parameter-space sketch and C15 architecture/timeline drawn with
               paperfig; three ledger rows (F5 two numbers, the review's R2 decomposition). Note run_all R23
               E-20261202-053925-9f05fd2 (all predictions of repro/note entry 39 held), 41 pages, 4.84 MB, pages 1,
               2, 14, 41 read. CHECKLIST C9, C15 PASS, C2 line updated; stage report regenerated (FAIL only: verify stale, rerun owed).
             - Cards: nothing of q0147, q0148, q0150-q0154 has ended (q0147 job 6049 pending); nothing closed or read.
             - Release core-v0.12 not on main: no 256-cell deck written. F7 first runs F7-a, F7-b (processors);
               F12 first M0-M7 (processors) on the v0.12 release, then M8 (0.1 card-h), then the turn at 256^3 with
               dump_vars.
             - DISK.md updated (E-20261202-054412-565bec7: 24 new directories, 0.30 GB; /data 5.9 TB free).
open:        G4 list (0066 item 4): variance steps (mesh limit q0152-q0154; reference at vanishing window; account
             against the common lattice sum) or variance left out; a sharp test of the lattice's own non-Gaussianity;
             more seeds/meshes; second band and reading time; independent one-patch integrator; slicing; compaction
             function. Note F6 (reviewer checks in ledger rows 180-182; estimator named in 162-163). G2T carried
             items: stage/G2T/OPEN.md (0065 item 3 (c), (e) wait for q0150/q0151).
queue:       waiting: q0148 E-f3c-seeds128, q0150 E-t128-mech, q0151 E-fs128-r1, q0152 E-g3-mesh160, q0153
             E-g3-mesh192a, q0154 E-g3-mesh192b; submitted, pending: q0147 E-f1-amp128 (job 6049). All priority 2,
             no chains.
card-hours:  this session 0; G3 about 11.2 of 60 used; tensor q0137 0.11; future work 0.07 used (q0146), about
             4.1 requested in the queue (q0147-q0154).
risks:       RISKS.md R45 (variance), R51 (tensor momentum residual: derivation owed by core, branch
             core/kick-order2), R53 (queue wait), R54 (FS amplitude), R55 (disk), R57 (variance mesh error), R58
             (the signed framing must survive later edits). R56 closed.
