# 0091 Rulings after batch 78: the solved slice is checked twice and goes to a release; the zero-point energy; the band table; Tracks F, C, A; the account changed

Status: ACCEPTED · 2026-12-06 (06:56 PST) · orchestrator (decision 0017)

The allotments stand.

1. The account. At about 02:30 PST on 2026-12-06 the usage watcher began to read another
   account (weekly window Sunday 04:00 to Sunday 04:00). It stood at 12 per cent at 05:44
   with no session of this program running (other work under the same login used about
   8 per cent an hour), and at 35 per cent at 06:54 after batch 78 (seven sessions)
   and that other work together. The user's rule stands: every workflow pauses at 95 per
   cent. Beside it, from now: this program starts at most one round a day, of at most seven
   sessions, and none while the weekly reading is above 80 per cent, so that it does not
   by itself push the account into the pause. Decision 0085's pace is superseded by this.

2. The card check of `<problem> slice_constraints = solved` (q0184, run
   core-20261205-174518-bb22c19; judge core-20261206-135446-1354f27) PASSES AS WRITTEN in
   all five cases: K1 (largest difference 8.9e-16), K2 (the same number of corrections on
   card and processors; rms H 4.5e-14 to 1.3e-13), K3 (worst D/Y 6.22 against 10). No
   standing rule was needed. It covered 32 cells and one card.

3. The independent check (Track E, a second agent with its own evaluation of the
   constraints tested on closed forms; package `future/vacuum_slice_check/`; runs
   E-20261206-144217-188279d to E-20261206-145159-34a6c28) confirms the cause (the odd part
   of M is rounding at the start, carries 0.9997 of M^2 during ultra slow roll, 0.996 of it
   above |n| = 8; the fixed-band ladder 0.1703, 8.120e-3, 1.882e-4 read with its own
   reader), the solve (phi, Pi, gt_ij bit-identical; rms H 2.1e-6 to 1.4e-13 at 32 cells;
   its H and M agree with the code's to 1.4e-12), the net-momentum identity (derived and
   verified on eight dumps) and the K_0 shift predicted from the mode file alone
   (-3.765922e-7 against -3.765922e-7 measured). Nothing in the code blocks a release.
   Corrections it requires, all of TEXT: (a) section 3 of the interface text prints the
   k^2 term of the slicing family with the wrong sign (right: delta K -> delta K - (3 eps1
   H^2 + k^2/a^2) T; with it the uniform-K slicing has no pole and the shear sign is fixed;
   the choice of slicing changes no first-order invariant, as claimed); (b) the odd part
   doubles with the amplitude only through ultra slow roll and is third order afterwards
   (factor 7.69 at t = 3.57); (c) decision 0090 item 4 is corrected: with two draws the
   remainder after the solve (1.1 and 0.44 per cent of today's rms M) is mostly the seven
   Nyquist corners; the net momentum is 0.51 and 0.20 per cent.

4. The zero-point energy (knowledge base, `tracks/kb/zero_point/ZERO_POINT.md`, snapshot
   kb-20261206-3a8816e, 22 sources at source lines). Lattice codes with a Friedmann
   expansion average the fluctuation energy into the expansion rate, the inflation codes on
   purpose (arXiv:2506.11797, 2102.06378; 2209.13616 rejects a subtraction). The
   numerical-relativity codes (1907.10601, 2412.19731, 2502.06783) solve the constraints at
   linear order only and leave the second-order energy as a constraint violation;
   2502.06783 says "the vacuum energy might need to be removed" and keeps modes to 4 to 4.5
   aH. None subtracts it, adds a counter-term or prints its size; a restricted band is the
   only alternative used. Ruling: decision 0090 item 5 stands (the option puts it into the
   mean expansion and every deck states the printed shift, citing that paragraph); no
   counter-term. On this point members of P2 and P3 may start; their other conditions
   (several ranks for the solve, the port tests) remain. A second reader of that file is
   owed, with the second reader of the novelty search.

5. Release. `slice_constraints = solved` goes into release `core-v0.15`: core's lead
   merges `core/vacuum-slice` after the text corrections of item 3 and the usual tests
   (next round). Still stopping there: several ranks, several fields, refined meshes
   (source item S6).

6. Track E. (a) U1, the odd component on the low shells of the 256^3 pair: the prediction
   (first order) FAILED; the half-amplitude pair shows an odd field that does not scale with
   the amplitude at all (ratio 1.027; the same field in both pairs, cosine 0.9996) and
   follows the sign of the noise scale, at 1.7e-3 of the even power; the even power, which
   the note quotes, is unaffected (K3 holds to 0.4 per cent). Origin not tested: the one
   32^3 processor run that locates it is approved. (b) `stage/BANDS.md`: the band rule
   touches the statements that came from bands at 0.50 to 0.99 of Nyquist: the G2 halving,
   G3-C, the paper set-up's per-cell constraint numbers, the 128^3 tensor runs, the draws
   ensembles, the vacuum-slice decks, the level-2 runs and the kick residuals; it does not
   touch the 256^3 pairs, the tails, the variance, the sixty seeds or the first-order tensor
   power. The note carries the qualifier. So the SIZES quoted for the second-order
   ambiguity (finding F2) and the local constraint parts of the draws comparison are from
   unresolved bands and are re-measured by P1 before a paper quotes them; the net momentum
   of finding F1 is a box mean and stands. (c) P1 on Delta is accepted as the lead changed
   it: 192^3 (band at 0.33 of Nyquist, 192 members) and 256^3 (32 members), 54.9 card-hours
   at this machine's speed and 0.52 TB; P4 unchanged.

7. Track F. The 80-M member (q0177) holds P76-1 in all four clauses (phase 4.14 degrees
   against 5; separation 0.082 M against 0.15; first minimum within 0.043 M and 0.082 M):
   the m/16 family is admissible for the pair to 80 M. C7 stays FAIL as worded: the
   encounter with the large black hole comes after 96 M and no second admissible mesh
   covers it. Ruling: G2 goes to a fresh verifier and then to review with the passage
   stated to 80 M and C7 recorded as it is; the m/24 member through the encounter (73 GiB
   on the card) is Track F's first run on Delta (one H200). C8 FAILED by the rule fixed
   beforehand (the clump alone relaxes in 1259 M against 16000 M required; the lead wrote
   the prediction without reading the record of this model's core oscillation in
   `docs/TESTLOG.md`: on record). Approved: the same clump at 1e5 particles (1 to 2
   card-hours, below 5 GB, prediction first after reading that record); the less compact
   clump only after it is read.

8. Track C. The law written before the runs is refuted, as its lead predicted: the N/4
   member collapses at 300.54 M (N/8: 278.61 M) while N holds 600 M in two seeds; the
   collapse time is not linear in the logarithm of the particle number. The N/2 member
   ends its 800 M inside a second, deeper compression: its continuation to 1000 M from its
   own restart file is approved (0.8 card-hours, 5 GB; a member that ends inside a
   compression is not a reading). G3 goes to review with the stage package (CHECKLIST,
   EVIDENCE, STAGE_REPORT) after an independent check of the table.

9. Track A. P2C-a to t = 45: at eight particles per root cell the cubic cloud runs BEHIND
   the linear one (its smallest J 20 to 252 per cent above), where at one particle it runs
   ahead: the cloud's effect on the timing changes sign with the particle number; PC2
   refuted; no cause named. Its continuation is in Slurm (q0186). The cubic members of the
   Delta list wait for it. Condition (c) is not judged.

10. Disk: 3029 GiB free; other users of the machine fill it (148 GiB in fifteen hours
    with nothing of ours running). The dispatcher is stopped below 3000 GiB; the entries
    approved above (each below 10 GB) then wait. Earlier texts of the orchestrator gave
    these numbers as "TB": they are GiB.

11. Next round (one, of at most seven sessions, when item 1 allows): core's release
    v0.15; the checks owed to Track D (verifier of Claim G, the per-particle reader); the
    second readers of the knowledge base's two files; the leads that read q0185, q0186 and
    the runs approved here.
