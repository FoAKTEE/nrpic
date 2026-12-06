# Lead's review of the wave-3 packages of E-stoch-inf (batch 2a)

Lead of batch 2a (Opus), 2026-11-21 (UTC). Packages reviewed: the two that finished in
batch 1 of 2026-11-20, `g1verify` (fresh-context verifier of the G1 material) and `ladder`
(wave-3 items (a)-(d) of the slow-roll ladder). Method, as in `REVIEW-wave2.md`: from the
artefacts, not from the helpers' conclusions. (1) Every final analysis step of both packages
was rerun unchanged from its registered inputs and every JSON leaf compared with the
registered output and with the copy committed in the package; (2) the new ladder results were
recomputed with the lead's own code on the raw dumps (own reader, own R^NR extraction, LSODA
references, amplitudes from core's twin `mode_alpha`; nothing of `ladder/` or `g1verify/`
imported); (3) the release core-v0.4, merged since the packages ran, was tested against the
scouting executable on processors (risk R1); (4) every figure of both packages was looked at;
(5) every helper outcome was compared with the prediction its helper wrote before the run.
The lead's predictions LR, LW1-LW6, LR1 were committed before the runs (owner `JOURNAL.md`,
entry 2026-11-21T06:35Z; commits 7957a3d6, 3334d7c7).

Not reviewed (not finished; cut by the usage limit at 14:35 PST on 2026-11-20 and not resumed
in batch 1): `note`, `a4res`, `usr`, `window`. Their uncommitted files are left as they are
(`HANDOFF.md` lists them and what remains). Two card jobs of `usr` and `window` ran to the end
while their sessions were gone (Slurm 4742, run E-20261120-222621-ba66218, 9.4 min; Slurm 4740,
run E-20261120-222424-0eb754b, 23.0 min); their manifests still read "submitted", no analysis
exists; they belong to those packages.

## 1. Helper predictions against outcomes (read from the journals, checked against the outputs)

### g1verify (`g1verify/JOURNAL.md` entries 0-7)

Predictions were committed before each step (commits fb6f0904 for V4-V7, earlier entries for
C0 and V1-V3). Outcomes recorded by the helper, which I checked against its result files:
- Confirmed as predicted: C0 (reader bit for bit against core's on 22 variables; Philox on
  7160 keys; alpha to 5e-16), V2, V3, V6 (orders 3.93-4.10), V7 (zero differing words).
- Failed predictions on record (helper's own): the e-fold error 1e-8 at N <= 64 (measured
  5.5e-6 at 32, 3.3e-7 at 64: the RK4 error of chi, order 4.06); the k^4 shape of the floor
  spectrum (flat late in the run). Three runs failed on its own script bugs and stay on record
  (E-20261121-030415-22d518b, -031936-16d6ae5; -030412-42dd156 superseded).
- Checked: `VERIFIER.md` was committed (db88f631) before the comparison section (c43e050c),
  as the helper states; the comparison does not change a verdict.

### ladder (`ladder/JOURNAL.md` entries 12-22)

Predictions of entries 12-15, 18 and 20 were committed before the runs they concern (entry
times and the run registration times agree: entry 13 22:35Z before card job 4757 submitted
02:56Z; entry 15 22:36Z before job 4762; entry 20 03:49Z before E-20261121-034950-06f01f9 at
03:49:50Z). Outcomes:
- Confirmed: (a) every verdict unchanged under time-matched pairing, rows bit-identical
  otherwise, sequential reader = memory-map reader; (b) PB1 (A6 at 64^3, orders 3.82-4.03),
  PB4 (late odd part independent of the Courant factor to 1e-3; H0 1.67-1.74e-13, order
  4.05); (c) PL1's stated refutation criterion (even factor 3.999994-4.0000001), PL2's projector
  term (1.309e-7 against the reference 1.293e-7), PL3 (control 4.4e5 x); step test while the kick
  acts (A/B 15.5-19.5); (d) PD1, PD3, PD4, PD5, cost.
- Failed predictions on record (eight): "every reported maximum unchanged" in (a) (the P256
  maxima sat at the dropped dump: odd/even 384.8 -> 25.1); PB2 (largest R^NR time error 6.14e-4
  against 1e-4 to 6e-4, marginal); PB3(i) (low-shell D_n changes 19.5 percent, not below 10);
  PB3(ii) second half (odd part at the smallest Courant factor largest: a rounding floor growing
  with the number of steps); PL1 sub-claim (first-order part of H up to 2.2e-2 of the even part,
  not below 1e-2); PL2 stencil part (a common first-order M of 5.94e-7 of [M], predicted below
  1e-9, falling instead of growing); PL4 as written (cancellation quantities differ by up to
  2.3e-4 between card and processors); the step/mesh prediction for t >= 0.3 (a spatial part
  takes over at 32^3); PD2 as written (A2 maximum 2.12e-4 set by a mode with |alpha| = 6.5e-4
  of the rms, not by |n| = 32).
- One run failed on a script bug and was rerun (E-20261121-034609-f573ddc -> -034645-02a463e).
- The explanations given after the data are labelled [JUDGEMENT] in the journal (PB2 radians
  argument, PB3(ii) rounding, PD2 small-alpha modes); PD2's was then tested by the outlier
  check E-20261121-045236-755a956 (amplitude of the mode 6.5e-4 of the rms; the maximum over
  modes with |alpha| above half the rms is 1.208e-4 in both seeds).

## 2. The verifier's findings and what the track does about each

The verifier confirmed V1-V7 (A1, A2, A3, the convergence of the constraints in the sense of
the track sheet, A5, A6 for the first-order solution, A7) and found the strict A4 FAILED
(A4' passes with clause (d) read on the maxima). It marked nothing of the track's verdicts
WRONG; it listed nine numerical disagreements above 10 percent and eleven weak points.

| # | Finding | Track's response |
|---|---|---|
| D1 | P256 odd/even of H "385" (stage STATUS, `results/final/`) is a time-mismatched pairing; 25 when matched | corrected in `stage/G1/STATUS.md` (25 at N = 3.93, `results/final2/`); the lead recomputed both numbers with own code (section 3, LW2) |
| D2 | halving factors 16.0, 9.0 (and 3.86, 1.93-1.97) at the last listed dump: same mismatch | corrected: time-matched 3.986-4.000 and 1.9989-2.0000 (verifier) |
| D3 | A3 ratio 4.57e-6 (track) against 2.72e-6 (verifier) on L32p | immaterial against 1 percent; STATUS quotes the range 2.4e-6 to 4.6e-6 (choice of the dump taken as N_k + 4) |
| D4 | STATUS's A1 maxima 1.1e-12 (phi), 2.0e-12 (K) understated | corrected to 2.0e-12 (phi, P256), 8.6e-12 (Pi), 3.6e-12 (K, L32p) |
| D5 | record max <|M|/[M]> at 256^3: window choice | STATUS quotes the whole record (4.0e-4) and the window to t = 4.6 (3.25e-4) |
| D6 | record max <|H|/[H]> at 128^3 4.43e-11 (final) | `final2` (constraint record, every cycle): 5.04e-11; STATUS uses it |
| D7 | negative-control separation "4e4-1.5e5" is the best case | STATUS states the record-ratio maximum and the odd-part minimum 89-179 at the end of the entry (ratio of maxima 1709-1874) |
| D8 | "second-order part independent of N within 2.2 percent" holds for 64 <-> 128 only | STATUS: 2.2 percent (64/128 raw), 0.8 percent (128/256 after each run's floor is removed) |
| D9 | card against processor normalisation (2.2e-15 against 4e-16) | information; A14 is not an A7 criterion; no change |
| W1 | one realisation | a second seed now exists (ladder (d)); the lead checked it with own code (LW1) |
| W2 | scouting executable; card build of the G1 executable not checked for layout | release core-v0.4 contains scalar-2: R1 tested on processors at 32^3 this session (section 3, LR1); the card rerun of P256 on the release (0.5 card-hours) is the next card job |
| W3 | P256's constraint split stops at t = 4.0 (P256m ends at 4.5) | open, not needed for G1 (the track criterion rests on the L set-up); a P256m to t = 8.5 (0.5 card-hours) closes it at G2 (`OPEN.md`) |
| W4 | no halved pair at 256^3 or in the L set-up above 32^3 | open; package `a4res` (in progress) and a halved pair at 128^3 in the L set-up for G2 (`OPEN.md`) |
| W5 | the floor is a definition chosen after the data | part of the request to orch (floor = the part not scaling with s, named in the ruling) |
| W6 | A4'(d) passes only on maxima | part of the request to orch (time qualifier) |
| W7 | absolute constraint levels 40-100 x below P1's statements; ratio matches | [TO VERIFY], open for the track: compare the definition of [H] and of the box statistic in P1 (PRD_v2.tex 530-541) with core's record (`OPEN.md`, `RISKS.md` R18) |
| W8 | the order of the whole odd part beyond 64 is not measurable (floor) | accepted; the in-band order 5.8-5.96 is reported as such |
| W9 | the R^NR floor ~2e-6 at L64-L256 attributed to the second-order part by judgement | open: a mirrored pair with `dump_metric = true` on both runs at 64^3 separates it (cheap; `OPEN.md`) |
| W10 | V6 only at N = 32 | ladder (b) adds A6 at 64^3 (orders 3.82-4.03); the lead recomputed it (LW4) |
| W11 | shared mode files | excluded to 6e-13 (n64) and 1.6e-6 (n256-n4096); accepted |

The verifier's three requests: the corrections to `stage/G1/STATUS.md` are made; `VERIFIER.md`
is copied to `stage/G1/VERIFIER.md`; the ruling request goes to orch
(`outbox/..__to-orch__a4-ruling-with-verifier.md`); the information to core goes with the
lead's R1 result (`outbox/..__to-core__...`). The ladder's requests 6 (quote 25, not 385) and
7 (L5 wording) are done: `stage/G1/STATUS.md`, `codebase/DESIGN_REVIEW.md` section 8.1 row L5
and the L5 paragraph of section 4.

## 3. The lead's runs (predictions LR, LW1-LW6, LR1 committed before the runs)

| Run | What | Outcome |
|---|---|---|
| E-20261121-063551-7957a3d | LR: the final analysis steps of g1verify (`v123.py`, `v45.py`, `v45_addendum.py`, `v6.py`, `v7.py`, `v7_g1exe.py`) and of the ladder (`verdicts.py` + `make_figures.py` for final2, `a6_analysis.py`, `l5_analysis.py`, `l5_scaling.py`, `ladder_analysis.py extract/judge` + `seed2_compare.py` reading the 50 GB of P256s2 dumps) rerun unchanged from their registered inputs (`scripts/rerun_all.sh`); every JSON leaf compared with the registered output and with the committed copy (`scripts/compare_json.py`) | CONFIRMED: 38136 numeric leaves in twelve files, all bit-identical to the registered outputs; every committed copy equals its run's output; the only differing leaf is a path string (npz location in `P256s2_judge.json`). `review3/fig/fig_rerun.png`, `review3/results/rerun_compare.json` |
| E-20261121-063758-d643396 | first attempt of LW1-LW6 | FAILED (my bug: the replaced deck reader called itself), on record |
| E-20261121-063816-64ac0dc | LW1-LW6 with my own code (`scripts/lead3_check.py` on top of `G1/scripts/lead_check.py`: own reader, own R^NR, LSODA background and MS, alpha from core's `mode_alpha`, run parameters from the command line the code logged) | see below; `review3/fig/fig_lead3.png`, `review3/results/lead3_check.json` |
| E-20261121-064707-77ec326 | LR1: L32p and L32m (`ladder/inputs/proc32.list`) on the release core-v0.4 processor build `.work/build_cpu_v04` against the same rungs of E-20261115-172636-ce98836 (core/scalar-2), word by word (`scripts/r1_run.sh`, `r1_compare.py`) | CONFIRMED: 18 dumps per rung, 18.9 million 64-bit words, 0 differing; times and cycles bit-equal; both records identical in all 175 rows. `review3/fig/fig_r1.png`, `review3/results/r1_compare.json` |

LW1-LW6 against the helpers' numbers:
- LW1, second seed of P256 (ladder item d): A2 2.121e-4 over |n| <= 32 (ladder 2.12e-4), 4.494e-3
  over all modes (4.494e-3); A3 3.80e-6 (ladder 4.4e-6; the dump taken as N_k + 4 differs, as
  between ladder and verifier on seed 1), drift 1.380e-4 per e-fold (1.380e-4); A1 2.16e-12,
  6.31e-12, 2.15e-12 (2.0e-12, 6.3e-12, 2.0e-12); seed 20261120 confirmed from the logged
  command line. CONFIRMED.
- LW2, the "385": time-matched maximum 25.15 at t = 4.0 (ladder final2 25.1, verifier 25); the
  index-paired last dump stands at t = 4.50377 against 4.50000 and gives 384.8. CONFIRMED: the
  number of waves 2-2b came from the pairing, as the verifier and the ladder say.
- LW3, records: P256 5.105e-11 / 3.994e-4, P256s2 5.112e-11 / 3.999e-4. CONFIRMED.
- LW4, A6 at 64^3 (ladder item b): <chi> 4.03; late odd part of H independent of the Courant
  factor to 4.7e-4 and less from N = 2.42; orders of phi and chi 3.84-4.04 at t >= 0.98.
  My max-norm order of K is 3.52 at t = 0.98 and 3.47 at t = 0.49 (ladder, rms norm: 3.82-4.01):
  my prediction (3.8-4.2) fails there; A6 (3.5-4.5) holds from t = 0.98 on in both norms.
  CONFIRMED for A6 with this reservation.
- LW5, L5 (ladder item c): even factor 3.9999936-4.0000001; first-order M after one step
  5.943e-7 (stencil), 6.083e-7 (continuum); continuum minus stencil 1.3091e-7 against the
  reference 1.293e-7. CONFIRMED, digit for digit with the ladder.
- LW6, step test: A/B 15.5-19.5 for t <= 0.25. CONFIRMED.
- LR1, risk R1 on processors: the release reproduces the scouting executable bit for bit at
  32^3 (above). The card build of the release is not yet compared (P256 rerun, 0.5 card-hours,
  HANDOFF).

## 4. Per package: confirmed, not confirmed, wrong

**g1verify.** Confirmed: every number of `VERIFIER.md` that comes from its registered analyses
(rerun bit for bit, 8414 numeric leaves in six files); its central claims recomputed by the lead's
own code where they overlap (the 385/25 explanation, LW2; the record maxima of P256, LW3;
A1-A3 on L32p-L128p by the wave-2b lead check, which agrees with its V1-V3 to the printed
digits); its figures fig_v1-fig_v7 show what the text says; its process (verdicts committed
before it read the track's numbers, db88f631 before c43e050c). Not confirmed by me: its 256^3
R^NR passes (pass 1, 31 min, 45 GB) and the constraint pass (12 min, 60 GB) were not rerun; I
reran everything downstream of them, and `nrpic-run verify` passes on their outputs
(E-20261120-223154-d42de1a, E-20261121-025750-d1b6139, -030657-c1afe38) and on the V7c run
(-031049-27cdc06), i.e. the files I reran from are the files it wrote. Wrong: nothing found. Its own reservations stand (weak points W1-W11, section 2).

**ladder.** Confirmed: items (a)-(d) by bit-identical reruns of every analysis (29722 numeric leaves
in six files) and by my own code on the raw dumps (LW1-LW6); the eight failed predictions are on
record as the journal says; predictions were committed before the runs (checked by git
ancestry: entries 12-15 before runs 684821a, 02526ff, fe18c5f; entry 20 before 06f01f9). Not
confirmed: R1 on cards (no merged card executable was compared; now possible with the
release). Wrong: nothing in the wave-3 results; the wave-2b number "odd/even 385 at N = 256"
that the stage package quoted was wrong and is corrected (D1).

**Defects fixed by the lead:** `stage/G1/STATUS.md` (D1-D8), `codebase/DESIGN_REVIEW.md` 8.1
row L5 and the L5 remark of section 4 (ladder request 7). **Larger items listed, not fixed:**
`OPEN.md` items 2-4 (note products; P256 on the release card build; P256m to t = 8.5, halved
pair at 128^3/256^3, R^NR floor separation, absolute constraint levels).

## 5. Stage packages after this review

- G0: signed PASS on 2026-11-20 (`coord/GATES.md`, tag `stage/E-stoch-inf/G0-pass-20261120`);
  every item was present then; not touched in this session.
- G1: `nrpic-stage collect`, `verify --no-checksums`, `report` rerun on 5aa8bcd4/478299f9.
  The verifier's report is in (C16 PASS). Not met: C6 (A4' ruling) and the note products C8,
  C9, C13, C14, C15. Verify fails only on `clean` and `runs`, both from the cut packages (not
  G1 material). Not complete for the independent gate review of decision 0016 item 4.

---

# Part B. Batch 3 (lead of batch 3, 2026-11-21): packages `note` and `usr` of batch 2b

Lead of batch 3 (Opus), 2026-11-21 12:58Z onward. Packages reviewed: `note` (the G1 products
C8, C9, C13-C15 of the working note) and `usr` (the ultra-slow-roll case on the cards, G2
material), both finished in batch 2b. Not reviewed: `a4res`, which a helper session of this
batch is working on in this worktree at the same time (it committed its scripts and
submitted card job 4798, run E-20261121-131000-b23055b, pending at 13:30Z); and `window`
(card job 4740 finished on 2026-11-20; its manifest was closed by the lead with `nrpic-run
finish`, 721 files checksummed; nothing else touched, no analysis yet). Method as in Part A: (1) every analysis of both
packages rerun unchanged from its registered outputs and every JSON leaf, PNG and table
compared (run E-20261121-130021-0140e4e, `review3/scripts/rerun4.sh`, `note_compare.py`,
`compare_json.py`); (2) own code on the raw dumps for the central usr numbers (run
E-20261121-130236-e39e143, `review3/scripts/lead4_check.py`: the verifier's reader
`g1verify/scripts/nrsf.py`, numpy FFT, nothing of `usr/scripts/` imported); (3) every figure
looked at (13 of `usr/fig/`, the 7 new or redrawn of `note/figures/`, the lead's
`fig_lead4.png`); (4) every helper outcome compared with the prediction written before its
run, with git ancestry; (5) the note's G1 ledger compared row by row with the independent
values of the verifier and of the leads' own-code runs (B4). The lead's predictions LR4,
LU1-LU3 were committed before the runs (owner `JOURNAL.md`, entry 2026-11-21T12:58Z; commit
0140e4ef).

## B1. Helper predictions against outcomes (journals, checked against the outputs)

### note (`note/JOURNAL.md`, predictions N4-N12)

Ancestry: N4-N8 were committed with the wave-3 set-up (e2f926e3, 2026-11-20); N9-N10 are in
1849987a (before run E-20261121-075717-1849987), N11 in 7fbe919a (before -080526-7fbe919), N12
in 6112292a (before -080840-6112292). Outcomes: N4 held (drafted unregistered, then reproduced by
the registered runs); N5/N9 held (every input passes its checksum); N6/N9 held (every figure
repeats with pixel rms 0); N7 held (94-102 s against 10 min); **N8 FAILED in part** (the ladder
README's A1 maxima, claims g22, g23); N10, N11, N12 held. Cosmetic defect: the journal heading
"08:20 UTC" of the outcome of run -075717 is out of order (that outcome is already in commit
7fbe919a of 08:05Z); it does not affect the order of prediction and run.

### usr (`usr/JOURNAL.md`, entries 9-15)

Ancestry: entry 9.3 is in ba66218 (14:26 PST), before job 4742 started (14:36:46 PST, sacct).
**Entry 10 (the amended bar of U-A4 for H, 3e-13 instead of 1e-12 of <[H]>) was first committed
in 7f764776 at 23:50 PST, after job 4742 had run**; its pre-registration rests on its own time
stamp (22:35Z) and on the batch-2a HANDOFF's description of the then-uncommitted file. It
rescues no verdict: with the original bar the even part of H at s = 1/2 (at most 3.4e-13 of
<[H]>) is judged at no dump; with the amended bar it is judged at one dump and fails (3.82).
Entries 12.1, 13, 14.1, 14.3 are each in the commit of the run they predict or earlier (a0cc3eb2;
1f579fe3 before job 4783 at 01:40 PST; 19571c7f; 2f068acc). Entry 12.1 is labelled post hoc by
its author.

| Prediction | Outcome (checked) | Verdict |
|---|---|---|
| 9.3 G1a: U-A0/U-A1 on 64^3, 128^3 | abs dN 4.2e-7, 2.6e-8; <Pi> 2.50e-5, 1.33e-6 | held |
| 9.3 G1b: lockstep 2.6e-5, 1.6e-6 +- 30 % | 3.57e-5, 2.25e-6 | **FAILED** (1.4 x; cause tested in 14.2: RK4 phase error) |
| 9.3 G1c, G1d, G1e: odd-part per-mode error, even/odd 2.19e-5, U-A3 | as predicted (1.14e-4, 2.12e-6; 2.187e-5, half at s = 1/2; 4.8e-5, 2.5e-6) | held |
| 9.3 G1f: record of H 6.2e-9, 3.6e-10 | 6.24e-9, 3.75e-10 | held |
| 9.3 G1f: record <abs M/[M]> at most 1e-3 | 1.07e-2, 2.47e-2, 4.3e-2 (late) | **FAILED** |
| 9.3 G1f / U-A4 (a), (b): halving 4.00 and 2.00 +- 0.05 above the bars | H even 3.82 at its one judged dump; M even 3 of 20 within; M odd 0 of 20 | **FAILED** as pre-registered |
| 9.3 G1f: odd part of M during USR at 128^3 lower by 16-90 | per dump 37-60 to cN 4.05; max over the window 4.6e-4 | **FAILED** as written (window max), held per dump |
| 9.3 U-A4 (c), (d) | orders 5.15-5.90 where above the floor; strict A4 at 128^3 holds for M (0.079), H not judged | held where judged |
| 9.3 G1g: cost | 0.157 card-hours | held |
| 12.1 F1 (post hoc): floor-corrected even factor 4.00 +- 0.10 | 3.987-4.001 (H and M, ten dumps each) | held (not blind) |
| 12.1 F2 | 8/20 and 10/20 within 15 % | **FAILED** |
| 9.3 U1, U4, U5, U6, U7, U8 (U256) | all inside their ranges (abs dN 1.6e-9; <Pi> 4.17e-5; U-A3 0.9923-1.0016; U-A5 5.9e-4/6.7e-3; rms 0.89452, skew 0.0024, max 4.568; records; 1.298 s per step, 0.617 card-hours, 19.6 GB) | held |
| 9.3 U2: lockstep within 1e-6 | 2.55e-3 | **FAILED** (by 2500; the RK4 phase error k^5 dt^4/600) |
| 9.3 U3: U-A2 as written on the single U256 | max 5.9e-2 on 10 of 68532 modes | **FAILED** (small-alpha clause held: all ten have rank below 7e-4) |
| 9.3 U3 refutation clause (shell-normalised < 0.02 at every dump) | 6e4 ... 8.7e-2 at the first four dumps | **FAILED** as written (normalisation by a reference the window has not switched on) |
| 13: late M of U256m odd > even, even/odd in [0.05, 0.7] | 0.15-0.44 to cN 8.0, then 0.81-1.00 | **FAILED** from cN 8.5 |
| 14.1 L1-L3, 14.3 (four clauses), 9.3 U256m (three clauses) | as predicted | held |

## B2. The lead's runs (predictions LR4, LU1-LU3, committed in 0140e4ef before the runs)

- **LR4 CONFIRMED in (a), (b), (d) and for the committed copies; REFUTED in (c) by 13 leaves**
  (run E-20261121-130021-0140e4e, 3 cores, 30 min; comparison `review3/results/batch3/
  rerun4_compare.json`, `note_compare.json`; figure `review3/fig/fig_rerun4.png`, looked at;
  its title still names the batch-2a packages, a label of the shared comparer). (a) group 1:
  0 of 4220 numeric leaves differ (the current script writes 386 more leaves than the
  registered run, added by later commits of the package); floor split 0 of 241 (one string,
  the source path); quick records 0 of 294. (b) pair U256/U256m: 0 of 12289; and the single-run
  section U256 equals the summary of E-20261121-084815-63462b8 in all 4279 shared leaves. (d)
  note: all 12 PNGs byte-identical to the committed and to the registered ones (pixel rms 0),
  all six tables byte-identical. Every committed copy in `usr/results/runs/` equals its run's
  output. (c) lockstep: 13 of 56 leaves differ, all from the code-time reference of the 3414
  shells at 256^3: lowest-shell error 9.3072e-8 against 9.2992e-8 (8.6e-4 relative, 8e-11
  absolute), top shell 5e-9 relative, the ratios of L1 by at most 6.5e-7 and of L3 and the
  odd-part ratios by at most 8e-9; the 64^3 and 128^3 entries are bit-equal. Reading
  [JUDGEMENT, not tested by a run that could fail]: my rerun exported OPENBLAS_NUM_THREADS=3
  where the registered run left it unset, so the reference ODE integration ran with another
  BLAS thread count and differs at its tolerance. No verdict changes (L1 0.9734-1.0235 within
  the factor 2; L3 and 14.3 unchanged to 8 digits). The lowest-shell number 9.3e-8 is
  therefore known to about 1e-10 absolute.

- **LU1 CONFIRMED** (own code, phi part of R^NR only): at N_f, rms 0.8945204 (U256) and
  0.8945199 (U256m) against the helper's 0.8945204, 0.8945199; skewness 0.0023740 and 0.0006108
  (helper 0.0023740, 0.0006108); max abs R 4.5678 and 4.5567 (4.5678, 4.5567); even/odd of the
  mode coefficients 2.533496e-4 over the 68532 modes 0 < |n|^2 <= 1024 (helper 2.533497e-4) and
  2.8766e-4 over the 548958 modes |n|^2 <= 4096 (helper 2.88e-4). The agreement to six or seven
  digits without the chi and anisotropic parts confirms that R^NR is carried by delta phi in
  USR (the helper's parts 6.1e-6, 1.6e-6). The even part relative to the odd one is not flat
  in k (`fig_lead4.png` (a): 3.7e-4 at |n| <= 3, 2.4e-4 at |n| ~ 15, 3.1e-4 at the top shells).
- **LU2 CONFIRMED against the file, my written prediction FAILED for dump 4**: at dumps 4, 6, 8
  (cN 2.06, 3.06, 4.05) all 18 numbers (raw even, raw odd and floor-corrected even factors of H
  and M) equal `floor_split` E-20261121-080134-a0cc3eb to relative difference 0 (same
  definitions, independent code). The values I wrote for dump 4 were copied from the dump at
  cN 1.55 (index 3), a transcription error of mine, on record.
- **LU3 CONFIRMED in part, FAILED in part**: record maximum of <abs M/[M]> 2.5193e-2 (U256, at
  cN 6.64) and 2.5195e-2 (U256m); value at N_f 2.1269e-3 and 2.1283e-3: the final values differ
  in the fourth digit (7e-4 relative). Reading [JUDGEMENT]: the record of abs M is not even in
  s once the even part of M is as large as the odd part, which entry 15 measured from cN 8.5
  on; the helper's "records equal to 4 digits" holds for the maxima, not for the late values.
  Card time from sacct: jobs 4742, 4774, 4783 ran 9:24, 37:00, 36:42 = 0.157, 0.617, 0.612
  card-hours (one card each): confirmed.
- Figure `review3/fig/fig_lead4.png` (copied from the run): (a) even/odd per shell, (b) the
  halving factors of LU2, (c) the two records; looked at.

## B3. Per package: confirmed, not confirmed, wrong

**note.** Confirmed: C8, C9, C14 (architecture with four states, data flow, timeline: looked
at; they match the state of the program on 2026-11-21 except that "ultra-slow-roll runs at
256^3 on cards" is still drawn as under way, true when drawn); C13 (four G1 data figures, one
script each, from registered outputs; the rerun reproduces them, B2); C15 (main.tex v1, 16
pages; its A4 text states the strict failure on record and A4' as ruled by decision 0021
item 1, read in the extracted text); the ledger rows equal their files (the rerun's ledger is
byte-identical, B2) and 27 of its 40 track rows agree with an independent value (B4). Not
confirmed: core's three rows (labelled [TO VERIFY] in the ledger; the check belongs to
`a4res`); the 13 rows of B4 marked "track only". Wrong: N8's two README numbers (fixed now in
`ladder/README.md`); the journal heading time (cosmetic); Table V's spread row (cosmetic). The
note's requests 1-3 are done by the lead (`NOTATION.md`, `WRITING_GUIDE.md`,
`ladder/README.md`); request 4 is done in `stage/G1/CHECKLIST.md`; request 5 waits for
`a4res`, `window` and the usr text.

**usr.** Confirmed: the six card runs and both 256^3 runs ran to N_f with rc 0 on the
core_scalar-3 card build (sacct, manifests); U-A0, U-A1, U-A3 on every rung; U-A2 on the odd
part (pairs at 64^3, 128^3, 256^3); the even/odd split, the one-point statistics and the
second-order skewness of the 256^3 pair (LU1, own code); the halving and floor reading of
group 1 (LU2); the cost per USR realisation, 0.617 card-hours (sacct); the lockstep reading
(L1-L3, its figure); every figure shows what the journal says. Not confirmed: that the
s-independent floor is rounding (a reading, as the helper says; no run in another precision);
the cause of the late momentum level at 256^3 (1.6e-13 to 1.9e-13 absolute, seven times the
128^3 floor; not named); whether 10 modes failing U-A2 in a single run would fail in a second
realisation (one realisation only). Wrong: "records equal to 4 digits" for U256m (LU3: the
late values differ at 7e-4); the pre-registration of entry 10 cannot be dated by git (B1).
All its failed predictions are on record in its journal.

**What the track does about the usr findings.**
1. The card pre-registration (entries 9.1 and 10) stands as the record of what was predicted.
   U-A2 for the single U256 run and U-A4 as pre-registered stay FAILED on record.
2. Proposal to orch (outbox, this session): read U-A2 at 256^3 on the odd part of a mirrored
   pair (as at 64^3 and 128^3) and U-A4 on the parts with the s-independent floor removed,
   the floor from the odd parts of the halving pair (U-A4', the analogue of A4' of decision
   0021). Both are after the data; the strict forms stay failed.
3. "USR case reproduced" (G2) is not declared now [JUDGEMENT]: the linear USR dynamics are
   reproduced in P1's set-up to 1.1e-4 per mode, but G2 also asks for the window sensitivity
   (package `window`: its job has run, no analysis), resolution in P1's set-up (one 256^3
   resolution so far), and runs on the release executable (core-v0.5 contains scalar-3).
4. RISKS R9 is updated with the measured 0.617 card-hours per USR realisation.
5. Request to core (outbox): sub-step the lockstep record of the mode functions (or start each
   shell later), which removes the RK4 phase error of the top shells; not blocking.
6. Open, for a later usr session: a halving pair at 256^3 (s = +-1/2, about 1.2 card-hours)
   for the late momentum level; a second U256 realisation for the small-alpha modes.

## B4. The note's G1 ledger against independent values (C16, ledger part)

The verifier's report was written before the ledger existed (its last paragraph); its
comparison section and verdicts V1-V7 give independent values for most rows. "V" = the
verifier (`stage/G1/VERIFIER.md`, own reader, own MS, own Philox; line of the value), "L2a" =
the lead of batch 2a (own code, Part A section 3), "L3" = this lead (LU1), "rerun" = the same
script rerun bit for bit only.

| Ledger row | Ledger | Independent value | Status |
|---|---|---|---|
| A1 box means phi, Pi, K | 2.0e-12, 8.6e-12, 3.6e-12 | V 348-349: P256 phi 2.0e-12, Pi 8.55e-12; V 78: Pi 8.6e-12, K 3.6e-12 over all runs (phi 3.2e-12 incl. controls) | agrees |
| A1 e-folds 32-128 | 5.5e-6, 3.3e-7, 2.0e-8 | V 82: same | agrees |
| A2 ladder, paper set-up, all-mode maxima | 8.8e-5 ... 1.21e-4; 4.08e-3, 9.65e-5, 7.09e-6 | V 101-107, 350-351: same to three digits | agrees |
| A2 mode counts | 548958, 68532 | V 107 (68532); L3 (548958, 68532 on the hemisphere) | agrees |
| A2 stencil wave number reference 6.16e-3 | 6.16e-3 | none | track only |
| shell ratio, slow-roll ratio | 1.9e-4; 1.0104-1.0109 | V 353: 1.6e-4 to 1.9e-4; 1.0104-1.0109 | agrees |
| A3 modes, ratio, drift, code minus MS, FLRW drift | 1051; 4.6e-6; 1.379-1.405e-4; 1.75e-6; 0.0513-0.0527, 365 | V 123-132: 1051; 2.4-3.2e-6 (dump choice, V 370); 1.4e-4; 1.7e-6; 0.0516-0.0530, factor ~350 (V 355) | agrees (ratio within the definition difference) |
| A4 odd/even maxima 32-256 | 745, 655, 869, 25 | V 360: 743, 659, 867; L2a LW2: 25.15 | agrees |
| A4 e-folds of maxima; first odd > even | 2.47 ... 3.91; 1.51, 1.99, 2.96, 3.44 | V 357-358 (first crossing the same); maxima e-folds none | crossing agrees; maxima e-folds rerun only |
| A4 record maxima | 5.1e-11; 3.8e-4 | V 144-146: 5.1e-11; 3.8-4.0e-4 | agrees |
| A4 halving 32^3 | odd 1.9999-2.0000, even 3.991-4.000 | V 160-162: 1.9989-2.0000, 3.986-4.000 (L32, Q64, Q128) | agrees |
| A4 convergence set-up odd/even 15.4, 0.27, 0.53 | | V 157-159 qualitative (L64 above, L128/L256 below) | qualitative only |
| Negative control ranges | 4e4-1.5e5; 0.20-0.22 | V 165-169, 361: M 0.204-0.216; H ratio "different statistic" (V 374) | M agrees; H range track only |
| A5 orders H, M | 4.20-5.82; 5.55-5.91 | V 355-356: identical | agrees |
| Floor exponent H; M | 2.48; 2.63 | V 206: 2.45-2.51; M none | H agrees; M track only |
| Floor at 256^3 first/last | 6.0e-13, 6.9e-15 | V 208: 6.3e-13 ... 3.3e-15 (out-band definition) | same order, other definition |
| Even part 64 vs 128 | 0.022 | V 375: 0.978-1.015 | agrees |
| Record H at N_f per rung | 3.12e-12, 1.83e-13, 1.12e-14 | none | track only |
| A6 orders; uniform residual order | 3.93-4.08; 4.10 | V 230-233, 362: 3.93-4.10; 4.10 | agrees |
| A6 R^NR difference 2.9e-4; top-shell D_n; odd-part change 0.041 | | none | track only (three rows) |
| A7 noise and restart 0; card vs processor 2.2e-15 | | V 247-254: 0 words; V 376: 3.2-4.4e-16 (other normalisation) | 0 agrees; 2.2e-15 normalisation differs |
| A7 22 of 22; release vs branch 18.9e6 words, 0 differ | | the verifier's own (V 255-258); L2a LR1 | own runs |
| Analysis rows (15/15; 2.35e-4, 0.999, 0.657; reader 0, 7.5e-10; E6 factors) | | wave-2b lead's independent extraction (E-20261119-150238-b81e33f) for E6 and the reader; V 97 (R^NR at t = 0 to 1e-10) | partly; synthetic-test rows track only |
| Cost 0.503 card-hours, 1811 s; steps 1386; 1.13-1.30 s per step | | V 265-267: 0.5031, 1811 s; steps and s/step none | cost agrees; two rows track only |
| Verifier rows | | the verifier's own numbers | own |
| Core rows (mu/k^2, 692, 12.7, 20 dk) | | none; labelled [TO VERIFY] | open (package `a4res`) |

Summary: the ledger has 45 rows: 2 are the verifier's own numbers, 3 are core's (labelled
[TO VERIFY] in the note), and 40 are the track's. Of these 40, 27 agree with an independent
value (V, L2a, L3; rows 32, 37-39 only in part, as marked) and 13 are the track's alone (rows
7, 16, 20, 21, 23 for M, 24, 26, 28-30, 35, 36, 40 of `note/tables/ledger_g1.md`), each
reproduced by a rerun of its registered analysis or of the ledger (Part A LR; B2 LR4). No row disagrees beyond a
stated difference of definition. [JUDGEMENT] This meets the ledger part of C16 for an
independent gate review; a gate reviewer may still ask a fresh agent for the 13 track-only rows.

## B5. Stage packages after this review

See `G1/STATUS.md`, `G1/CHECKLIST.md`, `G1/STAGE_REPORT.md` (rerun in this session). G0 is
signed (2026-11-20) and not touched.

# Part C. Batch 5 (lead of batch 5, 2026-11-21 afternoon): packages `a4res` and `window`

Both packages finished in batches 3 and 4a and were not reviewed by a lead before. Method: the
predictions in the packages' journals were checked to be ancestors of the runs they predict
(git), each analysis was rerun from its registered outputs, the committed results were compared
leaf by leaf with the rerun (`review5/scripts/compare_leaves.py`), one central number of a4res
was recomputed with code that is not the package's (`review5/scripts/lead5_check.py`, reader of
g1verify), and the figures the verdicts rest on were looked at. The lead's predictions LC1-LC3
are in the track JOURNAL (batch 5 entry, commit a9b5d10c). LC1 was written after the a4res
rerun had finished and been compared (12:34 PST against the commit at 12:35): it is on record
as a post-hoc statement, not a prediction.

## C1. a4res (strict A4 against resolution; card run E-20261121-131000-b23055b, 0.188 card-hours)

- Predictions Q1-Q8 (`a4res/JOURNAL.md` entry 3) are in commit b23055b, the commit of the card
  run's id: written before the job. Q9-style post-hoc checks (entry 5) are labelled as such.
- Rerun E-20261121-203016-7209255 (2 cores, 253 s) of `a4_analysis.py` and `post_checks.py`:
  5442 numeric leaves of `a4res.json` and 60 of `post.json` identical to the committed files
  (relative difference 0; the one string that differs is the input path); `verdicts.md`
  identical apart from wall times. CONFIRMED.
- Own code (LC3, run E-20261121-203540-a9b5d10, verifier's reader, box means removed, rms over
  the box, pairs at equal times): largest odd/even of H over the dumps with t > 0: N64q16
  0.4548 (package 0.455), N64q25 0.9997 (0.9997), N64q64 15.45 (15.5); of |M| 0.314, 0.795,
  13.83 (package 13.8 for N64q64). LC3 HELD. Figure `fig_lead5_ratio.png` in the run directory,
  looked at: the same curves as `a4res/fig/fig_ratio.png` panel (a) (also looked at).
- Confirmed: strict A4 holds at 12.8 and 16 cells per shortest source wavelength and fails at
  10.7 and 8; core's crossing at 12.7 cells (Q2); halving where testable (Q4); order 5.80-5.84
  (Q7); records (Q8).
- Not confirmed by me: Q3 (twin agreement 1.000-1.059) and Q5 (I did not rerun the twin with
  other code); the stencil symbols of step 1 (C1 of core) beyond the rerun.
- On record as failed: Q6 (even parts of N64q64 and N128q64 differ by 10.9 percent at t = 0.147,
  within 3.1 percent at the 35 other dumps; the interpolation explanation refuted post hoc,
  cause not found). A4'(b) "fails" for N64q16, N128q100, N128q64 in `verdicts.md` means no
  qualifying dump at 10 floors, not a measured failure (the README says so; correct).
- What the track does: forwards "For the A4 ruling" to orch as information (no new ruling
  asked; A4' of decision 0021 stands); tells core that C1-C3 are confirmed and C4 does not hold
  (outbox 20261121T203614Z). The optional 3-card-minute run with common dump times for Q6 is
  not queued: Q6 concerns A4'(a) at G1 resolution in the L set-up and decides no G2 criterion;
  it stays in OPEN (G2) as a known unexplained deviation at one dump.

## C2. window (sensitivity L9; card job 4740, run E-20261120-222424-0eb754b, 0.384 card-hours)

- Predictions W1-W8 (`window/JOURNAL.md` entry 1) are in commit 0eb754b, the commit of the
  card run's id: written before the job. The post-hoc P-a, P-b (entry 4) came after the main
  analysis and before their own run (78859e9b before E-20261121-155344-78859e9).
- Rerun E-20261121-203008-f104a3e (2 cores, 565 s) of `analyse_window.py` and
  `posthoc_window.py` from the registered dumps: 427 numeric leaves of `summary_usr.json`, 371 of
  `summary_sr.json`, 281 of `posthoc_usr.json` identical to the committed files (relative
  difference 0; one string, the input path, differs); `table_usr.md`, `table_sr.md` identical.
  LC2 HELD (better than predicted: no BLAS-order difference at all).
- Figures looked at: `window/fig/fig_usr_shift_Nf.png` (shift of the odd-part shell power at the
  last dump: below 2e-4 to k = 16 dk, rising to 9e-3 at 32 dk; sigma = 2 raises and sigma = 0.5
  lowers the top shells systematically, each below its NR-vs-reference bound |e_w| + |e_b|).
- Confirmed: W1, W3a, W4, W5, W7, W8 hold as the package states; the U-W criterion of SCOPE 4c
  rests on these numbers (1.9e-4 to k_max/2, 9.1e-3 to k_max).
- On record as failed and correct as stated: W6 refuted (late records depend on sigma by x0.14
  to x21.7); W2's per-mode clause failed (2.4e-2 on single small modes); W3b's premise failed
  for USR; P-b refuted for sigma = 2 at 6 <= k < 12.
- Weak points, and what the track does: (i) the "error of the shift" is a bound that holds by
  construction because the linear shift is zero; no independent error per window (no resolution
  pair per window) exists. SCOPE 4c U-W states the criterion as a bound, labelled as fixed after
  the scan; a resolution pair per window is not queued (it would cost about 0.4 card-hours per
  window at 128^3; listed in OPEN of G2 as optional). (ii) The predictions were judged at the last
  dump cN = 9.585 (t = 10.0), not at N_f = 10: the g2prod deck dumps at t = tlim exactly
  (dump_dt = tlim/20), so G2 judges at N_f. (iii) The window runs are 128^3 on the scouting
  executable core_scalar-2; U-W is a statement about the window, not about the release; the
  release repeat of the baseline is U256ap/am.
- The README's request: RISKS R8 updated (scan done, U-W); the note's \pending{} marker for
  window (Sec. IX) is left to the next note session (no note text in this session, decision 0025
  item 4).

## C3. Stage packages after this review

G0 and G1 are signed and not touched. G2: `stage/G2/CHECKLIST.md` collected this session (20
items); C7, C8 hold evidence pointers and stay OPEN until g2prod has run; C9 PASS; C4 proposed
NA (no kinetic matter before the hand-over). No gate is complete for review.

# Part D. Batch 10a (lead of batch 10a, 2026-11-22 evening): the g2prod card runs

No helper package finished in this batch: the eleven card runs of `g2prod` (submitted by the
lead of batch 5 and its sequencer) were analysed by this lead, so this part is the analysis
record, not an independent review. The independent check of G2 is still owed (C18, a fresh
verifier with the artefacts).

What was checked from the artefacts (registered outputs; every figure looked at):
- Sequencer: ended by itself at 13:49 PST ("queue empty and every run closed"); all eleven runs
  completed and closed with checksums; card-hours 7.51 in total (T 0.11, P256v6 0.51, six
  256^3 chains 0.62 each, two 320^3 chains 1.47 and 1.48, control 0.22); no chain was killed
  from outside; the 320^3 chains ran in two segments (restart exact for periodic set-ups).
- T and P256v6: `g2prod/JOURNAL.md` 2.1 (analysis E-20261123-015014-b4ecd4e).
- U320 and seed B: 2.2 (E-20261123-020751-0baf597, E-20261123-021730-a421438).
- Seed A with the halving pair and the control: 2.3 (E-20261123-014858-8e72d4c and the judge
  run named there).

Defects found in this session's own analysis code (fixed, on record in g2prod 2.2): a one-dump
crash of the --last mode (run E-20261123-015650-493cff5, failed) and a seed-B pass referred to
seed A's realisation (E-20261123-014905-2bf3570: per-mode numbers invalid, superseded by
E-20261123-021730-a421438). Nothing found wrong in the card runs themselves.

# Part E. Batch 13 (lead of batch 13, 2026-11-24 afternoon): what the reproduction left to the lead

The reproduction of arXiv:2512.14649 and arXiv:2401.08530 (decision 0028; packages repro/scope,
langevin, equations, ablation, continue, figs, note, verify) is complete
(`coord/digests/reproduction-state.md`); its fresh verifier is repro/verify (two passes,
`repro/verify/VERIFIER.md`). This part records what the lead checked from the artefacts, not from
the packages' conclusions, before closing the items they left to the lead.

## E1. Checked by the lead

- RSF256 fourth continuation E-20261124-214913-5956891 (q0034, job 5215): manifest `completed`,
  0.2872 card-hours; the join check E-20261124-225720-444aecc (repro/figs, with repro/continue's
  `join_check.py`) read from its `join_check.json`: every boolean true except the literal J3 at the
  cycle-0 junctions and `cont_has_header` (continuations write no header, by design), J2 958 of 958
  lines identical (largest relative difference 0), joined record 0-1386, dumps 00000-00034.
  CONFIRMED; recorded in `repro/continue/scripts/conts.json` and its journal entry 13 (K2 held).
- SR span: the joined `RSF256.sf.hst` column 21 (ln a) is 0 at t = 0 and 8.0989 at t = 8.5. The
  audit's "N* + 8.04" was WRONG; corrected to 8.10 in `repro/scope/SETUP_AUDIT.md` item 4 (the deck
  header comment `sr_paper.athinput` line 11 still says 8.04: a comment, left as is, listed here).
- S14 wording: `fig_contrasts.py` stores column 7 of `figlib.QUANT` = 99.5 under the key
  `pct_H_p99_max`; the USR row of RESULTS.md S14 now says 99.5th. CONFIRMED and fixed.
- Card costs: summed from the manifests (`resources.gpu_hours`) into `repro/scope/CARD_PLAN.md`:
  scope 2.611 + continuations 1.452 = 4.063; ablation 4.811 + 0.120 (AL2S continuation) = 4.931;
  reproduction 8.99 card-hours. The continue journal's "1.28 for the first eight" plus 0.29 agrees.
- Floor of the spectral convergence: recomputed from the dump-pass files (C128S of
  E-20261124-133251-42e8aab, CL256Sc of E-20261124-213029-e937f69): median abs(1 - P_NR/P_lin) over
  the shells n^2 = 2-12 is 1.48e-7 and 1.55e-7, amplitude statistic 3.78e-7 at both, the signs of the
  ten shells identical (++----+--+); the stencil part at n^2 >= 49 is 6.0e-7 at 128 and 3.6e-8 at
  256. CONFIRMED (RESULTS.md Fig. 7); the test at half amplitude is queued (package `floor`, F1-F5).
- Ablation draft `repro/ablation/outbox_draft/core_t5.md`: not posted; superseded, core judged T5 of
  `core/noise-level2` PASS on the card itself (commit 68d4ee56 on core's branch) and its review on
  Fable found the six ablation runs unchanged (inbox, acknowledged).

## E2. Not checked by the lead in this session

The 133 ledger rows of the note (the fresh verifier's verdicts stand, with the rows it did not
recompute listed in the digest); the 26 pages were not reread.

## E3. Stage package G2 after this review

`stage/G2/CHECKLIST.md` updated (C2 PASS by ruling 0030 item 2; C12 PASS; C3, C7 FAIL on record;
C5, C6, C10, C11, C13-C18 OPEN). Lacks, and whether it can go to review: `stage/G2/OPEN.md`.

# Part F. Batch 15 (lead of batch 15, 2026-11-24 evening): the fresh G2 verifier and the quarter pair

Package reviewed: `stage/G2/verifier/` (fresh verifier of SCOPE 4c, batch 14, report
`stage/G2/VERIFIER.md`), and the quarter-amplitude analysis E-20261124-233223-51b52c0 left by the
lead of batch 13. Ruling 0036 item 2 applies (U-A4'(a) stays FAILED as written; the three-amplitude
reading stands beside it, labelled as after the data).

## F1. Checked by the lead from the artefacts

- Quarter pair: reran `g2prod/scripts/judge_q.py` (registered E-20261125-033357-a608cda; figure
  fix and rerun E-20261125-033450-4c4a31c) on the g2q summary of E-20261124-233223-51b52c0 with
  judge_g2's floor code unchanged, prediction written first (g2prod/JOURNAL.md 4.0). Every number
  the verifier quotes (VERIFIER.md 3.2, 3.4) is reproduced by the package's own reader to its
  digits: M factor 4.1275 (verifier 4.127), common mode -2.0725e-6 (-2.07e-6), U-A0 1.61e-9,
  U-A1 2.52e-6, U-A3 0.99809-1.00042, records 1.19e-12 / 0.0251, even/odd 6.3337e-5 (6.334e-5).
  Two readers that share no code agree. Figure fig_g2_quarter.png looked at (the first version's
  common-mode panel was useless: fixed). Outcome: Q-a REFUTED, Q-b and Q-c hold (entry 4.1).
- The verifier's table (VERIFIER.md 2) against the package: each package number it cites is the
  one in judge_g2.json of E-20261123-024359-5dc3213 (checked for U-A0, U-A1, U-A2' A/B, U-A3,
  U-A4'(a) H range and M miss, U-A4'(c), U-A4'(d), U-R (i)-(iii), U-S, common mode; the ledger of
  the note reads them from that json and stops if a verifier string is not on its line: R11-R16).
- The three-amplitude reading: its numbers come only from the verifier's run
  E-20261125-023427-6fb6400 (floor3.json, checksum verified by the note's figure script); the lead
  did not recompute D1, D2 from the fields. Plotted beside the fixed-level factors (note Fig. 15):
  every judged cross lies within 4 +- 0.005, the one square at cN 6.52 outside the band. The
  derivation of the correlation -4/17 for independent per-run parts of equal size is checked by
  hand (var D = 17 sigma^2, cov = -4 sigma^2) [VERIFIED].

## F2. The verifier's findings and what the track does

| Finding (VERIFIER.md) | Verdict | What the track does |
|---|---|---|
| All recomputed SCOPE 4c numbers CONFIRMED; U-A4'(a) failure confirmed | CONFIRMED | CHECKLIST C3, C7 stay FAIL, C18 PASS citing VERIFIER.md |
| Q-a refuted by the quarter pair (3.2) | CONFIRMED by the package's reader (entry 4.1) | no s^4 cause named; entry 4 |
| Floor estimator of 4c ill-conditioned (3.3, weak point 1) | reading after the data, numbers from the verifier's run only | stands beside the failure (entry 4.2, note Sec. IV C); proposal of a three-amplitude floor for later gates to orch (outbox) |
| U-R (i) measures the third-order flat part (weak point 2) | agrees with note Fig. 14 (ratio 0.992 below |n| ~ 25, 2.91 above 40) | stated in the note (Sec. IV B); proposal of a U-R clause on the discretisation part for later gates (outbox) |
| CHECKLIST cited a missing entry 4 (weak point 3) | right | entry 4 written; C3, C5, C7 point to it |
| Judge's readings of U-A4'(c) (control counted out) and (d) (two control readings) | right, both stated in the package | stated in the note (Sec. IV D) and here; no change of verdict |
| The 4c remark "M record doubles at s = 1/2" not borne out at 256^3 | right (already marked in entry 2.3) | no change |
| Not checked: mode file at N* against Bunch-Davies; window scan on the scouting build; U-R (i) at 320^3 without a half pair; nature of F_s; no processor rerun of a card run | open | listed in stage/G2/OPEN.md |

## F3. Stage package G2 after this review

Every CHECKLIST item is PASS, NA by ruling, or FAIL on record with its ruling (C3, C7: ruling 0030
item 2 and 0036 item 2). Products added this session: g2prod entry 4, g2prod/README.md (rerun
recipe, results), note Sec. IV and Appendix F with six figures and ledger Table XVI (R16
E-20261125-035757-340bd1e). The package goes to independent review (decision 0016 item 4).

# Part G. Batch 17 (lead of batch 17, 2026-11-25 early morning): after the signed G2

Gate G2 is SIGNED, pass with reservations (coord/GATES.md 2026-11-24, tag
`stage/E-stoch-inf/G2-pass-20261124`; decision 0038). No helper package finished since Part F; this
part records what the lead did on the review's findings and on the floor test, from the artefacts.

## G1. The gate review's findings (stage/G2/GATE_REVIEW.md section 5)

| Finding | What the track did |
|---|---|
| F1 floor equation without 1/3 and max | note eq. (floor) corrected to f^2 = max[0, (4 o(1/2)^2 - o(1)^2)/3]; the judged numbers always used this form (judge_g2.py, verifier); g2prod JOURNAL 4.2 line 275 keeps its loose wording on record, corrected by this line |
| F2 stale STAGE_REPORT texts | Verdict line (no G2-fail tag exists; gate signed), Figures table (the G2 figures of repro/note, gate items), Decision section replaced |
| F3 fig_ladder box 1 lists +-1/4 | box 1 now +-1, +-1/2; box 1 of rung 2 says +-1/4 was added after the halving; caption likewise |
| F4 ledger rows without estimator | the two rows name the pooled estimator sigma^2 = [rms(D1)^2 + rms(D2)^2]/34 (floor3.py lines 37-39, read by the lead) and quote the review's D1-only values 3.99924 and 7.6e-4 |
| F5 provenance of the ablation executable | the file that ran is kept at scratch/core/exe/core_noise-level2_6ca93cba/athena_gpu; the lead hashed it: 468109496c82..., equal to the seven manifests; core asked to confirm (outbox 20261125T120431Z), orch asked for a harness pointer |
| F6 duplicated rows of U256qp | core's open restart defect; readers keep the last line per cycle (runs.py); nothing to change |
| F7 the reviewer's own failed run | on the reviewer's record |

Registered note rerun R17 E-20261125-115608-b9c1b59 (repro/note/JOURNAL.md entries 27-28).

## G2. Floor test FL128h (risk R28), checked by the lead from the dumps

The first reading with the recipe of floor entry 1 gave P_NR/P_lin = 4 on every shell; the control F3
refuted it, and the cause was found on the files (the .modes record of an s = 1/2 run carries the
factor; R32). The corrected reading E-20261125-115344-a22128b: R = 1.90 and 2.00, signs kept, F3 0.97;
figure fig_floor.png looked at: the s = 1/2 curve lies on the s = 1 curve divided by 2 on all ten
shells. CONFIRMED at 128 (second order); NOT YET at 256 (q0038, job 5284 submitted during this session).

## G3. G3 scope and pilot

SCOPE 4d committed (cbe20398) and pushed before the first G3 submission (q0045, added after the push).
Power estimate and the 128-band reference are registered runs with predictions written first; two
of the power predictions (W2, W3) failed and are on record (g3/JOURNAL.md entry 1).

# Part H. Batch 19 (lead of batch 19, 2026-11-25 morning): the review of the G3 scope, FL256h

Packages finished since Part G: `g3/scope_review` (batch 18 helper, independent review of SCOPE 4d;
verdict "change B1-B3 first"). Card run finished: FL256h (q0038). Ruling: decision 0040 item 1.
Checks are the lead's own, from the artefacts, in `g3/amend/` (README, JOURNAL entries 1-5).

## H.1 g3/scope_review: what the lead confirmed, could not confirm, and found wrong

| Finding | Lead's check | Verdict | What the track does |
|---|---|---|---|
| B1 top bin of the lattice factor | own code (`g3/amend/bins_lead.py`, own vector count and bins, nothing shared with `ref_bins.py`), run E-20261125-151230-a4f4059, `fig_bins_lead.png` looked at: variant/lattice 0.97786 (32) and 0.99058 (64) as binned, 1.00002 and 0.99991 fixed; top factor 0.2789 vs 0.9338, 0.1656 vs 0.9922; share 3.38 and 1.13 per cent | CONFIRMED to every digit the review quoted | ref_spec.py fixed (d5a5f2f3c); pilot rerun E-20261125-151340-743c38c passes the new variance gate (0.9993 +- 0.0032), other variants bit-identical; SCOPE A1 |
| B2 variance and tail mixed at fixed nu sigma_lin | own arithmetic (`b2_lead.py`), run E-20261125-151429-83a040c: 9.849, 16.90; 3.94 per cent at S = 256 and 4e6, i.e. 0.40 per cent in sigma, 0.0090 in skewness; skewness 0.0231 moves F(3) by 10.1 per cent | CONFIRMED (a few per cent below the review's thresholds through my reference F(3) of 1.5e-3) | SCOPE A2: (V) and (T) judged apart, r(nu) reported only |
| B3 reader tests cannot fail; sign | from `ladder_lib.py` line 180 and the definition in 4d.1: R^NR = -psi + (H/Pi) dphi, zeta = psi + Delta N_bg = -R^NR at first order | CONFIRMED (test (a) cannot fail, test (b) has the wrong sign) | SCOPE A3: Z0-Z2 on processors; entry-2 predictions G3-T "for both variables" superseded (g3/JOURNAL entry 4) |
| B3 bullet 3 and S1: the non-Gaussianity of zeta comes from the shared map | smoke run of the reference with the state at N_f, E-20261125-152619-d917a14: phi at N_f has skewness 0.023 (+- about 0.02 at 2e4), the first-passage value | first read as contradicted by the 2e4 smoke run; the 4e6 run E-20261125-152832-c301e92 settles it: phi at N_f has skewness 0.0007 +- 0.0012 against 0.020 for delta N. CONFIRMED; my smoke-run reading was noise (g3/amend entry 6) | SCOPE A4 implemented: it tests the NR evolution at +-0.0012 in skewness, separately from the shared map |
| S2 mirrored pairs | follows from the definitions | adopted | A5; baseline lists of pairs |
| S3 gauge leg has no lever arm | not rerun (review run E-20261125-131805-0806ef8; ruled by decision 0040) | accepted on the review's run | A8: withdrawn, limitation stated, request to core for a field-dependent lapse (outbox) |
| S4, S5 | wording | adopted | A6, A7 |
| S6, S7 | arithmetic confirmed with B2 (nu = 4: three combined errors 25 per cent at 4e6 direct; the NR error a third of the reference's at 87 and 50 seeds) | CONFIRMED | A9 (sampler target 2 per cent per side), A10 (seeds with reference size) |
| N1 R^NR skewness band | adopted as a prediction band [0, 0.002] | adopted | g3/JOURNAL entry 4 |
| N3 sigma = 0.1 at 4e6 | adopted | adopted | in the 4e6 run |
| N4 s0.01_lin variance 0.9844 of the continuum | the corrected pilot file gives 0.9844 +- 0.0067 (2.3 standard errors low) | NOT CHECKED further | open; the linear-limit variant is not used by any criterion |
| N6 level 2 cost 1.9 | arithmetic | adopted | A11 |
| Owen's T and block estimates of S7, N2 box modes | not rerun | NOT CONFIRMED by the lead | not needed for a criterion; the pilot measures the per-seed scatter on real output (G3P-3) |

Own failed prediction: LB2 (flat-spectrum control) refuted in part (0.99998 instead of 0.996-0.998: the sparse
low shells overcount a flat spectrum by 0.27 per cent and cancel the top-bin deficit at |n| <= 32 by chance).
Failed run on record: E-20261125-152419-40200ec (figure code of ref_spec.py with a variant subset; fixed).

## H.2 FL256h (q0038) and the floor

Finished E-20261125-115534-8414659 (0.44 card-hours). Read by E-20261125-151222-d5a5f2f with the corrected
recipe (record ratio 0.5 checked): ratios 1.997 (median) and 2.000 (amplitude), no sign flip, per-mode rms
2.001; s = 1/2 medians at 128 and 256 0.1 per cent apart. F1 at 256, F2, F4, F5 HOLD (floor/JOURNAL.md
entry 4); the figure shows the s = 1/2 curve on the s = 1 curve divided by 2 on every shell. R28 closed. The
note's three sentences that called the floor open now state the halving (no new number; compiled).

## H.3 Gates

G0, G1, G2 are signed (coord/GATES.md). G3: scope fixed and amended before any production run; no
production run yet; `stage/G3/CHECKLIST.md` collected, `stage/G3/OPEN.md` lists what is open. Not ready for
review.

## I. Batch 20 (2026-11-25 07:54-09:05 PST, lead of E, processors only): the zeta reader and the reference proper

No helper package finished since batch 19; the cards were held all session (q0050-q0054 waiting, none started), so
this part records the lead's own processor work. It is not an independent check: the fresh verifier of G3 must
recompute it (A13). Every number below has its run id; predictions were committed before each registered run
(zeta/JOURNAL.md entries 4-6, g3/amend/JOURNAL.md entries 7-8).

### I.1 zeta reader (zeta/zeta_reader.py; run E-20261125-161456-8d3f43c on the 32^3 pairs E-20261125-153148-cfad424)
- Confirmed: the TO VERIFY of 4d.3. HiggsInflection(1.86e-6, 0.198) at phi0 = -1.2, N* - N0 = 3 mapped to code
  units gives the deck's vev, lambda, phi0, pi0 to 1.1e-14 relative and the landmarks to 1.3e-9 in N (the flat
  eps2 = 0 crossing 4.0e-7); the deck's tlim is N_f to 2e-13. [VERIFIED]
- Confirmed: Z0 = 3.0e-5 (bar 1e-3); Z2(i) ratio 0.999996; Z2(iii') -0.25 per cent (bar 0.5, pre-registered before
  the reading, entry 4); a_zeta = 6.763e-3, a_zeta sigma_lin(128) = 3.3e-3 (predicted [0.002, 0.008]).
- Failed as written: Z2(iii) -2.89 per cent against 2 per cent, predicted (entry 4) from a_zeta = a_map - a_R; Z1
  along Pi alone, second coefficient 0.142 against 1 per cent (floor of the independent integrator by the
  diagnostics; not a named cause: the test that could fail was stopped, E-20261125-161757-fb0eb95).
- A4 preview against the 8-band reference E-20261125-160705-5f75bb4: variance 1.031 (one box scatters 3.1 per
  cent), intrinsic skewness of d phi 7.4e-5 vs 0.0002 +- 0.0020, of zeta 0.0027 vs 0.0026 +- 0.0020. Consistent.
- What the track does: the reader may judge G3 runs only after the orchestrator rules on Z1 along Pi and on Z2(iii)
  (outbox); its cost on 128^3 (R41) is handled before the baseline is read.

### I.2 Reference proper (langevin/)
- Lattice sigma = 0.1 (E-20261125-160722-a6d1f26): TS1 FAILED (variance gate 1.00245 +- 0.00050); TS2 holds as
  worded (skewness difference -0.0017 +- 0.0018) but the A10 bound is not reached; TS3 holds.
- Importance sampler (A9 with A14 (a); E-20261125-160658-855db8c, figure looked at): relative error of F(4)
  0.11 per cent per side (A9's 2 per cent met); F_+(4)/Q(4) = 1.222, F_-(4)/Q(4) = 0.798, A(4) = 0.210. Validation
  at nu = 3: side - holds (+1.20 s.e.), side + FAILS by a hair (-2.07 s.e. latsig, -2.00 own sigma); by A9 as written
  F_+(4) was reported, not judged, until a second direct run decided: the independent repeat
  (E-20261125-163825-ca2ebaa) gives F_+(3) = 1.4643e-3, +0.15 s.e. from the tilted value; pooled over 8e6 direct paths
  the validation holds on both sides (+1.57, -1.3 s.e.), so nu = 4 is judged (g3/amend entry 12). Mean-weight prediction TL4 failed (ill-posed:
  the bulk is not sampled under a 4 sigma shift); the plain estimator is the one reported.
- Defects found and fixed: NaN in the biased sampler where the noise vanishes (sdn/langevin.py, before any
  registered run); the constant shift of A9 replaced by a variance-share profile (A14 (a)); the variance gate of
  ref_spec.py loops over the lattice variants that ran (it required s0.01_lattice in every run).

## J. Batch 23 (2026-11-25 18:17-19:35 PST, lead of E): the zeta-reader verifier (batch 21), the G3 pilot, the next card entries

Finished since the last lead session (batch 20): the helper package `g3/zeta_verify/` (batch 21; its VERIFY.md was put
to the orchestrator, who ruled in decision 0042 item 1) and the card pilot q0050 (run E-20261126-002413-65295f3).

### J.1 g3/zeta_verify (independent check of the zeta reader), checked from the artefacts
- Looked at (Read): `fig/fig_compare_lead.png` (the reader's second coefficient within 3e-5 to 6e-5 of the exact one in
  every direction, the DOP853 reference 0.124 off along Pi alone and 5e-3 at x10) and `fig/fig_momentum_map.png` (left:
  N minus its quadratic Taylor polynomial along Pi is cubic over two decades, both signs; right: float64 round-off floor
  4.4e-10 in N against long double 2.3e-13). Both agree with VERIFY.md sections 3-4.
- Confirmed independently this session: (a) the verifier's library and the lead's reader read the same 128^3 dump
  (the comparison run of J.3 asserts equal fields from two parsers); (b) the variational coefficients are used as the
  expected values of Z1 by a script of the lead's (`zeta/z1_variational.py`, J.2), which reproduces the verifier's
  numbers or not by its own run.
- Not confirmed by the lead: the closed-form tests (P1, P2) and the round-off floors were not rerun (the scripts and
  results are committed; rerun lines in g3/zeta_verify/README.md).
- Wrong: nothing found. The verifier's estimate of about 10 minutes per 128^3 dump for its own reader (README Request
  3) is far too low on this machine (J.3).
- Failed predictions of the package on record: P8 on the background trajectory (1.8e-9 against a 1e-9 bar; predicted as
  narrow), Z1 along Pi alone (the reference, not the reader).

### J.2 The verifier's two changes to the tests (decision 0042 item 1)
- Done: `zeta/z1_variational.py`, run E-20261126-030949-30c5d47 (prediction zeta/JOURNAL.md entry 8, outcome entry 9,
  `fig_z1_variational.png` looked at). Expected values = variational coefficients at the lockstep state of the 32^3 pair
  at N_f; Z1 passes in all directions (|rel c1| <= 7.3e-9, |rel c2| <= 7.5e-5); Z2(iii) -2.868 per cent (fails as
  written), Z2(iii') -0.227 per cent (passes); a_map 6.962410e-3 = the verifier's lockstep value.
- What the track does with the verifier's NOT-CONFIRMED item (Z1 along Pi alone as first run): it stays on record as
  failed as written with the cause the ruling names; the test of record is now the variational form.

### J.3 Pilot q0050 (E-20261126-002413-65295f3), read from the dumps
- Closed with `nrpic-run finish`: status failed (exit 1) because four of fourteen members (k000, k001, l000, l001)
  stopped at start-up on overrides the deck lacks (`parameter_input.cpp` line 400). My defect in `pilot.list`; no card
  time lost (1-2 s each). New `g3/check_lists.py` checks every list against its deck (all other lists clean).
- Read (E-20261126-030904-76e7c72, `fig_pilot.png` looked at: R^NR density/Gaussian flat to 1 within the bin noise
  from -4 to 4; F(3)/Q per member 0.91-1.07; skewness per member within about 1.3 times the Gaussian sample scatter):
  G3P-1 holds for the baseline (0.0351 card-h a run, written into SCOPE A12), G3P-2 holds, G3P-3 holds except the
  seed-to-seed sd clause of F_+(3) (1.403 against "within 1.4"), P5-1 and P5-4 hold.
- Readers cell by cell on b000 (E-20261126-024954-1c0a893, `fig_compare.png` looked at): max 4.26e-9, rms 9.1e-10,
  no cell changes side at 3 or 4 sigma; the verifier's Request 3 is closed on sampled and tail cells (124402 cells,
  every cell beyond 2.5 sigma_lin), not on all 2.1e6.
- Not done: zeta of the pilot (P5-3, P5-5). Three registered reading runs were stopped (E-20261126-022447-40a80b4,
  -022448-9510ee9, -024953-ed2d15f): the map on 2.1e6 cells is memory-bound, of order 1.5 core-hours a member at 1000
  steps (R41 restated). This is the blocking item for reading G3 (stage/G3/OPEN.md item 3).

### J.4 Queue and gates
- Queued (six entries, priority 5, preregistered): G3B02-G3B06 = q0061-q0065 (mirrored pairs 19-73, 22 runs a job,
  about 0.8 card-h each) and G3L00 = q0066 (level-2 pairs 0-4 with k000/k001 for A8; measures the level-2 cost).
  Already in the queue: G3C q0051 (submitted, job 5348), G3R q0052, G3B00/G3B01 q0053/q0054.
- G0, G1, G2 are signed (coord/GATES.md). G3 is not complete: see stage/G3/OPEN.md.

## K. Batch 27 (2026-11-26 03:44-04:55 PST, lead of E, no helpers): G3C and G3R read, a fast zeta map, the pilot's zeta

No helper packages ended since batch 23; this part reviews the lead's own work of this batch from the artefacts, with
every number from a registered run and every figure looked at. Predictions: g3/JOURNAL.md entries 2, 4 and 10-12;
outcomes entry 13.

### K.1 G3C (q0051, E-20261126-030044-6933f21) and G3R (q0052, E-20261126-041110-0a78c93)
- Closed with `nrpic-run finish` (status completed; 311 and 57 files checksummed, 52.4 and 13.2 GB; card time 15.8
  and about 21 minutes).
- G3-C (SCOPE 4d.4 with A6), own reader `g3/read_g3c.py`, run E-20261126-115943-32970f2, `fig_g3c.png` looked at:
  PASSES as written. The model test holds at all ten dumps of cN [2.0, 6.6] for H and M (rms D2/rms D1 0.999-1.003,
  corr(D1, D2) -0.234 to -0.245 against -4/17). Judged at 8/5 dumps (H) and 8/6 (M), all at least the four of A6;
  every judged factor within 8.4e-4 of 4 (band 0.05). The two-amplitude estimator of 4c, reported beside it, leaves
  the band at the late dumps (3.55-5.27): the G2 failure of U-A4'(a) is the floor estimator's, now on a run made for it.
- G3-R (SCOPE 4d.5 with A7), own reader `g3/read_g3r.py`, run E-20261126-120438-9d48377, `fig_g3r.png` looked at:
  PASSES as written: factor of max D^L 3.12, median per-mode ratio 2.63 (both in [2.0, 4.5] and in the predicted
  [2.3, 4.0]), sign of Re(L/cref - 1) the same on 100 per cent of 8538 modes. O(1) alone is capped by the
  spacing-independent third-order part (|T/cref| = 1.28e-5 at both resolutions; T changes by 5.6e-4).
- What I could not confirm: both readings rest on my own readers only; a second reader (risk R30's point) has not
  recomputed G3-C or G3-R. This goes to the fresh G3 verifier (item 4d.8/A13).

### K.2 The zeta map at 128^3 (R41)
- `g3/zeta_table.py`: the lead's map_rk4 tabulated on 4097 x 7 nodes along the box relation (u, w), splines in u and
  Lagrange in w. Validation E-20261126-115112-43da266 (`fig_validate.png` looked at; the band in (u, w) is a thin
  parabola, covered): TB-1 FAILED as written (5.4e-9 against map_rk4(4000), bar 1e-10), TB-2 held (3.9e-9 against
  the verifier's long-double map, bar 1e-8), TB-3 held (22 s a box).
- Diagnostic E-20261126-115925-a2c6da5 (`fig_diag.png` looked at): both alternatives of entry 11 refuted; 16000 steps
  lie four times further from the long-double map than 4000, on discrete levels: round-off of the double-precision
  fixed-step map at about 1e-9 per cell. TB-1's bar lay below the noise of its own reference. This is a defect of my
  bar, not of the map; it stays failed as written. A table on 16000-step nodes is worse and was not used
  (E-20261126-115929-84cd060: on record, zeta not judged).
- Rule written before the reading (entry 12), met: table on 4000-step nodes; b000 against the verifier 3.87e-9 (<=
  4.3e-9; post hoc for b000) and every member's spot check against map_rk4(4000) 4.5e-9 to 5.9e-9 (< 1e-8).
  Cost: about 20 s of table per member; a member's whole reading about 1.5 minutes on one core. R41 closes.
- Pilot zeta (E-20261126-120434-5dda273, `fig_pilot.png` looked at): P5-5 HOLDS on every clause (sd ratio 1.0003-
  1.0030; mean skewness 0.0200; per-member skew(zeta) + skew(R^NR) 0.0204-0.0208 against 6 a_zeta sigma_lin =
  0.0200; mean A(3) 0.082; F_+(4)/Q 1.195, F_-(4)/Q 0.751). P5-3 FAILED as written (1000 against 4000 steps: 3.2-4.1e-9
  against 1e-9; the same round-off).
- What is wrong or weak: the `spot_holds` field in the member json files is computed with TB-1's 1e-10 bar and reads
  false; the rule's bar is 1e-8 (entry 13 says so; the field is left as it is). The table's validity rests on the
  verifier's map at b000 only; the fresh G3 verifier should repeat (i) on another member.

### K.3 Queue and gate G3
- Ended this session: q0051, q0052 (both closed and read). Waiting at low priority, not moved since batch 23:
  q0053, q0054 (G3B00/01, 28 runs), q0061-q0065 (G3B02-06, 110 runs), q0066 (G3L00: level-2 pairs 0-4, kd records).
- Card-hours G3 still needs at the measured 0.0351 card-h a run (A12): queued baseline 138 runs 4.8 card-h; not yet
  queued pairs 74-127 (108 runs) 3.8; level 2, 16 pairs at 1.7 times about 1.9 (0.7 of it in G3L00) plus the two
  kdriver records 0.1: about 10.6 card-hours in some 14 jobs of up to 47 minutes. Used on G3 so far 0.96 (budget).
- G0, G1, G2 are signed (coord/GATES.md). G3 is not ready for review: stage/G3/OPEN.md.

## L. Batch 34 (2026-11-27 15:21-16:50 PST, lead of E, no helpers): the G3 baseline read on 71 pairs

No helper package finished since batch 27; this part reviews the card runs and the lead's own reading, from the artefacts.

### L.1 State found (from batch status files and Slurm, before any read)
- The task text said every baseline and level-2 entry had run. Not so: G3B00-G3B05 completed (114 runs, every rc = 0);
  G3B06 (q0065, job 5419) was CANCELLED DUE TO PREEMPTION after 17 of 22 members; G3L00 (q0066, job 5420) was preempted
  with no member finished. The queue lists preempted batch jobs as "done" and does not resubmit them (request to orch).
- Re-queued this session at priority 2 (g3 entries 14, 16, 18): six of eight entries were preempted within seconds by the
  partition "priority" of another user, queued again; at the end of the session G3B07b runs (job 5537), G3B08b-G3B10b pend
  in Slurm, G3B11b, G3L00b, G3L01b, G3L02b wait in the shared queue (q0079-q0084, q0087, q0088).

### L.2 Checked from the artefacts
- Every card run closed with `nrpic-run finish` (checksums; G3B06 and G3L00 and the eight re-queue runs that were cut as
  stopped). Every finished member read with the cleared table map (entry 12); the reader change of this session only adds
  `--save-fields` (diff: 5 lines), and the pilot was re-read with it: its per-member records are identical to those of
  batch 27's reading E-20261126-120434-5dda273 in all 47 numeric fields of the ten members (difference 0, checked this session).
- Health of all 143 boxes, cost per run and the table spot check from the per-member records (entry 17).
- The pair script was smoke-tested on the reference alone (variance gate, skewness 0.0199, sampler values equal to
  amend entries 10 and 12) before its registered run E-20261128-000627-00ed437; its reference numbers reproduce the batch
  20 values (pooled 8e6: var/lattice 0.99855, skewness 0.01985; sampler F(4) own 3.911e-5, 2.556e-5).
- Figures looked at: fig_g3_onepoint, fig_g3_tails, fig_g3_pairs (pair run), fig_g3_mosaic and schem_ladder_g3 (note runs
  E-20261128-000901-9c289e9 and E-20261128-001644-500a097), and the rendered note pages 12-15.

### L.3 Outcomes against the predictions (entries 4, 14-17)
- Confirmed: P15-1 to P15-4, (T) on every item, the bands of entry 4 for zeta and R^NR, C6-1, C6-3.
- FAILED as written: (V) of entry 4, first clause (+0.28 +- 0.07 per cent, 4.1 combined s.e.). Cause not named.
- Not judged: level 2 (C6-2, C6-4, A8), A4 (not computed on the baseline), the sigma = 0.1 bound (R39).
- Not confirmed by a second agent: everything of this part; the fresh verifier comes after the remaining pairs.

### L.4 Gate
- G0, G1, G2 signed (coord/GATES.md). G3 is NOT complete for review: 57 pairs and all of level 2 have not run (A13 asks
  for 128 pairs), A4 is not computed, and the fresh verifier has not been sent. OPEN.md lists the order.
- Card-hours of this session: the six baseline jobs of batch 26-27 that ran now (G3B00-G3B06, 143 runs at 0.0349 card-h,
  about 5.0 card-hours) were queued before this batch; new this session: preempted jobs only (seconds each) and G3B07b
  running (about 0.75 card-hours when it ends).

## M. Batch 47 (2026-12-01 05:11-06:35 PST, lead of E, no helpers this session): G3 read in full, the sigma-paired reference, the tensor check prepared

### M.1 State found (before any read)
- All G3 card entries had ended (q0088, q0101-q0106 "done" by the queue's record). Each run's `batch.list.status` and the
  final dump of every member: the seven runs complete (11-14 members each, every rc = 0); the first attempts of q0101 and
  q0104 (E-20261128-200346-6cc90c9, E-20261129-012847-ca5565d) cut after one member each and still "submitted".
- The tensor spec session (`tensor/spec/`, decision 0057 item 5) had finished and committed: SPEC, TESTS, AUDIT, `ref/`, the
  mode files, runs E-20261201-125341-f0a2854 (failed, stopped by hand), -130021-13d9216, -130014-3119a26, -130246-b7bcb69
  (completed). Its post to core and orch was a draft. No card entry was queued by it (AUDIT section 5). `core/noise-tensor`
  holds no commit beyond main.

### M.2 Checked from the artefacts
- Every card run closed (`nrpic-run finish`, bytes read for every file: 17.0 GB for the 11-member run); the two cut
  attempts closed as stopped and not read. Readings with the reader of batch 34 unchanged (`read_pilot.py`, table map,
  msteps 4000, fields saved) in two runs (A: E-20261201-131800-0dc17a7, B: E-20261201-132556-0445852); `pairs_g3.py`
  unchanged, with every reading directory and `--pairs 0-127`.
- `level2_pairs.py` and `r39_paired.py` are new (lead); `ref_spec.py` gained `NRPIC_REF_PAIRSEED` and the variant
  s0.05_lattice: read in the diff, the default path is unchanged (the new key is used only when the variable is set).
  The pairing works as intended: path correlation 0.993 (sigma 0.1 against 0.01) and 0.9992 (0.05).
- The paired run's own sigma = 0.01 variance (0.99684 +- 0.0012 of the lattice sum) is an independent sample of the
  quantity the pooled 8e6 reference gives as 0.99855 +- 0.0005: 1.3 s.e. apart.
- Figures looked at: fig_g3_onepoint, fig_g3_tails, fig_g3_pairs (128 pairs), fig_g3_level2, fig_g3_r39,
  fig_tt_selftest; note pages 15-16 after the rebuild.
- Tensor spec package: my own TT reader (`tensor/check/tt_power.py`, written from SPEC 4.3, 6.1, 6.2, 10 without the
  spec session's code) agrees with `tensor_ref.polarisations` to 8.9e-16 on all 548958 modes of nmax2 = 4096 (A7, run
  E-20261201-132521-7ac322a): the polarisation rule is read the same way twice. NOT rerun by me: the spec session's
  checks R1-R10 (exact de Sitter, the At-only split, R6 ratio, R8 anisotropic medians), the erratum T1 ((k/a)^2 for P0:752)
  and the AUDIT arithmetic; these go to the G2T reviewer. kb's tensor_sota item 4 (1/sqrt 2 and c.c. of P0:766-774 against
  the thesis) is the subject of SPEC 2.2 T2, T3; not re-derived this session.

### M.3 Outcomes against the predictions (g3 entries 20-21; tensor/check entries 1-2)
- Confirmed: P20-1 (health of 288 boxes), P20-2 (band), P20-3 ((T) on every item), P20-4 (level 2 within the bands; my
  tighter expectation too), P20-5 (D in [0.002, 0.006], > 5 paired errors, sigma = 0.05 between), P19-1, P19-3, C6-2 at its
  lower edge; tensor/check A1-A5, A7, A8.
- FAILED as written: (V) of entry 4 on 128 pairs (+0.30 +- 0.06 per cent, 5.0 s.e.). Read by the rule of entry 20 (b): it
  lies within the coarse-graining dependence of the one-patch reference (D = +0.315 +- 0.018 per cent); the test could
  have refuted that reading and did not. FAILED in its number: tensor/check A6 (leak at the top shell predicted 1e-6 to
  1e-3; the top shell holds axis vectors only, 2e-33; off-axis shells about 3e-8).
- Not judged: A4, the A8 record of k000/k001.
- Not confirmed by a second agent: everything of this part.

### M.4 Process faults of this session (on record)
- My wrapper waited for reading A by testing "not submitted"; local runs read "running", so reading B started early:
  9 cores of this session for about ten minutes (cap 6). A second copy of reading B was stopped and closed as stopped
  (E-20261201-133534-f1d8cab). Waits on runs now test for "completed" or "failed".
- The first cached `nrpic-stage verify` failed on 12 runs left "submitted": the automatic retries of preempted G3 batch
  entries of 2026-11-28/29 (0-8 members each, every member repeated by a completed run). All 12 closed as stopped this
  session (E-20261128-054038-9066caf ... E-20261129-020855-de3a7e8, g3 entry 21 runs); the rerun verify PASSES (cached
  checksums, no rerun; 0 failed checks).
- The finish of the first card run was split into two parallel chains by killing the first chain's shell by PID; the
  running finish completed and its manifest is committed.

### M.5 Gate
- G0, G1, G2 signed (coord/GATES.md). G3 is NOT complete for review: A4 (one item of A13) is not computed, the A8 record is
  not read, EVIDENCE.md is not written, the fresh verifier is not sent, and `verify --full` was not run (cached verify
  only). Everything else of A13 holds: 128 pairs, (V) and (T) stated with errors, A1 gate, Z0-Z2, 4d.4, 4d.5, 4d.7
  reported, slicing limitation stated.
- G2T opened (`stage/G2T/CRITERIA.md`); nothing to judge until core publishes the branch executables.
- Card-hours: none submitted this session. Ran since batch 36 (from the status times, approximate): 51 baseline runs at
  0.035 = 1.8, 31 level-2 runs at 0.038 = 1.2, k000/k001 0.07, cut attempts about 0.1: about 3.2 card-hours; G3 about 11.2
  of the allotment of 60 [JUDGEMENT: sum of status intervals, start-up included].

## N. Batch 48 (2026-12-01 08:32- PST, lead of E): the tensor check, the future-work plan, the audit check; A4 and A8

### N.1 State found
- Worktree clean, 153 commits not pushed (pushed at once). The three helpers had committed everything; their outbox texts
  were drafts (`tensor/check/outbox_draft/`, `future/plan/README.md` Requests): posted as five outbox files (to core and
  orch: tensor-check verdict; to core, kb, orch: future-work plan). Queue: q0137 (T8/T9) submitted as job 6006, pending
  (Priority); it waits on nothing of the worktree. `nrpic-stage verify E-stoch-inf G3 --full` started 08:35 on d8dd7af84.

### N.2 tensor/check (independent check of core's tensor sources)
- Own tools only [VERIFIED by reading]: `tcheck.py` imports `ladder_lib`, `philox_ref`, `tt_power`, `tensor_ref` (all
  Track E's); nothing of `python/nrpic/`; core's analysis scripts not run.
- Numbers written first [VERIFIED by commit times]: predictions entry 3 committed 06:40 before run A (06:42); entry 4
  (06:50) before lists B, C (07:05); entry 5 (06:56) before the card entry; entry 6 (07:18) before lists D, F. Hand-written
  header times of entries 3-4 were wrong and corrected in the journal itself.
- Recomputed by the lead with own code (stage/review48, run E-20261201-164343-354fb19, predictions LR48 first):
  T7 78/78 files and 133/133 record lines identical; T9(c) from the records alone 7.853 at N = 6.00 and 2.056 at N = 0.88;
  rerun of the helper's `tcheck.py lin` for T2: 5.4375e-5 / 3.6471e-6 = 14.91. All three as the helper wrote.
- Failed predictions on record in the helper's journal: T2(a) "<= 3e-5" (5.9e-5); item 3a "the floor does not fall"
  (it grows 5-6 times on 64^3); TESTS failures as written: T1 gt diagonal, T3(i)-(iv), T4 divergence, T5(b) even part,
  T9(c). Not confirmed by me: T0, T1, T3-T6, T10, 3b, 3c (not rerun); the 64^3 mesh pairs (not rerun).
- Decision on the amendments: A1-A7 accepted as dated amendments of TESTS.md, stated as written after the runs; A4's
  20-floor variant not adopted (one E[M] dump fails A4 as amended). G2T CRITERIA state column filled.
- Blocking line for core-v0.11: I agree, none on the processor build. The card build is unjudged: core's q0136 is still
  waiting and Track E's q0137 (T8/T9) has not run.

### N.3 future/plan (decision 0058 item 3)
- Every item F1-F13 states its kind: reproduction against an exact limit or a published number with locator (F2, F3
  first part, F4, F11, F12 first part), comparison with a published simulation (F6 Florio-Shellard 2412.19731, F8 exact
  separate-universe tails), or "new" with the four convergence legs of section 1.2 (F1, F5, F7 extra field, F10 with
  sources); F9 is a measurement (done), F13 theory without a run (kb survey references). Spot checks of locators: PRD_v2.tex
  L587 (future work: USR, PBH, non-linear PGWs) and L711 (RK4 on the stochastic part) say what the plan cites.
- Predictions before runs (entries 1-2 at 06:45-07:00, scan run at 06:45 registered after entry 1); failed predictions
  recorded (F9-P1, parts of P3; MF1 as written). The F9 conclusion (order kept at lambda 0.031-0.061) rests on the scan
  E-20261201-144554-f7a5540 and reading E-20261201-155005-5e56879; not rerun by me.
- Open for the independent reader (decision 0058 item 3): the plan is posted to orch for it.

### N.4 tensor/audit_check (second agent on the audit's amplitude finding, decision 0060 item 5)
- I read the two printed lines myself (2502.06783 main_V2PRD.tex:879-881) and paper B's citation (PRD_v2.tex:486 ->
  Launay2025 = 2502.06783): line 880 evaluates to dk^{3/2} IRFFTN, line 881 to dk^{3/2} (2 pi)^{-3/4} IRFFTN; against
  the normalisation (dk/2 pi)^{3/2} that gives Delta = k^3|f_k|^2/(2 pi^2), line 881 is (2 pi)^{3/4} high [VERIFIED,
  algebra]. The lattice draw (E-20261201-144208-d15fac1) shows 3.9686 per order.
- Wording: the note had to change. "cause open" in the verdict row and "about 3.5 in SR" alone were no longer the full
  record; the note now states the many-mode readings (3.86-4.05), the size of the cited recipe's printed prefactor, and
  that the paper does not state its use (decision 0060 item 5: nothing about the authors' code). The constraint paragraph
  gains the Z4c/BSSN bracket at the raised amplitude. AUDIT.md section 3 got a dated amendment (its [JUDGEMENT] narrowed).
  Rebuilt as R18 (repro/note entries 30-31).

### N.5 G3 items closed this session
- A4 (g3 entries 22-23, E-20261201-164232-8de7071): unit map written first and verified on the box means; state variance
  +0.303 +- 0.060 per cent (d phi), +0.288 +- 0.060 (d varpi), equal to the (V) excess: the excess is in the state.
  A8 record: rms(alpha - 1) 2.8e-6, H int(alpha - 1)dt 5e-5 sigma_lin. All predictions of entry 22 held; entry 4's
  skewness bar failed for d varpi as entry 22 expected.
- (V) stated per ruling 0060 item 3 in EVIDENCE.md and the note: failed as written (+0.30 +- 0.06 per cent, 5.0 s.e.),
  with the reference's own coarse-graining dependence (+0.315 +- 0.018 per cent, R39) beside it.
- EVIDENCE.md written; note run_all R18 on 128 pairs.

### N.6 Not confirmed by a second agent
- A4 and the A8 record (this session's); the R18 ledger rows. They go to the fresh G3 verifier with the rest of A13.
- Addendum: note Fig. 16 (G3 ladder) showed level 2 as queued; fixed in R20 (E-20261201-170730-6636364). R19
  (E-20261201-170354-cb45f84) ran unchanged sources after a failed edit and repeats R18 (repro/note entry 33).

## O. Batch 49 (2026-12-01 10:46-11:30 PST, lead of E): the plan review, q0137, the first round, the note

### O.1 future/plan_review (helper, independent reader of future/PLAN.md; decisions 0058 item 3, 0061 item 5)
- Package committed by the helper (README, REVIEW.md, JOURNAL.md entries 1-2, scripts/review_calcs.py; runs
  E-20261201-172622-d5abb35, E-20261201-172723-dd0d08d, completed). Nothing stranded. Predictions committed before its
  runs (ef8889520); three failed predictions on record (P-A3 static leak against the evolved one; P-B2 sampling
  overstated; P-D3 the budget sum, rounding).
- Checked from artefacts with my own code (stage/review49/lead_check49.py, run E-20261201-185650-d54361a, predictions
  LR49 before the run): B1 (Dxx against Dx Dx: 7/560 theta^8, power 2^12 per doubling; 4084, 4047, 3904 at kh 0.1, 0.2,
  0.4) CONFIRMED; B2 sampling (19 of 32 shells above 1 per cent at 256^3 with 4 seeds; 8.65e-12 for all to pass)
  CONFIRMED; B2 STOLAS sigma (0.0685, 0.0319, 0.0809; 0.095 at k_max 21.8 k0) CONFIRMED; B3 (coasting/Delta phi 4.19e4,
  419, 13.2; equality at eps 5.70e-12 with P_zeta 0.222) CONFIRMED; B4 (3.47, 4.16 e-folds) CONFIRMED. My own failures:
  round-off of my symbol evaluation at theta <= 0.025 (a test defect), and the STOLAS maximum at 3.14 k0 where I
  predicted the plan's 3.07 (the plan is corrected). Figure fig_review.png of the helper looked at: panel (b) shows the
  same round-off point at the smallest kh.
- Not confirmed by me: B5's Monte Carlo numbers (M3, M7), S7's budget sum. B5 concerns core's slot 8, which core has
  already written (inbox 2026-12-01 18:26Z, 18:45Z); Track E applies B5's tests in its independent check (outbox
  multi-field-check-plan). Nothing WRONG found in the review.
- What the track does: PLAN.md section 6 (A-B1 to A-B5, S1-S9, A-order), earlier wording kept, inline pointers dated.

### O.2 q0137 (T8/T9 at 128^3 on the card build, before core's q0136)
- Closed (job 6006 COMPLETED, 6 min 22 s, 0.11 card-hours, 8.55 GB checksummed). Read with t8card.py (new; the lin
  reader extended to nmax2 = 1024) and tcheck.py t9, run E-20261201-185141-cfbc687; figures fig_t8card, fig_t9 looked at.
  T8(a), T8(c), T9(b) held; T8(b) 7 of 854 shells beyond 3 sigma (prediction "about 2" failed; none beyond 5); T9(c)
  failed as written (H 29.1, M 9.26) and M fails A7. Recorded in tensor/check entries 13-14, stage/G2T.

### O.3 First round and the note
- future/round1: decks without the tensor keys (release refuses unknown names), smoke S0 held on the release processor
  build (E-20261201-190001-7106d73), predictions entry 1, queue q0146-q0149 (2.1 card-hours requested, about 59 GB).
- Note R21 (E-20261201-190515-3c07e93): ruling 0061 item 2 wording; Sec. VII tensor sources; ledger table; predictions
  of entry 35 held; 39 pages, 4.8 MB (ghostscript /default; /prepress grew the file). Pages 1, 18, 19 read.

## P. Batch 52 (2026-12-01 14:11- PST, lead of E): the G2T verifier, the several-fields check, Round B

Packages finished since part O: `stage/G2T/verifier` (fresh verifier of G2T, batch 52 helper; commits 596133514 to
38d77fb14, all committed and pushed before this session) and `future/mf_check` (independent check of
`core/multi-field`, batch 51a helper). The worktree was clean at the start; nothing stranded.

### P.1 stage/G2T/verifier (VERIFIER.md)
- Rerun from its registered outputs: the decomposition of the inflection deck (`scripts/u3.py` on run
  E-20261201-211309-cf82fa8) as run E-20261201-222615-0a66cab: `u3.json` byte-identical to the verifier's
  (E-20261201-220828-3766d85). Numbers read from it: record ratios M 2.056 (N = 0.88), H 7.85 (N = 6.0); at
  t = 0.54 even/odd 3.73, rms dM(1/2)/rms dM(1) 0.2705, correlation of the tensor-only M with the even part
  0.99998, rms dM/rms(qh At) 3.2e-6; the release's records equal the branch's (U32S, U32T). CONFIRMED.
- Figure `fig_u3.png` (rerun copy) looked at: panel (a) the record ratio peaks at N ~ 1-2 and rises with the mesh
  (32^3 to 64^3), panel (b) the even part sits on the tensor-only curve and above the odd part from t = 0.5 to 7,
  both meeting a floor near 5e-15 after t = 8; panel (c) the half-amplitude ratio sits at 0.25 for 0.5 <= t <= 5
  and rises to 1 after t = 6 where dM reaches its floor. Consistent with VERIFIER.md section 3; the ratio test is
  meaningful only while dM is above its floor (A10 says "at those dumps").
- Compared with the prediction written before the runs (verifier JOURNAL entry 3): recorded there; the verifier's
  own failed predictions (the eps2 sign of the header, the scale of A5) are on record in its journal.
- Not confirmed by me: section 1 rows other than T9(c) (T1, T3, T10 readings); they rest on its runs 211941 and
  212203, which I did not rerun this session.
- WRONG: nothing found. NOT CONFIRMED / weak: A2's margin (1.763 against 2), A6's missing s^2 pair, A7-M without a
  mechanism, two undefined readings (T10, the scale of A2/A5/T4).
- What the track does: TESTS.md A8-A10 (batch 52): T10's reading fixed, the scale removed from the t = 0 clause, A7-M
  replaced by A10 (mechanism: second order, tensor-only, mesh-independent), A6's s^2 pair queued (q0150, member
  USR128Tq); CRITERIA.md gets the verifier's verdicts and the claim/no-claim lists (section "Claims of G2T");
  the eps2 sentence requested from core (outbox interface-sentences-eps2-mf-keys).

### P.2 future/mf_check (CHECK.md)
- Rerun from its registered outputs: the slice test (`mfcheck.py slice`, deck S2) as run E-20261201-222616-0bd9323:
  `slice_S2.json` byte-identical to the helper's (E-20261201-192843-69d6fdb): code's odd H 1.6e-9, odd M 7.0e-10,
  spec form 0.20 (H) and 0.22 (Psi per mode), core's Psi per mode 8.0e-13. CONFIRMED: core's slice satisfies the
  linearised constraints on a turning trajectory and the specification's does not.
- Figure `fig_slice_S2.png` looked at: panel (a) the spec slice's residual falls from order 1 at |n| = 1 to 1e-8 at
  |n| = 6, core's sits at 1e-10 to 1e-11 at every shell. Panel (b): the dumped Q_1 deviates from the reference by up
  to 2e-3 at |n| = 6 (Q_2 by 1e-4), larger than CHECK.md 2a's "at most 1.5e-4 for all shells" (a different run,
  E-20261201-194104-85dde1e, and reader). NOT CONFIRMED as stated; not blocking (the slice criterion M9 is on Psi
  and H); the next session reads both runs' Q per shell side by side and says which number holds at t = 0.
- WRONG: nothing found. The check's own failures as written (M1's bound, the decoupled control's threshold, the
  order of the At_ij path difference) are recorded in CHECK.md 2b.
- What the track does: amendments A1-A7 accepted into `future/plan/mf/SPEC_MULTIFIELD.md` section 8 (dated; sections
  0-7 kept); requests (1), (2) of CHECK.md section 6 posted to core.

### P.3 The lead's own work this batch
- G3: the full checksum pass (PID 2835876) was still running at 14:27 PST; see JOURNAL.
- Round B (future/round2, JOURNAL entry 1): q0150 E-t128-mech queued (A10 on the card); the repeat of q0146 not
  queued (same binary as the release's card executable by sha256; ruling requested); F6/F10 deck built from the
  published set-up (run E-20261201-222015-dac98ab), queued only after its amplitude is fixed (entry 2).
- P.2 addendum (14:45 PST): the Q_1 question is settled from the registered output of E-20261201-194104-85dde1e
  (`cross_S2.json`, read directly): CHECK.md's "at most 1.5e-4 for all shells" is the power-weighted deviation over all
  modes (`Q_dev_all`: 2.7e-10 at t = 0, at most 1.49e-4 for field 2 at t = 3.0), not a per-shell maximum. Per shell
  the relative deviation reaches 3.0e-3 (|n|^2 = 32) and 1.9e-3 (|n|^2 = 36) at t = 0, on shells the slice window
  still suppresses, which is what panel (b) of fig_slice_S2 shows. CONFIRMED with that reading; CHECK.md's sentence is
  ambiguous (it should say "power-weighted over all shells"), not wrong. Nothing for the track to do beyond this note.

## Q. Batch 54 (2026-12-01 15:52-16:09 PST, lead of E): the G3 fresh verifier, the G2T signature (decision 0065)

Helpers whose work is reviewed here: the fresh verifier of G3 (batch 53; `stage/G3/verifier/`, runs
E-20261201-230955-627cf32, -232801-d2ee631, -234450-f747891, -234650-5dc8b71, -233212-8685893) and the gate review of
G2T (batch 53; `stage/G2T/GATE_REVIEW.md`, run E-20261201-230809-689017e). Both committed and pushed their own files;
nothing stranded (git status clean after `git merge main`).

Q.1 Confirmed by me from the artefacts (not from the reports):
- The sum behind ledger row 163: `g3/pairs_g3.py` divides by `linear.var_lattice_Ne` of the reference (line 172), the
  reference's linear lattice sum at N_e, as the verifier says; the box's own lockstep sum at N_f gives 1.00151 in its
  run. Row 163 now names it (note R22).
- The verifier's objection to "lies within": the paired run's own values in `r39/r39.json` of E-20261201-134431-f4001b0
  are 0.996836, 0.997205, 0.999982 of the lattice sum at sigma = 0.01, 0.05, 0.1, and the boxes stand at 1.00157 over
  the same sum (pairs.json): the widest window stays below the lattice. The pre-run rule holds only for the composite
  reference (pooled 8e6 at 0.01 plus the paired change). Text qualified (note, EVIDENCE, OPEN).
- The mesh dependence as the verifier's JSON states it: `resolution_amp.json` E = 2.7134e-3 (128, s = 1), 2.1624e-3
  (160, s = 1), 2.6490e-3 and 2.0980e-3 (s = 1/2): both steps 5.51e-4; fig_resolution_amp.png looked at (two parallel
  lines in s^2, 0.55e-3 apart). fig_v_variance.png looked at (pair scatter about +0.30 per cent; the reference ladder
  0.01 / 0.05 / 0.1 and the unpaired 0.1 beside NR).
Q.2 Not confirmed by me: the mesh dependence itself (I read the verifier's JSON, I did not recompute var/lattice sum
from the 160^3 dumps); the paired mesh set queued this batch (q0152-q0154, g3/JOURNAL entry-24) measures it on four
seeds and three meshes. The 1.12 per cent of level 2 (row 177) is the verifier's number; the note now says 1.1.
Q.3 What the track does with each finding of the verifier: (V) reproduced and failed: stated as failed, no statement of
agreement, disagreement or cause (0065 item 4(a)); "lies within": qualified; row 163: named; "one per cent": 1.1;
mesh dependence: stated beside (V) and R39 and measured next (q0152-q0154); rows 180-182 and V4 not checked by it:
listed as a reservation in CHECKLIST C17 and OPEN.md; the note's sentence on the box correlation of field and
momentum (3e-6) rests on the lead's A4 run E-20261201-164232-8de7071 only, said so in the note.
Q.4 G2T (signed with reservations, 0065 item 1): the review's refinements of the claim list are in CRITERIA.md (last
section); its carried items and the six points of 0065 item 3 with owners in the new `stage/G2T/OPEN.md`; the note's
tensor section follows the claim list (release, T8(b) failed as written, the momentum residual measured not derived, no
twin ratio, the four steps before a non-linear statement); the field the derivation must predict posted to core
(outbox 20261202T000626Z__to-core__measured-momentum-field-u32to.md).
Q.5 Defect of mine found and fixed: two journal headers carried a time written ahead of the clock (repro/note entry
37, g3 entry-24); corrected in follow-up commits to the times of writing (15:56, 16:04 PST).

## R. Batch 56 (2026-12-01 21:34-22:10 PST, lead of E): owed items of decision 0066 item 3

No helper package finished since batch 54; the gate review of G3 (stage/G3/GATE_REVIEW.md) is the artefact this
session acts on. Each finding and what the track did:
- F1 (intro states a variance disagreement): CORRECTED. main.tex result (v) now says tail shape within the errors of
  the reference on one 128^3 mesh, shared end-surface map, a null result of stated precision, variance criterion failed
  as written and the variance not compared. Page 2 of the R23 PDF read.
- F2 (Sec. "Tail statistics" says the comparison tests the separate-universe picture): CORRECTED. The opening says
  both sides take the same separate-universe step after N_f; a new paragraph gives the review's R2 decomposition
  (map alone 0.0206, the state's share 0.043, reach 0.0026 = 13 per cent) and R3 (one quadratic coefficient), each
  number in a new ledger row from review_g3.json of E-20261202-002155-26bd4c4 (read by me, values as quoted).
  Page 14 read. The abstract carries the same narrowed claim in one sentence (no mathematics, checker 2.5).
- F3 (stale C2 line): CORRECTED in CHECKLIST.md.
- F4 (stale STAGE_REPORT): regenerated; every checklist item PASS; the report verdict stays FAIL only because its verify (d368bf1) predates the merge of main. A cached verify started this batch outlasted the session and was stopped without writing; rerun owed (HANDOFF).
- F5 (two numbers without rows): CORRECTED. Rows: level-2 rms change of zeta per box over the linear width, 0.0484 to
  0.0493 over 32 boxes (level2.json of E-20261201-134431-f4001b0; I recomputed min and max from the file before the
  run: 0.048377, 0.049317); one minus the field-momentum correlation, 2.94e-6 boxes, 2.92e-6 one patch (a4.json of
  E-20261201-164232-8de7071; the box value is the mean over pairs, g3/a4_state.py line 164). The text's "moves the
  field in every cell by five per cent" now says what is measured (rms over the cells of the change of zeta).
- F6 (reviewer's checks in the Check column of rows 180-182; estimator named in rows 162-163): NOT DONE this batch
  (the caption says the column cites the fresh verifier; mixing sources needs a caption change). Carried in HANDOFF.
- F7 (summary asks how level 2 changes the tails): CORRECTED (16-pair answer and what remains).
- C9, C15: DRAWN with paperfig (schem_params.py new; schem_architecture.py, schem_timeline.py redrawn); renders read
  at full size before the run; Figs. 27-29 of the note.
Run R23 E-20261202-053925-9f05fd2: every prediction of repro/note entry 39 held (entry 40). Checker: no new kind of
hit except two decimals in the new paragraph (4.3, kept: they are the review's numbers with rows) and the abstract
mathematics, removed.
Card runs: none of q0147, q0148, q0150-q0154 has ended (q0147 job 6049 pending at 21:34; the others waiting), so
nothing was closed or read; decision 0065 item 3(c) and (e) wait for q0150 (A10) and the q0150/q0151 dumps.
Release core-v0.12 is not on main (no tag; CLAUDE.md names v0.11), so no 256-cell deck was written.

## S. Batch 59 (2026-12-02, lead of E): eight helpers, q0147 and q0148, the queue order, the note

Six helpers of the first stage finished and are reviewed here from their artefacts; two (future/f7, kick2/dn_pairs) run
beside this session in the second stage and are not reviewed (their directories hold only their first entries; the
next lead reviews them). Method per package: (1) was each prediction committed before its run: the first JOURNAL
commit against the first `register` commit of the package (git log times); (2) does each claim carry a run id; (3) one
number recomputed or read back from the registered output by the lead, and one figure looked at.

| Package | (1) prediction first | (2) run ids | (3) lead's own check | Verdict |
|---|---|---|---|---|
| kick2/check | yes: derivation and predictions 3eb43ab1e (01:07:32 PST) before its first run E-20261202-091207-0a2afdd (registered 01:12:08) | every row of CHECK.md | recomputed with my own lines from the dumps of E-20261202-091559-2fd48c7: rms of the even part of K, option on over off, 13.09, 8.02, 8.51, 6.79 at t = 0.54, 1.03, 1.52, 2.01 (CHECK.md row 15: 13.1, 8.0, 8.5, 6.8) | CONFIRMED (that row); the rest read, not recomputed |
| repro/gaps | yes: cd1961868 (01:02:19) before E-20261202-090222-cd19618 (01:02:23) | every row of RESULTS.md and ledger_rows_gaps.csv | recomputed the 68 per cent half-width of delta phi/phi_b at N = 2.072 for seeds U3-U9 from their dumps with my own code: 5.804, 6.002, 6.395, 7.813, 5.989, 6.821, 5.797 e-6 against the helper's 5.806, 6.003, 6.397, 7.814, 5.990, 6.822, 5.798 e-6 (2.5e-4 relative, the background definition) | CONFIRMED; C2 and C4 refuted as written and kept on record |
| future/f4 | yes: 3f91cfa00 (01:05:58) before its runs | yes | read back ratio_late 1.000468 (64^3) and 1.000257 (32^3) from f4_zeta.json of E-20261202-121930-bd96bc7 (journal: 1.00047, 1.00026); `fig_f4_paired.png` looked at: paired leg below 1e-2 at every shell, falling with the mesh | CONFIRMED |
| future/f8 | yes: 4c05fc062 (01:11:32) before E-20261202-091135-4c05fc0 (01:11:35) | yes | `fig_read_tilt.png` looked at: box exits follow both one-patch references; the mean momentum-constraint ratio <|M|/[M]> starts near 0.8 and falls to 1e-2 (the helper names it in its core request item 4) | CONFIRMED as a design; the flat-well fault and the initial momentum residual go to core (outbox) |
| future/f11 | yes: 4fc4af702 (01:16:16) before E-20261202-091726-4fc4af7 (01:17:26) | yes | read back P32L.json of E-20261202-094141-276887a: psi = -R^NR per cell to rel 1.04e-4 at the slice matched to a dump (1.0308); at unmatched slices 0.10, 0.03, 0.01 (different times, as COMPARE.md says "at the dump times") | CONFIRMED as worded; 13 refuted predictions kept |
| future/f12 | yes: d0f51fc8b (01:08:24) before E-20261202-091151-a631058 (01:11:51) | yes | `fig_turn_TQ.png` of E-20261202-094237-c2a5f8d looked at: the mesh's T_RS per shell on the own integration (dev_T_RS of order 1e-6 in turn_TQ.json) | CONFIRMED |
| future/f7 | running in this stage | - | - | not reviewed |
| kick2/dn_pairs | running in this stage | - | - | not reviewed |

Findings and what the track does:
- S1 (lead's reader defect, fixed): `future/round1/scripts/f1pair.py` asked for gt_xx; the release dumps name the
  conformal metric gxx (failed read E-20261202-124725-7b191e7, kept on record). Fixed to read either name; the read
  E-20261202-124838-841cc95 used the fixed reader.
- S2 (failed prediction, lead's): F1-a1 in USR (round1 entry 4): induced part does not dominate at 128^3 beyond |n| ~ 8.
  Recorded; PLAN.md A-F1; the 256^3 pair with a prediction written first (round1 entry 5).
- S3 (failed prediction, lead's): F3-c at N = 6 (1.83 > 1.2) and its non-discriminating seed clause. PLAN.md A-F3.
- S4 (f8 request to core, forwarded): the homogeneous momentum leaves its free decay in an exactly flat table potential
  with no noise, and with kicks the fields become non-finite and the processor run faults (minimal deck
  `future/f8/inputs/f8l32_s0.1.athinput`); the tilted deck's slice starts with <|M|/[M]> = 0.8.
- S5 (f12 amendments of SPEC_MULTIFIELD): accepted (PLAN.md section 8). (f4, f11, f8 card budgets): accepted with the
  conditions of PLAN.md section 8.
- S6 (repro/gaps' requests): RESULTS.md adopted as the verdict table; `note/note.patch` applied, its ledger rows added
  through ledger.py (note R24, E-20261202-125600-2fb4d49, repro/note JOURNAL entries 41-42); the AUDIT.md section 1
  rows are closed by repro/gaps entries 2-4 and 6 (not edited in AUDIT.md this session: the next lead).
- S7 (card entries): none entered (four of this owner waiting: q0151-q0154; q0150 pending in Slurm). The order is
  `future/QUEUE_ORDER.md`.

## U. Batch 66 (2026-12-02 17:21- UTC, lead of E alone): five helpers, the knowledge base's answers, four cards, the record of 0065 item 3

One number per package recomputed with the lead's own lines from registered outputs: run E-20261202-173722-bc6682d
(`stage/review_b66.py`, `fig_review_b66.png` looked at).

| Package | Claimed | Recomputed (own lines) | Verdict |
|---|---|---|---|
| future/f7 (R1, E-20261202-130356-ab71a7a) | f_NL of zeta 0.011074, chi^2 120/128 | inverse-variance mean of the 129 per-configuration values 0.0110737, chi^2 120.34/128; 0.99959 of (5/3) a_zeta | CONFIRMED |
| kick2/dn_pairs (results/dn_pairs.json) | skewness on - off +3.442e-7 +- 0.061e-7, 1.28e-4 of itself | from the eight per-seed values: +3.4419e-7 +- 0.0605e-7, 1.2811e-4 | CONFIRMED |
| tt2/check (R5, E-20261202-144010-09dd8cd) | SR32 Q4 at the end, from t = 0: d = 8.5e-4 | d 8.517e-4, rho 0.99999966, ratio 1.00023 from sr32.npz | CONFIRMED (the from-t = 0 value; the table's main 1.9e-4 is from the second dump) |
| future/f1_kernel | flat-spectrum Q(1) = 0.8222435635 (KT 0.8222) | own quadrature written from the standard Kohri-Terada form: 0.8222435622 (two grids agree to 1e-10); 1.6e-9 relative | CONFIRMED |
| kick2/family_check (fig/members_summary.json) | {k, time} 3.67e-4 apart; span 2.86 per cent | time - k per seed / a_zeta: 3.665e-4; (pi - flow)/a_zeta 2.856e-2 | CONFIRMED |

What each package establishes and what the track does with it:
- **f7**: estimators verified on planted maps (T1-T10); G3 zeta local f_NL 0.011074 +- 0.000009 (pair s.e.), local in
  shape; the state's part (-0.000505) depends on the completion (decision 0069). F7-a holds with mirrored pairs only
  (unpaired fails narrowly at -2.06/-2.1 s.e., a shared null fluctuation): accepted as written. CARDS.md: no entry
  proposed. The sharp-end f_NL = 5/2 comparison is quoted only as "226 times smaller", not as a test.
- **kick2/dn_pairs**: the two-member bracket of decision 0074 item 2, now superseded as the bracket by family_check
  (decision 0075 item 1(a), 0076 item 2); its 128^3 set (12 members, 0.75 card-hours) stays approved after q0156.
- **tt2/check**: decision 0075 item 3 adopted it; its two changes travel with every citation (record below).
- **f1_kernel**: kernel verified; the non-Gaussianity sentence is AMENDED per decision 0076 item 3 (below). Its
  numbers may be quoted after this review (decision 0075 item 4 asked a second agent to check the kernel script: this
  lead's own quadrature of Q(1) is that check for the kernel; the band-truncation numbers 0.79-0.24 rest on its
  script, read, not recomputed).
- **kick2/family_check**: section 8 is the sentence the note now carries (decision 0076 item 2).
- **kb lead_b63** (TRACK_E_ANSWERS.md, origin/kb/main): FS units (m_pl full, eps "2e-3" is not eps, A = 1 a lattice
  convention 3.0e-4 of the vacuum, compare at equal sigma_h); PyTransport two-field parameters; quadratic curvaton
  f_NL; the Artigas anisotropic constraint in the code's variables. USED: q0151 read at equal width (round2 entry 5);
  the rest go to F12, F7, F3 when those packages resume. Not recomputed here (the kb's run kb-20261202-123256-f58e3a9).
- **kb lead_b65**: 8/15 is a property of Pi-Sasaki's original narrow-peak formula; their broad-peak flat limit 0.783 is
  4.8 per cent below KT's 0.8222 (our Q(1) above agrees with KT); the IR coefficient slip L759 vs L537-541; the complete
  non-Gaussian terms of ALW (hybrid alone does not bound the correction: AMENDMENT below); Tada-Vennin cell-scale zeta
  for F8; STOLAS's noise stop and phi0 for F4. USED in the f1_kernel amendment and in F8/F4 plans.

**Cards read this session** (all four closed, figures looked at): q0150 (round2 entry 5: P1, P2 hold; A10(a)-(c) hold to
t = 5.2 and fail at the last two dumps where dM is at 2e-14-7e-14 absolute; P6 fails at the end; P7 not read), q0151
(round2 entry 5: Q1, Q2, Q3b hold; Q3a, the 1e6 clause of Q4 and Q5 at A = 1000 fail; F6A1000 violates the Hamiltonian
constraint at 19-36 per cent, so its excess power and skewness are not attributed to physics), q0152 and q0153 (g3
entry 25: P24-1, P24-2 hold, p = 5.54 on two seeds; (V) statement below). Card-hours 1.77.

**The record for decision 0065 item 3** (decision 0074 item 4(a), 0075 item 3):
- (a) derivation predicting the momentum-constraint field cell by cell: MET (kick2/check, decision 0074 item 1).
- (b) effect on the second-order TT field: MET for the scalar sector at noise level 0 on 32 and 64 cells and the one
  both-sectors pair: the kicks have no second-order TT part (tt2/check section 1, read) and the even part of sign
  pairs equals the reference to 1-3e-4 (Q4) (tt2/check CHECK.md section 2, R5).
- (c) induced TT power separated from the first-order leak: MET in the same scope BY SIGN PAIRS (the even part has no
  first-order leak; decision 0074 item 4(c) replaced the amplitude rule). Two meshes: 32 and 64 cells on processors;
  the production meshes (128, 256) are not covered (the 256^3 sign pair q0169/q0170 is queued).
- (d) gauge statement: MET with tt2/check's change: the field is geodesic slicing, linear in the metric; the Poisson-
  gauge value on |n|^2 > 16 carries the lattice form ambiguity of the map (0.15-0.6 per cent of X; 6e-3 on the higher
  shells of 32 cells per decision 0075 item 3).
- (e) mechanism run q0150 judged: DONE this session (A10 holds while the signal is above 1e-13; the late dumps are at
  the rounding level of the card); T9's anisotropic remainder NOT run (not claimed).
- (f) same derivation for the scalar kick: MET (decision 0074 item 1).
The citation carries both changes of tt2/check section 7: the reference leaves out the stencil leak of the second-order
conformal factor (2e-3 floor on 16 < |n|^2 <= 64 in the inflection deck), and the two lattice forms of the Poisson map.
The sentences of tt2/check section 7 that may be used: item 1 (with its change), 2 (with its change), 3 (numbers
reproduced at t = 5.89 only), 4 (1.6-4.0 per cent), 5, 7 (with its change); not 9, nor the NOT SHOWN parts of 3, 4, 6.

**The bracket of the second-order completion** (decision 0076 item 2), in the words of family_check CHECK.md section
8: proper time against equal e-folds 1.3e-4 and 5.0e-4 of the local coefficient (and skewness), 3.7e-4 apart; the
constraint-only family 2.9 per cent; level 2 of P1 4.4e-3; conditions: 32^3, band |n| <= 8, three seeds, one for level
2, field momentum as carrier, background coefficients for the first two numbers.

**The f1_kernel sentence on non-Gaussianity, amended** (decision 0076 item 3; kb lead_b65 a4): "The hybrid term at the
G3 maps' f_NL changes the induced spectrum by 7.9e-4 at its peak; the complete local non-Gaussian terms of the same
order (Adshead, Lozanov and Weiner) show that the hybrid term alone does not bound the correction, so no size beyond
that of the hybrid term is stated." Replaces "of the same order, a^2 times Delta times order-one integrals".

**Findings on record**: q0151's F6A1000 starts on a slice whose background ignores the tensor energy (rho_gw/rho_b =
0.23): a request to core (outbox). mech.py and fs_read.py are the lead's readers; the first q0150 read failed on a reader
defect (kept). No helper package is rejected.

## V. Batch 70 (2026-12-02 13:56- PST, lead of E alone): repro/seeds, the kicks-off member, q0154, the draws, the package rebuild

**repro/seeds** (helper package of batch 64; README, JOURNAL entries 1-4, results, figures). One number recomputed with the
lead's own lines from the registered dumps (run E-20261202-222931-afb3a48, `stage/review_b70.py`, reader
ladder_lib.read_dump and a hand-written type-7 quantile, not the package's amp_rows/np.percentile;
`stage/review70/fig_review_b70.png` looked at):

| Claimed (seeds60.json) | Recomputed | Verdict |
|---|---|---|
| fifty new seeds, delta phi/phi_b half-width at dump 8 (N = 2.07): mean 6.746e-6, sd 0.724e-6, min 5.50e-6 (U51) | mean 6.7464e-6, sd 7.2325e-7, min 5.4962e-6 (U51); every seed equal to the package's value to 6.7e-16 | CONFIRMED |
| r = 0 of 50 below P1's value over (2 pi)^(3/4) (5.207e-6) | 0 of 50 below 5.2067e-6 | CONFIRMED |

Also looked at: `fig/fig_seeds60.png` (P1's value left of every seed in the ECDFs of the primary row and of J; the
Gaussian field's tail), the byte checks of entry 3 (A and B hold), the decision rule of entry 1 written before the runs.
Not recomputed: the Gaussian-field tail probabilities (grf_tail.py; quoted as the package's, the rank test is the
verdict's number). Applied: `patches/RESULTS_B4c.patch` (repro/gaps RESULTS.md row B4c and its bullet),
`patches/note_B4c.patch` (Sec. III E paragraph, Discussion sentence, Table IV row), the eight ledger rows (the two
ten-seed width rows they supersede removed from `repro/gaps/note/ledger_rows_gaps.csv`; the delta K peak row kept).
R26 E-20261202-222958-620db5a (244 rows), R27 E-20261202-223638-399c887 (245 rows with the kicks-off row), compile
E-20261202-223819-38f7569 (45 pages, 0 undefined; pages 6 and 26 read). Verdict on the package: its result stands as
decision 0079 item 4 records it. Nothing WRONG found.

**The kicks-off member** (decision 0079 item 4; repro/seeds entries 5-6): run E-20261202-220138-4a0a2fc, reading
E-20261202-223600-c76996d. The lead's prediction (w_off/w_on about 0.2) is REFUTED: 0.70-0.78 in the five early rows;
the initial slice carries 49-60 per cent of the early variance, more than P1's deficit (34-45 per cent), and both fall
with N. Both candidate causes act through the slice and are of sufficient size; the run cannot separate them; no
cause named. Recorded in the note (one sentence, one ledger row).

**q0154** (third mesh of the variance set): closed (E-20261202-145133-438f4f2), read with entry 25's reader
(E-20261202-222926-1bb3c8e); P24-1 to P24-3 hold on four seeds, p = 5.543; entry 26 holds; (V) restated in
stage/G3/OPEN.md (batch 70 update) with the mesh dependence in numbers and without a cause.

**Draws** (decision 0080 item 2(d); draws/JOURNAL entries 1-2; stage/DRAWS.md): the lead's own package, run on
processors (17 members, 5 cores, 9 min each; readings E-20261202-223858-697c3bf, E-20261202-225200-f7f7997;
`draws/fig/fig_draws.png` looked at, panel (d) plots half the variance, recorded). D1 holds (the pair members are
byte-identical across executables, so the comparison mixes no build), D3, D4, D6 hold; D2 and D5 failed as written
by 2.45 and 2.85 s.e., not refuted; an isotropic box-mean residual of M at late times in both ensembles was not
predicted (posted to core). Not checked by a second agent (decision 0009: a second agent should check DRAWS.md before
the note cites it).

**Package rebuild of the large-NG table** (decision 0080 item 3; sigw_prep entries 7-8): tree-level peak 9.970e-4 at
4.2181 k_ref against the package's 9.948e-4 at 4.2181 (+0.22 per cent): the package's joins and anchor reproduce its
spectrum without a fitted width or a rescaled V. Tables and _pkg decks committed; no simulation run.

Gate status after batch 70: G0, G1, G2, G2T (first order), G3 (narrowed) signed (coord/GATES.md); no package is
offered for a new gate. Card-hours this session: 0.

## W. Batch 75 (2026-12-04 11:44-12:30 UTC, lead of E alone): the 256^3 sign pair, the draws check applied, the Delta lists

No helper ran in this batch; the one finished package to review is `draws/check` (batch 74, second agent of the
two-draw ensemble). Gates G0, G1, G2, G2T and G3 are signed (`coord/GATES.md`); G4 has not started
(`stage/G4/PLAN.md`), so no stage package was collected or verified this batch.

### W.1 draws/check (CHECK.md), checked from its artefacts
- Recomputed from `draws/check/results/vzeta.json` (run E-20261203-223350-ed897b0) with my own script
  (`stage/review_b75.py`, run E-20261204-120607-ee229ba): mean paired difference -2.969 per cent over 8 seeds, derived
  per-seed sd 3.774 per cent (observed 3.427), derived s.e. 1.334 per cent, z = -2.22, two-sided p = 0.026. CONFIRMED:
  "2.2 s.e., not 2.45" (the batch-70 2.45 used the observed sd).
- The derivation's agreement with core's and the source table (section 3) were neither re-derived nor re-read
  against the source by me. NOT RE-CHECKED by me either: the Monte Carlo (E-20261203-222116-6e4a389) and the 50 processor members. What the track does:
  relies on the second agent for these (that is its role, decision 0086 item 3 accepted them).
- Findings applied: F1 (wording) in `stage/DRAWS.md` (derivation paragraph, rows 2, 7, 8, 13 and the reading); F2, F3,
  F4 are core's and are posted to core this batch. The row-by-row marks of CHECK.md section 5 are now a column of
  DRAWS.md; one row added (odd-derivative tensor bilinears, the check's tensor runs).
- Prior work (decision 0086 item 4) cited in DRAWS.md for F1's mechanism and in the note (section "What selects the
  second-order kick") for F2's general form: seven references added, note recompiled (E-20261204-115606-a0fb88c, 45
  pages, no undefined citation; page 21 looked at).

### W.2 The lead's own work
- q0169/q0170 closed (E-20261203-230847-1d537e6, E-20261203-075439-80616ef). Reader `future/round1/scripts/pair256.py`
  tested on synthetic dumps first (E-20261204-115336-33314b7: T1-T4 hold to 4e-14), then read
  (E-20261204-115347-ede0262): round1 entry 6 (a)-(d) HOLD as written; (c) at 4e-4 against 10 per cent allowed; (d)
  crossover 23.5 against about 11 at 128^3. Recomputed independently of the judge's json by `review_b75.py`: (c) max
  4.03e-4 and (d) |n|^2 = 553, the same. Not done: a second agent's read of the pair (the claim is the track's
  scouting reading under decision 0074 item 4(b); a note sentence waits for it).
- `future/delta/`: decks, smoke (E-20261204-120007-b8af249: the draws x consistent-kick combination starts on v0.13,
  never run before), lists (E-20261204-120301-f804cc1), memory fit (E-20261204-120352-9b9e4da), PLAN.md. Every
  prediction (entries 1-3) held.
- Failed or open: none of this batch's predictions failed. Open from earlier: the 2.2-s.e. variance deviation (24 seeds
  approved, not run), the isotropic late M residual (core's list), the slice question (repro/seeds entry 6), (V) steps
  2-3, the note's sentence "A 256^3 sign pair ... is queued" (now read; a ledger row is owed before the note says so).

## X. Batch 77 (2026-12-05 16:03- UTC (`date`), lead of E alone): check256 reviewed, the four wordings, the second amplitude

### X.1 check256 (helper of batch 76; future/round1/check256/), from its artefacts
Predictions before my reruns (committed 16:14 UTC):
- (X1) `check256.py read` rerun with the package's own command (README "How to rerun") on the same four dumps, 4
  threads: every verdict of `check256_summary` equals that of E-20261204-134902-94ecb55 ((b) minimum 61.62 at n2 =
  940, median 1536.4; (c) largest 4.027e-4; (d) n2 = 553; (f), (g)), and every row with |n|^2 <= 1024 equals the
  committed row to 1e-10 relative (same code and inputs; only the FFT threading can change the rounding). Refuted by
  any changed verdict or a row difference above 1e-8.
- (X2) `check256.py selftest --real` on ONE member (the last dump of USR256P): the package's reader is bit-identical to
  `nrpic.scalar_field.read_dump` on all sixteen variables of that 256^3 dump, and the synthetic checks hold as in
  E-20261204-134422-0b9af65 (E, O, A128, B128 to 1.4e-11). Refuted by any byte difference or a synthetic check failing.

Outcomes:
- (X1) HOLDS. Rerun E-20261205-161620-ef3e059 (the package's command, 4 threads); comparison
  E-20261205-162019-1649c24 (`stage/review_b77_x1.py`, figure looked at: every tt_* row at exact equality): 910
  class-shell rows, the same class-shells, every verdict and every row field identical (largest relative difference
  0). The full `check256.json` differs from the helper's only in four wall-time log lines; both figures are
  byte-identical. Two earlier tries of the comparison failed on my script errors and stay on record
  (E-20261205-161959-a333c93: a keyword that is not an identifier; E-20261205-162008-930ba55: `nrpic` not on the path).
- (X2) HOLDS. Selftest with `--real` on ONE member, the last dump of USR256P (E-20261205-162036-d5da15b, figure looked
  at): the package's NRSFDMP2 reader equals `nrpic.scalar_field.read_dump` to 0.0 on that 256^3 dump (the helper had
  shown it on the 128^3 USR128S dump only); synthetic checks as in E-20261204-134422-0b9af65 (1.4232726e-11, T5/T6/T7
  identical, PASS).
- My own statistics of the U1 set from the committed summary (E-20261205-160933-194e5ab, `fig_u1_stats.png` looked
  at): A128/O256 1.58 to 5.42, median 2.20 (CHECK.md: "1.6 to 5, mostly 2.0-2.25": confirmed, the top is 5.4); signed
  cosine median 0.99999 but six body class-shells with |n|^2 >= 432 lie at 0.56 to 0.93 (CHECK.md line 62 says "+0.96 to
  +1.00": NOT confirmed as written for those six; the statement holds for axis and for all classes at |n|^2 <= 40).
  This does not touch (a)-(d) or the note (the note quotes the ratio only). The fourth-order share of A128, bounded from
  the 128^3 half/one ratio of the even-dominated power, is at most 0.65 (median 0.17): A128 on the U1 set is not
  dominated by the fourth order.
- Confirmed from the artefacts: (a)-(d) of round1 entry 6 by an independent reader (now reproduced bit for bit), the
  projector dependence of (b), the E256/B128 reading (median 0.986), the like-for-like crossover 11.40. Not checked by
  me: the stencil-projector numbers (465, 2301) beyond the helper's side-by-side with the lead's pair256.json
  (E-20261204-135530-3566e60); the lead's cross term X.
- What the track does with each item of CHECK.md section 4: items 1-4 are the four wordings, applied in
  future/round1/JOURNAL.md entry 10 (entry 8 is not edited) and in the note (page 21, ledger R28 rows quoting CHECK.md
  lines 42, 43, 44, 47, 62, 73); item 5 (the earlier "recomputation" covered (c), (d) only) is recorded in entry 10;
  item 6 (like for like 11.40, move 2.06) is what the note now says; item 7 needs nothing. Section 6 (U1 open): the
  second amplitude at 256^3 is entered (X.3).

### X.2 The four wordings (decision 0089 item 3)
- Journal: future/round1/JOURNAL.md entry 10; README of round1 updated. STATUS rewritten. stage/DRAWS.md does not
  quote the 256^3 pair (no "256" in it): unchanged.
- Note: the sentence "A 256^3 sign pair ... is queued" replaced by the pair as read twice (projector named, leak
  restricted, induced power mesh-converged, separation at every shell, U1 open, second amplitude entered); reading (i)
  "is the test of whether the crossover moves" replaced by "moves out from |n| = 11.4 to 23.5". Ledger first: seven rows
  (R28 E-20261205-161212-cd3ea0a, 252 rows, nothing else changed; repro/note entries 47-48), compile
  E-20261205-161535-926b947 (45 pages, 0 undefined), page 21 read.

### X.3 U1: the second amplitude
- Prediction committed first (round1 entry 9, commit ef2ab3d47 at 16:10:22 UTC): first order (R_O = P(Oh)/P(O) median
  in [0.20, 0.30] on the U1 set), with what each candidate order would mean (first: a lattice term outside the static
  symbol; third: odd nonlinear response; an even order inside O: a broken sign symmetry; s-independent: rounding) and
  controls K1-K3. Decision 0089's "second order as the fourth power" is read as candidate (iii): the odd part of an
  exact sign pair holds only odd orders.
- Entered after the commit: q0179 E-f1-half256p (job 6252), q0180 E-f1-half256m (job 6253), priority 2, v0.12 card
  build as q0169/q0170, 1.0 card-h requested each (0.54 expected), 17.9 GB each. Pending at 16:21 UTC.

### X.4 Failed or open
- Failed: two registered comparison runs of this session on script errors (above); no prediction of this session
  failed (R28 252 rows, compile 45 pages, X1, X2 as predicted).
- Four clock times in records were written from estimates and corrected to their commit times (repro/note entries 47
  and 48, round1 entry 10, this part's header).
- Open: U1 read (q0179/q0180 and a four-member reader with a planted test); core's four-rank check; draws seeds;
  slice question; (V) steps 2-3; G4.

## Y. Batch 78 (2026-12-06 13:53- UTC (`date`), lead of E alone): U1 read, the band rule, the Delta lists

No helper package finished since part X; this part reviews the lead's own work of the batch, from its artefacts.

### Y.1 U1 (q0179/q0180 closed; round1 entries 11-12)
- Both runs closed with full checksums (E-20261205-161035-ef2ab3d, E-20261205-161037-c720b39: 24 files, 17.92 GB
  each). Reader `future/round1/scripts/u1read.py` written and committed with its prediction (entry 11) before any
  read; self-test E-20261206-135942-a883df2 held (S1 1.2e-12, S2 1.3e-12, S3 5.1e-12 below 1e-10; S4 projectors
  equal on axis/body to 3e-16); figure looked at.
- Read E-20261206-140329-b2a0172 (figure looked at): (a) holds; (P1) REFUTED, R_O median 1.027 on the 80 U1
  class-shells (first order predicted, 1/4); (K1) refuted as written (0.335, the leak mixed with the same term);
  (K2) refuted as written (0.993; no third-order odd part shows above the mode set); (K3) holds (0.0623-0.0625).
  The two odd fields have per-vector cosine 0.9996: the same deterministic field at both amplitudes, so entry 9's
  wording of (iv) ("rounding difference of two members") does not fit either. Verified by me from the json: P(h3)/P(h1)
  = 0.339 against 16/49 = 0.327 for a pure amplitude-independent field.
- What it is (entry 12): an odd part that follows the sign of noise_mode_scale and not its size, at 1.7e-3 of the even
  power (median). One mechanism named as [JUDGEMENT], untested: asymmetric rounding near 1. The locating run (a 32^3
  processor sextet s = +-1, +-1/2, +-2^-10) is written down, not run.
- Note: the U1 sentence answered, four ledger rows (R29 E-20261206-141004-1857c89), compile E-20261206-141255-59f60f2
  (45 pages, 0 undefined), pages 21 and 22 read.

### Y.2 The band rule (decision 0090 item 2)
- `stage/BANDS.md`: eleven deck families with mesh, band in units of Nyquist, window timing, quantities quoted and
  whether the rule touches them. Touched: G3-C constraints and level-2 shifts (0.50), the 128^3 references of the
  256^3 pair (0.50), the 128^3 tensor constraint and induced-power readings (0.50), the draws ensembles (0.50 at 32^3),
  the F6 decks (0.94-0.99), the G2 halving criterion and the paper set-up's sign-flip and per-cell constraint numbers
  (0.50), the kick residuals (0.50). Not touched: the 256^3 pairs (0.25), (T), (V), A4, A5, the sixty seeds, the
  first-order tensor power, the three finer lattices of the convergence test. Every mesh and band read from decks and
  lists; every number with its locator; nothing rerun.
- Note: one paragraph in the Discussion with the qualifier; three ledger rows quoting BANDS.md (lines 7, 9, 26, 36: do
  not edit them).

### Y.3 future/delta (entry 4)
- P1-128 (band 0.50) replaced by P1-192 (0.33), same seeds/kicks/draws/band; lists regenerated by gen_lists.py in four
  lists of 48 members (9.1 h each); costs corrected (P1 54.9 card-h, 0.52 TB; was 25.8, 0.26). P1-256 (0.25)
  unchanged; P4 (one-point only) not touched, qualifier written. Smoke test of tKp000 at 192^3 (two cycles, release
  processor build): see Y.4.

### Y.4 Smoke test and records
- tKp000 of p1_192_two_a.list on the release processor build, 192^3, two cycles (E-20261206-140514-eda1958): rc 0,
  17 names, 962593192 bytes, 9.34 GiB resident, 25.8 min on one core; one sub-clause (a kick report every cycle)
  failed as worded (future/delta entry 4).
- Outbox: orch (U1, band rule, P1 cost; request to update HANDOFF-DELTA.md step 2), core (the sign-dependent odd
  part; question). Inbox: core's slice-check request (to the batch-78 stage-2 session), orch's rulings, kb's
  zero-point reading: acknowledged.
- Stage packages: G0-G3 and G2T signed; nothing in them changed this batch (BANDS.md sits at stage/ top level and is
  not part of a gate package). G4 not started.
- Failed predictions: U1 (P1), K1, K2 as written (round1 entry 12); the per-cycle report line of the smoke test.
  Failed runs: none.
