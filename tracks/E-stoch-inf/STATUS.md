# STATUS of E-stoch-inf

gate:        G0, G1, G2, G2T (first order), G3 (narrowed claim) signed (coord/GATES.md; decisions 0065, 0066). G4 (paper)
             not started: stage/G4/PLAN.md lists the eight items of decision 0066 item 4 with costs (batch 66).
headline:    Signed G3 claim unchanged. Batch 70: (1) the early USR widths of paper B are not reproduced within sixty
             realisations (decision 0079 item 4, applied to the note); our initial slice carries 49-60 per cent of the
             early variance, so a different slice in paper B is a sufficient candidate (no cause named). (2) Variance
             set on three meshes: p = 5.54, mesh part 7.7e-4 of the 128^3 value; (V) failed as written, no cause.
             (3) Draws: one draw leaves a box-mean momentum-constraint residual (51 s.e.), two draws none; local norm and
             delta-N statistics within 3 s.e.; stage/DRAWS.md. (4) Large-NG table rebuilt from the published package.
last-result: Lead batch 70 (2026-12-02 13:56-15:2x PST, alone; decisions 0078-0080):
             - repro/seeds reviewed (primary row recomputed from 50 dumps, own quantile, equal to 6.7e-16; 0 of 50
               below P1; E-20261202-222931-afb3a48); patches applied; note R26/R27 + compile (45 pages, 0 undefined;
               E-20261202-222958-620db5a, E-20261202-223638-399c887, E-20261202-223819-38f7569); pages 6, 26 read.
             - Kicks-off member (E-20261202-220138-4a0a2fc, 33 core-min): w_off/w_on 0.70-0.78 in the early rows
               (reading E-20261202-223600-c76996d); prediction (0.2) REFUTED by a factor ten in variance share.
             - q0154 closed; mesh read E-20261202-222926-1bb3c8e: P24-1..3 hold on four seeds, entry 26 holds,
               P24-4 reported (mesh part 7.70e-4, remainder 0.74e-3); stage/G3/OPEN.md batch-70 update.
             - Draws (32^3, 8 seeds x 2 signs per ensemble; E-20261202-220215-015ea59, -223858-697c3bf,
               -225200-f7f7997): D1 bytes equal; D3, D4, D6 hold; D2 -2.97 +- 1.21 per cent (2.45 s.e., failed as
               written, not refuted); D5 one norm at N_f 2.85 s.e.; NEW: an isotropic box-mean residual of M from
               t = 5.25 in both ensembles (1e-3 of rms|M|), not the momentum.
             - sigw_prep entry 7: package joins (0.200) and anchor (eps 0.0064, 7 e-folds, V 3.17675e-9): tree-level
               peak 9.970e-4 at 4.2181 k_ref against the package's 9.948e-4 at 4.2181 (+0.22 per cent; held).
cards:       none of this owner in Slurm. q0169 E-f1-pair256p, q0170 E-f1-pair256m waiting (prio 2; decision 0080
             items 4-5: nothing new entered). q0154 (0.69 card-hours, run before this session) closed and read.
open:        256^3 pair read when q0169/q0170 end (round1 entry 6; reader pair256.py not written); what makes our
             slice carry half the early variance (slice_window = false member); 24 more draws seeds; isotropic M
             residual (core); (V) steps 2-3; G4 minimum set.
card-hours:  this session 0. Processor: 12 registered runs, at most 6 cores at a time (about 4.3 core-hours).
