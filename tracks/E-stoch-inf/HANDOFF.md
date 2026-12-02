# HANDOFF of E-stoch-inf

State in three lines: Track E (stochastic inflation in NR, S11) has passed G0, G1, G2, G2T (first order only) and G3 (a
narrowed claim; decisions 0065, 0066; coord/GATES.md). Next gate: G4 (paper), not started: stage/G4/PLAN.md. Batch 70
(2026-12-02) closed the seeds verdict, the variance set on three meshes, the draws pairs and the package rebuild.

Run next: cd /data/haiyangw/nrpic/wt/E-stoch-inf && git merge --no-edit main && git status --short &&
harness/bin/nrpic-ctx inbox --show && harness/bin/nrpic-queue list | grep -E "E-stoch"

## What the next lead reads first

1. stage/DRAWS.md (which statements could depend on the ensemble of the draws) and draws/JOURNAL.md entry 2: the one
   open item is the var(zeta) difference of -2.97 +- 1.21 per cent (2.45 s.e.) between ensembles at eight seeds; the
   derivation says zero. 24 more seeds per ensemble (32^3, 9 core-min each, the same list format, inputs/draws32.list
   with seeds 20262008+ and the dn_pairs f-members would need to be made for them too) would halve the error. Also new:
   an isotropic box-mean residual of M from t = 5.25 in both ensembles (posted to core).
2. repro/seeds JOURNAL entries 5-6: the initial slice carries 49-60 per cent of the early USR variance (kicks-off member
   E-20261202-220138-4a0a2fc); prediction refuted. Next test of what makes the slice carry half: the same member with
   slice_window = false and one with noise_sigma halved (35 core-min each; prediction first).
3. stage/G3/OPEN.md update batch 70: (V) with the mesh dependence in numbers (p = 5.54, mesh part 7.7e-4 of the 128^3
   value); steps 2-3 remain.
4. future/sigw_prep JOURNAL entry 7: the large-NG table and decks rebuilt from the package (inputs/largeNG_pkg/,
   inputs/sigw_largeNG_pkg_*.athinput); no 64-cell or card run made (decision 0080 items 3-5).

## Processes and card jobs of this owner (state 2026-12-02 ~15:20 PST)

- No local process of this owner runs after the last commit (all registered runs of batch 70 finished and closed).
- Queue: q0169 E-f1-pair256p, q0170 E-f1-pair256m waiting (priority 2; nothing new entered, decision 0080 items 4-5).
  Read with the even/odd TT shell power against the 128^3 s = 1 member of q0147 (E-20261202-052337-ff9c6f1) at the
  last dump; reader not written (pair256.py from sf_tensor.tt_power on E = (h+ + h-)/2, O = (h+ - h-)/2); predictions
  future/round1 entry 6.

## Next, in order

1. The 256^3 pair when it ends (above).
2. Draws: 24 more seeds per ensemble if the variance deviation is to be settled; the isotropic M residual with core.
3. The slice question of repro/seeds entry 6 (two members, prediction first).
4. (V) steps 2-3 (stage/G3/OPEN.md); G4 minimum set (stage/G4/PLAN.md).
5. A6 of q0150 (P7, even part of dR^NR) not read; E-fs128-r2 after core's slice-energy answer; 128-cell on/off set
   (kick2/dn_pairs/CARDS.md) after q0156 is judged.

## Where things are

- Review: stage/REVIEW-wave3.md part V (batch 70). One-number recompute stage/review_b70.py (E-20261202-222931-afb3a48).
- Note: repro/note/manuscript/main.pdf (45 pages; R27 E-20261202-223638-399c887, compile E-20261202-223819-38f7569);
  repro/note/JOURNAL.md entries 45-46.
- Draws: tracks/E-stoch-inf/draws/ (JOURNAL, inputs, scripts/draws_read.py, draws_extra.py, results, fig).
- Mesh set: g3/JOURNAL.md entries 24-27, g3/mesh/ (json, figure).

## Traps

- Release dumps name the conformal metric gxx..gzz and the curvature Axx..Azz; dump_vars decks hold only the named variables.
- The draws figure panel (d) plots half the variance (plotting slip, recorded in draws entry 2); panels (a)-(c) are right.
- noise_draws must be in the deck on a fresh start (draws/inputs/usr_prod_draws.athinput holds `independent`; pair by
  command line). The dn_pairs f-members are byte-identical to the option's pair members (D1).
- dn_read's diff "da" between ensembles is not meaningful (different realisations); use draws_extra.py's paired a's.
- ledger.py stops when a quoted line moves: do not edit the quoted lines (stage/G3/verifier/VERIFIER.md, stage/G2T/*,
  tensor/check/CHECK.md, kick2/check/CHECK.md 19, 20, 29, 30, 44, kick2/family_check/CHECK.md 29, 197,
  tt2/check/CHECK.md 137, future/f1_kernel/README.md 45, 96, 127, future/round1/JOURNAL.md 91-107,
  future/f4/JOURNAL.md 333, future/f12/JOURNAL.md 89, 131).
- A production entry needs --preregistered <path>#entry-N (also for local production runs).
- Never read the brief whole; line ranges: S11 445-465, track sheet 785-802, gates 674-686, verification suite
  834-860, context protocol 957-1004.
