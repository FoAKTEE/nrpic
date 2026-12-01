# GATE_REVIEW.md: independent gate review of the addendum G2T of E-stoch-inf

Reviewer of batch 53 (decision 0019 item 3; decision 0057 item 5(c); decision 0064 item 2(c)), fresh
context, 2026-12-01 from 15:01 PST. I produced none of the work under review. No tag
`stage/E-stoch-inf/G2T-pass-*` existed when I started (`git tag -l 'stage/E-stoch-inf/*'`: G0, G1 and G2
pass tags only). Main was already merged into the worktree (42756dfa8) by the other session of this batch.

**What G2T is.** Not a gate of the charter's table: the addendum to Track E's G2 for the tensor stochastic
sources of release core-v0.11 (decision 0057 item 5(c)). Its criteria are `stage/G2T/CRITERIA.md`,
`tensor/spec/TESTS.md` T0-T10 with the dated amendments A1-A10, decisions 0060, 0063, 0064 item 2.
`harness/bin/nrpic-stage verify E-stoch-inf G2T` refuses the name ("gate 'G2T': G0..G4"), so there is no
STAGE_REPORT, CHECKLIST, EVIDENCE or OPEN file and no harness verify result; I reviewed from the files.
The package is CRITERIA.md, CHECK_VERDICTS.md, VERIFIER_LIST.md and `verifier/` (VERIFIER.md, JOURNAL.md).

**Read.** CLAUDE.md; CHARTER.md to "Owners" and sheet 9.8; brief lines 674-686; decisions 0057 item 5,
0060, 0061 item 1, 0063, 0064; the package files above; `tensor/spec/TESTS.md` (whole);
`tensor/check/CHECK.md` and `tensor/check/JOURNAL.md` entries 3-14; `tracks/core/RELEASE-v0.11.md`;
`scratch/core/exe/core_nrpic_v11/READY`; the note's tensor section (`repro/note/manuscript/main.tex`
lines 31, 50, 436-460) and ledger table `tab:ledgertensorsources` (`tables/ledger.tex` 341-360); the G2
gate review (for the scalar sector's halving result).

**Opened as evidence.** `harness/bin/nrpic-run verify` on the 25 runs the package cites: all PASS
(manifests complete, every output checksum matches): E-20261201-144230-0d0a8e9 (status "failed", exit 2:
a wrapper artefact recorded in `tensor/check/JOURNAL.md` entry 6; all four members rc 0), -150553-0707bfd,
-150610-66f7645, -152201-cdf4de7, -154454-2897314, -153133-f431df9, -152119-81d06a1, -152824-3df879a,
-153025-e3c0bd8, -154640-665bb5f, -155311-c47f979, -155447-30e43bd, -162901-79228c8, -153921-9bc2b1f (card),
-185141-cfbc687, -211525-7b1cb05, -211941-e079904, -212203-22d634c, -211309-cf82fa8, -214044-617c436,
-212509-7463365, -215117-bd76a40, -220828-3766d85, -210218-c5e2b57, -144900-4d5ce26. The JSON results
`w123.json`, `v1lin.json` (verifier), `bytes.json`, `t5.json`, `t7.json`, `t8card.json`, `t9.json`
(checker) and core's `scratch/core/core-20261201-195530-2e8ab13/summary.json` (K1-K4). Figures, each
looked at with the Read tool: verifier `fig_u3`, `fig_u3_mesh`, `fig_w1`, `fig_w2`, `fig_w3`, `fig_card4`,
`fig_v1read`, `fig_a5`; checker `t8/fig_t8card`, `t9/fig_t9` (card), `t5/fig_t5`. Provenance:
`git diff --stat 30590b48 01202bb7 -- athenak python/nrpic` is empty (the checker's branch build and the
release are the same source); the verifier's simulations ran `core_nrpic_v11/athena_cpu` (sha256 3f168be7...,
`executable.sha256` of run 211309); the card runs q0137 and core's q0136 ran `athena_gpu` df1e1dae..., the
release card executable (`core_nrpic_v11/SHA256SUMS`, decision 0064 item 1).

**Ran.** My own check, registered: run **E-20261201-230809-689017e** (2 cores, exit 0; script
`scratch/E-stoch-inf/gate_review_G2T/review_g2t.py` as input, own NRSFDMP2 reader, numpy only; figure
`fig_review_g2t.png` looked at). No card time.

## 0. Verdict

**Recommendation: PASS WITH RESERVATIONS, for the first-order tensor capability only, with T9 recorded in
the gate record as NOT passed** (T9(c) failed as written and as first amended; T9(a) and T9(d) not run)
and the failures as written of T1(a), T3(i)-(v), T4 (divergence), T5(b) and T8(b) kept on record.

The evidence supports what the package proposes to claim: the slice and the kick are the specified fields
(two independent readers, 1e-15 of rms), the tensor sector is transverse-traceless at first order with no
first-order constraint violation of the evolution (amplitude pairs s = 1, 1/2, 1e-3 and mesh pairs), the
linear tensor power and the tensor-to-scalar ratio of the quadratic deck follow linear theory on the
release executables (processors 32^3, card 128^3), restart is exact and the option is neutral when absent.
It does not support any statement at second order in the tensor amplitude: the momentum residual is second
order, needs no scalar sector, and does not change with mesh, step or mode equation (my R1, R2 below,
reproducing the verifier). The claim list in CRITERIA.md is the right one with the refinements of section 3.

## 1. My own check: predictions and outcomes

Predictions committed in 689017ec7 at 15:06:56 PST, before the run was registered at 15:08:09 (the header
time "15:10" I wrote by hand into that commit was wrong). Before writing them I had read VERIFIER.md and
its JOURNAL and looked at `fig_u3`, `fig_u3_mesh`: the expectations lean on those figures; what is
independent is the reader. Inputs: the verifier's simulations E-20261201-211309-cf82fa8 (release processor
executable) and the card member SR128T of E-20261201-153921-9bc2b1f.

| | Prediction (689017ec7) | Outcome (E-20261201-230809-689017e) | Verdict |
|---|---|---|---|
| R1 | 0.5 <= t <= 5.0: q = rms dM(1/2)/rms dM(1) in [0.24, 0.29]; even/odd >= 3; corr(tensor-only M, even part) >= 0.99 | q 0.2544-0.2705 at the 9 dumps t = 0.54 to 4.52; even/odd 3.73 (t = 0.54) to 9.73; corr 0.99957-1.00000 (the next dump, t = 5.007, falls just outside the window: q 0.2591, corr 0.99813). At t = 0: q 0.394, even = odd (0.99). After t = 6 the ratios go to 1 (rounding floor, rms dM 3.7e-15) | **held** |
| R2 | dM(64^3)/dM(32^3, same step) in [0.95, 1.05] for t <= 3; twin 64^3/32^3 in [0.8, 1.25] at t <= 1.0 and below 0.1 at t >= 2.0 | dM ratio 0.9971-1.0082; twin ratio 1.0000, 1.0001, 0.9952 at t = 0, 0.5, 1.0; 0.626 at 1.5; 0.060, 0.021, 0.021 at 2.0, 2.5, 3.0 | **held** |
| R3 | largest record ratio <\|M\|/[M]> after N = 0.5: 2.056 +- 2e-3 (32^3), 3.58 +- 1e-2 (64^3) | 2.0556 at N = 0.878; 3.5778 at N = 1.930 | **held** |
| R4 | max \|det gt - 1\| and max \|gt^ij At_ij\|/max\|At\| <= 2e-15 on V1 (t = 8.5) and card SR128T (t = 8.5) | V1 1.3e-15, 4.1e-16; card 8.9e-16, 4.8e-16 (2 097 152 cells) | **held** |

What R2 adds to the record: the scalar-only twin's momentum residual is mesh-independent to 5e-3 up to
t = 1.0 and becomes truncation-dominated on 32^3 only from t = 1.5 on. So the 32^3 peak ratio 2.06 at
N = 0.88 compares two mesh-independent second-order residuals (tensor x tensor against the scalar
sector's own); what grows with resolution (3.58 on 64^3, 9.26 on the card at 128^3 with another mode set)
is the later maximum, where the twin's truncation error falls. Decision 0064's "the ratio grows with
resolution only because the twin's record is truncation error" is right about the growth and should not be
read as "the twin's record is truncation error" at early times. The scalar sector's own early residual is
the same kind of term as the tensor one (G2 review: the scalar constraints' even parts scale on 4 under
halving) [JUDGEMENT]. Defect of my figure: on the left panel the right-axis label overlaps the middle
panel's y label; numbers unaffected.

## 2. Per criterion

Verdict words: PASS, PASS WITH RESERVATION, FAIL (as written), NOT RUN. "As written" refers to the text of
TESTS.md as committed in 056261198 (05:09 PST), before core's source commit 36670689e (05:28 PST);
`git diff 056261198 HEAD -- tensor/spec/TESTS.md` removes no line: every amendment is appended.

| Item | Evidence opened | Verdict |
|---|---|---|
| T0 neutrality | `bytes.json` of E-20261201-152119-81d06a1: 20 of 20 files identical (option absent, one deck, 64 cycles); scale 0: 16 common data files identical, the 4 restart files differ (input text, longer lockstep block), as the checker predicted before the run; core's 75 of 75 (RELEASE-v0.11, R11) and the release processor build's 75 of 75 (decision 0064 item 1) | **PASS** (Track E sampled one deck; the 75 items are core's) |
| T1 slice and kick | `w123.json` W1 (verifier): At 2.7e-15 to 3.4e-15 of rms, off-diagonal gt 2.3e-15, kick T^h 2.5e-15 and 3.1e-15; diagonal gt 4.4e-16 absolute = 5.3e-10 of rms h; `fig_w1` (three diagonal points at 5e-10 above the 1e-12 line, all else at 3e-15); checker 1.2e-15 (a1) | **PASS WITH RESERVATION**: the diagonal of gt fails as written (the written bound, 2.5e-18 absolute, lies below the spacing of doubles near one) and holds under A1 (4 ulp); recorded as failed as written |
| T2 linear regime | checker a4: e 5.9e-5 (bound 1e-4), ratio 14.9, continuum offset factor 1.1; verifier V1 on the release executable, both sectors at scale 1: e 5.9e-5 lattice, 3.2e-4 continuum (`fig_v1read` left) | **PASS WITH RESERVATION**: run on 32^3, not on SR64 as TESTS names it; TESTS's R9 numbers are for 64^3/256^3 and the checker computed its own 32^3 distance (2.9e-4, run E-20261201-144900-4d5ce26) |
| T3 constraints | `w123.json`: odd M absolute 6.9e-16 to 2.2e-14, s = 1 over s = 1e-3 at most 1.763; odd H/R_lin factor 1.0000, written 1e-3 bound fails at 14 dumps (t <= 0.79, t >= 6.28), A3 fails at none; A4: E[M] 20 dumps, range 0.2413-0.2797, one failure (t = 5.25, 10.6 floors); E[H] 15 dumps 0.2483-0.2554; `fig_w2` and `fig_a5` (continuum control below 1e-6 at t = 0 and 0.29 with the verifier's scale) | **PASS WITH RESERVATION** as amended (A2-A5, A9); **FAIL as written** for (i)-(v) and kept so; one dump of E[M] fails A4 as amended and stays a failure; A2's factor 2 was set after a measured 1.76 (little margin; the floor of one pair scatters); the checker's E[M] range (0.2481-0.2509 to t = 5.01) and the verifier's (0.2413 at t = 4.76) differ at one dump near the floor, not reconciled, both inside [0.24, 0.26] |
| T4 det, trace, TT | `w123.json` det 1.3e-15, trace 6.5e-16, TT 1 - 2e-16; my R4 on the release V1 and on the card: 1.3e-15/4.1e-16 and 8.9e-16/4.8e-16; odd divergence after t = 0 at a floor equal for s = 1 and 1e-3 (factor 1.054) | **PASS WITH RESERVATION**: divergence failed as written after t = 0 (rounding floor), held under A2; its t = 0 clause depended on an undefined scale (1.3e-11 or 9.6e-13) and was restated after the result (A9); its first-order part is below 1.6e-14 (s = 1e-3 pair) |
| T5 scalar + tensor | `t5.json` of E-20261201-153025-e3c0bd8: phi, Pi, chi, K at t = 0 identical, noise identical at every dump; `fig_t5`: change 9.4e-7 of rms R (bound 1e-4), even part 5.8e-8 flat from t = 2; per-shell change at most 4.3e-6 | **PASS WITH RESERVATION**: (b) even part fails as written (1e-8; the bound assumed h^2 ~ 1e-10 where h^2/R ~ 2e-7); A6 (1e-6) has a margin of 17 and its s^2 pair was never run (queued as USR128Tq in q0150); it shows nothing at first order and supports no second-order statement |
| T6 step order | checker a4: Richardson 16.09 (order 4.01) on SB, S6b, S6c | **PASS WITH RESERVATION**: the second clause of T6 (lockstep tensor mode functions against `ref/` at order 4) has no verdict anywhere I read; the code converges to a limit 2e-6 from the lattice reference (checker entry 9, cause named as TT leakage of the scalar part [JUDGEMENT], not separated) |
| T7 restart | `t7.json`: every dump, `.modes`, `.tmodes` after the restart identical; 133 of 133 lines of each record | **PASS** (processors; the card build's restart is not tested) |
| T8 ratio, quadratic deck | `t8card.json`: (a) lattice reference rms 7.1e-6 at \|n\|^2 <= 256, continuum all modes 3.3e-4; verifier `fig_card4`: per shell at most 1.6e-4 for k <= 16, below 3e-3 above; (b) 7 of 854 shells beyond 3 sigma, all upward (`fig_t8card` right), none beyond 5, chi^2 per shell 1.04; (c) median 0.9849 over 838 shells; core's K3 (`summary.json`): mesh r over the realisation's linear r 0.99952-1.00062 on all 854 shells of its own 128^3 run | **PASS WITH RESERVATION**: (a), (c) pass; **(b) fails as written** ("within 3 sigma per shell"; 2.3 of 854 expected for a Gaussian, 7 seen) and is not refuted (5 sigma); the package records only the failed prediction, not the failed criterion: record it. Core's K3 shows the code reproduces each shell's realised ratio, so the excursions are the draws; that the upward skew of a ratio of sampled powers explains the count of 7 is a judgement, not tested. Run at 128^3/nmax2 1024, not SR256 (TESTS allows SR128) |
| T9 inflection deck, both sectors | `t9.json` (card): (b) shell spectra within 1.2e-6; (c) H ratio up to 29.1 (N = 3.67), M ratio up to 9.26 (N = 2.53); `fig_t9` looked at; processors 32^3: 7.85 and 2.06; my R3 reproduces 2.0556 and 3.5778 | **FAIL** as written: (c) fails for H and M; under A7 H holds at the one dump where it applies, M fails (9.26 > 3); A10, written after the verifier's runs and built from them, holds on those runs only, its first independent test is q0150 (E-t128-mech, waiting). (a) NOT RUN by Track E (core's K4 reports tensor e = 2.5e-4 at 128^3); (d) NOT RUN (needs 256^3). (b) **PASS** |
| T10 lattice power | `v1lin.json` (verifier): lattice reading 4.49e-5 after t = 0.25, continuum 2.05e-4 (own) and `w123.json` 1.81e-4 (record W h); z = +0.844; `fig_w3` plots the continuum reading, above the 1e-4 line from t = 2.5 | **PASS WITH RESERVATION**: holds only in the lattice reading that A8 fixed after the result ("its mode functions" in TESTS is ambiguous); the continuum reading fails 1e-4 and is stated beside it; the refutation bound 1e-3 is not reached in either reading |
| Condition of CRITERIA.md (READY with examples, a verdict with a run id per row, fresh verifier reran T1, T3, T10) | `core_nrpic_v11/READY` (options, two example decks with mode files); CHECK_VERDICTS.md; VERIFIER.md section 1 | **PASS WITH RESERVATION**: met; the verifier's independence is partial (it read CHECK.md and CHECK_VERDICTS.md before predicting, its JOURNAL entry 0 says so); T0, T5, T6, T7, T8(b), T9(b) were checked by one reader of Track E only |
| Amendments marked, failures kept | TESTS.md headers "proposed ... AFTER its processor runs, so they are not predictions" (A1-A7) and "written AFTER the results and are labelled so" (A8-A10); no line of the criteria as written removed (git diff above); CHECK.md "Verdict" and CRITERIA.md "State" carry "failed as written"; A4's 20-floor variant not adopted and its failing dump kept; A7's M part kept as failed | **PASS WITH RESERVATION**: two gaps: T8(b) not recorded as failed as written; T6's second clause without a verdict |
| Claim list (CRITERIA.md "Claims", from VERIFIER.md section 4) | sections 1 and 3 here | **PASS WITH RESERVATION** (refinements in section 3) |

## 3. The claim list

May claim (CRITERIA.md items 1-6): supported, each by two independent readers or by a reader plus core's
own measurement, on the release executables. Refinements:
- Item (4), linear tensor power: Track E's independent evidence is the **quadratic deck** (V1 32^3, SR128T
  card). On the inflection deck Track E has read the scalar spectrum and the constraint records with
  tensors on, not the tensor spectrum (T9(a) not run); the only number there is core's K4 (e = 2.5e-4).
  Either name the deck in the claim or read T9(a) from the existing card dumps first.
- Item (5), the ratio: 0.9828-0.9836 of 16 eps1 is the lockstep (mode-function) ratio, i.e. the expected r
  of the deck; what the mesh measures is the realisation's r (core's K3: within 6.2e-4 of it on every
  shell; the card median 0.9849 is sampling around the expected value). Say which one is quoted.
- Item (3): "no first-order tensor violation of the evolution" rests on odd M at an amplitude-independent
  floor and on odd H equal to R_lin, a residual of the diagnostic predicted in SPEC 6.3 before the code
  existed; that Z4c's own Ricci carries no such term is core's statement (interface section 8), taken over,
  not tested separately.

May not claim (CRITERIA.md list): supported. Add explicitly:
- a ratio of constraint records with tensors to a scalar-only twin, in any form (decision 0064 item 2(a));
  the H record of a run with tensors as a measure of constraint violation (it carries R_lin);
- the inflection deck's tensor spectrum and the anisotropic panel of Fig. 6 (T9(a), (d) not run);
- that the scalar statistics are unchanged at second order in the tensor amplitude (T5(b) even part only
  bounded by A6, whose s^2 pair was not run);
- anything on the production decks with tensors (256^3, nmax2 = 4096: no tensor run exists);
- that the 7 upward excursions of T8(b) are explained (a judgement).

The note (`repro/note/manuscript/main.tex`) is behind the package: line 452 says the momentum excess's
"cause is open" (it is now measured, not derived: second order, mesh- and step-independent), lines 31 and
460 speak of a "development version" whose release "waits for its own check on a graphics card" (release
core-v0.11 exists; the card executable is the same file). Its tensor ledger cites a committed line or a
run id for every number (`tables/ledger.tex` lines 347-357), but line 350 quotes the E[M] range 0.2481-0.2509 "to t = 5.01"
and leaves out the A4 failure at t = 5.25 (0.2797) and the verifier's 0.2413. Bring the section in line with
the claim list before the next gate cites it.

## 4. What must be true before a non-linear tensor result is stated

Decision 0064 item 2(d) asks for a derivation; I add what would make it testable:
1. A derivation of the second-order residual of the linear kick (and of the tensor part of the initial
   slice, whose t = 0 residual has equal odd and even parts, R1) that predicts the measured field, not only
   its scaling: evaluated on the tensor-only dumps of run E-20261201-211309-cf82fa8 (member U32TO) it must
   reproduce M cell by cell (correlation and amplitude stated in advance), its rise to t ~ 2 and decay, and
   its independence of mesh and step. A derivation that only reproduces "s^2" can not fail on these data.
2. What the residual does to the second-order TT field: either a kick (and slice) consistent at second
   order, or a run in which the claimed second-order observable could change and does not (for example a
   changed Z4c damping, or `noise_kick_tensor = false` to separate slice from kicks), with the size of the
   effect stated against the claim's precision.
3. For scalar-induced tensors: separation from the first-order leakage of the scalar part into the TT
   projection (checker item 3b: it dominates the off-axis shells at 32^3; only |n|^2 <= 8 and the axis and
   diagonal shells converge between 32^3 and 64^3): two meshes, the axis/diagonal control, and amplitude
   scaling s^4 (induced) against s^2 (leakage).
4. A gauge statement: the TT part of gt in geodesic slicing while sources act is not the induced
   gravitational-wave spectrum (note line 460); read it after the sources stop, or in two slicings.
5. The open items of this addendum judged: A10 and A6's s^2 pair on the card (q0150, E-t128-mech), T9(a)
   read, T9(d) at 256^3 if the anisotropic sector is to be claimed.
6. [JUDGEMENT] The same derivation for the scalar kick: R2 shows the scalar-only twin's early momentum
   residual is mesh-independent as well, so the question is not specific to tensors; it bears on any
   non-linear scalar statement that rests on first-order kicks (for the orchestrator to weigh at G3).

## 5. Reservations to carry

1. T9 is not passed: (c) failed as written and as first amended (M), cause measured (second order,
   mesh-, step- and mode-equation-independent, no scalar sector needed: verifier and my R1-R3) and not
   derived; (a), (d) not run. A10 is a post-hoc criterion awaiting its first independent test (q0150).
2. Record T8(b) as failed as written (7 of 854 shells beyond 3 sigma; not refuted at 5 sigma); give T6's
   second clause a verdict or record it as not run.
3. The claim list with the refinements of section 3; no second-order tensor statement, no constraint
   preservation at second order, no twin-ratio statement (decision 0064 item 2(a)).
4. Post-hoc amendments with thin margins: A2's factor 2 (measured 1.76), A4's 10-floor threshold (one dump
   fails), A8's reading of T10, A9's removal of the t = 0 scale, A10's bands set on the runs they describe.
   None is a prediction; a later run on another seed or mesh can fail them by chance.
5. Partial independence: the verifier read the checker's verdicts first; T0, T5, T6, T7, T8(b), T9(b) have
   one Track E reader; my own check reproduces the momentum-residual finding and the invariants, with
   expectations informed by the verifier's figures.
6. Not exercised: the card build's restart, lattice mode equation and kick-off options; several ranks and
   refined meshes (the option stops); level-2 local tensor coefficients (none exist); `slice_window = false`
   and `noise_level2_background = friedmann` with tensors; any 256^3 tensor run.
7. The note's tensor section is outdated (section 3) and must follow the claim list before G3/G4 cite it.
8. The package has no STAGE_REPORT, EVIDENCE or OPEN file and the harness does not know the gate name; the
   orchestrator decides the tag name, if any. An OPEN list (items 1, 2, 6 and decision 0064 item 2(d))
   would keep these items from getting lost.
