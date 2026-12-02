# G3 of C-sidm: what is still lacking, item by item (batch 56, 2026-12-02)

Scope: `scope/SCOPE_G3.md` (sections 0, 0b, 0c, 5) after the independent review
(`g3/scope_review/SCOPE_REVIEW.md`) and rulings 0048, 0056, 0057, 0059, 0064. Allotment: 80
card-hours toward G3 (decision 0048). Numbers: JOURNAL entries of 2026-12-02 with their run ids;
card-hours from the manifests (`nrpic-run finish`, sacct ElapsedRaw).

## Card-hours

| | Card-hours |
|---|---:|
| used before this session (heat reruns 0.54, step 1a 9.73, q0116 first job, q0117 3.88) | 14.15 |
| closed this session: G3M4-60 (both jobs) 0.94, G3A-60-s2 1.83, G3A-56-s2 2.56 | 5.33 |
| used in all after these closes (`nrpic-run budget`, 06:16Z) | 19.48 |
| reserved: G3M16-56 (q0132, running, segment 7 pending, about 1-2 to go) and G3A-60-s3 (q0135, waiting) | 9.83 |
| **left of 80 after these** | **50.69** |

## Item by item

| Item | State | What is lacking | Card-hours |
|---|---|---|---:|
| F1 (bracket in 3 seeds on A, seed 1 on B) | A, seed 1: 0.56 stable, 0.60 collapses (step 1a). A, seed 2: 0.56 stable to 600 M (no found search in 300, lapse block means -0.013 to +0.023), 0.60 collapses (t_c 232.70 M, horizon 1.0004 at t_H + 100 on lmax 32) (C-20261202-061538-07ab5bb, -061318-0c96000). A, seed 3: 0.60 waiting (q0135), 0.56 not queued (deck ready). B, seed 1: 0.60 collapses (q0117); 0.56 shows a found horizon from 268 M in its running chain's status file (q0132; read at close). If that stands, **F1 fails on mesh B**: the 0.56 member has opposite fates on A and B | the review's choice (scope 5, F1 refuted: "a member in between, more particles or a wider bracket"); my proposal: the stable side on B (0.52 on B, 800 M) before any third seed | 0.52 on B: about 8.6 |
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
- Cannot: a mesh-converged location. M/4 holds 0.60 stable, M/8 collapses 0.60 but not 0.56, M/16
  collapses both 0.60 and (in its running chain) 0.56: the threshold moves down by more than the
  bracket width with each halving of the cell [JUDGEMENT on the 0.56 member until its chain is
  read]. Whether it approaches the binding-energy maximum 0.5404 at finer cells is the open question.
- Step 2 (Kn scan) cannot start: scope section 10 item 5 puts it after the review and F1.

## Total wanted against what is left

Step 1 to finish as scoped: q0135 2-3.5, G3A-56-s3 2.7, 0.52 on B 8.6 (new), F4 12: about 26.
Step 2 as scoped: about 36.7 (sections 4, 6, 8; with Kn 30 for S). Together about 63 against
50.7 left: step 2 does not fit whole; the scope's order of dropping applies (Kn 10 of S,
then the domain leg), and F4 is the first candidate to defer if the review keeps F1 on B.
