# G3 of C-sidm: what is still lacking, item by item (batch 60, 2026-12-02)

Scope: `scope/SCOPE_G3.md` (sections 0, 0b, 0c, 5) after the independent review
(`g3/scope_review/SCOPE_REVIEW.md`) and rulings 0048, 0056, 0057, 0059, 0064. Allotment: 80
card-hours toward G3 (decision 0048). Numbers: JOURNAL entries of 2026-12-02 with their run ids;
card-hours from the manifests (`nrpic-run finish`, sacct ElapsedRaw). Batch 60: decision 0069 item 3
(a bracket per mesh; no statistic that depends on the threshold's location until two successive meshes
overlap), scope section 0e.

## Card-hours

| | Card-hours |
|---|---:|
| used before this session (heat reruns 0.54, step 1a 9.73, q0116 first job, q0117 3.88) | 14.15 |
| closed this session: G3M4-60 (both jobs) 0.94, G3A-60-s2 1.83, G3A-56-s2 2.56 | 5.33 |
| used in all after these closes (`nrpic-run budget`, 06:16Z) | 19.48 |
| reserved at batch 56: G3M16-56 (q0132) and G3A-60-s3 (q0135) | 9.83 |
| batch 60: q0132 ended (DONE 800 M; its card-hours enter "used" at its close, about 5.5 by the segment log); G3M16-52 entered (q0155, 10 requested; budget at registration: used 19.48, reserved 13.77) | 10 |
| **left of 80 after these (budget at q0155's dry run)** | **about 36.7** |

## Item by item

| Item | State | What is lacking | Card-hours |
|---|---|---|---:|
| F1 (bracket in 3 seeds on A, seed 1 on B) | **FAILED on mesh B** (batch 60). A, seeds 1 and 2: 0.56 stable, 0.60 collapses. B, seed 1: 0.60 collapses (t_c 179.96 M), 0.56 collapses (t_c 258.89 M, t_H 268.0 M; C-20261201-175551-8a611f0, reader C-20261202-093943-a7d61a7). C: 0.60 stable. Brackets per mesh: C above 0.60, A (0.56, 0.60), B below 0.56: no two successive meshes overlap | 0.52 on B (q0155, waiting, Q52B); then the cause tests of scope 0e (processors first); seed 3 on A (q0135 running; G3A-56-s3 deck ready) | q0155: 10 requested |
| mesh C (M/4) | the 0.60 member does not collapse in 600 M; no trapped sphere at 340 or 600 M (runs C-20261202-054425-1e35f25, -054027-d9e087b) | nothing more: M/4 does not hold this core (as G1 found for King on M/4); mesh C leaves the series | 0 |
| F2 | held (step 1a) | - | 0 |
| F3 | read (0.5404 on the stable side) | - | 0 |
| F4 (monoenergetic 0.70/0.66 on A and B) | not started | deck generator (`python/nrpic/st_cluster.py` tables); four members | 12 |
| H1 | held for every collapse read (G3A-60, G3M16-60, G3A-60-s2) | - | 0 |
| K1 | FAILED as written (0.8857 on the default grid), not reworded | - | 0 |
| K1b | A: deficit -0.0006 at lmax 32. B: 0.036 at lmax 32 at t_H + 101 (OB.7), and the test of this session (FM) puts that deficit in the slice, not in the finder's flow; B's horizon still grows (0.977 at t_H + 151). C: no horizon. **K1b fails as written** (the order C > A > B cannot be read, and B > 0.6 A) | by section 0b: M_irr enters no G3 number; f_0 (rest mass swallowed) carries the scan. A later reading of B (t_H + 300, the in-run lmax 32 of G3M16-56) is reported, not claimed | 0 |
| K2 (legs at Kn = 1: N, collision step, slicing, second seed) | not started (step 2) | waits for the review after F1 | 11.7 |
| K3, K3b, K4 (the Kn scan, U and S at Kn 10, 1, 0.3; Kn 30 for S) | not started (step 2) | waits for the review after F1; collisional cost at N = 1e6 still assumed (N3) | 21 + 3.5 |
| B1 (whole-system budget) | (a), (b) per collisional run; (c) now readable offline by ADM mass in shells (adm_shell.py; B at 290 M within 4e-4 of A) | collisional runs | processors |
| C1b (collision count per member) | step 2 | - | 0 |
| S5 harmonic smoke test | not run | 0.60 on mesh A to 350 M with harmonic slicing | 0.5 |

## What G3 can claim now, and what it cannot

- Can: at N = 1e6 on M/8 the collisionless b = 0.1 threshold lies in (0.56, 0.60) for seeds 1 and 2; the horizon of the collapsed 0.60 member converges in the finder's angular grid to
  the ADM mass of its slice (lmax 32: 1.0006 against 1.0012 in shells).
- Cannot: a mesh-converged location, nor any statistic that depends on it (decision 0069 item 3).
  M/4 holds 0.60 stable, M/8 collapses 0.60 but not 0.56, M/16 collapses both: the threshold moves
  down by at least the bracket width with each halving of the cell [VERIFIED for the fates]. Whether
  it approaches the binding-energy maximum 0.5404 at finer cells is the open question; q0155 (0.52 on
  B) is the first test.
- Step 2 (Kn scan) cannot start: its members are chosen relative to the threshold (scope 0e).

## Total wanted against what is left

Step 1 to finish as scoped: q0135 2-3.5, G3A-56-s3 2.7, 0.52 on B 10 (q0155, entered), F4 12: about 28.
Step 2 as scoped: about 36.7 (sections 4, 6, 8; with Kn 30 for S). Together about 63 against
50.7 left: step 2 does not fit whole; the scope's order of dropping applies (Kn 10 of S,
then the domain leg), and F4 is the first candidate to defer if the review keeps F1 on B.
